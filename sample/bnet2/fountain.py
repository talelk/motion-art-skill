"""Page 2. A lamp of glass strands: each strand carries five petabytes of the quarter. The strands added since the first published quarter are amber and fall on the outside.

The same glass has to carry more light: traffic grows much faster than the lines, so the two are compared on one scale.
"""
import math

from data import PB, QUARTERS, TRAFFIC, USE
from glass import H, LTR, M, N, QUARTER, RIGHT, S, SLAB, T, W, column_of_choices, dark_table, each, gradient, ground, halo, pct, picture, pin, pulses, role, slab, sources, stack, start, strand, svg, tabs, when, whole, words
from native import Native
import system

CX, FLOOR, STRANDS, BASE = 462, 694, 81, TRAFFIC[0] // PB


def fibres():
    """Strand n leans more than strand n - 1, all around the base, seen from a little above."""
    rows = []
    for n in range(1, STRANDS + 1):
        turn, lean = n * math.pi * (3 - math.sqrt(5)), math.radians(8 + 78 * (n / STRANDS) ** .62)
        out, deep = 405 * math.sin(lean) * math.cos(turn), math.sin(lean) * math.sin(turn)
        high = 430 * math.cos(lean) ** .8 + 70 * (1 - n / STRANDS) + 74 - 52 * deep
        x, y = CX + out, FLOOR - high
        top = FLOOR - high * 1.02 - 140 * math.sin(lean) ** 2 - 26
        foot = CX + out * .035
        d = f"M{foot:.0f} {FLOOR - 26}C{foot + out * .04:.0f} {FLOOR - 190} {CX + out * .62:.0f} {top:.0f} {x:.0f} {y:.0f}"
        rows.append((n, d, f"translate({x:.0f} {y:.0f}) scale({.8 + .32 * (deep + 1) / 2 + (.12 if n > BASE else 0):.2f})", int(deep > 0), round(x), round(y)))
    return [("Fibre", "int64"), ("Course", "string"), ("Tip", "string"), ("Near", "int64"), ("End x", "int64"), ("End y", "int64")], rows


FIBRES = fibres()
CSS = (f"@keyframes sprout{{from{{transform:scale(.12,0)}}}}.sprout{{transform-origin:{CX}px {FLOOR}px;animation:sprout 1.5s cubic-bezier(.16,.9,.3,1) both}}")
_at = lambda m: f"CALCULATE ( [{m}], Quarters[N] = __n )"  # a cleared slicer reads the last quarter, not the sum of nine
NOW = f"VAR __n = [Quarter number] VAR __tb = {_at('Traffic')} VAR __k = ROUND ( __tb / {PB}, 0 ) "
MORE = NOW + f"VAR __grow = {_at('Traffic growth')} VAR __lines = {_at('Lines growth')} VAR __per = {_at('Monthly GB per line')} "


def bundle(test, hue, wide, dim):
    d = each(f"FILTER ( Fibres, {test} )", S("Fibres[Course]"), "Fibres[Fibre]")
    return f"<path d='{d}' stroke='url(#{hue})' stroke-width='{wide}' stroke-opacity='{dim}'/>"


def tips(test, hue):
    return f"<g style='fill:{role(hue)}'>" + each(f"FILTER ( Fibres, {test} )", f"<g transform='{S('Fibres[Tip]')}'><use href='#tip' class='pop' style='{'animation-delay:' + N('0.9 + 0.012 * Fibres[Fibre]') + 's'}'/></g>", "Fibres[Fibre]") + "</g>"


_light = lambda name, hue: (f"<linearGradient id='{name}' gradientUnits='userSpaceOnUse' x1='0' y1='{FLOOR}' x2='0' y2='180'><stop offset='0' style='stop-color:{role('white')}'/><stop offset='.12' style='stop-color:{role(hue)};stop-opacity:.9'/>"
                            f"<stop offset='.45' style='stop-color:{role(hue)};stop-opacity:.45'/><stop offset='1' style='stop-color:{role(hue)};stop-opacity:.95'/></linearGradient>")
TIP = f"<g id='tip'><circle r='17' opacity='.13'/><circle r='10' opacity='.25'/><circle r='6'/><circle cx='-1' cy='-1' r='3' style='fill:{role('white')}'/></g>"
LAMP = svg(900, 660, f"""<defs>{_light("cold", "cyan")}{_light("warm", "amber")}{TIP}</defs><g transform='translate(0 -76)'><g class='sprout' fill='none' stroke-linecap='round'>{bundle(f"Fibres[Near] = 0 && Fibres[Fibre] <= {BASE}", "cold", 1.1, .6)}{bundle(f"Fibres[Fibre] > {BASE} && Fibres[Fibre] <= __k", "warm", 1.8, .95)}{bundle(f"Fibres[Near] = 1 && Fibres[Fibre] <= {BASE}", "cold", 1.7, .95)}</g>
{tips(f"Fibres[Fibre] <= {BASE}", "cyan")}{tips(f"Fibres[Fibre] > {BASE} && Fibres[Fibre] <= __k", "amber")}</g>""", NOW)


# The room: a dark floor that returns a little of the light, and the collar that holds the strands
def room():
    floor = f"<path d='M0 {FLOOR - 60}H{W}V{H}H0z' fill='url(#floor)'/><ellipse cx='{CX}' cy='{FLOOR + 6}' rx='440' ry='74' fill='url(#pool)'/>"
    rings = "".join(f"<ellipse cx='{CX}' cy='{FLOOR + 4}' rx='{r}' ry='{r * .17:.0f}' fill='none' style='stroke:{role('cyan')}' stroke-opacity='{o}'/>" for r, o in ((150, .16), (250, .1), (360, .06)))
    feed = f"M{W + 20} {FLOOR + 20}H{CX + 60}Q{CX} {FLOOR + 20} {CX} {FLOOR - 4}"
    collar = (f"<ellipse cx='{CX}' cy='{FLOOR + 8}' rx='62' ry='13' style='fill:{role('deep')}'/><path d='M{CX - 44} {FLOOR - 8}v13a44 9 0 0 0 88 0v-13z' fill='url(#metal)'/><ellipse cx='{CX}' cy='{FLOOR - 8}' rx='44' ry='9' style='fill:{role('edge')}'/>"
              f"<path d='M{CX - 26} {FLOOR - 34}v24a26 6 0 0 0 52 0v-24z' fill='url(#metal)'/><ellipse cx='{CX}' cy='{FLOOR - 34}' rx='26' ry='6' style='fill:{role('flame')}'/>")
    return (f"<rect width='{W}' height='{H}' style='fill:{role('deep')}'/><rect width='{W}' height='{H}' fill='url(#air)'/><ellipse cx='{CX}' cy='360' rx='560' ry='420' fill='url(#aura)'/>{floor}{rings}{strand(feed, 13, 'cyan', .5)}{pulses(feed, 4, '3 17', 5, 'cyan')}{collar}")


_metal = ("<linearGradient id='metal'>" + "".join(f"<stop offset='{o}' style='stop-color:{role(c)}'/>" for o, c in ((0, "deep"), (.18, "subtle"), (.3, "ice"), (.42, "edge"), (.8, "night"), (1, "edge"))) + "</linearGradient>")
ROOM = ground(1, room(), halo("aura", "cyan", .2) + halo("pool", "cyan", .42) + gradient("air", [(0, "night", 1), (.7, "deep", 1), (1, "deep", 1)]) + gradient("floor", [(0, "night", 0), (.18, "soil2", .9), (1, "deep", 1)]) + _metal,
              front=sources("المصدر: هيئة تنظيم الاتصالات، الربع الثاني 2026 ص 14، والتقرير السنوي 2025 ص 24. الحساب: الحركة ÷ 3 أشهر ÷ اشتراكات نهاية الربع. تنشر الهيئة 715 لآخر ربع، وحسابنا 723."))
_first = [r for r in FIBRES[1] if r[0] <= BASE]
SPARKS = svg(900, 660, "<g transform='translate(0 -76)'>" + "".join(pulses("".join(r[1] for r in _first[k::3]), 1.5, dash, s, "cyan", k).replace("pathLength='100'", "pathLength='1900'") for k, dash, s in ((0, "1.1 98.9", 1.6), (1, ".9 99.1", 2.2), (2, "1.2 98.8", 2.9))) + "</g>")

# Words and lists --------------------------------------------------------------
QX, QY, STEP = 1272, 372, 27
_line = "Subscriptions[Home lines] + Subscriptions[Business lines]"
_gb = f"DIVIDE ( Quarters[Petabytes] * 1000000 / 3, SUMX ( FILTER ( ALL ( Subscriptions ), Subscriptions[Period] = __i ), {_line} ) )"
_rows = (f"CONCATENATEX ( ALL ( Quarters ), VAR __i = Quarters[N] VAR __y = {QY} + {STEP} * ( __i - 1 ) VAR __w = 190 * Quarters[Petabytes] / 405 VAR __gb = {_gb} VAR __on = __i = __n RETURN "
         + system.text(f"<rect x='{N(f'{QX} - __w')}' y='{N('__y + 8')}' width='{N('__w')}' height='10' rx='5' class='grow' fill-opacity='{S('IF ( __on, "1", ".5" )')}' style='fill:{S('IF ( __on, "var(--amber)", "var(--glass)" )')};animation-delay:{N('0.05 * __i')}s'/>"
                       f"<g class='body{S('IF ( __on, " b", "" )')}'><text x='{QX - 232}' y='{N('__y + 17.5')}' text-anchor='end'>{T(whole('Quarters[Petabytes]'))}</text><text x='926' y='{N('__y + 17.5')}' text-anchor='end'>{T(whole('__gb'))}</text></g>") + ', "", Quarters[N], ASC )')
_twin = lambda y, name, share, hue: (words(872, y + 14, name, "body", "ink", True) + f"<rect x='{{0}}' y='{y}' width='560' height='20' rx='10' style='fill:{role('empty')}'/>".replace("{0}", "216")
         + f"<g class='grow' style='animation-delay:.5s'><rect x='{N(f'776 - MAX ( 4, 1350 * {share} )')}' y='{y}' width='{N(f'MAX ( 4, 1350 * {share} )')}' height='20' rx='10' style='fill:{role(hue)}'/><rect x='{N(f'780 - MAX ( 4, 1350 * {share} )')}' y='{y + 4}' width='{N(f'MAX ( 0, 1350 * {share} - 8 )')}' height='4' rx='2' fill-opacity='.6' style='fill:{role('white')}'/></g>"
         + words(204, y + 19, T(pct(share, "+0%;-0%;0%")), "num", hue))
_last = USE[-1]
_disc = lambda x, gb, hue: f"<circle cx='{x}' cy='756' r='{(gb / math.pi) ** .5 * 3.9 * 1.3:.1f}' style='fill:{role(hue)}' fill-opacity='.18'/><circle cx='{x}' cy='756' r='{(gb / math.pi) ** .5 * 3.9:.1f}' style='fill:{role(hue)}'/><circle cx='{x}' cy='756' r='{(gb / math.pi) ** .5 * 3.9 * .55:.1f}' style='fill:{role('white')}' fill-opacity='.55'/>"
_edge = next(r for r in FIBRES[1] if r[0] == 58 - 5)
SAY = stack(W, H, [
    f"<g class='up'>{words(RIGHT + 6, 206, T(whole('__tb')), 'hero', 'amber')}</g><g class='up' style='animation-delay:.12s'>{words(RIGHT - 246, 142, 'بيتابايت', 'head')}{words(RIGHT - 246, 184, T(f'"في " & {QUARTER}'), 'head')}</g>",
    f"<g class='up' style='animation-delay:.24s'>{words(RIGHT, 246, T(f'IF ( __n = 1, "هذا الربع هو نقطة المقارنة.", "الحركة زادت " & {pct("__grow")} & " منذ ⁦2024 Q2⁩، والاشتراكات " & {pct("__lines")} & "." )'), 'lead')}{words(RIGHT, 272, T(f'"نصيب الاشتراك الواحد " & {whole("__per")} & " جيجابايت شهرياً، رقم محسوب."'), 'lead', 'muted')}</g>",
    slab(900, 296, 500, 332) + words(RIGHT - 16, 322, "اختر الربع", "title") + words(QX, 356, "بيتابايت في الربع", "small", "muted") + words(926, 356, "جيجابايت شهرياً لكل اشتراك", "small", "muted", anchor="end") + words(926, 322, "الاستهلاك لكل اشتراك رقم محسوب", "small", "muted", anchor="end"), S(_rows),
    slab(900, 644, 500, 216) + words(RIGHT - 16, 670, "الثابت مقابل المتنقل", "title") + words(916, 670, "مساحة الدائرة بعدد الجيجابايت شهرياً", "small", "muted", anchor="end"),
    _disc(984, _last[1], "cyan") + _disc(1070, _last[2], "violet") + words(984, 842, f"الثابت {_last[1]}", "small", anchor="middle") + words(1070, 842, f"المتنقل {_last[2]}", "small", anchor="middle"),
    words(872, 756, f"النمو منذ {LTR('2024 Q2')}", "title") + words(M, 756, "مقياس واحد للطولين", "small", "muted", anchor="end") + _twin(778, "حركة البيانات", "__grow", "amber") + _twin(822, "الاشتراكات", "__lines", "cyan"),
    words(M, 108, f"كل خيط زجاج يحمل {PB} بيتابايت", "small", "muted", anchor="end"),
    when("__k > 58", f"<g class='fade' style='animation-delay:1.8s'>{pin(FIBRES[1][58 + 1], 880, 96, 244, T('\"أضيف منذ ⁦2024 Q2⁩\"'), T(whole('__tb - 290') + ' & " بيتابايت"'), 'amber')}</g>"),
], MORE, SLAB)

CARDS = {"Card room": ROOM, "Card lamp": LAMP, "Card sparks": SPARKS, "Card lamp words": SAY}
TABLES = {"Fibres": FIBRES}


def page(b, grid):
    col, m = lambda t, c: b.projection("Column", t, c), b.measure
    p = start(b, 1, grid)
    picture(b, p, "Card room", (0, 0, W, H), "غرفة مظلمة، وليفة تصل من اليمين إلى قاعدة المصباح", 0)
    picture(b, p, "Card lamp", (0, 76, 900, 660), "مصباح من خيوط الزجاج، خيط لكل خمسة بيتابايت، والخيوط المضافة بلون العنبر", 0)
    picture(b, p, "Card sparks", (0, 76, 900, 660), "ومضات تصعد في الخيوط", 0)
    picture(b, p, "Card lamp words", (0, 0, W, H), "حركة البيانات في الربع، ونموها مقارنة بنمو الاشتراكات", 0)
    tabs(b, p)
    column_of_choices(b, p, "quarter", (1284, QY, 104, STEP * 9), "Quarters", "Quarter", QUARTERS[-1], 9, 10, 2)
    Native(b, p).table("use", (1120, 684, 268, 172), [(m("Use multiple"), "الثابت ÷ المتنقل", 104), (m("Mobile use"), "المتنقل", 54), (m("Fixed use"), "الثابت", 52), (col("Use", "Use year"), "السنة", 50)], (col("Use", "Use year"), "Descending"), "متوسط الاستهلاك الشهري للثابت والمتنقل")
    dark_table(b, p, 1)
    return p
