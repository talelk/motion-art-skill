"""Checks for the generator and checker scripts in the skill."""
import importlib.util
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path

from test_functions import FUNCTIONS, ROOT, Engine

SKILL = ROOT / "powerbi-motion"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Scenario(unittest.TestCase):
    def test_templates(self):
        engine = load(SKILL / "scripts/make_scenario.py")
        for path in sorted((SKILL / "assets/scenarios").glob("*.json")):
            spec = json.loads(path.read_text())
            table, measures, tmdl = engine.build(spec)
            lever, name = spec["lever"], spec["name"]
            values = [lever["from"] + i * lever["step"] for i in range(int((lever["to"] - lever["from"]) / lever["step"]) + 1)]
            column = (table, lever["name"])
            given = {"Revenue": "1000000", "Waiting cost": "90000", "Agents on duty": "20", "Cost per agent": "1200", "Margin at risk": "500000",
                     "Unmet demand": "32", "Margin per unit": "900", "Cost per unit": "400"}
            run = Engine(FUNCTIONS, {**measures, **given}, {table: [{column: v} for v in values]})
            net = {v: run.run(f"[{name} benefit]", {column: {v}}) - run.run(f"[{name} cost]", {column: {v}}) for v in values}
            best = min(values, key=lambda v: (-net[v], v))
            self.assertEqual(run.run(f"[{name} best lever]"), best, path.name)
            self.assertGreater(len({round(x, 6) for x in net.values()}), 3, path.name)
            self.assertTrue(lever["from"] < best < lever["to"], f"{path.name}: the trade-off should have an interior best, got {best}")
            self.assertIn(str(best), run.run(f"[{name} headline]"))

    def test_rejects_free_benefit(self):
        engine = load(SKILL / "scripts/make_scenario.py")
        spec = json.loads((SKILL / "assets/scenarios/price.json").read_text())
        spec["cost"]["dax"] = "0"
        with self.assertRaisesRegex(ValueError, "cost"):
            engine.build(spec)


class Geometry(unittest.TestCase):
    def test_plans(self):
        plan = load(SKILL / "scripts/make_plan.py")
        for path in sorted((SKILL / "assets/plans").glob("*.json")):
            items, topo = plan.build(json.loads(path.read_text()))
            self.assertEqual(len(topo["arcs"]), len(items))
            for ring in topo["arcs"]:
                area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:]))
                self.assertLess(area, 0, "rings must be clockwise")
                self.assertTrue(all(abs(v) <= 2.001 for p in ring for v in p))
        with self.assertRaisesRegex(ValueError, "overlaps"):
            plan.build({"blocks": [dict(key=k, zone="z", x=0, y=0, w=1, h=1) for k in "ab"]})

    def test_routes(self):
        geo = load(SKILL / "scripts/make_routes.py")
        places = [dict(Place="CMN", Lat="33.37", Lon="-7.59"), dict(Place="JFK", Lat="40.64", Lon="-73.78")]
        row = next(geo.build(places, [dict(From="CMN", To="JFK", Value="5")]))
        self.assertTrue(5700 < row[-1] < 5900, row)
        with self.assertRaisesRegex(ValueError, "XXX"):
            list(geo.build(places, [dict(From="CMN", To="XXX", Value="1")]))


class Review(unittest.TestCase):
    def test_theme(self):
        theme = load(SKILL / "scripts/extract_theme.py")
        with tempfile.TemporaryDirectory() as tmp:
            css = Path(tmp) / "brand.css"
            css.write_text("a{color:#ff7900;background:#ff7900}b{color:#FF7900;border-color:#4bb4e6}body{color:#000;font-family:'Helvetica Neue',Arial}")
            found, font = theme.colors(css)
            tokens, notes = theme.propose(found, "Test", font)
            for mode in ("Light", "Dark"):
                rgb = lambda k, mode=mode: tuple(int(tokens[mode][k][i:i + 2], 16) for i in (1, 3, 5))
                for role in ("Ink", "Muted", "Accent", "Secondary", "Good", "Warning", "Bad"):
                    self.assertGreaterEqual(theme.contrast(rgb(role), rgb("Card")), 4.5, (mode, role))
            self.assertIn("#FF7900", notes[0])
            self.assertIn("Helvetica", notes[1])

    def test_profiler(self):
        tool = load(SKILL / "scripts/profile_model.py")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "T.tmdl").write_text("table T\n\tmeasure 'Slow one' = SUMX ( FILTER ( Sales, Sales[x] > 1 ), [A] + [A] + [A] )\n\tmeasure Fine = DIVIDE ( [A], [B] )\n")
            count, found = tool.static(Path(tmp))
            self.assertEqual(count, 2)
            self.assertEqual({w for w, _ in found}, {"T[Slow one]"})
            at = lambda ms: f"2026-12-18T10:00:00.{ms:03d}Z"
            log = Path(tmp) / "p.json"
            log.write_text(json.dumps({"events": [{"id": "1", "name": "Visual Container Lifecycle", "start": at(0), "end": at(500), "metrics": {"visualTitle": "Map"}}, {"id": "2", "parentId": "1", "name": "Query", "start": at(10), "end": at(210)}]}))
            self.assertEqual(tool.trace(log)["Map"], {"Visual Container Lifecycle": 500, "Query": 200})

    def test_text(self):
        tool = load(SKILL / "scripts/check_text.py")
        total, found = tool.inspect(ROOT / "sample/OpsSample")
        self.assertGreater(total, 30)
        self.assertEqual(found, [])
        self.assertGreater(tool.width("A label that is clearly much too long for one card", 13, True), 232)

    def test_assets(self):
        tool = load(SKILL / "scripts/check_assets.py")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a.png").write_bytes(b"x")
            files, _, issues = tool.check(Path(tmp))
            self.assertEqual(issues, ["a.png: not recorded"])
            entry = {"sha256": files["a.png"], "source": "s", "author": "a", "licence": "l", "redistribution": "yes"}
            lock = Path(tmp) / "assets.lock.json"
            lock.write_text(json.dumps({"a.png": entry}))
            self.assertEqual(tool.check(Path(tmp))[2], [])
            lock.write_text(json.dumps({"a.png": {**entry, "redistribution": "no"}}))
            self.assertIn("do not ship", tool.check(Path(tmp))[2][0])


class Action(unittest.TestCase):
    """Runs the function body against a stand-in for the Fabric package."""

    def setUp(self):
        class Thrown(Exception):
            def __init__(self, message, data=None):
                super().__init__(message)
        keep = lambda **_: (lambda f: f)
        fake = types.ModuleType("fabric.functions")
        fake.UserDataFunctions = lambda: types.SimpleNamespace(connection=keep, context=keep, function=keep)
        fake.UserThrownError, fake.FabricSqlConnection, fake.UserDataFunctionContext = Thrown, object, object
        package = types.ModuleType("fabric")
        package.functions = fake
        sys.modules.update({"fabric": package, "fabric.functions": fake})
        self.addCleanup(lambda: [sys.modules.pop(k, None) for k in ("fabric", "fabric.functions")])
        self.Thrown, self.run = Thrown, load(SKILL / "assets/actions/record_decision.py").record_decision

    def database(self, waiting=0):
        log = []
        cursor = types.SimpleNamespace(execute=lambda q, p=None: log.append((q, p)), fetchone=lambda: [waiting], close=lambda: log.append("closed"))
        link = types.SimpleNamespace(cursor=lambda: cursor, commit=lambda: log.append("commit"), close=lambda: None)
        return types.SimpleNamespace(connect=lambda: link), log

    def test_rules(self):
        me = types.SimpleNamespace(executing_user={"PreferredUsername": "someone"})
        db, log = self.database()
        self.assertIn("needs approval", self.run(db, me, "JFK 17:45", 25, "Protects 34 connections"))
        self.assertIn("commit", log)
        self.assertEqual(log[1][1][4], "someone")
        for args in (("JFK 17:45", 90, "Protects 34 connections"), ("", 10, "Protects 34 connections"), ("JFK 17:45", 10, "ok")):
            db, log = self.database()
            with self.assertRaises(self.Thrown):
                self.run(db, me, *args)
            self.assertEqual(log, [])
        db, log = self.database(waiting=1)
        with self.assertRaises(self.Thrown):
            self.run(db, me, "JFK 17:45", 25, "Protects 34 connections")
        self.assertNotIn("commit", log)
        self.assertIn("closed", log)


if __name__ == "__main__":
    unittest.main()
