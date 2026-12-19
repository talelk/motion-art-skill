"""Pièces communes de l'atlas : cadre gravé, cartouches, étoiles, choix et tableaux. Une seule main pour les quatre planches.

Une planche est toujours faite de deux images : le fond, avec le mouvement sans fin, que seul le thème redessine, puis un calque transparent que les choix redessinent.
DAX ignore le choix précédent : la place de départ d'une étoile est celle de la question d'avant, ou la planche au repos.
"""
import json
import math
from pathlib import Path

import kit
import native
import system
from frame import picture, slicer
from native import Native
from system import T, role, svg, words

import data

W, H = 1440, 900
TABS = ["Activités", "Opérations", "Monde", "Résultat"]
NB, MINUS = "\u00a0", "\u2212"
LOGO = json.loads((Path(data.__file__).parent / "logo.json").read_text())

CSS = (".s{font-family:Georgia,'Times New Roman',serif}.it{font-style:italic}.sc{letter-spacing:.13em}.giga{letter-spacing:-.03em}.hair{fill:none;stroke-width:.8}.r{stroke-linecap:round}"
       ".tr path{fill:none;stroke-width:.95;stroke-dasharray:100;animation:draw 2.4s cubic-bezier(.35,0,.25,1) both}.c1{fill:var(--gc)}.c2{fill:var(--mm)}.c3{fill:var(--epm)}.c4{fill:var(--gold)}.c5{fill:var(--lost)}.c6{fill:var(--ink)}")
MOTION = ("@keyframes go{from{transform:translate(var(--a))}}.go{transform:translate(var(--b));animation:go 1.9s cubic-bezier(.55,0,.15,1) both}"
          "@keyframes orbit{to{transform:rotate(360deg)}}.orbit{animation:orbit 420s linear infinite}@keyframes wink{0%,100%{opacity:1}50%{opacity:.35}}.wink{animation:wink 3.4s ease-in-out 3s infinite}"
          "@keyframes dial{from{transform:rotate(0deg)}}.dial{transform:rotate(var(--r));animation:dial 2s cubic-bezier(.5,0,.12,1) both}@keyframes beam{from{transform:translateX(-1000px)}}.beam{animation:beam 2.6s cubic-bezier(.3,0,.5,1) both}"
          "@keyframes grow{from{transform:scale(.94);opacity:0}}.grow{animation:grow 1.4s cubic-bezier(.2,.8,.2,1) both}")


def share(values, total=None):
    """Partage en étoiles entières au plus fort reste : la somme des groupes vaut toujours le total arrondi."""
    total = round(sum(values)) if total is None else total
    out = [int(v) for v in values]
    for i in sorted(range(len(values)), key=lambda i: out[i] - values[i])[:total - sum(out)]:
        out[i] += 1
    return out


def fr(v, signed=False):
    """Nombre à une décimale, écrit comme dans le rapport."""
    text = f"{abs(v):.1f}".replace(".", ",")
    return (MINUS if v < 0 else "+" if signed and v > 0 else "") + text


p = lambda x, y: f"{x:.0f}px,{y:.0f}px"
polar = lambda r, deg: (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))
path = lambda pts, close=False: "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + ("z" if close else "")


def cluster(n, pitch=5.2):
    """Amas de n étoiles, de la plus centrale à la plus lointaine : angle d'or, une étoile par unité."""
    return [polar(pitch * math.sqrt(i + (n > 1) * .35), i * 137.508) for i in range(n)]


def dots(pts, width, colour, extra=""):
    """Beaucoup de points en un seul tracé : des traits de longueur nulle à bouts ronds."""
    return f"<path class='r' d='{''.join(f'M{x:.0f} {y:.0f}h0' for x, y in pts)}' stroke-width='{width}' style='fill:none;stroke:{role(colour)}'{extra}/>"


def ring(r, colour="line", width=.8, dash="", extra=""):
    return f"<circle r='{r}' stroke-width='{width}' style='fill:none;stroke:{role(colour)}'{f' stroke-dasharray={chr(39)}{dash}{chr(39)}' if dash else ''}{extra}/>"


def limb(r, step=1):
    """Limbe gradué : une graduation par degré, une plus longue tous les dix degrés."""
    return (ring(r, "engrave", 1) + ring(r + 5, "engrave", 6, f".28 {step - .28:g}", " pathLength='360'") + ring(r + 8, "engrave", 12, f".4 {10 - .4:g}", " pathLength='360'") + ring(r + 16, "engrave", 1.4))


def curve(pts, texts, colour="ink", below=None, hollow=(), width=1.3, dashed=False):
    """Courbe de lumière : une étoile par mesure, sa valeur au-dessus. hollow : rangs calculés, dessinés vides."""
    out = f"<path class='draw' pathLength='100' stroke-dasharray='100' d='{path(pts)}' stroke-width='{width}' style='fill:none;stroke:{role(colour)}'/>" if not dashed else f"<path d='{path(pts)}' stroke-width='1' stroke-dasharray='3 3' style='fill:none;stroke:{role(colour)}'/>"
    for i, ((x, y), t) in enumerate(zip(pts, texts, strict=True)):
        out += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='4.3' style='fill:{role('canvas' if i in hollow else colour)};stroke:{role(colour)}' stroke-width='1.3'/>" + words(f"{x:.0f}", f"{y + (19 if below and i in below else -10):.0f}", t, "small", colour, True, "middle")
    return out


def star(i="e", r=2.9, halo=7.5):
    return f"<g id='{i}'><circle r='{halo}' opacity='.16'/><circle r='{r}'/><circle r='{r * .42:.1f}' style='fill:{role('core')}' opacity='.55'/></g>"


def tray(x, y, w, h, label=None):
    """Cartouche sombre sous des boutons natifs : leur texte n'a qu'une couleur pour les deux planches."""
    head = words(x, y - 9, label, "small s it", "muted") if label else ""
    return head + f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='2' style='fill:{role('tray')};stroke:{role('tray-line')}'/><rect x='{x + 3}' y='{y + 3}' width='{w - 6}' height='{h - 6}' style='fill:none;stroke:{role('tray-line')}' stroke-width='.6'/>"


def figure(x, y, w, number, title, note=None):
    """Titre d'une figure en marge : un filet double et un numéro, comme dans un livre."""
    rule = f"<path d='M{x} {y}h{w}M{x} {y + 3}h{w}' class='hair' style='stroke:{role('engrave')}' stroke-width='.8'/>"
    return rule + f"<text x='{x}' y='{y + 23}' class='title s'><tspan class='it' style='fill:{role('muted')}'>Fig. {number}</tspan><tspan dx='8'>{title}</tspan></text>" + (words(x, y + 40, note, "small", "muted") if note else "")


def frame():
    """Cadre gravé de la page, cartouche du logo, plateaux des onglets et du thème."""
    seeds = [((i * 379.7) % 1392 + 24, (i * i * 91.3 + 57) % 850 + 25) for i in range(54)]
    edge = lambda m, w, dash="", c="engrave": f"<rect x='{m}' y='{m}' width='{W - 2 * m}' height='{H - 2 * m}' style='fill:none;stroke:{role(c)}' stroke-width='{w}'{f' stroke-dasharray={chr(39)}{dash}{chr(39)}' if dash else ''}/>"
    return svg(W, H, f"<rect width='{W}' height='{H}' style='fill:{role('canvas')}'/>" + edge(10, .9) + edge(13.5, 3, "24 24", "line") + edge(17, .7) + edge(21, .5, c="line")
               + dots(seeds, 1.2, "engrave", " opacity='.4'")
               + f"<rect x='44' y='32' width='150' height='48' rx='2' style='fill:{role('cream')};stroke:{role('line')}'/><image x='51' y='34' width='134' height='44' href='data:image/png;base64,{LOGO['png']}'/>"
               + words(212, 53, "Atlas d'un groupe", "title s it") + words(212, 71, "Rapport non officiel, d'après les communiqués de Keyrus", "small", "muted")
               + tray(820, 34, 436, 44) + tray(1268, 34, 128, 44))


def row(table, key, column):
    return f"MAXX ( FILTER ( ALL ( {table} ), {table}[Clé] = {key} ), {table}[{column}] )"


TEXTS = []  # (clé, planche, ligne 1, ligne 2, phrase 1, phrase 2, phrase 3). Chaque nombre vient de data.py, jamais de la main
TEXT_COLUMNS = [(c, "string") for c in ("Clé", "L1", "L2", "S1", "S2", "S3")]


def reading(w, h, x, y, plate, key, big, unit, hue="ink", more="", variables="", size=104, gap=118):
    """Colonne de lecture : numéro de planche, réponse en deux lignes, grand chiffre, trois lignes. Le texte suit la clé."""
    up = lambda k, t: f"<g class='up' style='animation-delay:{.1 * k:.1f}s'>{t}</g>"
    body = words(x, y, plate, "cap sc", "muted") + up(1, words(x - 1, y + 46, T("__l1"), "head s")) + up(2, words(x - 1, y + 90, T("__l2"), "head s it"))
    foot = y + 90 + gap
    body += up(3, f"<text x='{x - 5}' y='{foot}' class='giga s' style='font-size:{size}px;fill:{hue if '{{' in hue else role(hue)}'>{T(big)}<tspan dx='10' class='s it' style='font-size:30px;letter-spacing:0'>{T(unit)}</tspan></text>")
    body += "".join(up(4 + i, words(x, foot + 40 + 22 * i, T(f"__s{i + 1}"), "lead", "muted" if i else "ink")) for i in range(3))
    read = "".join(f" VAR __{n} = {row('Textes', '__k', c)}" for n, c in (("l1", "L1"), ("l2", "L2"), ("s1", "S1"), ("s2", "S2"), ("s3", "S3")))
    return svg(w, h, body + more, f"{variables} VAR __k = {key}{read}")


def halves(text, width=62):
    """Une ligne si elle tient, sinon deux lignes de longueur proche."""
    if len(text) <= width:
        return [text, ""]
    cut = min((i for i, c in enumerate(text) if c == " "), key=lambda i: abs(i - len(text) * .54))
    return [text[:cut], text[cut + 1:]]


def start(b, name, grid, guids=None):
    page = kit.blank(b, name, grid, "canvas")
    picture(b, page, "Card fond", (0, 0, W, H), "Cadre de l'atlas et logo Keyrus. Rapport non officiel, d'après les communiqués de Keyrus", 0)
    return page, Native(b, page)


def finish(b, page, n):
    n.tabs((824, 38, 428, 36), len(TABS))
    kit.tabs_look(n, page, "cream", "deep", 4)
    pick(b, page, "theme", (1272, 38, 120, 36), "Theme", "Theme", system.THEMES[0], count=2, size=9)


def pick(b, page, key, at, entity, column, value=None, count=1, rows=1, size=10):
    slicer(b, page, key, at, entity, column, value, count=count, rows=rows, size=size, radius=2, gap=3)
    for e in page.visuals[-1]["visual"]["objects"]["value"]:
        if e.get("selector", {}).get("id") == "selection:selected":
            e["properties"]["fontColor"] = Native(b, page).fixed("deep")
    return page.visuals[-1]["name"]


def ledger(b, page, padding=2):
    """Tableau natif sans bande, un filet sous chaque ligne. L'en-tête garde le cartouche sombre, lisible sur les deux planches."""
    o, n = page.visuals[-1]["visual"]["objects"], Native(b, page)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("night-muted"), backColor=n.fixed("tray"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("line"), gridHorizontalWeight=b.lit("1D"), rowPadding=b.lit(f"{padding}D"))


COLORS = {"Ui surface": native.pick([], "surface"), "Ui ink": native.pick([], "ink"), "Ui muted": native.pick([], "muted"),
          "Color sens": native.pick([('SELECTEDVALUE ( Operation[Sens] ) = "Acquisitions"', "gold")], "lost"), "Color zone": native.pick([("[Croissance] < 0", "lost")], "gold")}
