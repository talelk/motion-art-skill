// Render a backdrop: an SVG or HTML scene drawn once, offline, then stored in the report as a PNG behind the pictures.
// Usage: node render_backdrop.cjs scene.svg|scene.html out.png [--width 1440 --height 900 --scale 2]
// A backdrop has none of the limits of a picture measure: no 32,767 characters, blur, glow, fog and raster art are welcome.
// Embed raster art as data URIs or relative paths beside the scene. Needs Chrome and playwright-core (PLAYWRIGHT_FROM).
// Keep motion and figures out of it: it never changes with a choice. See references/concept.md, "Layers of a living page".
'use strict';
const fs = require('node:fs'), path = require('node:path'), { launch, address } = require('./browser.cjs');
const args = process.argv.slice(2), opt = (k, d) => (args.includes(k) ? +args[args.indexOf(k) + 1] : d);
const [scene, target] = args;
if (!scene || !target) { console.error('Usage: node render_backdrop.cjs scene.svg|scene.html out.png [--width 1440 --height 900 --scale 2]'); process.exit(2); }
(async () => {
  const width = opt('--width', 1440), height = opt('--height', 900), scale = opt('--scale', 2);
  const browser = await launch(), errors = [];
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale });
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(address(path.resolve(scene)));
  await page.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode().catch(() => null))]));
  await page.screenshot({ path: target, clip: { x: 0, y: 0, width, height }, omitBackground: false });
  await browser.close();
  if (errors.length) throw Error(errors[0]);
  console.log(`Wrote ${target}: ${width * scale} x ${height * scale}, ${(fs.statSync(target).size / 1e6).toFixed(1)} MB`);
})().catch(e => { console.error('FAIL | ' + e.message); process.exit(1); });
