"""Parts that tell a story inside one SVG picture: marks that travel between chapters, and a bridge that explains a change.

Power BI loads a new picture at every choice, so nothing can move from the old picture to the new one. Both parts work around it:
the picture knows the previous place of each mark and starts the entrance there.
"""
from system import N, S, T, box, role, text, tone, words


def travel_css(seconds, sizes):
    """Rules for marks placed by CSS. sizes: scale of a mark in each chapter, as text.

    class `film`   plays every chapter in one picture. Give the mark --a, --b ... as "x px,y px".
    class `move`   goes from --a (previous chapter) to --b (this chapter), and from scale --s to --z.
    class `lit`    starts pale and lights up at the second chapter of the film. `dawn` does it in a single chapter.
    class `shot`   shows the words and scenery of one chapter, `last` those of the last one, which stay.
    Without animation, every class rests on the last chapter.
    """
    n, part = len(sizes), 100 / len(sizes)
    keys = "abcdefgh"[:n]
    stops = "".join(f"{part * k + (5 if k else 0):g}%,{part * (k + 1):g}%{{transform:translate(var(--{c})) scale({sizes[k]})}}" for k, c in enumerate(keys))
    return ("@keyframes film{" + stops + "}@keyframes move{from{transform:translate(var(--a)) scale(var(--s))}}" + f"@keyframes lit{{0%,{part - 1:g}%{{opacity:.16}}{part + 4:g}%,100%{{opacity:1}}}}@keyframes dawn{{from{{opacity:.16}}}}"
            "@keyframes shot{0%{opacity:0}8%,90%{opacity:1}100%{opacity:0}}@keyframes open{0%,8%{opacity:0}16%,100%{opacity:1}}"
            f".film{{transform:translate(var(--{keys[-1]})) scale({sizes[-1]});animation:film {n * seconds}s cubic-bezier(.6,0,.2,1) both}}.move{{transform:translate(var(--b)) scale(var(--z));animation:move 1.5s cubic-bezier(.5,0,.15,1) both}}"
            f".lit{{animation:lit {n * seconds}s both}}.dawn{{animation:dawn 1.6s both}}.shot{{opacity:0;animation:shot {seconds}s linear both}}.last{{animation:open {seconds}s linear both}}")


BRIDGE_CSS = ".fall{transform-box:fill-box;transform-origin:50% 0;animation:rise .5s cubic-bezier(.3,0,.3,1) both}"


def level(value, top, px):
    """Height of a value. The picture declares __top, the larger of the two ends."""
    return f"( {top} + {px} * ( __top - ( {value} ) ) )"


def bridge(table, effect, rank, labels, x0, step, wide, top, px, foot, shown, down="warm", up="volt", ink="white", quiet="on-blue"):
    """One bar per cause, from the worst to the best, each starting where the last one stopped. The picture declares __from and __top.

    table: causes, not related to the facts. effect and rank: names of measures. labels: two text columns. shown: function that formats a number in DAX.
    """
    before = f"SUMX ( FILTER ( ALL ( {table} ), [{rank}] < __r ), [{effect}] )"
    x, hue = f"( {x0} + {step} * ( __r - 1 ) )", tone("__e < 0", down, up)
    high, low = level("__s + MAX ( __e, 0 )", top, px), level("__s + MIN ( __e, 0 )", top, px)
    wait = lambda plus=0: f"animation-delay:{N(f'0.5 + 0.22 * __r + {plus}')}s"
    body = (f"<path class='fade' style='{wait()};stroke:{role(quiet)}' d='M{N(f'{x} - {step - wide}')} {N(level('__s', top, px))}h{step}' stroke-dasharray='3 4' opacity='.7'/>"
            f"<g class='{S('IF ( __e < 0, "fall", "rise" )')}' style='{wait()}'>{box(N(x), N(high), wide, N(f'MAX ( 2, {px} * ABS ( __e ) )'), hue, 3)}</g>"
            f"<g class='fade' style='{wait(0.3)}'>{words(N(f'{x} + {wide // 2}'), N(f'IF ( __e < 0, {low} + 20, {high} - 9 )'), T(shown('__e')), 'title', hue, anchor='middle')}"
            + "".join(words(N(f"{x} + {wide // 2}"), foot + 15 * k, T(f"{table}[{c}]"), "small", ink, anchor="middle") for k, c in enumerate(labels)) + "</g>")
    return S(f'CONCATENATEX ( ALL ( {table} ), VAR __r = [{rank}] VAR __e = [{effect}] VAR __s = __from + {before} RETURN {text(body)}, "" )')
