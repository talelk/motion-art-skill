// Compile the skill's custom visual sources into importable .pbiviz files. Run: npm install && npm run build
'use strict';
const fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib');
const { spawn } = require('node:child_process');
const root = path.resolve(__dirname, '..');
const work = path.join(root, 'build/visuals'), out = path.join(root, 'build');

// Keep each GUID stable: Power BI treats a new GUID as a different visual.
const VISUALS = [
  { key: 'three', name: 'motionSites3D', label: 'Motion Sites 3D', guid: 'motionSites3D7C1E52A94B0D4F6E8A3350D1B9E7642F', description: 'Orbitable 3D comparison of up to twelve sites with a ranked list fallback.' },
  { key: 'aircraft', name: 'motionAircraft3D', label: 'Motion Aircraft 3D', guid: 'motionAircraft3D2F8B6D10C37E4A5991E4A7063CD85B1E', description: 'Schematic aircraft viewer driven by one flight key measure.' },
];

function icon() { // 20 x 20 solid PNG with a lighter bar chart
  const crcTable = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const crc = b => { let c = ~0 >>> 0; for (const x of b) c = crcTable[(c ^ x) & 255] ^ (c >>> 8); return (~c) >>> 0; };
  const chunk = (type, data) => { const body = Buffer.concat([Buffer.from(type), data]), o = Buffer.alloc(body.length + 8); o.writeUInt32BE(data.length); body.copy(o, 4); o.writeUInt32BE(crc(body), body.length + 4); return o; };
  const head = Buffer.alloc(13); head.writeUInt32BE(20, 0); head.writeUInt32BE(20, 4); head[8] = 8; head[9] = 2;
  const rows = [];
  for (let y = 0; y < 20; y++) { rows.push(0); for (let x = 0; x < 20; x++) { const bar = [12, 8, 4][Math.floor((x - 3) / 5)], on = x >= 3 && x < 18 && (x - 3) % 5 < 4 && y >= bar && y < 17; rows.push(...(on ? [70, 189, 156] : [17, 61, 62])); } }
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(Buffer.from(rows))), chunk('IEND', Buffer.alloc(0))]);
}

function build(v) {
  const dir = path.join(work, v.key);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.cpSync(path.join(root, 'powerbi-motion/assets', v.key), dir, { recursive: true });
  fs.mkdirSync(path.join(dir, 'assets'));
  fs.writeFileSync(path.join(dir, 'assets/icon.png'), icon());
  fs.symlinkSync(path.join(__dirname, 'node_modules'), path.join(dir, 'node_modules'));
  const json = (f, o) => fs.writeFileSync(path.join(dir, f), JSON.stringify(o, null, 2));
  const apiVersion = require('powerbi-visuals-api/package.json').version;
  json('package.json', { name: v.name.toLowerCase(), version: '1.0.0', private: true });
  json('tsconfig.json', { compilerOptions: { target: 'ES2022', module: 'ES2022', moduleResolution: 'node', lib: ['ES2022', 'DOM'], sourceMap: true, skipLibCheck: true, outDir: './.tmp/build/' }, files: ['./src/visual.ts'] });
  json('pbiviz.json', {
    visual: { name: v.name, displayName: v.label, guid: v.guid, visualClassName: 'Visual', version: '1.0.0.0', description: v.description, supportUrl: 'https://example.com/support', gitHubUrl: '' },
    apiVersion, author: { name: 'Power BI Motion', email: 'support@example.com' }, assets: { icon: 'assets/icon.png' },
    externalJS: null, style: 'style/visual.less', capabilities: 'capabilities.json', dependencies: null, stringResources: [],
  });
  return new Promise((resolve, reject) => {
    const p = spawn(process.execPath, [path.join(__dirname, 'node_modules/powerbi-visuals-tools/bin/pbiviz.js'), 'package', '--no-stats', '--resources', '--certification-fix'], { cwd: dir });
    let log = '';
    p.stdout.on('data', d => (log += d)); p.stderr.on('data', d => (log += d));
    p.on('close', code => {
      const made = fs.existsSync(path.join(dir, 'dist')) ? fs.readdirSync(path.join(dir, 'dist')).filter(f => f.endsWith('.pbiviz')) : [];
      console.log(`--- ${v.label}\n${log.trim()}`);
      if (code || made.length !== 1) return reject(Error(`${v.label} did not build`));
      fs.copyFileSync(path.join(dir, 'dist', made[0]), path.join(out, `${v.name}.pbiviz`));
      resolve();
    });
  });
}
fs.mkdirSync(work, { recursive: true });
Promise.allSettled(VISUALS.map(build)).then(r => r.forEach(x => { if (x.reason) { console.error(x.reason.message); process.exitCode = 1; } }));
