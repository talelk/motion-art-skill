// Compare the Flight Deck's own arithmetic with the numbers the DAX produces. Input: JSON from test_deck.py on stdin.
const path = require('node:path'), root = path.join(__dirname, '..'), esbuild = require(path.join(root, 'visuals/node_modules/esbuild'));
const load = f => { const m = { exports: {} }; new Function('module', 'exports', esbuild.buildSync({ entryPoints: [path.join(root, 'powerbi-motion/assets/flightdeck/src', f)], bundle: true, write: false, format: 'cjs', logLevel: 'error' }).outputFiles[0].text)(m, m.exports); return m.exports; };
const { read } = load('model.ts'), { outcome, best, HOLDS } = load('decision.ts'), input = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const deck = read({ columns: input.roles.map(r => ({ roles: { [r]: true } })), rows: input.rows });
console.log(JSON.stringify({ seats: deck.seats.length, departures: deck.departures.map(d => ({ name: d.name, best: best(d).hold, outcomes: HOLDS.map(h => outcome(d, h)) })), empty: typeof read({ columns: [], rows: [[1]] }), none: typeof read({ columns: input.roles.map(r => ({ roles: { [r]: true } })), rows: [] }) }));
