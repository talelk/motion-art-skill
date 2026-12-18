// Look at every page of a browser preview: page errors, text over text, text outside its picture or the page, and one capture per state.
// Usage: node check_preview.cjs preview.html out-folder [--states 12] [--flat]
// --flat leaves custom visuals out: 3D scenes are slow without a graphics card, and only the SVG and native text is measured anyway.
// Needs Chrome and playwright-core (found through PLAYWRIGHT_FROM, a folder that has node_modules). Use a preview built without the word film.
'use strict';
const path = require('node:path'), fs = require('node:fs'), { createRequire } = require('node:module');
const args = process.argv.slice(2), [file, out] = args, limit = args.includes('--states') ? +args[args.indexOf('--states') + 1] : 12;
if (!file || !out) { console.error('Usage: node check_preview.cjs preview.html out-folder [--states 12]'); process.exit(2); }
const { chromium } = createRequire(path.resolve(process.env.PLAYWRIGHT_FROM || process.cwd(), 'x.js'))('playwright-core');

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
    const drawn = [...[...part.querySelectorAll('*')].flatMap(h => h.shadowRoot ? [...h.shadowRoot.querySelectorAll('text')] : []), ...part.querySelectorAll('svg text')]; // pictures, then the axes of native charts
    for (const t of drawn) {
      const words = t.textContent.trim(); if (!words || !shown(t)) continue;
      const r = t.getBoundingClientRect(), b = part.getBoundingClientRect(), m = t.getScreenCTM(); if (!r.width || Math.abs(m.b) > .01) continue; // turned text has no useful box
      const size = parseFloat(getComputedStyle(t).fontSize) * m.a, slack = Math.max(0, (r.height - size * .72) / 2); // keep the height of the letters, not of the line
      const box = { words, l: r.left, r: r.right, t: r.top + slack, b: r.bottom - slack };
      texts.push(box);
      if (r.left < b.left - 1 || r.right > b.right + 1 || box.t < b.top - 1 || box.b > b.bottom + 1) problems.push(`CLIPPED "${words}"`);
      if (r.right > at.right + 1 || r.left < at.left - 1) problems.push(`OFF PAGE "${words}"`);
    }
    for (const c of part.querySelectorAll('td,th')) if (c.scrollWidth > c.clientWidth + 1 && c.textContent.trim()) problems.push(`CUT CELL "${c.textContent.trim()}"`);
  }
  for (const c of here.el.querySelectorAll('.slicer button')) if (c.scrollWidth > c.clientWidth + 1) problems.push(`CUT BUTTON "${c.textContent.trim()}"`);
  texts.forEach((a, i) => texts.slice(i + 1).forEach(b => { const w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.b, b.b) - Math.max(a.t, b.t); if (w > 1.5 * k && h > 1.5 * k) problems.push(`OVERLAP "${a.words}" and "${b.words}" by ${(w / k).toFixed(0)} x ${(h / k).toFixed(0)}`); }));
  return { texts: texts.length, problems: [...new Set(problems)] };
}
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: (process.env.CHROME_ARGS || '').split(' ').filter(Boolean) });
  const open = async o => { const p = await browser.newPage(o); if (args.includes('--flat')) await p.addInitScript(flatten); return p; };
  const first = await open(); await first.goto('file://' + path.resolve(file));
  // The first state, the last one, and others spread between them.
  const jobs = await first.evaluate(limit => P.flatMap(p => { const keys = Object.keys(p.states), n = Math.min(limit, keys.length), start = JSON.stringify(p.pick); return [...new Set([start, ...Array.from({ length: n }, (_, i) => keys[Math.round(i * (keys.length - 1) / Math.max(1, n - 1))])])].map((c, i) => [p.name, c, i]); }), limit);
  await first.close();
  let bad = 0, texts = 0, next = 0; const lines = [];
  await Promise.all(Array.from({ length: Math.min(6, jobs.length) }, async () => {
    const page = await open({ viewport: { width: 1440, height: 900 } }), errors = []; page.on('pageerror', e => errors.push(e.message));
    await page.goto('file://' + path.resolve(file)); await page.evaluate(() => document.fonts.ready); await page.evaluate(prepare);
    while (next < jobs.length) {
      const [name, choice, i] = jobs[next++]; errors.length = 0;
      await page.evaluate(([n, c]) => { go(n); pick(n, ...JSON.parse(c)); }, [name, choice]);
      await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
      const { texts: n, problems } = await page.evaluate(measure); texts += n;
      for (const p of [...errors.map(e => 'ERROR ' + e), ...problems]) { bad++; lines.push(`${name} ${choice} | ${p}`); }
      await page.screenshot({ path: path.join(out, `${jobs.findIndex(j => j[0] === name)}-${name.replace(/[^\p{L}\p{N}]+/gu, '-')}-${i}.png`) });
    }
  }));
  await browser.close();
  lines.sort().forEach(l => console.log(l));
  console.log(`${jobs.length} states | ${texts} texts measured | ${bad} to review | captures in ${out}`);
  process.exit(bad ? 1 : 0);
})().catch(e => { console.error('FAIL | ' + e.message); process.exit(1); });
