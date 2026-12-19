"""Keyrus report: published figures that must reconcile, the text each scene receives, every panel in every state, native visuals and geometry. Started by test_keyrus.py."""
import itertools
import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sample/keyrus"))
import data
import report
import system

from pages import CARDS, COLORS, LOGO, NAMES as TITLES, pages

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
pick = lambda table, column, values: [{}] + [{(table, column): {v}} for v in values]
STATES = {"intelligence": pick("Activite", "Activité", [a[0] for a in data.ACTIVITIES]), "transformation": pick("Flux", "Flux", [f[0] for f in data.FLOWS]),
          "monde": pick("Zone", "Zone", data.ZONES), "résultat": pick("Lecture", "Lecture", ["Publié", "Hors plus-value"])}
of = lambda name: STATES.get(name.split()[1], [{}])
PAGES = pages(report.base, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {"keyrus": "scene"})
TOKENS = system.TOKENS["Light"]
fr = lambda v: f"{abs(v):.1f}".replace(".", ",")


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
chosen = lambda flt: next(iter(next(iter(flt.values())))) if flt else ""


def scene(name, flt):
    choice, rows = ENGINE.run(f"[{name}]", flt).split("#")
    return choice, [(n, note, kind, [float(x) for x in v]) for n, note, kind, *v in (r.split("|") for r in rows.split("~"))]


def luminance(c):
    return sum(k * (x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))))


class Sources(unittest.TestCase):
    def test_accounts_reconcile(self):
        run = subprocess.run([sys.executable, "-B", data.__file__], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)


class Scenes(unittest.TestCase):
    def test_one_point_per_thousand_euros(self):
        for flt in STATES["intelligence"]:
            choice, rows = scene("Scène intelligence", flt)
            self.assertEqual(choice, chosen(flt))
            self.assertEqual(round(sum(r[3][0] for r in rows) * 1000), 170200)
        self.assertIn("N = 170200", (ROOT / "sample/keyrus/visual/src/forms.ts").read_text())

    def test_one_filament_per_million(self):
        """The rounding of model.ts, run on the text the DAX returns."""
        _, rows = scene("Scène transformation", {})
        node = "import {units} from './sample/keyrus/visual/src/model.ts';console.log(JSON.stringify(JSON.parse(process.argv[1]).map(units)))"
        parts = [[r[3][0] for r in rows if r[2] == "base"], [-r[3][0] for r in rows if r[2] == "out"], next(r[3][1:] for r in rows if r[2] == "in")]
        stay, away, grown = json.loads(subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", node, json.dumps(parts)], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
        self.assertEqual((sum(stay), sum(away), sum(grown)), (161, 9, 9))
        self.assertAlmostEqual(sum(parts[0]), data.BASE)
        self.assertAlmostEqual(sum(parts[2]), 170.2 - data.BASE)

    def test_world_and_result(self):
        for flt in STATES["monde"]:
            choice, rows = scene("Scène monde", flt)
            self.assertEqual(choice, chosen(flt))
            self.assertEqual({r[0]: r[3][0] for r in rows}, {z: v[0] for z, v in data.ZONES.items()})
        for flt in STATES["résultat"]:
            choice, rows = scene("Scène résultat", flt)
            self.assertEqual(choice, chosen(flt) or "Publié")
            self.assertEqual([r[3] for r in rows], [[*s[5:9], s[4]] for s in data.STEPS])
            for a, b in itertools.pairwise(rows):  # each step starts where the one before ended
                if a[1] == b[1] and b[2] != "net":
                    self.assertEqual((a[3][1], a[3][3]), (b[3][0], b[3][2]))


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name in CARDS:
            for flt in of(name):
                with self.subTest(name=name, flt=flt):
                    text = ET.tostring(root := draw(name, flt), encoding="unicode")
                    self.assertNotRegex(text, r"\b(NaN|nan|None|inf)\b")
                    self.assertLessEqual(set(re.findall(r"var\(--([\w-]+)\)", text)), {*TOKENS})
                    self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 32767)
                    for e in root.iter():  # a CSS transform animation would replace the attribute
                        self.assertFalse({"rise", "wide", "pop", "up"} & set((e.get("class") or "").split()) and e.get("transform"), e.attrib)
                        for side in ("width", "height"):
                            self.assertGreaterEqual(float(e.get(side, 0)), 0)

    def test_big_numbers(self):
        for a in data.ACTIVITIES:
            self.assertIn(fr(a[2]) + "M€", words(draw("Card intelligence", {("Activite", "Activité"): {a[0]}})))
        for z, v in data.ZONES.items():
            self.assertIn(("\u2212" if v[0] < 0 else "+") + fr(v[0]) + "%", words(draw("Card monde", {("Zone", "Zone"): {z}})))
        for f in data.FLOWS:
            self.assertTrue(any(fr(f[2]) + "M€" in w for w in words(draw("Card transformation", {("Flux", "Flux"): {f[0]}}))))
        low = words(draw("Card transformation bas", {}))
        for side, sense in (("Cédées", "Cessions"), ("Acquises", "Acquisitions")):
            self.assertEqual(low[low.index(side) + 1], fr(sum(d[7] or 0 for d in data.DEALS if d[1] == sense)) + "\u00a0M€")

    def test_colors(self):
        rows = [{}, *[{("Operation", "Société"): {d[0]}} for d in data.DEALS], *STATES["monde"]]
        for name, flt in itertools.product(COLORS, rows):
            self.assertIn(ENGINE.run(f"[{name}]", flt), TOKENS.values())
        for a, b in [("ink", "surface"), ("muted", "surface"), ("muted", "canvas"), ("red-strong", "canvas"), ("violet-strong", "canvas"), ("orange", "canvas"), ("sky", "canvas"), ("night", "sky"), ("nav-muted", "white"), ("white", "night"), ("ink", "tray")]:
            hi, lo = sorted((luminance(TOKENS[a]), luminance(TOKENS[b])), reverse=True)
            self.assertGreaterEqual((hi + .05) / (lo + .05), 4.5, (a, b))

    def test_report_says_it_is_not_official(self):
        root = draw("Card fond", {})
        self.assertIn("Rapport non officiel", words(root))
        self.assertIn("data:image/png;base64," + LOGO["png"], [e.get("href") for e in root.iter(NS + "image")])
        for name in (c for c in CARDS if c.endswith(" bas")):
            self.assertTrue(any(w.startswith("Source") for w in words(draw(name, {}))), name)


class Native(unittest.TestCase):
    def test_properties_and_fields(self):
        literals = set()
        for v in (x["visual"] for p in PAGES for x in p.visuals if x["visual"]["visualType"] in {*NAMES, "advancedSlicerVisual"}):
            for part, entries in v["objects"].items():
                if v["visualType"] in NAMES:
                    known = NAMES[v["visualType"]].get(part, NAMES["container"].get(part))
                    self.assertIsNotNone(known, (v["visualType"], part))
                    for e in entries:
                        self.assertLessEqual(set(e["properties"]), set(known), (v["visualType"], part))
            literals |= set(re.findall(r"#[0-9A-Fa-f]{6}", json.dumps(v["objects"])))
        self.assertLessEqual(literals, set(TOKENS.values()))
        used = set(re.findall(r'"Property": "([^"]+)"', json.dumps([x["visual"] for p in PAGES for x in p.visuals], ensure_ascii=False)))
        self.assertLessEqual(used, {*MEASURES, *(c[0] for t in report.TABLES.values() for c in t[0])})
        for table, ms in report.MEASURES.items():
            self.assertFalse({m.casefold() for m in ms} & {c[0].casefold() for c in report.TABLES[table][0]}, table)

    def test_layout(self):
        self.assertEqual([p.name for p in PAGES], TITLES)
        for p in PAGES:
            boxes = [(v["visual"]["visualType"], *(v["position"][k] for k in ("x", "y", "width", "height"))) for v in p.visuals]
            for _, x, y, w, h in boxes:
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, x, y, w, h))
            for (_, x, y, w, h), (_, a, b, c, d) in itertools.combinations([b for b in boxes if b[0] in {*NAMES, "advancedSlicerVisual", "scene"}], 2):
                self.assertTrue(x + w <= a or a + c <= x or y + h <= b or b + d <= y, (p.name, (x, y), (a, b)))

    def test_views_match_the_visual(self):
        known = [e["value"] for e in json.loads((ROOT / "sample/keyrus/visual/capabilities.json").read_text())["objects"]["look"]["properties"]["view"]["type"]["enumeration"]]
        self.assertEqual([next(v for v in p.visuals if v["visual"]["visualType"] == "scene")["visual"]["objects"]["look"][0]["properties"]["view"]["expr"]["Literal"]["Value"].strip("'") for p in PAGES], known)


if __name__ == "__main__":
    unittest.main()
