"""Draw a generated report in a browser: every panel is the SVG its DAX measure returns, computed by the simulator.

Native tables, charts, slicers and page tabs are stand-ins drawn by natives.py from the same JSON. It is a preview, not Power BI.
Run through a report: python3 report.py preview [font folder] [film]. The font folder holds Selawik (OFL), Microsoft's metric match for Segoe UI.
"""
import base64, html as H, itertools, json
from pathlib import Path
from urllib.parse import unquote

import daxsim
from natives import Draw, value

SKILL, TOUR = Path(__file__).resolve().parents[2], Path(__file__).with_name("tour.html")
NOTE = "Browser preview. Native tables, charts and buttons are stand-ins. Not opened in Power BI Desktop."
LIMIT = 32767  # longest text Power BI keeps from a measure


def tour(steps_file):
    """Film script from a JSON file: duration, cursor colour and steps [second, page, [choice], label of the control the pointer clicks]."""
    s = json.loads(Path(steps_file).read_text(encoding="utf-8"))
    return TOUR.read_text(encoding="utf-8").replace("/*STEPS*/[]", json.dumps(s["steps"], ensure_ascii=False)).replace("/*DURATION*/0", str(s["duration"])).replace("/*CURSOR*/", s["cursor"])


def render(b, project, out, title, locale="en-US", note=NOTE, font_folder=None, tour=None, packed=None, custom=None, by_page=True):
    """b: the model. project: the PBIP folder. tour: the script that tour() returns, or None.
    packed: {key: packaged .pbiviz.json}. custom: rows for each custom visual. by_page: one object per page instead of one for all."""
    project = Path(project)
    fmt = lambda v, f: daxsim.fmt(v, f, locale)
    root = project / f"{project.name}.Report/definition/pages"
    functions, rows = daxsim.parse_functions((SKILL / "assets/dax/functions.tmdl").read_text()), daxsim.tables(b)
    run = daxsim.Engine(functions, {k: v[0] for ms in b.MEASURES.values() for k, v in ms.items()} | {"UI Theme": '"x"'}, rows).run
    THEMES, MARK = ["Light", "Dark"], "@STYLE@"
    theme = lambda t: {("Theme", "Theme"): {t}}
    STYLE = {t: run("[Desk style]", theme(t)) for t in THEMES}
    js = lambda o: json.dumps(o).replace("<", "\\u003c")
    draw = Draw(run, fmt, rows, {k: v[1] for ms in b.MEASURES.values() for k, v in ms.items()})
    book = json.loads((root / "pages.json").read_text())
    order = [json.loads((root / i / "page.json").read_text()) for i in book["pageOrder"]]
    PACKED, longest = {}, {}
    for key, source in (packed or {}).items():
        pkg = json.loads(Path(source).read_text())
        PACKED[pkg["visual"]["guid"]] = (key, pkg["content"])

    def picture(name, f):
        uri = run(f"[{name}]", f)
        longest[name] = max(longest.get(name, 0), len(uri))
        return uri

    def page(info):
        visuals = sorted((json.loads(f.read_text()) for f in (root / info["name"]).glob("visuals/*/visual.json")), key=lambda v: v["position"]["z"])
        out, parts, slicers, names, scenes = [], [], [], {}, []
        apart = {(i["source"], i["target"]) for i in info.get("visualInteractions", [])}
        for x in visuals:
            v, p = x["visual"], x["position"]
            kind, box = v["visualType"], f"left:{p['x']}px;top:{p['y']}px;width:{p['width']}px;height:{p['height']}px"
            if kind == "pageNavigator":
                css, inner = draw.tabs(v, [o["displayName"] for o in order])
                out.append(f"<div class='v slicer tabs' style='{box};{css}'>{inner}</div>")
            elif kind == "advancedSlicerVisual":
                css, field, options, start = draw.slicer(v)
                buttons = "".join(f"<button>{i}</button>" for i in options)
                if field[0] == "Theme":
                    out.append(f"<div class='v slicer theme' style='{box};{css}'>{buttons}</div>")
                    continue
                names[x["name"]] = len(slicers)
                slicers.append({"key": field, "options": options, "start": start})
                out.append(f"<div class='v slicer' style='{box};{css}' data-slicer={len(slicers) - 1}>{buttons}</div>")
            elif kind in PACKED and "Scene" in v["query"]["queryState"]:  # one text measure drives the visual, and the pages share one scene
                look = H.escape(json.dumps({k: {n: value(x) for n, x in e[0]["properties"].items()} for k, e in v["objects"].items()}), quote=True)
                out.append(f"<div class=v style='{box}' data-scene={len(scenes)} data-kind='{PACKED[kind][0]}' data-objects='{look}'></div>")
                scenes.append(v["query"]["queryState"]["Scene"]["projections"][0]["field"]["Measure"]["Property"])
            elif kind in PACKED:
                out.append(f"<div class=v style='{box}' data-custom='{PACKED[kind][0]}' data-id='{info["displayName"] if by_page else PACKED[kind][0]}' data-objects='{H.escape(json.dumps({k: {n: value(x).replace("''", "'") for n, x in e[0]["properties"].items()} for k, e in v["objects"].items()}), quote=True)}'></div>")
            else:
                alt = H.escape(value(v["visualContainerObjects"]["general"][0]["properties"]["altText"]), quote=True)
                out.append(f"<div class='v {'native' if kind != 'image' else ''}' style='{box}' data-part={len(parts)} role=img aria-label='{alt}'></div>")
                parts.append((x["name"], v, p))
        states, shared, index = {}, [], {}

        def keep(item):  # store each distinct picture once
            k = json.dumps(item)
            if k not in index:
                index[k] = len(shared)
                shared.append(item)
            return index[k]
        art = lambda uri: keep(unquote(uri.split(",", 1)[1]).replace(STYLE["Light"], MARK).replace(STYLE["Dark"], MARK))
        done = {}
        for combo in itertools.product(*[s["options"] + ([] if s["start"] is not None else [None]) for s in slicers]):
            items = []
            for i, (name, v, p) in enumerate(parts):
                f = {s["key"]: {c} for j, (s, c) in enumerate(zip(slicers, combo)) if c is not None and not any((n, name) in apart for n, at in names.items() if at == j)}
                k = (i, str(f))
                if k not in done:
                    done[k] = art(picture(v["objects"]["image"][0]["properties"]["sourceField"]["expr"]["Measure"]["Property"], f)) if v["visualType"] == "image" else keep([getattr(draw, v["visualType"])(v, p["width"], p["height"], f | theme(t), art) for t in THEMES])
                items.append(done[k])
            for name in scenes:
                items.append(keep(run(f"[{name}]", {s["key"]: {c} for s, c in zip(slicers, combo) if c is not None})))
            states[json.dumps(combo, separators=(",", ":"), ensure_ascii=False)] = items
        return {"id": info["name"], "name": info["displayName"], "html": "".join(out), "slicers": [{**s, "key": list(s["key"])} for s in slicers], "states": states, "art": shared}

    pages = [page(i) for i in order]
    print("Page | visuals | pictures | redrawn by a choice | heaviest page state, characters")
    for info, p in zip(order, pages):
        files = [json.loads(f.read_text())["visual"] for f in (root / info["name"]).glob("visuals/*/visual.json")]
        seen = list(zip(*p["states"].values()))
        size = max(sum(len(p["art"][k]) for k in set(s) if isinstance(p["art"][k], str)) for s in p["states"].values())
        print(f"{info['displayName']} | {len(files)} | {sum(v['visualType'] == 'image' for v in files)} | {sum(len(set(c)) > 1 for c in seen)} of {len(seen)} | {size}" + (" | REVIEW: more than 14 visuals" if len(files) > 14 else ""))
    fonts = "".join(f"@font-face{{font-family:Selawik;font-weight:{w};src:url(data:font/ttf;base64,{base64.b64encode((Path(font_folder) / f'{f}.ttf').read_bytes()).decode()})}}" for f, w in (("selawk", 400), ("selawksb", 600), ("selawkb", 700))) if font_folder and (Path(font_folder) / "selawk.ttf").exists() else ""  # without the fonts the page uses the Segoe UI of the machine
    first = order[0]
    Path(out).write_text(f"""<!doctype html><html lang={locale[:2]}><meta charset=utf-8><meta name=viewport content="width=device-width"><title>{title}</title><style id=fonts>{fonts}</style><style>{''.join(c['css'] for _, c in PACKED.values())}
html,body{{margin:0;height:100%;overflow:hidden;background:{value(first['objects']['background'][0]['properties']['color']['solid']['color'])};font-family:'Segoe UI',Selawik,sans-serif}}body.dark{{background:#07181E}}
#app{{position:absolute;left:50%;top:50%;width:{first['width']}px;height:{first['height']}px;transform-origin:0 0}}.page{{position:absolute;inset:0;visibility:hidden}}.page.on{{visibility:visible}}.v{{position:absolute}}.v>img,.v>iframe,.cell>img,.cell>iframe{{width:100%;height:100%;display:block;border:0;pointer-events:none}}.cell{{display:inline-block;vertical-align:middle}}
button{{font-family:inherit;cursor:pointer;border:0;padding:0}}.slicer{{display:grid}}.slicer button{{min-width:0;border-radius:var(--r);background:none;color:var(--t);font-size:1em;font-weight:600;white-space:nowrap;transition:background .2s,color .2s}}.slicer button:hover{{background:var(--hv)}}.slicer button[aria-pressed=true]{{background:var(--on);color:var(--ot)}}button:focus-visible{{outline:3px solid #F2A01F;outline-offset:2px}}
.native{{overflow:auto;scrollbar-width:thin;scrollbar-color:#7d949d transparent}}.native table{{width:100%;border-collapse:collapse;table-layout:fixed;white-space:nowrap}}.native th{{padding:5px 8px;font-weight:600;position:sticky;top:0;background:inherit;z-index:1}}.native td{{overflow:hidden;text-overflow:ellipsis;line-height:18px}}.native td:has(.cell){{line-height:0}}.native tbody tr:hover{{filter:brightness(.96)}}.native tr.off{{opacity:.45}}.pickable tbody tr{{cursor:pointer}}.native tfoot td{{font-weight:600}}
.grow{{transform-box:fill-box;transform-origin:50% 100%;animation:grow .5s ease-out both}}@keyframes grow{{from{{transform:scaleY(0)}}}}@media(prefers-reduced-motion:reduce){{.grow{{animation:none}}}}
#src{{position:absolute;right:16px;bottom:1px;font-size:10px;color:#7d949d}}</style>
<div id=app>{''.join(f'<section class=page data-page={p["id"]}>{p["html"]}</section>' for p in pages)}<div id=src dir=auto>{note}</div></div>
<script>window.powerbi={{visuals:{{plugins:{{}}}}}}</script>{''.join(f"<script>{c['js'].replace('</script', '<' + chr(92) + '/script')}</script>" for _, c in PACKED.values())}<script>
const P={js([{k: p[k] for k in ("id", "name", "slicers", "states", "art")} for p in pages])},DATA={js(custom or {})},GUID={js({k: g for g, (k, _) in PACKED.items()})},STYLE={js([STYLE[t] for t in THEMES])},FILM={js(bool(tour))};
let theme=0,here=P[0];window.log={{failed:[],finished:0}};window.vis={{}};
const fontCss=document.getElementById('fonts').textContent,host={{locale:'en-US',eventService:{{renderingStarted(){{}},renderingFinished(){{log.finished++}},renderingFailed(o,e){{log.failed.push(String(e))}}}},createSelectionManager:()=>({{select:async()=>{{}},clear:async()=>{{}},showContextMenu(){{}}}}),createSelectionIdBuilder(){{const b={{withTable:()=>b,createSelectionId:()=>1}};return b}}}};
// A new address each time, so the entrance motion starts again as it does when Power BI loads a new image.
function paint(box,svg){{svg=svg.replace('{MARK}',STYLE[theme]).replace('<style>','<style>'+(FILM?'':fontCss));if(FILM){{const f=document.createElement('iframe');f.ready=new Promise(ok=>f.onload=()=>f.contentDocument.fonts.ready.then(ok));f.srcdoc=`<style>${{fontCss}}body{{margin:0;overflow:hidden}}body>svg{{display:block;width:100%;height:100%}}</style>`+svg;box.replaceChildren(f);return}}
 const old=box.firstElementChild,u=URL.createObjectURL(new Blob([svg],{{type:'image/svg+xml'}})),i=old??box.appendChild(new Image());if(old)URL.revokeObjectURL(old.src);i.alt='';i.src=u}}
P.forEach(p=>{{p.el=document.querySelector(`[data-page="${{p.id}}"]`);p.pick=p.slicers.map(s=>s.start);p.el.querySelectorAll('[data-slicer]').forEach((s,i)=>[...s.children].forEach((b,j)=>b.onclick=()=>choose(p,i,p.slicers[i].options[j])))}});
function choose(p,i,v){{p.pick[i]=p.slicers[i].start===null&&p.pick[i]===v?null:v;draw(p)}}
function draw(p,again){{const s=p.states[JSON.stringify(p.pick)];
 p.el.querySelectorAll('[data-part]').forEach((e,i)=>{{const k=s[i]+'/'+theme;if(e.at===k&&!again)return;e.at=k;e.t=window.clock??0;const a=p.art[s[i]];if(typeof a==='string')return paint(e,a);e.innerHTML=a[theme];e.querySelectorAll('[data-art]').forEach(c=>paint(c,p.art[c.dataset.art]));
  const at=p.slicers.findIndex(q=>q.options.includes(e.querySelector('[data-row]')?.dataset.row));e.classList.toggle('pickable',at>=0);if(at>=0)e.querySelectorAll('[data-row]').forEach(r=>r.onclick=()=>choose(p,at,r.dataset.row))}});
 p.el.querySelectorAll('[data-slicer]').forEach((x,i)=>[...x.children].forEach((b,j)=>b.setAttribute('aria-pressed',p.slicers[i].options[j]===p.pick[i])));
 p.el.querySelectorAll('[data-scene]').forEach(e=>{{const s0=vis.scene??=(()=>{{const el=document.createElement('div');el.style.cssText='width:100%;height:100%';e.append(el);return{{el,v:powerbi.visuals.plugins[GUID[e.dataset.kind]].create({{element:el,host}})}}}})();e.append(s0.el);
  if(FILM)s0.v.time=window.clock??0;s0.v.update({{type:2,viewport:{{width:e.offsetWidth,height:e.offsetHeight}},dataViews:[{{metadata:{{objects:JSON.parse(e.dataset.objects)}},table:{{columns:[{{roles:{{Scene:true}}}}],rows:[[p.art[s[s.length-p.el.querySelectorAll('[data-scene]').length+ +e.dataset.scene]]]]}}}}]}})}});
 p.el.querySelectorAll('[data-custom]').forEach(e=>{{const k=e.dataset.custom,d=DATA[k],v=vis[e.dataset.id]??=powerbi.visuals.plugins[GUID[k]].create({{element:e,host}});
  const rows=k==='cabin'?d.rows.filter((r,i)=>d.keys[i].every((x,j)=>!p.pick[j]||p.pick[j]===x)).map((r,i)=>[r[0],r[1],r[2],i?null:d.plan,0]):d.rows.filter(r=>r[1]===p.pick[0]).map(r=>r.map((v,i)=>i===10?p.pick[1]:i===12?theme:v));
  v.update({{type:2,viewport:{{width:e.offsetWidth,height:e.offsetHeight}},dataViews:[{{metadata:{{objects:k==='cabin'?JSON.parse(e.dataset.objects):{{look:{{style:'model'}}}}}},table:{{columns:d.cols.map(r=>({{roles:{{[r]:true}}}})),rows}}}}]}})}})}}
window.go=id=>{{here=P.find(p=>p.id===id||p.name===id);P.forEach(p=>p.el.classList.toggle('on',p===here));document.querySelectorAll('[data-go]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.go===here.name));draw(here,true)}};document.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>go(b.dataset.go));
window.setTheme=n=>{{theme=n;document.body.className=n?'dark':'';document.querySelectorAll('.theme button').forEach(b=>b.setAttribute('aria-pressed',b.textContent===['Light','Dark'][n]));draw(here)}};document.querySelectorAll('.theme button').forEach(b=>b.onclick=()=>setTheme(b.textContent==='Dark'?1:0));
window.pick=(name,...v)=>{{const p=P.find(q=>q.name===name);p.pick=v;p===here?draw(p):go(name)}};
// Film: put every animation on the visible page at an exact time.
window.step=async t=>{{await Promise.all([...here.el.querySelectorAll('iframe')].map(f=>f.ready));const docs=[[document,null]];here.el.querySelectorAll('iframe').forEach(f=>docs.push([f.contentDocument,f.closest('.v')]));for(const[d,e]of docs){{for(const a of d.getAnimations()){{const v=e??a.effect.target.closest?.('.v');if(!v)continue;a.pause();a.currentTime=Math.max(0,(t-(v.t??0))*1000)}}if(e)for(const s of d.querySelectorAll('body>svg')){{s.pauseAnimations();s.setCurrentTime(Math.max(0,t-(e.t??0)))}}}}}};
function fit(){{const k=Math.min(innerWidth/{first['width']},innerHeight/{first['height']});document.getElementById('app').style.transform=`scale(${{k}}) translate(-50%,-50%)`}}addEventListener('resize',fit);fit();go({js(book["activePageName"])});setTheme(0);</script>""" + (tour or ""), encoding="utf-8")

    name, size = max(longest.items(), key=lambda x: x[1], default=("", 0))
    print(f"Wrote {out} | longest picture {size} characters, {name}")
    for note in sorted({f"NOTE | table {k!r} never shows {n} of its {t} rows: their measures are blank" for k, (n, t) in draw.hidden.items() if n}):
        print(note)
    if size > LIMIT:
        raise SystemExit(f"{name} passes {LIMIT} characters. Repeat shapes with <use> or split the picture")
