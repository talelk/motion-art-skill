"""Ventes. Qu'est-ce qui se vend, et où cela part ?

objet : cent spaghettis sortent du paquet et se posent devant les six débouchés. 1 brin = 1 % du tonnage.
choix : un débouché. Ses brins restent éclairés, les autres retombent dans l'ombre, le grand chiffre, la phrase, les mois et les familles suivent.
mêmes chiffres en natif : le tableau des familles, et les six boutons au bout des brins.
"""

import data
from cuisine import LOGO, M, NB, W, blots, cloth, ear, foot, head, motes, num, one, paper, pct, pick, say, signed
from system import N, T, after, each, line, role, svg, words

# Une étiquette par débouché, numérotée comme un menu : l'ordre alphabétique des boutons natifs suit alors celui des brins.
ORDER = ["Épiceries", "Grossistes", "Grandes surfaces", "Libye", "Autres pays", "Algérie"]
LABEL = {m: f"{i}. {m}" for i, m in enumerate(ORDER, 1)}
_cols, _rows = data.TABLES["Debouche"]
DEBOUCHE = ([*_cols, ("Assiette", "string"), ("Couvert", "int64")], [(*r, LABEL[r[0]], ORDER.index(r[0])) for r in _rows])

TOP, STEP, END = 122, 82, 1062  # première étiquette, pas des boutons, bout des brins
BAND = (330, 556)  # milieu de la bande de papier

PARTS = ('VAR __a = ADDCOLUMNS ( ALL ( Debouche ), "@s", CALCULATE ( COALESCE ( [Tonnes], 0 ) ) ) VAR __all = SUMX ( __a, [@s] ) '
         'VAR __c = ADDCOLUMNS ( __a, "@g", VAR __o = Debouche[Couvert] RETURN DIVIDE ( COALESCE ( SUMX ( FILTER ( __a, Debouche[Couvert] < __o ), [@s] ), 0 ), __all ) ) '
         'VAR __nom = SELECTEDVALUE ( Debouche[Débouché], "" ) VAR __on = CONCATENATEX ( VALUES ( Debouche[Débouché] ), "|" & Debouche[Débouché] & "|", "" ) ')
IS_ON = 'CONTAINSSTRING ( __on, "|" & Debouche[Débouché] & "|" )'
_v = "( ( Brin[Brin] - 0.5 ) / 100 )"
_mine = "FILTER ( __c, Debouche[Couvert] = __k )"
BRINS = (PARTS + f'VAR __p = ADDCOLUMNS ( ALL ( Brin[Brin] ), "@k", MAXX ( FILTER ( __c, [@g] <= {_v} && [@s] > 0 ), Debouche[Couvert] ) ) '
         f'VAR __b = ADDCOLUMNS ( __p, "@y", VAR __k = [@k] RETURN {TOP + STEP / 2} + {STEP} * __k + 290 * ( {_v} - MAXX ( {_mine}, [@g] + DIVIDE ( [@s], __all ) / 2 ) ), '
         f'"@on", VAR __k = [@k] RETURN MAXX ( {_mine}, IF ( {IS_ON}, 1, 0 ) ) ) ')
# dans le paquet, les brins se serrent sur la hauteur de la bande, un peu mêlés
_j = "( 9 * SIN ( Brin[Brin] * 2.4 ) )"
_q = f"( {_v} - 0.5 )"
_left = f"{BAND[1] + 46} + 138 * {_q} + 1.7 * {_j}"
_mid = f"{BAND[1]} + 92 * {_q} + {_j}"
_out = f"{BAND[1] - 34} + 112 * {_q} + {_j}"
_tip = f"{END} - 9 * MOD ( Brin[Brin] * 7, 5 )"
ROAD = f"M-20 {N(_left)}L{BAND[0] - 40} {N(_mid + ' + 8')}C{BAND[0] + 210} {N(_out + ' - 10')} {BAND[0] + 330} {N('[@y]')} {N(_tip)} {N('[@y]')}"


def strands(n=10):
    """Dix couches de dix brins. Chaque couche a son bord sombre, son corps et son reflet : le croisement se lit."""
    hues = ("gold", "durum", "amber", "gold", "ring", "durum", "gold", "amber", "durum", "gold")
    defs = "".join(f"<path id='s{i}' d='{each(f'FILTER ( __b, [@on] = 1 && MOD ( Brin[Brin] * 3, {n} ) = {i} )', ROAD)}'/>" for i in range(n))
    off = f"<path d='{each('FILTER ( __b, [@on] = 0 )', ROAD)}' stroke-width='3.6' style='stroke:{role('wine')}' opacity='.42'/><path d='{each('FILTER ( __b, [@on] = 0 )', ROAD)}' stroke-width='1' style='stroke:{role('seam')}' opacity='.4'/>"
    shade = "".join(f"<use href='#s{i}'/>" for i in range(n))
    body = "".join(f"<g clip-path='url(#po{i * 3 % 5})'><g style='stroke:{role('crust')}' stroke-width='5'><use href='#s{i}'/></g><g style='stroke:{role(h)}' stroke-width='3.7'><use href='#s{i}'/></g><g style='stroke:{role('light')}' stroke-width='1' transform='translate(-.3 -1.1)'><use href='#s{i}'/></g></g>" for i, h in enumerate(hues))
    return defs, (f"<g class='nl'>{off}<g clip-path='url(#po0)' style='stroke:{role('wine')}' stroke-width='7' opacity='.4' transform='translate(7 13)'>{shade}</g>{body}</g>")


def band():
    """La bande de papier qui tient le paquet, avec le logo."""
    x, y = BAND
    d = f"M{x - 44} {y - 70}Q{x - 50} {y + 4} {x - 40} {y + 76}L{x + 46} {y + 64}Q{x + 38} {y - 6} {x + 42} {y - 82}Z"
    return (f"<path d='{d}' transform='translate(9 15)' style='fill:{role('wine')}' opacity='.45'/><path d='{d}' style='fill:{role('white')}'/><path d='{d}' fill='url(#cy)'/>"
            f"<path d='M{x - 45} {y - 59}L{x + 41} {y - 71}M{x - 41} {y + 66}L{x + 45} {y + 54}' style='stroke:{role('ring')}' stroke-width='3'/>"
            f"<g transform='translate({x - 46} {y - 46}) rotate(-7.5) scale(.5)' style='fill:{role('red')}'><path d='{LOGO['rose']}'/><path d='{LOGO['word']}'/></g>")


_defs, _body = strands()
GLINT = f"<g class='nl' clip-path='url(#po4)' style='stroke:{role('white')}' stroke-width='1.8'>{each('FILTER ( __b, [@on] = 1 && MOD ( Brin[Brin], 9 ) = 4 )', f"<path class='glint' pathLength='100' stroke-dasharray='2.4 109.6' d='{ROAD}' style='{after('0 - 0.37 * MOD ( Brin[Brin], 19 )')}'/>")}</g>"
FAN = svg(W, 740, f"<defs>{_defs}{"".join(f"<clipPath id='po{k}'><rect class='pour' style='animation-delay:{.11 * k:.2f}s' y='60' width='{END + 20}' height='700'/></clipPath>" for k in range(5))}<linearGradient id='cy' x1='0' y1='0' x2='.08' y2='1'><stop offset='0' stop-color='#7A3A10' stop-opacity='.25'/><stop offset='.22' stop-color='#fff' stop-opacity='0'/><stop offset='.6' stop-color='#C98F33' stop-opacity='.12'/><stop offset='1' stop-color='#5A1A08' stop-opacity='.55'/></linearGradient></defs>{_body}{GLINT}{band()}", BRINS)

# Le texte au-dessus de la table --------------------------------------------------------------------------------------------
_y = f"( {TOP + STEP / 2} + {STEP} * Debouche[Couvert] )"
_lit = lambda yes, no: pick(IS_ON, role(yes), role(no))
_best = 'VAR __1 = TOPN ( 1, __a, [@s], DESC ) '
WORDS = svg(W, 660, f"""{head()}
<g class='up'>{say(M - 4, 250, T(num('[Tonnes]')), 'hero')}</g><g class='up' style='animation-delay:.15s'>{say(M + 2, 302, T('__line1'), 'head', 'cream', italic=True)}</g>
<g class='up' style='animation-delay:.3s'>{words(M + 2, 338, T('__line2'), 'lead', 'on-red')}{words(M + 2, 362, T('__line3'), 'lead', 'on-red')}</g>
{words(M + 2, 424, "1 spaghetti = 1 % du tonnage total", 'small', 'gold', True)}
{each("__c", f"<g class='up' style='{after('0.9 + 0.08 * Debouche[Couvert]')}' ><text x='1392' y='{N(_y + ' + 2')}' class='title d' text-anchor='end' style='fill:{_lit('cream', 'rest')}'>{T(num('[@s]'))}</text><text x='1392' y='{N(_y + ' + 20')}' class='small' text-anchor='end' style='fill:{_lit('on-red', 'rest')}'>{T('"t, " & ' + one('100 * DIVIDE ( [@s], __all )') + f' & "{NB}%, " & IF ( Debouche[Marché] = "Export", "export", "Tunisie" )')}</text></g>")}""",
    PARTS + _best + f'VAR __line1 = IF ( __nom = "", "tonnes en douze mois", "tonnes, " & SWITCH ( __nom, "Épiceries", "dans les épiceries", "Grossistes", "chez les grossistes", "Grandes surfaces", "en grandes surfaces", "Libye", "pour la Libye", "Algérie", "pour l\'Algérie", "pour les autres pays" ) ) '
    f'VAR __part = DIVIDE ( [Tonnes], __all ) VAR __exp = DIVIDE ( CALCULATE ( [Tonnes], Debouche[Marché] = "Export" ), __all ) VAR __prems = MINX ( __1, Debouche[Débouché] ) '
    f'VAR __line2 = IF ( __nom = "", {pct("__exp")} & " partent à l\'export, le reste en Tunisie.", {pct("__part")} & " de tout le tonnage, " & {signed("[Croissance]")} & " sur un an." ) '
    f'VAR __fam = TOPN ( 1, ADDCOLUMNS ( ALL ( Famille ), "@t", VAR __f = Famille[Nom] RETURN CALCULATE ( [Tonnes], Produit[Famille] = __f ) ), [@t], DESC ) '
    f'VAR __line3 = IF ( __nom = "", "Premier débouché : " & __prems & ", " & {num("MAXX ( __1, [@s] )")} & "{NB}t.", "Première famille : " & MINX ( __fam, Famille[Nom] ) & ", " & {num("MAXX ( __fam, [@t] )")} & "{NB}t." )')

# La carte de papier : douze petits paquets, un par mois ------------------------------------------------------------------------
PX, PY, PW, PH = 556, 634, 848, 250
_i = "( INT ( ( Mois[Mois] - MINX ( ALL ( Mois[Mois] ), Mois[Mois] ) ) / 30.42 + 0.5 ) )"
_mx = f"( {PX + 24} + 33 * {_i} )"
_mh = "( 104 * DIVIDE ( [@t], __h ) )"
FLOOR = PY + 204
INITIAL = {12: "D", 1: "J", 2: "F", 3: "M", 4: "A", 5: "M", 6: "J", 7: "J", 8: "A", 9: "S", 10: "O", 11: "N"}
_fact = lambda x, big, a, b: say(x, 788, big, "num") + words(x, 812, a, "small", "on-red") + words(x, 828, b, "small", "on-red")
MENU = svg(W, 270, f"""<g transform='translate(0 -630)'><defs><pattern id='br' width='5.5' height='200' patternUnits='userSpaceOnUse'><rect width='5.5' height='200' style='fill:{role('crust')}'/><rect x='.6' width='4.3' height='200' style='fill:{role('gold')}'/><rect x='1.4' width='1.2' height='200' style='fill:{role('light')}'/></pattern></defs>
{paper(PX, PY, PW, PH)}
{say(PX + 24, PY + 36, T('"Mois par mois"'), 'title', 'ink')}{words(PX + 418, PY + 36, "bande rouge : ramadan", "small", "muted", anchor="end")}
{line(PX + 20, FLOOR + .5, PX + 420, FLOOR + .5, "subtle")}
{each("__m", f"<g transform='translate({N(_mx)} {FLOOR})'><g class='rise' style='{after(f'0.5 + 0.05 * {_i}')}'><rect x='3' y='{N(f'0 - {_mh} + 3')}' width='27.5' height='{N(_mh + ' - 3')}' style='fill:{role('subtle')}' opacity='.6'/><rect y='{N(f'0 - {_mh}')}' width='27.5' height='{N(_mh)}' fill='url(#br)'/><rect x='-1.5' y='{N(f'0 - {_mh} * 0.52')}' width='30.5' height='13' rx='1.5' style='fill:{pick('Mois[Ramadan] = 1', role('red'), '#EBD3A4')}' stroke='#8A4A0E' stroke-opacity='.35' stroke-width='.8'/></g>"
  + words("13.7", N(f"0 - {_mh} - 7"), T(one("[@t] / 1000")), "cap", pick("Mois[Ramadan] = 1", role("red"), role("muted")), anchor="middle") + "</g>", "Mois[Mois]")}
{"".join(words(PX + 24 + 33 * i + 13.7, FLOOR + 17, INITIAL[m.month], "cap", "muted", anchor="middle") for i, m in enumerate(data.MONTHS))}
{words(PX + 24, FLOOR + 36, T('"milliers de tonnes, " & __ou'), "cap", "muted")}
{line(PX + 442, PY + 22, PX + 442, PY + PH - 22, "line")}{say(PX + 464, PY + 36, "Les familles", 'title', 'ink')}{words(PX + PW - 24, PY + 36, T('__ou'), "small", "muted", anchor="end")}
{words(M + 2, 742, "Publié par la marque", "small", "gold", True)}{_fact(M, "1997", "naissance", "de la marque")}{_fact(M + 114, "N° 1", "des pâtes", "en Tunisie")}{_fact(M + 228, "63", "pays livrés", "à l'export")}{_fact(M + 330, "520 t", "par jour de capacité,", "au moins")}
{words(M + 2, 860, "Sources : warda.tn et rose-blanche.com. Tout le reste est fictif.", "cap", "on-red")}{foot()}</g>""",
    'VAR __m = ADDCOLUMNS ( ALL ( Mois ), "@t", CALCULATE ( [Tonnes] ) ) VAR __h = MAXX ( __m, [@t] ) VAR __ou = SWITCH ( SELECTEDVALUE ( Debouche[Débouché], "" ), "", "tous les débouchés", "Épiceries", "épiceries", "Grossistes", "grossistes", "Grandes surfaces", "grandes surfaces", "Autres pays", "autres pays", SELECTEDVALUE ( Debouche[Débouché] ) ) ')

TEXTS = [(0, 90, 500, 440), (30, 725, 545, 900), (1080, 20, 1440, 620)]
GROUND = cloth(ear(905, 118, 64, 1.0) + ear(742, 92, 82, .82) + blots(240, 7, (760, 250), (210, 70), keep=TEXTS) + blots(90, 3, (470, 690), (80, 60), keep=TEXTS), flour=(800, 230, 430, 230))
TRAY = f"<rect x='1084' y='{TOP - 8}' width='324' height='{STEP * 6 + 16}' rx='14' style='fill:{role('wine')}' opacity='.5'/>" + "".join(line(1100, TOP + STEP * k, 1392, TOP + STEP * k, "deep") for k in range(1, 6))
LIFE = svg(W, 620, TRAY + motes(20, 5, (420, 120, 620, 400)))
CARDS = {"Card nappe": GROUND, "Card air": LIFE, "Card brins": FAN, "Card dit ventes": WORDS, "Card carnet": MENU}
