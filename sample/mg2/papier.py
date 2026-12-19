"""La main du rapport : papier découpé, une lumière en haut à gauche, une ombre en bas à droite, des chiffres taillés aux ciseaux.

Les fonds que rien ne redessine ont une ombre floue (SHADOW). Les images qu'un choix redessine n'ont que des copies décalées, sans filtre.
"""
import json
from pathlib import Path

import system
from system import N, RADIUS, S, box, role, svg, words

LOGO = json.loads((Path(__file__).resolve().parents[1] / "mg/logo.json").read_text())
W, H, NB, Q = 1440, 900, "\u00a0", chr(34)
num = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "#,0", "en-US" ), ",", "{NB}" )'
one = lambda e: f'SUBSTITUTE ( SUBSTITUTE ( FORMAT ( {e}, "#,0.0", "en-US" ), ",", "{NB}" ), ".", "," )'
two = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "0.00", "en-US" ), ".", "," )'
signed = lambda e, shape=one: f'IF ( {e} < 0, "\u2212", "+" ) & {shape(f"ABS ( {e} )")}'
FR = lambda v, d=1: f"{v:,.{d}f}".replace(",", NB).replace(".", ",")

system.add_motion("@keyframes drop{from{transform:translateY(-26px);opacity:0}}@keyframes print{from{transform:translateY(-800px)}}@keyframes sway{50%{transform:rotate(2.4deg)}}@keyframes drift{50%{transform:translateX(46px)}}"
                  "@keyframes stamp{from{transform:scale(2.2);opacity:0}}@keyframes slide{from{transform:translateX(-60px);opacity:0}}@keyframes unroll{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}"
                  ".drop{animation:drop .55s cubic-bezier(.3,1.4,.5,1) both}.print{animation:print 2.4s steps(40) both}.sway{transform-box:fill-box;transform-origin:50% 0;animation:sway 5s ease-in-out infinite}.drift{animation:drift 16s ease-in-out infinite}"
                  ".stamp{transform-box:fill-box;transform-origin:50% 50%;animation:stamp .35s cubic-bezier(.3,1.3,.5,1) both}.slide{animation:slide .5s cubic-bezier(.2,.9,.25,1) both}.unroll{animation:unroll .9s cubic-bezier(.3,.7,.3,1) both}")

SHADOW = ("<filter id='o' x='-20%' y='-20%' width='150%' height='150%' color-interpolation-filters='sRGB'><feDropShadow dx='3' dy='5' stdDeviation='3.5' flood-color='#17264D' flood-opacity='.24'/></filter>"
          "<filter id='o1' x='-20%' y='-20%' width='150%' height='150%' color-interpolation-filters='sRGB'><feDropShadow dx='1.5' dy='2.5' stdDeviation='1.4' flood-color='#17264D' flood-opacity='.26'/></filter>"
          "<filter id='grain'><feTurbulence type='fractalNoise' baseFrequency='.75' numOctaves='3'/><feColorMatrix values='0 0 0 0 .09 0 0 0 0 .15 0 0 0 0 .3 0 0 0 .55 -.2'/></filter>").replace("#", "#")
GRAIN = f"<rect width='{W}' height='{H}' filter='url(#grain)' opacity='.22'/>"
fill = lambda c: f"style='fill:{c if '{{' in c else role(c)}'"
cut = lambda d, c, extra="": f"<path d='{d}' {fill(c)} {extra}/>"  # une feuille, sans ombre
late = lambda s: f"style='animation-delay:{s:.2f}s'"


def paper(d, c, dx=3, dy=5, dark=.13):
    """Une feuille et son ombre, sans filtre : deux copies décalées."""
    return f"<path d='{d}' transform='translate({dx} {dy})' {fill('shade')} opacity='{dark}'/><path d='{d}' transform='translate({dx / 2:g} {dy / 2:g})' {fill('shade')} opacity='{dark}'/>{cut(d, c)}"


def sheet(d, c, deep=True):
    """Une feuille d'un fond fixe, avec son ombre floue."""
    return cut(d, c, f"filter='url(#{'o' if deep else 'o1'})'")


rect = lambda x, y, w, h, r=4: f"M{x + r} {y}h{w - 2 * r}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r}a{r} {r} 0 0 1 {-r} {r}h{2 * r - w}a{r} {r} 0 0 1 {-r} {-r}v{2 * r - h}a{r} {r} 0 0 1 {r} {-r}Z"


def zigzag(x, y, w, n, deep=8, back=False):
    """Bord dentelé, de gauche à droite, ou de droite à gauche."""
    s = w / n
    return "".join(f"l{-s / 2 if back else s / 2:.2f} {deep}l{-s / 2 if back else s / 2:.2f} {-deep}" for _ in range(n))


# Chiffres taillés ---------------------------------------------------------------
GLYPHS = ["M32 12C18 12 12 27 12 50S18 88 32 88 52 73 52 50 46 12 32 12Z", "M10 34L36 17V99", "M13 36C13 19 22 12 32 12S52 19 52 32C52 52 18 64 15 88H56", "M12 26C15 16 23 12 31 12C44 12 50 20 50 30S43 48 26 48C44 48 53 56 53 68S44 88 31 88C20 88 13 82 10 72",
          "M46 99V50M37 3L14 69H62", "M52 12H18V44H31C45 44 52 52 52 66S44 88 30 88C20 88 13 83 10 74", "M49 24C45 15 39 12 33 12C18 12 12 28 12 56C12 78 20 88 32 88S52 78 52 64 44 42 32 42 13 50 12 62", "M9 12H51C39 36 31 60 28 99",
          "M32 48C20 48 15 40 15 30S22 12 32 12 49 20 49 30 44 48 32 48 12 56 12 68 20 88 32 88 52 80 52 68 44 48 32 48Z", "M15 76C19 85 25 88 31 88C46 88 52 72 52 44C52 22 44 12 32 12S12 22 12 36 20 58 32 58 51 50 52 38"]
DIGITS = ("<g style='fill:none;stroke-width:22'>" + "".join(f"<path id='q{i}' d='{d}'/>" for i, d in enumerate(GLYPHS)) + "</g>"
          + "".join(f"<g id='g{i}' style='fill:none;stroke-width:22'><use href='#q{i}' transform='translate(4 6)' style='stroke:var(--shade)' opacity='.18'/><use href='#q{i}'/></g>" for i in range(10))
          + "<g id='gc'><path d='M4 78H26V94L14 114H2L8 99H4Z' transform='translate(4 6)' style='fill:var(--shade)' opacity='.18'/><path d='M4 78H26V94L14 114H2L8 99H4Z'/></g>")


def digits(value, x, y, tall, color="ink", decimals=1, anchor="start", top=4, delay=.2):
    """Un nombre en chiffres taillés. value est une VAR positive, déjà à l'unité voulue, y le haut des chiffres, top le plus grand nombre de chiffres entiers."""
    k, big = tall / 100, f"ROUND ( {value} * {10 ** decimals}, 0 )"
    size = "( 1" + "".join(f" + IF ( {big} >= {10 ** (i + decimals)}, 1, 0 )" for i in range(1, top)) + ")"  # chiffres entiers
    gap = f"IF ( {big} >= {10 ** (3 + decimals)}, 20, 0 )" if top > 3 else "0"
    wide = f"( 68 * {size} + {gap} + {68 * decimals + (28 if decimals else 0)} - 4 )"
    start = {"start": "0", "end": f"-1 * {wide}", "middle": f"-0.5 * {wide}"}[anchor]
    out, ink = "", f"style='stroke:{color if '{{' in color else role(color)};fill:{color if '{{' in color else role(color)}'"
    for i in reversed(range(-decimals, top)):
        at = f"68 * ( {size} - {i + 1} )" + (f" + {gap}" if i < 3 else "") + (" + 28" if i < 0 else "")
        one_digit = f"<g transform='translate({N(at)} 0)'><use href='#g{S(f'MOD ( INT ( {big} / {10 ** (i + decimals)} ), 10 )')}' class='drop' {late(delay + .05 * (top - i))}/></g>"
        out += one_digit if i < 1 else S(f'IF ( {big} >= {10 ** (i + decimals)}, {system.text(one_digit)}, "" )')
    if decimals:
        out += f"<g transform='translate({N(f'68 * {size} + {gap} - 1')} 0)'><use href='#gc' class='drop' {late(delay + .05 * top)}/></g>"
    return f"<g transform='translate({x} {y}) scale({k:g}) translate({N(start)} 0)' {ink}>{out}</g>"




def leaves():
    """Les trois feuilles du logo, pendues au store : le seul mouvement sans fin de la page."""
    one_leaf = lambda x, y, k, r, c, t: f"<g transform='translate({x} {y}) rotate({r}) scale({k})'><g class='sway' style='animation-duration:{t}s'>{paper('M0 0Q10 -60 90 -70Q86 6 0 0Z', c, 4, 5, .1)}<path d='M4 -3Q40 -20 80 -62' style='fill:none;stroke:var(--white);stroke-width:1.5' opacity='.5'/></g></g>"
    return svg(260, 250, one_leaf(150, 6, 1.5, 62, "green", 7) + one_leaf(262, 136, 1.4, 190, "orange", 9) + one_leaf(254, 100, 1.2, 130, "yellow", 6))


SCISSORS = "<g id='cis'><path d='M0 0L15 -5M0 0L15 5' style='stroke:var(--ink);stroke-width:2.2;stroke-linecap:round'/><circle cx='-4.5' cy='-3.5' r='3' style='fill:none;stroke:var(--red);stroke-width:2'/><circle cx='-4.5' cy='3.5' r='3' style='fill:none;stroke:var(--red);stroke-width:2'/></g>"


# Décor de chaque page --------------------------------------------------------------
def mark(x, y, k):
    p = LOGO["paths"]
    return f"<g transform='translate({x} {y}) scale({k})' fill-rule='evenodd'>" + "".join(f"<path d='{p[c]}' style='fill:{role(c)}'/>" for c in ("blue", "orange", "yellow", "green", "red")) + "</g>"


TABS = (216, 12, 428, 36)


def front(c):
    """Le store du magasin : bande blanche, festons, étiquette du logo. Toujours devant le fond."""
    n, s = 40, W / 40
    awning = lambda odd: "".join(f"M{i * s:g} 56h{s:g}v7a{s / 2:g} 11 0 0 1 {-s:g} 0Z" for i in range(n) if i % 2 == odd)
    return (f"<g filter='url(#o)'><path d='M0 0H{W}V58H0Z' {fill('white')}/>{cut(awning(0), c)}{cut(awning(1), 'white')}</g><path d='M0 54.500H{W}' style='stroke:var(--line)' stroke-width='1'/>"
            + sheet("M28 0H190V80a10 10 0 0 1 -10 10H38a10 10 0 0 1 -10 -10Z", "white") + mark(43, 11, .86)
            + words(W - 40, 27, "Rapport non officiel", "small", "ink", True, "end") + words(W - 40, 43, "Comptes individuels publiés, hors taxes", "cap", "muted", anchor="end"))


def ground(color, deep, accent, body, defs=""):
    """Fond fixe d'une page : mur de papier, une grande découpe plus foncée, le décor, le store."""
    return svg(W, H, f"<defs>{SHADOW}{defs}</defs><rect width='{W}' height='{H}' {fill(color)}/>{deep}{body}{front(accent)}{GRAIN}")


def source(text, y=886):
    return words(40, y, "Rapport non officiel, d'après les publications de la Société Magasin Général. " + text, "cap", "ink")


def tray(x, y, w, h, r=10):
    """Réglette foncée sous un bouton natif, dont le texte est blanc."""
    return sheet(rect(x, y, w, h, r), "ink", False)


def title(x, y, lines, kind="head", step=42):
    """La réponse, une ligne après l'autre. lines : expressions DAX."""
    return "".join(f"<g class='up' {late(.1 * i)}>{words(x - 1, y + step * i, system.T(t), kind)}</g>" for i, t in enumerate(lines))


__all__ = ["FR", "H", "NB", "Q", "RADIUS", "TABS", "W", "box"]
