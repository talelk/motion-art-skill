// Run packaged visuals in Chrome against a mock Power BI host, inside the same kind of sandboxed frame. Usage: node harness.cjs [visual ...] [--out folder]
// Each visual and each of its types gets no data, data, a filter and a new size. It must say it finished, show something, send no request and answer a click.
// This exercises the shipped bundle. Only Power BI shows how it behaves there.
'use strict';
const fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib');
process.env.PLAYWRIGHT_FROM ||= __dirname;
const root = path.resolve(__dirname, '..'), { launch } = require('../powerbi-motion/scripts/browser.cjs');
const manifest = require('../powerbi-motion/assets/studio/manifest.json');
const args = process.argv.slice(2), at = args.indexOf('--out'), out = path.resolve(at < 0 ? path.join(root, 'build/bench') : args.splice(at, 2)[1]);

const W = 960, H = 540, HOME = 'http://bench.localhost/'; // answered by the bench itself, so nothing leaves the machine
const table = (columns, rows, look = {}) => ({ look, columns, rows });
const FLOWS = [['Port', 'Warehouse', 62], ['Port', 'Factory', 41], ['Warehouse', 'Shops', 48], ['Warehouse', 'Online', 22], ['Factory', 'Warehouse', 30], ['Factory', 'Export', 12]];
const LABELS = [['Casablanca', 92, 85], ['Rabat', 61, 70], ['Marrakech', 74, 72], ['Tangier', 38, 50], ['Fes', 45, 40], ['Agadir', 57, 60]];
const PLACES = [['Casablanca', 33.6, -7.6, 92], ['Rabat', 34, -6.8, 61], ['Marrakech', 31.6, -8, 74], ['Tangier', 35.8, -5.8, 38], ['Fes', 34, -5, 45], ['Agadir', 30.4, -9.6, 57]];
// What each type needs: the column count of Extra and the labels follow the comments in the sources.
const CHARTS = {
  sankey: FLOWS.map(f => [...f]), candlestick: Array.from({ length: 20 }, (_, i) => ['A', `2026-03-${String(i + 1).padStart(2, '0')}`, 50 + 8 * Math.sin(i / 3), 53 + 8 * Math.sin(i / 3), 44 + 8 * Math.sin(i / 3), 58 + 8 * Math.sin(i / 3)]),
  calendar: Array.from({ length: 90 }, (_, i) => ['A', new Date(Date.UTC(2026, 0, 1 + i)).toISOString().slice(0, 10), 20 + (i * 37) % 60]),
  other: ['North', 'South', 'East'].flatMap((g, i) => ['Food', 'Home', 'Garden', 'Sport'].map((l, j) => [g, l, 20 + (i * 17 + j * 29) % 60])),
};
const SAMPLES = {
  race: () => table(['Label', 'Value', 'Reference'], LABELS), signals: () => table(['Label', 'Value', 'Reference'], LABELS),
  ...Object.fromEntries(['chord', 'particles', 'topology', 'process'].map(k => [k, () => table(['Source', 'Target', 'Value'], FLOWS)])),
  charts: v => { const rows = CHARTS[v] ?? CHARTS.other; return table(['Group', 'Label', 'Value', ...Array(rows[0].length - 3).fill('Extra')], rows); },
  routes: () => table(['From', 'To', 'FromLat', 'FromLon', 'ToLat', 'ToLon', 'Value'], PLACES.slice(1).map(p => ['Casablanca', p[0], 33.6, -7.6, p[1], p[2], p[3]]).concat([['Casablanca', 'Paris', 33.6, -7.6, 48.9, 2.4, 80], ['Casablanca', 'Dakar', 33.6, -7.6, 14.7, -17.5, 40]])),
  places: () => table(['Place', 'Lat', 'Lon', 'Value'], PLACES),
  twin: () => table(['Object', 'Group', 'Value'], Array.from({ length: 24 }, (_, i) => [`Unit ${i + 1}`, `Row ${1 + (i >> 3)}`, (i * 37 % 100) / 100])),
  rive: () => table(['Value'], [[64]]), // it has no artwork of its own, so its message is the expected picture
  cabin: () => table(['Seat', 'Share', 'Revenue', 'Everything', 'Dark'], Array.from({ length: 180 }, (_, i) => [`${1 + (i / 6 | 0)}${'ABCDEF'[i % 6]}`, (i * 53 % 100) / 100, 4000 + i * 11, null, 0]), { look: { view: 'cabin' } }),
  flightdeck: () => table(['Inbound', 'Departure', 'People', 'MinutesShort', 'Booked', 'NextFlight', 'Buffer', 'Rebooking', 'HoldPerMinute', 'DelayPerPassenger', 'Hold', 'Dark', 'SeatPlan'], [['AT 701', 'AT 200', 12, 8, 210, 1440, 15, 420, 95, 1.2, 10, 0, '1A:80 1B:60'], ['AT 735', 'AT 200', 7, 18, 210, 1440, 15, 420, 95, 1.2, 10, 0, '1A:80 1B:60']]),
  three: () => ({ single: false, columns: ['Site', 'Metric'], rows: LABELS.map(l => l.slice(0, 2)), categorical: true }),
  aircraft: () => ({ value: ['737-800|AT750|RAM-06', '787-9|AT200|RAM-01'] }),
  keyrus: () => table(['Scene'], [['Mid-Market#Large accounts|computed|sky|93.6~Mid-Market|published|violet|57.5~EPM|published|orange|19.1']], { look: { view: 'brain' } }),
};

// Runs in the frame. It plays the part of Power BI.
function host(guid, el) {
  const log = { start: 0, done: 0, failed: [], picked: 0 }; let chosen = [];
  const id = key => ({ key, equals: o => o?.key === key, getKey: () => key, getSelector: () => ({}) });
  const shades = ['#0F766E', '#B45309', '#1D4ED8', '#9333EA', '#BE123C', '#4D7C0F'], seen = new Map();
  const api = {
    eventService: { renderingStarted() { log.start++; }, renderingFinished() { log.done++; }, renderingFailed(o, e) { log.done++; log.failed.push(String(e)); } },
    hostCapabilities: { allowInteractions: true }, locale: 'en-US', persistProperties() {}, launchUrl() {}, refreshHostData() {},
    colorPalette: { getColor: n => { if (!seen.has(n)) seen.set(n, shades[seen.size % 6]); return { value: seen.get(n) }; }, foreground: { value: '#111' }, background: { value: '#fff' }, isHighContrast: false },
    tooltipService: { enabled: () => true, show() {}, hide() {}, move() {} },
    createSelectionManager: () => ({ select: async k => { chosen = [].concat(k); log.picked++; return chosen; }, clear: async () => { chosen = []; return []; }, getSelectionIds: () => chosen, hasSelection: () => chosen.length > 0, registerOnSelectCallback() {}, showContextMenu: async () => {} }),
    createSelectionIdBuilder() { let k = ''; const b = { withCategory(c, i) { k = 'c' + i; return b; }, withTable(t, i) { k = 't' + i; return b; }, withMeasure() { return b; }, createSelectionId: () => id(k) }; return b; },
  };
  window.log = log; window.visual = window.powerbi.visuals.plugins[guid].create({ element: el, host: api });
  window.show = (data, width, height) => {
    el.style.width = width + 'px'; el.style.height = height + 'px';
    let views = [];
    if (data?.value !== undefined) views = [{ metadata: { columns: [], objects: { motion: { auto: false } } }, single: { value: data.value } }];
    else if (data?.categorical) views = [{ metadata: { columns: [], objects: {} }, categorical: { categories: [{ source: { displayName: data.columns[0] }, values: data.rows.map(r => r[0]) }], values: [{ source: { displayName: data.columns[1] }, values: data.rows.map(r => r[1]) }] } }];
    else if (data) views = [{ metadata: { columns: [], objects: { look: data.look?.look ?? data.look } }, table: { columns: data.columns.map(c => ({ displayName: c, roles: { [c]: true } })), rows: data.rows } }];
    window.visual.update({ type: 2, viewport: { width, height }, dataViews: views });
  };
}

// How many different colours a PNG holds, up to 60: an empty panel has one or two.
function colours(png) {
  let i = 8; const idat = []; let w, h, bpp;
  while (i < png.length) { const n = png.readUInt32BE(i), t = png.toString('latin1', i + 4, i + 8), d = png.subarray(i + 8, i + 8 + n); if (t === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); bpp = d[9] === 6 ? 4 : 3; } if (t === 'IDAT') idat.push(d); i += n + 12; }
  const raw = zlib.inflateSync(Buffer.concat(idat)), line = w * bpp, seen = new Set(); let up = Buffer.alloc(line);
  for (let y = 0; y < h && seen.size < 60; y++) {
    const f = raw[y * (line + 1)], row = Buffer.from(raw.subarray(y * (line + 1) + 1, (y + 1) * (line + 1)));
    for (let x = 0; x < line; x++) { const a = x >= bpp ? row[x - bpp] : 0, b = up[x], c = x >= bpp ? up[x - bpp] : 0, p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); row[x] = (row[x] + [0, a, b, (a + b) >> 1, pa <= pb && pa <= pc ? a : pb <= pc ? b : c][f]) & 255; }
    for (let x = 0; x < line; x += bpp * 3) seen.add((row[x] >> 3) << 10 | (row[x + 1] >> 3) << 5 | row[x + 2] >> 3);
    up = row;
  }
  return seen.size;
}

async function run(browser, key, variant) {
  const res = path.join(root, 'build/visuals', key, 'dist/resources'), file = fs.existsSync(res) && fs.readdirSync(res).find(f => f.endsWith('.pbiviz.json'));
  if (!file) return { problems: ['not packaged, run node build.cjs ' + key] };
  const pkg = JSON.parse(fs.readFileSync(path.join(res, file))), problems = [], requests = [];
  const context = await browser.newContext({ viewport: { width: W, height: H } }), page = await context.newPage(); page.setDefaultTimeout(20000);
  page.on('pageerror', e => problems.push('error: ' + e.message.split('\n')[0].slice(0, 140)));
  page.on('request', r => { if (/^(https?|wss?):/.test(r.url()) && r.url() !== HOME) requests.push(r.url()); });
  await context.route(/^https?:/, r => (r.request().url() === HOME ? r.fulfill({ contentType: 'text/html', body: '<!doctype html><style>body{margin:0}iframe{border:0;display:block}</style>' }) : r.abort()));
  const inner = `<!doctype html><meta charset=utf-8><style>html,body{margin:0;overflow:hidden;background:#fff}${pkg.content.css}</style><div id=v></div><script>window.powerbi={visuals:{plugins:{}}}</script><script>${pkg.content.js.replace(/<\/script/gi, '<\\/script')}</script>`;
  await page.goto(HOME);
  await page.evaluate(([doc, w, h]) => new Promise(ok => { const f = document.createElement('iframe'); f.setAttribute('sandbox', 'allow-scripts'); f.width = w; f.height = h; f.onload = ok; f.srcdoc = doc; document.body.append(f); }), [inner, W, H]);
  const frame = page.frames()[1], data = SAMPLES[key](variant);
  if (variant && data.look) data.look = { ...data.look, variant };
  const settle = async n => { try { await frame.waitForFunction(k => window.log.done >= k, n, { timeout: 15000 }); } catch { problems.push(`update ${n} never finished`); } };
  const take = async () => { await page.waitForTimeout(1600); return page.screenshot({ timeout: 20000 }); };
  let png = null, ms = 0, picked = 0;
  try {
    await frame.evaluate(`(${host})(${JSON.stringify(pkg.visual.guid)}, document.getElementById('v'))`);
    const show = (d, w = W, h = H) => frame.evaluate(([d, w, h]) => window.show(d, w, h), [d, w, h]);
    const full = data.value ? { value: data.value[0] } : data, less = data.value ? { value: data.value[1] } : { ...data, rows: data.rows.slice(0, Math.max(1, data.rows.length >> 1)) };
    await show(null); await settle(1);
    const began = Date.now(); await show(full); await settle(2); ms = Date.now() - began;
    png = await take();
    if (colours(png) < 6) problems.push('looks empty');
    for (let i = 0; i < 40 && !picked; i++) { await page.mouse.click(W * (.12 + .11 * (i % 8)), H * (.18 + .16 * (i >> 3))); await page.waitForTimeout(30); picked = await frame.evaluate(() => window.log.picked); }
    await show(less); await settle(3); await show(less, 420, 260); await settle(4);
    const log = await frame.evaluate(() => window.log); problems.push(...log.failed.map(f => 'failed: ' + f.slice(0, 140)));
    await frame.evaluate(() => window.visual.destroy?.());
  } catch (e) { problems.push(e.message.split('\n')[0].slice(0, 160)); }
  if (requests.length) problems.push(`asks the network for ${requests[0].slice(0, 80)}`);
  if (png) fs.writeFileSync(path.join(out, `${key}${variant ? '-' + variant : ''}.png`), png);
  await context.close();
  return { problems: [...new Set(problems)], ms, picked };
}

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const unknown = args.filter(k => !SAMPLES[k]); if (unknown.length) throw Error(`no visual named ${unknown.join(', ')}. Choose from ${Object.keys(SAMPLES).join(', ')}`);
  process.env.CHROME_ARGS ||= '--use-angle=vulkan --enable-gpu --ignore-gpu-blocklist --enable-features=Vulkan --enable-unsafe-swiftshader';
  const jobs = (args.length ? args : Object.keys(SAMPLES)).flatMap(k => (manifest[k]?.variants ?? ['']).map(v => [k, v])), browser = await launch(), lines = []; let bad = 0;
  await Promise.all(Array.from({ length: 4 }, async () => { for (let j; (j = jobs.shift()); ) { const r = await run(browser, ...j); if (r.problems.length) bad++; lines.push(`${r.problems.length ? 'LOOK' : 'ok  '} | ${j.filter(Boolean).join(' ')} | ${r.ms ?? '-'} ms | ${r.picked ? 'click selects' : 'no click'}${r.problems.map(p => ' | ' + p).join('')}`); } }));
  await browser.close(); lines.sort().forEach(l => console.log(l)); console.log(`${lines.length} cases, ${bad} to look at, captures in ${out}`); process.exit(bad ? 1 : 0);
})().catch(e => { console.error('FAIL | ' + e.message); process.exit(1); });
