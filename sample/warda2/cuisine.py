"""Ce que toutes les pages partagent : la nappe, la lumière, la farine, le blé, le papier, l'en-tête et les phrases.

La lumière vient d'en haut à gauche. Chaque objet posé sur la table a son ombre en bas à droite.
"""
import json
import math
import random
from pathlib import Path

import system
from frame import picture
from kit import tabs_look
from native import Native
from system import S, role, svg, words

LOGO = json.loads((Path(__file__).resolve().parents[1] / "warda/logo.json").read_text())
W, H, M = 1440, 900, 40
NAMES = ["Ventes", "Gamme", "Régions", "Ramadan"]
NB, Q = "\u00a0", chr(34)
num = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "#,0", "en-US" ), ",", "{NB}" )'  # les espaces sont écrits ici : aucun réglage de la machine ne les change
one = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "0.0", "en-US" ), ".", "," )'
pct = lambda e: f'FORMAT ( 100 * ( {e} ), "0", "en-US" ) & "{NB}%"'
signed = lambda e: f'IF ( {e} < 0, "−", "+" ) & ' + one(f"ABS ( 100 * ( {e} ) )") + f' & "{NB}%"'
pick = lambda test, yes, no: S(f'IF ( {test}, "{yes}", "{no}" )')

# Palatino Linotype vient avec Windows. P052 est le même dessin sous Linux.
SERIF = "font-family:'Palatino Linotype',P052,Palatino,Georgia,serif"
CSS = (f".d{{{SERIF};letter-spacing:-.015em}}.hero.d,.plate{{letter-spacing:-.04em}}.it{{font-style:italic}}.nl{{fill:none;stroke-linecap:round;stroke-linejoin:round}}")
system.add_motion("@keyframes pour{from{transform:scaleX(0)}}.pour{transform-box:fill-box;transform-origin:0 50%;animation:pour 2.1s cubic-bezier(.35,.1,.2,1) both}"
                  "@keyframes mote{0%{transform:translate(0,0);opacity:0}25%{opacity:.75}75%{opacity:.6}to{transform:translate(46px,-70px);opacity:0}}.mote{animation:mote 11s linear infinite}"
                  "@keyframes glint{from{stroke-dashoffset:112}to{stroke-dashoffset:0}}.glint{animation:glint 7s linear infinite}"
                  "@keyframes drop{from{transform:translateY(-46px);opacity:0}}.drop{animation:drop .6s cubic-bezier(.3,1.25,.5,1) both}"
                  "@keyframes down{from{transform:translateY(-360px)}}.down{animation:down 1.5s cubic-bezier(.25,.6,.2,1) both}"
                  "@keyframes near{from{transform:translate(228px,118px) scale(.97)}}.near{animation:near 1.1s cubic-bezier(.4,0,.2,1) both}@keyframes swing{from{transform:rotate(-3.5deg)}to{transform:rotate(3.5deg)}}.swing{animation:swing 3.4s ease-in-out infinite alternate}@keyframes steam{0%{transform:translateY(16px);opacity:0}40%{opacity:.5}to{transform:translateY(-34px);opacity:0}}.steam{animation:steam 6s ease-in-out infinite}", endless=".mote,.glint,.steam")


def say(x, y, s, kind="title", ink="cream", anchor=None, italic=False):
    """Texte en Palatino, la voix de l'affiche."""
    return words(x, y, s, kind + " d" + (" it" if italic else ""), ink, False, anchor)


def blots(n, seed, at, spread, r=(.7, 1.9), keep=()):
    """Grains de semoule éparpillés, un seul tracé par taille."""
    rng, rows = random.Random(seed), [[], [], []]
    for i in range(n):
        a, d = rng.uniform(0, 2 * math.pi), abs(rng.gauss(0, 1))
        x, y = at[0] + spread[0] * d * math.cos(a), at[1] + spread[1] * d * math.sin(a)
        if not any(l < x < r_ and t < y < b for l, t, r_, b in keep):  # aucun grain sur un texte
            rows[i % 3].append(f"M{x:.0f} {y:.0f}h.1")
    size = [r[0] * 2, r[0] + r[1], r[1] * 2]
    return "".join(f"<path d='{''.join(p)}' class='nl' stroke-width='{w:.1f}' style='stroke:{role(c)}'/>" for p, w, c in zip(rows, size, ("light", "gold", "durum"), strict=True))


EAR = ("<linearGradient id='eg' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#FFE9A8'/><stop offset='.5' stop-color='#E3A536'/><stop offset='1' stop-color='#8A4A0E'/></linearGradient>"
       "<g id='gr'><path d='M0 0C-9 -6 -11 -20 -2 -33C9 -24 10 -8 0 0Z' fill='url(#eg)'/><path d='M-1 -5C-5 -13 -4 -22 -2 -29' fill='none' stroke='#FFF3C4' stroke-opacity='.7' stroke-width='1.1'/><path d='M-2 -32L-6 -84' fill='none' stroke='#E9BE67' stroke-width='.9' stroke-opacity='.85'/></g>")


def ear(x, y, turn, scale=1, grains=9):
    """Un épi de blé dur : grains par paires, longues barbes, tige."""
    out = "<path d='M0 330C10 200 2 90 0 0' fill='none' stroke='#C98F33' stroke-width='3'/>"
    for i in reversed(range(grains)):
        for side in (-1, 1):
            out += f"<use href='#gr' transform='translate({side * 3} {i * 17 + (8 if side > 0 else 0)}) rotate({side * 26}) scale({.8 + .06 * min(i, 4):.2f})'/>"
    body = out + "<use href='#gr' transform='translate(0 -4)'/>"
    return f"<g transform='translate({x} {y}) rotate({turn}) scale({scale})'><g transform='translate(9 13)' opacity='.35' style='filter:brightness(0)'>{body}</g>{body}</g>"


def cloth(body="", hues=("#C8132E", "#97091F", "#520611"), light=(.36, .22), flour=(700, 250, 520, 250), seed=4, veil=.5, weave=.6):
    """La nappe rouge : lumière, trame du lin, voile de farine. Aucun choix ne redessine cette image."""
    fx, fy, rx, ry = flour
    a, b, c = hues
    return svg(W, H, f"""<defs><radialGradient id='lum' cx='{light[0]}' cy='{light[1]}' r='.95'><stop offset='0' stop-color='{a}'/><stop offset='.5' stop-color='{b}'/><stop offset='1' stop-color='{c}'/></radialGradient>
<pattern id='lin' width='4' height='4' patternUnits='userSpaceOnUse'><path d='M0 .5H4M0 2.5H2' stroke='#fff' stroke-opacity='.022'/><path d='M.5 0V4M2.5 0V2' stroke='#2A0208' stroke-opacity='.055'/></pattern>
<radialGradient id='fm'><stop offset='0' stop-color='#fff' stop-opacity='.95'/><stop offset='.6' stop-color='#fff' stop-opacity='.4'/><stop offset='1' stop-color='#fff' stop-opacity='0'/></radialGradient>
<filter id='fl' x='0' y='0' width='1' height='1'><feTurbulence type='fractalNoise' baseFrequency='.035 .05' numOctaves='6' seed='{seed}'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 .95  0 0 0 0 .86  2.6 0 0 0 -1.12'/></filter>
<mask id='mk'><ellipse cx='{fx}' cy='{fy}' rx='{rx}' ry='{ry}' fill='url(#fm)'/></mask>{EAR}</defs>
<rect width='{W}' height='{H}' fill='url(#lum)'/><rect width='{W}' height='{H}' fill='url(#lin)' opacity='{weave}'/><g mask='url(#mk)'><rect width='{W}' height='{H}' filter='url(#fl)' opacity='{veil}'/></g>{body}""")


def motes(n, seed, area):
    """Poussière de farine qui flotte dans la lumière : le signe de vie de la table. Une image à part."""
    rng, (x, y, w, h) = random.Random(seed), area
    return "".join(f"<circle class='mote' cx='{x + rng.random() * w:.0f}' cy='{y + rng.random() * h:.0f}' r='{rng.uniform(.8, 2.1):.1f}' style='fill:{role('cream')};animation-delay:-{rng.uniform(0, 11):.1f}s;animation-duration:{rng.uniform(8, 15):.1f}s'/>" for _ in range(n))


def paper(x, y, w, h, extra=""):
    """Une carte de papier crème posée sur la table."""
    return (f"<rect x='{x + 5}' y='{y + 9}' width='{w}' height='{h}' rx='6' style='fill:{role('wine')}' opacity='.42'/><rect x='{x + 1}' y='{y + 3}' width='{w}' height='{h}' rx='6' style='fill:{role('wine')}' opacity='.35'/>"
            f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='5' style='fill:{role('surface')}'/><rect x='{x + 5.5}' y='{y + 5.5}' width='{w - 11}' height='{h - 11}' rx='2' style='fill:none;stroke:{role('line')}'/>{extra}")


EMBLEM = svg(104, 104, f"<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#FFF0B8'/><stop offset='.45' stop-color='#E3A536'/><stop offset='1' stop-color='#8A4A0E'/></linearGradient></defs><circle cx='55' cy='58' r='45' style='fill:{role('wine')}' opacity='.4'/>"
             f"<circle cx='52' cy='52' r='46' style='fill:{role('white')}'/><circle cx='52' cy='52' r='45' fill='none' stroke='url(#g)' stroke-width='4'/><g transform='translate(6.4 6) scale(.538)' style='fill:{role('red')}'><path d='{LOGO['rose']}'/><path d='{LOGO['word']}'/></g>")


def head(ink="cream", soft="on-red", span="Décembre 2025 à novembre 2026"):
    """En-tête discret, dessiné avec le texte de chaque page."""
    return (f"<rect x='498' y='22' width='444' height='44' rx='22' style='fill:{role('tray')}'/>" + words(W - M, 40, "Concept, données fictives", "small", ink, True, "end") + words(W - M, 58, span, "small", soft, anchor="end"))


def foot(ink="on-red", more="", y=893):
    return words(M, y, "Rapport non officiel. Logo et nom : Pâtes Warda, groupe Rose Blanche." + more, "cap", ink)


def top(b, p):
    """Logo et onglets natifs, au même endroit sur chaque page."""
    picture(b, p, "Card logo", (28, 8, 104, 104), "Logo Warda", 0)
    n = Native(b, p)
    n.tabs((504, 26, 432, 36), len(NAMES))
    tabs_look(n, p, "n-amber", "ink")
    return n
