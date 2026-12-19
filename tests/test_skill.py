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
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "powerbi-motion"
SCRIPTS = SKILL / "scripts"
sys.path[:0] = [str(SCRIPTS), str(SKILL / "assets/desk")]
import check  # noqa: E402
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


class Documents(unittest.TestCase):
    def test_links_lead_somewhere(self):
        for doc in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", doc.read_text()):
                self.assertTrue((doc.parent / link).exists(), f"{doc.name} -> {link}")

    def test_named_files_exist(self):
        for doc in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            for name in re.findall(r"(?<![\w/])((?:scripts|assets)/[\w./-]+\w)", doc.read_text()):
                self.assertTrue((SKILL / name).exists(), f"{doc.name} names {name}")

    def test_every_guide_is_reached_from_the_entry_page(self):
        entry = (SKILL / "SKILL.md").read_text()
        for guide in (SKILL / "references").glob("*.md"):
            self.assertIn(f"references/{guide.name}", entry)

    def test_description_fits(self):
        head = (SKILL / "SKILL.md").read_text().split("---")[1]
        self.assertLess(len(re.search(r"description: (.*)", head)[1]), 1024)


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


class Look(unittest.TestCase):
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
class Delivery(unittest.TestCase):
    def test_new_report_to_files(self):
        env = os.environ | {"PLAYWRIGHT_FROM": str(ROOT / "visuals"), "PYTHONDONTWRITEBYTECODE": "1"}
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "report"
            self.assertEqual(tool("new_report.py", folder, "Demo", "--title", "L'essai, concept", "--locale", "fr-FR").returncode, 0)
            run = lambda: subprocess.run([sys.executable, str(SCRIPTS / "deliver.py"), str(folder), "--no-film"], capture_output=True, text=True, env=env)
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
            broken = run()
            self.assertNotEqual(broken.returncode, 0)
            self.assertIn("FAIL | build", broken.stderr)
            self.assertEqual({p.name: p.read_bytes() for p in (folder / "delivery").iterdir()}, files)


if __name__ == "__main__":
    unittest.main()
