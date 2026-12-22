"""Parts every company report needs. Call dress() first: pages and native read the colours when they are imported.

Grammar layer, see references/concept.md: behaviour shared by reports, without a look of its own.
A part comes here only when three reports use it unchanged. The ground, the logo and the hero belong to each report.
"""
import json
from pathlib import Path

import system
from system import T, TOKENS, box, words


def dress(folder, locale="en-US"):
    """Put the report's tokens.json in place of the desk colours, and its number format in place of the English one."""
    import native  # reads the desk colours when imported, so it comes before the change
    tokens = json.loads((Path(folder) / "tokens.json").read_text(encoding="utf-8"))
    system.TOKENS["type"], system.TOKENS["Light"], system.TOKENS["Dark"] = tokens["type"], tokens["colors"], {**tokens["colors"], **tokens.get("dark", {})}
    system.THEMES[:] = ["Clair", "Sombre"] if locale.startswith("fr") else ["Light", "Dark"]
    system.FONTS.clear()
    system.FONTS.update({"text": system.SEGOE} | tokens.get("fonts", {}))
    system.RADIUS.clear()
    system.RADIUS.update(tokens["radius"])
    system.set_locale(locale)
    native.FIXED = tokens["colors"]
    return tokens


def formats(locale):
    """DAX text for one decimal, a whole number, a signed decimal and a percentage."""
    percent = " %" if locale.startswith("fr") else "%"
    return (lambda e: f'FORMAT ( {e}, "0.0", "{locale}" )', lambda e: f'FORMAT ( {e}, "#,0", "{locale}" )',
            lambda e: f'FORMAT ( {e}, "+0.0;-0.0;0.0", "{locale}" )', lambda e: f'FORMAT ( 100 * {e}, "0", "{locale}" ) & "{percent}"')


def typeface():
    """Rules for the typefaces of the report. `data` is a class for figures and codes, `display` takes the large sizes."""
    f = {k: v.replace('"', "'") for k, v in system.FONTS.items()}
    return (f"text{{font-family:{f['text']};fill:var(--ink)}}" + (f".head,.hero,.num{{font-family:{f['display']}}}" if "display" in f else "") + (f".data{{font-family:{f['data']}}}" if "data" in f else ""))


def style(extra=""):
    """DAX for the style element. extra is more CSS, placed before the motion. With a "dark" part in tokens.json, it follows the table Theme."""
    roles = lambda m: "svg{" + "".join(f"--{k}:{v};" for k, v in TOKENS[m].items()) + "}"
    both = TOKENS["Dark"] != TOKENS["Light"]
    sheet = ("" if both else roles("Light")) + typeface() + ".num,.head,.hero{letter-spacing:-.02em}.num,.hero{font-variant-numeric:tabular-nums}"
    sheet += "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in TOKENS["type"].items()) + ".b{font-weight:600}" + extra + system.MOTION
    return f'"<style>" & IF ( {system.is_dark()}, "{roles("Dark")}", "{roles("Light")}" ) & "{sheet}</style>"' if both else f'"<style>{sheet}</style>"'


def color(tests, last):
    """DAX colour for native cells and marks. tests is [(dax test, role)], last is the role when none holds."""
    out = f'"{TOKENS["Light"][last]}"'
    for test, name in reversed(tests):
        out = f'IF ( {test}, "{TOKENS["Light"][name]}", {out} )'
    return out


def blank(b, name, grid, background="surface"):
    """Empty page in one background colour."""
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = TOKENS["Light"][background]
    return p


def open_table(b, p, padding=None):
    """Restyle the last table: no band, a thin rule under each row."""
    from native import Native
    o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("muted"), backColor=n.fixed("surface"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("line"), gridHorizontalWeight=b.lit("1D"), **({} if padding is None else {"rowPadding": b.lit(f"{padding}D")}))


def tabs_look(n, p, fill, text, curve=None, rest=None):
    """Colours of the chosen tab and, with rest, of the others, on the page navigator just added."""
    o = p.visuals[-1]["visual"]["objects"]
    if curve is not None:
        o["shape"][0]["properties"]["rectangleRoundedCurve"] = n.lit(f"{curve}L")
    for part, key, name in (("fill", "fillColor", fill), ("text", "fontColor", text)):
        for e in o[part]:
            if e.get("selector", {}).get("id") == "selected":
                e["properties"][key] = n.fixed(name)
            elif rest and part == "text":
                e["properties"][key] = n.fixed(rest)


def headline(x, y, lines, note=None, below=34, note_color="muted"):
    """The answer, one animated line after the other. lines is [(dax text, role)]. note is a smaller line under them."""
    late = lambda i: f" style='animation-delay:{.12 * i:.2g}s'".replace("0.", ".") if i else ""
    out = "".join(f"<g class='up'{late(i)}>{words(x - 1, y + 44 * i, T(dax), 'head', hue)}</g>" for i, (dax, hue) in enumerate(lines))
    return out + (f"<g class='up'{late(len(lines))}>{words(x, y + 44 * (len(lines) - 1) + below, T(note), 'lead', note_color)}</g>" if note else "")


def section(x, y, w, text, note=None, ink="blue", rule="amber"):
    """Title of an open block on a short rule, with an optional note on the right."""
    return words(x, y, text, "title", ink) + box(x, y + 9, 32, 3, rule, "mark") + (words(x + w, y, note, "small", "muted", anchor="end") if note else "")
