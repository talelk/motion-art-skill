// The four shapes one cloud of light takes. A form gives every point a place, a normal, a colour and a signal.
import * as THREE from 'three';
import { LAND, POINTS } from './land';
import { units, type Item, type View } from './model';

export const N = 170200; // one point is 1,000 euros of the 170.2 million of the first half of 2026
export const C = { night: '#080A1E', sky: '#28C6FF', violet: '#8E56FF', orange: '#FF9810', red: '#FF2A55', ice: '#CFE9FF' };
export const TEXT: Record<string, string> = { sky: '#28C6FF', violet: '#B08CFF', orange: '#FF9810', red: '#FF6B84', ice: '#CFE9FF' };
export interface Tag { at: number[]; value: string; title: string; note: string; tint: string; name: string; dx?: number; dy?: number; normal?: number[]; small?: boolean }
export interface Dot { p: number[]; n?: number[]; c: THREE.Color; y?: number; s?: number; a?: number; k?: [number, number, number] }
export interface Cloud { n: number; P: Float32Array; N: Float32Array; T: Float32Array; K: Float32Array }
export interface Form { body: Cloud; extras: Cloud[]; groups: string[]; tags: Tag[]; at: number[]; rot: number[]; spin: number; face?: (pick: string) => number[] }

let state = 7;
const rnd = () => ((state = (state * 1664525 + 1013904223) >>> 0) / 4294967296), gauss = () => (rnd() + rnd() + rnd() + rnd() - 2) * .9;
const hue = (() => { const kept: Record<string, THREE.Color> = {}; return (c: string) => (kept[c] ??= new THREE.Color(c)).clone(); })();
const hash = (x: number, y: number, z: number) => { let h = (x * 374761393 + y * 668265263 + z * 1274126177) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 2147483648 - 1; };
const fade = (t: number) => t * t * t * (t * (t * 6 - 15) + 10), mix = (a: number, b: number, t: number) => a + (b - a) * t;
function noise(x: number, y: number, z: number) { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), u = fade(x - i), v = fade(y - j), w = fade(z - k); return mix(mix(mix(hash(i, j, k), hash(i + 1, j, k), u), mix(hash(i, j + 1, k), hash(i + 1, j + 1, k), u), v), mix(mix(hash(i, j, k + 1), hash(i + 1, j, k + 1), u), mix(hash(i, j + 1, k + 1), hash(i + 1, j + 1, k + 1), u), v), w); }
export const sm = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const fr = (v: number) => Math.abs(v).toFixed(1).replace('.', ','), sign = (v: number) => (v < 0 ? '\u2212' : '+') + fr(v);

export function cloud(n: number, fill: (i: number) => Dot): Cloud {
  const o = { n, P: new Float32Array(n * 4), N: new Float32Array(n * 4), T: new Float32Array(n * 4), K: new Float32Array(n * 4) };
  for (let i = 0, j = 0; i < n; i++, j += 4) { const d = fill(i), m = d.n, k = d.k; o.P[j] = d.p[0]; o.P[j + 1] = d.p[1]; o.P[j + 2] = d.p[2]; o.P[j + 3] = d.s ?? 1; if (m) { o.N[j] = m[0]; o.N[j + 1] = m[1]; o.N[j + 2] = m[2]; } o.N[j + 3] = d.a ?? 1; o.T[j] = d.c.r; o.T[j + 1] = d.c.g; o.T[j + 2] = d.c.b; o.T[j + 3] = d.y ?? 1; if (k) { o.K[j] = k[0]; o.K[j + 1] = k[1]; o.K[j + 2] = k[2]; } }
  return o;
}
/** Raw data before anyone has ordered it. */
export function raw(): Form { state = 3; return { body: cloud(N, () => ({ p: [gauss() * 7.5, gauss() * 3.6, gauss() * 4], c: hue([C.sky, C.sky, C.violet, C.ice, C.orange][Math.floor(rnd() * 5)]), s: .5, a: .22, y: .8 })), extras: [], groups: [''], tags: [], at: [0, 0, 0], rot: [0, 0, 0], spin: 0 }; }
export const stars = () => { state = 11; return cloud(2400, () => ({ p: [gauss() * 11, gauss() * 5.5, gauss() * 6 - 4], c: hue(rnd() > .5 ? C.sky : C.violet), s: .4 + 1.5 * rnd() ** 6, a: .3 })); };

// 1. The brain. Its three regions hold exactly as many points as each activity has thousands of euros ----------
function fold(x: number, y: number, z: number) { const q = 1.5, a = noise(x * q + 5, y * q, z * q) * .55, b = noise(x * q, y * q + 9, z * q) * .55, s = 4.3; return sm(0, .3, Math.abs(noise((x + a) * s, (y + b) * s, (z + a - b) * s * .9) + .21 * noise(x * 8 + b, y * 8, z * 8 + a))); }
function cortex(dx: number, dy: number, dz: number, smooth = false) {
  const side = Math.abs(dz), low = sm(.1, -.35, dy), furrow = Math.exp(-(((dy + .3 - .34 * (.45 - dx)) / .06) ** 2)) * sm(.25, .6, side) * sm(-.35, -.05, dx) * sm(.97, .7, dx);
  const gap = Math.exp(-((dz / .06) ** 2)) * sm(-.3, .25, dy), h = smooth ? .5 : fold(dx * 1.25, dy, side * 1.1 + (dz > 0 ? 0 : 3)), lobe = Math.exp(-(((dx - .22) / .5) ** 2) - ((dy + .52) / .3) ** 2) * sm(.2, .6, side);
  const r = (1 + .1 * (h - .5)) * (1 - .2 * gap) * (1 - .1 * furrow), f = 1 - .16 * sm(.35, 1, dx) - .06 * sm(-.5, -1, dx);
  return { p: [dx * 2.65 * r, dy * 1.9 * r * (1 - .46 * low) * f - lobe * .42 + .1, dz * 1.95 * r * f * (1 + .1 * lobe)], h: h * (1 - gap) * (1 - furrow) };
}
const onto = (x: number, y: number, z: number, smooth = false) => { const l = Math.hypot(x, y, z) || 1; return cortex(x / l, y / l, z / l, smooth).p; };
function brain(items: Item[]): Form {
  state = 7; const small = 20200, n = N - small, share = units(items.map(i => i.values[0] * 1000)), tint = items.map(i => i.kind), e = .012;
  const pts = Array.from({ length: n }, (_, i) => { const y = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - y * y), t = i * 2.399963229, d = [r * Math.cos(t), y, r * Math.sin(t)], o = cortex(d[0], d[1], d[2]); return { d, ...o, key: o.p[0] + .9 * noise(o.p[0] * .9, o.p[1] * .9 + 4, o.p[2] * .9) + .25 * o.p[1] + gauss() * .16 }; }).sort((a, b) => a.key - b.key);
  const body = cloud(N, i => {
    if (i < small) { const y = 1 - 2 * (i + .5) / small, r = Math.sqrt(1 - y * y), t = i * 2.399963, d = [r * Math.cos(t), y, r * Math.sin(t)], w = .5 + .5 * Math.sin(y * 34 + 1.5 * noise(d[0] * 2, y * 2, d[2] * 2)), k = 1 + .05 * w; return { p: [-1.62 + d[0] * .92 * k, -1.12 + y * .62 * k, d[2] * 1.25 * k], n: d, c: hue(C[tint[0]]), y: .25 + .75 * w, s: .6, a: .6, k: [0, 0, 1] }; }
    const { d, p, h } = pts[i - small], g = i < share[0] ? 0 : i < share[0] + share[1] ? 1 : 2, ux = Math.abs(d[1]) < .9 ? [-d[2], 0, d[0]] : [1, 0, 0], lu = Math.hypot(...ux), u = ux.map(v => v / lu), v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]];
    const A = onto(d[0] + u[0] * e, d[1] + u[1] * e, d[2] + u[2] * e).map((x, k) => x - p[k]), B = onto(d[0] + v[0] * e, d[1] + v[1] * e, d[2] + v[2] * e).map((x, k) => x - p[k]); let m = [A[1] * B[2] - A[2] * B[1], A[2] * B[0] - A[0] * B[2], A[0] * B[1] - A[1] * B[0]]; const l = (Math.hypot(...m) || 1) * (m[0] * d[0] + m[1] * d[1] + m[2] * d[2] < 0 ? -1 : 1); m = m.map(x => x / l);
    return { p: p.map(x => x + (rnd() - .5) * .012), n: m, c: hue(C[tint[g]]).lerp(hue(C.ice), .12 * rnd()), y: h, s: .55 + .5 * rnd() ** 3, a: .62, k: [0, 0, g + 1] };
  });
  const stem = cloud(150 * 170, i => { const f = Math.floor(i / 170), t = (i % 170 + rnd()) / 170, a = f * 2.39996, r = .04 + .3 * Math.sqrt((f % 37) / 37), w = Math.pow(1 - t, 2.2); return { p: [-.5 + Math.cos(a) * (r + w * 5.5 * (f % 7 / 7 + .3)), -1.05 - (1 - t) * 2.9, Math.sin(a) * (r + w * 3.2)], c: hue(f % 5 ? C.sky : C.violet), s: .42, a: .42 * sm(0, .3, t), k: [t * 1.5 + Math.abs(hash(f, 2, 2)), .9, 0] }; });
  const arcs = cloud(30 * 420, i => { const f = Math.floor(i / 420), q = (k: number) => { const y = .95 - 1.25 * Math.abs(hash(f, k, 1)), t = hash(f, k, 2) * Math.PI, r = Math.sqrt(1 - y * y); return [r * Math.cos(t), y, r * Math.sin(t)]; }, a = q(1), b = q(2), u = (i % 420) / 420, m = a.map((x, k) => x * (1 - u) + b[k] * u), l = Math.hypot(...m) || 1, o = onto(m[0], m[1], m[2], true), up = 1.05 + .2 * Math.sin(Math.PI * u) * (.5 + .5 * Math.abs(hash(f, 5, 5))); return { p: o.map(x => x * up), n: m.map(x => x / l), c: hue(C.ice), s: .4, a: .2, k: [u + Math.abs(hash(f, 9, 9)), 1, 0] }; });
  const spot = [[-3.15, 1.55, 0], [.1, 2.42, 0], [3.35, 1.5, 0]];
  return { body, extras: [stem, arcs], groups: ['', ...items.map(i => i.name)], at: [.1, .42, .6], rot: [.14, -.42, 0], spin: .9, tags: items.map((it, i) => ({ at: spot[i], value: fr(it.values[0]) + ' M€', title: it.name, note: it.note, tint: TEXT[it.kind], name: it.name })) };
}

// 2. The stream. One filament is one million euros: what stays, what leaves, what is grown ---------------------
function flow(items: Item[]): Form {
  state = 5; const kind = (k: string) => items.filter(i => i.kind === k), stay = units(kind('base').map(i => i.values[0])), away = units(kind('out').map(i => Math.abs(i.values[0]))), grown = units(kind('in').flatMap(i => i.values.slice(1)));
  const count = [...stay, away[0], ...grown], names = ['', items.find(i => i.kind === 'base')!.name, kind('out')[0].name, kind('in')[0].name], group = [1, 1, 2, 3, 3], tint = [C.sky, C.violet, C.red, C.orange, C.orange], wide = [1.75, 1.2, .5, .3, .4], mid = [.95, -1.75, -3.1, 1, -1.75], list = count.flatMap((n, k) => Array.from({ length: n }, (_, i) => [k, i])), L = Math.floor(N / list.length);
  const body = cloud(N, j => {
    const f = Math.min(list.length - 1, Math.floor(j / L)), [k, i] = list[f], t = Math.min(1, (j - f * L + rnd()) / L), x = -6.2 + 12.6 * t, q = Math.sqrt((i + .5) / count[k]), w = Math.exp(-((x / 1.9) ** 2)), open = 1 - .72 * w, turn = i * 2.39996 + x * .34 * (k === 1 ? -1 : 1), hot = k > 1;
    let y = mid[k] * (1 - .62 * w) + Math.sin(turn) * q * wide[k] * open + noise(x * .35 + 4, f * .13, 2) * .28 * (1 - w), z = Math.cos(turn) * q * wide[k] * open * 1.1, a = 1;
    if (k === 2) { const o = sm(-1.6, 3.2, x); y -= o * 1.5 + o * q * .6 * Math.sin(i * 2.39996); z += o * 2; a = 1 - sm(1.6, 4.4, x); }
    if (k > 2) { const o = 1 - sm(-3.4, .6, x); y += (k === 3 ? 1.75 : -1.4) * o; z += o * 2.2; a = sm(-4.4, -1.6, x); }
    return { p: [x, y, z], c: hue(tint[k]), s: hot ? .66 : .46, a: (hot ? .95 : .3 + .22 * Math.abs(hash(f, 1, 8))) * a * sm(-6.2, -4.4, x) * sm(6.5, 5, x), k: [t * 1.6 + Math.abs(hash(f, 3, 3)), 1, group[k]] };
  });
  const tag = (it: Item, at: number[]): Tag => ({ at, value: sign(it.values[0]) + ' M€', title: it.name, note: it.note, tint: TEXT[it.kind === 'out' ? 'red' : 'orange'], name: it.name });
  return { body, extras: [], groups: names, at: [.1, .45, -2.6], rot: [.08, -.14, 0], spin: -.35, tags: [tag(kind('out')[0], [3.1, -3.35, 1.8]), tag(kind('in')[0], [-.9, 2.95, 1.5]), { at: [-5.5, 3.2, 0], value: fr(kind('base')[0].values[1]) + ' M€', title: '1er semestre 2025', note: '', tint: '#FFFFFF', name: '' }, { at: [4.9, 3.2, 0], value: fr(kind('base')[0].values[2]) + ' M€', title: '1er semestre 2026', note: '', tint: '#FFFFFF', name: '' }] };
}

// 3. The dotted globe of keyrus.com, a ray of light per region ------------------------------------------------
const R = 2.75, ball = (lat: number, lon: number, r: number) => { const p = lat * Math.PI / 180, l = lon * Math.PI / 180; return [Math.cos(p) * Math.sin(l) * r, Math.sin(p) * r, Math.cos(p) * Math.cos(l) * r]; };
function globe(items: Item[]): Form {
  state = 9; const bits = atob(LAND), spots: number[][] = []; for (let i = 0; i < POINTS; i++) if (bits.charCodeAt(i >> 3) >> (i & 7) & 1) spots.push(ball(Math.asin(1 - 2 * (i + .5) / POINTS) * 180 / Math.PI, (i * 137.50776405003785 + 180) % 360 - 180, 1));
  const ray = 2200, from = N - ray * items.length, high = (v: number) => .15 + Math.abs(v) * .085, shell = 30000;
  const body = cloud(N, i => {
    if (i >= from) { const z = Math.floor((i - from) / ray), [v, la, lo] = items[z].values, d = ball(la, lo, 1), t = ((i - from) % ray) / ray, tip = t > .995; return { p: d.map(x => x * (R + t * high(v)) + gauss() * .03 * (1 - t * .6)), n: d, c: hue(v < 0 ? C.red : C.orange), s: tip ? 2.6 : .5, a: .55 - .2 * t, k: [t * 1.2 + z * .3, .35, z + 1] }; }
    if (i < spots.length) { const n = spots[i]; return { p: n.map(x => x * R), n, c: hue(C.sky).lerp(hue(C.violet), sm(-1, 1, n[0] + n[1] * .5)), y: .85 + .25 * rnd(), s: 1.15, a: .9 }; }
    if (i < spots.length + shell) { const y = rnd() * 2 - 1, t = rnd() * 6.283, r = Math.sqrt(1 - y * y), n = [r * Math.cos(t), y, r * Math.sin(t)]; return { p: n.map(x => x * R * .995), n, c: hue('#2A4FD0'), y: .5, s: .4, a: .34 }; }
    const n = spots[i % spots.length]; return { p: n.map(x => x * R * .99), n, c: hue(C.sky), y: .6, s: .3, a: .012 }; // these settle into the land dots
  });
  const paris = ball(48.8, 2.3, R), arcs = items.map((it, z) => { const q = ball(it.values[1], it.values[2], R), m = paris.map((x, k) => x + q[k]), l = Math.hypot(...m), far = Math.hypot(...paris.map((x, k) => x - q[k])); return far < .4 ? null : cloud(900, i => { const u = i / 900, p = paris.map((x, k) => (1 - u) ** 2 * x + 2 * u * (1 - u) * m[k] / l * (R + far * .45) + u * u * q[k]), h = Math.hypot(...p); return { p, n: p.map(x => x / h), c: hue(C.ice), s: .5, a: .24, k: [u * 1.5 + z * .3, 1, z + 1] }; }); }).filter(Boolean) as Cloud[];
  return { body, extras: arcs, groups: ['', ...items.map(i => i.name)], at: [0, -.12, -.6], rot: [0, 0, 0], spin: -2.2, face: pick => { const z = items.find(i => i.name === pick); return z ? [z.values[1] * .7, z.values[2]] : [25, -12]; },
    tags: items.map(it => { const [v, la, lo, dx, dy] = it.values, d = ball(la, lo, 1); return { at: d.map(x => x * (R + high(v))), normal: d, value: sign(v) + ' %', title: it.name, note: '', tint: TEXT[v < 0 ? 'red' : 'orange'], name: it.name, dx, dy, small: true }; }) };
}

// 4. The signal. Its height is the running result, from operating to net --------------------------------------
function signal(items: Item[], pick: string): Form {
  state = 13; const aside = pick === 'Hors plus-value', U = .225, ink: Record<string, string> = { base: C.sky, gain: C.violet, cost: '#5F8DFF', net: C.orange }, halves = [...new Set(items.map(i => i.note))], total = items.length, gap = 1, step = (12.4 - gap * (halves.length - 1)) / total;
  const runs = halves.map((h, j) => { const list = items.filter(i => i.note === h), x0 = -6.2 + items.filter(i => halves.indexOf(i.note) < j).length * step + j * gap; return { h, list, x0, x1: x0 + list.length * step, level: list.map(i => (aside ? i.values[3] : i.values[1])) }; });
  const at = (r: typeof runs[0], x: number) => { const s = Math.min(r.list.length - .001, Math.max(0, (x - r.x0) / step)), i = Math.floor(s), f = s - i, prev = i ? r.level[i - 1] : 0, k = i ? sm(0, .42, f) : sm(0, .3, f), net = r.list[i].kind === 'net', end = net ? r.level[i] : r.level[i], c = hue(i ? ink[r.list[i - 1].kind] : ink[r.list[0].kind]).lerp(hue(net && end < 0 ? C.red : ink[r.list[i].kind]), k); return { v: prev + (end - prev) * k, c }; };
  const line = 34000, plane = 14000, share = runs.map(r => r.list.length / total);
  const body = cloud(N, i => {
    if (i < plane) { const gx = i % 200, gz = Math.floor(i / 200); return { p: [-6.8 + gx * .068, 0, -2.2 + gz * .063], c: hue('#3C63D8'), s: .42, a: .3 * sm(0, .15, gx / 200) * sm(1, .85, gx / 200), k: [gx / 80 + gz * .013, .12, 0] }; }
    const r = rnd() < share[0] ? runs[0] : runs[runs.length - 1], on = i < plane + line, strand = Math.floor(rnd() * 90 * r.list.length) / (90 * r.list.length), u = on ? rnd() : strand, x = r.x0 + u * (r.x1 - r.x0 - .02), { v, c } = at(r, x), wave = Math.sin(x * 1.35) * .55 + noise(x * .9, 3, 1) * .5, edge = sm(0, .02, u) * sm(1, .98, u);
    if (on) { const lane = Math.floor(rnd() * 9) - 4, z = wave + lane * .075; return { p: [x, v * U + gauss() * .014 + lane * .006, z], c: c.lerp(hue(C.ice), .06), s: .55, a: .2 * edge, k: [u * 1.3 + lane * .09 + r.x0, .9, 0] }; }
    const t = rnd(), depth = Math.pow(t, .55); return { p: [x + gauss() * .006, v * U * depth, wave + (1 - depth) * .5 + noise(x * 2, depth * 2, 4) * .1], c, s: .46, a: (.14 + .62 * Math.pow(depth, 1.7)) * (.45 + .75 * Math.abs(hash(Math.round(strand * 5000), 4, 4))) * edge, k: [depth * .8 + Math.abs(hash(Math.round(strand * 5000), 8, 8)), .22, 0] };
  });
  const tags: Tag[] = runs.flatMap(r => r.list.map((it, i) => { const v = r.level[i], total = it.kind === 'net' || it.kind === 'base', gone = it.kind === 'gain' && aside, x = r.x0 + (i + .62) * step, low = v < 0 && it.kind !== 'base'; return { at: [x, v * U, Math.sin(x * 1.35) * .55], value: gone ? 'mise à part' : total ? (v < 0 ? '\u2212' : '') + fr(v) : sign(it.values[4]), title: it.name, note: '', tint: it.kind === 'net' && v < 0 ? TEXT.red : it.kind === 'cost' ? '#AFC4FF' : TEXT[{ base: 'sky', gain: 'violet', net: 'orange' }[it.kind] as string], name: '', small: true, dy: low ? 34 : gone ? -66 : -30 }; }));
  runs.forEach(r => tags.push({ at: [(r.x0 + r.x1) / 2, -1.75, .6], value: '1er semestre ' + r.h, title: '', note: '', tint: '#FFFFFF', name: '', small: true }));
  return { body, extras: [], groups: [''], at: [0, -1.25, -1.5], rot: [.2, -.1, 0], spin: .5, tags };
}
export const form = (view: View, items: Item[], pick: string): Form => (view === 'brain' ? brain(items) : view === 'flow' ? flow(items) : view === 'globe' ? globe(items) : signal(items, pick));
