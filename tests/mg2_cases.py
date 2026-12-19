"""Magasin Général, version 2 : chaque image dans chaque état, les quantités dessinées et les phrases. Lancé par test_mg2.py."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # ajoute sample/ au chemin

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sample/mg2"))
import report  # ajoute sample/mg au chemin

import balance
import data
import rayon
import rue
import system
import ticket
from vues import CARDS, pages

NS, NB = "{http://www.w3.org/2000/svg}", "\u00a0"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
SALES = [{}, *({("Trimestre", "Année"): {str(y)}} for y in range(2021, 2027))]
BOOKS = [{}, *({("Choix", "Exercice ticket"): {y}} for y in data.NET)]
PARK = [{}, *({("Parc", "Année parc"): {p[0]}} for p in data.PARK)]
DEBT = [{}, *({("Dette", "Fin"): {y}, ("Jours", "Jours perdus"): {d}} for y in data.DEBT for d in data.LOST)]
EVERY = [*SALES, *BOOKS[1:], *PARK[1:], *DEBT[1:]]
fr = lambda v, d=1: f"{v:,.{d}f}".replace(",", NB).replace(".", ",")
sign = lambda v, d=1: ("\u2212" if v < 0 else "+") + fr(abs(v), d)
pick = lambda flt, default: str(next(iter(next(iter(flt.values()))))) if flt else default


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
said = lambda name, flt: " ".join(words(draw(name, flt)))
wide = lambda e: float(e.get("width"))


def digits(root):
    """Les nombres en chiffres taillés, dans l'ordre du dessin."""
    out = []
    for g in root.iter(NS + "g"):
        if "stroke:var(" in g.get("style", "") and ") scale(" in g.get("transform", ""):
            used = [(float(re.search(r"translate\(([-\d.]+)", c.get("transform"))[1]), c.find(NS + "use").get("href")[2:]) for c in g]
            out.append(float("".join(d for _, d in sorted(used)).replace("c", ".")))
    return out


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name, flt in itertools.product(CARDS, EVERY):
            with self.subTest(name=name, flt=flt):
                root = draw(name, flt)
                self.assertNotRegex(ET.tostring(root, encoding="unicode"), r"NaN|nan\b|None|\binf\b|\{\{")
                for e in root.iter():
                    for k in ("width", "height", "r"):
                        if re.fullmatch(r"-?[\d.]+", e.get(k, "")):
                            self.assertGreaterEqual(float(e.get(k)), 0)

    def test_pictures_stay_short(self):
        for name, flt in itertools.product(CARDS, EVERY):
            self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 28000, (name, flt))

    def test_colours_exist(self):
        for name in CARDS:
            self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", CARDS[name])), set(system.TOKENS["Light"]), name)

    def test_no_custom_visual(self):
        folder = ROOT / "sample" / report.NAME
        self.assertFalse(list(folder.rglob("*.pbiviz*")))
        kinds = {json.loads(f.read_text(encoding="utf-8"))["visual"]["visualType"] for f in folder.rglob("visual.json")}
        self.assertLessEqual(kinds, {"image", "tableEx", "advancedSlicerVisual", "pageNavigator"})

    def test_pages(self):
        made = pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})
        self.assertEqual(len(made), 4)
        for p in made:
            self.assertLessEqual(len(p.visuals), 14)


class Shelf(unittest.TestCase):
    def test_goods(self):
        """Deux articles l'un sur l'autre : la largeur vaut la vente, 25 millions par article."""
        for flt in SALES:
            found = [wide(r) for r in draw("Card rayon", flt).iter(NS + "rect") if (r.get("fill") or "").startswith("url(#p")]
            self.assertEqual(len(found), len(data.QUARTERS))
            for w, (q, v) in zip(found, data.QUARTERS.items(), strict=True):
                self.assertAlmostEqual(w / rayon.TILE * 2 * rayon.PER, v[0] / 1000, delta=.1, msg=q)

    def test_summer_is_the_fullest(self):
        for y in range(2021, 2027):
            found = {q[-1]: v[0] for q, v in data.QUARTERS.items() if q.startswith(str(y))}
            self.assertEqual(max(found, key=found.get), "3")

    def test_title(self):
        q = {k: v[0] for k, v in data.QUARTERS.items()}
        for y in range(2022, 2027):
            mine = [k for k in q if k.startswith(str(y))]
            up = sum(q[k] > q[f"{y - 1}{k[4:]}"] for k in mine)
            text = said("Card rayon", {("Trimestre", "Année"): {str(y)}})
            self.assertIn(f"Les {up} trimestres" if up == len(mine) else f"{up} trimestres sur {len(mine)}", text)
            self.assertIn(f"ceux de {y - 1}", text)

    def test_bag(self):
        for flt in SALES:
            y = int(pick(flt, "2025"))
            now = sum(v[0] for q, v in data.QUARTERS.items() if q.startswith(str(y)))
            before = data.SALES["2020"] if y == 2021 else sum(QUARTER[0] for k, QUARTER in data.QUARTERS.items() if k.startswith(str(y - 1)) and f"{y}{k[4:]}" in data.QUARTERS)
            root = draw("Card sac", flt)
            self.assertEqual(digits(root), [round(now / 1000 + 1e-9, 1)])
            self.assertIn(sign(100 * (now / before - 1)), " ".join(words(root)))
            top = min(float(m[1]) for g in root.iter(NS + "g") if (m := re.fullmatch(rf"translate\({rayon.CX} ([\d.]+)\)", g.get("transform", ""))))
            self.assertAlmostEqual((rayon.FLOOR - top) / rayon.PX, now / 1000, delta=.1)


class Receipt(unittest.TestCase):
    def test_lines_make_the_total(self):
        for flt in BOOKS:
            y = pick(flt, "2024")
            root = draw("Card ticket", flt)
            text = words(root)
            lines = digits(root) + [float(text[text.index(p) + 1].replace(",", ".")) for p in ticket.POSTS[1:]]
            net = round(100 * data.ACCOUNTS.get(y, data.NOTICE_2025)["net"] / data.ACCOUNTS.get(y, data.NOTICE_2025)["ventes"], 2)
            self.assertAlmostEqual(sum(lines), 100 - net, places=6)
            for v, p in zip(lines, data.posts(y), strict=True):
                self.assertAlmostEqual(v, 100 * p / data.ACCOUNTS.get(y, data.NOTICE_2025)["ventes"], delta=.0151)
            self.assertIn("Il manque" if net < 0 else "Il reste", text)
            self.assertIn(f"{fr(abs(net), 2)}{NB}DT", text)
            self.assertEqual(digits(draw("Card reste", flt)), [abs(net)])

    def test_bars(self):
        """Cent barres, une par dinar, et les rouges seulement pour une perte."""
        for flt in BOOKS:
            y = pick(flt, "2024")
            a = data.ACCOUNTS.get(y, data.NOTICE_2025)
            lost = max(0, -round(100 * a["net"] / a["ventes"], 2))
            bars = [r for r in draw("Card ticket", flt).iter(NS + "rect") if r.get("x") == "24"]
            red = [wide(r) / 146 for r in bars if "--red)" in r.get("style")]
            self.assertEqual(len(bars) - len(red), 100)
            self.assertAlmostEqual(sum(red), lost, delta=.01)
            kept = [wide(r) / 146 for r in draw("Card ticket", flt).iter(NS + "rect") if r.get("style") == "fill:var(--green)"]
            self.assertAlmostEqual(sum(kept), max(0, round(100 * a["net"] / a["ventes"], 2)), delta=.01)

    def test_gaps(self):
        for y in ("2023", "2024", "2025"):
            found = [float(t.replace("\u2212", "-").replace(",", ".")) for t in words(draw("Card écarts", {("Choix", "Exercice ticket"): {y}})) if re.fullmatch(r"[+\u2212][\d,]+", t)]
            last = re.search(r"change de ([+\u2212][\d,]+)", said("Card écarts", {("Choix", "Exercice ticket"): {y}}))[1]
            self.assertAlmostEqual(sum(found), -float(last.replace("\u2212", "-").replace(",", ".")), places=6)


class Street(unittest.TestCase):
    def test_count(self):
        """Les cent une petites façades et les grandes ouvertes font le parc publié."""
        small = sum((u.get("href") or "").startswith("#s") for u in draw("Fond rue", {}).iter(NS + "use"))
        for flt in PARK:
            row = next(p for p in data.PARK if p[0] == pick(flt, "2025"))
            root = draw("Card rue", flt)
            text = words(root)
            closed = sum(t.lower().startswith("fermé en") for t in text)
            self.assertEqual(small + 6 - closed - text.count("pas encore ouvert"), row[1])
            self.assertEqual(digits(root), [row[1]])
            self.assertIn(f"{round(row[5] * 1000 / row[1] / row[4]):,}".replace(",", NB), " ".join(text))

    def test_team_and_crates(self):
        for flt in PARK:
            row = next(p for p in data.PARK if p[0] == pick(flt, "2025"))
            people = sum(wide(s) / 26 for s in draw("Card équipe", flt).iter(NS + "svg") if s.get("height") == "52")
            self.assertAlmostEqual(people, round(row[2] / row[1], 1), delta=.01)
            crates = sum(wide(s) / rue.CW for s in draw("Card cagettes", flt).iter(NS + "svg") if s.get("height") == str(rue.CH))
            self.assertAlmostEqual(crates * 5000, sum(round(p[5] * 1000 / p[1] / p[4]) for p in data.PARK), delta=10)


class Scale(unittest.TestCase):
    def test_load(self):
        for flt in DEBT:
            y = str(next(iter(flt["Dette", "Fin"]))) if flt else "2025"
            bank, owed = ((data.DEBT[y]["emprunts"] + data.DEBT[y]["concours"]) / 1000, data.DEBT[y]["fournisseurs"] / 1000)
            root = draw("Card balance", flt)
            size = lambda k, root=root: sum(wide(s) for s in root.iter(NS + "svg") if s is not root and any(u.get("href") == k for u in s.iter(NS + "use"))) / balance.IW * 10
            self.assertAlmostEqual(size("#sac"), bank, delta=.2)
            self.assertAlmostEqual(size("#cag"), owed, delta=.2)
            self.assertEqual(digits(root), [float(f"{bank:.1f}"), float(f"{owed:.1f}")])
            text = " ".join(words(root))
            self.assertIn(f"{fr(max(owed, bank) / min(owed, bank))} fois plus " + ("à ses fournisseurs" if owed > bank else "à ses banques"), text)
            if y != "2022":
                b0, f0 = ((data.DEBT["2022"]["emprunts"] + data.DEBT["2022"]["concours"]) / 1000, data.DEBT["2022"]["fournisseurs"] / 1000)
                self.assertIn(sign(round(bank, 1) - round(b0, 1)), text)
                self.assertIn(sign(round(owed, 1) - round(f0, 1)), text)

    def test_terms(self):
        """Ce qui quitte un plateau arrive sur l'autre, et le calcul ne se montre que sur 2025."""
        a_day = data.COST * data.TTC / 360 / 1000
        cost = data.CHARGES / sum(data.DEBT[y][k] / 2 for y in ("2024", "2025") for k in ("emprunts", "concours"))
        for flt in DEBT[1:]:
            (y,), (d,) = flt.values()
            root, card = draw("Card balance", flt), draw("Card délais", flt)
            dashed = lambda c, root=root: sum(wide(r) for r in root.iter(NS + "rect") if f"stroke:var(--{c})" in r.get("style", "")) / (balance.IW - 2) * 10
            for c in ("red", "blue-strong"):
                self.assertAlmostEqual(dashed(c), round(d * a_day, 1) if y == "2025" else 0, delta=.2)
            self.assertEqual(digits(card), [round(d * a_day, 1), round(d * a_day * cost, 1)])
            self.assertIn("n'y suffirait pas" if d >= 15 else "Coupé dans le bénéfice", " ".join(words(card)))
            self.assertIn("porte sur 2025" if y != "2025" else f"{d} jours de délai en moins", " ".join(words(root)))


if __name__ == "__main__":
    unittest.main()
