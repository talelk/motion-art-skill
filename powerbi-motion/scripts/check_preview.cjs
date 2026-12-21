// Look at every page of a browser preview: page errors, text over text, text outside its picture or the page, a hero that no choice changes, and one capture per state.
// Usage: node check_preview.cjs preview.html out-folder [--states 12] [--flat]
// Adds one state per page in the dark theme, and one per drawer.
// --flat leaves custom visuals out: 3D scenes are slow without a graphics card, and only the SVG and native text is measured anyway.
// Needs Chrome and playwright-core (found through PLAYWRIGHT_FROM, a folder that has node_modules). Use a preview built without the word film.
'use strict';
const path = require('node:path'), fs = require('node:fs'), { launch, address } = require('./browser.cjs');
const args = process.argv.slice(2), [file, out] = args, limit = args.includes('--states') ? +args[args.indexOf('--states') + 1] : 12;
if (!file || !out) { console.error('Usage: node check_preview.cjs preview.html out-folder [--states 12]'); process.exit(2); }

// Runs before the page. Every custom visual becomes an empty one.
function flatten() {
  let held; const empty = { create: () => ({ update() {} }) };
  Object.defineProperty(window, 'powerbi', { get: () => held, set: v => { v.visuals.plugins = new Proxy({}, { get: () => empty, set: () => true }); held = v; } });
}
// Runs in the page. Pictures become live SVG in shadow roots, so their text can be measured at its final place.
function prepare() {
  window.paint = (box, svg) => {
    const host = document.createElement('div'); host.style.cssText = 'width:100%;height:100%;pointer-events:none';
    const root = host.attachShadow({ mode: 'open' }); root.innerHTML = '<style>:host{display:block}svg{display:block;width:100%;height:100%}</style>' + svg.replace('@STYLE@', STYLE[theme]);
    box.replaceChildren(host);
  };
}
function measure() {
  const roots = [document, ...[...here.el.querySelectorAll('*')].map(e => e.shadowRoot).filter(Boolean)];
  for (const root of roots) for (const a of root.getAnimations()) { const t = a.effect.getComputedTiming(); if (Number.isFinite(t.endTime)) a.finish(); else a.pause(); }
  const texts = [], problems = [], app = document.getElementById('app'), at = app.getBoundingClientRect(), k = at.width / app.offsetWidth;
  const shown = e => { for (; e && e.nodeType === 1; e = e.parentElement) { const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < .15) return false; } return true; };
  for (const part of here.el.querySelectorAll('[data-part]')) {
    if (part.classList.contains('off')) continue;
    const drawn = [...[...part.querySelectorAll('*')].flatMap(h => h.shadowRoot ? [...h.shadowRoot.querySelectorAll('text')] : []), ...part.querySelectorAll('svg text')]; // pictures, then the axes of native charts
    for (const t of drawn) {
      const words = t.textContent.trim(); if (!words || !shown(t)) continue;
      const r = t.getBoundingClientRect(), b = part.getBoundingClientRect(), m = t.getScreenCTM(); if (!r.width || Math.abs(m.b) > .01) continue; // turned text has no useful box
      const size = parseFloat(getComputedStyle(t).fontSize) * m.a, slack = Math.max(0, (r.height - size * .72) / 2); // keep the height of the letters, not of the line
      const box = { words, over: !!part.dataset.layer, l: r.left, r: r.right, t: r.top + slack, b: r.bottom - slack };
      const pane = t.closest('[data-window]'); // a strip that rolls behind a window, as in a meter: only the window shows
      if (pane) { const [x, y, w, h] = pane.dataset.window.split(' ').map(Number), c = pane.getScreenCTM(); Object.assign(box, { words: `${words.slice(0, 1)}… (strip)`, l: c.e + x * c.a, r: c.e + (x + w) * c.a, t: c.f + y * c.d, b: c.f + (y + h) * c.d }); }
      texts.push(box);
      if (r.left < b.left - 1 || r.right > b.right + 1 || box.t < b.top - 1 || box.b > b.bottom + 1) problems.push(`CLIPPED "${words}"`);
      if (r.right > at.right + 1 || r.left < at.left - 1) problems.push(`OFF PAGE "${words}"`);
    }
    for (const c of part.querySelectorAll('td,th')) if (c.scrollWidth > c.clientWidth + 1 && c.textContent.trim()) problems.push(`CUT CELL "${c.textContent.trim()}"`);
  }
  for (const c of here.el.querySelectorAll('.slicer button')) if (c.scrollWidth > c.clientWidth + 1) problems.push(`CUT BUTTON "${c.textContent.trim()}"`);
  texts.forEach((a, i) => texts.slice(i + 1).forEach(b => { if (a.over !== b.over) return; // a drawer covers the page on purpose
    const w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.b, b.b) - Math.max(a.t, b.t); if (w > 1.5 * k && h > 1.5 * k) problems.push(`OVERLAP "${a.words}" and "${b.words}" by ${(w / k).toFixed(0)} x ${(h / k).toFixed(0)}`); }));
  return { texts: texts.length, problems: [...new Set(problems)] };
}
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await launch();
  const open = async o => { const p = await browser.newPage(o); if (args.includes('--flat')) await p.addInitScript(flatten); return p; };
  const first = await open(); await first.goto(address(file));
  // The first state, the last one, and others spread between them.
  const jobs = await first.evaluate(limit => P.flatMap(p => { const keys = Object.keys(p.states), n = Math.min(limit, keys.length), start = JSON.stringify(p.pick); return [...new Set([start, ...Array.from({ length: n }, (_, i) => keys[Math.round(i * (keys.length - 1) / Math.max(1, n - 1))])])].map((c, i) => [p.name, c, i]).concat(p.el.querySelector('.theme') ? [[p.name, start, 'dark', true]] : [],
    Object.keys(MARKS).filter(m => Object.entries(MARKS[m]).some(([v, on]) => on && p.el.querySelector(`[data-v="${v}"]`))).map((m, i) => [p.name, start, `drawer${i || ''}`, false, m])); }), limit);
  // On a page that has choices, a picture of a fifth of the page or more must change with one of them: a hero that never answers is decoration.
  const still = await first.evaluate(() => P.filter(p => Object.keys(p.states).length > 1).flatMap(p => {
    const area = 1440 * 900, size = e => parseFloat(e.style.width) * parseFloat(e.style.height); // hidden pages have no layout box
    if ([...p.el.querySelectorAll('[data-custom],[data-scene]')].some(e => size(e) >= .2 * area)) return []; // a custom visual lives on its own
    const parts = [...p.el.querySelectorAll('[data-part]:not(.native):not([data-layer])')].filter(e => size(e) >= .2 * area && size(e) < .95 * area);
    if (!parts.length) return [];
    const answers = parts.some(e => new Set(Object.values(p.states).map(s => s[+e.dataset.part])).size > 1); // a still ground under a hero that moves is right
    return answers ? [] : [`${p.name} | STILL HERO: no large picture changes in any state. Make the hero answer the choice, see concept.md`];
  }));
  await first.close();
  let bad = still.length, texts = 0, next = 0; const lines = [...still];
  await Promise.all(Array.from({ length: Math.min(6, jobs.length) }, async () => {
    const page = await open({ viewport: { width: 1440, height: 900 } }), errors = []; page.on('pageerror', e => errors.push(e.message));
    await page.goto(address(file)); await page.evaluate(() => document.fonts.ready); await page.evaluate(prepare);
    while (next < jobs.length) {
      const [name, choice, i, dark, open] = jobs[next++]; errors.length = 0;
      await page.evaluate(([n, c, d, m]) => { document.querySelectorAll('[data-layer]').forEach(e => e.classList.add('off')); setTheme(d ? 1 : 0); go(n); pick(n, ...JSON.parse(c)); if (m) mark(m); }, [name, choice, dark, open]);
      await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
      const { texts: n, problems } = await page.evaluate(measure); texts += n;
      for (const p of [...errors.map(e => 'ERROR ' + e), ...problems]) { bad++; lines.push(`${name} ${choice}${dark ? ' dark' : ''}${open ? ' drawer' : ''} | ${p}`); }
      await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 120))))); // the finished marks reach the screen a moment later
      await page.screenshot({ path: path.join(out, `${jobs.findIndex(j => j[0] === name)}-${name.replace(/[^\p{L}\p{N}]+/gu, '-')}-${i}.png`) });
    }
  }));
  await browser.close();
  lines.sort().forEach(l => console.log(l));
  console.log(`${jobs.length} states | ${texts} texts measured | ${bad} to review | captures in ${out}`);
  process.exit(bad ? 1 : 0);
})().catch(e => { console.error('FAIL | ' + e.message); process.exit(1); });
