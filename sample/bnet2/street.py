"""Page 1. A town at night: one house is one household in a hundred, and its windows take the colour of its operator.

Under the street, the same operators share one glass tube: the thickness of each colour is its share of all the lines.
"""
from data import HOUSEHOLDS, OPERATORS, QUARTERS
from glass import H, LTR, M, N, QUARTER, RIGHT, S, SLAB, T, W, color, column_of_choices, dark_table, each, gradient, ground, halo, picture, pill, pulses, rod, role, signed, slab, sources, stack, start, svg, system, tabs, whole, words
from native import Native

HUES = ["amber", "cyan", "violet", "mint"]
ORDER = sorted(range(4), key=lambda i: OPERATORS[i])  # a native slicer sorts its choices
ROWS = [(374, .9), (437, 1.01), (507, 1.11), (583, 1.22)]  # street and size of the houses
FIRST, PITCH, TUBE, THICK = 1364, 54, 664, 40
TOP, TALL = 196, 520  # place of the picture of the town


def town():
    """Houses are numbered in columns from the right, so the light enters on the right and stops where the subscriptions stop."""
    rows = []
    for n in range(100):
        c, r = n // 4, n % 4
        y, k = ROWS[r]
        x = FIRST - PITCH * c - (27 if r % 2 else 0) + (n * 7 % 5 - 2) * 1.5
        rows.append((n + 1, r, f"#h{(c * 2 + r * 3 + c // 5) % 5}", f"translate({x:.0f} {y - TOP}) scale({k})", round(x), round(.25 + c * .07 + r * .03, 2)))
    return [("House", "int64"), ("Row", "int64"), ("Form", "string"), ("Place", "string"), ("House x", "int64"), ("Late", "double")], sorted(rows, key=lambda t: (t[1], t[0]))


TOWN = town()

# Five houses of the old and new town: two floors, a wind tower, an arcade, a roof tank, a carved balcony. Windows take the fill of the house.
_win = lambda x, y, w=5, h=8: f"<path d='M{x} {y}v-{h - 2}q0-{w / 2:g} {w / 2:g}-{w / 2:g}t{w / 2:g} {w / 2:g}v{h - 2}z'/>"
_wall = lambda l, r, h, d=9, e=6: (f"<path d='M{l} 0V-{h}H{r}V0z' style='fill:var(--f)'/><path d='M{r} 0V-{h}l{d}-{e}V-{e}z' style='fill:var(--s)'/><path d='M{l} -{h}l{d}-{e}H{r + d}l-{d} {e}z' style='fill:var(--r)'/>")
_pool = "<ellipse cx='0' cy='3' rx='31' ry='7' opacity='.2' style='display:var(--o)'/><ellipse cx='0' cy='2' rx='20' ry='3.6' opacity='.35' style='display:var(--o)'/>"
HOUSES = [
    _wall(-21, 14, 38) + _win(-16, -22) + _win(-6, -22) + _win(4, -22) + _win(-16, -3, 6, 11) + _win(-3, -5) + _win(6, -5),
    _wall(-22, 15, 25) + "<g transform='translate(0 -24)'><path d='M-18 0V-27H-5V0z' style='fill:var(--f)'/><path d='M-5 0V-27l5-4V-4z' style='fill:var(--s)'/><path d='M-18 -27l5-4H0l-5 4z' style='fill:var(--r)'/></g>" + "<path d='M-16 -47h2v9h-2zM-12.500 -47h2v9h-2zM-9 -47h2v9h-2z' opacity='.75'/>".replace(".500", ".5") + _win(-16, -8, 6, 10) + _win(-5, -8, 6, 10) + _win(6, -8, 6, 10),
    _wall(-23, 15, 22) + "<g transform='translate(4 -22)'>" + _wall(-19, 8, 15, 7, 5) + "</g>" + _win(-11, -26) + _win(-1, -26) + "<path d='M-20 0v-11q0-4 4.500-4t4.500 4v11zM-8.500 0v-11q0-4 4.500-4t4.500 4v11zM3 0v-11q0-4 4.500-4t4.500 4v11z'/>".replace(".500", ".5"),
    _wall(-20, 13, 30) + "<path d='M-14 -34h9v-9h-9z' style='fill:var(--s)'/><path d='M4 -34v-14M0 -45h8M1 -41h6' style='stroke:var(--r);fill:none' stroke-width='1.2'/>" + _win(-15, -17, 9, 8) + _win(1, -17, 8, 8) + _win(-15, -2, 6, 10) + _win(-4, -5) + _win(5, -5),
    _wall(-22, 13, 43) + "<path d='M-18 -24h14v-11h-14z'/><path d='M-18 -29.500h14M-14.500 -35v11M-11 -35v11M-7.500 -35v11' style='stroke:var(--f)' stroke-width='1.1'/><path d='M-20 -23h18v3h-18z' style='fill:var(--r)'/>".replace(".500", ".5") + _win(3, -25) + _win(-17, -4) + _win(-8, -4) + _win(2, 0, 7, 12)]
DEFS = "".join(f"<g id='h{i}'>{_pool}{h}</g>" for i, h in enumerate(HOUSES))
_walls = lambda f, s, r: f"--f:{f};--s:{s};--r:{r}"
LOOK = (f".h0{{{_walls('#101a3a', '#0a1129', '#1a2650')};--o:none;fill:#060b1d}}.h5{{{_walls('#172349', '#0e1734', '#22315f')};--o:none;fill:#46558a}}"
       + "".join(f".h{i}{{{_walls('#2c3d75', '#18244d', '#43579a')};--o:inline;fill:var(--{h})}}" for i, h in enumerate(HUES, 1)) + "@keyframes lit{from{--o:none;fill:#060b1d}}.lit{animation:lit .45s both}")

# Subscriptions of the chosen quarter, whatever the operator chosen
_all = lambda i, what: f'SUMX ( FILTER ( ALL ( Subscriptions ), Subscriptions[Period] = __n && Subscriptions[Operator] = "{OPERATORS[i]}" ), {what} )'
_line = "Subscriptions[Home lines] + Subscriptions[Business lines]"
PICK = 'VAR __op = IF ( COUNTROWS ( VALUES ( Subscriptions[Operator] ) ) = 1, SELECTEDVALUE ( Subscriptions[Operator], "" ), "" ) VAR __k = ' + "".join(f'IF ( __op = "{o}", {i}, ' for i, o in enumerate(OPERATORS, 1)) + "0" + " )" * 4 + " "
NOW = "VAR __n = [Quarter number] " + "".join(f"VAR __h{i + 1} = {_all(i, 'Subscriptions[Home lines]')} " for i in range(4)) + PICK
CUTS = NOW + "VAR __c0 = 0 " + "".join(f"VAR __c{i} = ROUND ( 100 * ( {' + '.join(f'__h{j}' for j in range(1, i + 1))} ) / {HOUSEHOLDS}, 0 ) " for i in range(1, 5))
_count = "ROUND ( 100 * ( IF ( __k = 0, __h1 + __h2 + __h3 + __h4, IF ( __k = 1, __h1, IF ( __k = 2, __h2, IF ( __k = 3, __h3, __h4 ) ) ) ) ) / " + str(HOUSEHOLDS) + ", 0 )"
# The rounded shares of four operators do not always add up to the rounded total. The whole town shows the total, one chosen operator shows its own number.
LIT = CUTS + f"VAR __count = {_count} VAR __lo = IF ( __k = 0, 0, IF ( __k = 1, 0, IF ( __k = 2, __c1, IF ( __k = 3, __c2, __c3 ) ) ) ) VAR __hi = __lo + __count "
_owner = "IF ( Town[House] <= __c1, 1, IF ( Town[House] <= __c2, 2, IF ( Town[House] <= __c3, 3, IF ( Town[House] <= __c4, 4, 0 ) ) ) )"
_houses = S('CONCATENATEX ( Town, ' + f'VAR __w = {_owner} VAR __on = Town[House] > __lo && Town[House] <= __hi RETURN "<use href=\'" & Town[Form] & "\' transform=\'" & Town[Place] & "\' class=\'" & IF ( __on, "lit h" & __w & "\' style=\'animation-delay:" & KR.Svg.Num ( Town[Late] * IF ( __k = 0, 1, 0.3 ) ) & "s", IF ( __w = 0, "h0", "h5" ) ) & "\'/>"' + ', "", Town[Row], ASC )')


def band(i):
    """Colour of one operator inside the tube, from the top to the bottom."""
    y = f"( {TUBE - THICK / 2 - TOP} + {THICK} * __s{i - 1} / __all )"
    tall = f"( {THICK} * ( __s{i} - __s{i - 1} ) / __all )"
    return f"<rect x='0' y='{N(y)}' width='{W}' height='{N(tall)}' fill-opacity='{S(f'IF ( __k = 0 || __k = {i}, "1", ".16" )')}' style='fill:{role(HUES[i - 1])}'/>"


_end = f"( {FIRST - 10} - {PITCH} * __c4 / 4 )"  # where the light stops: the last house with a subscription
DROPS = "FILTER ( Town, Town[Row] = 3 && Town[House] > __lo && Town[House] <= __hi )"
STREET = svg(W, TALL, f"""<defs><style>{LOOK}</style>{DEFS}<linearGradient id='haze' x1='1' y1='0' x2='0' y2='0'><stop offset='0' style='stop-color:{role('haze')};stop-opacity:.75'/><stop offset='.7' style='stop-color:{role('haze')};stop-opacity:.55'/><stop offset='1' style='stop-color:{role('haze')};stop-opacity:0'/></linearGradient></defs>
<g opacity='{S('IF ( __k = 0, "1", ".3" )')}'><rect class='grow' style='animation-duration:2s' x='{N(_end + " - 60")}' y='{300 - TOP}' width='{N(f"{W + 60} - " + _end)}' height='300' fill='url(#haze)'/></g>{"".join(f"<g class='grow' style='animation-duration:2s;animation-delay:{.05 * i:.2f}s'><rect x='{N(_end)}' y='{y + 4 - TOP}' width='{N(f"{W} - " + _end)}' height='2' style='fill:{role('flame')}' fill-opacity='.55'/><rect x='{N(_end)}' y='{y + 2 - TOP}' width='{N(f"{W} - " + _end)}' height='6' style='fill:{role('cyan')}' fill-opacity='.22'/></g>" for i, (y, _) in enumerate(ROWS))}<path d='{each(DROPS, "M" + N("Town[House x]") + f" {590 - TOP}V{TUBE - 24 - TOP}", "Town[House]")}' class='fade' style='stroke:{role('ice')}' stroke-opacity='.5' stroke-width='1.6'/>
{_houses}<g class='grow' style='animation-duration:1.8s'>{"".join(band(i) for i in range(1, 5))}</g>""",
             LIT + "VAR __s0 = 0 " + "".join(f"VAR __s{i} = __s{i - 1} + {_all(i - 1, _line)} " for i in range(1, 5)) + "VAR __all = __s4 ")


def segment(i):
    """Pill above the houses of one operator. The three small groups are close together, so their pills climb."""
    y = {1: 300, 2: 300, 3: 268, 4: 236}[i]
    x = f"( {FIRST + 10} - {PITCH} * ( __c{i - 1} + __c{i} ) / 8 )"
    w = 168 if i in (1, 4) else 138
    right = f"( {x} + {84 if i == 1 else w - 14} )"
    faint = S(f'IF ( __k = 0 || __k = {i}, "1", ".35" )')
    return (f"<g class='fade' style='animation-delay:{.6 + .3 * i:.1f}s'><g opacity='{faint}'><path d='M{N(x)} {y + 26}V334' style='stroke:{role(HUES[i - 1])}' stroke-width='1.2'/><circle cx='{N(x)}' cy='334' r='3' style='fill:{role(HUES[i - 1])}'/>"
            f"<g transform='translate({N(right)} 0)'>{pill(0, y, w, OPERATORS[i - 1], T(whole(f'__h{i}')), role(HUES[i - 1]))}</g></g></g>")


# The lists under the pages: one row for each choice of the slicer beside it
QY, QSTEP, QX = 132, 21, 300
_net = f"IF ( __i > 1, SUMX ( FILTER ( ALL ( Subscriptions ), Subscriptions[Period] = __i && ( __k = 0 || Subscriptions[Operator] = __op ) ), {_line} ) - SUMX ( FILTER ( ALL ( Subscriptions ), Subscriptions[Period] = __i - 1 && ( __k = 0 || Subscriptions[Operator] = __op ) ), {_line} ) )"
_rows = ("CONCATENATEX ( ALL ( Quarters ), VAR __i = Quarters[N] VAR __v = " + _net + f" VAR __y = {QY} + {QSTEP} * ( Quarters[N] - 1 ) VAR __w = 170 * ABS ( __v ) / 2200 VAR __on = Quarters[N] = __n RETURN "
         + system.text(f"<rect x='{N(f'{QX} - MAX ( __w, 2 )')}' y='{N('__y + 6')}' width='{N('MAX ( __w, 2 )')}' height='9' rx='4.5' class='grow' fill-opacity='{S('IF ( __on, "1", ".5" )')}' style='fill:{S('IF ( __v < 0, "var(--coral)", IF ( __on, "var(--amber)", "var(--glass)" ) )')};animation-delay:{N('0.05 * Quarters[N]')}s'/>"
                       f"<text x='{N(f'{QX} - MAX ( __w, 2 ) - 8')}' y='{N('__y + 15')}' class='small{S('IF ( __on, " b", "" )')}' style='fill:{S('IF ( __on, "var(--ink)", "var(--muted)" )')}'>{T('IF ( ISBLANK ( __v ), "أول ربع منشور", ' + signed('__v') + ' )')}</text>") + ', "", Quarters[N], ASC )')
OY, OSTEP = 748, 28
_best = "TOPN ( 1, VALUES ( Subscriptions[Operator] ), 1 )"


def operator_row(row, i):
    y, v = OY + OSTEP * row, f"__h{i + 1}"
    return (f"<g opacity='{S(f'IF ( __k = 0 || __k = {i + 1}, "1", ".4" )')}'>" + rod(1252, y + 8, 226, f"( 226 * {v} / 130000 )", 10, HUES[i], str(.2 + .1 * row)) + words(1014, y + 18, T(whole(v)), "body", "ink", True) + "</g>")


_year = lambda i: f"VAR __y{i} = {_all(i - 1, _line)} - SUMX ( FILTER ( ALL ( Subscriptions ), Subscriptions[Period] = __n - 4 && Subscriptions[Operator] = \"{OPERATORS[i - 1]}\" ), {_line} ) "
WORDS = stack(W, H, [
    f"<g class='up'>{words(RIGHT + 6, 206, T('"" & __count'), 'hero', 'amber')}</g><g class='up' style='animation-delay:.12s'>{words(N(f'{RIGHT} - __gap'), 142, T('IF ( __count > 10, "اشتراكاً منزلياً", "اشتراكات منزلية" )'), 'head')}{words(N(f'{RIGHT} - __gap'), 184, T('IF ( __k = 0, "لكل 100 أسرة في البحرين", "لكل 100 أسرة: " & __op )'), 'head')}</g>",
    f"<g class='up' style='animation-delay:.24s'>{words(N(f'{RIGHT} - __gap'), 214, T(f'"المنازل " & {whole("__homes")} & "، والأعمال " & {whole("__firms")} & "، في " & {QUARTER}'), 'lead', 'muted')}</g>",
    words(RIGHT, 262, T('IF ( __k = 0, "كل منزل يمثل أسرة واحدة من كل 100. النوافذ المظلمة لا يقابلها اشتراك.", "كل منزل يمثل أسرة واحدة من كل 100. المضاء منازل المشغّل المختار وحده." )'), "small", "muted") + words(M, 622, "سماكة كل لون في الأنبوب هي حصة المشغّل من كل الاشتراكات", "small", "muted", anchor="end"),
    *(segment(i) for i in range(1, 5)),
    slab(M, 92, 372, 238) + words(M + 356, 116, "صافي الاشتراكات الجديدة في الربع", "body", "ink", True) + words(M + 14, 116, T('IF ( __k = 0, "كل المشغلين", __op )'), "small", "muted", anchor="end") + S(_rows),
    slab(920, 712, 480, 152) + words(RIGHT - 16, 736, "اشتراكات المنازل", "title") + words(936, 736, "اختر مشغّلاً لتُضيء منازله وحدها", "small", "muted", anchor="end"),
    *(operator_row(r, i) for r, i in enumerate(ORDER)),
    slab(M, 712, 864, 152) + words(M + 848, 736, "الحصة من كل الاشتراكات، المنازل والأعمال معاً", "title") + words(M + 16, 736, T('IF ( __n < 5, "لا مقارنة سنوية قبل ⁦2025 Q2⁩", "الأكثر نمواً خلال سنة: " & __top & "، " & ' + signed("__most") + " )"), "small", "amber", anchor="end")],
    LIT + "VAR __homes = CALCULATE ( [Homes], Quarters[N] = __n ) VAR __firms = CALCULATE ( [Business], Quarters[N] = __n ) VAR __gap = IF ( __count > 9, 170, 98 ) " + "".join(_year(i) for i in range(1, 5)) + "VAR __most = MAX ( MAX ( __y1, __y2 ), MAX ( __y3, __y4 ) ) VAR __top = " + "".join(f'IF ( __most = __y{i}, "{OPERATORS[i - 1]}", ' for i in (1, 2, 3)) + f'"{OPERATORS[3]}" ) ) ) ', SLAB)


# Night, sea, ground -----------------------------------------------------------
def palm(x, y, k, lean=1):
    leaves = "".join(f"<path d='M0 -46Q{dx * .5:.0f} {-56 + dy * .2:.0f} {dx} {-46 + dy}Q{dx * .45:.0f} {-50 + dy * .3:.0f} 0 -44z'/>" for dx, dy in ((-24, 2), (-20, 14), (-13, -10), (2, -15), (15, -9), (23, 3), (19, 15), (-9, 19), (9, 19)))
    return f"<g transform='translate({x} {y}) scale({k * lean} {k})'><path d='M-2 0Q1 -24 -1 -46H1.500Q4 -24 3 0z'/>{leaves}</g>".replace(".500", ".5")


def night():
    sky = [((i * 397 + 61) % 1440, 84 + (i * 173) % 210, i) for i in range(110)]
    clear = [(x, y, i) for x, y, i in sky if not (x > 800 and 96 < y < 272) and not (430 < x < 690 and y > 228)]  # in Arabic, a star on a word reads as a dot of a letter
    stars = "".join(f"<circle cx='{x}' cy='{y}' r='{.6 + i % 3 * .35:.2g}' opacity='{.25 + i % 4 * .15:.2g}'/>" for x, y, i in clear)
    moon = (f"<circle cx='700' cy='150' r='130' fill='url(#moon)'/><circle cx='700' cy='150' r='33' style='fill:{role('flame')}'/><g style='fill:{role('muted')}' opacity='.28'><circle cx='690' cy='142' r='7'/><circle cx='708' cy='158' r='9'/><circle cx='710' cy='136' r='4'/><circle cx='688' cy='162' r='4'/></g>")
    terraces = "".join(f"<path d='M0 {y + 5}H1440V{y + 80}H0z' style='fill:{role(c)}'/><path d='M0 {y + 5}H1440' fill='none' style='stroke:{role('haze')}' stroke-opacity='.5'/>" for (y, _), c in zip(ROWS, ("night", "soil2", "night", "soil2")))
    stones = "".join(f"<ellipse cx='{(i * 211 + 40) % 1440}' cy='{706 + (i * 67) % 170}' rx='{5 + i % 4 * 3}' ry='{3 + i % 3 * 1.6:.2g}'/>" for i in range(46))
    return (f"<rect width='{W}' height='{H}' style='fill:{role('deep')}'/><rect width='{W}' height='302' fill='url(#sky)'/><g style='fill:{role('ice')}'>{stars}</g>{moon}<rect y='300' width='{W}' height='80' style='fill:{role('night')}'/><path d='M0 300H{W}' style='stroke:{role('haze')}' stroke-opacity='.8'/>"
            f"{terraces}"
            f"<rect y='598' width='{W}' height='302' style='fill:{role('soil')}'/><rect y='596' width='{W}' height='9' style='fill:{role('line')}'/><path d='M0 596.500H{W}' style='stroke:{role('subtle')}'/>".replace(".500", ".5")
            + f"<g style='fill:{role('soil2')}'>{stones}</g><path d='M0 618H{W}M0 710H{W}' style='stroke:{role('line')}' stroke-dasharray='2 7'/>"
            f"<rect y='606' width='{W}' height='120' fill='url(#warm)'/><rect x='-20' y='{TUBE - 34}' width='{W + 40}' height='68' rx='34' style='fill:{role('deep')};stroke:{role('subtle')}' stroke-width='1.5'/><rect y='{TUBE - 31}' width='{W}' height='62' fill='url(#bore)'/>")


GROUND = ground(0, night(), gradient("sky", [(0, "deep", 1), (.45, "night", 1), (1, "dusk", 1)]) + gradient("bore", [(0, "glass", .75), (.1, "edge", .5), (.3, "empty", 1), (.75, "empty", 1), (.93, "edge", .6), (1, "glass", .8)]) + gradient("warm", [(0, "amber", 0), (.5, "amber", .3), (1, "amber", 0)]) + halo("moon", "flame", .4),
                front=sources(f"المصدر: هيئة تنظيم الاتصالات، مؤشرات الربع الثاني 2025 و2026. المقام 244,976 أسرة لكل الأرباع. الهيئة تنشر {LTR('76%')} لأنها تضيف الأعمال. أرقام المشغلين الآخرين ثابتة منذ نهاية 2024. مجموع الصفوف في {LTR('2025 Q2')} يزيد 189 على الإجمالي المنشور."))
_paths = [(f"M{W + 20} {TUBE + dy}H-20", w, dash, s, late) for dy, w, dash, s, late in ((-13, 2.4, "1.2 32.13", 9, 0), (-6, 1.6, ".8 24.2", 13, 4), (2, 2.4, "1.4 48.6", 7, 2), (10, 1.6, ".7 24.3", 10, 5), (16, 1.3, ".7 32.63", 8, 1))]
FRONT_Y = 436
FRONT = svg(W, 270, f"""<defs>{gradient("sheen", [(0, "white", .9), (.07, "white", .5), (.2, "white", .34), (.36, "white", 0), (.6, "deep", 0), (.84, "deep", .55), (.93, "deep", .2), (1, "white", .35)])}</defs><g transform='translate(0 {-FRONT_Y})'>
<g style='fill:{role("deep")}'>{palm(8, 602, 2.7)}{palm(1436, 602, 2.5, -1)}</g><rect y='{TUBE - 31}' width='{W}' height='62' fill='url(#sheen)'/>{"".join(pulses(d, w, dash, s, "white", late) for d, w, dash, s, late in _paths)}<path d='M0 {TUBE - 20.5}H{W}' style='stroke:{role('white')}' stroke-opacity='.8' stroke-width='1.6'/><path d='M0 {TUBE + 24.5}H{W}' style='stroke:{role('ice')}' stroke-opacity='.35'/>
</g>""")

CARDS = {"Card night": GROUND, "Card street": STREET, "Card tube": FRONT, "Card street words": WORDS}
TABLES = {"Town": TOWN}
CHANGE = {"Color change": color([("[Year change] < 0", "coral")], "mint")}


def page(b, grid):
    col, m = lambda t, c: b.projection("Column", t, c), b.measure
    p = start(b, 0, grid)
    picture(b, p, "Card night", (0, 0, W, H), "ليل فوق البحر، ومقطع في الأرض تحت الشارع", 0)
    picture(b, p, "Card street", (0, TOP, W, TALL), "مئة منزل: تضيء نوافذ منزل واحد لكل اشتراك منزلي من كل مئة أسرة، بلون المشغّل", 0)
    picture(b, p, "Card tube", (0, FRONT_Y, W, 270), "ضوء يعبر أنبوب الزجاج من اليمين إلى اليسار", 0)
    picture(b, p, "Card street words", (0, 0, W, H), "عدد الاشتراكات المنزلية لكل مئة أسرة، واشتراكات كل مشغّل", 0)
    tabs(b, p)
    column_of_choices(b, p, "quarter", (QX + 8, QY, 92, QSTEP * 9), "Quarters", "Quarter", QUARTERS[-1], 9, 9, 1)
    who = column_of_choices(b, p, "operator", (1260, OY, 128, OSTEP * 4), "Subscriptions", "Operator", None, 4)
    Native(b, p).table("operators", (M + 12, 744, 840, 116), [(m("Year change"), "التغير خلال سنة", 130, {"color": "Color change"}), (m("Business"), "الأعمال", 90), (m("Homes"), "المنازل", 90), (m("Share bar"), " ", 280, {"bar": "edge"}), (m("Share"), "الحصة", 80), (col("Subscriptions", "Operator"), "المشغّل", 130)],
                       (m("Homes"), "Descending"), "اشتراكات كل مشغّل وحصته")
    dark_table(b, p, 1)
    p.interactions.append((who, p.visuals[-1]["name"]))  # the table keeps the four operators, so the comparison stays
    return p
