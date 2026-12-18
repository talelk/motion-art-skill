"""Draw the generated Connections desk report in a browser. Every panel is the SVG its DAX measure returns and the aircraft is the packaged visual.

Run from the repository root after sample/build.py --deck: python3 demo/desk/build.py output.html [font folder] [film]
The word film adds window.tour for make_video.cjs.
Panels are shown as images, as in Power BI, so embedded fonts and variables are tested too. Button slicers and page buttons are stand-ins for the native visuals, placed and coloured from the same JSON.
The font folder holds Selawik (OFL), Microsoft's metric match for Segoe UI, for machines without Segoe UI.
"""
import base64, glob, html as H, itertools, json, re, sys
from pathlib import Path
from urllib.parse import unquote
sys.path[:0] = ["sample", "tests"]; sys.dont_write_bytecode = True
import build
from test_functions import FUNCTIONS, Engine, tables

root = Path("sample/ConnectionsDesk/ConnectionsDesk.Report/definition/pages")
run = Engine(FUNCTIONS, {k: v[0] for ms in build.MEASURES.values() for k, v in ms.items()} | {"UI Theme": '"x"'}, tables()).run
lit = lambda e: e["expr"]["Literal"]["Value"]
value = lambda e: lit(e).strip("'")
THEMES = ["Light", "Dark"]
STYLE = {t: run("[Desk style]", {("Theme", "Theme"): {t}}) for t in THEMES}
MARK = "@STYLE@"


def color(o, part, prop, state):
    """Colour of a slicer part as a CSS variable. Fixed values and measures are both resolved for each theme."""
    e = next(x for x in reversed(o[part]) if prop in x["properties"] and x["selector"]["id"] == state)["properties"][prop]["solid"]["color"]["expr"]
    if "Literal" in e:
        return e["Literal"]["Value"].strip("'")
    name = e["Measure"]["Property"]
    TILES[name] = [run(f"[{name}]", {("Theme", "Theme"): {t}}) for t in THEMES]
    return f"var(--{name.replace(' ', '-').lower()})"


TILES = {}
number = lambda e: float(re.sub(r"[DL]$", "", value(e)))
js = lambda o: json.dumps(o).replace("<", "\\u003c")
TABLES = tables()


def page(id):
    info = json.loads((root / id / "page.json").read_text())
    visuals = sorted((json.loads(f.read_text()) for f in (root / id).glob("visuals/*/visual.json")), key=lambda v: v["position"]["z"])
    out, cards, slicers = [], [], []
    for x in visuals:
        v, p = x["visual"], x["position"]
        box = f"left:{p['x']}px;top:{p['y']}px;width:{p['width']}px;height:{p['height']}px"
        o = v.get("objects", {})
        if v["visualType"] == "image":
            name = o["image"][0]["properties"]["sourceField"]["expr"]["Measure"]["Property"]
            cards.append(name)
            alt = H.escape(value(v["visualContainerObjects"]["general"][0]["properties"]["altText"]), quote=True)
            out.append(f"<div class=v style='{box}' data-card='{name}' ><img alt='{alt}'></div>")
        elif v["visualType"] == "advancedSlicerVisual":
            f = v["query"]["queryState"]["Values"]["projections"][0]["field"]["Column"]
            entity, column = f["Expression"]["SourceRef"]["Entity"], f["Property"]
            options = list(dict.fromkeys(r[(entity, column)] for r in TABLES[entity]))
            if entity != "Departures":
                options.sort()  # the native slicer sorts by value
            chosen = o.get("general")
            start = chosen and json.loads(chosen[0]["properties"]["filter"]["filter"]["Where"][0]["Condition"]["In"]["Values"][0][0]["Literal"]["Value"].replace("'", '"').rstrip("L"))
            layout = {k: int(number(e)) for k, e in o["layout"][0]["properties"].items()}
            css = f"--on:{color(o, 'fillCustom', 'fillColor', 'selection:selected')};--t:{color(o, 'value', 'fontColor', 'default')};--ot:{color(o, 'value', 'fontColor', 'selection:selected')};--r:{number(o['shapeCustomRectangle'][0]['properties']['rectangleRoundedCurve'])}px;gap:{layout['cellPadding']}px;grid-template-columns:repeat({layout['columnCount']},1fr);font-size:{number(o['value'][0]['properties']['fontSize']) * 4 / 3:.1f}px"
            if entity == "Theme":
                out.append(f"<div class='v slicer theme' style='{box};{css}'>" + "".join(f"<button>{i}</button>" for i in options) + "</div>")
                continue
            slicers.append({"key": [entity, column], "options": options, "start": start})
            out.append(f"<div class='v slicer' style='{box};{css}' data-slicer={len(slicers) - 1}>" + "".join(f"<button>{i}</button>" for i in options) + "</div>")
        elif v["visualType"] == "actionButton":
            c = v["visualContainerObjects"]
            out.append(f"<button class='v go' style='{box}' aria-label='{value(c['general'][0]['properties']['altText'])}' data-go='{value(c['visualLink'][0]['properties']['navigationSection'])}'></button>")
        else:
            out.append(f"<div class=v style='{box}' data-deck></div>")
    states = {}
    for combo in itertools.product(*[s["options"] + ([] if s["start"] is not None else [None]) for s in slicers]):
        f = {tuple(s["key"]): {c} for s, c in zip(slicers, combo) if c is not None}
        states[json.dumps(combo, separators=(",", ":"))] = [unquote(run(f"[{c}]", f).split(",", 1)[1]).replace(STYLE["Light"], MARK) for c in cards]
    shared, index = [], {}
    for k, s in states.items():  # store each distinct picture once
        states[k] = [index[x] if x in index else (shared.append(x), index.setdefault(x, len(shared) - 1))[1] for x in s]
    return {"id": id, "name": info["displayName"], "html": "".join(out), "slicers": slicers, "cards": cards, "states": states, "art": shared}


order = json.loads((root / "pages.json").read_text())["pageOrder"]
pages = [page(i) for i in order]
first = json.loads((root / order[0] / "page.json").read_text())
pkg = json.load(open(glob.glob("build/visuals/flightdeck/dist/resources/*.pbiviz.json")[0]))
plan = " ".join(f"{r[0]}:{round(100 * r[5] / r[4])}" for _, r in build.seats())
D = {d[0]: d for d in build.DEPARTURES}
rows = [[*c[:4], *D[c[1]][1:7], 0, plan, 0] for c in build.CONNECTIONS]
fonts = "".join(f"@font-face{{font-family:Selawik;font-weight:{w};src:url(data:font/ttf;base64,{base64.b64encode((Path(sys.argv[2]) / f'{f}.ttf').read_bytes()).decode()})}}" for f, w in (("selawk", 400), ("selawksb", 600), ("selawkb", 700))) if len(sys.argv) > 2 else ""
THEMED = "".join(f".t{i}{{" + "".join(f"--{k.replace(chr(32), chr(45)).lower()}:{v[i]};" for k, v in TILES.items()) + "}" for i in (0, 1))
Path(sys.argv[1]).write_text(f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Connections desk</title><style>{fonts}{pkg['content']['css']}
html,body{{margin:0;height:100%;overflow:hidden;background:{value(first['objects']['background'][0]['properties']['color']['solid']['color'])};font-family:'Segoe UI',Selawik,sans-serif}}
#app{{position:absolute;left:50%;top:50%;width:{first['width']}px;height:{first['height']}px;transform-origin:0 0}}.page{{position:absolute;inset:0;visibility:hidden}}.page.on{{visibility:visible}}.v{{position:absolute}}.v>img{{width:100%;height:100%;display:block}}
button{{font-family:'Segoe UI',Selawik,sans-serif;cursor:pointer;border:0;padding:0}}.go{{background:none;border-radius:12px}}.slicer{{display:grid}}.slicer button{{min-width:0;border-radius:var(--r);background:none;color:var(--t);font-size:1em;font-weight:600;white-space:nowrap}}.slicer button[aria-pressed=true]{{background:var(--on);color:var(--ot);font-weight:700}}button:focus-visible{{outline:3px solid #F2A01F;outline-offset:2px}}
#src{{position:absolute;right:16px;bottom:1px;font-size:10px;color:#7d949d}}{THEMED}</style>
<div id=app>{''.join(f'<section class=page data-page={p["id"]}>{p["html"]}</section>' for p in pages)}<div id=src>Browser preview of the generated report with synthetic data. Not opened in Power BI Desktop.</div></div>
<script>window.powerbi={{visuals:{{plugins:{{}}}}}}</script><script>{pkg['content']['js'].replace('</script', '<\\/script')}</script><script>
const P={js([{k: p[k] for k in ("id", "name", "slicers", "cards", "states", "art")} for p in pages])},ROWS={js(rows)},COLS={js([{"roles": {r: True}} for r in ["Inbound", "Departure", *build.DECK_ROLES, "Dark"]])};STYLE={js([STYLE[t] for t in THEMES])};let theme=0;window.log={{failed:[],finished:0}};const art=new Map(),url=(p,n)=>{{const k=p.id+n+theme;if(!art.has(k))art.set(k,URL.createObjectURL(new Blob([p.art[n].replace('{MARK}',STYLE[theme])],{{type:'image/svg+xml'}})));return art.get(k)}};
const host={{locale:'en-US',eventService:{{renderingStarted(){{}},renderingFinished(){{log.finished++}},renderingFailed(o,e){{log.failed.push(String(e))}}}},createSelectionManager:()=>({{select:async()=>{{}},showContextMenu(){{}}}}),createSelectionIdBuilder(){{const b={{withTable:()=>b,createSelectionId:()=>1}};return b}}}};
const deck=document.querySelector('[data-deck]');window.vis=powerbi.visuals.plugins[{js(pkg['visual']['guid'])}].create({{element:deck,host}});
P.forEach(p=>{{p.el=document.querySelector(`[data-page="${{p.id}}"]`);p.pick=p.slicers.map(s=>s.start);p.el.querySelectorAll('[data-slicer]').forEach((s,i)=>[...s.children].forEach((b,j)=>b.onclick=()=>{{const o=p.slicers[i];p.pick[i]=o.start===null&&p.pick[i]===o.options[j]?null:o.options[j];draw(p)}}))}});
function draw(p){{const s=p.states[JSON.stringify(p.pick)];p.el.querySelectorAll('[data-card]').forEach((e,i)=>{{const u=url(p,s[i]);if(e.at!==u){{e.at=u;e.firstChild.src=u}}}});p.el.querySelectorAll('[data-slicer]').forEach((x,i)=>[...x.children].forEach((b,j)=>b.setAttribute('aria-pressed',p.slicers[i].options[j]===p.pick[i])));
 if(p===P[0])vis.update({{type:2,viewport:{{width:deck.offsetWidth,height:deck.offsetHeight}},dataViews:[{{metadata:{{objects:{{look:{{style:'model'}}}}}},table:{{columns:COLS,rows:ROWS.filter(r=>r[1]===p.pick[0]).map(r=>r.map((v,i)=>i===10?p.pick[1]:i===12?theme:v))}}}}]}})}}
window.setTheme=n=>{{theme=n;document.getElementById('app').className='t'+n;document.body.style.background=n?'#07181E':'';document.querySelectorAll('.theme button').forEach(b=>b.setAttribute('aria-pressed',b.textContent===['Light','Dark'][n]));P.forEach(draw)}};document.querySelectorAll('.theme button').forEach(b=>b.onclick=()=>setTheme(b.textContent==='Dark'?1:0));window.go=id=>P.forEach(p=>p.el.classList.toggle('on',p.id===id||p.name===id));window.pick=(name,...v)=>{{const p=P.find(q=>q.name===name);p.pick=v;draw(p);go(name)}};document.querySelectorAll('.go').forEach(b=>b.onclick=()=>go(b.dataset.go));
function fit(){{const k=Math.min(innerWidth/{first['width']},innerHeight/{first['height']});document.getElementById('app').style.transform=`scale(${{k}}) translate(-50%,-50%)`}}addEventListener('resize',fit);fit();setTheme(0);go(P[0].id);</script>""" + (Path("demo/desk/tour.html").read_text() if "film" in sys.argv else ""))
