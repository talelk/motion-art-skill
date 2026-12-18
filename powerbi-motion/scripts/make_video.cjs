// Video Generator: record a page that exposes window.tour = { duration, seek(seconds) } as an H.264 file.
// Usage: node make_video.cjs page.html new-video.mp4 [--fps 30] [--still seconds,seconds --out folder]
// Needs Chrome, ffmpeg and playwright-core (found through PLAYWRIGHT_FROM, a folder that has node_modules).
// For WebGL pages use --lanes 2 and CHROME_ARGS='--use-angle=vulkan --enable-gpu --ignore-gpu-blocklist'.
// Frames are rendered one by one, so motion is smooth on any machine. Label browser footage as a preview.
'use strict';
const path = require('node:path'), fs = require('node:fs'), { spawn } = require('node:child_process'), { createRequire } = require('node:module');
const args = process.argv.slice(2), opt = (k, d) => (args.includes(k) ? args[args.indexOf(k) + 1] : d);
const [page, target] = args;
if (!page || !target) { console.error('Usage: node make_video.cjs page.html new-video.mp4 [--fps 30]'); process.exit(2); }
const { chromium } = createRequire(path.resolve(process.env.PLAYWRIGHT_FROM || process.cwd(), 'x.js'))('playwright-core');
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: (process.env.CHROME_ARGS || '').split(' ').filter(Boolean) });
  const errors = [], open = async () => { const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', e => errors.push(e.message)); await p.goto('file://' + path.resolve(page)); await p.evaluate(() => document.fonts.ready); return p; };
  const shoot = async (p, t) => { await p.evaluate(s => window.tour.seek(s), t); return p.screenshot({ type: 'jpeg', quality: 93 }); };
  const stills = opt('--still');
  if (stills) { const p = await open(), dir = opt('--out', '.'); fs.mkdirSync(dir, { recursive: true }); for (const t of stills.split(',')) fs.writeFileSync(path.join(dir, `t${t}.jpg`), await shoot(p, +t)); await browser.close(); if (errors.length) throw Error(errors[0]); return; }
  if (fs.existsSync(target)) throw Error('Target exists: ' + target);
  const fps = +opt('--fps', 30), lanes = +opt('--lanes', 6), pages = await Promise.all(Array.from({ length: lanes }, open)), total = Math.round((await pages[0].evaluate(() => window.tour.duration)) * fps);
  const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', target], { stdio: ['pipe', 'inherit', 'inherit'] });
  const ended = new Promise((ok, no) => ff.on('close', c => (c ? no(Error('ffmpeg failed')) : ok())));
  const block = Math.ceil(total / lanes), files = []; // each lane renders one stretch in order, so seeking stays cheap
  const tmp = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'tour-'));
  await Promise.all(pages.map(async (p, l) => { for (let i = l * block; i < Math.min(total, (l + 1) * block); i++) { files[i] = path.join(tmp, i + '.jpg'); fs.writeFileSync(files[i], await shoot(p, i / fps)); } }));
  for (const f of files) if (!ff.stdin.write(fs.readFileSync(f))) await new Promise(r => ff.stdin.once('drain', r));
  ff.stdin.end();
  await ended; await browser.close(); fs.rmSync(tmp, { recursive: true, force: true });
  if (errors.length) throw Error('Page errors: ' + errors[0]);
  console.log(`Wrote ${target}: ${total} frames at ${fps} fps`);
})().catch(e => { console.error('FAIL | ' + e.message); process.exit(1); });
