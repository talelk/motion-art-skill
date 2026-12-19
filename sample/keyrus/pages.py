"""Rapport Keyrus : quatre pages, un seul nuage de 170 200 points de lumière. Cerveau, filaments, globe, signal.

Un point vaut mille euros du chiffre d'affaires du premier semestre 2026. Le visuel personnalisé reçoit une seule mesure texte, calculée dans le modèle.
Chaque chiffre figure aussi dans un panneau SVG ou un visuel natif, donc la page reste lisible si le visuel est bloqué.
À importer après que report.py a mis les couleurs de Keyrus à la place de celles du générateur.
"""
import json
from pathlib import Path

import system
from frame import picture, slicer
from native import Native
from system import N, RADIUS, S, T, TOKENS, after, each, line, role, svg, tone, when, words

import data

HERE = Path(__file__).parent
LOGO = json.loads((HERE / "logo.json").read_text())
W, H, L, LOW = 1440, 900, 56, 640  # page, marge du texte, haut de la bande basse
SCENE = (440, 88, 1000, 548)
NAMES = ["Intelligence", "Transformation", "Monde", "Résultat"]
NB, Q, MINUS = "\u00a0", chr(34), "\u2212"
one = lambda e: f'SUBSTITUTE ( FORMAT ( ABS ( {e} ), "0.0", "en-US" ), ".", "," )'
sign = lambda e: f'IF ( {e} < 0, "{MINUS}", "+" ) & {one(e)}'
neat = lambda e: f'IF ( {e} < 0, "{MINUS}", "" ) & {one(e)}'


def style():
    sheet = "svg{" + "".join(f"--{k}:{v};" for k, v in TOKENS["Light"].items()) + "}text{font-family:'Segoe UI',Selawik,Arial,sans-serif;fill:var(--ink)}.num,.head{letter-spacing:-.02em}.giga{letter-spacing:-.045em}.num,.giga{font-variant-numeric:tabular-nums}"
    sheet += "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in TOKENS["type"].items()) + ".b{font-weight:600}" + system.MOTION
    return f'"<style>{sheet}</style>"'


def color(tests, last):
    out = f'"{TOKENS["Light"][last]}"'
    for test, name in reversed(tests):
        out = f'IF ( {test}, "{TOKENS["Light"][name]}", {out} )'
    return out


COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "sky"),
          "Color sens": color([('SELECTEDVALUE ( Operation[Sens] ) = "Acquisitions"', "orange")], "red-strong"), "Color zone": color([("[Croissance] < 0", "red-strong")], "orange")}

# Textes lus par le visuel : sélection#nom|note|genre|nombres~... ------------------------------------
num = lambda e: f'FORMAT ( {e}, "0.0", "en-US" )'
row = lambda table, order, *parts: f'CONCATENATEX ( {table}, ' + ' & "|" & '.join(parts) + f', "~", {order}, ASC )'
_level = lambda s, h: f'MAXX ( FILTER ( ALL ( Semestre ), Semestre[Segment] = "{s}" && Semestre[Semestre] = "{h}" ), Semestre[CA] )'
SCENES = {
    "Scène intelligence": 'SELECTEDVALUE ( Activite[Activité], "" ) & "#" & ' + row("ALL ( Activite )", "Activite[Ordre]", "Activite[Activité]", "Activite[Précision]", "Activite[Teinte]", num("Activite[Montant]")),
    "Scène transformation": f'VAR __f = SELECTEDVALUE ( Flux[Flux], "" ) VAR __m = {_level("Mid-Market", "2025 S1")} VAR __a = {_level("Groupe", "2025 S1")} VAR __b = {_level("Groupe", "2026 S1")} VAR __gc = {_level("Grands Comptes", "2026 S1")} '
                            'VAR __s = MAXX ( FILTER ( ALL ( Flux ), Flux[Sens] = "base" ), Flux[Montant] ) VAR __o = MAXX ( FILTER ( ALL ( Flux ), Flux[Sens] = "out" ), Flux[Montant] ) VAR __i = MAXX ( FILTER ( ALL ( Flux ), Flux[Sens] = "in" ), Flux[Montant] ) VAR __mm = __s - ( __gc - ( __i - ( __b - __gc - __m ) ) ) '
                            f'RETURN __f & "#Ce qui reste||base|" & {num("__s - __m")} & "|" & {num("__a")} & "|" & {num("__b")} & "~Ce qui reste||base|" & {num("__m")} & "~Ce qui sort|effet de périmètre|out|" & {num("__o")} & "~Ce qui entre|croissance organique, calculé|in|" & {num("__i")} & "|" & {num("__i - ( __b - __gc - __m )")} & "|" & {num("__b - __gc - __m")}',
    "Scène monde": 'SELECTEDVALUE ( Zone[Zone], "" ) & "#" & ' + row("ALL ( Zone )", "Zone[Rang]", "Zone[Zone]", '""', '"zone"', *(num(f"Zone[{c}]") for c in ("Variation", "Latitude", "Longitude", "Dx", "Dy"))),
    "Scène résultat": 'SELECTEDVALUE ( Lecture[Lecture], "Publié" ) & "#" & ' + row("ALL ( Marche )", "Marche[Semestre] & Marche[N]", 'SWITCH ( Marche[N], 1, "Courant", 2, "Plus-value", 3, "Autres éléments", 4, "Financier, impôts", "Résultat net" )', 'IF ( Marche[Semestre] = "2025 S1", "2025", "2026" )', 'SWITCH ( Marche[N], 1, "base", 2, "gain", 5, "net", "cost" )', *(num(f"Marche[{c}]") for c in ("A", "B", "C", "D", "Valeur"))),
}

# Panneaux --------------------------------------------------------------------------------------------
RAY = f"<linearGradient id='ray' x1='0' x2='1'><stop offset='0' style='stop-color:{role('sky')}'/><stop offset='.5' style='stop-color:{role('violet')}'/><stop offset='1' style='stop-color:{role('orange')}'/></linearGradient>"
BACK = svg(W, H, f"<defs>{RAY}</defs><rect width='{W}' height='{H}' style='fill:{role('canvas')}'/><rect x='40' y='22' width='1360' height='58' rx='29' style='fill:{role('white')}'/><image x='66' y='27' width='142' height='48' href='data:image/png;base64,{LOGO['png']}'/>"
           + words(236, 47, "Rapport non officiel", "small", "night", True) + words(236, 63, "d'après les communiqués de Keyrus", "small", "nav-muted"))


def column(lines, big, unit, subs, variables, more="", tint="ink"):
    """Colonne de gauche : deux lignes de titre, un grand chiffre, trois lignes d'explication."""
    body = "".join(f"<g class='up' style='animation-delay:{.1 * i:.1f}s'>{words(L - 2, 144 + 45 * i, T(t), 'head')}</g>" for i, t in enumerate(lines))
    body += f"<g class='up' style='animation-delay:.25s'><text x='{L - 5}' y='292' class='giga' style='fill:{tone(*tint) if isinstance(tint, tuple) else tint if '{{' in tint else role(tint)}'>{T(big)}<tspan dx='10' style='font-size:30px;letter-spacing:0'>{unit}</tspan></text></g>"
    return svg(440, LOW - 88, f"<g transform='translate(0 -88)'>{body}" + "".join(f"<g class='up' style='animation-delay:{.4 + .08 * i:.2f}s'>{words(L, 328 + 22 * i, T(t), 'lead', 'muted')}</g>" for i, t in enumerate(subs)) + f"{more}</g>", variables)


def tray(y, h, label):
    return words(L, y - 9, label, "small", "muted") + f"<rect x='{L}' y='{y}' width='384' height='{h}' rx='{RADIUS['tile']}' style='fill:{role('tray')};stroke:{role('line')}'/>"


def card(x, w, name, note=None):
    return (f"<rect x='{x}' y='{LOW}' width='{w}' height='236' rx='{RADIUS['panel']}' style='fill:{role('surface')};stroke:{role('line')}'/><rect x='{x + 20}' y='{LOW}' width='44' height='3' rx='1.5' fill='url(#ray)'/>" + words(x + 20, LOW + 26, name, "title")
            + (words(x + w - 20, LOW + 26, note, "small", "muted", anchor="end") if note else ""))


def band(body, source, variables=""):
    return svg(W, H - LOW, f"<defs>{RAY}</defs><g transform='translate(0 {-LOW})'>{body}{words(60, 893, source, 'cap', 'muted')}</g>", variables)


def choose(test, *pairs):
    """SWITCH en DAX. La dernière valeur est le cas général."""
    return f"SWITCH ( {test}, " + ", ".join(f'"{k}", {v}' for k, v in pairs[:-1]) + f", {pairs[-1]} )"


text = lambda s: Q + s + Q
GC, MM, EPM = (a[0] for a in data.ACTIVITIES)
_amount = 'MAXX ( FILTER ( ALL ( Activite ), Activite[Activité] = __a ), Activite[Montant] )'
C1 = column(["__l1", "__l2"], one("__v"), f"M{{{{t: {Q}€{Q}}}}}", ["__s1", "__s2", "__s3"],
            'VAR __a = SELECTEDVALUE ( Activite[Activité], "" ) ' + f'VAR __v = IF ( __a = "", SUMX ( ALL ( Activite ), Activite[Montant] ), {_amount} ) '
            + "VAR __l1 = " + choose("__a", (GC, text("Grands Comptes")), (MM, text("Mid-Market,")), (EPM, text("Pilotage EPM,")), text("L'intelligence,")) + " VAR __l2 = " + choose("__a", (GC, text("hors EPM")), (MM, text("Absys Cyborg")), (EPM, text("planifier, décider")), text("orchestrée"))
            + " VAR __s1 = " + choose("__a", (GC, text("Calculé : 112,7 M€ de Grands Comptes")), (MM, text("+11,2 % en publié comme en organique.")), (EPM, text("+32,3 % en publié, +5,5 % en organique.")), text("Chiffre d'affaires du 1er semestre 2026,"))
            + " VAR __s2 = " + choose("__a", (GC, text("moins 19,1 M€ d'EPM, que nous y rattachons.")), (MM, text("Chez Absys Cyborg, 61 % des revenus sont")), (EPM, text("Vuealta et NetPartners ont rejoint le groupe")), text("+5,4 % en organique."))
            + " VAR __s3 = " + choose("__a", (GC, text("Le segment entier : +2,6 % en organique.")), (MM, text("récurrents et les commandes gagnent 10,5 %.")), (EPM, text("au semestre, puis inlumi et Profit&.")), text("Un point de lumière vaut mille euros.")),
            tray(432, 156, "Allumer une activité") + words(L, 616, "Glisser pour tourner, double-clic pour revenir.", "small", "muted"),
            S('SWITCH ( __a, "' + GC + f'", "{role("sky")}", "{MM}", "{role("violet-strong")}", "{EPM}", "{role("orange")}", "{role("ink")}" )'))
_flux = 'MAXX ( FILTER ( ALL ( Flux ), Flux[Flux] = __f ), Flux[Montant] )'
OUT, IN, STAY = (f[0] for f in data.FLOWS)
C2 = column(["__l1", "__l2"], f'IF ( __f = "", "{MINUS}0,1", IF ( __f = "{STAY}", {one("__v")}, {sign("__v")} ) )', S('IF ( __f = "", "%", "M€" )'), ["__s1", "__s2", "__s3"],
            f'VAR __f = SELECTEDVALUE ( Flux[Flux], "" ) VAR __v = {_flux} '
            + "VAR __l1 = " + choose("__f", (OUT, text("Le périmètre")), (IN, text("La croissance")), (STAY, text("Le socle")), text("Le portefeuille")) + " VAR __l2 = " + choose("__f", (OUT, text("se resserre")), (IN, text("prend le relais")), (STAY, text("comparable")), text("se recompose"))
            + " VAR __s1 = " + choose("__f", (OUT, text("Effet net des cessions et des acquisitions")), (IN, text("+5,4 % en organique. Montant calculé :")), (STAY, text("Le 1er semestre 2025 ramené au périmètre")), text("Le total bouge à peine en un an,"))
            + " VAR __s2 = " + choose("__f", (OUT, text("entre les deux semestres.")), (IN, text("170,2 M€ moins 161,4 M€.")), (STAY, text("et au change de 2026 : 170,2 moins 9,0")), text("mais ce qui le compose a changé."))
            + " VAR __s3 = " + choose("__f", (OUT, text("Neuf filaments quittent le flux.")), (IN, text("Neuf filaments le rejoignent.")), (STAY, text("plus 0,2 de change.")), text("Un filament vaut un million d'euros.")),
            tray(432, 156, "Suivre un flux"), S(f'SWITCH ( __f, "{OUT}", "{role("red-strong")}", "{IN}", "{role("orange")}", "{STAY}", "{role("sky")}", "{role("ink")}" )'))
C3 = column(["__l1", "__l2"], sign("__v"), "%", ["__s1", "__s2"],
            'VAR __z = SELECTEDVALUE ( Zone[Zone], "" ) VAR __c = IF ( __z = "", "France", __z ) VAR __t = FILTER ( ALL ( Zone ), Zone[Zone] = __c ) VAR __v = MAXX ( __t, Zone[Variation] ) '
            'VAR __l1 = SWITCH ( __z, "", "Un réseau,", "Afrique et Moyen-Orient", "Afrique et", __z ) VAR __l2 = SWITCH ( TRUE (), __z = "", "neuf zones", __z = "Afrique et Moyen-Orient", "Moyen-Orient", __v < 0, "en recul", "en croissance" ) '
            'VAR __s1 = IF ( __z = "", "Grands Comptes au 1er semestre 2026. La", "Grands Comptes, chiffre d\'affaires du 1er" ) VAR __s2 = IF ( __z = "", "France progresse, l\'Amérique du Nord recule.", "semestre 2026, base " & MAXX ( __t, Zone[Base] ) & "." )',
            tray(398, 226, "Tourner le globe vers une zone"), S(f'IF ( __v < 0, "{role("red-strong")}", "{role("orange")}" )'))
C4 = column(["__l1", "__l2"], f'IF ( __h, "{MINUS}5,2", "0,4" )', f"M{{{{t: {Q}€{Q}}}}}", ["__s1", "__s2", "__s3"],
            'VAR __h = SELECTEDVALUE ( Lecture[Lecture], "Publié" ) = "Hors plus-value" VAR __l1 = IF ( __h, "Sans la cession,", "Le signal" ) VAR __l2 = IF ( __h, "2025 était négatif", "sous le résultat" ) '
            'VAR __s1 = IF ( __h, "Résultat net du 1er semestre 2025 sans", "Résultat net du 1er semestre 2026, contre" ) VAR __s2 = IF ( __h, "les 16,2 M€ de plus-value Life Sciences.", "11,0 M€ un an plus tôt, dont 16,2 M€ de" ) VAR __s3 = IF ( __h, "2026 fait mieux de 5,6 M€.", "plus-value. Le courant passe de 2,6 à 4,7." )',
            tray(432, 56, "Lire le 1er semestre 2025") + words(L, 516, "La hauteur du signal est le résultat cumulé, en M€.", "small", "muted"), ("__h", "red-strong", "ink"))

HOM = [("sky", "Performance Steering", "Mesurer la valeur de chaque agent", "et de chaque processus."), ("orange", "Human in Command", "Fixer qui décide : l'humain garde la", "main sur les systèmes autonomes."), ("red", "Intelligence Foundations", "Bâtir des données fiables,", "prêtes pour l'IA.")]
FACTS = [("61" + NB + "%", "de revenus récurrents", "Absys Cyborg"), ("+126" + NB + "%", "de revenu Flowwa", "facturation électronique"), ("3" + NB + "000", "collaborateurs", "dans 30 pays"), ("90/100", "EcoVadis Platinum", "85 un an avant")]
B1 = band(card(40, 500, "Chiffre d'affaires", "en M€ par semestre") + card(556, 844, "Architecte de l'Intelligence : le Human Orchestrated Model™", "lancé en juin 2026")
          + "".join(f"<g class='up' style='animation-delay:{.15 * i:.2f}s'><rect x='{576 + 274 * i}' y='{LOW + 44}' width='252' height='3' rx='1.5' style='fill:{role(c)}'/>" + words(576 + 274 * i, LOW + 68, n, "lead", "ink", True) + words(576 + 274 * i, LOW + 88, a, "body", "muted") + words(576 + 274 * i, LOW + 105, b, "body", "muted") + "</g>" for i, (c, n, a, b) in enumerate(HOM))
          + line(576, LOW + 132, 1380, LOW + 132) + "".join(words(576 + 205 * i, LOW + 172, v, "num", "ink") + words(576 + 205 * i, LOW + 192, a, "small", "ink") + words(576 + 205 * i, LOW + 209, b, "small", "muted") for i, (v, a, b) in enumerate(FACTS)),
          "Sources : communiqués des 29/09/2025, 23/04/2026 et 30/09/2026, keyrus.com. Seconds semestres calculés : année moins premier semestre.")
B2 = band(card(40, 984, "Huit opérations en dix-huit mois", "chiffre d'affaires annuel en M€, n. p. : non publié") + card(1040, 360, "Les ventes publiées", "en M€ par an")
          + words(1060, LOW + 62, "Cédées", "body", "ink", True) + words(1380, LOW + 62, f"25,7{NB}M€", "lead", "red-strong", True, "end") + f"<g class='wide'><rect x='1060' y='{LOW + 72}' width='222' height='12' rx='3' style='fill:{role('red')}'/><rect x='1284' y='{LOW + 72}' width='35' height='12' rx='3' style='fill:{role('red')}'/></g>" + words(1060, LOW + 101, "Life Sciences CRO, Agence Digitale", "small", "muted")
          + words(1060, LOW + 132, "Acquises", "body", "ink", True) + words(1380, LOW + 132, f"32,0{NB}M€", "lead", "orange", True, "end") + f"<g class='wide'><rect x='1060' y='{LOW + 142}' width='40' height='12' rx='3' style='fill:{role('orange')}'/><rect x='1102' y='{LOW + 142}' width='280' height='12' rx='3' style='fill:{role('orange')}'/></g>" + words(1060, LOW + 171, "Vuealta, inlumi", "small", "muted")
          + words(1060, LOW + 212, "Quatre opérations ne publient pas leur montant.", "small", "muted"),
          "Sources : communiqués de Keyrus du 23/06/2025 au 09/11/2026. inlumi et Agence Digitale : montants arrondis. Ventes annuelles, à ne pas comparer au semestre.")
B3 = band(card(40, 1360, ""), "Source : communiqué du 30/09/2026, qui ne donne pas le montant par zone. Contours : Natural Earth. La position des rayons est indicative.")
key = lambda x, y, c, t: f"<rect x='{x}' y='{y - 9}' width='10' height='10' rx='2' style='fill:{role(c)}'/>" + words(x + 15, y, t, "small", "muted")
Z0 = LOW + 180
_roc = lambda seg, dx, tint: each(f'FILTER ( ALL ( Semestre ), Semestre[Segment] = "{seg}" )', f"<g class='{S('IF ( Semestre[ROC] < 0, ' + Q + 'fade' + Q + ', ' + Q + 'rise' + Q + ' )')}' style='{after('0.1 * Semestre[Rang]')}'><rect x='{N(f'76 + 76 * Semestre[Rang] + {dx}')}' y='{N(f'{Z0} - 14 * MAX ( Semestre[ROC], 0 )')}' width='26' height='{N('14 * ABS ( Semestre[ROC] )')}' rx='3' style='fill:{role(tint)}'/></g>"
                                  + words(N(f"89 + 76 * Semestre[Rang] + {dx}"), N(f"IF ( Semestre[ROC] < 0, {Z0} + 23, {Z0 - 5} - 14 * Semestre[ROC] )"), T(neat("Semestre[ROC]")), "cap", S(f'IF ( Semestre[ROC] < 0, "{role("red-strong")}", "{role("ink")}" )'), True, "middle"))
_bar = lambda col, dy, tint: when(f"ISBLANK ( Bilan[{col}] )", words(590, N(f"{LOW + dy} + 11 + 42 * Bilan[Rang]"), "dette nette non publiée", "small", "muted"), f"<rect class='wide' x='590' y='{N(f'{LOW + dy} + 42 * Bilan[Rang]')}' width='{N(f'5.6 * Bilan[{col}]')}' height='13' rx='3' style='fill:{role(tint)};{after('0.12 * Bilan[Rang]')}'/>" + words(N(f"596 + 5.6 * Bilan[{col}]"), N(f"{LOW + dy} + 11 + 42 * Bilan[Rang]"), T(one(f"Bilan[{col}]")), "small", "ink", True))
B4 = band(card(40, 440, "Résultat opérationnel courant", "en M€") + key(60, LOW + 46, "sky", "Grands Comptes") + key(172, LOW + 46, "violet", "Mid-Market") + _roc("Grands Comptes", 0, "sky") + _roc("Mid-Market", 29, "violet") + line(66, Z0, 460, Z0, "muted")
          + each('FILTER ( ALL ( Semestre ), Semestre[Segment] = "Groupe" )', words(N("104 + 76 * Semestre[Rang]"), LOW + 224, T("Semestre[Semestre]"), "small", "muted", anchor="middle"))
          + card(496, 440, "Dette et trésorerie", "en M€") + key(516, LOW + 46, "orange", "Dette nette") + key(604, LOW + 46, "sky", "Trésorerie nette des découverts") + each("ALL ( Bilan )", words(516, N(f"{LOW + 75} + 42 * Bilan[Rang]"), T("Bilan[Fin]"), "small", "ink", True)) + each("ALL ( Bilan )", _bar("Dette", 58, "orange") + _bar("Trésorerie", 73, "sky"))
          + card(952, 448, "Marge opérationnelle courante", "en % du CA, calculé"),
          "Sources : communiqués de résultats. Seconds semestres calculés. Années telles que publiées à l'origine. Dette et trésorerie nettes : définitions différentes.")
CARDS = {"Card fond": BACK, "Card intelligence": C1, "Card transformation": C2, "Card monde": C3, "Card résultat": C4, "Card intelligence bas": B1, "Card transformation bas": B2, "Card monde bas": B3, "Card résultat bas": B4}


# Pages ------------------------------------------------------------------------------------------------
VIEWS = ["brain", "flow", "globe", "signal"]


def start(b, name, grid, guid, view, alt, left_alt, low_alt):
    p, key = b.Page(name, grid, "", ""), name.lower()
    p.visuals.clear()
    p.background = TOKENS["Light"]["canvas"]
    picture(b, p, "Card fond", (0, 0, W, H), "Logo Keyrus. Rapport non officiel, d'après les communiqués de Keyrus", 0)
    n = Native(b, p)
    i = VIEWS.index(view)  # le nuage part de la forme de la page précédente
    past = {"Before": {"projections": [b.measure("Scène " + NAMES[i - 1].lower())]}} if i else {}
    look = {"view": b.lit(f"'{view}'"), **({"from": b.lit(f"'{VIEWS[i - 1]}'")} if i else {})}
    p.add("scene", SCENE, {"visualType": guid, "query": {"queryState": {"Scene": {"projections": [b.measure("Scène " + key)]}, **past}}, "objects": {"look": [{"properties": look}]}, "visualContainerObjects": n.bare(alt)})
    picture(b, p, "Card " + key, (0, 88, 440, LOW - 88), left_alt, 0)
    picture(b, p, f"Card {key} bas", (0, LOW, W, H - LOW), low_alt, 0)
    n.tabs((836, 31, 540, 40), len(NAMES))
    o = p.visuals[-1]["visual"]["objects"]
    for part, prop, fills in (("fill", "fillColor", {"hover": "nav-hover", "selected": "night"}), ("text", "fontColor", {"default": "nav-muted", "hover": "night", "selected": "white"})):
        for e in o[part]:
            if (state := e.get("selector", {}).get("id")) in fills and prop in e["properties"]:
                e["properties"][prop] = n.fixed(fills[state])
    return p, n


def pick(b, p, key, at, entity, column, value=None, count=1, rows=1, size=11):
    slicer(b, p, key, at, entity, column, value, count=count, rows=rows, size=size, radius=RADIUS["control"], gap=4)
    for e in p.visuals[-1]["visual"]["objects"]["value"]:
        if e.get("selector", {}).get("id") == "selection:selected":
            e["properties"]["fontColor"] = Native(b, p).fixed("night")
    return p.visuals[-1]["name"]


def open_table(b, p, padding=0):
    o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("muted"), backColor=n.fixed("surface"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("line"), gridHorizontalWeight=b.lit("1D"), rowPadding=b.lit(f"{padding}D"))


def pages(b, grid, guids):
    col, m, left, guid = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}, guids["keyrus"]
    p1, n = start(b, NAMES[0], grid, guid, "brain", "Un cerveau de 170 200 points de lumière, une couleur par activité", "Chiffre d'affaires du premier semestre et choix de l'activité", "Human Orchestrated Model, repères et sources")
    pick(b, p1, "activite", (L + 4, 436, 376, 148), "Activite", "Activité", rows=3)
    n.chart("ventes", (52, LOW + 36, 476, 194), "columnChart", col("Semestre", "Semestre"), m("Chiffre d'affaires"), "Color line", "Chiffre d'affaires du groupe par semestre depuis 2024")

    p2, n = start(b, NAMES[1], grid, guid, "flow", "Filaments de données, un par million d'euros : ce qui reste, ce qui sort, ce qui entre", "Effet de périmètre et croissance organique", "Ventes annuelles publiées des activités cédées et acquises, sources")
    pick(b, p2, "flux", (L + 4, 436, 376, 148), "Flux", "Flux", rows=3)
    n.table("operations", (52, LOW + 34, 960, 198), [(col("Operation", "Mois"), "Mois", 74, left), (col("Operation", "Société"), "Société", 168, {**left, "color": "Color sens"}), (col("Operation", "Sens"), "Sens", 106, left), (col("Operation", "Métier"), "Métier", 202, left), (col("Operation", "Pays"), "Pays", 146, left), (col("Operation", "Contrepartie"), "Repreneur", 130, left), (m("CA publié"), "CA annuel", 90)], (col("Operation", "Mois"), "Descending"), "Les huit opérations, de la plus récente à la plus ancienne")
    open_table(b, p2)

    p3, n = start(b, NAMES[2], grid, guid, "globe", "Globe en points, un rayon de lumière par zone, long comme la variation", "Variation de la zone choisie", "Commentaire du communiqué et source")
    zone = pick(b, p3, "zone", (L + 4, 402, 376, 218), "Zone", "Zone", count=2, rows=5, size=10)
    n.table("zones", (52, LOW + 10, 1336, 222), [(col("Zone", "Rang"), " ", 40, left), (col("Zone", "Zone"), "Zone", 220, left), (m("Croissance"), "% sur un an", 100, {"color": "Color zone"}), (col("Zone", "Base"), "Base", 140, left), (col("Zone", "Commentaire"), "Ce que le communiqué en dit, segment Grands Comptes", 800, left)], (col("Zone", "Rang"), "Ascending"), "Croissance, base de calcul et commentaire par zone")
    open_table(b, p3)
    p3.interactions.append((zone, p3.visuals[-1]["name"]))

    p4, n = start(b, NAMES[3], grid, guid, "signal", "Un signal lumineux dont la hauteur suit le résultat cumulé, en 2025 et en 2026", "Résultat net et lecture avec ou sans plus-value", "Résultat par segment, dette et trésorerie, sources")
    pick(b, p4, "lecture", (L + 4, 436, 376, 48), "Lecture", "Lecture", "Publié", count=2)
    n.chart("marge", (964, LOW + 36, 424, 194), "lineChart", col("Exercice", "Année"), m("Marge courante"), "Color line", "Marge opérationnelle courante de 2018 à 2025", span=(0, .08))
    return [p1, p2, p3, p4]
