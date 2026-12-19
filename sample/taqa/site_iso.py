"""Le site vu en perspective : quatre terrains, un par famille. Dessin partagé par les deux rapports TAQA Morocco, chacun avec ses couleurs."""
import math

from commun import volt
from system import TOKENS, role, words

U, V, X0, Y0 = 38, 19, 985, 172  # demi-largeur et demi-hauteur d'une case, coin du fond


def at_iso(i, j, h=0):
    return X0 + U * (i - j), Y0 + V * (i + j) - h


def poly(points, fill, extra=""):
    return f"<path d='M{'L'.join(f'{x:.0f} {y:.0f}' for x, y in points)}Z' style='fill:{role(fill) if fill in TOKENS['Light'] else fill}'{extra}/>"


def block(i, j, w, d, h, hue, z=0):
    """Volume en perspective : deux faces et un toit, ombrés par-dessus une seule couleur."""
    a, b, c, e = (i, j), (i + w, j), (i + w, j + d), (i, j + d)
    face = lambda p, q: [at_iso(*p, z), at_iso(*q, z), at_iso(*q, z + h), at_iso(*p, z + h)]
    top = [at_iso(*p, z + h) for p in (a, b, c, e)]
    return poly(face(e, c), hue) + poly(face(c, b), hue) + poly(face(c, b), "deep", " opacity='.42'") + poly(top, hue) + poly(top, "white", " opacity='.3'")


def tank(i, j, r, h, hue, cap="white"):
    """Cylindre : cuve ou cheminée."""
    (x, y), rx = at_iso(i, j), r * U * 1.25
    ry = rx / 2
    return (f"<path d='M{x - rx:.1f} {y - h:.1f}V{y:.1f}A{rx:.1f} {ry:.1f} 0 0 0 {x + rx:.1f} {y:.1f}V{y - h:.1f}Z' style='fill:{role(hue)}'/><path d='M{x:.1f} {y - h:.1f}V{y + ry:.1f}A{rx:.1f} {ry:.1f} 0 0 0 {x + rx:.1f} {y:.1f}V{y - h:.1f}Z' style='fill:{role('deep')}' opacity='.26'/>"
            f"<ellipse cx='{x:.1f}' cy='{y - h:.1f}' rx='{rx:.1f}' ry='{ry:.1f}' style='fill:{role(cap)}'/>")


def steam(i, j, h, n=3, size=7):
    x, y = at_iso(i, j, h + 4)
    return "".join(f"<circle class='puff' cx='{x:.0f}' cy='{y:.0f}' r='{size}' style='fill:{role('white')};animation-delay:-{k * 5 / n:.1f}s'/>" for k in range(n))


def mill(i, j, h=78, seconds=5.0, blade=30):
    (x, y), (_, top) = at_iso(i, j), at_iso(i, j, h)
    blades = "".join(f"<path d='M-1.6 0L-.6 {-blade}L.8 {-blade}L2.6 -5Z' transform='rotate({a})'/>" for a in (0, 120, 240))
    return f"<path d='M{x - 2:.0f} {y:.0f}L{x - 1:.0f} {top:.0f}H{x + 1:.0f}L{x + 2:.0f} {y:.0f}Z' style='fill:{role('ice')}'/><g transform='translate({x:.0f} {top:.0f})' style='fill:{role('white')}'><g class='turn' style='animation-duration:{seconds}s'>{blades}</g><circle r='3'/></g>"


def panel(i, j):
    low, high = 3, 15
    q = [at_iso(i, j, high), at_iso(i + 1.15, j, high), at_iso(i + 1.15, j + .62, low), at_iso(i, j + .62, low)]
    mid = [tuple((a + b) / 2 for a, b in zip(q[k], q[(k + 1) % 4])) for k in range(4)]
    return poly(q, "blue", f" stroke='{TOKENS['Light'].get('ice')}' stroke-width='1'") + "".join(f"<path d='M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}' style='stroke:{role('ice')}' stroke-width='.7'/>" for a, b in ((mid[0], mid[2]), (mid[1], mid[3])))


def pylon(i, j, h=66):
    x, y = at_iso(i, j)
    return f"<path d='M{x - 8:.0f} {y:.0f}L{x - 2:.0f} {y - h + 14:.0f}V{y - h:.0f}H{x + 2:.0f}V{y - h + 14:.0f}L{x + 8:.0f} {y:.0f}M{x - 6:.0f} {y - 14:.0f}L{x + 4:.0f} {y - 34:.0f}M{x + 6:.0f} {y - 14:.0f}L{x - 4:.0f} {y - 34:.0f}M{x - 14:.0f} {y - h + 14:.0f}H{x + 14:.0f}M{x - 9:.0f} {y - h + 4:.0f}H{x + 9:.0f}' style='fill:none;stroke:{role('white')}' stroke-width='1.6' stroke-linejoin='round'/>"


def wire(points, h=52):
    ps = [at_iso(*p, h) for p in points]
    return f"M{ps[0][0]:.0f} {ps[0][1]:.0f}" + "".join(f"Q{(a[0] + b[0]) / 2:.0f} {(a[1] + b[1]) / 2 + 14:.0f} {b[0]:.0f} {b[1]:.0f}" for a, b in zip(ps, ps[1:]))


def ground(*points):
    return "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in (at_iso(*p) for p in points))


def ghost(i, j, label):
    """Terrain réservé, tant que la famille n'est pas affichée."""
    q, (x, y) = [at_iso(a, b) for a, b in ((i + .35, j + .35), (i + 3.65, j + .35), (i + 3.65, j + 3.65), (i + .35, j + 3.65))], at_iso(i + 2, j + 2)
    return poly(q, "none", f" stroke='{TOKENS['Light'].get('coast')}' stroke-dasharray='5 5' opacity='.75'") + words(f"{x:.0f}", f"{y + 4:.0f}", label, "small", "on-blue", anchor="middle")


COAL = ("".join(tank(i, .55, .13, h, "ice") + steam(i, .55, h) for i, h in ((.9, 92), (2.2, 100), (3.5, 92))) + "".join(block(.3 + .62 * k, 1.15, .5, 1.1, 44 if k < 4 else 52, "coal") for k in range(6))
        + block(.3, 2.5, 3.6, .7, 18, "subtle") + "".join(f"<path d='M{at_iso(.5 + .56 * k, 3.2, 5)[0]:.0f} {at_iso(.5 + .56 * k, 3.2, 5)[1]:.0f}l12 6v7l-12 -6z' style='fill:{role('volt')}' opacity='.9'/>" for k in range(6)))
GAS = "".join(tank(i + .9, .7, .1, 66, "ice") + steam(i + .9, .7, 66, 2, 5) + block(i, 1.0, 1.2, 1.3, 32, "sky") + block(i + .15, 2.3, .9, .5, 14, "ice") for i in (5.4, 7.2)) + "".join(tank(i, 3.6, .36, 20, "ice") for i in (5.9, 7.0, 8.1))
GREEN = "".join(mill(i, j, h, s) for i, j, h, s in ((.8, 5.2, 84, 5.2), (2.4, 5.3, 80, 4.3), (3.7, 5.9, 74, 4.8), (.7, 6.9, 78, 4.6))) + "".join(panel(i, j) for j in (6.9, 7.8) for i in (1.5, 2.8)) + panel(.2, 7.8) + mill(2.1, 8.75, 64, 5.6, 25)
_sea = [at_iso(*p) for p in ((5, 7.3), (9, 7.3), (9, 9), (5, 9))]
WATER = (poly(_sea, "sky") + "".join(volt(ground((5.1, j), (8.9, j)), 30, 2, "white", k * 3) for k, j in enumerate((7.7, 8.2, 8.7))) + block(7.7, 5.3, 1.0, 1.3, 22, "ice") + tank(5.7, 5.7, .42, 24, "white", "sky") + tank(6.8, 5.7, .42, 24, "white", "sky") + tank(6.2, 6.7, .42, 20, "white", "sky")
         + f"<path d='{ground((8.2, 8.1), (8.2, 6.7))}' style='fill:none;stroke:{role('white')}' stroke-width='4' stroke-linecap='round'/>" + "".join(pylon(4.5, j) for j in (5.3, 7.0, 8.7)) + f"<path d='{wire(((4.5, 5.3), (4.5, 7.0), (4.5, 8.7)))}' style='fill:none;stroke:{role('white')}' stroke-width='1'/>" + volt(wire(((4.5, 5.3), (4.5, 7.0), (4.5, 8.7))), 9))
HUB = block(4.15, 4.15, .7, .7, 12, "volt")
_slab = [at_iso(*p) for p in ((0, 0), (9, 0), (9, 9), (0, 9))]
PLATE = (poly([_slab[3], _slab[2], (_slab[2][0], _slab[2][1] + 14), (_slab[3][0], _slab[3][1] + 14)], "coast") + poly([_slab[2], _slab[1], (_slab[1][0], _slab[1][1] + 14), (_slab[2][0], _slab[2][1] + 14)], "lagoon") + poly(_slab, "ground", f" stroke='{TOKENS['Light'].get('coast')}' stroke-width='1.5'")
         + f"<path d='{ground((4.5, 0), (4.5, 9))}{ground((0, 4.5), (9, 4.5))}' style='fill:none;stroke:{role('blue')}' stroke-width='15'/>")
CABLES = [(1, ((2.1, 3.2), (2.1, 4.5), (4.5, 4.5))), (2, ((6.8, 2.9), (6.8, 4.5), (4.5, 4.5))), (3, ((2.2, 7.0), (2.2, 4.8), (4.5, 4.8)))]


# Le prévu : même forme et même échelle que l'existant, en fil de fer. Un seul tracé par objet, la couleur vient du groupe ---------
def faces(i, j, w, d, h, z=0):
    """Les trois faces visibles d'un volume, en un seul tracé."""
    p = lambda a, b, c: "{:.0f} {:.0f}".format(*at_iso(a, b, c))
    a, b = z, z + h
    return (f"M{p(i, j + d, a)}L{p(i + w, j + d, a)}L{p(i + w, j + d, b)}L{p(i, j + d, b)}ZM{p(i + w, j + d, a)}L{p(i + w, j, a)}L{p(i + w, j, b)}L{p(i + w, j + d, b)}"
            f"M{p(i, j + d, b)}L{p(i, j, b)}L{p(i + w, j, b)}L{p(i + w, j + d, b)}Z")


def tube(i, j, r, h):
    (x, y), rx = at_iso(i, j), r * U * 1.25
    return f"M{x - rx:.1f} {y - h:.1f}V{y:.1f}A{rx:.1f} {rx / 2:.1f} 0 0 0 {x + rx:.1f} {y:.1f}V{y - h:.1f}A{rx:.1f} {rx / 2:.1f} 0 0 0 {x - rx:.1f} {y - h:.1f}A{rx:.1f} {rx / 2:.1f} 0 0 0 {x + rx:.1f} {y - h:.1f}"


def sail(i, j, h=78, blade=30, turn=0):
    """Éolienne en fil de fer : mât et trois pales."""
    (x, y), (_, top) = at_iso(i, j), at_iso(i, j, h)
    tips = "".join(f"M{x:.0f} {top:.0f}L{x + blade * math.sin(a) - 1.8 * math.cos(a):.1f} {top - blade * math.cos(a) - 1.8 * math.sin(a):.1f}L{x + 9 * math.sin(a) + 2.4 * math.cos(a):.1f} {top - 9 * math.cos(a) + 2.4 * math.sin(a):.1f}Z" for a in (math.radians(turn + k) for k in (0, 120, 240)))
    return f"M{x - 2:.0f} {y:.0f}L{x - 1:.0f} {top:.0f}H{x + 1:.0f}L{x + 2:.0f} {y:.0f}Z{tips}"


def solar(i, j, w=1.15, d=.62):
    """Panneau solaire en fil de fer, avec sa grille."""
    low, high = 3, 15
    q = [at_iso(i, j, high), at_iso(i + w, j, high), at_iso(i + w, j + d, low), at_iso(i, j + d, low)]
    mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    cut = [(mix(q[0], q[1], t), mix(q[3], q[2], t)) for t in (1 / 3, 2 / 3)] + [(mix(q[0], q[3], .5), mix(q[1], q[2], .5))]
    return "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in q) + "Z" + "".join(f"M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}" for a, b in cut)


def tower(i, j, h=66):
    """Pylône, seulement ses lignes."""
    x, y = at_iso(i, j)
    return f"M{x - 8:.0f} {y:.0f}L{x - 2:.0f} {y - h + 14:.0f}V{y - h:.0f}H{x + 2:.0f}V{y - h + 14:.0f}L{x + 8:.0f} {y:.0f}M{x - 6:.0f} {y - 14:.0f}L{x + 4:.0f} {y - 34:.0f}M{x + 6:.0f} {y - 14:.0f}L{x - 4:.0f} {y - 34:.0f}M{x - 14:.0f} {y - h + 14:.0f}H{x + 14:.0f}M{x - 9:.0f} {y - h + 4:.0f}H{x + 9:.0f}"


def tile(i, j, w, d, depth=12, top="plate", left="plate-l", right="plate-r", edge="plate-line"):
    """Dalle : un terrain posé à part des autres."""
    q = [at_iso(i, j), at_iso(i + w, j), at_iso(i + w, j + d), at_iso(i, j + d)]
    low = lambda p: (p[0], p[1] + depth)
    return poly([q[3], q[2], low(q[2]), low(q[3])], left) + poly([q[2], q[1], low(q[1]), low(q[2])], right) + poly(q, top).replace("style='", f"style='stroke:{role(edge)};")
