"""Ramadan. Combien produire en plus avant le pic, et à quel prix ?

objet : les paquets empilés sur l'étagère, semaine après semaine. Un paquet = 100 tonnes. Un emplacement en pointillé = 100 tonnes qui manquent.
Au-dessus, la demande est un spaghetti et la production une tagliatelle : quand le spaghetti passe au-dessus, la pile fond.
choix : le renfort. Les piles montent, les vides se referment, et le coût de chaque choix reste sous les yeux : les boutons sont l'axe de ses colonnes.
mêmes chiffres en natif : le tableau des semaines.
"""
import data
from cuisine import M, NB, blots, cloth, ear, foot, head, num, paper, pick, say
from system import I, N, S, T, after, each, role, svg, when, words

X, STEP, FLOOR, PW, PH = 512, 69, 776, 14, 21  # première pile, pas, étagère, un paquet de 100 t
_wx = f"( {X} + {STEP} * Semaine[Rang] )"
_ly = lambda v: f"( 408 - 200 * ( {v} - 2500 ) / 1800 )"  # demande et production, tonnes par semaine
A0, A1 = X + STEP * 7 - 8, X + STEP * 12 - 6  # les cinq semaines du ramadan
MID = (A0 + A1) / 2
ARCH = f"M{A0} {FLOOR}V330C{A0} 236 {A0 + 70} 176 {MID} 112C{A1 - 70} 176 {A1} 236 {A1} 330V{FLOOR}Z"
_star = lambda x, y, r: f"M{x} {y - r}L{x + r * .28:.1f} {y - r * .28:.1f}L{x + r} {y}L{x + r * .28:.1f} {y + r * .28:.1f}L{x} {y + r}L{x - r * .28:.1f} {y + r * .28:.1f}L{x - r} {y}L{x - r * .28:.1f} {y - r * .28:.1f}Z"
STARS = [(1046, 246, 4), (1280, 262, 5), (1298, 338, 3), (1012, 330, 3), (1110, 196, 3), (1262, 206, 3)]
PACK = "<path d='M1 3.4L2 1H12L13 3.4V20.4H1Z' fill='#C10F28'/><path d='M1 3.4L2 1H12L13 3.4Z' fill='#EE6A7C'/><rect x='2.6' y='10.8' width='8.8' height='8' rx='2.6' fill='#F9D370'/><path d='M4 13.4h6M4 15.4h6M4 17.2h6' stroke='#B4741C' stroke-width='.7'/><circle cx='7' cy='7.3' r='2.5' fill='#fff'/><path d='M1.8 4V20' stroke='#fff' stroke-opacity='.45' stroke-width='.8'/><path d='M12.4 4V20.4' stroke='#3D040D' stroke-opacity='.5' stroke-width='1.2'/>"
SOIR = cloth(f"""{blots(120, 8, (760, 200), (110, 40), keep=[(0, 90, 480, 900), (490, 250, 1440, 900), (980, 90, 1440, 260)])}<defs><linearGradient id='nu' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#1B0A2C'/><stop offset='.5' stop-color='#3A0D33'/><stop offset='1' stop-color='#6B1230'/></linearGradient><radialGradient id='lu'><stop offset='0' stop-color='#FFD98A' stop-opacity='.55'/><stop offset='1' stop-color='#FFD98A' stop-opacity='0'/></radialGradient><linearGradient id='et' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#F2D59A'/><stop offset='.12' stop-color='#C08A45'/><stop offset='1' stop-color='#6B4218'/></linearGradient><clipPath id='ar'><path d='{ARCH}'/></clipPath></defs>
{head(span='Plan du 21 décembre 2026 au 21 mars 2027')}{ear(812, 128, 66, .95)}{ear(640, 178, 98, .72)}<path d='{ARCH}' transform='translate(-7 -5)' fill='none' stroke='#2A0208' stroke-width='16' opacity='.4'/><path d='{ARCH}' fill='url(#nu)'/><g clip-path='url(#ar)'><ellipse cx='{MID}' cy='262' rx='190' ry='170' fill='url(#lu)'/><path d='{"".join(_star(*s) for s in STARS)}' style='fill:{role('light')}' opacity='.85'/></g>
<path d='{ARCH}' fill='none' stroke='#E3A536' stroke-width='5'/><path d='{ARCH}' fill='none' stroke='#FFF0B8' stroke-width='1.2' transform='translate(-1 -1)'/>
<rect x='494' y='{FLOOR + 16}' width='946' height='12' fill='#2A0208' opacity='.4'/><rect x='494' y='{FLOOR}' width='946' height='17' fill='url(#et)'/>
{"".join(words(X + STEP * i + 28, FLOOR + 36, f"{w.day}", "lead", "cream", True, "middle") + words(X + STEP * i + 28, FLOOR + 51, {12: "déc.", 1: "janv.", 2: "févr.", 3: "mars"}[w.month], "cap", "on-red", anchor="middle") for i, w in enumerate(data.WEEKS))}
<g transform='translate({X} 847)'>{PACK}</g>{words(X + 22, 863, "1 paquet = 100 t en stock en fin de semaine", "small", "on-red")}<rect x='{X + 290}' y='850' width='12' height='17' fill='none' stroke='#FFEFD2' stroke-dasharray='2.5 2'/>{words(X + 310, 863, "100 t qui manquent", "small", "on-red")}{words(1400, 863, "Ramadan 2027 : dates attendues, hausse supposée", "small", "gold", anchor="end")}
{foot()}""", ("#B5122A", "#84091C", "#420510"), (.3, .25), (780, 760, 420, 120), 22, .4)

# La lanterne, seul objet qui bouge sans fin
LAMPE = svg(360, 360, "<defs><linearGradient id='or' x1='0' x2='1'><stop offset='0' stop-color='#8A4A0E'/><stop offset='.35' stop-color='#FFF0B8'/><stop offset='.6' stop-color='#E3A536'/><stop offset='1' stop-color='#6B4218'/></linearGradient><radialGradient id='fe'><stop offset='0' stop-color='#FFFBE6'/><stop offset='.5' stop-color='#FFCF62'/><stop offset='1' stop-color='#D9761A'/></radialGradient><radialGradient id='ha'><stop offset='0' stop-color='#FFD98A' stop-opacity='.6'/><stop offset='1' stop-color='#FFD98A' stop-opacity='0'/></radialGradient></defs>"
            f"<g transform='translate({MID - 980:.0f} 34)'><g class='swing'><path d='M0 0V38' stroke='#E3A536' stroke-width='1.6'/><circle cy='82' r='74' fill='url(#ha)'/><circle cy='41' r='4.5' fill='none' stroke='#E3A536' stroke-width='2'/><path d='M-13 62Q-11 50 0 46Q11 50 13 62Z' fill='url(#or)'/><path d='M-17 62H17L14 68H-14Z' fill='url(#or)'/><path d='M-14 68H14L19 88L13 108H-13L-19 88Z' fill='url(#fe)'/><path d='M-14 68L-19 88L-13 108M14 68L19 88L13 108M-5 68L-7 88L-5 108M5 68L7 88L5 108M-19 88H19' fill='none' stroke='#8A4A0E' stroke-width='1.7'/><path d='M-15 108H15L18 115H-18Z' fill='url(#or)'/></g></g>")

STATE = ('VAR __r = SELECTEDVALUE ( Renfort[Renfort], 0 ) VAR __s = ADDCOLUMNS ( ALL ( Semaine ), "@s", CALCULATE ( COALESCE ( [Stock], 0 ) ), "@m", CALCULATE ( COALESCE ( [Manque], 0 ) ), "@d", CALCULATE ( [Demande] ), "@p", CALCULATE ( [Production] ), '
         '"@0", CALCULATE ( SUM ( Plan[Reste] ), ALL ( Renfort ), Renfort[Renfort] = 0 ) ) ')


def stack(v, fill, extra=""):
    """Rangées entières de quatre paquets, puis la rangée entamée : la surface vaut exactement le tonnage."""
    rows = f"INT ( {v} / 400 )"
    return (f"<g transform='translate(0 {N(f'0 - {PH} * ( {rows} + 1 )')})' fill='url(#{fill})'{extra}><rect y='{PH}' width='{4 * PW}' height='{N(f'{PH} * {rows}')}'/><rect width='{N(f'{PW} * MOD ( {v}, 400 ) / 100')}' height='{PH}'/></g>")


_p0 = "MINX ( FILTER ( __s, Semaine[Rang] = 0 ), [@p] )"
PROD = each("__s", f"L{N(_wx + ' - 6')} {N(_ly('[@p]'))}H{N(_wx + f' + {STEP - 6}')}", "Semaine[Rang]")


def demand():
    """La demande, une courbe souple qui passe par chaque semaine. Aucun choix ne la change."""
    ys = [408 - 200 * (v - 2500) / 1800 for v in data.DEMAND]
    slope = [0, *((ys[i + 1] - ys[i - 1]) / 6 if (ys[i + 1] - ys[i]) * (ys[i] - ys[i - 1]) > 0 else 0 for i in range(1, 12)), (ys[12] - ys[11]) / 4]
    at = lambda i: X + 28 + STEP * i
    return f"M{at(0)} {ys[0]:.1f}" + "".join(f"C{at(i) + 23} {ys[i] + slope[i]:.1f} {at(i + 1) - 23} {ys[i + 1] - slope[i + 1]:.1f} {at(i + 1)} {ys[i + 1]:.1f}" for i in range(12))


DEM = demand()
PILES = svg(950, 740, f"""<defs><pattern id='pk' width='{PW}' height='{PH}' patternUnits='userSpaceOnUse'>{PACK}</pattern><linearGradient id='om'><stop stop-color='#3D040D'/></linearGradient><pattern id='vi' width='{PW}' height='{PH}' patternUnits='userSpaceOnUse'><path d='M1.5 3.6L2.6 1.6H11.4L12.5 3.6V19.6H1.5Z' fill='#FFEFD2' fill-opacity='.1' stroke='#FFEFD2' stroke-dasharray='2.6 2'/></pattern></defs><g transform='translate(-490 -120)'>
<clipPath id='hp'><path d='M{X - 6} 100{PROD}V100Z'/></clipPath><path class='fade' clip-path='url(#hp)' d='{DEM}V500H{X + 28}Z' style='fill:{role('seam')};animation-delay:1.1s' opacity='.34'/>
<g class='nl' style='stroke-linejoin:round'><g>{"".join(f"<path class='draw' pathLength='100' stroke-dasharray='100 101' d='M{X - 6} {N(_ly(_p0))}{PROD}' style='stroke:{c}' stroke-width='{w}' stroke-opacity='{o}'/>" for c, w, o in ((role('wine'), 15, .45), (role('crust'), 12, 1), (role('gold'), 9.6, 1), (role('light'), 1.8, .9)))}</g>
{"".join(f"<path class='draw' pathLength='100' stroke-dasharray='100 101' d='{DEM}' style='stroke:{c};animation-delay:.3s' stroke-width='{w}' transform='translate(0 {d})' stroke-opacity='{o}'/>" for c, w, d, o in ((role('wine'), 7, 6, .5), (role('crust'), 6.4, 0, 1), (role('light'), 4, 0, 1), (role('gold'), 1.4, 1.2, 1)))}</g>
{each("__s", f"<g transform='translate({N(_wx)} {FLOOR})'><g class='drop' style='{after('0.5 + 0.09 * Semaine[Rang]')}'>" + when("[@s] > 0", "<g transform='translate(6 4)' opacity='.5'>" + stack("[@s]", "om") + "</g>" + stack("[@s]", "pk")) + when("[@m] > 0", stack("[@m]", "vi"))
  + "<text x='28' y='" + N(f"0 - {PH} * ( INT ( ( [@s] + [@m] - 1 ) / 400 ) + 1 ) - 9") + "' class='" + pick("[@m] > 0", "title d", "body b") + "' text-anchor='middle' style='fill:" + pick("[@m] > 0", role("gold"), role("cream")) + "'>" + T(f'IF ( [@m] > 0, "−" & {num("[@m]")}, {num("[@s]")} )') + "</text></g>"
  + when("__r > 0 && [@0] > 0 && [@0] < [@s]", f"<path class='fade' d='M-4 {N(f'0 - {PH} * [@0] / 400')}H60' style='stroke:{role('cream')};animation-delay:1.8s' stroke-width='1.8' stroke-dasharray='4 3'/>") + "</g>")}
{say(X - 2, 428, "la demande", "lead", "light", italic=True)}{words(X - 2, 446, "un spaghetti, tonnes par semaine", "small", "on-red")}{say(656, N(_ly('__pmax') + ' - 16'), T(f'"la production, " & {num("__pmax")} & "{NB}t" & IF ( __r = 0, " par semaine", " au plus fort" )'), "lead", "gold", italic=True)}
{when("__r > 0", words(1400, 846, "trait clair sur les piles : stock sans renfort", "small", "cream", anchor="end"))}
<g class='up' style='animation-delay:1.2s'>{words(X + STEP * 7 + 28, 188, T(num('MAXX ( __s, [@d] )') + f' & "{NB}t"'), "title d", "light", False, "middle")}</g></g>""", STATE + "VAR __pmax = MAXX ( __s, [@p] ) ")

# Le choix et son coût -----------------------------------------------------------------------------------------------------------------
_cx, TALL, BASE = "( 62 + Renfort[Renfort] / 5 * 66 )", 130, 560
_bar = lambda below, v, fill: f"<rect x='{N(_cx)}' y='{N(f'{BASE} - {TALL} * ( {below} + {v} ) / __top')}' width='54' height='{N(f'{TALL} * {v} / __top')}' fill='{fill}'/>"
_key = lambda x, fill, label: f"<rect x='{x}' y='384' width='11' height='11' rx='2' fill='{fill}'/>" + words(x + 17, 394, label, "small", "muted")
_strand = lambda i, a, b, c: f"<pattern id='{i}' width='5.4' height='20' patternUnits='userSpaceOnUse'><rect width='5.4' height='20' fill='{a}'/><rect x='.6' width='4.3' height='20' fill='{b}'/><rect x='1.3' width='1.2' height='20' fill='{c}'/></pattern>"
COUT = svg(490, 810, f"""<defs>{_strand('st', '#8A4A0E', '#F3BF48', '#FFF0B8')}{_strand('hs', '#5E2F0C', '#B9793A', '#E2B27A')}</defs><g transform='translate(0 -90)'>
<g class='up'>{say(M - 4, 236, T(num('__manque')), 'hero')}</g><g class='up' style='animation-delay:.12s'>{say(M + 2, 280, T('__line1'), 'title', 'cream', italic=True)}</g><g class='up' style='animation-delay:.24s'>{words(M + 2, 308, T('__line2'), 'lead', 'on-red')}</g>
{paper(40, 328, 432, 308)}{say(60, 364, "Le prix de chaque choix", 'title', 'ink')}{words(452, 364, "milliers de TND", "small", "muted", anchor="end")}
{_key(60, '#C10F28', 'ventes perdues')}{_key(186, 'url(#hs)', 'heures en plus')}{_key(304, 'url(#st)', 'stockage')}
{each("__c", f"<g class='rise' style='{after('0.07 * Renfort[Renfort] / 5')}' opacity='{pick('Renfort[Renfort] = __r', '1', '.45')}'>" + _bar("0", "[@k]", "url(#st)") + _bar("[@k]", "[@h]", "url(#hs)") + _bar("( [@k] + [@h] )", "[@l]", "#C10F28") + "</g>"
  + words(N(f"{_cx} + 27"), N(f"{BASE - 7} - {TALL} * [@c] / __top"), I("[@c]"), "body", S(f'IF ( Renfort[Renfort] = __best, "{role("green")}", IF ( Renfort[Renfort] = __r, "{role("red-strong")}", "{role("muted")}" ) )'), True, "middle"))}
<rect x='54' y='{BASE + 6}' width='406' height='46' rx='10' style='fill:{role('tray')}'/>{words(60, 625, "Renfort du 4 janvier au 28 février, en %", "small", "muted")}
{paper(40, 648, 432, 230)}{words(456, 667, f"TND/t : perte {data.LOST}, heures {data.OVERTIME}, stock {data.STORAGE}", "cap", "muted", anchor="end")}{say(60, 668, "Du 1er févr. au 15 mars", "lead", "ink")}</g>""",
    'VAR __r = SELECTEDVALUE ( Renfort[Renfort], 0 ) VAR __manque = COALESCE ( [Manque], 0 ) VAR __c = ADDCOLUMNS ( ALL ( Renfort[Renfort] ), "@l", CALCULATE ( COALESCE ( [Coût ventes perdues], 0 ) ), "@h", CALCULATE ( COALESCE ( [Coût heures], 0 ) ), "@k", CALCULATE ( COALESCE ( [Coût stockage], 0 ) ), "@c", CALCULATE ( [Coût total] ) ) '
    'VAR __top = MAXX ( __c, [@c] ) VAR __mini = TOPN ( 1, __c, [@c], ASC ) VAR __best = MINX ( __mini, Renfort[Renfort] ) '
    f'VAR __line1 = IF ( __manque = 0, "tonne manquante", "tonnes manquantes" ) & IF ( __r = 0, " sans renfort", " avec " & __r & "{NB}% de plus" ) '
    f'VAR __line2 = IF ( __r = __best, "C\'est le choix le moins cher : " & {num("[Coût total]")} & " kTND.", "Le moins cher : " & __best & "{NB}% de plus, " & {num("MINX ( __mini, [@c] )")} & " kTND." )')
# Le tableau ne montre que les sept semaines autour de la pénurie : hors d'elles, ces mesures sont vides et Power BI retire la ligne.
FIRST = 6
SEPT = {f"{m} autour du ramadan": (f"IF ( SELECTEDVALUE ( Semaine[Rang], 0 ) >= {FIRST}, [{m}] )", "#,0") for m in ("Demande", "Production", "Stock", "Manque")}
CARDS = {"Card soir": SOIR, "Card lanterne": LAMPE, "Card piles": PILES, "Card coût": COUT}
