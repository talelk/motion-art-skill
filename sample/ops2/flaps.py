"""The hand of the report: a split-flap board hung in a station hall.

One module is two half-flaps on a hinge. A blank module is already on the wall, so it costs nothing. The letters are drawn here, as strokes on a grid of 8 by 14, so the board looks the same on every machine.
A module holds the upper half of the new letter, a blank leaf that falls in front of it, and the lower half of the new letter that opens under the hinge.
Before that, the whole row rolls. Power BI does not know the reader's last choice, so a choice always starts from the figure of the whole month.
Yellow is late, or the reader's choice. Red is a limit: its mark, and what goes past it. Nothing else has a colour.
"""
from system import S, role, text, words

W, H = 1440, 900
NAMES = ["Month", "Days", "Cost"]
PITCH, WIDE, TALL = 22, 20, 32  # one module, in its own units
GLYPHS = {
    "A": "M-.4 15L3.6 0H4.4L8.4 15M1.2 10.4H6.8", "B": "M1 6.8H4.4a3.5 3.5 0 010 7.2H0V0H4a3.4 3.4 0 010 6.8H1", "C": "M8 4.3V4a4 4 0 00-8 0V10a4 4 0 008 0V9.7", "D": "M0 0H3.6a4.4 4.4 0 014.4 4.4V9.6a4.4 4.4 0 01-4.4 4.4H0z",
    "E": "M8 0H0V14H8M0 6.8H7", "F": "M8 0H0V15M0 6.8H7", "G": "M8 4a4 4 0 00-8 0V10a4 4 0 008 0V7.4H4.4", "H": "M0-1V15M8-1V15M0 6.8H8", "I": "M4-1V15", "K": "M0-1V15M8.4-1L0 8.6M3 5.6L8.8 15", "L": "M0-1V14H8",
    "M": "M0 15V0H.3L4 8.5 7.7 0H8V15", "N": "M0 15V0H.3L7.7 14H8V-1", "O": "M0 4a4 4 0 018 0V10a4 4 0 01-8 0z", "P": "M0 15V0H4a3.9 3.9 0 010 7.8H0", "R": "M0 15V0H4a3.8 3.8 0 010 7.6H0M4.2 7.6L8.4 15",
    "S": "M8 3.8C8-1.3 0-1.3 0 3.6 0 8.2 8 5.8 8 10.4 8 15.3 0 15.3 0 10.2", "T": "M-.6 0H8.6M4 0V15", "U": "M0-1V10a4 4 0 008 0V-1", "V": "M-.4-1L3.6 14H4.4L8.4-1", "W": "M-1-1L1.6 14H1.9L4 4 6.1 14H6.4L9-1", "Y": "M-.4-1L4 8V15M8.4-1L4 8",
    "0": "M0 4a4 4 0 018 0V10a4 4 0 01-8 0z", "1": "M.8 3.3L4.4.4H5V15", "2": "M.2 4.2a3.8 4.2 0 017.6-.2C7.8 7 5.2 8.8.6 14H8.4", "3": "M.3 3.2C.8-1.2 7.6-1.1 7.6 3.3S5 6.7 2.8 6.7C5.4 6.7 8 7.2 8 10.4S.4 15.4 0 10.6",
    "4": "M5.4-1L.2 10.8H8.8M6.2 6.6V15", "5": "M7.6 0H1.2L.8 6.6C3.2 4.4 8 5 8 9.6S.7 15.3 0 10.8", "6": "M6-1L.8 7.8M0 10a4 4 0 108 0a4 4 0 10-8 0", "7": "M0 0H7.8L2.8 15", "8": "M4 6.6a3.5 3.3 0 110-6.6 3.5 3.3 0 010 6.6a4 3.7 0 110 7.4 4 3.7 0 010-7.4", "9": "M2 15L7.2 6.2M0 4a4 4 0 108 0a4 4 0 10-8 0",
    "_": ""}
DIGITS = "_0123456789"
LEAF = .13  # seconds for one fall


def glyph(c, size=1.15):
    """One letter by itself, centred on a module."""
    return f"<path id='g{c}' d='{GLYPHS[c]}' transform='translate({WIDE / 2 - 4 * size:g} {TALL / 2 - 7 * size:g}) scale({size})' stroke='currentColor' stroke-width='2.1' fill='none'/>"


def defs(chars, roll=""):
    """The halves of every letter a picture needs. roll is two strings of letters that the rows turn through, as (x, letters) groups."""
    half = "".join((glyph(c) if c != "_" else "<g id='g_'/>") + f"<g id='T{c}' class='t'><use href='#P'/><use href='#g{c}'/></g><g id='B{c}' class='v'><use href='#Q'/><use href='#g{c}'/></g>" for c in dict.fromkeys(chars + "_"))
    return (f"<defs><linearGradient id='u' x2='0' y2='1'><stop style='stop-color:{role('flap-hi')}'/><stop offset='1' style='stop-color:{role('flap')}'/></linearGradient>"
            f"<linearGradient id='w' x2='0' y2='1'><stop style='stop-color:{role('flap-low')}'/><stop offset='.45' style='stop-color:{role('flap')}'/><stop offset='1' style='stop-color:{role('flap-low')}'/></linearGradient>"
            "<clipPath id='t'><path d='M0 0H20V15.7H0z'/></clipPath><clipPath id='v'><path d='M0 16.3H20V32H0z'/></clipPath>"
            "<g id='P'><path d='M2 0H18L20 2V15.7H0V2z' fill='url(#u)'/><path d='M2 .4H18' stroke='#fff' stroke-opacity='.22' stroke-width='.8'/></g>"
            "<g id='Q'><path d='M0 16.3H20V30L18 32H2L0 30z' fill='url(#w)'/><path d='M0 14.2H1.2V17.8H0zM18.8 14.2H20V17.8H18.8z' fill='#000'/></g>" + half + roll + "</defs>")


def strip(id, xs, letters):
    """A full row of letters, for the moment when everything turns."""
    return f"<g id='{id}'>" + "".join(f"<g transform='translate({x:g} 0)'><use href='#T{c}'/><use href='#B{c}'/></g>" for x, c in zip(xs, letters)) + "</g>"


def columns(*groups, gap=12):
    """Left edges of the modules, for groups of n modules with a gap between groups. A float n.5 leaves room for a decimal point before the last module."""
    xs, x, starts = [], 0, []
    for n, point in groups:
        starts.append(x)
        for i in range(n):
            if point and i == n - 1:
                x += 5
            xs.append(x)
            x += PITCH
        x += gap - (PITCH - WIDE)
    return xs, starts, x - gap


def column_css(xs, step=.035):
    """One class per column: its place and the moment it settles. --r is the start of the row."""
    return "<style>" + "".join(f".c{i}{{transform:translate({x:g}px);--d:calc(var(--r) + {.28 + step * i:.3g}s)}}" for i, x in enumerate(xs, 1)) + "</style>"


def row(path, n, first=1, before=None, turns=None, roll="R", odd="1 = 0"):
    """Modules first to first + n - 1 of a row. path is a DAX text such as "1|8|0". before is the path of the figures shown first. turns is a DAX test: where it fails the row stands still. roll names the strips the row turns through, odd is a DAX test of the rows that take them in the other order."""
    letter = lambda p: S(f"PATHITEM ( {p}, [Value] )")
    plain = lambda p: f"<g class='c{S('[Value]')}'><use href='#T{letter(p)}'/><use href='#B{letter(p)}'/></g>"
    cell = f"<g class='m c{S('[Value]')}'><use href='#T{letter(path)}'/><use href='#P' class='l'/><use href='#B{letter(path)}' class='b'/></g>"
    series = f"GENERATESERIES ( {first}, {first + n - 1}, 1 )"
    loop = lambda t, p=path: f'CONCATENATEX ( {series}, IF ( PATHITEM ( {p}, [Value] ) = "_", "", {text(t)} ), "", [Value], ASC )'
    start = f"<g class='y'><use href='#{roll}{S(f'IF ( {odd}, {chr(34)}1{chr(34)}, {chr(34)}2{chr(34)} )')}'/><use href='#{roll}{S(f'IF ( {odd}, {chr(34)}2{chr(34)}, {chr(34)}1{chr(34)} )')}' class='i'/></g>" if roll else ""
    moving = text(start + (f"<g class='o'>{S(loop(plain(before), before))}</g>" if before else "") + S(loop(cell)))
    return S(f"IF ( {turns}, {moving}, {loop(plain(path))} )" if turns else moving)


def digits(value, n, always=1):
    """DAX path of a whole number on n modules. Leading modules stay blank, except the last `always`."""
    one = lambda k: f'MOD ( INT ( {value} / {10 ** k} ), 10 )'
    return ' & "|" & '.join(one(k) if k < always else f'IF ( {value} >= {10 ** k}, "" & {one(k)}, "_" )' for k in reversed(range(n)))


def spell(word, n):
    """The same for a fixed word, centred to the left."""
    return "|".join(word.upper().replace(" ", "_").ljust(n, "_"))


CSS = (".t{clip-path:url(#t)}.v{clip-path:url(#v)}.lab{font-size:11px;font-weight:600;letter-spacing:.06em}.pit{letter-spacing:.02em}"
       ".l{opacity:0;transform-origin:0 16px;animation:l .13s var(--d) linear backwards}.b{transform-origin:0 16px;animation:b .15s calc(var(--d) + .12s) cubic-bezier(.3,0,.6,1.4) both}.m{animation:m .01s var(--d) backwards}"
       ".o{opacity:0;animation:o .01s var(--r) backwards}.y{opacity:0;animation:y 1.25s var(--r)}.i{animation:i .14s var(--r) linear 9 backwards}")
MOTION = ("@keyframes l{from{opacity:1}to{opacity:1;transform:scaleY(0)}}@keyframes b{from{transform:scaleY(0)}}@keyframes m{from,to{opacity:0}}@keyframes o{from,to{opacity:1}}@keyframes y{from,to{opacity:1}}"
          "@keyframes i{0%{opacity:1;transform:none}49%{opacity:1}50%,to{opacity:0}}@keyframes q{from{transform:scaleY(0)}}@keyframes sweep{from{transform:rotate(0)}}@keyframes lamp{0%,45%{opacity:1}55%,to{opacity:.12}}"
          ".q{transform-box:fill-box;transform-origin:50% 50%;animation:q .22s var(--d) cubic-bezier(.3,0,.5,1.3) both}.sweep{animation:sweep 1.6s .3s cubic-bezier(.3,.9,.3,1.04) both}.lamp{animation:lamp 1.2s steps(1) infinite}.late{animation-delay:.6s}"
          "@keyframes up{from{transform:translateY(10px);opacity:0}}.up{animation:up .6s cubic-bezier(.2,.9,.25,1) both}@keyframes wide{from{transform:scaleX(0)}}.wide{transform-box:fill-box;animation:wide .9s .6s cubic-bezier(.2,.9,.25,1) both}@keyframes fade{from{opacity:0}}.fade{animation:fade .6s both}")


def lab(x, y, s, color="muted", anchor=None):
    return words(x, y, s, "lab", color, anchor=anchor)
