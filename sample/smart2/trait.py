"""La main du rapport : une projection, un trait, et les pièces communes à toutes les planches.

Projection axonométrique unique. L'axe d'éclatement A monte doucement vers la droite, la largeur W descend vers la droite, la hauteur reste verticale.
Un objet est dessiné à plat, puis posé dans l'espace par FACE (une façade tournée vers la gauche) ou FLANC (une façade tournée vers la droite).
"""
from system import N, role, words

NB = "\u00a0"
AX, AY, WX, WY, UP = .835, -.114, .55, .174, .978  # A, W et la verticale, en pixels par unité
FACE = f"matrix({WX} {WY} 0 {UP} 0 0)"
FLANC = f"matrix({AX} {AY} 0 {UP} 0 0)"
num = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "#,0", "en-US" ), ",", "{NB}" )'
one = lambda e: f'SUBSTITUTE ( SUBSTITUTE ( FORMAT ( {e}, "#,0.0", "en-US" ), ",", "{NB}" ), ".", "," )'
two = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "0.00", "en-US" ), ".", "," )'
plural = lambda e, word: f'"{NB}{word}" & IF ( ABS ( {e} ) >= 2, "s", "" )'
signed = lambda e: f'IF ( ROUND ( 100 * ( {e} ), 1 ) < 0, "\u2212", "+" ) & ' + one(f"ABS ( 100 * ( {e} ) )") + f' & "{NB}%"'

CSS = (".e{stroke:var(--edge);stroke-width:1;stroke-linejoin:round;vector-effect:non-scaling-stroke}.e *{vector-effect:non-scaling-stroke}.e text{stroke:none}.t{fill:none;stroke-width:1;stroke-linecap:round;stroke-linejoin:round}"
       ".x{stroke:var(--sky);stroke-width:1.6}.c{font-size:10px;font-weight:600;letter-spacing:.09em}.halo{paint-order:stroke;stroke:var(--paper);stroke-width:5;stroke-linejoin:round}.hero{letter-spacing:-.035em}.head{letter-spacing:-.015em}")
MOTION = ("@keyframes out{from{transform:translate(var(--x),var(--y))}}.out{animation:out 1.5s cubic-bezier(.3,0,.1,1) .25s both}"
          "@keyframes pick{from{transform:translateY(var(--y))}}.pick{animation:pick .7s cubic-bezier(.2,.9,.25,1) both}"
          "@keyframes axe{to{stroke-dashoffset:-44}}.axe{animation:axe 3s linear infinite}"
          "@keyframes reflet{0%,55%{transform:translateX(-60px)}85%,100%{transform:translateX(260px)}}.reflet{animation:reflet 6s ease-in-out infinite}"
          "@keyframes led{0%,55%,100%{opacity:1}65%,85%{opacity:.25}}.led{animation:led 2.4s linear infinite}")


def caps(x, y, text, color="muted", anchor=None):
    """Petite capitale espacée, l'écriture du dessin technique."""
    return f"<text x='{x}' y='{y}' class='c' style='fill:{color if '{{' in color else role(color)}'" + (f" text-anchor='{anchor}'" if anchor else "") + f">{text}</text>"


def plate(x, y, w, h, title=None, note=None, fill="surface"):
    """Cadre d'une vue du dessin : un filet, des coins droits, un titre en capitales."""
    r = f"<rect x='{x + .5}' y='{y + .5}' width='{w - 1}' height='{h - 1}' rx='2' style='fill:{role(fill)};stroke:{role('line')}'/>"
    return r + (f"<path d='M{x + 1.5} {y + 11}V{y + 27}' style='stroke:{role('blue')}' stroke-width='3'/>" + words(x + 14, y + 24, title, "title") if title else "") + (words(x + w - 14, y + 23, note, "small", "muted", anchor="end") if note else "")


def arrows(x1, x2, y, color="edge", tails=8):
    """Ligne de cote horizontale, flèches comprises. Les abscisses peuvent être du DAX."""
    a, b = N(x1), N(x2)
    return (f"<path class='t' d='M{a} {y - tails}V{y + 4}M{b} {y - tails}V{y + 4}M{a} {y}H{b}M{N(f'{x1} + 6')} {y - 2.5}L{a} {y}L{N(f'{x1} + 6')} {y + 2.5}M{N(f'{x2} - 6')} {y - 2.5}L{b} {y}L{N(f'{x2} - 6')} {y + 2.5}' style='stroke:{role(color)}'/>")


ANGLE = f"matrix(.9908 {AY / .8427:.4f} {-AY / .8427:.4f} .9908"  # texte et cotes couchés le long de l'axe


def slab(length, w, h, fill="m2", top="m1", front="m3", extra=""):
    """Plaque vue sur la tranche : la longueur, en pixels d'axe, porte la valeur. Posée sur son coin avant gauche, en bas."""
    ww, wy, hh = WX * w, WY * w, UP * h
    ex, ey = N(f"{AX} * ( {length} )"), N(f"{AY} * ( {length} )")
    return (f"<g class='e'{extra}><path d='M{ww:.1f} {wy:.1f}v-{hh:.1f}l{ex} {ey}v{hh:.1f}z' style='fill:{fill if '{{' in fill else role(fill)}'/><path d='M0 -{hh:.1f}l{ww:.1f} {wy:.1f}l{ex} {ey}l-{ww:.1f} -{wy:.1f}z' style='fill:{role(top)}'/><path d='M0 0v-{hh:.1f}l{ww:.1f} {wy:.1f}v{hh:.1f}z' style='fill:{role(front)}'/></g>")

