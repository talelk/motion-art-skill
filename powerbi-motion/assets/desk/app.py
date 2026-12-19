"""The application look: a side bar, figure cards with icons, status pills, photographs, a drawer, light and dark.

Functions without `p` return SVG text for a picture measure. The others add visuals to the page `p`. `b` is the model.
Everything that takes a click is native: page navigator, button slicers, buttons with a bookmark. The pictures only draw.

The side bar and every tray behind a slicer are dark in both themes, because Power BI offers no measure for the colours of those controls.
Roles that tokens.json must give, beside those of the other parts: canvas, glow, rail, rail-deep, accent, accent-soft, good, good-soft, bad, bad-soft, wait, wait-soft.
"""
import hashlib

from frame import picture, slicer
from kit import blank
from native import Native
from system import N, RADIUS, S, T, THEMES, box, each, icon, role, svg, text, words

W, H = 1440, 900
RAIL = (16, 16, 200, 868)
LEFT, RIGHT, GAP = 240, 1416, 16
COLUMN = (RIGHT - LEFT - 3 * GAP) // 4  # four columns: 282
TOP = 104  # first card under the title
CSS = ".i{fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}"  # for kit.style(app.CSS)
TAB = 44


def at(column, span, y, h):
    """Place of a card on the four columns, counted from 0."""
    return (LEFT + column * (COLUMN + GAP), y, span * COLUMN + (span - 1) * GAP, h)


# Pictures ---------------------------------------------------------------------
def lift(strong=5):
    return f"<filter id='lift' color-interpolation-filters='sRGB' x='-8%' y='-8%' width='116%' height='124%'><feDropShadow dx='0' dy='6' stdDeviation='{strong}' style='flood-color:{role('shade')};flood-opacity:var(--shade-opacity)'/></filter>"


def frame(items, current, brand, foot="", motif="", trays=()):
    """Everything behind the cards of one page, in one picture that only the theme changes: background, side bar, trays of the slicers.

    items: (page name, icon). brand and foot: SVG in the side bar, foot sits above the theme switch. motif: SVG behind the page, usually one form of the logo drawn large.
    trays: (place, label) for each slicer of the page. The label stands above its tray and may be empty.
    """
    x, y, w, h = RAIL
    tiles = ""
    for i, (_, mark) in enumerate(items):
        on, top = i == current, 112 + i * (TAB + 4)
        tiles += box(12, top, w - 24, TAB, "accent", "control") if on else ""
        tiles += icon(mark, 26, top + 13, 18, "rail-deep" if on else "rail-ink")
    under = "".join(box(*place, "rail", "control") + (words(place[0] + 4, place[1] - 7, label, "small", "muted") if label else "") for place, label in trays)
    return svg(W, H, f"<defs><radialGradient id='g' cx='.72' cy='.1' r='.9'><stop offset='0' style='stop-color:{role('glow')}'/><stop offset='1' style='stop-color:{role('canvas')}'/></radialGradient>"
               f"<linearGradient id='r' x1='0' y1='0' x2='.4' y2='1'><stop offset='0' style='stop-color:{role('rail')}'/><stop offset='1' style='stop-color:{role('rail-deep')}'/></linearGradient></defs><rect width='{W}' height='{H}' fill='url(#g)'/>{motif}"
               f"<g transform='translate({x} {y})'><rect width='{w}' height='{h}' rx='{RADIUS['shell']}' fill='url(#r)'/>{brand}{tiles}{foot}{box(12, h - 56, w - 24, 44, 'tray', 'control')}</g>{under}")


def card(w, h, title="", mark=None, body="", note=None, variables="", dark=False, defs=""):
    """A rounded card with an icon, a title and a note on the right. dark: the one card of the page that carries the densest view."""
    ink, quiet, fill = ("rail-ink", "rail-quiet", "rail") if dark else ("ink", "muted", "surface")
    tile, stroke = ("tray", "accent") if dark else ("accent-soft", "accent-strong")
    head = (box(20, 18, 32, 32, tile, "control") + icon(mark, 27, 25, 18, stroke) if mark else "") + (words(62 if mark else 20, 39, title, "title", ink) if title else "") + (words(w - 20, 39, note, "small", quiet, anchor="end") if note else "")
    return svg(w, h, f"<defs>{lift()}{defs}</defs>{plate(w, h, fill)}{head}{body}", variables, 16)


def plate(w, h, fill="surface"):
    return f"<rect width='{w}' height='{h}' rx='{RADIUS['card']}' filter='url(#lift)' style='fill:{role(fill)}'/>"


def pill(x, y, dax, ink, fill, wide=6.6, mark=None, anchor="start"):
    """Short status in a rounded pill. ink and fill are roles, or DAX from tone(). Its width follows the text."""
    pad = 26 if mark else 12
    w = f"( {pad + 10} + {wide} * LEN ( {dax} ) )"
    left = x if anchor == "start" else N(f"{x} - {w}")
    own = fill if "{{" in fill else role(fill)
    shape = f"<g transform='translate({left} {y})'><rect width='{N(w)}' height='24' rx='12' style='fill:{own}'/>"
    return shape + (icon(mark, 8, 5, 14, ink) if mark else "") + words(pad, 16.5, T(dax), "small", ink, True) + "</g>"


def spark(x, y, w, h, rows, order, value, chosen, key="", color="accent-strong"):
    """Small line with a dot on the chosen point. Returns (variables, SVG): the picture must declare the variables.

    rows: DAX table, one row for each point. order: DAX that counts the points from 0. The line starts at the smallest value, so it shows the direction, not the size.
    key: a suffix for its variables when a picture holds several lines.
    """
    last, low, high = f"__last{key}", f"__low{key}", f"__high{key}"
    names = f"VAR {last} = MAXX ( {rows}, {order} ) VAR {low} = MINX ( {rows}, {value} ) VAR {high} = MAXX ( {rows}, {value} )"
    px, py = f"( {x} + {w} * DIVIDE ( {order}, {last} ) )", f"( {y + h} - {h} * DIVIDE ( {value} - {low}, {high} - {low}, 0.5 ) )"
    path = S(f'CONCATENATEX ( {rows}, {text("{{n: " + px + "}},{{n: " + py + "}}")}, " ", {order}, ASC )')
    dot = each(f"FILTER ( {rows}, {chosen} )", f"<circle class='pop' cx='{N(px)}' cy='{N(py)}' r='5' style='fill:{role(color)};stroke:{role('surface')}' stroke-width='2'/>")
    return names, f"<polyline class='draw' pathLength='100' stroke-dasharray='100' points='{path}' style='fill:none;stroke:{role(color)}' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'/>{dot}"


def figure(label, mark, value, unit, change=None, better="up", line=""):
    """One figure, 282 by 120, for figures(): icon, label, value, change against the year before, small line.

    value: DAX text. change: (DAX number, DAX text). better says which direction is good, so the colour follows the meaning and not the sign.
    """
    good = change and f"{change[0]} {'>=' if better == 'up' else '<='} 0"
    shade = lambda yes, no, none: S(f'IF ( ISBLANK ( {change[0]} ), "{role(none)}", IF ( {good}, "{role(yes)}", "{role(no)}" ) )')
    trend = pill(COLUMN - 16, 20, change[1], shade("good", "bad", "muted"), shade("good-soft", "bad-soft", "sunken"), anchor="end") if change else ""
    return (plate(COLUMN, 120) + box(20, 18, 36, 36, "accent-soft", "control") + icon(mark, 29, 27, 18, "accent-strong") + words(68, 41, label, "lead", "muted") + trend
            + f"<g class='up'>{words(19, 89, T(value), 'num')}</g>" + words(20, 107, unit, "cap", "muted") + line)


def figures(items, variables):
    """Four figures in one picture, so the page sends one query for them."""
    return svg(RIGHT - LEFT, 120, f"<defs>{lift()}</defs>" + "".join(f"<g transform='translate({i * (COLUMN + GAP)} 0)'>{item}</g>" for i, item in enumerate(items)), variables, 16)


def title(kicker, answer, variables=""):
    """Name of the page, and its answer computed from the model."""
    return svg(RIGHT - LEFT - 320, 72, words(0, 18, kicker, "lead", "accent-strong", True) + f"<g class='up'>{words(-1, 52, T(answer), 'head')}</g>", variables)


def photo_frame(w, h, body, veil=.88, start=.3):
    """Goes over a photograph: a veil that makes the words readable."""
    return svg(w, h, f"<defs><linearGradient id='v' x1='0' y1='0' x2='0' y2='1'><stop offset='{start}' style='stop-color:{role('rail-deep')};stop-opacity:0'/><stop offset='1' style='stop-color:{role('rail-deep')};stop-opacity:{veil}'/></linearGradient></defs><rect width='{w}' height='{h}' rx='{RADIUS['card']}' fill='url(#v)'/>{body}")


# Visuals ----------------------------------------------------------------------
def page(b, name, grid, items, answer, alt):
    """A page with its background, side bar, native navigation, theme switch and title. items as in rail()."""
    p, n = blank(b, name, grid, "canvas"), None
    x, y, w, h = RAIL
    current = [i[0] for i in items].index(name)
    picture(b, p, f"Card frame {current + 1}", (0, 0, W, H), "Page background and side bar", 0)
    n = Native(b, p)
    n.tabs((x + 12, y + 112, w - 24, len(items) * (TAB + 4) - 4), len(items))
    look, lit = p.visuals[-1]["visual"]["objects"], b.lit
    look["layout"][0]["properties"].update(orientation=lit("1D"), rowCount=lit(f"{len(items)}L"), columnCount=lit("1L"))
    for e in look["fill"]:  # the side bar draws the chosen tile and the icons, so the navigator stays clear
        if e.get("selector", {}).get("id") in ("selected", "hover"):
            e["properties"]["transparency"] = lit("100D")
    for e in look["text"]:
        state = e["selector"]["id"]
        e["properties"]["fontColor"] = n.fixed("rail-deep" if state == "selected" else "rail-ink")
        if state == "default":
            e["properties"].update(horizontalAlignment=lit("'left'"), leftMargin=lit("42L"), fontSize=lit("10D"))
    slicer(b, p, "theme", (x + 16, y + h - 52, w - 32, 36), "Theme", "Theme", THEMES[0], count=2, size=10, radius=RADIUS["control"])
    picture(b, p, answer, (LEFT, 24, RIGHT - LEFT - 320, 72), alt, 0)
    return p


def choices(b, p, key, place, *field, **look):
    """Button slicer on a dark tray. The tray is drawn by frame(), or by the card that holds the slicer."""
    x, y, w, h = place
    return slicer(b, p, key, (x + 4, y + 4, w - 8, h - 8), *field, radius=RADIUS["control"] - 4, **look)


def photo(b, p, file, place, alt):
    """A photograph stored in the report. Give its bytes to the build: resources={file: ("Image", data)}.

    Cut it to the shape of its place with scripts/photo.py, which rounds the corners so the card works on both themes."""
    lit = b.lit
    return p.add(f"photo {file}", place, {"visualType": "image", "objects": {"image": [{"properties": {
        "sourceFile": {"image": {"name": lit(f"'{file}'"), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": file}}}, "scaling": lit("'Fill'")}}}}]},
        "visualContainerObjects": Native(b, p).bare(alt)})


def button(b, p, key, place, alt, mark):
    """A clear native button over a drawn one. mark: name of the bookmark it plays."""
    lit, off = b.lit, [{"properties": {"show": b.lit("false")}}]
    return p.add(key, place, {"visualType": "actionButton", "objects": {"icon": off, "outline": off, "text": off, "fill": off},
                              "visualContainerObjects": {**Native(b, p).bare(alt), "visualLink": [{"properties": {"show": lit("true"), "type": lit("'Bookmark'"), "bookmark": lit(f"'{mark}'")}}]}})


def drawer(b, p, title, opener, fill):
    """A panel that slides over the page: hidden at first, shown by a bookmark, with every choice kept.

    opener: (place, alternative text) of the button that opens it. fill(close): adds the visuals of the drawer, close being the name of the bookmark that shuts it.
    """
    name = lambda what: hashlib.sha1(f"{p.name} {title} {what}".encode()).hexdigest()[:20]
    button(b, p, f"open {title}", *opener, name("open"))
    first = len(p.visuals)
    fill(name("close"))
    inside = p.visuals[first:]
    for v in inside:
        v["isHidden"] = True
    for what, on in (("open", True), ("close", False)):
        p.bookmarks.append((name(what), f"{title}, {what}", {v["name"]: on for v in inside}))
