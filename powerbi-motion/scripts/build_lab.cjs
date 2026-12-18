// Assemble the local preview with no network requests or external dependencies.
const fs=require('node:fs'), path=require('node:path');
const dir=path.resolve(__dirname,'../assets/design');
const load=f=>fs.readFileSync(path.join(dir,f),'utf8');
const literal=f=>JSON.stringify(JSON.parse(load(f))).replace(/</g,'\\u003c');
const code=fs.readFileSync(path.join(__dirname,'design.cjs'),'utf8');
const html=load('lab.html').replace('/*EXTRACT*/',()=>code)
 .replace('/*BRANDS*/',()=>literal('brands.json')).replace('/*CATALOG*/',()=>literal('catalog.json'))
 .replace('/*FUNCTIONS*/',()=>JSON.stringify(fs.readFileSync(path.join(dir,'../dax/functions.tmdl'),'utf8')).replace(/</g,'\\u003c'));
if(!process.argv[2])throw Error('Supply a new .html output path');
fs.writeFileSync(process.argv[2],html,{flag:'wx'});
