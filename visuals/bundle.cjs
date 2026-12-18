// Bundle studio visuals with esbuild. The Power BI packager needs one file with no lazy chunks.
'use strict';
const path = require('node:path'), fs = require('node:fs'), esbuild = require('esbuild');
const studio = path.join(__dirname, '../powerbi-motion/assets/studio');
const manifest = JSON.parse(fs.readFileSync(path.join(studio, 'manifest.json'), 'utf8'));
const worker = {
  name: 'maplibre-worker',
  setup(b) {
    b.onResolve({ filter: /^maplibre-worker$/ }, () => ({ path: 'worker', namespace: 'mlw' }));
    b.onLoad({ filter: /.*/, namespace: 'mlw' }, async () => {
      const r = await esbuild.build({ entryPoints: [path.join(__dirname, 'node_modules/maplibre-gl/dist/maplibre-gl-worker.mjs')], bundle: true, write: false, format: 'iife', minify: true, target: 'es2022', logLevel: 'error' });
      return { contents: r.outputFiles[0].text, loader: 'text' };
    });
  },
};
const bundle = (key, outfile, extra = {}) => esbuild.build({
  entryPoints: [path.join(studio, 'visuals', key + '.ts')], outfile, bundle: true, format: 'esm', target: 'es2022', minify: true, legalComments: 'inline', charset: 'utf8',
  nodePaths: [path.join(__dirname, 'node_modules')], plugins: [worker], loader: { '.css': 'empty' }, define: { 'process.env.NODE_ENV': '"production"', global: 'globalThis' }, logLevel: 'error', tsconfigRaw: { compilerOptions: { target: 'ES2022', useDefineForClassFields: false } }, ...extra,
});
module.exports = { bundle, manifest, studio };
if (require.main === module) {
  const out = process.argv[2] || path.join(__dirname, '../build/bundles');
  Promise.all(Object.keys(manifest).map(k => bundle(k, path.join(out, k + '.js')).then(() => console.log(k, Math.round(fs.statSync(path.join(out, k + '.js')).size / 1024) + ' KB'), e => { console.error('FAIL', k, e.message.slice(0, 900)); process.exitCode = 1; })));
}
