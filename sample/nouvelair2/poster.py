"""The travel poster that every page stands on: flat bands of sky, sun or moon, sea, coast, clouds, header and cards."""
import system
from jet import logo
from system import N, RADIUS, T, box, role, svg, words

W, H, M = 1440, 900, 40
PAGES = ["The month", "Routes", "One day", "The cabin"]
TABS, THEME_AT = (440, 16, 560, 44), (1244, 16, 156, 44)
GOOD, WATCH = .88, .80  # on-time rates of the first report

system.add_motion(
    "@keyframes arrive{from{transform:translate(1500px,84px)}}.arrive{animation:arrive 1.9s cubic-bezier(.16,.8,.24,1) both}"
    "@keyframes sway{to{transform:translateX(var(--go,22px))}}.sway{animation:sway 9s ease-in-out infinite alternate}"
    "@keyframes glint{50%{transform:translateX(26px);opacity:.25}}.glint{animation:glint 6s ease-in-out infinite}"
    "@keyframes breathe{50%{transform:scale(1.05)}}.breathe{transform-box:fill-box;transform-origin:50% 50%;animation:breathe 8s ease-in-out infinite}"
    "@keyframes from{from{transform:translate(var(--x,0),var(--y,0));opacity:0}}.from{animation:from .8s cubic-bezier(.2,.85,.25,1) both}"
    "@keyframes blind{from{transform:scaleY(0)}}.blind{transform-box:fill-box;transform-origin:50% 0;animation:blind .7s cubic-bezier(.3,.9,.3,1) both}"
    "@keyframes open{from{opacity:0}}.open{animation:open .25s both}")
CSS = ".huge{letter-spacing:-.055em;font-variant-numeric:tabular-nums}.head{letter-spacing:-.025em}.cap.b{letter-spacing:.01em}.e{text-anchor:end}.m{text-anchor:middle}"

pct = lambda e: f'FORMAT ( {e}, "0%", "en-US" )'
num = lambda e: f'FORMAT ( {e}, "#,0", "en-US" )'
# The rate is rounded first, so a printed 88 always has the colour of 88.
status = lambda rate, good, watch, late: f'IF ( ROUND ( {rate}, 2 ) >= {GOOD}, "{role(good)}", IF ( ROUND ( {rate}, 2 ) >= {WATCH}, "{role(watch)}", "{role(late)}" ) )'

CLOUD = "<path d='M-58 0A19 19 0 0 1 -55-38A33 33 0 0 1 8-50A25 25 0 0 1 48-32A16.500 16.500 0 0 1 50 0Z'/>".replace(".500", ".5")
CLOUD_SHADE = "<path d='M-76-14A19 19 0 0 0 -58 0H50A16.5 16.5 0 0 0 66-14C50-6 30-16 8-12S-40-4 -76-14Z'/>"


def cloud(id="cl", light="cloud", shade="cloud-2"):
    """A flat cloud on a level base, in two tones."""
    own = lambda c: c if "{{" in c else role(c)
    return f"<g id='{id}'><g style='fill:{own(light)}'>{CLOUD}</g><g style='fill:{own(shade)}'>{CLOUD_SHADE}</g></g>"


def bands(levels, high):
    """Broad flat shapes of sky. Each edge is a long wave, like the one of the logo."""
    out = f"<rect width='{W}' height='{high}' style='fill:{role('air-1')}'/>"
    for i, (y, name) in enumerate(levels):
        lift = 26 if i % 2 else -26
        out += f"<path d='M0 {y}Q360 {y - lift} 720 {y}T1440 {y}V{high}H0Z' style='fill:{role(name)}'/>"
    return out


def sun(x, y, r):
    """The sun of the logo. In the night theme its colour turns it into the moon."""
    rings = "".join(f"<circle cx='{x}' cy='{y}' r='{r + k}' style='fill:{role('halo')}' opacity='{o}'/>" for k, o in ((112, .13), (72, .16), (34, .22)))
    return f"<g class='breathe'>{rings}</g><circle class='pop' cx='{x}' cy='{y}' r='{r}' style='fill:{role('sun')}'/>"


def sea(y, high, glints=()):
    """Water with short strokes of light. They are the quiet sign of life of the poster."""
    out = f"<rect y='{y}' width='{W}' height='{high - y}' style='fill:{role('sea')}'/><path d='M0 {y + 34}Q360 {y + 22} 720 {y + 34}T1440 {y + 34}V{high}H0Z' style='fill:{role('sea-2')}' opacity='.6'/><rect y='{y}' width='{W}' height='3' style='fill:{role('foam')}' opacity='.7'/>"
    return out + "".join(f"<rect class='glint' x='{gx}' y='{gy}' width='{gw}' height='3' rx='1.5' style='fill:{role('foam')};animation-delay:-{i * 1.1:.1f}s' opacity='.7'/>" for i, (gx, gy, gw) in enumerate(glints))


def house(x, y, w, h, kind="flat", door=True):
    """A white house with its shaded side on the right and blue woodwork."""
    side = round(w * .3, 1)
    roof = f"<path d='M{x + 2} {y - h}a{(w - side) / 2 - 2:.1f} {(w - side) / 2 - 2:.1f} 0 0 1 {w - side - 4:.1f} 0z' style='fill:{role('wall')}'/>" if kind == "dome" else f"<path d='M{x} {y - h}v-3h{w - side}v3z' style='fill:{role('wall')}'/>"
    wood = f"<path d='M{x + 4} {y}v-9a3.500 3.500 0 0 1 7 0v9zM{x + w - side - 8:.1f} {y - h + 6}h4v6h-4z' style='fill:{role('door')}'/>".replace(".500", ".5") if door else f"<path d='M{x + (w - side) / 2 - 2:.1f} {y - h + 6}h4v6h-4z' style='fill:{role('door')}'/>"
    return f"{roof}<rect x='{x}' y='{y - h}' width='{w - side}' height='{h}' style='fill:{role('wall')}'/><rect x='{x + w - side}' y='{y - h}' width='{side}' height='{h}' style='fill:{role('wall-2')}'/>{wood}"


def palm(x, y, s=1.0):
    leaves = "".join(f"<path d='M0-44Q{a} {b} {c} {d}Q{a * .8:.0f} {b + 6} 0-44'/>" for a, b, c, d in ((14, -62, 30, -46), (-14, -62, -30, -46), (20, -50, 28, -30), (-20, -50, -28, -30), (6, -66, 12, -70), (-8, -64, -16, -68)))
    return f"<g transform='translate({x} {y}) scale({s})' style='fill:{role('palm')}'><path d='M-2 0Q2-22-1-44H2Q5-22 3 0Z'/>{leaves}</g>"


def header():
    """Mark, trays behind the native tabs and the theme switch, and the label that says the figures are invented."""
    mark = f"<g transform='translate({M} 21) scale(.95)'>" + logo(("sun", "wave", "word"), {"sun": "yellow", "wave": "white", "word": "white"}) + "</g>"
    tray = lambda at: box(*at, "tray", 8, "")
    return mark + tray(TABS) + tray(THEME_AT) + words(1228, 34, "Concept, November 2026", "small", "on-air", True, "end") + words(1228, 50, "Invented figures on published routes", "cap", "on-air-2", anchor="end")


def foot(text, color="on-air-2"):
    return words(M, 894, text, "cap", color)


SHADOW = "<filter id='lift' color-interpolation-filters='sRGB' x='-6%' y='-8%' width='112%' height='124%'><feDropShadow dx='0' dy='8' stdDeviation='9' style='flood-color:#031A3D;flood-opacity:.26'/></filter>"


def card(w, h, body, variables="", color="surface", defs=""):
    """A poster card. The picture is 16 wider on each side for its shadow."""
    return svg(w, h, f"<defs>{SHADOW}{defs}</defs><rect width='{w}' height='{h}' rx='{RADIUS['panel']}' filter='url(#lift)' style='fill:{role(color)}'/>{body}", variables, 16)


def pill(x, y, dax, dark=True, wide=6.3, dot=None, anchor="middle"):
    """A label on the poster. x and y are DAX or numbers: its centre, or its left side, and its top."""
    w = f"( {24 + (12 if dot else 0)} + {wide} * LEN ( {dax} ) )"
    left = f"{x} - {w} / 2" if anchor == "middle" else f"{x}"
    mark = f"<circle cx='14' cy='14' r='4.5' style='fill:{dot if '{{' in dot else role(dot)}'/>" if dot else ""
    return (f"<g transform='translate({N(left)} {N(y)})'><rect width='{N(w)}' height='28' rx='14' style='fill:{role('navy' if dark else 'surface')};stroke:{role('lane')};stroke-opacity:{.35 if dark else 0}'/>{mark}"
            + words(N(f"{w} / 2 + {6 if dot else 0}"), 18.5, T(dax), "small", "white" if dark else "ink", True, "middle") + "</g>")
