"""The skill on its own: each check must catch the mistake it exists for, and the starter must build away from this repository."""
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "powerbi-motion"
sys.path[:0] = [str(SKILL / "assets/desk"), str(SKILL / "scripts")]
import daxsim  # noqa: E402
import extract_logo  # noqa: E402
import generator  # noqa: E402
import make_map  # noqa: E402
import natives  # noqa: E402
import story  # noqa: E402
import system  # noqa: E402

NODE = ROOT / "visuals/node_modules/playwright-core"


def model(**change):
    parts = dict(TABLES={"Sales": ([("Region", "string"), ("Amount", "int64")], [("Nord", 1)])}, MEASURES={"Sales": {"Total": ("SUM ( Sales[Amount] )", "0")}}, RELATIONSHIPS=[])
    return types.SimpleNamespace(**parts | change)


class Simulator(unittest.TestCase):
    def test_concatenatex_sorts_both_ways(self):
        """An outline drawn down one side and back up the other crosses itself when DESC is ignored."""
        rows = model(TABLES={"Road": ([("I", "int64"), ("Side", "string")], [(2, "a"), (1, "b"), (3, "a")])})
        run = daxsim.Engine({}, {}, daxsim.tables(rows)).run
        join = lambda order: run(f'CONCATENATEX ( ALL ( Road ), "" & Road[I], "-"{order} )')
        self.assertEqual([join(o) for o in ("", ", Road[I]", ", Road[I], ASC", ", Road[I], DESC", ", Road[Side], DESC, Road[I], ASC")], ["2-1-3", "1-2-3", "1-2-3", "3-2-1", "1-2-3"])


class Generator(unittest.TestCase):
    def test_text_in_power_query(self):
        """M has no backslash escape: \\u00e9 would reach the reader as it is."""
        self.assertEqual(generator.literal("Métier"), '"Métier"')
        self.assertEqual(generator.literal('un "mot"\nsuite #(x)'), '"un ""mot""#(lf)suite #(#)(x)"')
        self.assertEqual([generator.literal(v) for v in (None, 1, 2.5)], ["null", "1", "2.5"])

    def test_names_and_notes(self):
        """TMDL doubles an apostrophe inside a name. A report that gives notes gets them as descriptions, and its pictures in a folder."""
        items = {"Chiffre d'affaires": ("1", "0"), "Card x": ('"x"', None)}
        plain, noted = generator.measures_tmdl(items), generator.measures_tmdl(items, {"Chiffre d'affaires": "Ventes."})
        self.assertIn("\tmeasure 'Chiffre d''affaires' = 1", plain)
        self.assertNotIn("displayFolder", plain)
        self.assertIn("\t/// Ventes.\n\tmeasure 'Chiffre d''affaires' = 1", noted)
        self.assertEqual(noted.count("displayFolder: Pictures"), 1)

    def test_story_rests_on_the_last_chapter(self):
        css = story.travel_css(6, ("1", "1.3", ".6"))
        self.assertIn(".film{transform:translate(var(--c)) scale(.6);animation:film 18s", css)
        self.assertIn("66.6667%,100%".replace("66.6667", "71.6667"), css)

    def stops(self, words, **change):
        with self.assertRaises(SystemExit) as e:
            generator.check_model(model(**change))
        self.assertIn(words, str(e.exception))

    def test_checks(self):
        generator.check_model(model())
        self.stops("names used twice", MEASURES={"Sales": {"amount": ("1", "0")}})
        self.stops("accented table", MEASURES={"Sales": {"N": ("SUM ( Étapes[N] )", "0")}})
        self.stops("&amp;", MEASURES={"Sales": {"Card": ('"<text>5&6</text>"', None)}})
        self.stops("filter value", MEASURES={"Sales": {"Card": ("CALCULATE ( [Total], Sales[Amount] = [Total] )", None)}})
        self.stops("does not have 2 values", TABLES={"Sales": ([("Region", "string"), ("Amount", "int64")], [("Nord",)])})
        self.stops("no entry in TABLE_SOURCES", SOURCES={}, TABLE_SOURCES={})
        self.stops("unknown source", SOURCES={}, TABLE_SOURCES={"Sales": "annual"})
        self.stops("published total", SOURCES={}, TABLE_SOURCES={"Sales": "sample"}, TOTALS=[("Sales", [1, 2], 4, .5)])
        generator.check_model(model(MEASURES={"Sales": {"Card": ("\"<text>a &amp; b</text>\" & SUM ( 'Étapes'[N] )", None)}}))
        with self.assertRaises(ValueError):
            system.text("<text>JLEC 5&6 {{n: 1}}</text>")

    def test_other_folders_are_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "Mine").mkdir()
            (Path(tmp) / "Mine/notes.txt").write_text("keep")
            with self.assertRaises(SystemExit):
                generator.write_project(model(VISIBLE_NUMBERS=set()), Path(tmp) / "Mine", None, {}, "x.json", "")
            self.assertTrue((Path(tmp) / "Mine/notes.txt").exists())

    def test_rows_that_vanish(self):
        b = generator.Model({"Works": ([("Unit", "string"), ("Days", "int64")], [("A", 3), ("B", None)])}, {"Works": {"Length": ("SUM ( Works[Days] )", "0")}})
        draw = natives.Draw(daxsim.Engine({}, {"Length": "SUM ( Works[Days] )"}, daxsim.tables(b)).run, daxsim.fmt, daxsim.tables(b), {"Length": "0"})
        rows = draw.rows([b.projection("Column", "Works", "Unit"), b.measure("Length")], {})
        self.assertEqual([r[1][0] for r in rows], ["A"])


class Assets(unittest.TestCase):
    def test_one_outline(self):
        left, right = [(0, 0), (0, 1), (1, 1), (1, 0), (0, 0)], [(1, 0), (1, 1), (2, 1), (2, 0), (1, 0)]
        loops = make_map.merge([left, right])
        self.assertEqual(len(loops), 1)
        self.assertEqual({p for p in loops[0]}, {(0, 0), (0, 1), (1, 1), (1, 0), (2, 1), (2, 0)})
        self.assertNotIn(((1, 1), (1, 0)), list(zip(loops[0], loops[0][1:])))

    def test_logo(self):
        data, skipped = extract_logo.extract("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 4 2'><script>x</script><path d='M0 0\n L1 1'/><rect width='2' height='1'/></svg>", "me")
        self.assertEqual((data["paths"], data["rects"], data["box"], skipped), (["M0 0 L1 1"], [[0, 0, 2, 1]], [0, 0, 4, 2], ["script"]))
        with self.assertRaises(ValueError):
            extract_logo.extract("<!DOCTYPE x [<!ENTITY a 'b'>]><svg/>", "me")


class Alone(unittest.TestCase):
    """Copy the skill to an empty folder, start a report there and break it."""

    @classmethod
    def setUpClass(cls):
        cls.box = tempfile.TemporaryDirectory()
        cls.home = Path(cls.box.name)
        shutil.copytree(SKILL, cls.home / "powerbi-motion", ignore=shutil.ignore_patterns("__pycache__"))
        cls.env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"} | {"PYTHONDONTWRITEBYTECODE": "1"}
        for command in (["powerbi-motion/scripts/new_report.py", "demo", "DemoReport", "--title", "Société d'essai, concept", "--locale", "fr-FR"], ["demo/report.py", "preview"], ["demo/report.py", "film"]):
            run = cls.python(*command)
            assert run.returncode == 0, run.stderr

    @classmethod
    def tearDownClass(cls):
        cls.box.cleanup()

    @classmethod
    def python(cls, *command):
        return subprocess.run([sys.executable, *command], cwd=cls.home, env=cls.env, capture_output=True, text=True)

    def test_its_own_tests(self):
        run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=self.home / "demo", env=self.env, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)

    def check(self, change=None):
        target = self.home / "broken"
        shutil.copytree(self.home / "demo/DemoReport", target)
        try:
            if change:
                file = next(target.glob(f"*.SemanticModel/definition/{change[0]}"))
                file.write_text(file.read_text().replace(change[1], change[2], 1))
            return self.python("powerbi-motion/scripts/check_pbip.py", "broken")
        finally:
            shutil.rmtree(target)

    def test_package_check(self):
        self.assertEqual(self.check().returncode, 0, self.check().stderr)
        for change, words in ((("tables/Sales.tmdl", '"North"', '"N\\u00f4rd"'), "\\u code"), (("tables/Sales.tmdl", "SUM ( Sales[Amount] )", "SUM ( Société[Amount] )"), "without quotes"), (("tables/Desk.tmdl", "Regions<", "R&D<"), "bare &")):
            run = self.check(change)
            self.assertEqual(run.returncode, 1, change)
            self.assertIn(words, run.stderr)

    @unittest.skipUnless(NODE.exists(), "playwright-core is not installed")
    def test_visual_check(self):
        page = self.home / "demo/preview.html"
        look = lambda file, out: subprocess.run(["node", "powerbi-motion/scripts/check_preview.cjs", str(file), str(self.home / out)], cwd=self.home, env=self.env | {"PLAYWRIGHT_FROM": str(ROOT / "visuals")}, capture_output=True, text=True)
        good = look(page, "good")
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        bad = self.home / "bad.html"
        text = page.read_text()
        self.assertIn("x='39' y='234'", text)
        bad.write_text(text.replace("x='39' y='234'", "x='60' y='200'").replace(">Sales by year\\u003c", ">Sales by year, a title far too long for the picture that holds it, so its end is lost on the right of the page for every reader\\u003c"))
        run = look(bad, "bad")
        self.assertEqual(run.returncode, 1)
        self.assertIn("OVERLAP", run.stdout)
        self.assertIn("CLIPPED", run.stdout)


if __name__ == "__main__":
    unittest.main()
