"""The skill as a product: its documents, its style, its checkers on good and bad input, and one delivery from start to finish."""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "powerbi-motion"
SCRIPTS = SKILL / "scripts"
sys.path[:0] = [str(SCRIPTS), str(SKILL / "assets/desk")]
import check  # noqa: E402
import check_design  # noqa: E402
import check_layout  # noqa: E402
import generator  # noqa: E402
import rules  # noqa: E402

MINE = [SKILL, ROOT / "sample/build.py", ROOT / "tests/test_skill.py", ROOT / "tests/test_modules.py", ROOT / "tests/test_toolkit.py",
        *(ROOT / "sample" / r for r in ("bnet", "bt", "keyrus", "mg", "nouvelair", "smart", "taqa", "warda")), *sorted((ROOT / "tests").glob("*_cases.py"))]


def quiet(f, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*args)


def tool(name, *args):
    command = ["node" if name.endswith(".cjs") else sys.executable, SCRIPTS / name, *args]
    return subprocess.run([str(c) for c in command], capture_output=True, text=True, env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"})


DOCS = [SKILL / "SKILL.md", SKILL / "README.md", *(SKILL / "references").glob("*.md")]


class Documents(unittest.TestCase):
    def test_links_lead_somewhere(self):
        for doc in DOCS:
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", doc.read_text()):
                self.assertTrue((doc.parent / link).exists(), f"{doc.name} -> {link}")

    def test_named_files_exist(self):
        for doc in DOCS:
            for name in re.findall(r"(?<![\w/])((?:scripts|assets)/[\w./-]+\w)", doc.read_text()):
                self.assertTrue((SKILL / name).exists(), f"{doc.name} names {name}")

    def test_every_guide_is_reached_from_the_entry_page(self):
        entry = (SKILL / "SKILL.md").read_text()
        for guide in (SKILL / "references").glob("*.md"):
            self.assertIn(f"references/{guide.name}", entry)

    def test_description_fits(self):
        head = (SKILL / "SKILL.md").read_text().split("---")[1]
        description = re.search(r"description: (.*)", head)[1]
        self.assertLess(len(description), 1024)
        self.assertIn("Power BI", description.split(".")[0], "the first sentence names Power BI, so web-only chart work does not load the skill")
        self.assertIn("Not for", description, "the description says what the skill does not cover")

    def test_long_guides_open_with_contents(self):
        for guide in (SKILL / "references").glob("*.md"):
            text = guide.read_text()
            if text.count("\n") > 100:
                self.assertIn("## Contents", text[:1500], f"{guide.name} is long: a partial read must still see its sections")

    def test_evals_cover_triggers_and_refusals(self):
        cases = [p.read_text() for p in (SKILL / "evals").glob("*/prompt.md")]
        self.assertGreaterEqual(sum("tags: [trigger]" in c for c in cases), 3)
        self.assertGreaterEqual(sum("negative" in c for c in cases), 3)
        self.assertGreaterEqual(sum("tags: [route]" in c for c in cases), 3)
        for grader in (SKILL / "evals").glob("*/graders/*.md"):
            self.assertRegex(grader.read_text(), r"^---\ntype: (tool_used|llm|regex|file_exists|tool_order|baseline)\n", grader)

    def test_entry_page_runs_no_command_on_load(self):
        # Claude Code refuses to load a skill whose !`command` cannot run, as when Bash is denied.
        self.assertNotIn("!`", (SKILL / "SKILL.md").read_text())

    def test_doctor_never_fails(self):
        done = tool("doctor.py")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Python 3.12+", done.stdout)


class Style(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ruff"), "ruff is not installed")
    def test_lint(self):
        done = subprocess.run(["ruff", "check", "--no-cache", "--output-format", "concise", *map(str, MINE)], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout)


class Rules(unittest.TestCase):
    def test_dax(self):
        self.assertEqual(rules.dax_problems('SUM ( Sales[x] ) & "R&D" & "<text>a &amp; b</text>"'), [])
        self.assertIn("quote", rules.dax_problems("SUM ( Année[x] )")[0])
        self.assertIn("&amp;", rules.dax_problems('"<text>R&D</text>"')[0])
        self.assertIn("VAR", rules.dax_problems("CALCULATE ( [A], T[x] = [B] )")[0])

    def test_tmdl(self):
        self.assertEqual(rules.tmdl_problems("table 'Chiffre d''affaires'\n\tmeasure 'L''an' = 1\n"), [])
        self.assertEqual(rules.tmdl_problems("table T\n\tcolumn 'Chiffre d'affaires'\n")[0][0], 2)
        self.assertIn("\\u", rules.tmdl_problems('\t\t{"caf\\u00e9"}')[0][1])
        # a mistake on a later line of a long measure
        self.assertEqual(len(rules.tmdl_problems("table T\n\tmeasure A =\n\t\t\tVAR x = 1\n\t\t\tRETURN SUM ( Année[x] )\n")), 1)

    def test_generator_refuses_the_same_mistakes(self):
        for dax in ("SUM ( Année[x] )", '"<text>R&D</text>"'):
            with self.assertRaises(SystemExit):
                generator.check_model(generator.Model({"T": ([("x", "int64")], [(1,)])}, {"T": {"A": (dax, "0")}}))

    def test_a_note_without_its_measure(self):
        with self.assertRaises(SystemExit):
            generator.check_model(generator.Model({"T": ([("x", "int64")], [(1,)])}, {"T": {"A": ("1", "0")}}, notes={"Typo": "Words"}))

    def test_a_note_reaches_the_model(self):
        self.assertIn("/// Words", generator.measures_tmdl({"A": ("1", "0")}, {"A": "Words"}))

    def test_a_formula_on_several_lines_stays_inside_its_measure(self):
        text = generator.measures_tmdl({"A": ("VAR a = 1\nRETURN\n  a", "0")})
        self.assertIn("= VAR a = 1\n\t\t\tRETURN\n\t\t\t  a\n\t\tformatString: 0", text)

    def test_two_visuals_with_one_key_stop_the_build(self):
        page = generator.Page("P", {"margin": 20, "gap": 10, "width": 1440}, "", "")
        page.add("hour", (0, 0, 10, 10), {})
        with self.assertRaisesRegex(SystemExit, "two visuals use the key 'hour'"):
            page.add("hour", (0, 20, 10, 10), {})

    def test_a_picture_from_a_free_set_keeps_its_paths_and_takes_a_role(self):
        import system
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "bed.svg"
            file.write_text('<svg width="48" height="48" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">\n'
                            '<path fill-rule="evenodd" clip-rule="evenodd" d="M16.0961 11.1052L-2.25 3Z" fill="currentColor"/>\n</svg>\n')
            self.assertEqual(system.picture(file, "var(--red)"), "<path d='M16.1 11.1L-2.2 3Z' fill='var(--red)'/>")
            self.assertIn("currentColor", system.picture(file))

    def test_measures_of_a_table_that_is_not_in_the_model_stop_the_build(self):
        with self.assertRaisesRegex(SystemExit, "Desk: holds measures"):
            generator.check_model(generator.Model({}, {"Desk": {"Card": ('"x"', None)}}))


class Acceptance(unittest.TestCase):
    """The hidden page that compares the Power BI engine with known answers."""

    def starter(self, change=lambda s: s, code=""):
        with tempfile.TemporaryDirectory() as tmp:
            folder = shutil.copytree(SKILL / "assets/starter", Path(tmp) / "r")
            (folder / "data.py").write_text(change((folder / "data.py").read_text()))
            env = os.environ | {"POWERBI_MOTION": str(SKILL), "PYTHONDONTWRITEBYTECODE": "1"}
            done = subprocess.run([sys.executable, "report.py", "preview"], cwd=folder, capture_output=True, text=True, env=env)
            pages = [json.loads(p.read_text()) for p in folder.glob("*/*.Report/definition/pages/*/page.json")]
            html = (folder / "preview.html").read_text() if (folder / "preview.html").exists() else ""
            return done, pages, html

    def test_hidden_page(self):
        done, pages, html = self.starter()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([p["displayName"] for p in pages if p.get("visibility") == "HiddenInViewMode"], ["Acceptance"])
        self.assertIn("Sales", html)
        self.assertNotIn("Acceptance", html)

    def test_a_wrong_expected_figure_stops_the_build(self):
        done, _, _ = self.starter(lambda s: s.replace("Years[Year] = 2025 )\", 117.0)", "Years[Year] = 2025 )\", 118.0)"))
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("Sales 2025: expected 118.0", done.stderr)

    def test_a_report_without_checks_has_no_such_page(self):
        done, pages, _ = self.starter(lambda s: re.sub(r"(?m)^CHECKS = .*", "CHECKS = []", s))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([p["displayName"] for p in pages], ["Sales"])


@unittest.skipUnless(shutil.which("node") and (ROOT / "visuals/node_modules/playwright-core").exists() and (ROOT / "build/visuals/race/dist/resources").exists(), "needs Node.js, playwright-core and the packaged visuals")
class Bench(unittest.TestCase):
    def test_a_packaged_visual(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = lambda *a: subprocess.run(["node", str(ROOT / "visuals/harness.cjs"), *a, "--out", tmp], capture_output=True, text=True)
            done = run("race")
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertEqual({p.name for p in Path(tmp).iterdir()}, {"race-bars.png", "race-lollipop.png"})
            self.assertIn("no visual named nothing", run("nothing").stderr)


class Design(unittest.TestCase):
    """The application kit and the check that judges a design."""

    def report(self, style="svg{--ink:#000000;--muted:#777777;--surface:#FFFFFF;}", card="<g class='i'/>var(--ink)" + "<path class='go'/>" * 12, pages=1, custom=False):
        style += ".go{animation:go 1s}"
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "R.Report/definition/pages"
        for i in range(pages):
            (root / f"p{i}/visuals/a").mkdir(parents=True)
            (root / f"p{i}/page.json").write_text(json.dumps({"displayName": f"P{i}", "width": 1000, "height": 600}))
            visual = {"visualType": "scene1"} if custom else {"visualType": "image", "objects": {"image": [{"properties": {"sourceField": {"expr": {"Measure": {"Property": "Card a"}}}}}]}}
            (root / f"p{i}/visuals/a/visual.json").write_text(json.dumps({"name": "a", "position": {"x": 40, "y": 40, "width": 400, "height": 300}, "visual": visual}))
        (root / "pages.json").write_text(json.dumps({"pageOrder": [f"p{i}" for i in range(pages)]}))
        if custom:
            (Path(tmp.name) / "R.Report/CustomVisuals/scene1").mkdir(parents=True)
        tables = Path(tmp.name) / "R.SemanticModel/definition/tables"
        tables.mkdir(parents=True)
        (tables / "Desk.tmdl").write_text(f"table Desk\n\tmeasure 'Desk style' = \"{style}\"\n\tmeasure 'Card a' = \"{card}\"\n")
        return [(f.level, f.words) for f in check_design.inspect(tmp.name)]

    def test_a_sound_page(self):
        self.assertEqual(self.report(style="svg{--ink:#000000;--muted:#555555;--surface:#FFFFFF;}"), [])

    def test_static_page(self):
        """A page must hold a large living image: marks that move with the data, or a scene."""
        sound = "svg{--ink:#000000;--muted:#555555;--surface:#FFFFFF;}"
        still = ("LOOK", check_design.STATIC)
        self.assertIn(still, self.report(style=sound, card="<g class='i'/>var(--ink)"))
        self.assertIn(still, self.report(style=sound, card="<g class='i'/><path class='go'/>"))
        self.assertNotIn(still, self.report(style=sound, card="<g class='i'/><path class='go'/>CONCATENATEX"))
        self.assertNotIn(still, self.report(style=sound, custom=True))

    def test_delivery_refuses_static_pages(self):
        import deliver
        found = [check.Finding("LOOK", "P", check_design.STATIC)]
        with unittest.mock.patch.object(deliver.check, "check", return_value=found), contextlib.redirect_stdout(io.StringIO()) as said:
            with self.assertRaisesRegex(SystemExit, "static pages: P"):
                deliver.gate("x.zip")
            deliver.gate("x.zip", "print only, A4")
        self.assertIn("accepted, print only, A4: P", said.getvalue())
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "report.py").write_text('NATIVE_ONLY = ""\n')
            self.assertFalse(deliver.native_only(Path(tmp)))
            (Path(tmp) / "report.py").write_text('NATIVE_ONLY = "print only, A4"\n')
            self.assertEqual(deliver.native_only(Path(tmp)), "print only, A4")

    def test_unknown_colour_role(self):
        self.assertIn("'warn' is not in tokens.json", [w for level, w in self.report(card="<g class='i'/>var(--warn)") if level == "LOOK"][0])

    def test_a_picture_that_fills_the_page(self):
        """A full-page image drawn from the data is a hero. A full-page ground with endless motion is not."""
        visual = {"position": {"width": 1000, "height": 600}, "visual": {"visualType": "image", "objects": {"image": [{"properties": {"sourceField": {"expr": {"Measure": {"Property": "A"}}}}}]}}}
        lives = lambda dax: check_design.lives({"width": 1000, "height": 600}, [visual], {"A": dax}, set(), {"go"})
        self.assertTrue(lives("<path class='go'/>CONCATENATEX"))
        self.assertFalse(lives("<path class='go'/>" * 20))

    def test_the_starter_is_not_a_client_report(self):
        import deliver
        found = [check.Finding("LOOK", "Card sales", check_design.STARTER)]
        with unittest.mock.patch.object(deliver.check, "check", return_value=found), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit, "starter: Card sales"):
                deliver.gate("x.zip")
            deliver.gate("x.zip", draft=True)

    def test_a_review_watches_every_source_that_changes_the_look(self):
        import deliver
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("pages.py", "scene/sky.svg", "visual/src/visual.ts", "map.json", "captures/0.png", "concepts/a.png", "R/R.pbip", "R/x.json", "preview.html", "tour.json"):
                (Path(tmp) / name).parent.mkdir(parents=True, exist_ok=True)
                (Path(tmp) / name).write_text("x")
            self.assertEqual({p.relative_to(tmp).as_posix() for p in deliver.sources(Path(tmp))}, {"pages.py", "scene/sky.svg", "visual/src/visual.ts", "map.json"})

    def test_contrast_and_layout(self):
        words = " ".join(w for _, w in self.report(card="var(--ink)", pages=2))
        for part in ("contrast of 4.5, small text", "same layout at 100 %"):
            self.assertIn(part, words)

    def test_every_icon_is_plain_drawing(self):
        icons = json.loads((SKILL / "assets/desk/icons.json").read_text())
        self.assertGreater(len(icons), 100)
        for name, body in icons.items():
            self.assertLessEqual(set(re.findall(r"<(\w+)", body)), {"path", "circle", "rect", "line", "polyline", "polygon", "ellipse"}, name)
            self.assertNotIn('"', body)

    def test_a_bookmark_only_moves_its_own_visuals(self):
        p = generator.Page("P", {"width": 1440, "height": 900, "margin": 40, "gap": 16}, "", "")
        a = p.add("a", (0, 0, 10, 10), {"visualType": "image"})
        made = generator.bookmark(p, "m", "M", {a: False})
        self.assertEqual(made["options"], {"applyOnlyToTargetVisuals": True, "targetVisualNames": [a], "suppressData": True})
        self.assertEqual(made["explorationState"]["sections"][p.id]["visualContainers"][a]["singleVisual"]["display"], {"mode": "hidden"})


class Look(unittest.TestCase):
    def test_a_report_brings_its_own_type_and_controls(self):
        code = ("import json, pathlib, tempfile, kit, system, generator as g, frame; d = pathlib.Path(tempfile.mkdtemp()); t = json.loads(pathlib.Path('../starter/tokens.json').read_text()); "
                "t['fonts'] = {'display': 'Georgia, serif'}; (d / 'tokens.json').write_text(json.dumps(t)); kit.dress(d); s = kit.style(); assert '.num{font-family:Georgia, serif}' in s and 'Segoe UI' in s; "
                "del t['fonts']; (d / 'tokens.json').write_text(json.dumps(t)); kit.dress(d); assert 'Georgia' not in kit.style(); "
                "p = g.Page('P', {'width': 1440, 'height': 900, 'margin': 40, 'gap': 16}, '', ''); frame.slicer(g, p, 'y', (0, 0, 90, 30), 'T', 'c', colors=('red', 'white', 'sky'), family='Georgia'); "
                "o = json.dumps(p.visuals[-1]['visual']['objects']); assert all(system.TOKENS['Light'][k] in o for k in ('red', 'white', 'sky')) and 'Georgia' in o, o")
        done = subprocess.run([sys.executable, "-B", "-c", code], cwd=SKILL / "assets/desk", capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_motion_and_locale(self):
        code = ("import system as s; s.add_motion('.a{x:y}', endless='.a'); once = s.MOTION; s.add_motion('.a{x:y}', endless='.a'); assert s.MOTION == once; "
                "assert once.index('.a{x:y}') < once.index('@media(') and '.fly,.flow,.ping,.a{' in once; s.set_locale('fr-FR'); s.set_locale('ar-TN'); assert '\"ar-TN\"' in s.WRAP['i'] and 'fr-FR' not in s.WRAP['i']")
        done = subprocess.run([sys.executable, "-B", "-c", code], cwd=SKILL / "assets/desk", capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)


def page(folder, *visuals):
    """Small report with one page. visuals: (name, type, x, y, width, height)."""
    root = Path(folder) / "R.Report/definition/pages"
    for name, kind, x, y, w, h in visuals:
        (root / "p/visuals" / name).mkdir(parents=True)
        (root / "p/visuals" / name / "visual.json").write_text(json.dumps({"name": name, "position": {"x": x, "y": y, "width": w, "height": h}, "visual": {"visualType": kind}}))
    (root / "pages.json").write_text(json.dumps({"pageOrder": ["p"]}))
    (root / "p/page.json").write_text(json.dumps({"name": "p", "displayName": "P", "width": 1000, "height": 600}))
    return Path(folder) / "R.Report"


class Checkers(unittest.TestCase):
    def levels(self, *visuals):
        with tempfile.TemporaryDirectory() as tmp:
            return [(f.level, f.words.split(":")[0]) for f in check_layout.inspect(page(tmp, *visuals))[0] if f.level != "HINT"]

    def test_layout(self):
        self.assertEqual(self.levels(("a", "image", 0, 0, 1000, 600), ("b", "slicer", 10, 10, 100, 40)), [])
        self.assertEqual(self.levels(("a", "tableEx", 0, 0, 300, 300), ("b", "slicer", 290, 290, 100, 40)), [("LOOK", "overlap 10 x 10")])
        self.assertEqual(self.levels(("a", "image", 950, 0, 100, 100)), [("STOP", "outside the page")])
        self.assertTrue(any("own query" in w for _, w in self.levels(*((f"v{i}", "image", 60 * i, 0, 50, 50) for i in range(15)))))

    def test_a_missing_folder_is_a_failure(self):
        for name in ("check.py", "check_pbip.py", "check_layout.py", "check_text.py", "check_assets.py", "profile_model.py", "deliver.py"):
            with self.subTest(name):
                self.assertNotEqual(tool(name, "/nowhere/at/all").returncode, 0)

    def test_an_empty_folder_is_a_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("check.py", "check_pbip.py", "check_layout.py", "check_text.py", "profile_model.py", "deliver.py"):
                self.assertNotEqual(tool(name, tmp).returncode, 0, name)

    def test_gate(self):
        good = ROOT / "sample/OpsSample"
        self.assertEqual([f for f in quiet(check.check, good) if f.level == "STOP"], [])
        with tempfile.TemporaryDirectory() as tmp:
            copy = shutil.copytree(good, Path(tmp) / "P")
            table = next(copy.glob("*.SemanticModel/definition/tables/*.tmdl"))
            table.write_text(table.read_text() + "\n\tmeasure Bad = SUM ( Année[x] )\n")
            self.assertIn("accented", [f for f in quiet(check.check, copy) if f.level == "STOP"][0].words)

    def test_unsafe_archive_is_not_extracted(self):
        with tempfile.TemporaryDirectory() as tmp:
            with ZipFile(Path(tmp) / "x.zip", "w") as z:
                z.writestr("../outside.txt", "x")
            self.assertEqual([f.level for f in quiet(check.check, Path(tmp) / "x.zip")], ["STOP"])
            self.assertFalse((Path(tmp).parent / "outside.txt").exists())

    def test_help(self):
        for p in sorted(SCRIPTS.glob("*.py")):
            with self.subTest(p.name):
                done = tool(p.name, "--help")
                self.assertGreater(len(done.stdout + done.stderr), 60)
                self.assertNotIn("Traceback", done.stderr)


@unittest.skipUnless(shutil.which("node") and (ROOT / "visuals/node_modules/playwright-core").exists(), "needs Node.js and playwright-core")
class Gallery(unittest.TestCase):
    def test_every_report_of_the_gallery_is_described(self):
        folders = sorted(p.name for p in (SKILL / "assets/gallery").iterdir() if p.is_dir())
        self.assertGreaterEqual(len(folders), 6)
        guide = (SKILL / "references/gallery.md").read_text(encoding="utf-8")
        for name in folders:
            self.assertIn(f"`{name}`", guide)
            shots = list((SKILL / "assets/gallery" / name).glob("*.jpg"))
            self.assertTrue(shots, name)
            self.assertTrue(all(p.name.isascii() and p.stat().st_size < 200_000 for p in shots), name)

    def test_sheet_with_the_gallery(self):
        import contact_sheet
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            caps = Path(tmp) / "new/captures"
            caps.mkdir(parents=True)
            for n in ("0-A-0", "10-C-0", "2-B-0", "2-B-dark"):
                Image.new("RGB", (144, 90), "white").save(caps / f"{n}.png")
            self.assertEqual([p.stem for p in sorted(caps.glob("*.png"), key=contact_sheet.order)][:3], ["0-A-0", "2-B-0", "2-B-dark"])
            w, h = contact_sheet.sheet(Path(tmp) / "s.png", [caps], width=100, gallery=True)
            self.assertGreater(h, 6 * 60)  # one row of ours, one per report of the gallery

    def test_a_page_with_no_way_out(self):
        tabs = {"visual": {"visualType": "pageNavigator"}}
        link = {"visual": {"visualType": "actionButton", "visualContainerObjects": {"visualLink": [{"properties": {"navigationSection": {}}}]}}}
        self.assertTrue(check_design.navigates(tabs) and check_design.navigates(link))
        self.assertFalse(check_design.navigates({"visual": {"visualType": "image"}}))
        pages = [({"displayName": "A"}, [tabs]), ({"displayName": "B"}, [])]
        with unittest.mock.patch.object(check_design, "read_pages", lambda r: iter(pages)):
            self.assertEqual([f.place for f in check_design.lost_pages(None)], ["B"])
        with unittest.mock.patch.object(check_design, "read_pages", lambda r: iter([(p, []) for p, _ in pages])):
            self.assertEqual(list(check_design.lost_pages(None)), [])


class Delivery(unittest.TestCase):
    def test_new_report_to_files(self):
        from PIL import Image
        env = os.environ | {"PLAYWRIGHT_FROM": str(ROOT / "visuals"), "PYTHONDONTWRITEBYTECODE": "1"}
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "report"
            self.assertEqual(tool("new_report.py", folder, "Demo", "--title", "L'essai, concept", "--locale", "fr-FR").returncode, 0)
            run = lambda: subprocess.run([sys.executable, str(SCRIPTS / "deliver.py"), str(folder), "--no-film"], capture_output=True, text=True, env=env)
            # three finished style frames before the build, no picture of the starter, then a review
            self.assertIn("0 style frames", run().stderr)
            (folder / "concepts").mkdir()
            for i in range(3):
                Image.new("RGB", (400, 250), "white").save(folder / f"concepts/idea{i}.png")
            self.assertIn("0 style frames", run().stderr, "a small sketch does not count")
            for i in range(3):
                Image.new("RGB", (1440, 900), "white").save(folder / f"concepts/idea{i}.png")
            self.assertIn("pictures of the starter", run().stderr)
            drawn = folder / "pages.py"
            drawn.write_text(drawn.read_text().replace("data-starter", "data-drawn"))
            unreviewed = run()
            self.assertIn("FAIL | no review.md", unreviewed.stderr)
            self.assertTrue((folder / "review-sheet.png").is_file())
            self.assertFalse(any((folder / "delivery").glob("*")))
            (folder / "review.md").write_text("Every page is below the gallery.\n\nVerdict: redraw\n")
            self.assertIn("Verdict: redraw", run().stderr)
            # a review of a sheet older than the pages does not count
            (folder / "report.py").touch()
            (folder / "review.md").write_text("Pages reach the gallery.\n\nVerdict: ship\n")
            self.assertIn("is older than report.py", run().stderr)
            (folder / "review.md").write_text("Pages reach the gallery.\n\nVerdict: ship\n")
            done = run()
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            files = {p.name: p.read_bytes() for p in (folder / "delivery").iterdir()}
            self.assertEqual(set(files), {"Demo.zip", "Demo.html"})
            self.assertIn("NOTE | no Selawik", done.stdout)
            # a video of an older build goes, files of the user stay
            (folder / "delivery/Demo.mp4").write_bytes(b"old")
            (folder / "delivery/mine.txt").write_bytes(b"keep")
            self.assertEqual(run().returncode, 0)
            files = {p.name: p.read_bytes() for p in (folder / "delivery").iterdir()}
            self.assertEqual(set(files), {"Demo.zip", "Demo.html", "mine.txt"})
            # a mistake stops the delivery and leaves the delivered files alone
            data = folder / "data.py"
            data.write_text(data.read_text().replace("117.0, .05", "999.0, .05"))
            os.utime(folder / "review.md")  # the review is still the latest, so the build is what fails
            broken = run()
            self.assertNotEqual(broken.returncode, 0)
            self.assertIn("FAIL | build", broken.stderr)
            self.assertEqual({p.name: p.read_bytes() for p in (folder / "delivery").iterdir()}, files)


if __name__ == "__main__":
    unittest.main()
