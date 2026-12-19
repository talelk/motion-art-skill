"""Page 4, « La planche » : vingt-cinq billets non coupés, un par scénario. Le billet choisi est agrandi et recoupé à l'échelle du résultat."""
from system import N, S, T, box, each, role, svg, tone, when, words
from taille import chain, dec, engraved, hatch, headline, polar, rosette, shadow, sheet, signed, waves

X0, Y0, CW, CH, PX, PY = 160, 214, 144, 78, 150, 84  # première case, taille, pas
HERO_AT, RATIO_AT, EVEN_AT, LIST_AT = (0, 72, 1440, 610), (40, 694, 400, 180), (460, 694, 460, 180), (950, 694, 450, 180)
MARGIN_AT, COST_AT = (155, 160, 750, 36), (40, 211, 92, 420)
Z, BX, BY, BH = 1.95, 958, 232, 176  # pixels par MDT du billet agrandi, sa place, sa hauteur
_a, _b = "( Marge[Variation] + 10 ) / 5", "Frais[Variation] / 3"
BAD = "[Écart affiché] < -0.05"
MINI = (f"<g id='s'><rect width='{CW}' height='{CH}' style='fill:{role('paper')}'/><rect width='{CW}' height='{CH}' fill='url(#wv)' opacity='.8'/><rect x='3.5' y='3.5' width='{CW - 7}' height='{CH - 7}' fill='none' stroke='currentColor' stroke-width='.8'/><rect x='6' y='6' width='{CW - 12}' height='{CH - 12}' fill='none' stroke='currentColor' stroke-width='.5' opacity='.6'/>"
        f"<path d='M88 55V69' style='stroke:{role('ink')}' stroke-width='1.4'/><g transform='translate(36 34) scale(.3)' fill='none' stroke='currentColor' stroke-width='1.5'><use href='#t3'/></g></g>")
_gap = "[Écart affiché]"


def cell(r, gap, coef):
    """Un petit billet : le résultat, l'écart, et une barre qui part de la ligne de 2025."""
    return (f"<use href='#s'/><text x='132' y='34' text-anchor='end' class='num v22'>{T(dec(r))}</text><text x='132' y='51' text-anchor='end' class='small b {S(f'IF ( {gap} < -0.05, {chr(34)}rd{chr(34)}, {chr(34)}bl{chr(34)} )')}'>{T(signed(gap))}</text>"
            f"<rect x='{N(f'88 + 1.4 * MIN ( 0, {gap} )')}' y='58' width='{N(f'1.4 * ABS ( {gap} )')}' height='8' fill='currentColor'/>" + f"<text x='12' y='68' class='cap b uv'>{T(dec(f'100 * {coef}'))} %</text>")


CELLS = each("ALL ( Marge[Variation] )", each("FILTER ( ALL ( Frais[Variation] ), NOT ( Marge[Variation] = __m && Frais[Variation] = __f ) )", f"<g transform='translate({N(f'{X0} + {PX} * {_a}')} {N(f'{Y0} + {PY} * {_b}')})'><g class='fade' style='color:{tone(BAD, 'red', 'blue')};animation-delay:{N(f'0.06 * ( {_a} + {_b} )')}s'>" + cell("[Résultat affiché]", _gap, "[Coefficient simulé]") + "</g></g>", "Frais[Variation]"), "Marge[Variation]")
marks = "".join(f"M{x} {y}v{d}" for k in range(6) for x in [X0 - 3 + PX * k] for y, d in ((201, 8), (636, 8)) if y == 201 or k in (0, 5)) + "".join(f"M{x} {y}h{d}" for y in [Y0 - 3 + PY * k for k in range(6)] for x, d in ((147, 8), (910, 8)))
register = "".join(f"<g transform='translate({x} {y})'><circle r='5'/><path d='M-8 0H8M0-8V8'/></g>" for x, y in ((150, 638), (915, 206)))
KEYS = "".join(f"<rect x='{x}' y='634' width='10' height='10' style='fill:{role(c)}'/>" + words(x + 15, 643, t, "cap", "muted") for x, c, t in ((180, "blue", "au moins le résultat de 2025"), (360, "red", "en dessous"), (455, "gold", "votre choix"), (560, "ink", "trait noir : 2025 ; la barre donne l'écart")))
_lossw, _keep = f"{Z} * MAX ( 0, 0 - __g )", f"{Z} * MIN ( __r, __r0 )"


def big():
    """Le billet agrandi : sa largeur est le résultat. Une perte est une bande coupée, un gain une bande dorée ajoutée."""
    art = (f"<g id='big'><rect width='420' height='{BH}' fill='url(#iris)'/><rect width='420' height='{BH}' fill='url(#wv)'/><g transform='translate(150 88)'><circle r='80' style='fill:{role('paper')}'/><g class='o' stroke-width='.7'><use href='#r4'/></g></g>"
           f"<rect x='8' y='8' width='420' height='14' fill='url(#ch)'/><rect x='8' y='{BH - 22}' width='420' height='14' fill='url(#ch)'/><path class='n' d='M420 7H7V{BH - 7}H420' stroke-width='.9'/><g transform='translate(330 88) scale(.6)' class='n' stroke-width='.9'><use href='#t3'/></g><text x='16' y='30' class='micro' style='font-size:6px;fill:{role('blue')}'>{'MAQUETTE SANS VALEUR · ' * 5}</text></g>")
    kept = f"<clipPath id='k'><rect width='{N(_keep)}' height='{BH}'/></clipPath>{shadow(N(_keep), BH, 1.2)}<g clip-path='url(#k)'><use href='#big'/></g>"
    lost = when("__g < -0.05", f"<g transform='translate({N(f'{_keep} + 2')} 18)'><g class='cut' style='--x:-2px;--y:-18px;--a:-1.5deg'><g transform='rotate(1.5)'><clipPath id='l'><rect width='{N(_lossw)}' height='{BH}'/></clipPath>{shadow(N(_lossw), BH)}<g clip-path='url(#l)'><use href='#big' x='{N(f'0 - {_keep}')}'/><rect width='{N(_lossw)}' height='{BH}' fill='url(#hr)'/></g><rect width='{N(_lossw)}' height='{BH}' style='fill:none;stroke:{role('red')}' stroke-width='1.4'/></g></g></g>")
    more = when("__g > 0.05", f"<g transform='translate({N(_keep)} 0)'><g class='wide' style='animation-delay:.9s'><rect width='{N(f'{Z} * __g')}' height='{BH}' style='fill:{role('gold')}'/><rect width='{N(f'{Z} * __g')}' height='{BH}' fill='url(#hp)'/></g></g>")
    return art, kept + lost + more + f"<path d='M{N(f'{Z} * __r0')} -14V{BH + 6}' stroke-dasharray='4 3' style='stroke:{role('ink')}' stroke-width='1.2'/>" + words(N(f"{Z} * __r0"), -19, T(f'"2025 : " & {dec("__r0")}'), "small", "ink", True, "middle") + engraved("res", 150, 104, 50, T(dec("__r")), "blue", "h", "middle") + words(150, 126, "MDT", "small", "ink", True, "middle")


_art, _note = big()
STEPS = [("Marge d'intérêts", "[Effet marge]"), ("Frais généraux", "[Effet frais]"), ("Impôt, au taux de 2025", "__tax"), ("Écart de résultat", "__g")]
AXIS, S2 = 1300, 3.2


def bridge():
    out = f"<path d='M{AXIS} 452V566' style='stroke:{role('subtle')}'/>"
    for i, (name, e) in enumerate(STEPS):
        y, last = 468 + 30 * i, i == 3
        hue = tone(f"{e} < 0", "red", "gold" if last else "blue")
        out += (line(y - 19) if last else "") + words(BX, y, name, "body", "ink", last) + f"<text x='{AXIS - 112}' y='{y}' text-anchor='end' class='s b' style='font-size:17px'>{T(signed(e))}</text>"
        out += f"<g class='fade' style='animation-delay:{.8 + .15 * i:.2f}s'><rect x='{N(f'{AXIS} + {S2} * MIN ( 0, {e} )')}' y='{y - 12}' width='{N(f'{S2} * ABS ( {e} )')}' height='14' style='fill:{hue}'/><rect x='{N(f'{AXIS} + {S2} * MIN ( 0, {e} )')}' y='{y - 12}' width='{N(f'{S2} * ABS ( {e} )')}' height='14' fill='url(#hp)'/></g>"
    return out


line = lambda y: f"<path d='M{BX} {y}H1400' style='stroke:{role('line')}'/>"
_sx, _sy = f"( {X0} + {PX} * ( __m + 10 ) / 5 )", f"( {Y0} + {PY} * __f / 3 )"
_even = lambda f: f"{X0 + 2 * PX + CW / 2:g} + {PX} * [Marge équilibre] / 5"
HERO = svg(1440, 610, f"""<defs>{waves('wv', 'pale')}{rosette('t', 70, 34, 8, 3, 72)}{rosette('r', 73, 8, 12, 4, 108)}{hatch('h', 'blue', 4, 2.5)}{hatch('hp', 'paper', 4, 1)}{hatch('hr', 'red', 4, 1.2)}{chain('ch', 'blue', 20, 14)}
<linearGradient id='iris'><stop offset='0' style='stop-color:{role('warm')}'/><stop offset='.4' style='stop-color:{role('paper')}'/><stop offset='1' style='stop-color:{role('iris')}'/></linearGradient>{MINI}{_art}</defs>
<g transform='translate(0 -72)'>{headline('"Avec ces hypothèses, le résultat"', '__two', '__three', y=116)}{box(*MARGIN_AT, 'tray', 'control')}{box(*COST_AT, 'tray', 'control')}
{words(148, 182, "Marge, en %", "small", "ink", True, "end")}{words(40, 203, "Frais, en %", "small", "ink", True)}{words(BX, 190, "Le billet choisi, à l'échelle", "title")}
<g transform='translate(142 198)'>{shadow(778, 450, 1.1)}<rect width='778' height='450' style='fill:{role('surface')}'/></g><path d='{marks}' style='stroke:{role('ink')}' stroke-width='.9'/><g style='fill:none;stroke:{role('ink')}' stroke-width='.8'>{register}</g>{KEYS}
{CELLS}<path class='u' stroke-width='2' stroke-dasharray='3 5' d='M{X0 + 2 * PX + CW / 2:g} {Y0 + CH / 2:g}L{N(f'{X0 + 2 * PX + CW / 2:g} + {PX / 5:g} * __even12')} {Y0 + 4 * PY + CH / 2:g}'/>
<path class='fade' style='animation-delay:.5s;fill:{role('gold')}' opacity='.13' d='M{N(f'{_sx} + {CW + 8}')} {N(f'{_sy} - 5')}L{BX} {BY}V{BY + BH}L{N(f'{_sx} + {CW + 8}')} {N(f'{_sy} + {CH + 5}')}Z'/>
<g transform='translate({N(f'{_sx} - 8')} {N(f'{_sy} - 5')})'><g class='lifted'><g transform='scale(1.11)' style='color:{role('gold')}'>{shadow(CW, CH, 1.3)}{cell("__r", "__g", "[Coefficient simulé]")}<rect width='{CW}' height='{CH}' style='fill:none;stroke:{role('gold')}' stroke-width='3'/></g></g></g>
<g transform='translate({BX} {BY})'>{_note}</g>{bridge()}
{words(BX, 596, T('"Impôt : " & FORMAT ( 100 * [Taux impôt], "0.0", "fr-FR" ) & " % du résultat avant impôt, comme en 2025."'), "cap", "muted")}{words(BX, 612, "Provisions, amortissements et autres produits inchangés. Calcul au dixième de million.", "cap", "muted")}{words(BX, 628, "Illustration, pas une prévision.", "cap", "muted")}</g>""",
           'VAR __m = [Choix marge] VAR __f = [Choix frais] VAR __r = [Résultat affiché] VAR __r0 = ROUND ( [Résultat 2025], 1 ) VAR __g = [Écart affiché] VAR __tax = 0 - [Impôt affiché] VAR __even12 = CALCULATE ( [Marge équilibre], Frais[Variation] = 12 ) '
           f'VAR __two = IF ( ABS ( __g ) < 0.05, "reste à son niveau.", IF ( __g < 0, "perd ", "gagne " ) & {dec("ABS ( __g )")} & " MDT." ) '
           f'VAR __three = "Marge " & FORMAT ( __m, "+0;-0;0", "fr-FR" ) & " %, frais " & FORMAT ( __f, "+0;-0;0", "fr-FR" ) & " %. " & IF ( __f = 0, IF ( __m > 0, "Sans hausse des frais, seul l\'impôt réduit la marge gagnée.", IF ( __m < 0, "Sans hausse des frais, seul l\'impôt amortit la marge perdue.", "C\'est l\'exercice 2025, tel que publié." ) ), "La marge doit gagner " & {dec("[Marge équilibre]")} & " % pour absorber la hausse des frais." )')


def ratio():
    ray = "".join("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*polar(44, 3.6 * k), *polar(62, 3.6 * k)) for k in range(100))
    base = "CALCULATE ( [Coefficient exploitation], Comptes[Année] = 2025 )"
    ring = lambda e, c, w=20: f"<circle r='53' transform='rotate(-91)' style='fill:none;stroke:{role(c)}' stroke-width='{w}' pathLength='360' stroke-dasharray='{N(f'3.6 * ROUND ( 100 * {e}, 0 )')} 360'/>"
    return svg(400, 188, f"""<defs><mask id='m'><path d='{ray}' stroke='#fff' stroke-width='2.1'/></mask>{rosette('k', 30, 9, 8, 3, 64)}</defs>{sheet(0, 0, 400, 180, "Coefficient d'exploitation", "simulé")}
<g transform='translate(88 108)'><g mask='url(#m)'><circle r='53' style='fill:none;stroke:{role('pale')}' stroke-width='18'/><g class='pop'>{ring('[Coefficient simulé]', 'gold')}</g></g><g class='p' stroke-width='.6'><use href='#k3'/></g></g>
<text x='180' y='98' class='num' style='font-size:44px'>{T(dec('100 * [Coefficient simulé]'))}<tspan dx='4' style='font-size:20px'>%</tspan></text>{words(181, 122, T(f'"contre " & {dec(f"100 * {base}")} & " % en 2025"'), "body", "muted")}{words(181, 146, "Un rayon : un dinar de frais", "small", "muted")}{words(181, 161, "pour 100 dinars de PNB", "small", "muted")}""")


def even():
    """Pour chaque hausse de frais, la marge à gagner : cinq colonnes gravées sur l'axe des frais."""
    x, h = "56 + 78 * Frais[Variation] / 3", "11 * [Marge équilibre]"
    on = "Frais[Variation] = __f"
    cols = each("ALL ( Frais[Variation] )", f"<g class='rise' style='animation-delay:{N('0.2 + 0.03 * Frais[Variation]')}s'><rect x='{N(x)}' y='{N(f'146 - {h}')}' width='46' height='{N(h)}' style='fill:{tone(on, 'gold', 'blue')}'/><rect x='{N(x)}' y='{N(f'146 - {h}')}' width='46' height='{N(h)}' fill='url(#hp)'/></g>"
                + f"<text x='{N(f'{x} + 23')}' y='{N(f'140 - {h}')}' text-anchor='middle' class='s b' style='font-size:16px;fill:{tone(on, 'gold-strong', 'ink')}'>{T('FORMAT ( [Marge équilibre], "+0.0;-0.0;0", "fr-FR" ) & " %"')}</text>" + words(N(f"{x} + 23"), 164, T('FORMAT ( Frais[Variation], "+0;-0;0", "fr-FR" ) & " %"'), "small", "muted", anchor="middle"))
    return svg(460, 188, f"<defs>{hatch('hp', 'paper', 4, 1.3)}</defs>{sheet(0, 0, 460, 180, 'Marge à gagner', 'selon la hausse des frais')}<path d='M44 146.5H430' style='stroke:{role('ink')}' stroke-width='1'/>{cols}", "VAR __f = [Choix frais] ")


# Le scénario se calcule au dixième de million, comme il s'imprime : chaque écart est la différence des montants imprimés, et les causes font le résultat.
MEASURES = {
    "Marge": {"Impôt affiché": ("ROUND ( ( ROUND ( [Effet marge], 1 ) + ROUND ( [Effet frais], 1 ) ) * [Taux impôt], 1 )", "+0.0;-0.0;0.0"),
              "Écart affiché": ("ROUND ( ROUND ( [Effet marge], 1 ) + ROUND ( [Effet frais], 1 ) - [Impôt affiché], 1 )", "+0.0;-0.0;0.0"),
              "Résultat affiché": ("ROUND ( [Résultat 2025], 1 ) + [Écart affiché]", "0.0")},
    "Lignes": {"Ligne écart affiché": ("SWITCH ( SELECTEDVALUE ( Lignes[N] ), 1, ROUND ( [Effet marge], 1 ), 2, ROUND ( [Effet marge], 1 ), 3, 0 - ROUND ( [Effet frais], 1 ), 4, 0, 5, [Impôt affiché], 6, [Écart affiché] )", "+0.0;-0.0;0.0"),
               "Ligne affichée": ("ROUND ( [Ligne 2025], 1 ) + [Ligne écart affiché]", "0.0")}}
CARDS = {"Card planche": HERO, "Card ratio": ratio(), "Card équilibre": even(), "Card cadre compte": svg(450, 188, sheet(0, 0, 450, 180)),
         "Card pied planche": svg(860, 20, words(0, 14, "Calcul sur la base publiée de 2025, rapport annuel, pages 28 à 36. Encre verte : coefficient de chaque billet et ligne d'équilibre.", "cap", "muted"))}
