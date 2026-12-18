// Run a packaged visual in headless Chrome against a mock Power BI host. Usage: node harness.cjs <three|aircraft> <new.png> [list]
// This exercises the shipped bundle only. It does not prove behavior inside Power BI.
'use strict';
const fs = require('node:fs'), path = require('node:path'), os = require('node:os');
const { execFileSync } = require('node:child_process');
const [key, png, variant = ''] = process.argv.slice(2);
const res = path.join(__dirname, '../build/visuals', key, 'dist/resources');
const pkg = JSON.parse(fs.readFileSync(path.join(res, fs.readdirSync(res).find(f => f.endsWith('.pbiviz.json')))));
const single = key === 'aircraft';
const page = `<!doctype html><meta charset="utf-8"><style>body{margin:0}${pkg.content.css}</style><div id="v" style="width:1000px;height:560px"></div><pre id="log"></pre>
<script>window.onerror=m=>document.title='ERROR '+m;window.powerbi=window.powerbi||{visuals:{plugins:{}}};</script>
<script>${pkg.content.js.replace(/<\/script/gi, '<\\/script')}</script>
<script>
const events=[],picked=[];
const id=i=>({i,equals:o=>o.i===i});let chosen=[];
const host={eventService:{renderingStarted(){events.push('start')},renderingFinished(){events.push('done')},renderingFailed(o,e){events.push('fail '+e)}},
 hostCapabilities:{allowInteractions:true},colorPalette:{},persistProperties(){},
 createSelectionManager:()=>({select:async k=>{chosen=[k];picked.push(k.i);return chosen},clear:async()=>{chosen=[]},getSelectionIds:()=>chosen,registerOnSelectCallback(){}}),
 createSelectionIdBuilder(){let n;return{withCategory(c,i){n=i;return this},createSelectionId:()=>id(n)}}};
const el=document.getElementById('v');
const plugin=window.powerbi.visuals.plugins[${JSON.stringify(pkg.visual.guid)}];
const visual=plugin.create({element:el,host});
const names=['Casablanca','Rabat','Marrakech','Tangier','Fes','Agadir'],values=[92,61,74,38,45,57];
const view=v=>(${single} ? {metadata:{columns:[],objects:{motion:{auto:false}}},single:{value:v}} :
 {metadata:{columns:[],objects:{view:{listOnly:${variant === 'list'}}}},categorical:{categories:[{source:{displayName:'Site'},values:names}],values:[{source:{displayName:'Revenue (MAD m)'},values:v}]}});
const update=v=>visual.update({viewport:{width:1000,height:560},type:2,dataViews:v===null?[]:[view(v)]});
try{
 update(null);
 update(${single} ? '737-800|AT750|RAM-06' : values.slice().reverse());
 update(${single} ? '787-9|AT200|RAM-01' : values);
 ${single ? '' : "el.querySelectorAll('.entry')[1].click();"}
 const canvas=el.querySelector('canvas');
 document.title='OK '+JSON.stringify({events,picked,canvas:!!canvas,webgl:!!canvas&&!${single}&&!!canvas.getContext('webgl2'),flat:!!el.querySelector('.flat')});
}catch(e){document.title='ERROR '+e.stack}
</script>`;
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pbh-'));
const html = path.join(dir, 'h.html');
fs.writeFileSync(html, page);
const flags = ['--headless=new', '--no-first-run', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', `--user-data-dir=${dir}/p`, '--window-size=1000,660', '--timeout=4000'];
try {
  execFileSync('google-chrome', [...flags, `--screenshot=${path.resolve(png)}`, 'file://' + html], { stdio: 'ignore', timeout: 25000 });
  const dom = execFileSync('google-chrome', [...flags, '--dump-dom', 'file://' + html], { encoding: 'utf8', timeout: 25000, stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1 << 26 });
  const title = dom.match(/<title>([\s\S]*?)<\/title>/)?.[1] || 'ERROR no result';
  console.log(key, variant, title.replace(/&quot;/g, '"'));
  if (!title.startsWith('OK') || /fail/.test(title)) process.exitCode = 1;
} finally { fs.rmSync(dir, { recursive: true, force: true, maxRetries: 3 }); }
