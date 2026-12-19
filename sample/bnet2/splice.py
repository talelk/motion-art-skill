"""Page 4. The installer's splice tray: every sleeve stands for ten visits, and a broken sleeve is ten homes the installer must go back to.

The tray holds the extra visits of the lowest rate in the list, 95%. A better rate mends sleeves and the light passes again.
"""
import math

from data import DAYS, INSTALLS, RATES
from glass import H, LTR, M, N, RIGHT, S, SLAB, T, W, column_of_choices, dark_table, gradient, ground, halo, ltr, picture, pill, pulses, role, slab, sources, stack, start, strand, svg, tabs, when, whole, words
from native import Native

WORST, UNIT = INSTALLS * (1 - RATES[0][1]), 10
ROWS, COLS = 34, 4
SLEEVES = int(WORST / UNIT + .5)  # 136, which fills the four columns
TX, TY, TW, TH = 40, 92, 884, 612
X0, Y0, DX, DY, LONG = 748, 186, 132, 12.8, 106  # right end of the first sleeve, pitch, length

PLACES = [(n + 1, f"translate({X0 - DX * (n // ROWS)} {Y0 + DY * (n % ROWS):.1f})", round(.5 + .012 * n, 2)) for n in range(SLEEVES)]
NOW = f"VAR __v = ROUND ( [Extra visits], 0 ) VAR __worst = {int(WORST + .5)} VAR __s = ROUND ( [Extra visits] / {UNIT}, 0 ) VAR __rate = [First visit rate] "
LOOK = ".sb{--c:var(--coral);--l:none;--b:inline}.so{--c:var(--cyan);--l:inline;--b:none}@keyframes mend{from{--c:var(--coral);--l:none;--b:inline}}.mend{animation:mend .4s both}"
# One sleeve: heat-shrunk glass around a steel pin, with the fibre inside. Light passes, or stops at the break.
SLEEVE = (f"<g id='sv'><rect x='-{LONG}' y='-4.6' width='{LONG}' height='9.2' rx='4.6' style='fill:{role('deep')}'/><rect x='-{LONG}' y='-4.6' width='{LONG}' height='9.2' rx='4.6' fill-opacity='.26' style='fill:var(--c);stroke:var(--c)' stroke-opacity='.75' stroke-width='.9'/>"
          f"<path d='M0 0h-{LONG}' style='display:var(--l);stroke:{role('white')}' stroke-width='2'/><path d='M0 0h-44M-62 0h-{LONG - 62}' style='display:var(--b);stroke:var(--c)' stroke-width='1.6'/><circle cx='-53' r='2.2' style='display:var(--b);fill:{role('flame')}'/>"
          f"<path d='M-5 -2.7h-{LONG - 10}' style='stroke:{role('white')}' stroke-opacity='.45' stroke-width='1'/></g>")
COMB = svg(700, 480, f"<defs><style>{LOOK}</style>{SLEEVE}</defs><g class='fade'><g transform='translate(-160 -168)'>" + S('CONCATENATEX ( Sleeves, "<use href=\'#sv\' transform=\'" & Sleeves[Slot] & "\' class=\'" & IF ( Sleeves[Sleeve] <= __s, "sb", "so mend\' style=\'animation-delay:" & KR.Svg.Num ( Sleeves[Moment] ) & "s" ) & "\'/>", "", Sleeves[Sleeve], ASC )') + "</g></g>", NOW)


def screw(x, y):
    return f"<circle cx='{x}' cy='{y}' r='11' style='fill:{role('deep')}'/><circle cx='{x}' cy='{y}' r='8.5' fill='url(#steel)'/><path d='M{x - 5} {y - 3}l10 6' style='stroke:{role('deep')}' stroke-width='2'/>"


def coils():
    """Spare fibre kept in wide turns: glass breaks when it is bent too tight. Each turn lies a little off the next one."""
    hues, out = ("cyan", "ice", "amber", "mint", "violet", "cyan", "flame", "glass", "cyan", "mint"), ""
    for i, hue in enumerate(hues):
        d, dx, dy = 5.4 * i, (i * 7 % 5 - 2) * 1.6, (i * 3 % 5 - 2) * 1.1
        x, y, w, h, r = TX + 26 + d + dx, TY + 24 + d * .62 + dy, TW - 52 - 2 * d, TH - 48 - 1.24 * d, 150 - d * .8
        out += f"<rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{r:.0f}' style='stroke:{role('deep')}' stroke-width='4.6'/><rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{r:.0f}' style='stroke:{role(hue)}' stroke-opacity='.85' stroke-width='2.2'/><rect x='{x:.1f}' y='{y - .7:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{r:.0f}' style='stroke:{role('white')}' stroke-opacity='.35' stroke-width='.7'/>"
        if i % 3 == 0:
            out += f"<rect class='light' x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{r:.0f}' pathLength='100' stroke-dasharray='1.4 48.6' style='stroke:{role('white')};animation-direction:reverse;animation-duration:{9 + i}s' stroke-width='3.4' stroke-linecap='round'/>"
    return f"<g fill='none'>{out}</g>"


def harp():
    """One strand for each row of sleeves. It leaves the turns on the right, crosses four sleeves and joins the turns again on the left."""
    ways = []
    for n in range(ROWS):
        y, up = Y0 + DY * n, n < ROWS / 2
        k = n if up else ROWS - 1 - n
        far, way = 10 + k * 3.1, -1 if up else 1
        bend = y + way * (26 + k * 4.5)
        arc = max(0, TY + 38 + 134 - bend, bend - (TY + TH - 38 - 134))  # the turns are round in the corners, and each strand ends on them
        inset = 34 + far * .55 + 134 - math.sqrt(134 ** 2 - min(arc, 130) ** 2)
        ways.append(f"M{TX + TW - inset:.0f} {bend:.0f}C{TX + TW - inset - 8:.0f} {y:.1f} 826 {y:.1f} 776 {y:.1f}H222C180 {y:.1f} {TX + inset + 8:.0f} {y:.1f} {TX + inset:.0f} {bend:.0f}")
    d, lit = "".join(ways), [w.split("H222")[0] + f"H{X0}" for w in ways]  # the light of the harp stops at the first sleeve: the sleeves say whether it passes
    return (f"<g fill='none' stroke-linecap='round'><path d='{d}' style='stroke:{role('deep')}' stroke-width='3.4'/><path d='{d}' style='stroke:{role('glass')}' stroke-opacity='.75' stroke-width='1.5'/></g>"
            + "".join(f"<path class='light' d='{''.join(lit[k::3])}' pathLength='{100 * len(ways[k::3])}' stroke-dasharray='9 91' fill='none' style='stroke:{role('white')};animation-duration:{s}s' stroke-width='2.2' stroke-linecap='round'/>" for k, s in ((0, 3.2), (1, 4.3), (2, 5.1))))


def tray():
    shade = "".join(f"<rect x='{TX - g}' y='{TY + 14 - g * .4:.0f}' width='{TW + 2 * g}' height='{TH + g}' rx='{60 + g}' style='fill:{role('deep')}' opacity='.25'/>" for g in (6, 14, 24))
    feed = f"M{W + 20} 530H{TX + TW - 60}"
    tabs_ = "".join(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='6' fill='url(#clip)' style='stroke:{role('subtle')}' stroke-opacity='.8'/><path d='M{x + 5} {y + 2.5}h{w - 10}' style='stroke:{role('ice')}' stroke-opacity='.7'/>"
                    for x, y, w, h in ((260, TY + 12, 34, 52), (466, TY + 12, 34, 52), (672, TY + 12, 34, 52), (260, TY + TH - 64, 34, 52), (466, TY + TH - 64, 34, 52), (672, TY + TH - 64, 34, 52)))
    combs = "".join(f"<rect x='{X0 - DX * c - x}' y='{Y0 - 11}' width='13' height='{DY * ROWS + 9:.0f}' rx='3' fill='url(#clip)' style='stroke:{role('edge')}' stroke-opacity='.8'/>" for c in range(COLS) for x in (28, LONG - 15))
    return (f"{shade}<rect x='{TX}' y='{TY}' width='{TW}' height='{TH}' rx='62' fill='url(#shell)'/><rect x='{TX + 1}' y='{TY + 1}' width='{TW - 2}' height='{TH - 2}' rx='61' fill='none' stroke='url(#lip)' stroke-width='2'/>"
            f"<rect x='{TX + 14}' y='{TY + 13}' width='{TW - 28}' height='{TH - 26}' rx='50' fill='url(#well)'/><rect x='{TX + 14}' y='{TY + 13}' width='{TW - 28}' height='{TH - 26}' rx='50' fill='none' style='stroke:{role('deep')}' stroke-width='2'/>"
            f"{strand(feed, 15, 'cyan', .5)}{pulses(feed, 4, '5 45', 4, 'cyan')}{coils()}{harp()}{combs}{tabs_}"
            f"<rect x='{TX + TW - 34}' y='507' width='46' height='44' rx='8' fill='url(#clip)' style='stroke:{role('subtle')}'/>" + "".join(screw(x, y) for x, y in ((TX + 32, TY + 30), (TX + TW - 32, TY + 30), (TX + 32, TY + TH - 30), (TX + TW - 32, TY + TH - 30))))


BENCH = ground(3, f"<rect width='{W}' height='{H}' style='fill:{role('deep')}'/><ellipse cx='480' cy='400' rx='900' ry='560' fill='url(#lamp)'/>{tray()}",
               halo("lamp", "dusk", 1) + gradient("shell", [(0, "edge", 1), (.5, "line", 1), (1, "empty", 1)], .3) + gradient("well", [(0, "deep", 1), (.12, "night", 1), (1, "soil2", 1)]) + gradient("lip", [(0, "ice", .9), (.3, "subtle", .6), (1, "edge", .4)], .2)
               + gradient("clip", [(0, "edge", .95), (.5, "line", .95), (1, "empty", .95)]) + gradient("steel", [(0, "ice", 1), (.5, "subtle", 1), (1, "line", 1)], 1), "من يناير إلى أكتوبر",
               sources("المصدر: بيان بي نت كما ورد في مقتطفات البحث، وسنته غير مؤكدة. لم نقرأ النص الكامل، فيجب التحقق منه قبل النشر. الزيارات الإضافية رقم محسوب: العمليات × (1 − نسبة النجاح)، بافتراض زيارة إضافية واحدة لكل حالة."))

# Words, rates, one thousand installations ---------------------------------------
YY, STEP = 352, 32


def rate_row(k):
    name, rate = RATES[k]
    v, y, on = int(INSTALLS * (1 - rate) + .5), YY + STEP * k, f"ABS ( __rate - {rate} ) < 0.0001"
    long = 190 * v / WORST
    return (f"<g opacity='{S(f'IF ( {on}, "1", ".5" )')}'><rect x='1086' y='{y + 10}' width='190' height='12' rx='6' style='fill:{role('empty')}'/><g class='grow' style='animation-delay:{.08 * k:.2f}s'><rect x='{1276 - long:.1f}' y='{y + 10}' width='{long:.1f}' height='12' rx='6' style='fill:{role('coral')}'/>"
            f"<rect x='{1280 - long:.1f}' y='{y + 12.5}' width='{long - 8:.1f}' height='2.6' rx='1' fill-opacity='.5' style='fill:{role('white')}'/></g>" + words(1000, y + 21, LTR(f"{v:,}"), "lead", "ink", True, "end") + "</g>")


GX, GY, G = 988, 594, 8  # fifty by twenty
THOUSAND = (f"<g transform='translate({GX} {GY})'><rect width='{50 * G}' height='{20 * G}' fill='url(#dot)'/></g>"
            + f"<g transform='translate({GX + 50 * G} {GY})'><g class='fade' style='animation-delay:.6s'><rect x='{N(f'-{G} * INT ( __m / 20 )')}' width='{N(f'{G} * INT ( __m / 20 )')}' height='{20 * G}' style='fill:{role('surface')}'/><rect x='{N(f'-{G} * INT ( __m / 20 )')}' width='{N(f'{G} * INT ( __m / 20 )')}' height='{20 * G}' fill='url(#bad)'/>"
            f"<rect x='{N(f'-{G} * INT ( __m / 20 ) - {G}')}' width='{G}' height='{N(f'{G} * MOD ( __m, 20 )')}' style='fill:{role('surface')}'/><rect x='{N(f'-{G} * INT ( __m / 20 ) - {G}')}' width='{G}' height='{N(f'{G} * MOD ( __m, 20 )')}' fill='url(#bad)'/></g></g>")
_dot = lambda name, hue: f"<pattern id='{name}' width='{G}' height='{G}' patternUnits='userSpaceOnUse'><circle cx='4' cy='4' r='2.7' style='fill:{role(hue)}'/><circle cx='3.5' cy='3.3' r='1' style='fill:{role('white')}'/></pattern>"
_first, _last = f"{X0 - 50} {Y0}", f"{X0 - DX * 3 - 50} {Y0 + DY * 33:.0f}"


def mark(at, x, y, w, name, value, hue):
    px, py = at.split()
    return f"<path d='M{px} {y + (26 if float(py) > y else 0)}V{py}' style='stroke:{role('deep')}' stroke-width='4'/><path d='M{px} {y + (26 if float(py) > y else 0)}V{py}' style='stroke:{role(hue)}' stroke-width='1.3'/><circle cx='{px}' cy='{py}' r='4.5' style='fill:{role('deep')};stroke:{role(hue)}' stroke-width='2'/>" + pill(x, y, w, name, value, role(hue))


stat = lambda x, value, label: words(x, 786, value, "num") + words(x, 812, label, "small", "muted")
SAY = stack(W, H, [
    f"<g class='up'>{words(RIGHT + 6, 206, T(whole('__v')), 'hero', 'coral')}</g><g class='up' style='animation-delay:.12s'>{words(N(f'{RIGHT} - IF ( __v > 999, 350, 246 )'), 142, 'زيارة', 'head')}{words(N(f'{RIGHT} - IF ( __v > 999, 350, 246 )'), 184, 'إضافية', 'head')}</g>",
    f"<g class='up' style='animation-delay:.24s'>{words(RIGHT, 246, T(f'"عند نجاح " & {ltr('SELECTEDVALUE ( Rates[Rate], "98.2%" )')} & IF ( ABS ( __rate - 0.982 ) < 0.0001, " من أول زيارة، كما أعلنت بي نت.", " من أول زيارة، وهو افتراض للمقارنة." )'), 'lead')}{words(RIGHT, 272, T(f'IF ( __v = __worst, "هذه أدنى نسبة في القائمة، وهي أساس المقارنة.", "أقل بمقدار " & {whole("__worst - __v")} & " مما عند نجاح ⁦95%⁩." )'), 'lead', 'muted')}</g>",
    slab(960, 296, 440, 226) + words(RIGHT - 16, 322, "اختر نسبة النجاح من أول زيارة", "title") + words(976, 322, "زيارات إضافية", "small", "muted", anchor="end"), *(rate_row(k) for k in range(5)),
    slab(960, 538, 440, 326) + words(RIGHT - 16, 564, "من كل ألف عملية تركيب", "title") + words(976, 564, T(f'"تحتاج " & {whole("__m")} & " إلى زيارة أخرى"'), "small", "coral", anchor="end") + THOUSAND,
    stat(RIGHT - 16, f"{INSTALLS:,}", "عملية تركيب") + stat(1256, f"{INSTALLS / DAYS:.0f}", "في اليوم، متوسط محسوب") + stat(1096, LTR("96%"), "اكتملت في اليوم نفسه"),
    words(RIGHT - 16, 842, f"هدف الشركة للنجاح من أول زيارة {LTR('98%')}، والنسبة المعلنة {LTR('98.2%')}.", "body"),
    f"<g class='fade' style='animation-delay:1s'>{mark(_first, 790, 80, 188, 'زيارات إضافية', T(whole('__v')), 'coral')}</g>" + when("__worst > __v", f"<g class='fade' style='animation-delay:1.6s'>{mark(_last, 420, 686, 188, 'زيارات أقل', T(whole('__worst - __v')), 'cyan')}</g>"),
    words(924, 734, f"كل وصلة في العلبة تمثل {UNIT} زيارات", "title") + words(924, 758, f"العلبة كلها: {int(WORST + .5):,} زيارة إضافية", "body", "muted") + words(924, 778, f"عند نجاح {LTR('95%')}، وهي أساس المقارنة.", "body", "muted") + words(924, 808, "الوصلة الحمراء توقف الضوء:", "body", "coral") + words(924, 828, "على الفني أن يعود.", "body", "coral"),
    slab(M, 722, 620, 142),
], NOW + "VAR __m = ROUND ( 1000 * ( 1 - __rate ), 0 ) ", SLAB + _dot("dot", "cyan") + _dot("bad", "coral"))

CARDS = {"Card tray": BENCH, "Card sleeves": COMB, "Card tray words": SAY}
TABLES = {"Sleeves": ([("Sleeve", "int64"), ("Slot", "string"), ("Moment", "double")], PLACES)}
MEASURES = {"Saved visits": (f"ROUND ( {INSTALLS} * {1 - RATES[0][1]:.2f}, 0 ) - ROUND ( [Extra visits], 0 )", "#,0")}


def page(b, grid):
    col, m = lambda t, c: b.projection("Column", t, c), b.measure
    p = start(b, 3, grid)
    picture(b, p, "Card tray", (0, 0, W, H), "علبة وصلات الألياف من الأعلى، ولفات الزجاج حول المشط", 0)
    picture(b, p, "Card sleeves", (160, 168, 700, 480), "مئة وست وثلاثون وصلة، كل وصلة عشر زيارات: الحمراء زيارات إضافية", 0)
    picture(b, p, "Card tray words", (0, 0, W, H), "عدد الزيارات الإضافية عند نسبة النجاح المختارة، والفرق عن 95%", 0)
    tabs(b, p)
    rate = column_of_choices(b, p, "rate", (1288, YY, 100, STEP * 5), "Rates", "Rate", "98.2%", 5, 11, 3)
    Native(b, p).table("rates", (M + 12, 728, 596, 134), [(m("Saved visits"), "زيارات موفّرة", 130), (m("Extra visits"), "زيارات إضافية", 130), (col("Rates", "Rate"), "النجاح من أول زيارة", 160)], (col("Rates", "Rate"), "Ascending"), "الزيارات الإضافية حسب نسبة النجاح")
    dark_table(b, p, 0)
    p.interactions.append((rate, p.visuals[-1]["name"]))
    return p
