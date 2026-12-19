"""Page 3, « Les liasses » : cinq piles de liasses, une par année. Les liasses gagnées depuis l'année choisie sortent de la pile de 2025."""
import math

from pages import TREND  # la tendance en cellule de la v1
from system import N, S, T, box, each, role, svg, tone, when, words
from taille import headline, num, rosette, sheet, waves

from data import DEPOSITS, LOANS, PAYMENTS, YEARS

VIEWS = {"Dépôts": DEPOSITS, "Crédits": LOANS, "Paiements": PAYMENTS}
X0, PITCH, WIDE, BASE, B, DX, DY = 84, 210, 140, 634, 11, 44, 26  # première pile, pas, largeur, sol, hauteur d'une liasse, profondeur
HUES = ["ink", "mid", "pale", "subtle", "blue"]
hue = lambda view, j, name: "red" if name == "Contentieux" else HUES[j] if view != "Paiements" else ("pale", "mid")[j]
unit = lambda view: 50 if view == "Paiements" else 200

PILES = ([("Vue", "string"), ("Poste", "string"), ("Ordre", "int64"), ("Année", "int64"), ("Teinte", "string"), ("Hauteur", "double"), ("Dessous", "double")],
         [(view, k, j, y, f"var(--{hue(view, j, k)})", round(v[i] / 1000 / unit(view) * B, 2), round(sum(u[i] for u in list(posts.values())[:j]) / 1000 / unit(view) * B, 2))
          for view, posts in VIEWS.items() for j, (k, v) in enumerate(posts.items()) for i, y in enumerate(YEARS)])
DEPART = ([("Depuis", "int64")], [(y,) for y in YEARS[:-1]])

SLOPE = math.degrees(math.atan(DY / DX))
EDGES = [(0, 0), (2, -1), (-1, 1), (1, -2), (-2, 0)]  # les liasses ne sont jamais parfaitement alignées


def bundles():
    """Deux trames : la tranche de face et la tranche de côté, cinq liasses chacune."""
    front = side = ""
    for k, (a, b) in enumerate(EDGES):
        y = B * k
        front += f"<rect x='{4 + a}' y='{y + .6}' width='{WIDE + b - a}' height='{B - 1.2}' rx='1.6' style='fill:{role('paper')};stroke:{role('note')}' stroke-width='.7'/><path d='M{6 + a} {y + 3.2}H{WIDE + 2 + b}M{6 + a} {y + 5.6}H{WIDE + 2 + b}M{6 + a} {y + 8}H{WIDE + 2 + b}' style='stroke:{role('edge')}' stroke-width='.7'/>"
        side += f"<rect y='{y + .6}' width='{DX}' height='{B - 1.2}' style='fill:{role('edge')};stroke:{role('note')}' stroke-width='.7'/><path d='M0 {y + 3.2}H{DX}M0 {y + 5.6}H{DX}M0 {y + 8}H{DX}' style='stroke:{role('subtle')}' stroke-width='.6'/>"
    tall = B * len(EDGES)
    lines = "".join(f"M0 {B * k + B - .6:.1f}h40" for k in range(5))
    return (f"<pattern id='fr' width='{WIDE + 8}' height='{tall}' patternUnits='userSpaceOnUse' patternTransform='translate(-4 0)'>{front}</pattern><pattern id='si' width='{DX}' height='{tall}' patternUnits='userSpaceOnUse' patternTransform='translate({WIDE} 0) skewY({-SLOPE:.2f})'>{side}</pattern>"
            f"<pattern id='jo' width='40' height='{tall}' patternUnits='userSpaceOnUse'><path d='{lines}' style='stroke:{role('paper')}' stroke-width='1.3' opacity='.75'/></pattern>")


TOPS = (f"<g id='top'><g transform='matrix(1 0 {-DX / 66:.4f} {DY / 66:.4f} {DX} {-DY})'><rect width='{WIDE}' height='66' style='fill:{role('paper')};stroke:{role('note')}'/><rect width='{WIDE}' height='66' fill='url(#wv)'/><rect x='4' y='4' width='{WIDE - 8}' height='58' style='fill:none;stroke:{role('blue')}'/>"
        f"<g transform='translate(34 33) scale(.34)' class='n' stroke-width='1.6'><use href='#t3'/></g><rect x='54' width='34' height='66' style='fill:{role('cut')}' opacity='.9'/><path d='M54 0V66M88 0V66' style='stroke:{role('note')}'/><path d='M100 22H130M100 30H130M100 38H124' style='stroke:{role('blue')}' stroke-width='2.4'/></g></g>")

V, D = "Piles[Vue] = __v", "Piles[Année]"
_x, _y = f"{X0} + {PITCH} * ( {D} - 2021 )", f"{BASE} - Piles[Dessous]"
_h = "Piles[Hauteur]"


def slab(h, hue, tint=""):
    """Un paquet de liasses de hauteur h, bande de couleur au milieu, base en 0."""
    return (f"<rect x='-4' y='{N(f'0 - {h}')}' width='{WIDE + 8}' height='{N(h)}' fill='url(#fr)'/>{tint}<path d='M{WIDE} 0l{DX}-{DY}v{N(f'0 - {h}')}l-{DX} {DY}z' fill='url(#si)'/>"
            f"<rect x='54' y='{N(f'0 - {h}')}' width='34' height='{N(h)}' style='fill:{hue}'/><rect x='54' y='{N(f'0 - {h}')}' width='34' height='{N(h)}' fill='url(#jo)'/>")


# Ce qui est gagné ou perdu par poste depuis l'année choisie, en pixels de pile.
GAIN = "( Piles[Hauteur] - [Hauteur départ] )"
out_x, out_y = -20, 12
BADLY = lambda yes, no: S(f'IF ( Piles[Poste] = "Contentieux", "{yes}", "{no}" )')  # une créance douteuse de plus n'est pas un gain
_gain = (f"<g transform='translate({N(_x)} {N(f'{_y} - {_h}')})'><g class='drawer' style='animation-delay:{N('1.1 + 0.12 * Piles[Ordre]')}s'><g transform='translate({out_x} {out_y})'>"
         f"<path d='M0 0l{-out_x}-{out_y}h{WIDE}l{out_x} {out_y}z' style='fill:{role('paper')};stroke:{role('note')}' stroke-width='.8'/><path d='M{WIDE} {N(GAIN)}l{-out_x}-{out_y}v{N(f'0 - {GAIN}')}l{out_x} {out_y}z' style='fill:{BADLY(role('red-strong'), role('gold'))}'/>"
         f"<rect width='{WIDE}' height='{N(GAIN)}' style='fill:{BADLY(role('red'), role('drawer'))};stroke:{role('note')}' stroke-width='.8'/><rect width='{WIDE}' height='{N(GAIN)}' fill='url(#gl)'/><rect x='54' width='34' height='{N(GAIN)}' style='fill:{S('Piles[Teinte]')}'/></g></g></g>")
_loss = f"<g transform='translate({N(_x)} {N(f'{_y} - {_h}')})'><path class='fade' style='animation-delay:1.4s;fill:none;stroke:{role('red')}' d='M-6 0H-26V{N(f'0 - {GAIN}')}H-6' stroke-width='1.6' stroke-dasharray='4 3'/></g>"
_slot = "( 262 + 72 * ( __n - 1 - Piles[Ordre] ) + 36 * ( 5 - __n ) )"
_mid = f"{_y} - {_h} / 2 - 13"
LABEL = (f"<g class='up' style='animation-delay:{N('1.3 + 0.1 * Piles[Ordre]')}s'><path d='M{X0 + 4 * PITCH + WIDE + 22} {N(_mid)}h24L1156 {N(_slot)}h10' style='fill:none;stroke:{role('subtle')}'/><circle cx='{X0 + 4 * PITCH + WIDE + 22}' cy='{N(_mid)}' r='3.5' style='fill:{role('paper')};stroke:{role('ink')}' stroke-width='1.6'/>"
         f"<rect x='1166' y='{N(f'{_slot} - 25')}' width='5' height='50' style='fill:{S('Piles[Teinte]')}'/>" + words(1182, N(f"{_slot} - 9"), T("Piles[Poste]"), "body", "muted")
         + f"<text x='1181' y='{N(f'{_slot} + 18')}' class='num'>{T(num('[Poste 2025]'))}<tspan dx='10' style='font-size:17px;fill:{tone('[Poste écart] < 0 || Piles[Poste] = "Contentieux"', 'red-strong', 'gold-strong')}'>{T('FORMAT ( [Poste écart], "+#,0;-#,0;0", "fr-FR" )')}</tspan></text></g>")
HERO_AT, LIST_AT, VIEW_AT, SINCE_AT = (0, 72, 1440, 622), (40, 702, 1360, 172), (1080, 88, 320, 40), (49, 648, 840, 38)
_all = f"FILTER ( ALL ( Piles ), {V} )"
_last = f"FILTER ( ALL ( Piles ), {V} && Piles[Année] = 2025 )"
_total = f"SUMX ( FILTER ( ALL ( Piles ), {V} && Piles[Année] = __d ), Piles[Hauteur] )"
MDT = f"<tspan dx='6' style='font-size:14px;font-weight:400;fill:{role('muted')}'>MDT</tspan>"
_seen = S(f'IF ( {D} = __d || {D} = 2025, "1", ".42" )')
HERO = svg(1440, 622, f"""<defs>{bundles()}{waves('wv', 'pale')}{rosette('t', 70, 34, 8, 3, 72)}<pattern id='gl' width='8' height='3.7' patternUnits='userSpaceOnUse'><path d='M0 3.2H8' style='stroke:{role('gold')}' stroke-width='.9'/></pattern>{TOPS}</defs>
<g transform='translate(0 -72)'>{headline('__one', '__two', '__three', y=116)}{box(*VIEW_AT, 'tray', 'pill')}{words(1400, 152, T('"1 liasse = " & __u & " millions de dinars"'), "small", "ink", True, "end")}
<path d='M40 {BASE + 2}H1126l44-30H88z' style='fill:{role('shade')}' opacity='.09'/><path d='M40 {BASE + 2}H1126l44-30v7l-44 30H40z' style='fill:{role('mid')}'/>{box(*SINCE_AT, 'tray', 'pill')}
{each(_all, f"<g opacity='{_seen}'><g class='drop' style='animation-delay:{N(f'0.1 * ( {D} - 2021 ) + 0.07 * Piles[Ordre]')}s'><g transform='translate({N(_x)} {N(_y)})'>{slab(_h, S('Piles[Teinte]'))}</g></g></g>", "Piles[Année] * 10 + Piles[Ordre]")}
{"".join(f"<g opacity='{S(f'IF ( {y} = __d || {y} = 2025, {chr(34)}1{chr(34)}, {chr(34)}.42{chr(34)} )')}'><g class='drop' style='animation-delay:{.1 * i + .4:.1f}s'><use href='#top' transform='translate({X0 + PITCH * i} {N(f'{BASE} - __t{y}')})'/></g></g>" + f"<text x='{X0 + PITCH * i + (WIDE + DX) // 2}' y='{N(f'{BASE - DY - 12} - __t{y}')}' text-anchor='middle' class='num' style='font-size:{26 if y == 2025 else 20}px;fill:{S(f'IF ( {y} = __d || {y} = 2025, {chr(34)}{role("ink")}{chr(34)}, {chr(34)}{role("muted")}{chr(34)} )')}'>{T(num(f'__m{y}'))}{MDT if y == 2025 else ''}</text>" for i, y in enumerate(YEARS))}
{each(_last, when("[Poste écart] > 0", _gain, _loss), "Piles[Ordre]")}{each(_last, LABEL, "Piles[Ordre]")}
<g class='u' stroke-width='2.5'><path d='M44 {N(f'{BASE} - {_total}')}H1120' stroke-dasharray='9 5'/></g>{words(46, N(f'{BASE - 8} - {_total}'), T('"" & __d'), "small", "uv", True)}
{words(X0 + 4 * PITCH + WIDE // 2, 672, T('"2025 contre " & __d'), "body", "ink", True, "middle")}{words(1166, 672, "montant 2025 et écart, en MDT", "small", "muted")}</g>""",
           f'VAR __v = SELECTEDVALUE ( Postes[Vue], "Dépôts" ) VAR __d = SELECTEDVALUE ( Depart[Depuis], 2021 ) VAR __u = IF ( __v = "Paiements", 50, 200 ) VAR __n = COUNTROWS ( {_last} ) '
           + "".join(f"VAR __t{y} = SUMX ( FILTER ( ALL ( Piles ), {V} && Piles[Année] = {y} ), Piles[Hauteur] ) " for y in YEARS)
           + "".join(f"VAR __m{y} = CALCULATE ( [Montant], Postes[Année] = {y} ) " for y in YEARS)
           + 'VAR __w = TOPN ( 1, ADDCOLUMNS ( FILTER ( VALUES ( Postes[Poste] ), [Part 2025] > 0.05 ), "@g", [Évolution départ] ), [@g], DESC ) VAR __best = MINX ( __w, Postes[Poste] ) '
           'VAR __one = IF ( __v = "Dépôts", "Les dépôts", IF ( __v = "Crédits", "Les crédits bruts", "Retraits et paiements" ) ) & " ont pris" VAR __two = FORMAT ( 100 * [Évolution départ], "0", "fr-FR" ) & " % depuis " & __d & "." '
           'VAR __three = __best & " : " & FORMAT ( 100 * MINX ( __w, [@g] ), "+0;-0;0", "fr-FR" ) & " %, la plus forte hausse des grands postes. " & IF ( __v = "Crédits", "En doré, les crédits ajoutés ; en rouge, les baisses et le contentieux.", "En doré, les liasses gagnées." )')

MEASURES = {
    "Piles": {"Poste 2025": ("VAR __p = SELECTEDVALUE ( Piles[Poste] ) VAR __q = SELECTEDVALUE ( Piles[Vue] ) RETURN SUMX ( FILTER ( ALL ( Postes ), Postes[Poste] = __p && Postes[Vue] = __q && Postes[Année] = 2025 ), Postes[Montant kTND] ) / 1000", "#,0"),
              "Poste départ": ("VAR __p = SELECTEDVALUE ( Piles[Poste] ) VAR __q = SELECTEDVALUE ( Piles[Vue] ) VAR __d = SELECTEDVALUE ( Depart[Depuis], 2021 ) RETURN SUMX ( FILTER ( ALL ( Postes ), Postes[Poste] = __p && Postes[Vue] = __q && Postes[Année] = __d ), Postes[Montant kTND] ) / 1000", "#,0"),
              "Poste écart": ("ROUND ( [Poste 2025], 0 ) - ROUND ( [Poste départ], 0 )", "+#,0;-#,0;0"),
              "Hauteur départ": ('[Poste départ] / IF ( SELECTEDVALUE ( Piles[Vue] ) = "Paiements", 50, 200 ) * 11', "0.0")},
    "Depart": {"Montant départ": ("VAR __d = SELECTEDVALUE ( Depart[Depuis], 2021 ) RETURN CALCULATE ( [Montant], Postes[Année] = __d )", "#,0"),
               "Écart départ": ("ROUND ( [Montant 2025], 0 ) - ROUND ( [Montant départ], 0 )", "+#,0;-#,0;0"),
               "Évolution départ": ("DIVIDE ( [Montant 2025], [Montant départ] ) - 1", "+0%;-0%;0%")}}
CARDS = {"Card liasses": HERO, "Card tendance": TREND, "Card cadre postes": svg(1360, 180, sheet(0, 0, 1360, 172)),
         "Card pied liasses": svg(860, 20, words(0, 14, "Rapport annuel 2025, pages 24 à 29. Crédits bruts avant provisions ; autres : ressources spéciales, créances rattachées. Encre verte : niveau de départ.", "cap", "muted"))}
