"""Page 1, « Le billet » : un billet de 100 dinars de PNB, coupé à l'échelle entre ce qui reste et ce qui part."""
from system import N, S, T, box, each, role, svg, tone, when, words
from taille import W, chain, curve, dec, engraved, hatch, headline, polar, rosette, shadow, sheet, waves

U, TALL = 11.2, 380  # pixels pour un dinar, hauteur du billet
LEFT, TOP, APART = 40, 238, 30
# (mesure, nom, seconde ligne, inclinaison après la coupe, chute)
CUTS = [("Résultat net", "Résultat net", "ce qui reste", 0, 0), ("Personnel", "Salaires", "", .7, 9), ("Impôts", "Impôts", "", -.6, 4), ("Fonctionnement", "Fonctionnement", "et amortissements", 1.1, 12),
        ("Provisions", "Provisions", "", -.9, 7), ("Autres pertes", "Autres pertes", "", 1.6, 14)]
SOURCES = [("Marge intérêts", "Marge d'intérêts", "h3"), ("Portefeuille titres", "Titres", "h2"), ("Commissions nettes", "Commissions", "h1"), ("Portefeuille commercial", "Portefeuille commercial", "v1")]
COUPES = ([("N", "int64"), ("Coupe", "string")], [(i, c[1] if i != 4 else "Fonctionnement, amort.") for i, c in enumerate(CUTS, 1)])


def door():
    """Vignette : une porte cloutée bleue, sa petite porte, son arc outrepassé. Dessin original. Pied de la porte en 0, 0."""
    studs = lambda d, gap=7, size=3.2: f"<path d='{d}' stroke-width='{size}' stroke-dasharray='0 {gap}'/>"
    arch = "M-52 0V-116A62 62 0 1 1 52-116V0"
    ray = "".join(f"<circle cy='-150' r='{r}' stroke-width='{w}' stroke-dasharray='{d}'/>" for r, w, d in ((116, 40, ".8 3.4"), (150, 24, ".7 4.6")))
    half = studs("M-44-12H-8M-44-58H-8M-44-104H-8") + studs("M-44-26l18-22 18 22M-44-72l18-22 18 22", 6.2, 2.4) + studs("M-8-118V-196M-46-128A48 48 0 0 1-10-196M-34-134A34 34 0 0 1-12-180", 7, 2.8)
    side = f"<rect x='-112' y='-212' width='15' height='204' fill='url(#v2)' style='stroke:{role('blue')}'/><path class='n' d='M-117-8h25v8h-25zM-117-221h25l-4 9h-17zM-119-228h29v7h-29z' style='fill:{role('paper')}'/>"
    return (f"<g class='n' opacity='.75'>{ray}</g><rect x='-92' y='-242' width='184' height='242' style='fill:{role('paper')}'/><rect x='-92' y='-242' width='184' height='242' fill='url(#h1)' style='stroke:{role('blue')}'/>"
            f"{side}<g transform='scale(-1 1)'>{side}</g><path class='n' d='M-124-242H124l-9-13H-115zM-115-255H115v-5H-115z' style='fill:{role('paper')}'/><path d='M-112-248H112' class='n' stroke-width='9' stroke-dasharray='5 4'/>"
            f"<path d='M-61-110A73 73 0 1 1 61-110' style='fill:none;stroke:{role('paper')}' stroke-width='23'/><path d='M-61-110A73 73 0 1 1 61-110' class='n' stroke-width='21' pathLength='27' stroke-dasharray='1 1'/><circle cy='-150' r='86' class='n' stroke-width='.8'/>"
            f"<path d='{arch}Z' style='fill:{role('blue')};stroke:{role('paper')}' stroke-width='2.5'/><path d='M-40 0V-190M-28 0V-198M-16 0V-206M16 0V-206M28 0V-198M40 0V-190' style='stroke:{role('mid')}' stroke-width='1'/><path d='M0 0V-212' style='stroke:{role('paper')}' stroke-width='1.6'/>"
            f"<g style='fill:none;stroke:{role('band')}' stroke-linecap='round'>{half}<g transform='scale(-1 1)'>{half}</g></g>"
            f"<path d='M14 0V-52A13 13 0 0 1 40-52V0' style='fill:{role('mid')};stroke:{role('band')}' stroke-width='1.4'/><g style='fill:none;stroke:{role('gold')}' stroke-width='2.6'><circle cx='-18' cy='-82' r='7'/><circle cx='18' cy='-82' r='7'/></g>"
            f"<path class='n' d='M-100 0H100v7H-100zM-112 7H112v8H-112z' style='fill:{role('paper')}'/><path d='M-100 4H100M-112 11.5H112' class='n' stroke-width='3' stroke-dasharray='1 2.4'/>")


def note():
    """Le billet entier, gravé une fois. Chaque coupe en montre un morceau."""
    long = 1150
    micro = "MAQUETTE SANS VALEUR · " * 14
    star = curve([polar(52 if k % 2 else 78, k * 15) for k in range(24)])
    return (f"<g id='note'><rect width='{long}' height='{TALL}' fill='url(#iris)'/><rect width='{long}' height='{TALL}' fill='url(#wv)' opacity='.75'/>"
            f"<g transform='translate(622 308)'>{door()}</g>"
            f"<g transform='translate(199 186)'><circle r='158' style='fill:{role('paper')}' opacity='.8'/><g class='o' stroke-width='.55'><use href='#r5'/></g><g class='n' stroke-width='.55'><use href='#q5'/></g><circle r='160' class='o' stroke-width='1.2'/><circle r='165' class='n' stroke-width='5' stroke-dasharray='.9 2.6'/></g>"
            f"<g transform='translate(970 178)'><g class='n' stroke-width='.6'><use href='#t4'/></g><path d='{star}' class='o' stroke-width='1.1'/></g>"
            f"<g transform='translate(806 150)' style='fill:{role('edge')}'><path d='{star}' transform='scale(.62)' opacity='.2'/><path d='{star}' transform='scale(.46) rotate(15)' opacity='.25'/></g>"
            + engraved("cent", 970, 206, 92, "100", "blue", "h", "middle") +
            f"<rect x='14' y='12' width='{long}' height='18' fill='url(#ch)'/><rect x='14' y='{TALL - 30}' width='{long}' height='18' fill='url(#ch)'/><path class='n' stroke-width='.9' d='M{long} 10H12V{TALL - 10}H{long}M{long} 32H34V{TALL - 32}H{long}'/><rect x='14' y='32' width='18' height='{TALL - 64}' fill='url(#co)'/>"
            f"<text x='44' y='43' class='micro' style='font-size:6px;fill:{role('blue')}' textLength='1040'>{micro}</text>"
            f"<rect x='862' width='5' height='{TALL}' style='fill:{role('edge')}'/><path d='M864.5 0V{TALL}' style='stroke:{role('gold')}' stroke-width='5' stroke-dasharray='16 12'/></g>")


DEFS = (f"<linearGradient id='iris'><stop offset='0' style='stop-color:{role('warm')}'/><stop offset='.3' style='stop-color:{role('paper')}'/><stop offset='.62' style='stop-color:{role('iris')}'/><stop offset='1' style='stop-color:{role('warm')}'/></linearGradient>"
        + hatch("h", "blue", 4, 2.5) + hatch("hg", "gold", 4, 2.6) + hatch("h1", "pale", 3, 1) + hatch("h2", "blue", 4, 1.5) + hatch("h3", "blue", 4, 2.7) + hatch("v1", "blue", 4, 1, 90) + hatch("v2", "blue", 3, 1, 90) + hatch("x", "muted", 5, 1, 135)
        + chain("ch", "blue") + "<pattern id='co' width='18' height='24' patternUnits='userSpaceOnUse' patternTransform='translate(14 0)'><path d='M9 0c9 4 9 8 0 12s-9 8 0 12M9 0c-9 4-9 8 0 12s9 8 0 12M9 0c4 4 4 8 0 12s-4 8 0 12' class='n' stroke-width='.8'/></pattern>" + waves("wv", "pale")
        + rosette("r", 131, 25, 12, 5, 108) + rosette("q", 103, 13, 12, 4, 108).replace("q4", "q5") + rosette("t", 74, 34, 10, 4, 90))


def cut():
    """Les morceaux du billet. Chacun part de sa place dans le billet entier, puis s'écarte."""
    v, body = "", ""
    for i, (m, *_) in enumerate(CUTS):
        v += f"VAR __w{i} = {U * 100:g} * DIVIDE ( [{m}], [PNB] ) VAR __b{i} = {U * 100:g} * CALCULATE ( DIVIDE ( [{m}], [PNB] ), Comptes[Année] = __a - 1 ) "
        v += f"VAR __c{i} = " + ("0" if i == 0 else f"__c{i - 1} + __w{i - 1}") + " "
    for i, (m, name, _, turn, fall) in enumerate(CUTS):
        w, x = f"__w{i}", f"{LEFT} + __c{i} + {i * APART}"
        piece = f"<clipPath id='c{i}'><rect width='{N(w)}' height='{TALL}'/></clipPath>" + shadow(N(w), TALL, 1.7 if i == 0 else 1)
        piece += f"<g clip-path='url(#c{i})'><use href='#note' x='{N(f'0 - __c{i}')}'/>" + (f"<rect width='{N(w)}' height='{TALL}' style='fill:{role('paper')}' opacity='.2'/>" if i else "") + "</g>"
        piece += f"<path d='M{N(w)} 0V{TALL}" + (f"M0 0V{TALL}" if i else "") + f"' style='stroke:{role('cut')}' stroke-width='1.6'/>"
        if i == 0:
            piece += engraved("main", 199, 216, 106, T(dec("100 * [Part résultat]")), "blue", "h", "middle") + f"<rect x='109' y='244' width='180' height='26' rx='13' style='fill:{role('gold')}'/>" + words(199, 261.5, "dinars restent sur 100", "body", "on-gold", True, "middle")
        elif i < 5:
            piece += f"<g transform='translate({N(f'{w} / 2')} 333)'><rect x='-22' y='-17' width='44' height='32' rx='2' style='fill:{role('paper')};stroke:{role('blue')}' stroke-width='1'/><text y='7' text-anchor='middle' class='s b' style='font-size:20px'>{T(dec(f'{w} / {U}'))}</text></g>"
        uv = f"<path class='u' stroke-width='3' d='M0-12H{N(f'__b{i}')}M0-18v12M{N(f'__b{i}')}-18v12'/>"
        under = f"<text x='{N(f'{x} + {w} / 2') if i < 5 else N(x)}' y='{TOP + TALL + fall + 27}' class='body' text-anchor='{'middle' if i < 5 else 'start'}'>"
        money = T(dec(f"[{m}]") + ' & " MDT"')
        label = (under + f"<tspan class='b'>{name}</tspan>" + (f"<tspan dx='6' style='fill:{role('muted')}'>{money}</tspan></text>" if i in (0, 1, 2) else "</text>" + words(N(f"{x} + {w} / 2") if i < 5 else N(x), TOP + TALL + fall + 43, money if i == 4 or i == 5 else "et amort. " + money, "small", "muted", anchor="middle" if i < 5 else "start")))
        out = (f"<g transform='translate({N(x)} {TOP + fall})'><g class='cut' style='--x:{-i * APART}px;--y:{-fall}px;--a:{-turn}deg'><g transform='rotate({turn})'>{piece}{uv}</g></g></g>"
               f"<g class='up' style='animation-delay:{1.5 + .08 * i:.2f}s'>{label}</g>")
        body += when("__w5 > 0", out) if i == 5 else out
    return v, body


def band():
    """D'où viennent les 100 dinars : quatre trames, à la même échelle que le billet."""
    out, y, h = "", 196, 22
    for i, (m, name, fill) in enumerate(SOURCES):
        x = f"{LEFT} + {U * 100:g} * DIVIDE ( " + (" + ".join(f"[{k[0]}]" for k in SOURCES[:i]) or "0") + ", [PNB] )"
        w = f"{U * 100:g} * DIVIDE ( [{m}], [PNB] )"
        out += f"<g class='wide' style='animation-delay:{.1 * i:.1f}s'><rect x='{N(x)}' y='{y}' width='{N(w)}' height='{h}' style='fill:{role('paper')}'/><rect x='{N(x)}' y='{y}' width='{N(w)}' height='{h}' fill='url(#{fill})' style='stroke:{role('blue')}'/></g>"
        out += f"<text x='{N(x)}' y='{y - 8}' class='small' style='fill:{role('muted')}'>{name} <tspan class='b' style='fill:{role('ink')}'>{T(dec(f'100 * DIVIDE ( [{m}], [PNB] )'))}</tspan></text>"
    x = f"{LEFT + U * 100:g}"
    out += f"<g class='wide' style='animation-delay:.5s'><rect x='{x}' y='{y}' width='{N(f'{U * 100:g} * DIVIDE ( [Autres gains], [PNB] )')}' height='{h}' style='fill:{role('gold')}'/></g>"
    return out + f"<text x='1262' y='{y + 15}' class='small' style='fill:{role('muted')}'>Autres produits <tspan class='b' style='fill:{role('gold-strong')}'>+{T(dec('100 * DIVIDE ( [Autres gains], [PNB] )'))}</tspan></text><path d='M1256 {y + 11}H{N(f'{x} + 6 + {U * 100:g} * DIVIDE ( [Autres gains], [PNB] )')}' style='stroke:{role('subtle')}' stroke-width='1'/>"


grown = lambda now, before: f'IF ( ISBLANK ( [{before}] ), "", " (" & FORMAT ( 100 * DIVIDE ( [{now}] - [{before}], [{before}] ), "+0.0;-0.0;0.0", "fr-FR" ) & " %)" )'
HINT = T('IF ( __a = 2021, "Encre verte : aucune année publiée avant 2021", "Encre verte : la même part un an plus tôt" )')
_v, _pieces = cut()
HERO_AT = (0, 72, W, 606)
HERO = svg(W, 606, f"""<defs>{DEFS}{note()}</defs><g transform='translate(0 -72)'>{headline('"Sur 100 dinars de PNB,"', f'{dec("100 * [Part résultat]")} & " restent en résultat."', f'"Exercice " & __a & " : " & {dec("[Résultat net]")} & " MDT de résultat net" & {grown("Résultat net", "Résultat avant")} & " pour " & {dec("[PNB]")} & " MDT de produit net bancaire" & {grown("PNB", "PNB avant")} & "."', y=116)}{box(1080, 88, 320, 40, 'tray', 'pill')}{words(1400, 164, HINT, 'small', 'uv', anchor='end')}{band()}{_pieces}</g>""", "VAR __a = [An] " + _v)

# Cinq années, cinq coupes --------------------------------------------------------
YEARS = "ALL ( Comptes[Année] )"
FIVE_AT, DIAL_AT, LIST_AT = (40, 694, 520, 180), (580, 694, 330, 180), (930, 694, 470, 180)


def five():
    x0, unit, _, y0 = 62, 3.7, 0, 46
    row = f"{y0} + 26 * ( Comptes[Année] - 2021 )"
    on = "Comptes[Année] = __a"
    share = lambda m: f"{100 * unit:g} * DIVIDE ( [{m}], [PNB] )"
    parts, at = "", "0"
    for i, (m, *_) in enumerate(CUTS[:5]):
        parts += f"<rect x='{N(f'{x0} + {at} + {3 * i}')}' width='{N(share(m))}' height='17' " + (f"fill='{S(f'IF ( {on}, {chr(34)}url(#hg){chr(34)}, {chr(34)}url(#h){chr(34)} )')}' style='stroke:{tone(on, 'gold', 'blue')}'" if i == 0 else f"fill='url(#{'h1' if i % 2 else 'x'})' style='stroke:{role('pale')}'") + "/>"
        at += f" + {share(m)}"
    rows = each(YEARS, f"<g class='wide' style='animation-delay:{N('0.3 + 0.1 * ( Comptes[Année] - 2021 )')}s'><g transform='translate(0 {N(row)})'>{parts}</g></g>"
                + words(20, N(f"{row} + 13.5"), T('"" & Comptes[Année]'), "body", tone(on, "ink", "muted"), anchor="start").replace("class='body'", f"class='body{S(f'IF ( {on}, {chr(34)} b{chr(34)}, {chr(34)}{chr(34)} )')}'")
                + f"<text x='{N('500')}' y='{N(f'{row} + 14')}' text-anchor='end' class='s b' style='font-size:16px;fill:{tone(on, 'gold-strong', 'ink')}'>{T(dec('100 * [Part résultat]'))}</text>")
    return svg(520, 188, f"<defs>{hatch('h', 'blue', 3, 2)}{hatch('hg', 'gold', 3, 2)}{hatch('h1', 'pale', 3, 1)}{hatch('x', 'pale', 4, 1, 135)}</defs>{sheet(0, 0, 520, 180, 'Cinq années, cinq coupes', 'ce qui reste sur 100')}{rows}", "VAR __a = [An] ")


def dial():
    """Coefficient d'exploitation : cent rayons, un par dinar. Les rayons dorés paient le fonctionnement."""
    ray = lambda k: "M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*polar(44, 3.6 * k), *polar(62, 3.6 * k))
    lit = f"<circle r='53' transform='rotate(-91)' style='fill:none;stroke:{role('gold')}' stroke-width='20' pathLength='360' stroke-dasharray='{N('3.6 * ROUND ( 100 * [Coefficient exploitation], 1 )')} 360'/>"
    teeth = "".join(ray(k) for k in range(100))
    return svg(330, 188, f"""<defs><mask id='m'><path d='{teeth}' stroke='#fff' stroke-width='2.1'/></mask>{rosette('k', 30, 9, 8, 3, 64)}</defs>{sheet(0, 0, 330, 180, "Coefficient d'exploitation")}
<g transform='translate(84 108)'><g mask='url(#m)'><circle r='53' style='fill:none;stroke:{role('pale')}' stroke-width='18'/><g class='pop'>{lit}</g></g><g class='p' stroke-width='.6'><use href='#k3'/></g></g>
<text x='170' y='98' class='num' style='font-size:44px'>{T(dec('100 * [Coefficient exploitation]'))}<tspan dx='4' style='font-size:20px'>%</tspan></text>{words(171, 120, T('IF ( ISBLANK ( [Coefficient avant] ), "première année", FORMAT ( ROUND ( 100 * [Coefficient exploitation], 1 ) - ROUND ( 100 * [Coefficient avant], 1 ), "+0.0;-0.0;0.0", "fr-FR" ) & IF ( ABS ( [Coefficient exploitation] - [Coefficient avant] ) >= 0.02, " points", " point" ) & " sur un an" )'), "body", "muted")}
{words(171, 144, "Frais généraux et", "small", "muted")}{words(171, 159, "amortissements sur 100", "small", "muted")}""", "")


CARDS = {"Card billet": HERO, "Card coupes": five(), "Card coefficient": dial(), "Card cadre coupes": svg(470, 188, sheet(0, 0, 470, 180)),
         "Card pied billet": svg(860, 20, words(0, 14, "Rapport annuel 2025, pages 28 à 36. Dessin original, sans valeur. Les parts dépassent 100 du montant des autres produits. MDT : millions de dinars. Essayez la lampe UV.", "cap", "muted"))}
