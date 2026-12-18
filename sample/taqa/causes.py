"""Pourquoi le résultat d'exploitation a-t-il changé ? Une cascade entre deux années au choix.

Le modèle calcule l'effet de chaque poste, les trie et nomme le premier. Les effets redonnent exactement la variation publiée.
"""
from story import BRIDGE_CSS, bridge, level
from system import N, T, box, role, when, words

from commun import M, W, dec, num, scene, title

X0, STEP, WIDE, TOP, PX = 560, 106, 78, 196, 0.38  # premier pilier, pas, largeur, haut et pixels par million de dirhams
VARS = ('VAR __a = [Année de départ] VAR __b = [An] VAR __from = [Résultat de départ] VAR __to = [Résultat d\'arrivée] VAR __gap = __to - __from VAR __top = MAX ( __from, __to ) '
        'VAR __first = TOPN ( 1, ALL ( Causes ), IF ( __gap < 0, 1, -1 ) * [Effet], ASC ) VAR __who = MAXX ( __first, Causes[Sujet] ) VAR __big = MAXX ( __first, [Effet] ) '
        'VAR __pair = TOPN ( 2, ALL ( Causes ), IF ( __gap < 0, 1, -1 ) * [Effet], ASC ) VAR __two = IF ( __gap < 0, MAXX ( __pair, [Effet] ), MINX ( __pair, [Effet] ) ) VAR __next = MAXX ( FILTER ( ALL ( Causes ), [Effet] = __two ), Causes[Sujet] ) ')
high = lambda v: level(v, TOP, PX)


def pillar(x, value, year, margin, wait):
    """Seul le sommet compte : le pied s'efface pour dire que la hauteur est coupée."""
    y = high(value)
    return (f"<g class='up' style='animation-delay:{wait}s'><rect x='{x}' y='{N(y)}' width='{WIDE}' height='{N(f'500 - {y}')}' fill='url(#foot)'/>{box(x, N(y), WIDE, 5, 'white', 2)}"
            + words(x + WIDE // 2, N(f"{y} - 30"), T(f'"" & {year}'), "small", "on-blue", anchor="middle") + words(x + WIDE // 2, N(f"{y} - 10"), T(num(value)), "title", "white", anchor="middle")
            + words(x + WIDE // 2, 520, T(margin), "small", "on-blue", anchor="middle") + "</g>")


signed0 = lambda e: f'FORMAT ( ROUND ( {e}, 0 ), "+#,0;-#,0;0", "fr-FR" )'
_end = X0 + 7 * STEP
SAME = "__a = __b"
HERO = scene(f"""{when(SAME, words(980, 320, "Choisir deux années différentes pour voir la cascade.", "lead", "on-blue", anchor="middle"), f'''{pillar(X0, "__from", "__a", f'"marge " & {dec("100 * [Marge de départ]")} & " %"', 0)}{bridge("Causes", "Effet", "Rang de la cause", ("Ligne 1", "Ligne 2"), X0 + STEP, STEP, WIDE, TOP, PX, 520, signed0)}
<path class='fade' style='animation-delay:2s;stroke:{role("on-blue")}' d='M{_end - STEP + WIDE} {N(high("__to"))}h{STEP - WIDE}' stroke-dasharray='3 4' opacity='.7'/>{pillar(_end, "__to", "__b", f'"marge " & {dec("100 * [Marge d\'arrivée]")} & " %"', 2)}''')}
{title(124, "\"Le résultat d'exploitation\"", f'IF ( {SAME}, "ne bouge pas.", IF ( __gap < 0, "perd ", "gagne " ) & {num("ABS ( __gap )")} & " MDH." )', f'IF ( {SAME}, "Une seule année est choisie.", "Première cause : " & __who & ", " & {signed0("__big")} & " MDH." )')}
{box(M, 222, 396, 82, "tray", "tile")}{words(M + 16, 247, "De", "body", "white", True)}{words(M + 16, 287, "À", "body", "white", True)}
<g class='up' style='animation-delay:.4s'>{words(M, 344, T(f'IF ( {SAME}, "", IF ( DIVIDE ( __big, __gap ) > 1, "À elle seule, cette cause dépasse la variation totale.", "À elle seule, cette cause explique " & {num("100 * DIVIDE ( __big, __gap )")} & " % de l\'écart." ) )'), "body", "white")}
{words(M, 364, T(f'IF ( {SAME}, "", IF ( __a > __b, "Lecture à rebours : l\'année d\'arrivée est la plus ancienne.", IF ( __two * __gap > 0, "Vient ensuite : " & __next & ", " & {signed0("__two")} & " MDH.", "Aucun autre poste ne va dans le même sens." ) ) )'), "body", "on-blue")}</g>
<g class='up' style='animation-delay:.5s'>{words(M, 412, "Énergie nette = frais d'énergie facturés moins", "small", "on-blue")}{words(M, 428, "achats et charges externes. Le pied des deux", "small", "on-blue")}{words(M, 444, "piliers est coupé : lire l'écart, pas la hauteur.", "small", "on-blue")}</g>""",
             "Comptes consolidés publiés, en millions de dirhams (MDH)", VARS, f"<linearGradient id='foot' x1='0' y1='0' x2='0' y2='1'><stop offset='0' style='stop-color:{role('sky')};stop-opacity:.85'/><stop offset='1' style='stop-color:{role('sky')};stop-opacity:0'/></linearGradient><style>{BRIDGE_CSS}</style>")
