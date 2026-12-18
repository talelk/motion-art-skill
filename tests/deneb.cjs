// Validate each Deneb template, compile it, and render it to SVG with sample rows. Usage: node tests/deneb.cjs [output dir]
'use strict';
(async () => {
  const fs = require('node:fs'), path = require('node:path'), { pathToFileURL } = require('node:url'), mods = path.join(__dirname, '../visuals/node_modules');
  const load = p => import(pathToFileURL(path.join(mods, p))), { createRequire } = require('node:module'), need = createRequire(path.join(mods, 'x.js'));
  const entry = name => { const e = JSON.parse(fs.readFileSync(path.join(mods, name, 'package.json'))), x = e.exports?.['.'] ?? e.exports; return path.join(name, typeof x === 'string' ? x : x?.default ?? x?.import ?? e.module ?? e.main); };
  const vega = await load(entry('vega'));
  const vl = await load(entry('vega-lite')), Ajv = need('ajv'), formats = need('ajv-formats');
  const schema = await (await fetch('https://deneb-viz.github.io/schema/deneb-template-usermeta-v2.json')).json().catch(() => null);
  let check = null;
  if (schema) { const ajv = new (Ajv.default || Ajv)({ strict: false, allErrors: true }); (formats.default || formats)(ajv); try { check = ajv.compile(schema); } catch (e) { console.log('Deneb schema not usable here: ' + e.message.slice(0, 120)); } }
  const dir = path.join(__dirname, '../powerbi-motion/assets/deneb'), out = process.argv[2]; let bad = 0;
  for (const f of fs.readdirSync(dir)) {
    const spec = JSON.parse(fs.readFileSync(path.join(dir, f))), meta = spec.usermeta, fields = meta.datasets.dataset, issues = [];
    if (check && !check(meta)) issues.push(...check.errors.slice(0, 4).map(e => e.instancePath + ' ' + e.message));
    const used = new Set(JSON.stringify({ ...spec, usermeta: 0 }).match(/__dataset\.\d+__/g)), known = fields.map(x => x.key);
    for (const u of used) if (!known.includes(u)) issues.push('undeclared ' + u);
    for (const k of known) if (!used.has(k) && !(f === 'distribution.json' && k.includes('.0__'))) issues.push('unused ' + k);
    // Deneb replaces placeholders with field names on import. Do the same.
    let text = JSON.stringify({ ...spec, usermeta: undefined, width: 640, height: 320 }); fields.forEach(x => { text = text.split(x.key).join(x.name); });
    const texts = fields.filter(x => x.type === 'text'), rows = [];
    for (let i = 0; i < 24; i++) { const r = { __row__: i, __selected__: 'neutral' }; let d = i; fields.forEach((x, j) => { if (x.type === 'text') { r[x.name] = x.name[0] + (j === 0 ? i % 6 : Math.floor(i / 6) % 2); } else if (x.type === 'dateTime') r[x.name] = Date.UTC(2026, Math.floor(i / 6) + (fields.slice(0, j).some(y => y.type === 'dateTime') ? 2 : 0), 1 + i * (texts.length && f !== 'gantt.json' ? 0 : 2)); else r[x.name] = 40 + ((i * 37 + j * 23) % 60) - (f === 'variance.json' ? 70 : 0); }); rows.push(r); }
    const data = fields.length === 2 || (texts.length === 1 && !fields.some(x => x.type === 'dateTime')) || f === 'gantt.json' ? rows.slice(0, 6) : f === 'slope.json' ? rows.slice(0, 12) : rows;
    const warn = []; const logger = { level() { return this; }, warn(...a) { warn.push(a.join(' ')); return this; }, info() { return this; }, debug() { return this; }, error(...a) { warn.push(a.join(' ')); return this; } };
    try {
      const view = new vega.View(vega.parse(vl.compile(JSON.parse(text), { logger }).spec), { renderer: 'none' }).data('dataset', data); await view.runAsync();
      const svg = await view.toSVG(), marks = (svg.match(/aria-roledescription="(bar|rect mark|point|circle|line mark|tick|rule mark|area mark|text mark)"/g) || []).length;
      if (!marks) issues.push('no marks rendered');
      if (/NaN|undefined/.test(svg)) issues.push('NaN in output');
      if (out) { fs.mkdirSync(out, { recursive: true }); fs.writeFileSync(path.join(out, f.replace('json', 'svg')), svg); }
      console.log(`${issues.length || warn.length ? 'FAIL' : 'ok  '} ${f} ${marks} marks`);
    } catch (e) { issues.push(e.message); console.log('FAIL ' + f); }
    [...issues, ...warn].forEach(x => console.log('     ' + String(x).slice(0, 250))); bad += issues.length + warn.length;
  }
  console.log(check ? 'Checked against the published Deneb template schema.' : 'Deneb template schema was not available.');
  process.exitCode = bad ? 1 : 0;
})();
