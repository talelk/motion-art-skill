"""BNET fibre, version 2: every picture in every state, the drawn quantities, the sentences and the layout. Run by test_bnet2.py."""
import itertools
import json
import math
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "sample/bnet2"), str(ROOT / "powerbi-motion/scripts")]
import check_design
import report  # adds sample/bnet to the path

import cablecut
import data
import screens
import splice
import street
import system

NS = "{http://www.w3.org/2000/svg}"
CARDS, COLORS, LIGHT = screens.CARDS, screens.COLORS, system.TOKENS["Light"]
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
QUARTER = [{("Quarters", "Quarter"): {q}} for q in data.QUARTERS]
TOWN = [{**q, **o} for q in [{}, *QUARTER] for o in [{}, *({("Subscriptions", "Operator"): {o}} for o in data.OPERATORS)]]
YEAR = [{}, *({("Speeds", "Year"): {y}} for y in data.SPEEDS)]
RATE = [{}, *({("Rates", "Rate"): {r}} for r, _ in data.RATES)]
BY_PAGE = dict(zip(report.glass.NAMES, (TOWN, [{}, *QUARTER], YEAR, RATE), strict=True))
PAGES = screens.pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})


def shown(page):
    return re.findall(r'"Property": "(Card [^"]+)"', json.dumps([v["visual"] for v in page.visuals], ensure_ascii=False))


EVERY = [(name, flt) for p in PAGES for name in shown(p) for flt in BY_PAGE[p.name]]


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


bare = lambda s: s.replace("\u2066", "").replace("\u2069", "")
texts = lambda root: [bare("".join(t.itertext())) for t in root.iter(NS + "text")]
said = lambda name, flt: " | ".join(texts(draw(name, flt)))
value = lambda measure, flt: ENGINE.run(f"[{measure}]", flt)
half_up = lambda v: math.floor(v + .5)
classes = lambda name, flt: [(u.get("class") or "").split() for u in draw(name, flt).iter(NS + "use")]


def quarter_of(flt):
    return data.QUARTERS.index(next(iter(flt.get(("Quarters", "Quarter"), {"2026 Q2"}))))


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name, flt in EVERY:
            with self.subTest(name=name, flt=flt):
                root = draw(name, flt)
                text = ET.tostring(root, encoding="unicode")
                self.assertNotRegex(text, r"NaN|nan\b|None|\binf\b")
                ids = re.findall(r' id="([^"]+)"', text)
                self.assertEqual(len(ids), len(set(ids)))
                self.assertLessEqual(set(re.findall(r'(?:href="#|url\(#)([^")]+)', text)), set(ids))
                for e in root.iter():
                    moving = {"rise", "wide", "grow", "pop", "up", "sprout"} & set((e.get("class") or "").split())
                    self.assertFalse(moving and e.get("transform"), e.attrib)  # a CSS transform animation would replace the attribute
                    for side in ("width", "height", "r", "stroke-width"):
                        self.assertGreaterEqual(float(str(e.get(side, 0)).rstrip("%")), 0, e.attrib)

    def test_pictures_stay_short(self):
        longest = max((len(ENGINE.run(f"[{name}]", flt)), name) for name, flt in EVERY)
        self.assertLess(longest[0], 28000, longest)

    def test_roles(self):
        own = {"f", "s", "r", "o", "c", "l", "b", "g", "in"}  # set by the classes of one house, one sleeve or one core
        for name in CARDS:
            self.assertLessEqual(set(re.findall(r"var\(--([\w-]+)\)", CARDS[name])) - own, set(LIGHT), name)
        for name, flt in itertools.product(COLORS, [{}, *TOWN, *YEAR, *RATE]):
            self.assertIn(ENGINE.run(f"[{name}]", flt), LIGHT.values())

    def test_text_is_readable(self):
        for a, b in [("ink", "surface"), ("muted", "surface"), ("muted", "dusk"), ("muted", "soil"), ("coral", "surface"), ("mint", "surface"), ("amber", "surface"), ("deep", "amber"), ("ink", "tray")]:
            self.assertGreaterEqual(check_design.contrast(LIGHT[a], LIGHT[b]), 4.5, (a, b))


class Arabic(unittest.TestCase):
    def test_letters_stay_joined(self):
        self.assertNotIn("letter-spacing", MEASURES["Desk style"])
        self.assertIn("direction:rtl", MEASURES["Desk style"])

    def test_percent_keeps_its_side(self):
        for name, flt in EVERY:
            for t in draw(name, flt).iter(NS + "text"):
                s = "".join(t.itertext())
                if re.search(r"[\u0600-\u06ff]", s):
                    self.assertNotRegex(re.sub("\u2066[^\u2069]*\u2069", "", s), r"\d%|\d Q\d", s)


class Scale(unittest.TestCase):
    """Each mark is worth the unit printed beside it."""

    def test_houses(self):
        for flt in TOWN:
            i, who = quarter_of(flt), flt.get(("Subscriptions", "Operator"))
            homes = sum(row[i] for o, row in zip(data.OPERATORS, data.HOMES, strict=True) if not who or o in who)
            want = half_up(100 * homes / data.HOUSEHOLDS)
            drawn = classes("Card street", flt)
            self.assertEqual(len(drawn), 100)
            self.assertEqual(sum("lit" in c for c in drawn), want, flt)
            self.assertEqual(texts(draw("Card street words", flt))[0], str(want), flt)

    def test_houses_show_their_operator(self):
        for k, o in enumerate(data.OPERATORS, 1):
            lit = {c[1] for c in classes("Card street", {("Subscriptions", "Operator"): {o}}) if "lit" in c}
            self.assertEqual(lit, {f"h{k}"})

    def test_tube(self):
        for flt in TOWN:
            i = quarter_of(flt)
            bands = [float(r.get("height")) for r in draw("Card street", flt).iter(NS + "rect") if r.get("x") == "0" and r.get("width") == "1440" and r.get("fill-opacity") in ("1", ".16")]
            lines = [h[i] + b[i] for h, b in zip(data.HOMES, data.BUSINESS, strict=True)]
            self.assertEqual(len(bands), 4)
            for a, v in zip(bands, lines, strict=True):
                self.assertAlmostEqual(a, street.THICK * v / sum(lines), delta=.02)

    def test_strands(self):
        for flt in [{}, *QUARTER]:
            root, tb = draw("Card lamp", flt), data.TRAFFIC[quarter_of(flt)]
            self.assertEqual(len([u for u in root.iter(NS + "use")]), half_up(tb / data.PB))
            self.assertEqual(sum((p.get("d") or "").count("M") for p in root.iter(NS + "path")), half_up(tb / data.PB))

    def test_cores(self):
        for flt in YEAR:
            row = data.SPEEDS[next(iter(flt.get(("Speeds", "Year"), {2024})))]
            drawn = [c[0] for c in classes("Card cores", flt)]
            self.assertEqual([drawn.count(f"t{i}") for i in range(1, 6)], list(row), flt)
            self.assertEqual(drawn.count("t0"), 100 - sum(row))

    def test_wires_end_on_their_core(self):
        """Each wire ends on a core of its own speed, and the ends go down the page like the labels."""
        t = math.radians(cablecut.TILT)
        for year, row in data.SPEEDS.items():
            ends = [r for r in cablecut.TABLES["Wires"][1] if r[1] == year]
            self.assertEqual([r[2] for r in ends], [i for i, v in enumerate(row, 1) if v])
            for _, _, rank, x, y in ends:
                done = sum(row[:rank - 1])
                group = cablecut.CORES[done:done + row[rank - 1]]
                self.assertTrue(any(abs(cablecut.CX + c[2] * cablecut.FLAT * math.cos(t) - c[3] * math.sin(t) - x) < 1 and abs(cablecut.CY + c[2] * cablecut.FLAT * math.sin(t) + c[3] * math.cos(t) - y) < 1 for c in group), (year, rank))
            self.assertEqual([r[4] for r in ends], sorted(r[4] for r in ends), year)

    def test_sleeves(self):
        for flt in RATE:
            rate = dict(data.RATES)[next(iter(flt.get(("Rates", "Rate"), {"98.2%"})))]
            drawn = classes("Card sleeves", flt)
            self.assertEqual(len(drawn), 136)
            self.assertEqual(sum("sb" in c for c in drawn), half_up(data.INSTALLS * (1 - rate) / splice.UNIT), flt)

    def test_thousand(self):
        for flt in RATE:
            rate = dict(data.RATES)[next(iter(flt.get(("Rates", "Rate"), {"98.2%"})))]
            area = sum(float(r.get("width")) * float(r.get("height")) for r in draw("Card tray words", flt).iter(NS + "rect") if r.get("fill") == "url(#bad)") / splice.G ** 2
            self.assertAlmostEqual(area, round(1000 * (1 - rate)), places=6)


class Story(unittest.TestCase):
    def test_town(self):
        for flt in TOWN:
            text, who = said("Card street words", flt), flt.get(("Subscriptions", "Operator"))
            q = data.QUARTERS[quarter_of(flt)]
            one = {**flt, ("Quarters", "Quarter"): {q}}  # a cleared slicer reads the last quarter
            self.assertIn(f"المنازل {value('Homes', one):,}، والأعمال {value('Business', one):,}، في {q}", text)
            self.assertIn(f"لكل 100 أسرة: {next(iter(who))}" if who else "لكل 100 أسرة في البحرين", text)
            count = int(text.split(" | ")[0])
            self.assertIn("اشتراكاً منزلياً" if count > 10 else "اشتراكات منزلية", text)  # the counted noun changes at eleven

    def test_net_additions(self):
        for flt in TOWN:
            who = flt.get(("Subscriptions", "Operator"))
            lines = [sum(h[i] + b[i] for o, h, b in zip(data.OPERATORS, data.HOMES, data.BUSINESS, strict=True) if not who or o in who) for i in range(9)]
            text = texts(draw("Card street words", flt))
            at = text.index("أول ربع منشور")
            self.assertEqual([re.sub("[+,]", "", t) for t in text[at + 1:at + 9]], [str(b - a) for a, b in itertools.pairwise(lines)], flt)

    def test_best_of_the_year(self):
        for flt in QUARTER:
            i, text = quarter_of(flt), said("Card street words", flt)
            if i < 4:
                self.assertIn("لا مقارنة سنوية قبل 2025 Q2", text)
                continue
            gain = {o: h[i] + b[i] - h[i - 4] - b[i - 4] for o, h, b in zip(data.OPERATORS, data.HOMES, data.BUSINESS, strict=True)}
            best = max(gain, key=gain.get)
            self.assertIn(f"الأكثر نمواً خلال سنة: {best}، +{gain[best]:,}", text)

    def test_traffic(self):
        self.assertIn("الحركة زادت 40% منذ 2024 Q2، والاشتراكات 5%.", said("Card lamp words", QUARTER[-1]))
        for flt in QUARTER:
            text, i = said("Card lamp words", flt), quarter_of(flt)
            self.assertTrue(text.startswith(str(data.TRAFFIC[i])))
            self.assertIn(f"نصيب الاشتراك الواحد {value('Monthly GB per line', flt):.0f} جيجابايت", text)
            self.assertEqual("نقطة المقارنة" in text, i == 0)
            self.assertEqual("أضيف منذ" in text, i > 0)
            if i:
                self.assertIn(f"| {data.TRAFFIC[i] - 290} بيتابايت |", text + " |")

    def test_speeds(self):
        for flt in YEAR:
            year = next(iter(flt.get(("Speeds", "Year"), {2024})))
            row, text = data.SPEEDS[year], said("Card cable words", flt)
            self.assertTrue(text.startswith(f"{100 - row[4]}% |"))
            self.assertAlmostEqual(value("Fast share", flt or YEAR[-1]), 1 - row[4] / 100)
            self.assertIn(f"فئات السرعة في {year}", text)
            self.assertEqual("فرق التدوير" in text, sum(row) < 100)
            self.assertEqual("صفر بعد التدوير" in text, row[0] + row[1] == 0)

    def test_visits(self):
        """The printed difference is the difference of the printed values."""
        worst = half_up(data.INSTALLS * .05)
        for flt in RATE[1:]:
            (name,), text = flt["Rates", "Rate"], said("Card tray words", flt)
            visits = half_up(data.INSTALLS * (1 - dict(data.RATES)[name]))
            self.assertTrue(text.startswith(f"{visits:,} |"))
            self.assertIn(f"عند نجاح {name} من أول زيارة", text)
            self.assertEqual("كما أعلنت بي نت" in text, name == "98.2%")
            self.assertEqual(value("Saved visits", flt), worst - visits)
            self.assertIn(f"أقل بمقدار {worst - visits:,} " if visits < worst else "أدنى نسبة في القائمة", text)

    def test_default_is_the_latest(self):
        for name, last in (("Card tray words", RATE[-1]), ("Card cable words", YEAR[-1]), ("Card lamp words", QUARTER[-1]), ("Card street words", QUARTER[-1])):
            self.assertEqual(texts(draw(name, {})), texts(draw(name, last)), name)


class Project(unittest.TestCase):
    def test_names(self):
        columns = {c for t in report.TABLES.values() for c, _ in t[0]}
        for v in (x["visual"] for p in PAGES for x in p.visuals):
            for part, entries in v.get("objects", {}).items() if v["visualType"] in NAMES else ():
                known = NAMES[v["visualType"]].get(part, NAMES["container"].get(part))
                self.assertIsNotNone(known, (v["visualType"], part))
                for e in entries:
                    self.assertLessEqual(set(e["properties"]), set(known), (v["visualType"], part))
        self.assertLessEqual(set(re.findall(r'"Property": "([^"]+)"', json.dumps([x["visual"] for p in PAGES for x in p.visuals], ensure_ascii=False))), {*MEASURES, *columns})

    def test_layout(self):
        for p in PAGES:
            for v in p.visuals:
                x, y, w, h = (v["position"][k] for k in ("x", "y", "width", "height"))
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, v["name"]))
            self.assertLessEqual(len(p.visuals), 14, p.name)

    def test_only_the_slicers_filter(self):
        """A click on a row would otherwise change a picture whose sentence names another choice."""
        for p in PAGES:
            kinds = {v["name"]: v["visual"]["visualType"] for v in p.visuals}
            for a in (n for n, k in kinds.items() if k == "tableEx"):
                self.assertLessEqual({(a, z) for z, k in kinds.items() if z != a and k != "pageNavigator"}, {tuple(i) for i in p.interactions}, p.name)

    def test_opens_on_the_right(self):
        root = ROOT / "sample/BnetFibreV2/BnetFibreV2.Report/definition/pages"
        book = json.loads((root / "pages.json").read_text())
        pages = [json.loads((root / i / "page.json").read_text()) for i in book["pageOrder"]]
        self.assertEqual([p["displayName"] for p in pages if "visibility" not in p], report.glass.NAMES[::-1])
        self.assertEqual(book["activePageName"], book["pageOrder"][-1])

    def test_native(self):
        self.assertEqual({v["visual"]["visualType"] for p in PAGES for v in p.visuals}, {"image", "advancedSlicerVisual", "pageNavigator", "tableEx"})
        self.assertFalse((ROOT / "sample/BnetFibreV2/BnetFibreV2.Report/CustomVisuals").exists())

    def test_written_project(self):
        found = check_design.inspect(ROOT / "sample/BnetFibreV2", [ROOT / "sample/BnetFibre"])
        self.assertEqual([f for f in found if f.level != "HINT" or "layout" in f.words], [])


if __name__ == "__main__":
    unittest.main()
