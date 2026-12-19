"""Pages of the BNET fibre report, in Arabic and laid out from right to left. Light always travels from the right to the left.

The stage is dark, so fibre can glow. One fixed unit per page: a house is one household in a hundred, a strand is five petabytes, a core is one percent of subscribers, a port is one installation in a thousand.
Import after report.py has put this report's colours in place of the generator's.
"""
import system
from frame import picture, slicer
from native import Native
from system import I, N, RADIUS, S, T, TOKENS, after, box, each, line, role, svg, tone, when, words

from data import CX, CY, DAYS, INSTALLS, OPERATORS, PB, QUARTERS, R, STRANDS, TIERS

W, M, EDGE = 1440, 40, 594
RIGHT = W - M  # the right margin: Arabic text starts there
NAMES = ["المشتركون", "الاستخدام", "السرعات", "التركيب"]
ltr = lambda dax: f'"\u2066" & {dax} & "\u2069"'  # Unicode isolate: "5%" and "2026 Q2" keep their order inside an Arabic sentence
LTR = lambda text: f"\u2066{text}\u2069"
whole = lambda e: ltr(f'FORMAT ( {e}, "#,0", "en-US" )')
pct = lambda e, f="0%": ltr(f'FORMAT ( {e}, "{f}", "en-US" )')
quarter = ltr('SELECTEDVALUE ( Quarters[Quarter], "2026 Q2" )')

system.add_motion(".light{animation:flow 6s linear infinite}", endless=".light")


def style():
    """Right to left for every text: x is then the right edge. No letter spacing, it would break the joins between Arabic letters."""
    sheet = "svg{" + "".join(f"--{k}:{v};" for k, v in TOKENS["Light"].items()) + "}text{font-family:'Segoe UI',Selawik,Tahoma,'Noto Kufi Arabic',sans-serif;fill:var(--ink);direction:rtl}"
    sheet += "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in TOKENS["type"].items()) + ".b{font-weight:600}" + system.MOTION
    return f'"<style>{sheet}</style>"'


def color(tests, last):
    out = f'"{TOKENS["Light"][last]}"'
    for test, name in reversed(tests):
        out = f'IF ( {test}, "{TOKENS["Light"][name]}", {out} )'
    return out


COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "blue"),
          "Color change": color([("[Year change] < 0", "coral-strong")], "ink"),
          "Color quarter": color([(f'SELECTEDVALUE ( Quarters[Quarter] ) = "{QUARTERS[-1]}"', "blue")], "subtle"),
          "Color year": color([("SELECTEDVALUE ( Speeds[Year] ) = 2024", "blue")], "subtle"),
          "Color rate": color([('SELECTEDVALUE ( Rates[Rate] ) = "98.2%"', "blue")], "subtle")}


# Shared parts -----------------------------------------------------------------
def stage():
    """Dark ground and the trunk fibre along its edge. No filter changes it, so the light never restarts."""
    trunk = f"M{W} 575H0"
    return svg(W, 600, f"""<defs><linearGradient id='night' x1='1' y1='0' x2='.3' y2='1'><stop offset='0' style='stop-color:{role('land')}'/><stop offset='1' style='stop-color:{role('deep')}'/></linearGradient>
<radialGradient id='halo'><stop offset='0' style='stop-color:{role('coast')};stop-opacity:.38'/><stop offset='1' style='stop-color:{role('coast')};stop-opacity:0'/></radialGradient></defs>
<rect width='{W}' height='{EDGE}' fill='url(#night)'/><ellipse cx='{CX}' cy='320' rx='520' ry='270' fill='url(#halo)'/>
<g fill='none' stroke-linecap='round'><path d='{trunk}' style='stroke:{role('tray')}' stroke-width='9'/><path d='{trunk}' style='stroke:{role('coast')}' stroke-width='1.5'/>
<path class='light' d='{trunk}' pathLength='100' stroke-dasharray='5 20' style='stroke:{role('aqua')}' stroke-width='3'/><path class='light' d='{trunk}' pathLength='100' stroke-dasharray='1 19' style='stroke:{role('white')};animation-duration:11s' stroke-width='3'/></g>""")


def scene(body, variables="", defs="", until="حتى الربع الثاني من 2026"):
    chrome = words(RIGHT, 37, "بي نت وألياف البحرين", "lead", "white", True) + words(RIGHT, 56, "تقرير غير رسمي من أرقام منشورة", "small", "on-blue") + words(M, 45, until, "small", "on-blue", anchor="end")
    return svg(W, 600, f"<defs>{defs}</defs>{chrome}{body}", variables)


def title(one, two, three):
    """The computed answer in two lines, then one precision."""
    return (f"<g class='up'>{words(RIGHT, 142, T(one), 'head', 'white')}</g><g class='up' style='animation-delay:.12s'>{words(RIGHT, 190, T(two), 'head', 'lime')}</g>"
            f"<g class='up' style='animation-delay:.24s'>{words(RIGHT, 226, T(three), 'lead', 'on-blue')}</g>")


def tray(label, h, w=460):
    return words(RIGHT, 268, label, "small", "on-blue") + box(RIGHT - w, 278, w, h, "tray", "tile")


def figure(x, y, value, label):
    return f"<g class='up' style='animation-delay:.36s'>{words(x, y, value, 'num', 'white')}{words(x, y + 24, label, 'body', 'on-blue')}</g>"


def section(x, w, text, note=None):
    """x is the right edge."""
    return words(x, 24, text, "title", "blue") + box(x - 32, 34, 32, 3, "aqua", "mark") + (words(x - w, 24, note, "small", "muted", anchor="end") if note else "")


def sheet(right, left, source, split=(680, 640)):
    (a, note_a), (b, note_b) = right, left
    return svg(W, 290, section(RIGHT, split[0], a, note_a) + section(M + split[1], split[1], b, note_b) + line(M + split[1] + 20, 12, M + split[1] + 20, 256) + words(RIGHT, 278, source, "cap", "muted"))


# Subscribers: one hundred households -------------------------------------------
STREET, LEFT_END, TRUNK = 84, 46, 892
HUES = ["aqua", "sky", "lilac", "lime"]
_hx, _hy = "( 860 - 41 * Houses[Place] )", f"( 170 + {STREET} * Houses[Street] )"
_hue = S('IF ( Houses[House] <= __c1, "' + role(HUES[0]) + '", IF ( Houses[House] <= __c2, "' + role(HUES[1]) + '", IF ( Houses[House] <= __c3, "' + role(HUES[2]) + '", "' + role(HUES[3]) + '" ) ) )')
_streets = "".join(f"M{TRUNK} {174 + STREET * k}H{LEFT_END}" for k in range(5))
_legend = "".join(box(RIGHT - 12, y - 11, 12, 12, HUES[i], "bar") + words(RIGHT - 22, y, OPERATORS[i], "body", "white") + words(RIGHT - 130, y, T(whole(f"[{m}]")), "body", "white", True)
                  for i, (m, y) in enumerate(zip(("Homes Batelco", "Homes Zain", "Homes stc", "Homes others"), (438, 464, 490, 516))))
TOWN = scene(f"""<g fill='none' stroke-linecap='round'><path d='M{TRUNK} 575V174{_streets}' style='stroke:{role('coast')}' stroke-width='2'/><path class='light' d='M{TRUNK} 575V174' pathLength='100' stroke-dasharray='8 25.33' style='stroke:{role('white')}' stroke-width='3'/>
{"".join(f"<path class='light' d='M{TRUNK} {174 + STREET * k}H{LEFT_END}' pathLength='100' stroke-dasharray='3 47' style='stroke:{role('white')};animation-delay:-{k * 1.3:.1f}s' stroke-width='3'/>" for k in range(5))}</g>
{each("Houses", "<g transform='translate(" + N(_hx) + " " + N(_hy) + ")'>" + when("Houses[House] <= __c4", "<use href='#on' class='pop' style='fill:" + _hue + ";" + after("0.012 * Houses[House]") + "'/>", "<use href='#off'/>") + "</g>", "Houses[House]")}
{title('__c4 & " اشتراكاً منزلياً"', '"لكل 100 أسرة."', f'"بعد احتساب المنازل وحدها في الربع " & {quarter}')}{tray("اختر الربع", 106)}{_legend}
{figure(RIGHT - 250, 446, T(whole("[Homes]")), "اشتراكات المنازل")}{figure(RIGHT - 250, 516, T(whole("[Business]")), "اشتراكات الأعمال")}""",
             "VAR __b = [Homes Batelco] VAR __z = [Homes Zain] VAR __s = [Homes stc] VAR __c1 = ROUND ( 100 * __b / 244976, 0 ) VAR __c2 = ROUND ( 100 * ( __b + __z ) / 244976, 0 ) VAR __c3 = ROUND ( 100 * ( __b + __z + __s ) / 244976, 0 ) VAR __c4 = ROUND ( [Homes per 100], 0 ) ",
             f"<g id='on'><path d='M-14 0V-20L0 -33L14 -20V0Z'/><path d='M-4 0V-12H4V0Z' style='fill:{role('deep')}'/></g><path id='off' d='M-13 -1V-19.5L0 -31.5L13 -19.5V-1Z' style='fill:none;stroke:{role('coast')}' stroke-width='1.3'/>")
TOWN_SHEET = sheet(("حصة كل مشغّل", "كل الاشتراكات، المنازل والأعمال"), ("صافي الاشتراكات الجديدة في كل ربع", None),
                   "المصدر: هيئة تنظيم الاتصالات، مؤشرات الربع الثاني 2025 و2026. المقام 244,976 أسرة لكل الأرباع. الهيئة تنشر ⁦76%⁩ لأنها تضيف الأعمال. أرقام المشغلين الآخرين ثابتة منذ نهاية 2024. مجموع الصفوف في ⁦2025 Q2⁩ يزيد 189 على الإجمالي المنشور.")

# Use: a head of light -----------------------------------------------------------
_seen = "FILTER ( Strands, Strands[Strand] <= __k )"
_ring = R * (290 / PB / STRANDS) ** .5
BLOOM = scene(f"""<path id='all' d='{each(_seen, S("Strands[Route]"), "Strands[Strand]")}' class='fade' style='fill:none;stroke:{role('aqua')}' stroke-width='.8' opacity='.5'/><path class='light' d='{each(_seen, S("Strands[Route]"), "Strands[Strand]")}' pathLength='1000' stroke-dasharray='1.2 48.8' style='fill:none;stroke:{role('white')};animation-duration:1.6s' stroke-width='1.8' stroke-linecap='round' opacity='.85'/>
{each(_seen, "<circle class='pop' cx='" + N("Strands[Tip x]") + "' cy='" + N("Strands[Tip y]") + "' r='7' style='fill:" + tone("Strands[Strand] > 58", "lime", "aqua") + ";" + after("0.2 + 0.01 * Strands[Strand]") + "'/>", "Strands[Strand]")}
<circle cx='{CX}' cy='{CY}' r='{_ring + 9:.0f}' style='fill:none;stroke:{role('white')}' stroke-dasharray='3 5' opacity='.7'/>{words(CX - 232, 132, f"الخط المنقّط: {LTR('2024 Q2')}", "small", "on-blue", anchor="middle")}
<g class='fade' style='animation-delay:.8s'>{words(CX + 250, 540, f"كل خيط ضوء يمثل {PB} بيتابايت", "small", "on-blue")}</g>
{title(f'{whole("[Traffic]")} & " بيتابايت"', f'"عبرت الألياف في " & {quarter} & "."', f'IF ( [Quarter number] = 1, "هذا الربع هو نقطة المقارنة.", "الحركة أعلى بنسبة " & {pct("[Traffic growth]")} & " من ⁦" & "2024 Q2" & "⁩، والاشتراكات بنسبة " & {pct("[Lines growth]")} & "." )')}{tray("اختر الربع", 106)}
{figure(RIGHT, 446, I("[Monthly GB per line]"), "جيجابايت شهرياً لكل اشتراك، رقم محسوب")}{figure(RIGHT, 518, I("[Lines]"), "اشتراك ألياف")}""", f"VAR __k = ROUND ( [Traffic] / {PB}, 0 ) ")
BLOOM_SHEET = sheet(("استهلاك الاشتراك الواحد في الشهر", "جيجابايت، رقم محسوب"), ("الثابت مقابل المتنقل", "جيجابايت شهرياً، منشور"),
                    "المصدر: هيئة تنظيم الاتصالات، الربع الثاني 2026 ص 14، والتقرير السنوي 2025 ص 24. الحساب: الحركة ÷ 3 أشهر ÷ اشتراكات نهاية الربع. تنشر الهيئة 715 لآخر ربع، وحسابنا 723.")

# Speeds: one hundred cores ------------------------------------------------------
TIER_HUES, PACE = ["lime", "lilac", "sky", "aqua", "subtle"], [1.2, 2, 3.2, 5, 14]
_v = "".join(f"VAR __p{i} = SUMX ( FILTER ( Speeds, Speeds[Rank] = {i} ), Speeds[Percent] ) " for i in range(1, 6)) + "VAR __t0 = 0 " + "".join(f"VAR __t{i} = __t{i - 1} + __p{i} " for i in range(1, 6))


def band(i):
    """Cores of one speed tier: the cable on the right opens to the left. The light runs faster in the faster tiers."""
    y = f"( {96 + 24 * (i - 1)} + 3.5 * Cores[Core] )"
    d = each(f"FILTER ( Cores, Cores[Core] > __t{i - 1} && Cores[Core] <= __t{i} )", f"M900 {N('300 + 0.5 * Cores[Core]')}C740 {N('300 + 0.5 * Cores[Core]')} 760 {N(y)} 600 {N(y)}H252", "Cores[Core]")
    mid = f"{96 + 24 * (i - 1)} + 3.5 * ( __t{i - 1} + __t{i} + 1 ) / 2 + 4"
    show = f"<path class='fade' d='{d}' style='stroke:{role(TIER_HUES[i - 1])}' stroke-width='{2 if i < 5 else 1.4}' opacity='.62'/><path class='light' d='{d}' pathLength='{S(f'100 * __p{i}')}' stroke-dasharray='5 45' style='stroke:{role('white')};animation-duration:{PACE[i - 1]}s' stroke-width='2'/>"
    return f"<g fill='none'>{when(f'__p{i} > 0', show)}</g>", words(M, N(mid), TIERS[i - 1].removeprefix("من ").replace(" إلى أقل من ", " – "), "small", "on-blue", anchor="end") + words(242, N(mid), T(f'__p{i} & "%"'), "lead" if i > 3 else "body", "white", True)


_bands = [band(i) for i in range(1, 6)]
CABLE = scene(f"""{"".join(b[0] for b in _bands)}{"".join(b[1] for b in _bands)}<path d='M900 325H930Q960 325 960 355V575' style='fill:none;stroke:{role('tray')}' stroke-width='54'/><path d='M900 298V352' style='stroke:{role('coast')}' stroke-width='5' stroke-linecap='round'/>
{title(f'{pct("[Fast share]")} & " من المشتركين"', '"على 100 ميجابت أو أكثر."', 'IF ( __y = 2018, "هذه بداية السلسلة المنشورة.", "كانت النسبة ⁦3%⁩ في 2018." )')}{tray("اختر السنة", 44, 400)}
{figure(RIGHT, 392, T('( __p1 + __p2 ) & "%"'), "على 500 ميجابت أو أكثر")}{words(RIGHT, 466, f"كل ليفة تمثل {LTR('1%')} من المشتركين.", "body", "on-blue")}{words(RIGHT, 490, "تتحرك الومضات أسرع في الفئات الأعلى،", "body", "on-blue")}{words(RIGHT, 514, "للتوضيح وليس بمقياس رسم.", "body", "on-blue")}""", "VAR __y = SELECTEDVALUE ( Speeds[Year], 2024 ) " + _v, until="حتى نهاية 2024")
CABLE_SHEET = sheet(("فئات السرعة", "حصة المشتركين"), ("المشتركون على 100 ميجابت أو أكثر", "حسب السنة"),
                    "المصدر: هيئة تنظيم الاتصالات، التقرير السنوي، ديسمبر 2025، ص 22. نسب مدوّرة من المصدر، فقد يبلغ مجموعها ⁦99%⁩.")

# Installation: one thousand ports -----------------------------------------------
PX, PY, STEP, COLS, ROWS = 60, 136, 16, 50, 20  # 50 x 20 = 1,000 ports
_port = lambda name, c: f"<pattern id='{name}' width='{STEP}' height='{STEP}' patternUnits='userSpaceOnUse'><rect x='1.5' y='1.5' width='13' height='13' rx='3' style='fill:{role('tray')}'/><rect x='4.5' y='4.5' width='7' height='7' rx='2' style='fill:{role(c)}'/></pattern>"
_miss = "FILTER ( Houses, Houses[House] <= __m )"
_mx, _my = f"( {PX + STEP / 2} + {STEP} * INT ( ( Houses[House] - 1 ) / {ROWS} ) )", f"( {PY + STEP * (ROWS - .5)} - {STEP} * MOD ( Houses[House] - 1, {ROWS} ) )"
PANEL = scene(f"""<g transform='translate({PX} {PY})'><rect x='-14' y='-14' width='{COLS * STEP + 28}' height='{ROWS * STEP + 28}' rx='10' style='fill:{role('deep')};stroke:{role('coast')}' stroke-opacity='.6'/>
<rect class='fade' width='{COLS * STEP}' height='{ROWS * STEP}' fill='url(#ok)'/></g>{each(_miss, "<g transform='translate(" + N(_mx) + " " + N(_my) + ")'><g class='pop' style='" + after("0.5 + 0.02 * Houses[House]") + "'><rect x='-6.5' y='-6.5' width='13' height='13' rx='3' style='fill:" + role("coral") + "'/></g></g>")}
<path d='M{PX + 814} 316H892Q916 316 916 340V575' style='fill:none;stroke:{role('coast')}' stroke-width='2'/><path class='light' d='M916 575V340Q916 316 892 316H{PX + 814}' pathLength='100' stroke-dasharray='6 27.33' style='fill:none;stroke:{role('white')};animation-duration:3s' stroke-width='3'/>
{words(PX + 814, 512, "كل منفذ يمثل عملية تركيب واحدة من كل ألف", "small", "on-blue")}{box(PX + 378, 502, 12, 12, "aqua", "bar")}{words(PX + 370, 512, "اكتمل من أول زيارة", "small", "on-blue")}{box(PX + 190, 502, 12, 12, "coral", "bar")}{words(PX + 182, 512, "احتاج إلى زيارة أخرى", "small", "on-blue")}
{title('"الزيارات الإضافية: نحو " & ' + whole("[Extra visits]"), f'"عند نجاح " & {pct("[First visit rate]", "0.0%")} & " من أول زيارة."', 'IF ( [First visit rate] = 0.982, "هذه هي النسبة التي أعلنتها بي نت.", "افتراض للمقارنة. النسبة المعلنة ⁦98.2%⁩." )')}{tray("نسبة النجاح من أول زيارة", 44, 400)}
{figure(RIGHT, 396, f"{INSTALLS:,}", "عملية تركيب، من يناير إلى أكتوبر")}{figure(RIGHT, 466, "96%", "من الطلبات اكتملت في اليوم نفسه")}{words(RIGHT, 530, "الأرقام المعلنة من بيان بي نت، وسنتها غير مؤكدة.", "small", "on-blue")}""",
              "VAR __m = ROUND ( 1000 * ( 1 - [First visit rate] ), 0 ) ", _port("ok", "aqua"), "من يناير إلى أكتوبر")
PANEL_SHEET = svg(W, 290, section(RIGHT, 680, "الزيارات الإضافية حسب نسبة النجاح", "تقدير للفترة نفسها") + section(M + 600, 600, "ما الذي يعنيه ذلك") + line(M + 620, 12, M + 620, 256)
                  + "".join(words(M + 600, y, a, "num", "blue") + words(M + 420, y - 12, b, "body", "ink", True) + words(M + 420, y + 8, c, "small", "muted") for y, a, b, c in (
                      (92, f"{INSTALLS / DAYS:.0f}", "عملية تركيب في اليوم في المتوسط", f"{INSTALLS:,} ÷ {DAYS} أيام"), (154, "98%", "هدف الشركة للنجاح من أول زيارة", "النسبة المعلنة تتجاوزه بمقدار 0.2 نقطة"), (216, f"{INSTALLS / 100:.0f}", "زيارة تقريباً مقابل كل نقطة مئوية", "الافتراض: زيارة إضافية واحدة لكل حالة")))
                  + words(RIGHT, 278, "المصدر: بيان بي نت كما ورد في مقتطفات البحث. لم نقرأ النص الكامل، فيجب التحقق منه قبل النشر. الزيارات الإضافية رقم محسوب: العمليات × (1 − نسبة النجاح).", "cap", "muted"))

CARDS = {"Card stage": stage(), "Card homes": TOWN, "Card homes titles": TOWN_SHEET, "Card traffic": BLOOM, "Card traffic titles": BLOOM_SHEET, "Card speeds": CABLE, "Card speeds titles": CABLE_SHEET, "Card installs": PANEL, "Card installs titles": PANEL_SHEET}


# Pages ------------------------------------------------------------------------
def start(b, name, grid, card, alt):
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = TOKENS["Light"]["surface"]
    picture(b, p, "Card stage", (0, 0, W, 600), "خلفية الصفحة", 0)
    picture(b, p, card, (0, 0, W, 600), alt, 0)
    picture(b, p, card + " titles", (0, 600, W, 290), "عناوين الجدول والرسم والمصادر", 0)
    Native(b, p).tabs((480, 24, 480, 36), len(NAMES))
    return p, Native(b, p)


def open_table(b, p):
    """Plain header, thin rules, and data bars that grow from the right."""
    o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("muted"), backColor=n.fixed("surface"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("line"), gridHorizontalWeight=b.lit("1D"))
    for part in o["columnFormatting"]:
        if "dataBars" in part["properties"]:
            part["properties"]["dataBars"]["reverseDirection"] = b.lit("true")


def quiet(p):
    """The slicer is the only driver. A click on a table row or a bar must not filter the pictures: their sentences are written for one quarter, year or rate."""
    kinds = {v["name"]: v["visual"]["visualType"] for v in p.visuals}
    p.interactions += [(a, z) for a, k in kinds.items() if k in ("tableEx", "columnChart") for z, to in kinds.items() if z != a and to != "pageNavigator"]


def pages(b, grid, guids):
    """Table columns are listed from left to right, so the name comes last and stands on the right."""
    col, m, r, out = lambda t, c: b.projection("Column", t, c), b.measure, RADIUS["control"], []
    big, small = (M + 660, 644, 700, 216), (M, 644, 640, 216)

    p, n = start(b, NAMES[0], grid, "Card homes", "مئة منزل: عدد الاشتراكات المنزلية لكل مئة أسرة حسب المشغل")
    q = slicer(b, p, "quarter", (RIGHT - 455, 283, 450, 96), "Quarters", "Quarter", QUARTERS[-1], count=3, rows=3, size=10, radius=r)
    n.table("operators", big, [(m("Year change"), "التغير خلال سنة", 110, {"color": "Color change"}), (m("Share bar"), " ", 150, {"bar": "blue"}), (m("Share"), "الحصة", 70), (m("Business"), "الأعمال", 80), (m("Homes"), "المنازل", 80), (col("Subscriptions", "Operator"), "المشغّل", 130)],
            (m("Homes"), "Descending"), "اشتراكات كل مشغل وحصته")
    open_table(b, p)
    p.interactions.append((q, n.chart("additions", small, "columnChart", col("Quarters", "Quarter"), m("Net additions"), "Color quarter", "صافي الاشتراكات الجديدة في كل ربع", axis="Categorical")))
    out.append(p)

    p, n = start(b, NAMES[1], grid, "Card traffic", "حركة البيانات عبر الألياف، خيط ضوء لكل خمسة بيتابايت")
    q = slicer(b, p, "quarter", (RIGHT - 455, 283, 450, 96), "Quarters", "Quarter", QUARTERS[-1], count=3, rows=3, size=10, radius=r)
    p.interactions.append((q, n.chart("perline", big, "columnChart", col("Quarters", "Quarter"), m("Monthly GB per line"), "Color quarter", "الاستهلاك الشهري لكل اشتراك", axis="Categorical")))
    n.table("use", small, [(m("Use multiple"), "الثابت ÷ المتنقل", 110), (m("Mobile use"), "المتنقل", 80), (m("Fixed bar"), " ", 160, {"bar": "blue"}), (m("Fixed use"), "الثابت", 80), (col("Use", "Use year"), "السنة", 70)], (col("Use", "Use year"), "Descending"), "متوسط الاستهلاك الشهري للثابت والمتنقل")
    open_table(b, p)
    out.append(p)

    p, n = start(b, NAMES[2], grid, "Card speeds", "مئة ليفة: توزيع المشتركين على فئات السرعة")
    q = slicer(b, p, "year", (RIGHT - 395, 283, 390, 34), "Speeds", "Year", 2024, count=7, size=10, radius=r)
    n.table("tiers", big, [(m("Speed share 2018"), "في 2018", 80), (m("Speed bar"), " ", 170, {"bar": "blue"}), (m("Speed share"), "الحصة", 70), (col("Speeds", "Tier"), "فئة السرعة", 240), (col("Speeds", "Rank"), "#", 36)], (col("Speeds", "Rank"), "Ascending"), "حصة كل فئة سرعة")
    open_table(b, p)
    p.interactions.append((q, n.chart("fast", small, "columnChart", col("Speeds", "Year"), m("Fast share"), "Color year", "نسبة المشتركين على 100 ميجابت أو أكثر", span=(0, 1), axis="Categorical")))
    out.append(p)

    p, n = start(b, NAMES[3], grid, "Card installs", "ألف منفذ: عمليات التركيب التي اكتملت من أول زيارة")
    q = slicer(b, p, "rate", (RIGHT - 395, 283, 390, 34), "Rates", "Rate", "98.2%", count=5, size=10, radius=r)
    p.interactions.append((q, n.chart("visits", big, "columnChart", col("Rates", "Rate"), m("Extra visits"), "Color rate", "الزيارات الإضافية حسب نسبة النجاح", axis="Categorical")))
    out.append(p)
    for p in out:
        quiet(p)
    return out
