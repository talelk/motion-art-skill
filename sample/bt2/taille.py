"""La main du graveur : rosaces, hachures, filet, chiffres gravés. Tout ce que les quatre pages partagent.

Tout est calculé ici en Python, une fois. Les mesures ne reçoivent que des tracés courts, répétés avec <use>.
"""
import json
import math

import system
from kit import formats
from system import T, box, role, svg, words

from data import HERE as V1

W, H, M = 1440, 900, 40
LOGO = json.loads((V1 / "logo.json").read_text(encoding="utf-8"))
dec, num, signed, pct = formats("fr-FR")
SERIF = "'Palatino Linotype',P052,Palatino,'Book Antiqua',Georgia,serif"
CSS = (f".s,.num,.head,.hero,.title{{font-family:{SERIF}}}.f{{fill:none}}.n{{fill:none;stroke:var(--blue)}}.o{{fill:none;stroke:var(--gold)}}.p{{fill:none;stroke:var(--pale)}}.u{{fill:none;stroke:var(--uv)}}"
       ".rd{fill:var(--red-strong)}.bl{fill:var(--blue)}.uv{fill:var(--uv)}.v22{font-size:22px}")
system.add_motion("@keyframes cut{0%,38%{transform:translate(var(--x),var(--y)) rotate(var(--a))}}.cut{animation:cut 2s cubic-bezier(.5,0,.15,1) both}"
                  "@keyframes bloom{from{transform:scale(.25) rotate(-38deg);opacity:0}}.bloom{animation:bloom 1.5s cubic-bezier(.2,.8,.2,1) both}"
                  "@keyframes drop{from{transform:translateY(-46px);opacity:0}}.drop{animation:drop .55s cubic-bezier(.3,.7,.3,1) both}"
                  "@keyframes drawer{from{transform:translate(20px,-12px);opacity:0}}.drawer{animation:drawer .7s cubic-bezier(.2,.8,.2,1) both}@keyframes lifted{from{transform:translate(8px,5px) scale(.9)}}.lifted{animation:lifted .6s cubic-bezier(.2,1.2,.3,1) both}"
                  "@keyframes fibre{50%{opacity:.25}}.fibre{animation:fibre 4s ease-in-out infinite}")


def curve(points, close=True):
    return "M" + " ".join(f"{x:.1f} {y:.1f}" for x, y in points) + ("z" if close else "")


def polar(r, a):
    """Point à l'angle a, en degrés depuis le haut, dans le sens des aiguilles."""
    return r * math.sin(math.radians(a)), -r * math.cos(math.radians(a))


def rosette(name, r, depth, petals, power=4, points=120, second=0):
    """Guilloché : un tracé fermé, tourné 2^power fois. Chaque étage double le précédent, l'image reste courte."""
    step = 360 / petals / 2 ** power
    wave = lambda a: r + depth * math.cos(petals * a) + second * math.cos(3 * petals * a)
    d = curve([(wave(a) * math.cos(a), wave(a) * math.sin(a)) for a in (2 * math.pi * k / points for k in range(points))])
    out = f"<path id='{name}0' d='{d}'/>"
    for k in range(power):
        out += f"<g id='{name}{k + 1}'><use href='#{name}{k}'/><use href='#{name}{k}' transform='rotate({step * 2 ** k:.3f})'/></g>"
    return out


def hatch(name, color, pitch=3, weight=1.2, angle=0):
    """Trame de traits parallèles : plus le trait est épais, plus la valeur est sombre."""
    turn = f" patternTransform='rotate({angle})'" if angle else ""
    return f"<pattern id='{name}' width='{pitch}' height='{pitch}' patternUnits='userSpaceOnUse'{turn}><rect width='{pitch}' height='{weight}' style='fill:{role(color)}'/></pattern>"


def chain(name, color, size=24, height=18, weight=.8):
    """Bande de guilloché : six brins qui se croisent."""
    c, q, d = height / 2, size / 4, ""
    for k in (1, .62, .24):
        for s in (1, -1):
            a = s * k * c * 1.25
            d += f"M0 {c:g}c{q * .7:.1f} {-a:.1f} {q * 1.3:.1f} {-a:.1f} {2 * q:g} 0s{q * 1.3:.1f} {a:.1f} {2 * q:g} 0"
    return f"<pattern id='{name}' width='{size}' height='{height}' patternUnits='userSpaceOnUse'><path d='{d}' style='fill:none;stroke:{role(color)}' stroke-width='{weight}'/></pattern>"


def waves(name, color, weight=.6):
    """Fond de sûreté : ondes fines."""
    return f"<pattern id='{name}' width='40' height='6' patternUnits='userSpaceOnUse'><path d='M0 3c7-4 13-4 20 0s13 4 20 0' style='fill:none;stroke:{role(color)}' stroke-width='{weight}'/></pattern>"


def engraved(key, x, y, size, dax, hue="blue", fill="h", anchor="start"):
    """Chiffre comme sur un billet : ombre portée, papier, hachures, contour. Le texte n'existe qu'une fois."""
    text = f"<defs><text id='{key}' x='{x}' y='{y}' class='s b' text-anchor='{anchor}' style='font-size:{size}px;font-weight:700;letter-spacing:-.02em;fill:inherit'>{dax}</text></defs>"
    k = size / 110
    return (text + f"<g style='fill:{role(hue)}' opacity='.28'><use href='#{key}' transform='translate({3.2 * k:.1f} {3.2 * k:.1f})'/></g><g style='fill:{role('paper')};stroke:{role('paper')}' stroke-width='{4 * k:.1f}' stroke-linejoin='round'><use href='#{key}'/></g>"
            f"<g style='fill:url(#{fill});stroke:{role(hue)}' stroke-width='{max(.8, 1.5 * k):.1f}'><use href='#{key}'/></g>")


def shadow(w, h, lift=1):
    """Ombre sans filtre, pour une image que chaque choix redessine."""
    return "".join(f"<rect x='{-k * .22 * lift:.1f}' y='{k * 1.3 * lift:.1f}' width='{w}' height='{h}' rx='4' style='fill:{role('shade')}' opacity='.05'/>" for k in (1.5, 3, 4.6, 6.4, 8.4, 10.6))


def sheet(x, y, w, h, title=None, note=None):
    """Petite coupure de papier : le support des cartes, avec son filet et son liseré guilloché."""
    head = words(x + 16, y + 27, title, "title", "ink") if title else ""
    head += words(x + w - 16, y + 27, note, "small", "muted", anchor="end") if note else ""
    under = "".join(f"<rect x='{x}' y='{y + k}' width='{w}' height='{h}' rx='4' style='fill:{role('shade')}' opacity='.05'/>" for k in (2, 5))
    return (under + f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='4' style='fill:{role('surface')}'/><rect x='{x + 4.5}' y='{y + 4.5}' width='{w - 9}' height='{h - 9}' rx='2' style='fill:none;stroke:{role('pale')}' stroke-width='.8'/>" + head)


def headline(one, two, three, x=M, y=110):
    """La réponse : une ligne en deux couleurs, puis une précision."""
    return (f"<g class='up'><text x='{x - 1}' y='{y}' class='head'>{T(one)}<tspan dx='9' style='fill:{role('gold-strong')}'>{T(two)}</tspan></text></g>"
            f"<g class='up' style='animation-delay:.12s'>{words(x, y + 27, T(three), 'lead', 'muted')}</g>")


TABS, LAMP = (470, 16, 500, 40), (1208, 16, 192, 40)


def ground():
    """Le fond de toutes les pages : la table de l'imprimeur, deux rosaces qui tournent lentement, les fibres que la lampe révèle. Aucun choix ne le redessine."""
    fibres = "".join(f"<path class='fibre' style='stroke:{role(c)};animation-delay:-{k * .7:.1f}s' d='M{x} {y}q{a} {-b} {2 * a} 0t{a} {b}'/>" for k, (x, y, a, b, c) in enumerate(
        ((97 * k + 63) % 1400, (151 * k + 90) % 450 + 225, 5 + k % 4, 4 + k % 5, ("fibre", "uv")[k % 2]) for k in range(34)))
    w, h = LOGO["size"]
    return svg(W, H, f"""<defs><radialGradient id='g' cx='.42' cy='.3' r='.8'><stop offset='0' style='stop-color:{role('glow')}'/><stop offset='1' style='stop-color:{role('canvas')}'/></radialGradient>{rosette('a', 330, 92, 9, 4)}{rosette('b', 190, 62, 7, 4)}</defs>
<rect width='{W}' height='{H}' fill='url(#g)'/><g class='f' style='stroke:{role('pale')}' stroke-width='.6' opacity='.5'><g transform='translate(1290 250)'><g class='turn' style='animation-duration:260s'><use href='#a4'/></g></g><g transform='translate(1290 250)'><g class='turn' style='animation-duration:190s;animation-direction:reverse'><use href='#b4'/></g></g>
<g transform='translate(60 800)'><g class='turn' style='animation-duration:220s'><use href='#b4'/></g></g></g><g fill='none' stroke-width='1.3' stroke-linecap='round'>{fibres}</g>
<image x='{M}' y='10' width='34' height='{34 * h / w:.1f}' href='data:image/png;base64,{LOGO['png']}'/><text x='86' y='33' class='title'>Banque de Tunisie</text>{words(86, 51, 'Maquette non officielle, chiffres publiés 2021 à 2025', 'cap', 'muted')}
{box(*TABS, 'tray', 'pill')}{box(*LAMP, 'tray', 'pill')}""")
