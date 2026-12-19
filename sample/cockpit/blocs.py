"""Les blocs du rapport : colonne à étages, cuve à étages, cube, étiquette reliée par un fil. Une forme, une unité écrite sur la page.

Plein : existe. Orange : en travaux. Fil de fer : prévu. Les hauteurs peuvent être du DAX.
"""
from system import box, each, icon, N, role, S, T, words

CSS = ".d{fill:#000F37;opacity:.26}.l{fill:#fff;opacity:.36}.g{stroke-width:1;stroke-linejoin:round;fill-opacity:.2}.halo{paint-order:stroke;stroke:var(--glow);stroke-width:4;stroke-linejoin:round}.m{stroke-width:1;stroke-linejoin:round;fill-opacity:.82}"  # ombre, lumière, prévu, maquette
SKEW = 26.565  # pente d'une arête


def floors(key, step, color="white", strong=.55):
    """Deux trames pour les étages d'une colonne : une par face. step : hauteur d'un étage."""
    one = lambda k, a: f"<pattern id='{key}{k}' width='60' height='{step}' patternUnits='userSpaceOnUse' patternTransform='skewY({a})'><path d='M0 0H60' style='stroke:{role(color)}' stroke-width='1.6' opacity='{strong}'/></pattern>"
    return one("a", SKEW) + one("b", -SKEW)


def prism(u, h, hue, kind="solid", trame=None, up="0", dense=None):
    """Colonne posée sur l'arête de devant, en (0, 0). u : demi-largeur. h et up : pixels ou DAX. kind : solid ou plan. hue : rôle, écrit ou tiré d'une table."""
    v, tall = u / 2, N(f"0 - ( {h} )")
    left, right, top = f"M0 0l-{u} -{v:g}v{tall}l{u} {v:g}z", f"M0 0l{u} -{v:g}v{tall}l-{u} {v:g}z", f"M0 {tall}l-{u} -{v:g}l{u} -{v:g}l{u} {v:g}z"
    lines = f"<path d='{left}' fill='url(#{trame}a)'/><path d='{right}' fill='url(#{trame}b)'/>" if trame else ""
    wire, solid = f"<path class='g' d='{left}{right}{top}' style='fill:{role(hue)};stroke:{role(hue + '-ink')}{f';fill-opacity:{dense}' if dense else ''}' stroke-dasharray='3 2'/>", f"<path d='{left}{right}{top}' style='fill:{role(hue)}'/><path class='d' d='{right}'/><path class='l' d='{top}'/>"
    body = (wire if kind == "plan" else solid) + lines
    return body if up == "0" else f"<g transform='translate(0 {N(f'0 - ( {up} )')})'>{body}</g>"


def drum(r, h, hue, count, step, kind="plan"):
    """Cuve à étages, posée en (0, 0). count : nombre d'étages pleins, en DAX."""
    e, tall = r / 2, N(f"0 - ( {h} )")
    body = f"M-{r} {tall}V0A{r} {e:g} 0 0 0 {r} 0V{tall}"
    lid = f"<ellipse cy='{tall}' rx='{r}' ry='{e:g}' "
    ring = each(f"GENERATESERIES ( 1, MAX ( 1, {count} ), 1 )", f"<path d='M-{r} {N(f'0 - {step} * ( [Value] - 1 )')}a{r} {e:g} 0 0 0 {2 * r} 0' style='fill:none;stroke:{role('white' if kind == 'solid' else hue + '-ink')}' opacity='.5'/>")
    if kind == "plan":
        return f"<g class='g' style='fill:{role(hue)};stroke:{role(hue + '-ink')}'><g stroke-dasharray='3 2'><path d='{body}'/>{lid}/></g></g>{ring}"
    return f"<path d='{body}' style='fill:{role(hue)}'/>{lid}style='fill:{role(hue)}'/>{lid}class='l'/>{ring}"


def cube(x, y, u, hue, kind="solid"):
    """Petit cube : légende, ou une part comptée. (x, y) est l'arête de devant, en bas."""
    return f"<g transform='translate({x} {y})'>{prism(u, u, hue, kind)}</g>"


def label(rows, x, y, name, value, dot, wide, dark="FALSE ()", order=None, wait="0"):
    """Étiquettes : nom en gras, valeur dessous, et un fil jusqu'au point exact. Tout est DAX, lu dans les lignes de rows. dot : tracé du fil jusqu'au point."""
    hue = lambda yes, no: S(f'IF ( {dark}, "{role(yes)}", "{role(no)}" )')
    body = (f"<g class='fade' style='animation-delay:{N(wait)}s'><path d='{T(dot)}' style='fill:none;stroke:{role('muted')}' stroke-width='1'/>"
            f"<g transform='translate({N(x)} {N(y)})'><rect x='0' y='2' width='{N(wide)}' height='40' rx='11' style='fill:{role('shade')}' opacity='.13'/><rect width='{N(wide)}' height='40' rx='11' style='fill:{hue('rail', 'surface')};stroke:{hue('rail', 'line')}'/>"
            + words(12, 17, T(name), "small", hue("rail-ink", "ink"), True) + words(12, 32, T(value), "cap", hue("rail-quiet", "muted")) + "</g></g>")
    return each(rows, body, order)


def dot(x, y):
    return f"<circle cx='{x}' cy='{y}' r='3.6' style='fill:{role('surface')};stroke:{role('ink')}' stroke-width='1.6'/>"


def tray(x, y, w, h):
    return box(x, y, w, h, "tray", "control")


def head(x, y, title, mark, note=None, wide=0, ink="ink", quiet="muted"):
    """Titre d'une carte : une icône au trait, le nom, une précision à droite."""
    return icon(mark, x, y - 14, 18, "accent-strong" if ink == "ink" else "accent") + words(x + 27, y, title, "title", ink) + (words(x + wide, y, note, "cap", quiet, anchor="end") if note else "")


def plate(x, y, w, h, fill="surface"):
    """Carte posée : une ombre douce et courte, sans filtre, pour qu'un choix la redessine vite."""
    return f"<rect x='{x}' y='{y + 5}' width='{w}' height='{h}' rx='20' style='fill:{role('shade')}' opacity='.09'/><rect x='{x}' y='{y}' width='{w}' height='{h}' rx='20' style='fill:{role(fill)};stroke:{role('line' if fill == 'surface' else fill)}'/>"
