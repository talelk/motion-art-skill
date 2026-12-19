"""Pièces communes : le plâtre, l'entrelacs doré, les tesselles et l'avion vu de dessus. Une seule main pour les quatre pages.

Une pièce pleine existe. Une pièce en contour est prévue. Le rouge et la lie de vin sont le parc, l'or la livraison annoncée, le vert la Coupe du monde, le bleu 2037.
"""
import json
import math
from pathlib import Path

import native
from frame import picture, slicer
from native import Native
from system import BLEED, T, role, svg, words


W, H = 1440, 900
TABS = ["Le plan", "La cadence", "Le réseau", "Les recettes"]
NB = "\u00a0"
LOGO = json.loads((Path(__file__).parent / "logo.json").read_text())
LOCALE = "fr-FR"

CSS = (".giga,.huge{letter-spacing:-.045em;font-variant-numeric:tabular-nums}.head{letter-spacing:-.025em}.k{fill:none;stroke-linejoin:round}.hl{paint-order:stroke;stroke:var(--canvas);stroke-width:4px;stroke-linejoin:round}")
MOTION = ("@keyframes orbit{to{transform:rotate(360deg)}}.orbit{animation:orbit 240s linear infinite}.back{animation:orbit 300s linear infinite reverse}"
          "@keyframes lay{from{transform:rotate(-46deg) scale(.72);opacity:0}}.lay{animation:lay 1.25s cubic-bezier(.2,.8,.2,1) both}"
          "@keyframes out{from{transform:translateY(var(--u));opacity:0}12%{opacity:1}86%{opacity:1}to{transform:translateY(var(--v));opacity:0}}.out{animation:out 9s linear infinite both}"
          "@keyframes drift{from{transform:translateX(-40px)}to{transform:translateX(60px)}}.drift{animation:drift 26s ease-in-out infinite alternate}"
          "@keyframes seat{from{transform:scale(0)}}.seat{transform-box:fill-box;transform-origin:50% 50%;animation:seat .45s cubic-bezier(.3,1.5,.5,1) both}")

whole = lambda e: f'FORMAT ( {e}, "#,0", "{LOCALE}" )'
one = lambda e: f'FORMAT ( {e}, "#,0.0", "{LOCALE}" )'

# Avion vu de dessus, nez vers le haut, 28 de long et 26 d'envergure
PLANE = "M0-14C1.5-12.4 1.9-9.6 1.9-6.600V-3.400L13 4.400V7L1.900 3.800L1.400 9.400L5 12.200V13.800L0 12.600L-5 13.800V12.200L-1.400 9.400L-1.900 3.800L-13 7V4.400L-1.900-3.400V-6.600C-1.900-9.600-1.500-12.400 0-14Z".replace("00", "").replace("M0-14C1.5-12.4 1.9-9.6 1.9-6.6", "M0-14C1.5-12.4 1.9-9.6 1.9-6.6")
DIAMOND = "M0-4.600L4.600 0L0 4.600L-4.600 0Z".replace("00", "")


def khatam(r, inner=.765, n=8, turn=0):
    """Étoile à huit branches du zellige, deux carrés croisés."""
    pts = [((r if i % 2 == 0 else r * inner), math.pi * i / n + turn) for i in range(2 * n)]
    return "M" + "L".join(f"{k * math.sin(a):.1f} {-k * math.cos(a):.1f}" for k, a in pts) + "Z"


def girih(r, n, step, colour="strap", width=1, opacity=.5, extra=""):
    """Entrelacs : le polygone étoilé {n/step} inscrit dans un cercle, tracé d'un seul trait par boucle."""
    loops, left = [], set(range(n))
    while left:
        start = k = min(left)
        pts = []
        while k in left:
            left.remove(k)
            a = 2 * math.pi * k / n
            pts.append(f"{r * math.sin(a):.1f} {-r * math.cos(a):.1f}")
            k = (k + step) % n
        loops.append("M" + "L".join(pts) + "Z")
        assert k == start
    return f"<path class='k' d='{''.join(loops)}' stroke-width='{width}' opacity='{opacity}' style='stroke:{role(colour)}'{extra}/>"


def tray(x, y, w, h, label=None):
    """Plateau sombre sous des boutons natifs, dont le texte n'a qu'une couleur pour les deux thèmes."""
    return (words(x + 2, y - 9, label, "small", "muted", True) if label else "") + f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' style='fill:{role('tray')}'/>"


def frame():
    """Plâtre, drapeau rouge de la marque, plateaux des onglets et du thème."""
    mark = "".join(f"<path d='{d}' style='fill:{f}'/>" for f, d in LOGO["paths"][1:])
    gems = lambda start, hue, o: f"<g style='fill:{role(hue)}' opacity='{o}'>" + "".join(f"<use href='#f' x='{8 + 12 * i}'/>" for i in range(start, 119, 4)) + "</g>"
    frieze = f"<defs><path id='f' d='{DIAMOND}' transform='translate(0 4)'/></defs>" + gems(0, "red", .9) + gems(1, "strap", .5) + gems(2, "green", .8) + gems(3, "strap", .5)
    return svg(W, H, f"<rect width='{W}' height='{H}' style='fill:{role('canvas')}'/>{frieze}"
               + f"<path d='M44 0H142V84L93 72L44 84Z' style='fill:#C20831'/><g transform='translate(47 5) scale(1.15)'>{mark}</g>"
               + words(160, 38, "Plan 2037", "title") + words(160, 57, "Maquette non officielle, chiffres publiés, lus le 19 décembre 2026", "cap", "muted")
               + tray(560, 22, 480, 44) + tray(1256, 22, 140, 44))


def key(x, y, colour, text, solid=True):
    """Une entrée de légende : un avion plein, ou en contour."""
    look = f"fill:{role(colour)}" if solid else f"fill:{role(colour + '-soft')};stroke:{role(colour)}"
    return f"<path d='{PLANE}' transform='translate({x} {y - 4}) scale(.62)' stroke-width='1.8' style='{look}'/>" + words(x + 14, y, text, "small", "muted")


def start(b, name, grid):
    import kit
    page = kit.blank(b, name, grid, "canvas")
    picture(b, page, "Card fond", (0, 0, W, H), "Fond de page et logo Royal Air Maroc. Maquette non officielle", 0)
    return page


def finish(b, page):
    import kit
    import system
    n = Native(b, page)
    n.tabs((564, 26, 472, 36), len(TABS))
    kit.tabs_look(n, page, "n-amber", "night", 20)
    pick(b, page, "theme", (1260, 26, 132, 36), "Theme", "Theme", system.THEMES[0], count=2, size=9)


def pick(b, page, key, at, entity, column, value=None, count=1, rows=1, size=10):
    slicer(b, page, key, at, entity, column, value, count=count, rows=rows, size=size, radius=8, gap=3)
    for e in page.visuals[-1]["visual"]["objects"]["value"]:
        if e.get("selector", {}).get("id") == "selection:selected":
            e["properties"]["fontColor"] = Native(b, page).fixed("night")
    return page.visuals[-1]["name"]


def ledger(b, page, padding=4):
    """Tableau natif sans bande, un filet sous chaque ligne. L'en-tête garde un plateau sombre, lisible sur les deux thèmes."""
    o, n = page.visuals[-1]["visual"]["objects"], Native(b, page)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("night-muted"), backColor=n.fixed("tray"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("subtle"), gridHorizontalWeight=b.lit("1D"), rowPadding=b.lit(f"{padding}D"))


def answer(w, h, lines, more="", variables="", size="head", gap=40):
    """La réponse, une ligne après l'autre. lines : texte DAX et couleur."""
    body = "".join(f"<g class='up' style='animation-delay:{.12 * i:.2f}s'>{words(0, 32 + gap * i, T(t), size, c)}</g>" for i, (t, c) in enumerate(lines))
    return svg(w, h, body + more, variables, BLEED)


COLORS = {"Ui surface": native.pick([], "canvas"), "Ui ink": native.pick([], "ink"), "Ui muted": native.pick([], "muted")}
