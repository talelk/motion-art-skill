"""Ce que toutes les scènes partagent : fond, logo, titre, chiffres et formats."""
import json
from pathlib import Path

import system
from kit import headline, section as titled
from system import T, role, svg, words

LOGO = json.loads((Path(__file__).parent / "logo.json").read_text())
W, M, GAP, EDGE = 1440, 40, 40, 566
NAMES = ["Récit", "Transformation", "Projets", "Centrale", "Résultats"]
Q = chr(34)
dec = lambda e: f'FORMAT ( {e}, "0.0", "fr-FR" )'
num = lambda e: f'FORMAT ( {e}, "#,0", "fr-FR" )'
signed = lambda e: f'FORMAT ( {e}, "+0.0;-0.0;0.0", "fr-FR" )'
pct = lambda e: f'FORMAT ( 100 * {e}, "0", "fr-FR" ) & " %"'

# Le courant : des points espacés de 5 qui suivent un tracé. La vapeur monte et s'efface.
system.MOTION = system.MOTION.replace("@media(", "@keyframes puff{from{transform:translate(0,0) scale(.5);opacity:.5}to{transform:translate(26px,-46px) scale(1.9);opacity:0}}.volt{animation:flow 14s linear infinite}.puff{transform-box:fill-box;transform-origin:50% 50%;animation:puff 5s linear infinite}@media(", 1).replace(".fly,.flow,.ping{", ".fly,.flow,.ping,.volt,.puff{")


# Éléments communs -------------------------------------------------------------
def volt(path, seconds=14, width=2.6, hue="volt", delay=0.0):
    return f"<path class='volt' d='{path}' pathLength='100' stroke-dasharray='.01 4.99' stroke-linecap='round' style='fill:none;stroke:{role(hue)};animation-duration:{seconds}s;animation-delay:-{delay}s' stroke-width='{width}'/>"


def ring(r, width, dash, seconds, reverse=False, opacity=1.0):
    return f"<g class='turn' style='animation-duration:{seconds}s{';animation-direction:reverse' if reverse else ''}'><circle r='{r}' pathLength='100' stroke-dasharray='{dash}' stroke-width='{width}' opacity='{opacity}'/></g>"


def stage():
    """Fond commun : le Q du logo en grand, qui tourne lentement, et la ligne électrique au pied. Aucun filtre ne le change, il ne redémarre donc jamais."""
    foot = f"M0 {EDGE}H{W}"
    return svg(W, 600, f"""<defs><linearGradient id='sky' x1='0' y1='0' x2='1' y2='.42'><stop offset='.1' style='stop-color:{role('deep')}'/><stop offset='.62' style='stop-color:{role('blue')}'/><stop offset='1' style='stop-color:{role('lagoon')}'/></linearGradient>
<radialGradient id='halo'><stop offset='0' style='stop-color:{role('sky')};stop-opacity:.4'/><stop offset='1' style='stop-color:{role('sky')};stop-opacity:0'/></radialGradient>
<linearGradient id='wire' gradientUnits='userSpaceOnUse' x1='0' y1='0' x2='{W}' y2='0'><stop offset='0' style='stop-color:{role('sky')}'/><stop offset='1' style='stop-color:{role('volt')}'/></linearGradient><clipPath id='in'><path d='M0 0H{W}V{EDGE}H0Z'/></clipPath></defs>
<rect width='{W}' height='{EDGE}' fill='url(#sky)'/><g clip-path='url(#in)'><circle cx='985' cy='320' r='460' fill='url(#halo)'/>
<g transform='translate(985 320)' style='fill:none;stroke:{role('coast')}' opacity='.2'>{ring(430, 26, '46 4 46 4', 160)}{ring(380, 1.5, '1 1', 220, True)}{ring(340, 12, '22 3 22 3 47 3', 120, True)}<path d='M256 256L470 470' stroke-width='26'/></g></g>
<path d='{foot}' stroke='url(#wire)' stroke-width='6'/>{volt(foot, 22, 4, 'white')}""")


def mark():
    """Le logo, depuis les tracés vectoriels du site."""
    x, y, w, h = LOGO["rect"]
    return f"<g transform='translate({M} 20) scale(.98)' style='fill:{role('white')}'>" + "".join(f"<path d='{d}'/>" for d in LOGO["paths"]) + "".join(f"<polygon points='{p}'/>" for p in LOGO["polygons"]) + f"<rect x='{x}' y='{y}' width='{w}' height='{h}'/></g>"


def chrome(note):
    return mark() + words(116, 36, "TAQA Morocco", "lead", "white", True) + words(116, 54, "Maquette non officielle", "small", "on-blue") + words(W - M, 43, note, "small", "on-blue", anchor="end")


def title(y, one, two, three):
    """La réponse en deux lignes, puis une précision. Tout est calculé."""
    return headline(M, y, [(one, "white"), (two, "volt")], three, 32, "on-blue")


def scene(body, note, variables="", defs=""):
    return svg(W, 600, f"<defs>{defs}</defs>{chrome(note)}{body}", variables)


section = lambda x, y, w, text, note=None: titled(x, y, w, text, note, rule="teal")


def foot(source):
    return words(M, 284, source, "cap", "muted")


def stat(x, y, value, unit, label):
    return f"<text x='{x - 2}' y='{y}' class='hero' style='fill:{role('white')};font-size:50px'>{value}<tspan class='num' dx='7'>{unit}</tspan></text>" + words(x, y + 24, label, "body", "on-blue")
