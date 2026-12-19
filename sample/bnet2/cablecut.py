"""Page 3. A cable stripped for the cut: one glass core is one percent of the subscribers, the fastest in the middle.

Year after year the light spreads from the middle to the rim. The layers are those of a real cable: glass, tube, aramid yarn, corrugated steel, sheath.
"""
import math

from data import SPEEDS
from glass import H, LTR, M, N, RIGHT, S, SLAB, T, W, column_of_choices, dark_table, ground, halo, picture, role, slab, sources, stack, start, svg, tabs, when, words
from native import Native

CX, CY, R, FLAT, TILT = 540, 436, 246, .84, 17
HUES = ["amber", "violet", "mint", "cyan", "subtle"]
SHORT = ["جيجابت واحد فأكثر", "من 500 ميجابت إلى جيجابت", "من 300 إلى 500 ميجابت", "من 100 إلى 300 ميجابت", "أقل من 100 ميجابت"]
CELL = 18.6
LOOK = "".join(f".t{i}{{fill:var(--{h});--in:var(--{'white' if i < 5 else 'muted'});--g:{.34 if i < 5 else 0}}}" for i, h in enumerate(HUES, 1)) + ".t0{fill:#0a1230;--in:#0a1230;--g:0}@keyframes kindle{from{fill:#1a2650;--in:#1a2650;--g:0}}.kindle{animation:kindle .5s both}"


def cores():
    """Core n lies at a distance that gives every core the same area."""
    rows = []
    for n in range(1, 101):
        a, r = n * math.pi * (3 - math.sqrt(5)), (R - 20) * math.sqrt((n - .5) / 100)
        rows.append((n, f"translate({r * math.cos(a):.1f} {r * math.sin(a):.1f})", round(r * math.cos(a), 1), round(r * math.sin(a), 1)))
    return rows


CORES = cores()
LABEL_Y = [226, 314, 402, 490, 578]


def targets():
    """The core that the wire of each label touches, for each year. Their heights follow the labels, so the wires do not cross."""
    rows, t = [], math.radians(TILT)
    for year, row in SPEEDS.items():
        done = 0
        for i, share in enumerate(row):
            group, done = CORES[done:done + share], done + share
            if not group:
                continue
            place = lambda c: (CX + c[2] * FLAT * math.cos(t) - c[3] * math.sin(t), CY + c[2] * FLAT * math.sin(t) + c[3] * math.cos(t))
            best = min(group, key=lambda c: 5 * abs(place(c)[1] - CY - (0, 24, 48, 96, 156)[i]) + place(c)[0])
            rows.append((year * 10 + i + 1, year, i + 1, *(round(v) for v in place(best))))
    return rows


_share = lambda i: f"SUMX ( FILTER ( ALL ( Speeds ), Speeds[Year] = __y && Speeds[Rank] = {i} ), Speeds[Percent] )"
NOW = "VAR __y = SELECTEDVALUE ( Speeds[Year], 2024 ) " + "".join(f"VAR __p{i} = {_share(i)} " for i in range(1, 6)) + "VAR __t0 = 0 " + "".join(f"VAR __t{i} = __t{i - 1} + __p{i} " for i in range(1, 6)) + "VAR __fast = 100 - __p5 "
_tier = "IF ( Cores[Core] <= __t1, 1, IF ( Cores[Core] <= __t2, 2, IF ( Cores[Core] <= __t3, 3, IF ( Cores[Core] <= __t4, 4, IF ( Cores[Core] <= __t5, 5, 0 ) ) ) ) )"
_cores = S(f'CONCATENATEX ( Cores, VAR __c = {_tier} RETURN "<use href=\'#core\' transform=\'" & Cores[Spot] & "\' class=\'t" & __c & IF ( __c > 0 && __c < 5, " kindle\' style=\'animation-delay:" & KR.Svg.Num ( 0.4 + 0.016 * Cores[Core] ) & "s", "" ) & "\'/>", "", Cores[Core], ASC )')
CORE = (f"<g id='core'><circle r='{CELL}' style='fill:{role('deep')}'/><circle r='{CELL - 1.4:.1f}' fill-opacity='.2'/><circle r='{CELL - 1.4:.1f}' fill='none' style='stroke:{role('glass')}' stroke-opacity='.55' stroke-width='1.1'/><circle r='14' style='opacity:var(--g)'/><circle r='8.6'/><circle cx='-1' cy='-1.5' r='4.6' style='fill:var(--in)'/>"
        f"<path d='M-13 -7A15 15 0 0 1 3 -14.6' fill='none' style='stroke:{role('white')}' stroke-opacity='.75' stroke-width='1.6' stroke-linecap='round'/></g>")
FACE_X, FACE_Y, FACE_S = 248, 120, 600
FACE = svg(FACE_S, FACE_S, f"""<defs><style>{LOOK}</style>{CORE}{halo("flare", "cyan", .6)}</defs><g transform='translate({CX - FACE_X} {CY - FACE_Y})'><circle r='290' fill='url(#flare)' opacity='{N("0.1 + 0.9 * __fast / 100")}' class='fade'/><g transform='rotate({TILT}) scale({FLAT} 1)'>
<circle r='{R}' style='fill:{role('deep')};stroke:{role('ice')}' stroke-opacity='.75' stroke-width='3'/><circle r='{R - 5}' fill='none' style='stroke:{role('edge')}' stroke-width='6'/>{_cores}</g></g>""", NOW)


# The cable itself, along its own axis: x goes away from the reader ----------------
def side(x0, x1, r, body):
    """Side of a tube: between the right half of its near end and the right half of its far end."""
    k = r * FLAT
    return f"<path d='M{x0} {-r}H{x1}A{k:.0f} {r} 0 0 1 {x1} {r}H{x0}A{k:.0f} {r} 0 0 0 {x0} {-r}z' fill='url(#{body})'/>"


def rim(x0, r, hue, inner=None):
    """Cut end of a layer, with the shadow that the next layer leaves in it."""
    ring = f"<ellipse cx='{x0}' rx='{r * FLAT:.0f}' ry='{r}' style='fill:{role(hue)};stroke:{role('ice')}' stroke-opacity='.55' stroke-width='1.4'/>"
    return ring + (f"<ellipse cx='{x0}' rx='{inner * FLAT:.0f}' ry='{inner}' style='fill:{role('deep')}'/>" if inner else "")


ring_x = lambda r, y: r * FLAT * math.sqrt(max(0, 1 - (y / r) ** 2))


def yarn(x0, x1, r):
    """Aramid yarn: golden threads along the tube, and loose ends that bend away from the cut."""
    out = []
    for i in range(54):
        y = -r * math.cos(math.pi * (i + .5) / 54)
        x, free = ring_x(r, y), (24 + i * 37 % 40) * (1 if y < 235 else .45)
        out.append(f"M{x1 + x:.0f} {y:.0f}L{x0 + x:.0f} {y:.0f}q{-free * .5:.0f} {y * .02:.0f} {-free} {y * .1 + (i * 29 % 21 - 10):.0f}")
    paths = ["".join(out[k::3]) for k in range(3)]
    return "<g fill='none' stroke-linecap='round' stroke-linejoin='round'>" + "".join(f"<path d='{d}' style='stroke:{role(c)}' stroke-width='{w}' stroke-opacity='{o}'/>" for d, c, w, o in zip(paths, ("amber", "flame", "amber"), (3.4, 1.4, 2), (.8, .75, .5), strict=True)) + "</g>"


def cable():
    """Drawn from the far end to the near end."""
    steel = "".join(f"<path d='M{x} -274A{274 * FLAT:.0f} 274 0 0 1 {x} 274' fill='none' stroke='url(#steelrib)' stroke-width='8'/>" for x in range(392, 290, -14))
    rows = [(-.97 + 1.94 * i / 19) * R for i in range(20)]
    lines = "".join(f"M{84 + ring_x(R, y):.0f} {y:.0f}L{ring_x(R, y):.0f} {y:.0f}" for y in rows)
    marks = "".join(f"<path d='M{x} -150h30M{x + 38} -150h12' style='stroke:{role('muted')}' stroke-width='5' stroke-opacity='.5'/>" for x in (700, 820, 940))
    return (f"<g transform='translate({CX} {CY}) rotate({TILT})'>{side(400, 1500, 312, 'jacket')}{marks}{rim(400, 312, 'subtle', 290)}{side(286, 400, 274, 'steel')}{steel}{rim(286, 274, 'edge', 266)}{side(176, 286, 262, 'buffer')}{yarn(176, 286, 262)}"
            f"{rim(176, 256, 'edge')}{side(80, 176, 256, 'buffer')}{rim(80, 256, 'edge', 250)}{side(0, 82, R, 'bundle')}<path d='{lines}' fill='none' style='stroke:{role('cyan')}' stroke-opacity='.55' stroke-width='9'/><path d='{lines}' fill='none' style='stroke:{role('white')}' stroke-opacity='.6' stroke-width='1.4'/>"
            f"<path class='light' d='{lines}' pathLength='2000' stroke-dasharray='14 86' fill='none' style='stroke:{role('white')};animation-duration:1.8s' stroke-width='4' stroke-linecap='round'/></g>")


_g = lambda name, stops: f"<linearGradient id='{name}' gradientUnits='userSpaceOnUse' x1='0' y1='-{312 if name == 'jacket' else 270}' x2='0' y2='{312 if name == 'jacket' else 270}'>" + "".join(f"<stop offset='{o}' style='stop-color:{role(c)};stop-opacity:{a}'/>" for o, c, a in stops) + "</linearGradient>"
DEFS = (_g("jacket", [(0, "line", 1), (.1, "edge", 1), (.17, "subtle", 1), (.26, "line", 1), (.6, "night", 1), (.94, "deep", 1), (1, "line", 1)]) + _g("steel", [(0, "edge", 1), (.16, "muted", 1), (.3, "subtle", 1), (.7, "line", 1), (1, "edge", 1)])
        + _g("steelrib", [(0, "subtle", 1), (.14, "white", 1), (.24, "ice", 1), (.42, "subtle", 1), (.8, "line", 1), (1, "subtle", 1)]) + _g("buffer", [(0, "edge", 1), (.14, "ice", 1), (.28, "glass", 1), (.6, "edge", 1), (.9, "line", 1), (1, "glass", 1)])
        + _g("bundle", [(0, "glass", 1), (.15, "edge", 1), (.5, "soil2", 1), (1, "edge", 1)]) + halo("depth", "dusk", .9))
BENCH = ground(2, f"<rect width='{W}' height='{H}' style='fill:{role('deep')}'/><ellipse cx='{CX + 60}' cy='{CY}' rx='820' ry='560' fill='url(#depth)'/>{cable()}", DEFS, "حتى نهاية 2024",
               sources(f"المصدر: هيئة تنظيم الاتصالات، التقرير السنوي، ديسمبر 2025، ص 22. نسب مدوّرة من المصدر، فقد يبلغ مجموعها {LTR('99%')}. النسبة الكبيرة هي 100 ناقص حصة السرعات الأقل من 100 ميجابت."))


# Words, labels, years -----------------------------------------------------------
def label(i):
    """Share of one speed, and a wire to one of its cores."""
    y = LABEL_Y[i - 1]
    at = lambda c: N(f"MAXX ( FILTER ( ALL ( Wires ), Wires[Wire] = __y * 10 + {i} ), Wires[{c}] )")
    wire = (f"<g class='fade' style='animation-delay:{1.4 + .1 * i:.1f}s'><path d='M238 {y - 8}H262L{at('Core x')} {at('Core y')}' fill='none' style='stroke:{role('deep')}' stroke-opacity='.7' stroke-width='4'/><path d='M238 {y - 8}H262L{at('Core x')} {at('Core y')}' fill='none' style='stroke:{role('white')}' stroke-width='1.2'/>"
            f"<circle cx='{at('Core x')}' cy='{at('Core y')}' r='4' style='fill:{role('deep')};stroke:{role('white')}' stroke-width='2'/></g>")
    return (when(f"__p{i} > 0", wire) + f"<g opacity='{S(f'IF ( __p{i} > 0, "1", ".45" )')}'><circle cx='222' cy='{y - 8}' r='6' style='fill:{role(HUES[i - 1])}'/>" + words(206, y, T(ltr_pct(f"__p{i}")), "num")
            + words(228, y + 22, SHORT[i - 1], "small", "muted") + "</g>")


ltr_pct = lambda e: f'"\u2066" & {e} & "%\u2069"'
YX, YY, STEP = 1276, 352, 27
_years = list(SPEEDS)


def year_row(k):
    """The whole year as one rod of glass, the fastest on the right."""
    y, out, at = YY + STEP * k + 8, "", 0
    for i, v in enumerate(SPEEDS[_years[k]]):
        out += f"<rect x='{YX - 1.8 * (at + v):.1f}' y='{y}' width='{1.8 * v:.1f}' height='11' style='fill:{role(HUES[i])}'/>" if v else ""
        at += v
    on = f"__y = {_years[k]}"
    return f"<g opacity='{S(f'IF ( {on}, "1", ".5" )')}'><g class='grow' style='animation-delay:{.08 * k:.2f}s'>{out}<rect x='{YX - 1.8 * at + 2:.1f}' y='{y + 2}' width='{1.8 * at - 4:.1f}' height='2.4' fill-opacity='.5' style='fill:{role('white')}'/></g>" + words(1056, y + 10, LTR(f"{100 - SPEEDS[_years[k]][4]}%"), "body", "ink", True, "end") + "</g>"


def face(k):
    """The cut of every year, from the right to the left: the lit area is the share of the fast lines."""
    x, fast, on, r = 640 - 94 * k, 100 - SPEEDS[_years[k]][4], f"__y = {_years[k]}", 34
    return (f"<g opacity='{S(f'IF ( {on}, "1", ".55" )')}'><circle cx='{x}' cy='792' r='{r}' style='fill:{role('line')};stroke:{S(f'IF ( {on}, "var(--white)", "var(--subtle)" )')}' stroke-width='{S(f'IF ( {on}, "2.5", "1" )')}'/><g class='pop' style='animation-delay:{.3 + .12 * k:.2f}s'><circle cx='{x}' cy='792' r='{r * math.sqrt(fast / 100):.1f}' style='fill:{role('cyan')}'/>"
            f"<circle cx='{x}' cy='792' r='{r * math.sqrt(fast / 100) * .5:.1f}' fill-opacity='.6' style='fill:{role('white')}'/></g>" + words(x, 852, str(_years[k]), "small", "ink", True, "middle") + "</g>")


SAY = stack(W, H, [
    f"<g class='up'>{words(RIGHT + 6, 206, T(ltr_pct('__fast')), 'hero', 'amber')}</g><g class='up' style='animation-delay:.12s'>{words(N(f'{RIGHT} - IF ( __fast > 9, 300, 226 )'), 142, 'من المشتركين', 'head')}{words(N(f'{RIGHT} - IF ( __fast > 9, 300, 226 )'), 184, 'على 100 ميجابت أو أكثر', 'head')}</g>",
    f"<g class='up' style='animation-delay:.24s'>{words(RIGHT, 246, T('IF ( __y = 2018, "بداية السلسلة المنشورة: الضوء في المركز وحده.", "في عام " & __y & "، مقابل ⁦3%⁩ في عام 2018." )'), 'lead')}{words(RIGHT, 272, T(f'IF ( __p1 + __p2 = 0, "500 ميجابت أو أكثر: صفر بعد التدوير.", "على 500 ميجابت أو أكثر: " & {ltr_pct("( __p1 + __p2 )")} & " فقط." )'), 'lead', 'muted')}</g>",
    words(M, 112, f"كل ليفة تمثل {LTR('1%')} من المشتركين", "small", "muted", anchor="end") + when("__t5 < 100", words(M, 132, "الليفة الفارغة: فرق التدوير في المصدر", "small", "muted", anchor="end")),
    *(label(i) for i in range(1, 6)),
    slab(1040, 300, 360, 250) + words(RIGHT - 16, 326, "اختر السنة", "title") + words(1056, 326, "الأسرع على اليمين", "small", "muted", anchor="end"), *(year_row(k) for k in range(7)),
    slab(1040, 566, 360, 180) + words(RIGHT - 16, 592, T('"فئات السرعة في " & __y'), "title"),
    words(430, 738, "المساحة المضيئة: المشتركون على 100 ميجابت أو أكثر", "small", "muted"), *(face(k) for k in range(7)),
], NOW, SLAB)

CARDS = {"Card cable": BENCH, "Card cores": FACE, "Card cable words": SAY}
TABLES = {"Cores": ([("Core", "int64"), ("Spot", "string")], [c[:2] for c in CORES]), "Wires": ([("Wire", "int64"), ("Wire year", "int64"), ("Wire rank", "int64"), ("Core x", "int64"), ("Core y", "int64")], targets())}


def page(b, grid):
    col, m = lambda t, c: b.projection("Column", t, c), b.measure
    p = start(b, 2, grid)
    picture(b, p, "Card cable", (0, 0, W, H), "كابل مقطوع ومنزوع الطبقات: زجاج وأنبوب وخيوط أراميد وفولاذ وغلاف", 0)
    picture(b, p, "Card cores", (FACE_X, FACE_Y, FACE_S, FACE_S), "مقطع الكابل: مئة ليفة، ليفة لكل واحد في المئة من المشتركين، بلون سرعتها", 0)
    picture(b, p, "Card cable words", (0, 0, W, H), "حصة كل سرعة في السنة المختارة، ومقطع كل سنة", 0)
    tabs(b, p)
    column_of_choices(b, p, "year", (1288, YY, 100, STEP * 7), "Speeds", "Year", 2024, 7, 10, 2)
    Native(b, p).table("tiers", (1052, 600, 336, 140), [(m("Speed share 2018"), "بداية السلسلة", 82), (m("Speed share"), "الحصة", 52), (col("Speeds", "Tier"), "فئة السرعة", 196), (col("Speeds", "Rank"), "#", 26)], (col("Speeds", "Rank"), "Ascending"), "حصة كل فئة سرعة")
    dark_table(b, p, 1)
    return p
