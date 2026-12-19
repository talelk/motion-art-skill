"""Page 2, « Le réseau » : une rosace de 127 pétales, un par point de contact, et la carte gravée avec ses lignes d'eau."""
import math
from statistics import mean

from system import N, S, T, each, role, svg, tone, words
from taille import engraved, hatch, headline, polar, rosette, sheet

from data import MAP, SEAT, SQUEEZE, TABLES

BRANCHES = TABLES["Agences"][1]

CX, CY, IN, OUT, K = 786, 516, 126, 318, 8.6  # centre de la rosace, pied des pétales, bord, pixels par racine de km
ORDER = ["Grand Tunis", "Nord-Est", "Centre-Est", "Sud", "Centre-Ouest", "Nord-Ouest"]  # dans le sens des aiguilles, comme sur la carte
GAP = 3.2
STEP = (360 - GAP * len(ORDER)) / len(BRANCHES)
reach = lambda km: IN + 6 + K * math.sqrt(km)
SX = lambda x: 58 + (x - 528) * .95
SY = lambda y: 172 + (y - 94) * .95
HOME = (530 + (SEAT[1] - 7.5) * SQUEEZE * MAP["k"], 88 + (37.4 - SEAT[0]) * MAP["k"])
P = lambda r, a: "{:.0f} {:.0f}".format(*polar(r, a))


def arc(r, a, b):
    return f"M{P(r, a)}A{r:.0f} {r:.0f} 0 {int(b - a > 180)} 1 {P(r, b)}"


def lobes():
    """Une ligne par région : ses pétales, ses pointes, son arc, sa distance moyenne, ses fils et ses points sur la carte."""
    rows, a = [], GAP / 2
    for region in ORDER:
        mine = sorted((b for b in BRANCHES if b[2] == region), key=lambda b: b[7])
        mine = mine[::2] + mine[1::2][::-1]  # les plus lointains au milieu : chaque région forme un lobe
        petals = tips = threads = spots = ""
        for k, b in enumerate(mine):
            t, r = a + (k + .5) * STEP, reach(b[7])
            petals += f"M{P(IN, t)}Q{P((IN + r) / 2 + 4, t - 1.9)} {P(r, t)}Q{P((IN + r) / 2 + 4, t + 1.9)} {P(IN, t)}"
            tips += f"M{P(r, t)}h0"
            threads += f"M{HOME[0]:.0f} {HOME[1]:.0f}Q{(HOME[0] + b[3]) / 2 + (b[4] - HOME[1]) * .12:.0f} {(HOME[1] + b[4]) / 2 - (b[3] - HOME[0]) * .12:.0f} {b[3]:.0f} {b[4]:.0f}"
            spots += f"M{b[3]:.0f} {b[4]:.0f}h0"
        end, far = a + len(mine) * STEP, max(b[7] for b in mine)
        middle = (a + end) / 2
        x, y = polar(reach(far) + 18 + 46 * abs(math.sin(math.radians(middle))), middle)  # une étiquette est plus large que haute
        rows.append((region, len(rows) + 1, len(mine), petals, tips, arc(IN - 8, a, end), arc(reach(mean(b[7] for b in mine)), a, end), threads, spots, round(x), round(y)))
        a = end + GAP
    return rows


LOBES = ([("Région", "string"), ("Rang", "int64"), ("Nombre", "int64"), *((c, "string") for c in ("Pétales", "Pointes", "Arc", "Moyenne", "Fils", "Points carte")), ("X", "int64"), ("Y", "int64")], lobes())
HERO_AT, PICK_AT, LIST_AT = (0, 72, 1120, 808), (1128, 88, 272, 250), (1128, 356, 272, 234)

_sea = "".join(f"<use href='#tn' style='stroke:{role('mid')}' stroke-width='{w}' opacity='{.95 - w / 150:.2f}'/><use href='#tn' style='stroke:{role('sea')}' stroke-width='{w - 1.8:.1f}'/>" for w in (94, 78, 63, 50, 38, 28, 19, 11))
TOWNS = (("Bizerte", 726, 88, "end"), ("Tunis", 738, 142, "end"), ("Sousse", 826, 254, "start"), ("Sfax", 824, 372, "start"), ("Gabès", 738, 462, "end"), ("Djerba", 842, 456, "start"), ("Tozeur", 590, 474, "end"), ("Le Kef", 622, 220, "end"), ("Kasserine", 612, 340, "start"))
GROUND = svg(1120, 808, f"""<defs><path id='tn' d='{MAP['land']}'/><filter id='soft' x='-20%' y='-20%' width='140%' height='140%'><feGaussianBlur stdDeviation='17'/></filter><mask id='sea' maskUnits='userSpaceOnUse' x='500' y='0' width='600' height='900'><path d='M672 78H980V560L880 566 760 520 690 300z' fill='#fff' filter='url(#soft)'/></mask>{hatch('l', 'pale', 4, 1, 0)}
<linearGradient id='iris' x2='1' y2='1'><stop offset='0' style='stop-color:{role('warm')}'/><stop offset='.45' style='stop-color:{role('paper')}'/><stop offset='1' style='stop-color:{role('iris')}'/></linearGradient>{rosette('a', 262, 46, 15, 4, 150)}{rosette('b', 190, 40, 12, 4, 144)}</defs>
<g transform='translate(0 -72)'><g transform='translate({SX(0):.2f} {SY(0):.2f}) scale(.95)' stroke-linejoin='round' fill='none'><g mask='url(#sea)'>{_sea}</g><use href='#tn' transform='translate(-3 5)' style='fill:{role('shade')}' opacity='.14'/><use href='#tn' style='fill:{role('paper')};stroke:{role('blue')}' stroke-width='3'/><use href='#tn' style='fill:{role('paper')}'/><use href='#tn' style='fill:url(#l);stroke:{role('mid')}' stroke-width='.7'/></g>
<path d='M{SX(HOME[0]):.0f} {SY(HOME[1]):.0f}C420 190 520 260 {CX - 60} {CY}' style='fill:none;stroke:{role('gold')}' stroke-width='1.4' stroke-dasharray='1 5' stroke-linecap='round'/>
<g transform='translate({CX} {CY})'>{"".join(f"<circle cx='{-k * .3:.1f}' cy='{k * 1.5:.1f}' r='{OUT + 8}' style='fill:{role('shade')}' opacity='.04'/>" for k in (2, 4, 6, 8.5, 11.5))}<circle r='{OUT + 8}' fill='url(#iris)'/><circle r='{OUT + 2}' class='n' stroke-width='7' stroke-dasharray='1 3.1'/><circle r='{OUT - 4}' class='n' stroke-width='1'/><circle r='{OUT + 7.5}' class='n' stroke-width='1'/>
<g class='p' stroke-width='.45' opacity='.62'><g class='turn' style='animation-duration:240s'><use href='#a4'/></g><g class='turn' style='animation-duration:170s;animation-direction:reverse'><use href='#b4'/></g></g>
<g class='f' style='stroke:{role('mid')}' stroke-width='.7' stroke-dasharray='2 4'>{"".join(f"<circle r='{reach(km):.0f}'/>" for km in (25, 100, 200, 400))}</g><circle r='{IN - 2}' style='fill:{role('paper')}'/></g></g>""")

LIT = 'IF ( __r = "", Rosace[Région] = "Grand Tunis", Rosace[Région] = __r )'
OFF = f'NOT ( __r = "" || {LIT} )'
PICKED = ('VAR __r = SELECTEDVALUE ( Agences[Région], "" ) VAR __all = COUNTROWS ( ALL ( Agences ) ) '
          'VAR __tunis = COUNTROWS ( FILTER ( ALL ( Agences ), Agences[Région] = "Grand Tunis" ) ) VAR __towns = COUNTROWS ( VALUES ( Agences[Gouvernorat] ) ) ')
_hue, _dim = tone(LIT, "gold", "blue"), S(f'IF ( __r = "" || {LIT}, "1", ".26" )')
FLOWER = svg(1120, 808, f"""<defs>{hatch('h', 'blue', 4, 2.5)}</defs><g transform='translate(0 -72)'>{headline('__one', '__two', '__three', y=116)}
<g transform='translate({SX(0):.2f} {SY(0):.2f}) scale(.95)' fill='none' stroke-linecap='round'>{each("ALL ( Rosace )", f"<g opacity='{_dim}' style='stroke:{_hue}'><path class='draw' d='{S('Rosace[Fils]')}' pathLength='100' stroke-dasharray='100' stroke-width='.8' opacity='.6'/><path class='fade' d='{S('Rosace[Points carte]')}' style='stroke:{role('paper')}' stroke-width='8.5'/><path class='fade' d='{S('Rosace[Points carte]')}' stroke-width='6'/></g>", f"IF ( {LIT}, 1, 0 )")}
<circle class='ping' cx='{HOME[0]:.0f}' cy='{HOME[1]:.0f}' r='9' style='stroke:{role('gold')}' stroke-width='1.5'/></g>
<g style='stroke:{role('paper')}' stroke-width='3' stroke-linejoin='round' paint-order='stroke'>{"".join(f"<text x='{SX(x):.0f}' y='{SY(y):.0f}' class='small b' text-anchor='{a}'>{n}</text>" for n, x, y, a in TOWNS)}</g>
<g transform='translate({CX} {CY})'>{each("ALL ( Rosace )", f"<g class='bloom' style='animation-delay:{N('0.12 * ( Rosace[Rang] - 1 )')}s'><g opacity='{_dim}' style='stroke:{_hue};fill:{_hue}'><path d='{S('Rosace[Pétales]')}' fill-opacity='.2' stroke-width='1'/><path d='{S('Rosace[Pointes]')}' stroke-width='5' stroke-linecap='round'/><path d='{S('Rosace[Arc]')}' fill='none' style='fill:none' stroke-width='9'/></g><path class='u' stroke-width='3.5' d='{S('Rosace[Moyenne]')}'/></g>")}
<g style='stroke:{role('paper')}' stroke-width='3' paint-order='stroke'>{"".join(words(3, f"{-reach(km) + 4:.0f}", f"{km} km", "cap", "muted") for km in (25, 100, 200, 400))}</g>
<g class='up' style='animation-delay:.9s'>{each("ALL ( Rosace )", f"<g transform='translate({N('Rosace[X]')} {N('Rosace[Y]')})'><rect x='{N('-22 - 3.4 * LEN ( Rosace[Région] )')}' y='-13' width='{N('44 + 6.8 * LEN ( Rosace[Région] )')}' height='26' rx='13' style='fill:{tone(LIT, 'gold', 'surface')};stroke:{S(f'IF ( {OFF}, {chr(34)}{role('line')}{chr(34)}, IF ( {LIT}, {chr(34)}{role('gold')}{chr(34)}, {chr(34)}{role('mid')}{chr(34)} ) )')}'/><text y='4.5' text-anchor='middle' class='small' style='fill:{S(f'IF ( {LIT}, {chr(34)}{role('on-gold')}{chr(34)}, IF ( {OFF}, {chr(34)}{role('muted')}{chr(34)}, {chr(34)}{role('ink')}{chr(34)} ) )')}'>{T('Rosace[Région]')}<tspan class='b' dx='6'>{T('"" & Rosace[Nombre]')}</tspan></text></g>")}</g>
{engraved("count", 0, 16, 92, T('"" & [Points]'), "blue", "h", "middle")}{words(0, 44, "points de contact", "body", "ink", True, "middle")}{words(0, 62, T('FORMAT ( [Km moyen], "0", "fr-FR" ) & " km du siège en moyenne"'), "cap", "muted", anchor="middle")}</g></g>""",
             PICKED + 'VAR __one = IF ( __r = "", __all & " points de contact,", __r & " : " & [Points] & " points de contact," ) VAR __two = IF ( __r = "", FORMAT ( 100 * DIVIDE ( __tunis, __all ), "0", "fr-FR" ) & " % dans le Grand Tunis.", FORMAT ( 100 * [Part réseau], "0", "fr-FR" ) & " % du réseau." ) '
             'VAR __three = IF ( __r = "", "Un pétale par point de contact : plus il est long, plus le siège est loin. " & __towns & " gouvernorats couverts sur 24.", __towns & IF ( __towns = 1, " gouvernorat couvert", " gouvernorats couverts" ) & ", de " & FORMAT ( MINX ( Agences, Agences[Km du siège] ), "0", "fr-FR" ) & " à " & FORMAT ( MAXX ( Agences, Agences[Km du siège] ), "0", "fr-FR" ) & " km du siège." ) ')


def picker():
    """Les six régions : boutons natifs à gauche, nombre et part à droite. Même ordre que les boutons, l'alphabet."""
    rows = ""
    for i, name in enumerate(sorted(ORDER)):
        n, y = next(r[2] for r in LOBES[1] if r[0] == name), round(12 + 37.67 * i, 1)
        rows += words(196, y + 23, str(n), "title", "white", anchor="end") + words(256, y + 22, f"{100 * n / len(BRANCHES):.0f} %", "small", "night-muted", anchor="end") + (f"<path d='M16 {y + 37.7:.1f}H256' style='stroke:{role('night-line')}'/>" if i < 5 else "")
    return svg(272, 250, f"<rect width='272' height='250' rx='14' style='fill:{role('tray')}'/>{rows}")


CARDS = {"Fond carte": GROUND, "Card rosace": FLOWER, "Card régions": picker(), "Card cadre gouvernorats": svg(272, 526, sheet(0, 0, 272, 234) + sheet(0, 250, 272, 268)),
         "Card pied réseau": svg(880, 20, words(0, 14, "Carte des agences de bt.com.tn, décembre 2026, 127 points avec siège et bureaux de change ; le rapport 2025 compte 124 agences. Encre verte : distance moyenne.", "cap", "muted"))}
