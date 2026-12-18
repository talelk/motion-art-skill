"""Wrap the packaged Flight Deck visual in a page with a small stand-in for the Power BI host.

Rows come from sample/build.py. Run from the repository root after visuals/build.cjs:
python3 demo/film/build.py output.html [film]   (film adds window.tour for make_video.cjs)
"""
import json,glob,sys
sys.path[:0]=['sample']; sys.dont_write_bytecode=True
import build
pkg=json.load(open(glob.glob('build/visuals/flightdeck/dist/resources/*.pbiviz.json')[0]))
D={d[0]:d for d in build.DEPARTURES}
plan=' '.join(f"{r[0]}:{round(100*r[5]/r[4])}" for _,r in build.seats())
rows=[[c[0],c[1],c[2],c[3],*D[c[1]][1:7],0,plan] for c in build.CONNECTIONS]
roles=["Inbound","Departure","People","MinutesShort","Booked","NextFlight","Buffer","Rebooking","HoldPerMinute","DelayPerPassenger","Hold","SeatPlan"]
js=lambda o: json.dumps(o).replace('<','\\u003c')
open(sys.argv[1],'w').write(f"""<!doctype html><meta charset=utf-8><title>Motion Flight Deck</title><style>html,body{{margin:0;height:100%;background:#0c2233;overflow:hidden}}{pkg['content']['css']}</style><div id=v></div><script>window.powerbi={{visuals:{{plugins:{{}}}}}};</script><script>{pkg['content']['js'].replace('</script','<\\/script')}</script><script>
window.log={{finished:0,failed:[],picked:[]}};const host={{locale:'en-US',eventService:{{renderingStarted(){{}},renderingFinished(){{log.finished++}},renderingFailed(o,e){{log.failed.push(e)}}}},createSelectionManager:()=>({{select:async i=>log.picked.push(i),showContextMenu(){{}}}}),createSelectionIdBuilder(){{let r;const b={{withTable(t,i){{r=i;return b}},createSelectionId:()=>r}};return b}}}};
window.vis=powerbi.visuals.plugins[{js(pkg['visual']['guid'])}].create({{element:document.getElementById('v'),host}});
window.rows={js(rows)};window.draw=(r=rows)=>vis.update({{type:2,viewport:{{width:innerWidth,height:innerHeight}},dataViews:r?[{{table:{{columns:{js([{"roles":{r:True}} for r in roles])},rows:r}}}}]:[]}});draw();addEventListener('resize',()=>draw());</script>""" + (open('demo/film/film.html').read() if 'film' in sys.argv[2:] else ''))
