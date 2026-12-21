"""Pages of the report. A trial on a new trade, not a model of finish: compare new reports with sample/cockpit and sample/ram. The idea: the hospital in section is the chart. One drawn bed is one bed, one stretcher on the ground floor is one patient waiting for a bed.

Trade, five lists (concept.md, step 1)
  Decisions  management committee, monthly: in which service to open beds, where to add staff, how to cut waiting at the emergency department (ED)
  Objects    beds, stretchers, examination boxes, the lift, the ambulance, the bed board
  Flows      patients arrive at the ED, are seen, go home or wait on a stretcher for a bed; beds are freed in the wards, late in the day
  Places     one building: emergency department on the ground floor, twelve services on six levels, two wings a level
  Rhythm     the day (arrivals in the morning, discharges in the afternoon), the winter epidemics (January), the year

Contract of each page: question | object | one mark | what a choice moves | native visual with the same figures
  Les étages    Where are beds missing?              | the building in section    | one bed, one stretcher | month: beds fill and spill over, stretchers come and go | table of services
  Les urgences  Why do patients wait at the ED?      | the ground floor, closer   | one patient            | hour: patients move between zones, the hour lights up   | one-row table of the hour
  Les leviers   Open beds or add staff?              | the building, with the lever drawn on it | one bed, one post (FTE), one stretcher | lever: planned beds, posts and stretchers removed | table of the four levers
"""
from pathlib import Path

import system
from frame import picture, slicer
from kit import blank, color, formats, open_table, section, tabs_look
from native import Native
from system import N, S, T, box, role, svg, text, tone, words

W, H, M = 1440, 900, 40
ART = Path(__file__).resolve().parent / "art"


def art_(name, ink=None):
    """A picture from art/: free sets, see art/README.md."""
    return system.picture(ART / name, ink)


NAMES = ["Les étages", "Les urgences", "Les leviers"]
COMPANY, STATUS = "Centre hospitalier régional de la Vallée-Haute", "Concept · hôpital fictif · données inventées (année 2025)"
dec, num, signed, pct = formats("fr-FR")
money = lambda e: f'FORMAT ( {e}, "0.00", "fr-FR" )'

# ---- Look of the report: the hospital at night, cut open. Lit rooms, one pictogram per bed or patient, red for what spills over ----
EXTRA = ".sign{font-family:Bahnschrift,'Segoe UI',Selawik,Arial,sans-serif;font-weight:600;letter-spacing:.04em}"
system.add_motion(".roll{animation:roll 1s cubic-bezier(.2,.9,.25,1) both}@keyframes roll{from{transform:translateX(-80px);opacity:0}}"
                  ".lift2{animation:lift2 9s ease-in-out infinite}@keyframes lift2{0%,20%{transform:translateY(0)}45%,70%{transform:translateY(-260px)}95%,100%{transform:translateY(0)}}"
                  ".lift3{animation:lift3 16s ease-in-out infinite}@keyframes lift3{0%,9%{transform:translateY(0)}22%,30%{transform:translateY(-344px)}43%,51%{transform:translateY(-86px)}64%,72%{transform:translateY(-430px)}88%,100%{transform:translateY(0)}}"
                  ".blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:.12}}", endless=".lift2,.lift3,.blink")


def header():
    return (words(M, 42, COMPANY, "lead", "ink", True) + words(M, 61, STATUS, "small", "red-strong")
            + f"<rect x='{M}' y='76' width='{W - 2 * M}' height='1' style='fill:var(--line)'/>" + box(1074, 22, 332, 42, "ink", "pill"))


# ---- Page 1: the hospital at dusk, cut open. Lit rooms, one pictogram per bed, the beds over capacity out in the corridor ----
# One level: an 8 px slab, a label line, three rows of beds. A service fills its wing from the facade, three beds a column,
# and its room ends where its beds end: the beds over capacity stand beyond that wall, in the dim corridor by the lift.
GX0, GX1, CORE = 536, 1356, (932, 968)  # facade left and right, lift core
DEEP = 48  # depth of the side face, drawn at an edge slope of 1/2
G_GROUND, G_RDC, LV = 792, 692, 86
gtop = lambda level: f"( {G_RDC} - {LV} * {level} )"
ROOF = G_RDC - LV * 6
PLATE = (436, 96, 972, 764)
COL, CELL = 20, 16  # bed column pitch, bed row pitch

GURNEY = art_("healthicons/inpatient.svg")  # a patient on a stretcher on wheels, 48 x 48
BED = (f"<g id='bk' transform='translate(-0.8 -1.8) scale(.46)'>{GURNEY}</g>"
       f"<g id='be' transform='translate(0 -1.4) scale(.78)' style='fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round'>{system.ICONS['bed']}</g>"  # an empty bed: Lucide, ISC, shipped with the skill
       "<g id='bf' style='stroke:var(--subtle)'><use href='#be'/></g><g id='bo' style='color:var(--deep)'><use href='#bk'/></g><g id='bx' style='color:var(--red-strong)'><use href='#bk'/></g><g id='bp' style='stroke:var(--blue)'><use href='#be'/></g>"
       f"<pattern id='qf' width='{COL}' height='{CELL}' patternUnits='userSpaceOnUse'><use href='#bf'/></pattern><pattern id='qo' width='{COL}' height='{CELL}' patternUnits='userSpaceOnUse'><use href='#bo'/></pattern>"
       f"<g id='s' style='color:var(--red)' transform='translate(-2 -6) scale(.7)'>{GURNEY}</g>")


def stack(n):
    """n beds, three a column from the origin: the full columns, then the rest of the last one. Two rectangles for one pattern."""
    full = f"INT ( {n} / 3 )"
    return f"<rect width='{N(f'{COL} * {full}')}' height='{3 * CELL}'/><rect x='{N(f'{COL} * {full}')}' width='{COL}' height='{N(f'{CELL} * MOD ( {n}, 3 )')}'/>"


def wards(added="0", labels=True):
    """Every service: its lit room, its beds, the beds a lever opens, the beds over capacity, its name and rate. One CONCATENATEX.

    added: DAX for the beds a lever opens in the service. The room grows to hold them; what is still over spills into the corridor."""
    room = f"( 4 + {COL} * INT ( ( __c + 2 ) / 3 ) )"
    light = S('IF ( __n > __c, "var(--lamp-red)", IF ( __n >= 0.92 * __c, "var(--lamp-amber)", "var(--lamp)" ) )')
    k, inside_ = "Slots[Slot]", "Slots[Slot] <= __c"
    kind = S(f'IF ( {inside_}, IF ( {k} <= __n, "bo", "bp" ), "bx" )')
    x = f"IF ( {inside_}, {COL} * INT ( ( {k} - 1 ) / 3 ), {room} + 3 + {COL} * INT ( ( {k} - __c - 1 ) / 3 ) )"
    y = f"IF ( {inside_}, {CELL} * MOD ( {k} - 1, 3 ), {CELL} * MOD ( {k} - __c - 1, 3 ) )"
    one = text(f"<use href='#{kind}' x='{N(x)}' y='{N(y)}'/>")
    extra = S(f'CONCATENATEX ( FILTER ( ALL ( Slots ), {k} > __b && {k} <= MAX ( __n, __c ) ), {one}, "" )')
    inside = (f"<rect y='-30' width='{N(room)}' height='78' style='fill:{light}'/><rect x='{N(room)}' y='-30' width='3' height='78' style='fill:var(--ink)'/>"
              f"<g class='wide' style='animation-delay:{N('0.06 * Services[Level]')}s'><g fill='url(#qf)'>{stack('__b')}</g><g fill='url(#qo)'>{stack('MIN ( __n, __b )')}</g></g>"
              f"<g class='pop' style='animation-delay:{N('0.8 + 0.06 * Services[Level]')}s'>{extra}</g>")
    rate = pct("DIVIDE ( __n, __c )")
    ink = S(f'IF ( __n > __c, "{role("red-strong")}", IF ( __n >= 0.92 * __c, "{role("amber-strong")}", "{role("blue")}" ) )')
    more = 'IF ( __n > __c, "+" & ( __n - __c ), "" )'
    spill = lambda sign: f"<text x='{N(f'{sign} ( {room} + 8 )')}' y='-12' class='small b'{' text-anchor=' + chr(39) + 'end' + chr(39) if sign else ''} style='fill:var(--lamp-red)'>{T(more)}</text>"
    label = lambda x, anchor: (f"<text x='{x}' y='-12' class='small b'{f' text-anchor={chr(39)}end{chr(39)}' if anchor else ''}>{T('Services[Service]')}"
                               f"<tspan dx='6' style='fill:{ink}'>{T(rate)}</tspan></text>")
    west = f"<g transform='translate({GX0 + 8} 0)'>{inside}{label(4, False) + spill('') if labels else ''}</g>"
    east = f"<g transform='translate({GX1 - 8} 0)'><g transform='scale(-1 1)'>{inside}</g>{label(-4, True) + spill('-') if labels else ''}</g>"
    body = f"<g transform='translate(0 {N(f'{gtop("Services[Level]")} + 38')})'>{S(f'IF ( Services[Wing] = 0, {text(west)}, {text(east)} )')}</g>"
    return S(f'CONCATENATEX ( ALL ( Services ), VAR __n = [Occupied] VAR __b = Services[Beds] VAR __c = __b + {added} RETURN {text(body)}, "", Services[Level], ASC )')


def waiting(count):
    """Patients on a stretcher at 8 h, by the lift, the west half first."""
    k = "Slots[Slot]"
    x = f"IF ( {k} <= 11, {CORE[0] - 4} - 32 * {k}, {CORE[1] + 4} + 32 * ( {k} - 12 ) )"
    use = text(f"<use href='#s' x='{N(x)}' y='{G_GROUND - 22}'/>")
    return f"<g class='roll' style='animation-delay:.6s'>{S(f'CONCATENATEX ( FILTER ( ALL ( Slots ), {k} <= {count} ), {use}, "" )')}</g>"


def hospital():
    """Sky, ground, the building in volume with its cut, the lift, the side windows, the roof. No choice redraws it."""
    px, py, pw, ph = PLATE
    sky = (f"<defs><linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' style='stop-color:var(--dusk-top)'/><stop offset='.75' style='stop-color:var(--dusk-low)'/><stop offset='1' style='stop-color:var(--dusk-glow)'/></linearGradient>"
           f"<radialGradient id='halo'><stop offset='0' style='stop-color:var(--lamp-amber);stop-opacity:.35'/><stop offset='1' style='stop-color:var(--lamp-amber);stop-opacity:0'/></radialGradient>"
           f"<clipPath id='pl'><rect x='{px}' y='{py}' width='{pw}' height='{ph}' rx='22'/></clipPath></defs>"
           f"<rect x='{px}' y='{py + 6}' width='{pw}' height='{ph}' rx='22' style='fill:var(--shade)' opacity='.12'/>")
    art = f"<rect x='{px}' y='{py}' width='{pw}' height='{ph}' style='fill:url(#sky)'/>"
    art += "".join(f"<circle cx='{x}' cy='{y}' r='{r}' style='fill:var(--white)' opacity='{o}'/>" for x, y, r, o in ((520, 140, 1.2, .7), (612, 118, .9, .5), (760, 150, 1, .6), (1120, 112, 1.3, .7), (1250, 132, .8, .5), (1372, 170, 1.1, .6), (470, 230, .8, .4), (1390, 260, .9, .4)))
    art += f"<ellipse cx='{(GX0 + GX1) // 2}' cy='{G_GROUND - 240}' rx='560' ry='360' style='fill:url(#halo)'/>"
    art += f"<rect x='{px}' y='{G_GROUND}' width='{pw}' height='{py + ph - G_GROUND}' style='fill:var(--night-ground)'/>"
    art += "".join(f"<rect x='{x}' y='{G_GROUND + 36}' width='26' height='3' rx='1.5' style='fill:var(--dusk-low)'/>" for x in range(px + 18, px + pw, 52))
    art += f"<path d='M{GX0 - 10} {G_GROUND}L{GX1 + DEEP + 90} {G_GROUND}L{GX1 + DEEP + 30} {G_GROUND + 22}L{GX0 + 30} {G_GROUND + 22}z' style='fill:var(--shade)' opacity='.35'/>"
    side = f"<g transform='translate({GX1} 0) skewY(-26.565)'><rect width='{DEEP}' y='{ROOF - 10}' height='{G_GROUND - ROOF + 10}' style='fill:var(--night-side)'/>"
    lit = (.8, .25, .6, .15, .7, .45, .2, .65, .35, .75, .3, .55, .12, .7)
    side += "".join(f"<rect x='{9 + 18 * j}' y='{G_RDC - LV * k + 28}' width='11' height='36' rx='1.5' style='fill:var(--lamp-amber)' opacity='{lit[(2 * k + j) % 14]}'/>" for k in range(1, 7) for j in range(2))
    side += f"<rect x='9' y='{G_RDC + 30}' width='29' height='50' rx='1.5' style='fill:var(--lamp-ice)' opacity='.9'/></g>"
    art += side + f"<path d='M{GX0} {ROOF - 10}L{GX1} {ROOF - 10}L{GX1 + DEEP} {ROOF - 10 - DEEP // 2}L{GX0 + DEEP} {ROOF - 10 - DEEP // 2}z' style='fill:var(--night-roof)'/>"
    art += f"<ellipse cx='{GX1 - 70}' cy='{ROOF - 22}' rx='34' ry='8' style='fill:none;stroke:var(--lamp);stroke-width:1.6' opacity='.7'/><text x='{GX1 - 70}' y='{ROOF - 18}' class='cap b' text-anchor='middle' style='fill:var(--lamp)' transform='translate(0 {ROOF - 22}) scale(1 .5) translate(0 {-(ROOF - 22)})'>H</text>"
    sign = GX0 + 40
    art += (f"<rect x='{sign}' y='{ROOF - 40}' width='3' height='30' style='fill:var(--night-roof)'/><rect x='{sign + 150}' y='{ROOF - 40}' width='3' height='30' style='fill:var(--night-roof)'/>"
            f"<rect x='{sign - 6}' y='{ROOF - 58}' width='166' height='24' rx='4' style='fill:var(--night-side)'/><path d='M{sign + 8} {ROOF - 46}h12M{sign + 14} {ROOF - 52}v12' style='stroke:var(--red);stroke-width:4'/>"
            f"<text x='{sign + 28}' y='{ROOF - 41}' class='cap b sign' style='fill:var(--lamp)'>CH VALLÉE-HAUTE</text>")
    art += f"<rect x='{GX0}' y='{ROOF}' width='{GX1 - GX0}' height='{G_GROUND - ROOF}' style='fill:var(--corridor)'/>"
    art += f"<rect x='{GX0}' y='{G_RDC}' width='{GX1 - GX0}' height='{G_GROUND - G_RDC}' style='fill:var(--lamp-ice)'/>"
    art += f"<rect x='{CORE[0]}' y='{ROOF}' width='{CORE[1] - CORE[0]}' height='{G_GROUND - ROOF}' style='fill:var(--shaft)'/>"
    art += "".join(f"<rect x='{GX0 - 4}' y='{G_RDC - LV * k}' width='{GX1 - GX0 + 4}' height='8' style='fill:var(--ink)'/>" for k in range(1, 7))
    art += f"<rect x='{GX0 - 6}' y='{ROOF - 10}' width='{GX1 - GX0 + 6}' height='12' style='fill:var(--ink)'/>"
    art += f"<rect x='{GX0}' y='{ROOF}' width='8' height='{G_GROUND - ROOF - 70}' style='fill:var(--ink)'/><rect x='{GX1 - 8}' y='{ROOF}' width='8' height='{G_GROUND - ROOF}' style='fill:var(--ink)'/>"
    art += f"<rect x='{GX0 - 14}' y='{G_GROUND - 74}' width='70' height='6' style='fill:var(--ink)'/><rect x='{GX0 - 10}' y='{G_GROUND - 70}' width='62' height='5' style='fill:var(--red)'/>"
    art += "".join(f"<rect x='{CORE[0] + 6}' y='{G_RDC - LV * k + 14}' width='24' height='18' rx='3' style='fill:var(--ink)'/><text x='{CORE[0] + 18}' y='{G_RDC - LV * k + 27}' class='cap b sign' text-anchor='middle' style='fill:var(--lamp)'>{k}</text>" for k in range(0, 7))
    art += f"<g transform='translate({CORE[0] + 1} {G_GROUND - 50})'><g class='lift3'><rect width='34' height='46' rx='3' style='fill:var(--ink)'/><rect x='4' y='6' width='26' height='30' rx='2' style='fill:var(--lamp)'/><circle cx='17' cy='16' r='3.2' style='fill:var(--deep)'/><path d='M11 36v-9a6 6 0 0 1 12 0v9z' style='fill:var(--deep)'/></g></g>"
    art += f"<text x='{GX0 + 76}' y='{G_RDC + 30}' class='small b sign' style='fill:var(--red-strong)'>URGENCES</text>"
    k = 3.1  # the Fluent ambulance faces left: turned to drive to the door
    art += (f"<g class='roll'><g transform='translate({px + 4 + 32 * k:.0f} {G_GROUND - 30 * k:.0f}) scale(-{k} {k})'>{art_('fluent/ambulance_flat.svg')}"
            "<circle class='blink' cx='12' cy='10.4' r='2.6' style='fill:var(--red)' opacity='.5'/></g></g>")
    return sky + f"<g clip-path='url(#pl)'>{art}</g>"


def card_ground_1():
    notes = ("Coupe schématique, sans échelle. Lit plein : lit occupé", "à minuit, moyenne du mois. Lit au trait : lit libre.",
             "Brancard : patient qui attend un lit à 8 h.")
    return svg(W, H, f"<rect width='{W}' height='{H}' style='fill:var(--pale)'/>{header()}{hospital()}"
               + "".join(words(M, 812 + 17 * i, s, "small", "muted") for i, s in enumerate(notes))
               + words(M, 866, "Données inventées : aucun établissement réel.", "small", "red-strong")
               + words(PLATE[0] + PLATE[2], 880, "Pictogrammes : Health Icons (CC0), Lucide (ISC) · ambulance : Microsoft Fluent Emoji (MIT)", "cap", "subtle", anchor="end"))


def card_floors():
    """Hero of page 1: the building lit for the chosen month, and the answer on the left."""
    line1 = '"En " & __name & ","'
    line2 = 'IF ( __over > 0, "il manque " & ' + num("__over") + ' & IF ( __over > 1, " lits", " lit" ), "aucun lit ne manque" )'
    line3 = 'IF ( __board = 0, "Aucun patient n\'attend de lit", ' + num("__board") + ' & IF ( __board = 1, " patient attend un lit", " patients attendent un lit" ) )'
    quiet = 'IF ( __board = __peak, "aux urgences à 8 h : le pire mois de l\'année", "aux urgences à 8 h, contre " & ' + num("__peak") + ' & " au pire mois" )'
    count = 'IF ( __board = 0, "Aucun brancard à 8 h", ' + num("__board") + ' & IF ( __board = 1, " patient sur un brancard à 8 h", " patients sur un brancard à 8 h" ) )'
    body = ("<g transform='translate(0 -88)'>"
            + words(M, 132, "Où manque-t-il des lits ?", "title", "blue")
            + f"<g class='up'>{words(M - 1, 180, T(line1), 'head', 'muted')}</g>"
            + f"<g class='up' style='animation-delay:.12s'>{words(M - 1, 222, T(line2), 'head', 'ink')}</g>"
            + f"<g class='up' style='animation-delay:.24s'>{words(M, 258, T(line3), 'lead', tone('__board > 0', 'red-strong', 'ink'))}"
            + words(M, 280, T(quiet), "lead", "muted") + "</g>"
            + box(M - 8, 320, 392, 76, "ink", "control")
            + section(M, 438, 376, "Lits par service", "mois choisi")
            + f"<defs>{BED}</defs>" + wards() + waiting("__board")
            + f"<g class='up' style='animation-delay:.9s'><text x='{GX1 - 20}' y='{G_RDC + 30}' class='small b' text-anchor='end' style='fill:{tone('__board > 0', 'red-strong', 'ink')}'>{T(count)}</text></g>"
            + "</g>")
    head = "VAR __name = [Month name] VAR __over = [Over] VAR __board = [Board 8h] VAR __peak = MAXX ( ALL ( Months ), [Board 8h] )"
    return svg(W, 732, body, head)


# ---- Page 2: the emergency department, closer. The same night, the ground floor cut open, one icon per patient ----------
STRIP = 800  # baseline of the day, above the hour slicer
HOUR = (W - 2 * M) / 24  # one hour of the day, the width of one button of the hour slicer
cx = lambda h: f"( {M} + {HOUR:.4f} * ( {h} + 0.5 ) )"
PLATE2 = (436, 96, 972, 548)
E_X0, E_X1, E_C, E_F = 520, 1312, 330, 590  # facade, ceiling and floor of the emergency department
E_LIFT = (1240, 1276)
ZONES = [(528, 640, "ACCUEIL"), (648, 838, "SALLE D'ATTENTE"), (846, 1236, "30 BOXES D'EXAMEN")]
CORRIDOR = 524  # top of the corridor band, where the stretchers wait
PERSON = art_("healthicons/person.svg")
NURSE = art_("healthicons/nurse.svg")
BOX_BED = art_("healthicons/hospitalized.svg", "currentColor")
ER = (f"<g id='P' style='color:var(--deep)' transform='scale(.6)'>{PERSON}</g>"
      f"<g id='O' style='color:var(--blue)' transform='translate(-3 -2) scale(.5)'>{BOX_BED}</g>"
      f"<g id='S' style='color:var(--red)' transform='translate(-2 -6) scale(.7)'>{GURNEY}</g>")


def box_at(k):
    return f"( 848 + 26 * MOD ( {k} - 1, 15 ) )", f"( {E_C + 66} + 82 * INT ( ( {k} - 1 ) / 15 ) )"


def night(plate, body, top_level=None):
    """The night plate of page 2: sky, ground, the building cut at the ground floor and the two floors above it."""
    px, py, pw, ph = plate
    sky = (f"<defs><linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' style='stop-color:var(--dusk-top)'/><stop offset='.75' style='stop-color:var(--dusk-low)'/><stop offset='1' style='stop-color:var(--dusk-glow)'/></linearGradient>"
           f"<clipPath id='pl'><rect x='{px}' y='{py}' width='{pw}' height='{ph}' rx='22'/></clipPath>{BED}</defs>"
           f"<rect x='{px}' y='{py + 6}' width='{pw}' height='{ph}' rx='22' style='fill:var(--shade)' opacity='.12'/>")
    return sky + f"<g clip-path='url(#pl)'><rect x='{px}' y='{py}' width='{pw}' height='{ph}' style='fill:url(#sky)'/>{body}</g>"


def card_ground_2():
    px, py, pw, ph = PLATE2
    art = "".join(f"<circle cx='{x}' cy='{y}' r='{r}' style='fill:var(--white)' opacity='{o}'/>" for x, y, r, o in ((470, 130, 1.1, .6), (480, 260, .8, .4), (1390, 150, 1, .5)))
    art += f"<rect x='{px}' y='{E_F}' width='{pw}' height='{py + ph - E_F}' style='fill:var(--night-ground)'/>"
    art += "".join(f"<rect x='{x}' y='{E_F + 30}' width='26' height='3' rx='1.5' style='fill:var(--dusk-low)'/>" for x in range(px + 18, px + pw, 52))
    side = f"<g transform='translate({E_X1} 0) skewY(-26.565)'><rect width='{DEEP}' y='{py - 40}' height='{E_F - py + 40}' style='fill:var(--night-side)'/>"
    side += "".join(f"<rect x='{9 + 18 * j}' y='{E_C - 86 * k + 28}' width='11' height='36' rx='1.5' style='fill:var(--lamp-amber)' opacity='{(.7, .25, .5, .6)[k + j]}'/>" for k in (1, 2) for j in (0, 1))
    side += f"<rect x='9' y='{E_C + 40}' width='29' height='60' rx='1.5' style='fill:var(--lamp-ice)' opacity='.9'/></g>"
    art += side + f"<rect x='{E_X0}' y='{py}' width='{E_X1 - E_X0}' height='{E_F - py}' style='fill:var(--corridor)'/>"
    # the two floors above, lit but quiet: the building goes on
    for k, (left, right) in ((1, (22, 12)), (2, (34, 24))):
        y = E_C - 86 * k + 8
        art += (f"<g opacity='.85'><rect x='{E_X0 + 8}' y='{y}' width='{4 + 20 * ((left + 2) // 3)}' height='78' style='fill:var(--lamp)'/>"
                f"<g transform='translate({E_X0 + 8} {y + 30})' fill='url(#qo)'><rect width='{20 * (left // 3)}' height='48'/></g>"
                f"<rect x='{E_X1 - 12 - 20 * ((right + 2) // 3)}' y='{y}' width='{4 + 20 * ((right + 2) // 3)}' height='78' style='fill:var(--lamp)'/>"
                f"<g transform='translate({E_X1 - 8} {y + 30}) scale(-1 1)' fill='url(#qo)'><rect width='{20 * (right // 3)}' height='48'/></g></g>")
    art += f"<rect x='{E_X0}' y='{E_C}' width='{E_X1 - E_X0}' height='{E_F - E_C}' style='fill:var(--lamp-ice)'/><rect x='{E_X0}' y='{CORRIDOR}' width='{E_X1 - E_X0}' height='{E_F - CORRIDOR}' style='fill:var(--corridor-lit)'/>"
    art += f"<rect x='{E_LIFT[0]}' y='{py}' width='{E_LIFT[1] - E_LIFT[0]}' height='{E_F - py}' style='fill:var(--shaft)'/>"
    art += "".join(f"<rect x='{E_X0 - 4}' y='{E_C - 86 * k}' width='{E_X1 - E_X0 + 4}' height='8' style='fill:var(--ink)'/>" for k in range(0, 3))
    art += f"<rect x='{E_X0}' y='{py}' width='8' height='{E_F - py - 80}' style='fill:var(--ink)'/><rect x='{E_X1 - 8}' y='{py}' width='8' height='{E_F - py}' style='fill:var(--ink)'/>"
    art += f"<rect x='{E_X0 - 14}' y='{E_F - 84}' width='70' height='6' style='fill:var(--ink)'/><rect x='{E_X0 - 10}' y='{E_F - 80}' width='62' height='5' style='fill:var(--red)'/>"
    art += "".join(f"<rect x='{x1 + 2}' y='{E_C + 8}' width='2' height='{CORRIDOR - E_C - 8}' style='fill:var(--line)'/><text x='{x0 + 6}' y='{E_C + 26}' class='cap b sign' style='fill:var(--muted)'>{name.replace(chr(39), '&#39;')}</text>" for x0, x1, name in ZONES)
    art += "".join(f"<rect x='{x}' y='{y}' width='24' height='74' rx='3' style='fill:var(--lamp);stroke:var(--line)'/>" for k in range(1, 31) for x, y in [(848 + 26 * ((k - 1) % 15), E_C + 40 + 82 * ((k - 1) // 15))])
    art += "".join(f"<rect x='656' y='{y}' width='178' height='6' rx='3' style='fill:var(--muted)'/><rect x='664' y='{y + 6}' width='4' height='12' style='fill:var(--muted)'/><rect x='822' y='{y + 6}' width='4' height='12' style='fill:var(--muted)'/>" for y in (424, 500))
    art += f"<rect x='548' y='{CORRIDOR - 40}' width='76' height='8' rx='2' style='fill:var(--ink)'/><rect x='556' y='{CORRIDOR - 32}' width='60' height='32' style='fill:var(--muted)'/><g transform='translate(562 {CORRIDOR - 80})' style='color:var(--blue)'><g transform='scale(1)'>{NURSE}</g></g>"
    art += f"<text x='{E_X0 + 76}' y='{CORRIDOR + 18}' class='cap b sign' style='fill:var(--muted)'>COULOIR</text>"
    art += f"<g transform='translate({E_LIFT[0] + 1} {E_F - 50})'><g class='lift2'><rect width='34' height='46' rx='3' style='fill:var(--ink)'/><rect x='4' y='6' width='26' height='30' rx='2' style='fill:var(--lamp)'/></g></g>"
    art += f"<text x='{E_LIFT[0] - 8}' y='{py + 30}' class='small' text-anchor='end' style='fill:var(--lamp)'>vers les 12 services, 400 lits</text><path d='M{(E_LIFT[0] + E_LIFT[1]) / 2} {py + 46}v-24m-7 7l7-7 7 7' style='stroke:var(--lamp);stroke-width:2;fill:none'/>"
    k = 3.1
    art += (f"<g class='roll'><g transform='translate({px + 2 + 32 * k:.0f} {E_F - 30 * k:.0f}) scale(-{k} {k})'>{art_('fluent/ambulance_flat.svg')}"
            "<circle class='blink' cx='12' cy='10.4' r='2.6' style='fill:var(--red)' opacity='.5'/></g></g>")
    strip = (f"<rect x='{M}' y='{STRIP}' width='{W - 2 * M}' height='1.5' style='fill:var(--ink)'/>"
             + "".join(f"<rect x='{M + HOUR * h:.1f}' y='{STRIP}' width='1' height='5' style='fill:var(--subtle)'/>" for h in range(25)))
    keys = (("P", "un patient en salle d&#39;attente", 0), ("O", "un patient dans un box d&#39;examen", 1), ("S", "un patient sur un brancard, qui attend un lit d&#39;étage", 2))
    legend = section(M, 400, 380, "Lire la scène") + "".join(
        f"<g transform='translate({M + 4} {430 + 40 * i})'><use href='#{key}'/></g>" + words(M + 48, 452 + 40 * i, t, "body", "ink") for key, t, i in keys)
    return svg(W, H, f"<defs>{ER}</defs><rect width='{W}' height='{H}' style='fill:var(--pale)'/>{header()}{night(PLATE2, art)}{strip}{legend}"
               + words(M, 866, "Un jour de semaine type de janvier, heure par heure.", "small", "muted")
               + words(M, 884, "Modèle simple de file d'attente sur des arrivées et des sorties inventées : aucun établissement réel.", "small", "red-strong")
               + words(W - M, 884, "Pictogrammes : Health Icons (CC0), Lucide (ISC) · ambulance : Microsoft Fluent Emoji (MIT)", "cap", "subtle", anchor="end"))


def card_er():
    """Hero of page 2: where the patients of the emergency department are at the chosen hour, and the day under it."""
    hour, cor, salle, boxes, freed, arr = "__label", "__cor", "__salle", "__boxes", "__freed", "__arr"
    line1 = f'"À " & {hour} & ", " & IF ( {cor} = 0, "personne", {num(cor)} & IF ( {cor} = 1, " patient", " patients" ) )'
    line2 = f'IF ( {cor} = 0, "n\'attend de lit", IF ( {cor} = 1, "attend un lit", "attendent un lit" ) )'
    note = '"Les lits des étages se libèrent vers " & __peak & "."'
    note2 = f'{dec(arr)} & " arrivées et " & {dec(freed)} & IF ( {freed} < 2, " lit libéré", " lits libérés" ) & " dans l\'heure"'
    seat = text(f"<use href='#P' x='{N('660 + 36 * MOD ( Slots[Slot] - 1, 5 )')}' y='{N('400 + 76 * INT ( ( Slots[Slot] - 1 ) / 5 )')}'/>")
    bx, by = box_at("Slots[Slot]")
    bed = text(f"<use href='#O' x='{N(bx)}' y='{N(by)}'/>")
    stretch = text(f"<use href='#S' x='{N(f'{E_LIFT[0] - 36} - 32 * ( Slots[Slot] - 1 )')}' y='{E_F - 24}'/>")
    upto = lambda n, t: f'CONCATENATEX ( FILTER ( ALL ( Slots ), Slots[Slot] <= {n} ), {t}, "" )'
    scene = (f"<g class='pop'>{S(upto(salle, seat))}</g><g class='fade' style='animation-delay:.2s'>{S(upto(boxes, bed))}</g><g class='roll' style='animation-delay:.5s'>{S(upto(cor, stretch))}</g>")
    count = lambda x, y, v, ink="ink": f"<text x='{x}' y='{y}' class='title' style='fill:var(--{ink})' text-anchor='end'>{T(v)}</text>"
    counts = ("<g class='up' style='animation-delay:.6s'>" + count(834, E_C + 27, num(salle)) + count(1232, E_C + 27, f'{num(boxes)} & " sur 30"')
              + f"<text x='{E_LIFT[0] - 8}' y='{CORRIDOR + 20}' class='title' text-anchor='end' style='fill:{tone(f'{cor} > 0', 'red-strong', 'ink')}'>{T(num(cor))}</text>"
              + f"<text x='{E_LIFT[0] - 8}' y='{PLATE2[1] + 52}' class='small b' text-anchor='end' style='fill:var(--lamp-amber)'>{T(f'{dec(freed)} & IF ( {freed} < 2, " lit libéré", " lits libérés" ) & " par heure"')}</text></g>")
    lit = 'IF ( Hours[Hour] = __h, 1, 0.35 )'
    column = text(f"<rect x='{N(f'{cx('Hours[Hour]')} - 13')}' y='{N(f'{STRIP} - 6 * Hours[Couloir]')}' width='26' height='{N('6 * Hours[Couloir]')}' fill='url(#ms)' opacity='{N(lit)}'/>")
    point = lambda v, k: text(f"{N(cx('Hours[Hour]'))},{N(f'{STRIP} - {k} * {v}')}")
    poly = lambda v, k: S(f'CONCATENATEX ( ALL ( Hours ), {point(v, k)}, " ", Hours[Hour], ASC )')
    day = (f"<defs><pattern id='ms' x='{M + HOUR / 2 - 13:.2f}' y='{STRIP}' width='{HOUR:.4f}' height='6' patternUnits='userSpaceOnUse'><rect x='1' y='1' width='24' height='4.4' rx='2.2' style='fill:var(--red)'/></pattern></defs>"
           + f"<g class='rise'>{S(f'CONCATENATEX ( ALL ( Hours ), {column}, {chr(34)}{chr(34)} )')}</g>"
           + f"<polyline class='draw' pathLength='100' stroke-dasharray='100' points='{poly('Hours[Arrivees]', 7)}' style='fill:none;stroke:var(--subtle);stroke-width:1.6'/>"
           + f"<polyline class='draw' pathLength='100' stroke-dasharray='100' points='{poly('Hours[Liberes]', 14)}' style='fill:none;stroke:var(--blue);stroke-width:2.4;animation-delay:.3s'/>"
           + f"<g class='up' style='animation-delay:.6s'><path d='M{N(cx('__h'))} {STRIP - 116}V{STRIP}' style='stroke:var(--ink);stroke-width:1.4'/></g>"
           + section(M, 676, 300, "La journée type de janvier")
           + "".join(f"<g transform='translate({x} 672)'><rect y='-8' width='16' height='{h}' rx='1.5' style='fill:var(--{c})'/>" + words(22, 0, t, "small", "muted") + "</g>"
                     for x, c, h, t in ((850, "red", 4, "un trait = un brancard en attente d&#39;un lit"), (1120, "blue", 3, "lits libérés par heure"), (1270, "subtle", 3, "arrivées par heure"))))
    body = ("<g transform='translate(0 -88)'>"
            + words(M, 132, "Pourquoi attend-on aux urgences ?", "title", "blue")
            + f"<g class='up'>{words(M - 1, 180, T(line1), 'head', tone(f'{cor} > 0', 'red-strong', 'ink'))}</g>"
            + f"<g class='up' style='animation-delay:.12s'>{words(M - 1, 222, T(line2), 'head', tone(f'{cor} > 0', 'red-strong', 'ink'))}</g>"
            + f"<g class='up' style='animation-delay:.24s'>{words(M, 258, T(note), 'lead', 'ink')}{words(M, 280, T(note2), 'lead', 'muted')}</g>"
            + f"<defs>{ER}</defs>" + scene + counts + day + box(M - 6, STRIP + 4, W - 2 * M + 12, 40, "ink", "control") + "</g>")
    head = ("VAR __h = [Chosen hour] VAR __label = [Hour label] VAR __cor = [At couloir] VAR __salle = [At salle] VAR __boxes = [At boxes] VAR __freed = [At released] VAR __arr = [At arrivals] "
            "VAR __top = MAXX ( ALL ( Hours ), Hours[Liberes] ) VAR __peak = CONCATENATEX ( FILTER ( ALL ( Hours ), Hours[Liberes] = __top ), Hours[Heure], \", \" )")
    return svg(W, 760, body, head)


# ---- Page 3: the same building, smaller, with the lever drawn on it; its cost in people and euros beside its gain ------
K3, TX3, TY3 = .56, 456 - 436 * .56, 104 - 96 * .56  # the page 1 plate, scaled into the middle column
WORKER = art_("fluent/health_worker_flat.svg")
UNDONE = art_("healthicons/inpatient_o.svg", "currentColor")


def card_ground_3():
    building = f"<g transform='translate({TX3:.1f} {TY3:.1f}) scale({K3})'>{hospital()}</g>"
    return svg(W, H, f"<rect width='{W}' height='{H}' style='fill:var(--pale)'/>{header()}{building}"
               + words(M, 846, "Coupe schématique. Lits au trait bleu : lits que le levier ouvre. Crochet : étages que le levier touche. Brancard au trait : patient qui n'attend plus. Un soignant = un poste à temps plein (ETP).", "small", "muted")
               + words(M, 864, "Coûts, postes et effets inventés ; effets calculés par un modèle simple de file d'attente, un jour de semaine de janvier : aucun établissement réel.", "small", "red-strong")
               + words(W - M, 884, "Pictogrammes : Health Icons (CC0), Lucide (ISC) · ambulance et soignants : Microsoft Fluent Emoji (MIT)", "cap", "subtle", anchor="end"))


def plate3(x, y, w, h):
    return f"<rect x='{x}' y='{y + 5}' width='{w}' height='{h}' rx='18' style='fill:var(--shade)' opacity='.08'/><rect x='{x}' y='{y}' width='{w}' height='{h}' rx='18' style='fill:var(--surface);stroke:var(--line)'/>"


def bracket():
    """A warm bracket beside the levels the lever touches, on the scaled building, left of the facade, in the night."""
    y0, y1 = f"( {G_RDC} - {LV} * __hi )", f"IF ( __lo = 0, {G_GROUND}, {G_RDC} - {LV} * ( __lo - 1 ) )"
    x = GX0 - 22
    return (f"<g class='wide' style='animation-delay:.9s'><path d='M{x + 14} {N(f'{y0} + 6')}h-14V{N(f'{y1} - 6')}h14' style='fill:none;stroke:var(--lamp-amber);stroke-width:7'/></g>")


def card_levers():
    """Hero of page 3: what the chosen lever changes on the building and at the door, and what it costs in posts and euros."""
    gain, more = "__b0 - __b1", "__h1 - __h0"
    line1 = f'IF ( __n = 0, "Sans levier, " & {num("__b0")} & " brancards à 8 h", IF ( {gain} > 0, "−" & {num(gain)} & IF ( {gain} > 1, " brancards à 8 h", " brancard à 8 h" ), "aucun brancard de moins" ) )'
    line2 = f'IF ( __n = 0, "aucun coût supplémentaire", "pour " & {money("__cost")} & " M€ par an" )'
    line3 = ('IF ( __n = 0, ' + num("__h0") + ' & " heures de brancard par jour, un jour de janvier", '
             'IF ( __h1 < __h0, ' + num("__h0 - __h1") + ' & " heures de brancard de moins par jour", '
             '"la salle d\'attente se vide (" & ' + num("__s0 - __s1") + ' & " h de moins), le couloir non" ) )')
    note1 = f'"Heures de brancard par jour : " & {num("__h0")} & IF ( __n = 0, "", " → " & {num("__h1")} )'
    note2 = f'"Heures en salle d\'attente par jour : " & {num("__s0")} & IF ( __n = 0, "", " → " & {num("__s1")} )'
    building = (f"<g transform='translate({TX3:.1f} {TY3:.1f}) scale({K3})'>"
                + wards("IF ( Services[Id] = __target, __added, 0 )", labels=False) + waiting("__b1")
                + S(f'IF ( __lo >= 0, {text(bracket())}, "" )') + "</g>")
    worker = text(f"<use href='#W' x='{N('1044 + 48 * MOD ( Slots[Slot] - 1, 7 )')}' y='{N('258 + 52 * INT ( ( Slots[Slot] - 1 ) / 7 )')}'/>")
    row = lambda key: text(f"<use href='#{key}' x='{N('476 + 29 * MOD ( Slots[Slot] - 1, 18 )')}' y='672'/>")
    stays = f'CONCATENATEX ( FILTER ( ALL ( Slots ), Slots[Slot] <= __b1 ), {row("S")}, "" )'
    gone = f'CONCATENATEX ( FILTER ( ALL ( Slots ), Slots[Slot] > __b1 && Slots[Slot] <= __b0 ), {row("R")}, "" )'
    per = f'IF ( __h1 < __h0, {num("DIVIDE ( __cost * 1000000, ( __h0 - __h1 ) * 365 )")} & " €", "—" )'
    big = f'IF ( __n = 0, {num("__b0")}, IF ( {gain} > 0, "−" & {num(gain)}, "0" ) )'
    change = (plate3(456, 560, 560, 190) + section(476, 596, 520, "Ce que ça change", "un jour de janvier, 8 h")
              + f"<g class='up'><text x='476' y='650' class='num' style='fill:{tone(f'{gain} > 0', 'blue', 'ink')}'>{T(big)}<tspan dx='8' class='lead' style='fill:var(--muted)'>brancards</tspan></text></g>"
              + words(660, 648, T(f'IF ( __n = 0, "patients attendent un lit à 8 h, aujourd\'hui", {num("__b1")} & " patients attendent encore, contre " & {num("__b0")} )'), "body", "muted")
              + f"<g class='roll' style='animation-delay:.4s'>{S(stays)}{S(gone)}</g>"
              + words(476, 722, T(note1), "body", tone(f"{more} > 0", "red-strong", "ink")) + words(476, 740, T(note2), "body", "ink"))
    cost = (plate3(1028, 120, 372, 630) + section(1048, 156, 332, "Ce que ça coûte", "par an")
            + f"<g class='up'><text x='1048' y='214' class='num'>{T(money('__cost'))}<tspan dx='8' class='lead' style='fill:var(--muted)'>M€</tspan></text></g>"
            + words(1048, 240, T(f'IF ( __fte = 0, "aucun poste", {dec("__fte")} & " postes à temps plein" )'), "body", "muted")
            + f"<g class='pop' style='animation-delay:.3s'>{S(f'CONCATENATEX ( FILTER ( ALL ( Slots ), Slots[Slot] <= ROUND ( __fte, 0 ) ), {worker}, {chr(34)}{chr(34)} )')}</g>"
            + words(1048, 444, T("__what"), "body", "blue", True)
            + section(1048, 520, 332, "Pour une heure de brancard en moins")
            + f"<g class='up' style='animation-delay:.5s'><text x='1048' y='584' class='num'>{T(per)}</text></g>"
            + words(1048, 612, T('IF ( __h1 < __h0, "par heure évitée, sur un an", "aucune heure de brancard évitée" )'), "body", "muted"))
    best = ('VAR __cheap = MINX ( FILTER ( ALL ( Levers ), Levers[N] > 0 && Levers[HoursAfter] < __h0 ), DIVIDE ( Levers[Cost] * 1000000, ( __h0 - Levers[HoursAfter] ) * 365 ) ) '
            'VAR __name = CONCATENATEX ( FILTER ( ALL ( Levers ), Levers[N] > 0 && Levers[HoursAfter] < __h0 && DIVIDE ( Levers[Cost] * 1000000, ( __h0 - Levers[HoursAfter] ) * 365 ) = __cheap ), Levers[Levier], ", " ) '
            f'RETURN "Moins cher par heure évitée : " & __name & " (" & {num("__cheap")} & " €)"')
    strong = ('VAR __low = MINX ( ALL ( Levers ), Levers[Board8After] ) '
              'RETURN "Plus fort à 8 h : " & CONCATENATEX ( FILTER ( ALL ( Levers ), Levers[Board8After] = __low ), Levers[Levier], ", " ) & " (" & ' + num("__low") + ' & " brancards)"')
    body = ("<g transform='translate(0 -88)'>"
            + words(M, 132, "Ouvrir des lits ou renforcer les équipes ?", "title", "blue")
            + f"<g class='up'>{words(M - 1, 180, T(line1), 'head', 'ink')}</g>"
            + f"<g class='up' style='animation-delay:.12s'>{words(M - 1, 222, T(line2), 'head', 'muted')}</g>"
            + f"<g class='up' style='animation-delay:.24s'>{words(M, 256, T(line3), 'lead', 'muted')}</g>"
            + box(M - 8, 278, 400, 196, "ink", "control")
            + section(M, 500, 384, "Les cinq choix côte à côte", "janvier")
            + f"<g class='up' style='animation-delay:.5s'>{words(M, 728, T(best), 'small', 'ink', True)}{words(M, 748, T(strong), 'small', 'muted')}</g>"
            + f"<defs>{BED}<g id='S' style='color:var(--red)' transform='translate(-2 -6) scale(.7)'>{GURNEY}</g><g id='R' style='color:var(--subtle)' transform='translate(-2 -6) scale(.7)'>{UNDONE}</g>"
            + f"<g id='W' transform='scale(1.4)'>{WORKER}</g></defs>" + building + change + cost + "</g>")
    head = ("VAR __n = [Chosen lever] VAR __target = [Lever target] VAR __added = [Lever added] VAR __cost = [Lever cost] VAR __fte = [Lever FTE] "
            "VAR __b0 = [Base board] VAR __b1 = [Lever board] VAR __h0 = [Base hours] VAR __h1 = [Lever hours] VAR __s0 = [Base salle] VAR __s1 = [Lever salle] "
            "VAR __lo = [Lever from] VAR __hi = [Lever to] VAR __what = [Lever detail]")
    return svg(W, 740, body, head)


CARDS = {"Card ground 1": card_ground_1(), "Card floors": card_floors(), "Card ground 2": card_ground_2(), "Card er": card_er(), "Card ground 3": card_ground_3(), "Card levers": card_levers()}
COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "blue"),
          "Color over": color([("[Over] > 0", "red-strong")], "subtle"),
          "Color rate": color([("[Rate] > 1", "red-strong"), ("[Rate] >= 0.92", "amber-strong")], "ink")}


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    p = blank(b, NAMES[0], grid, "pale")
    picture(b, p, "Card ground 1", (0, 0, W, H), "Fond : papier, coupe du bâtiment, ambulance", 0)
    picture(b, p, "Card floors", (0, 88, W, 732), "Coupe de l'hôpital : chaque lit dessiné est un lit occupé à minuit, moyenne du mois choisi ; chaque brancard au rez-de-chaussée est un patient qui attend un lit à 8 h", 0)
    n = Native(b, p)
    n.tabs((1080, 24, 320, 36), len(NAMES))
    tabs_look(n, p, "n-amber", "ink", 17)
    slicer(b, p, "month", (M - 4, 328, 388, 64), "Months", "Mois", "01 janv.", count=6, rows=2, radius=system.RADIUS["control"])
    n.table("services", (M - 8, 456, 386, 340), [(col("Services", "Service"), "Service", 140, left), (m("Bed count"), "Lits", 46), (m("Occupied"), "Occupés", 68), (m("Rate"), "Taux", 60, {"color": "Color rate"}), (m("Over shown"), "En plus", 62, {"color": "Color over"})],
            (m("Rate"), "Descending"), "Lits installés, lits occupés, taux d'occupation et lits dressés au-delà de la capacité de chaque service, pour le mois choisi")
    open_table(b, p, 2)
    q = blank(b, NAMES[1], grid, "pale")
    picture(b, q, "Card ground 2", (0, 0, W, H), "Fond : rez-de-chaussée des urgences en coupe, de nuit, ambulance, ascenseur, et la clé des pictogrammes", 0)
    picture(b, q, "Card er", (0, 88, W, 760), "Urgences en coupe à l'heure choisie : patients en salle d'attente, en box et sur brancard ; en dessous la journée type de janvier, heure par heure", 0)
    n = Native(b, q)
    n.tabs((1080, 24, 320, 36), len(NAMES))
    tabs_look(n, q, "n-amber", "ink", 17)
    slicer(b, q, "hour", (M, STRIP + 8, W - 2 * M, 32), "Hours", "Heure", "08 h", count=24, radius=system.RADIUS["control"], size=9)
    n.table("hour table", (M - 8, 300, 392, 64), [(col("Hours", "Heure"), "Heure", 50, left), (m("At arrivals"), "Arrivées", 64), (m("At salle"), "Salle", 54), (m("At boxes"), "Boxes", 54), (m("At couloir"), "Brancards", 74), (m("At released"), "Lits libérés", 84)],
            (col("Hours", "Heure"), "Ascending"), "À l'heure choisie : arrivées dans l'heure, patients en salle d'attente, en soins, sur brancard, et lits libérés dans l'heure")
    open_table(b, q)
    r = blank(b, NAMES[2], grid, "pale")
    picture(b, r, "Card ground 3", (0, 0, W, H), "Fond : l'hôpital de nuit en coupe, plus petit", 0)
    picture(b, r, "Card levers", (0, 88, W, 740), "Levier choisi : lits ouverts au trait bleu sur la coupe, étages touchés marqués d'un crochet, brancards en moins à 8 h un jour de janvier, coût annuel et un soignant dessiné par poste", 0)
    n = Native(b, r)
    n.tabs((1080, 24, 320, 36), len(NAMES))
    tabs_look(n, r, "n-amber", "ink", 17)
    lever = slicer(b, r, "lever", (M - 4, 284, 384, 184), "Levers", "Levier", "1. 16 lits de médecine", count=1, rows=5, radius=system.RADIUS["control"], size=10)
    n.table("levers", (M - 8, 516, 400, 186), [(col("Levers", "Levier"), "Levier", 150, left), (m("Row cost"), "M€/an", 50), (m("Row FTE"), "ETP", 40), (m("Row board"), "Brancards", 66), (m("Row hours"), "H. brancard", 76)],
            (col("Levers", "Levier"), "Ascending"), "Les cinq choix : coût annuel, postes, brancards à 8 h et heures de brancard par jour, un jour de janvier")
    open_table(b, r)
    r.interactions.append((lever, r.visuals[-1]["name"]))
    return [p, q, r]
