// A twin-aisle aircraft built from lofted sections, in metres. Nose at -x, left side (doors) at +z.
import * as THREE from 'three';
import { Kit, painted } from './kit';

export const GROUND = -5.35, SILL = -0.12, FLOOR = -0.62, DOOR = new THREE.Vector3(-12.6, FLOOR, 2.85);
const R = 2.95;
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export function section(x: number) { // radius and centre height of the fuselage
  if (x < -21) { const t = clamp((x + 31) / 10); return { r: R * Math.pow(1 - Math.pow(1 - t, 2.15), 0.6), y: -0.85 * Math.pow(1 - t, 2.2) }; }
  if (x > 11) { const u = clamp((x - 11) / 20); return { r: R * (1 - 0.94 * Math.pow(u, 1.65)), y: 2.1 * Math.pow(u, 1.75) }; }
  return { r: R, y: 0 };
}
function fuselage() {
  const N = 220, M = 96, pos: number[] = [], idx: number[] = [];
  for (let i = 0; i <= N; i++) {
    const s = i / N, x = -31 + 62 * (s < 0.2 ? 0.2 * Math.pow(s / 0.2, 1.7) : s), { r, y } = section(x);
    for (let j = 0; j <= M; j++) { const a = (j / M) * Math.PI * 2; pos.push(x, y + Math.cos(a) * r * 1.02, Math.sin(a) * r); }
  }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
type Station = { at: [number, number, number]; chord: number; thick: number };
function loft(stations: Station[], vertical = false) { // symmetric aerofoil sections joined along the span
  const K = 22, fine: Station[] = [], pos: number[] = [], idx: number[] = [], uv: number[] = [];
  stations.forEach((s, i) => { const n = stations[i + 1]; if (!n) return fine.push(s); for (let k = 0; k < 8; k++) { const t = k / 8, m = (a: number, b: number) => a + (b - a) * t; fine.push({ at: [m(s.at[0], n.at[0]), m(s.at[1], n.at[1]), m(s.at[2], n.at[2])], chord: m(s.chord, n.chord), thick: m(s.thick, n.thick) }); } });
  const ring = 2 * K;
  for (const s of fine) for (let j = 0; j < ring; j++) {
    const top = j < K, u = top ? j / K : (ring - j) / K, c = u * u * (3 - 2 * u) * 0.35 + u * 0.65;
    const t = 5 * s.thick * (0.2969 * Math.sqrt(c) - 0.126 * c - 0.3516 * c * c + 0.2843 * c ** 3 - 0.1036 * c ** 4) * s.chord * (top ? 1 : -0.7);
    pos.push(s.at[0] + c * s.chord, s.at[1] + (vertical ? 0 : t), s.at[2] + (vertical ? t : 0)); uv.push(c, vertical ? s.at[1] : Math.abs(s.at[2]));
  }
  for (let i = 0; i < fine.length - 1; i++) for (let j = 0; j < ring; j++) { const a = i * ring + j, b = i * ring + ((j + 1) % ring); idx.push(a, b, a + ring, b, b + ring, a + ring); }
  const last = (fine.length - 1) * ring; for (let j = 1; j < ring - 1; j++) idx.push(last, last + j, last + j + 1);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

/** Artwork painted on the aircraft: SVG path data with its colours, the view box of the paths, and where it lands on the side view in metres [left, bottom, width]. */
export interface Art { box: [number, number, number, number]; paths: { d: string; color: string; move?: [number, number] }[]; at: [number, number, number] }
export interface Livery { narrow?: boolean; tail?: Art; side?: Art; white?: boolean; wheelsUp?: boolean }
function print(a?: Art) { // draws the paths once into a texture
  const c = document.createElement('canvas'); c.width = 2048; c.height = a ? Math.max(8, Math.round(2048 * a.box[3] / a.box[2])) : 8; const g = c.getContext('2d')!;
  if (a) { const k = 2048 / a.box[2]; g.setTransform(k, 0, 0, k, -a.box[0] * k, -a.box[1] * k); for (const p of a.paths) { const [x, y] = p.move ?? [0, 0]; g.setTransform(k, 0, 0, k, (x - a.box[0]) * k, (y - a.box[1]) * k); g.fillStyle = p.color; g.fill(new Path2D(p.d)); } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const w = a?.at[2] ?? 1; return { map: { value: t }, at: { value: new THREE.Vector4(a?.at[0] ?? 999, a?.at[1] ?? 999, w, a ? w * a.box[3] / a.box[2] : 1) } };
}
const ART = 'vec4 art(sampler2D m, vec4 at, vec2 p){ vec2 q = (p - at.xy) / at.zw; if (q.x < 0.0 || q.y < 0.0 || q.x > 1.0 || q.y > 1.0) return vec4(0.0); return texture2D(m, q); }';
export interface Skin { cut: { value: number }; lift: { value: number } }
export function buildAircraft(accent = '#0F5C6B', studio = false, livery: Livery = {}) {
  const up = !!livery.wheelsUp;
  const narrow = !!livery.narrow, tail = print(livery.tail), side = print(livery.side), doors = narrow ? [-25.4, -5.4, -3.2, 19.2] : [-25.4, -12.6, 3.6, 19.2];
  const root = new THREE.Group(), shell = new THREE.Group(), skin: Skin = { cut: { value: -40 }, lift: { value: 0 } };
  const paint = new THREE.MeshPhysicalMaterial({ color: livery.white ? '#FFFFFF' : '#D3DADE', roughness: 0.3, metalness: 0.05, clearcoat: 0.8, clearcoatRoughness: 0.18, side: THREE.DoubleSide });
  paint.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uCut: skin.cut, uAccent: { value: new THREE.Color(accent) }, uSide: side.map, uSideAt: side.at, uPlain: { value: livery.white ? 1 : 0 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vP; uniform float uCut, uPlain; uniform vec3 uAccent; uniform sampler2D uSide; uniform vec4 uSideAt; ${ART}
      float box(vec2 p, vec2 b, float r){ vec2 q = abs(p) - b + r; return length(max(q, 0.0)) - r; }
      float inside(float d){ return 1.0 - smoothstep(-0.015, 0.02, d); }
      float lit = 0.0;`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      if (vP.x < uCut && vP.y > ${SILL.toFixed(2)}) discard;
      float side = step(1.2, abs(vP.z));
      float cell = floor(vP.x / 0.62);
      float cabin = step(-24.6, vP.x) * step(vP.x, 17.5);
      float win = inside(box(vec2(mod(vP.x, 0.62) - 0.31, vP.y - 0.62), vec2(0.145, 0.235), 0.13)) * cabin * side;
      for (int i = 0; i < 4; i++) { float dx = i == 0 ? ${doors[0].toFixed(1)} : i == 1 ? ${doors[1].toFixed(1)} : i == 2 ? ${doors[2].toFixed(1)} : ${doors[3].toFixed(1)}; float q = box(vec2(vP.x - dx, vP.y - 0.42), vec2(0.54, 1.05), 0.2); win *= 1.0 - step(q, 0.12); diffuseColor.rgb *= 1.0 - 0.45 * side * (1.0 - smoothstep(0.02, 0.05, abs(q))); }
      float a = atan(vP.z, vP.y + 0.15);
      float pit = step(-29.75, vP.x) * step(vP.x, -27.55 - 0.45 * abs(a)) * step(0.12 + (vP.x + 29.4) * 0.30, vP.y) * step(vP.y, 1.06 + (vP.x + 28.6) * 0.42);
      pit *= smoothstep(0.02, 0.05, abs(abs(a) - 0.62)) * smoothstep(0.015, 0.04, abs(a));
      vec4 mark = art(uSide, uSideAt, vec2(vP.z > 0.0 ? vP.x : 2.0 * uSideAt.x + uSideAt.z - vP.x, vP.y)) * side; diffuseColor.rgb = mix(diffuseColor.rgb, mark.rgb / max(mark.a, 0.001), mark.a);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.015, 0.03, 0.045), max(win, pit));
      float sweep = vP.x - 17.0 - (vP.y - 1.0) * 1.1;
      diffuseColor.rgb = mix(diffuseColor.rgb, uAccent, smoothstep(0.0, 0.03, sweep) * (1.0 - win) * (1.0 - uPlain));
      float fade = 1.0 - smoothstep(25.0, 120.0, length(vViewPosition));
      float ringL = 1.0 - smoothstep(0.004, 0.028, abs(mod(vP.x + 0.4, 2.48) - 1.24)); float strip = 1.0 - smoothstep(0.002, 0.007, abs(mod(a + 0.2, 0.524) - 0.262)); float lines = max(ringL, strip) * step(-27.0, vP.x);
      vec2 rv = vec2(mod(vP.x, 0.16) - 0.08, (mod(a + 0.232, 0.524) - 0.262) * 2.9); float rivet = (1.0 - smoothstep(0.008, 0.02, length(rv))) * step(abs(rv.y), 0.03);
      float panel = fract(sin(dot(floor(vec2((vP.x + 0.4) / 2.48, (a + 0.2) / 0.524)), vec2(12.9, 78.2))) * 43758.5); diffuseColor.rgb *= 0.955 + 0.06 * panel;
      diffuseColor.rgb *= 1.0 - fade * (0.42 * lines + 0.3 * rivet);
      for (int i = 0; i < 2; i++) { float q = box(vec2(vP.x - (i == 0 ? -17.2 : 14.6), vP.y + 1.35), vec2(1.35, 0.85), 0.16); diffuseColor.rgb *= 1.0 - 0.5 * step(vP.z, -1.0) * (1.0 - smoothstep(0.02, 0.05, abs(q))); }
      float belt = smoothstep(0.02, 0.0, abs(vP.y + 0.42) - 0.05) * side * step(-28.5, vP.x) * (1.0 - smoothstep(16.0, 17.5, vP.x)); diffuseColor.rgb = mix(diffuseColor.rgb, uAccent, belt * (1.0 - uPlain));
      float dirt = smoothstep(-1.2, -3.0, vP.y); diffuseColor.rgb *= 1.0 - 0.22 * dirt;
      lit = win * step(0.22, fract(sin(cell * 91.7 + step(0.0, vP.z) * 17.0) * 43758.5)) + pit * 0.12;`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      totalEmissiveRadiance += vec3(1.0, 0.72, 0.40) * lit * 1.5 * (1.0 - uPlain);
      totalEmissiveRadiance += vec3(1.0, 0.78, 0.5) * 2.6 * step(${SILL.toFixed(2)}, vP.y) * (1.0 - smoothstep(0.0, 0.16, vP.x - uCut)) * (1.0 - uPlain);`);
  };
  const hullShape = fuselage(), hull = new THREE.Mesh(hullShape, paint);
  const glass = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uCut: skin.cut, uLift: skin.lift, uStudio: { value: studio ? 1 : 0 } },
    vertexShader: 'varying vec3 vP,vN,vV; uniform float uLift; void main(){ vP=position; vec3 p=position; p.y+=uLift*9.0; vec4 m=modelViewMatrix*vec4(p,1.0); vN=normalMatrix*normal; vV=-m.xyz; gl_Position=projectionMatrix*m; }',
    fragmentShader: `varying vec3 vP,vN,vV; uniform float uCut,uLift,uStudio; void main(){ if(vP.x>uCut||vP.y<${SILL.toFixed(2)}) discard;
      float f=pow(clamp(1.0-abs(dot(normalize(vN),normalize(vV))),0.0,1.0),2.4); float frame=1.0-smoothstep(0.02,0.06,abs(mod(vP.x,1.86)-0.93));
      float edge=1.0-smoothstep(0.0,0.07,vP.y-(${SILL.toFixed(2)}));
      gl_FragColor=vec4(mix(vec3(0.62,0.82,0.92),vec3(1.0,0.86,0.68),edge),(0.02+0.55*f+0.15*frame+0.6*edge)*(1.0-uLift)); if(uStudio>0.5) gl_FragColor=vec4(mix(vec3(0.30,0.47,0.53),vec3(0.06,0.36,0.42),max(edge,frame)),(0.03+0.42*f+0.16*frame+0.55*edge)*(1.0-uLift)); }` });
  const crown = new THREE.Mesh(hullShape, glass); crown.renderOrder = 5;
  const white = new THREE.MeshPhysicalMaterial({ color: '#AEBAC2', roughness: 0.46, metalness: 0.15, clearcoat: 0.2, side: THREE.DoubleSide });
  white.defines = { ...white.defines, USE_UV: '' }; white.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      float c = vUv.x, z = vUv.y; float ln = 0.0; float aa = 0.0025;
      #define LINE(d, w) ln = max(ln, 1.0 - smoothstep(w, w + aa * 2.0, abs(d)))
      LINE(c - 0.13, 0.003); if (z < 22.0) { LINE(c - 0.70, 0.0035); } if (z > 19.0 && z < 26.5) { LINE(c - 0.74, 0.0035); }
      float s1 = min(min(abs(z - 9.2), abs(z - 11.2)), min(abs(z - 18.9), abs(z - 26.3))); if (c > 0.70) ln = max(ln, 1.0 - smoothstep(0.02, 0.05, s1)); if (c < 0.13) ln = max(ln, 1.0 - smoothstep(0.02, 0.05, abs(mod(z, 3.4) - 1.7)));
      if (c > 0.13 && c < 0.7) { ln = max(ln, 0.5 * (1.0 - smoothstep(0.012, 0.035, abs(mod(z, 1.9) - 0.95)))); LINE(c - 0.32, 0.001); LINE(c - 0.52, 0.001); }
      diffuseColor.rgb *= 1.0 - 0.5 * ln; if (c < 0.13) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.75, 0.79, 0.82), 0.6); if (c > 0.52 && c < 0.7 && z < 18.0) diffuseColor.rgb *= 0.86;`); };
  const metal = new THREE.MeshStandardMaterial({ color: '#AEBBC3', roughness: 0.22, metalness: 0.95, side: THREE.DoubleSide });
  const dark = new THREE.MeshStandardMaterial({ color: '#12202A', roughness: 0.6, metalness: 0.3 });
  const tint = new THREE.MeshPhysicalMaterial({ color: accent, roughness: 0.3, clearcoat: 0.8, side: THREE.DoubleSide });
  tint.onBeforeCompile = s => { Object.assign(s.uniforms, { uTail: tail.map, uTailAt: tail.at }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vP; uniform sampler2D uTail; uniform vec4 uTailAt; ${ART} float star(vec2 p, float r){ vec2 q = abs(p); float a = max(q.x, q.y), b = (q.x + q.y) * 0.7071; return min(a, b) - r; }`).replace('#include <color_fragment>', `#include <color_fragment>
      vec2 g = vec2(vP.x - vP.y * 0.86, vP.y) / 2.5; vec2 f = fract(g) - 0.5; vec2 h = fract(g + 0.5) - 0.5; float w = 0.018;
      float d1 = star(f, 0.30), d2 = star(h, 0.155); float line = max(1.0 - smoothstep(w, w + 0.012, abs(d1)), 1.0 - smoothstep(w, w + 0.012, abs(d2))); line = max(line, (1.0 - smoothstep(0.01, 0.022, min(abs(f.x), abs(f.y)))) * step(0.3, max(abs(f.x), abs(f.y))));
      vec3 base = diffuseColor.rgb; vec3 c1 = mix(base, vec3(0.80, 0.30, 0.07), 1.0 - smoothstep(-0.01, 0.01, d2)); c1 = mix(c1, base * 0.42, 1.0 - smoothstep(-0.01, 0.01, d1)); c1 = mix(c1, vec3(0.86, 0.80, 0.66), 1.0 - smoothstep(-0.01, 0.01, star(f, 0.11)));
      diffuseColor.rgb = mix(c1, vec3(0.92, 0.86, 0.72), line); ${livery.tail ? 'diffuseColor.rgb = base; vec4 mark = art(uTail, uTailAt, vP.xy); diffuseColor.rgb = mix(diffuseColor.rgb, mark.rgb / max(mark.a, 0.001), mark.a); if (vP.x > 26.5 + (vP.y - 4.0) * 0.5) diffuseColor.rgb = vec3(0.80, 0.83, 0.86);' : ''} if (vP.x - (17.2 + (vP.y - 2.2) * 1.03) < 0.35) diffuseColor.rgb = vec3(0.62, 0.66, 0.69);`); };
  shell.add(hull);
  const edge = new THREE.MeshPhysicalMaterial({ color: accent, roughness: .3, clearcoat: .8, side: THREE.DoubleSide });
  const wingAt = (z: number) => -1.75 + 0.07 * z + 0.0028 * z * z;
  for (const s of [1, -1]) {
    const wing = loft([[1.2, -10.2, 14.2, .14], [3, -8.6, 12.6, .135], [10, -3.7, 7.6, .11], [18, 1.9, 5.1, .1], [26, 7.5, 2.9, .095], ...(narrow ? [[27.4, 8.5, 2.5, .09]] : [[28.6, 10.1, 1.5, .09], [30, 12.2, .35, .08]])].map(([z, x, chord, thick]) => ({ at: [x, wingAt(z), z * s], chord, thick })));
    const stab = loft([[.6, 21.4, 6.2, .1], [9.6, 28.6, 1.9, .09], [10, 29.4, .7, .08]].map(([z, x, chord, thick]) => ({ at: [x, 1.35 + .1 * z, z * s], chord, thick })));
    shell.add(new THREE.Mesh(wing, white), new THREE.Mesh(stab, white));
    if (narrow) shell.add(new THREE.Mesh(loft([[27.3, .0, 8.45, 2.5], [27.75, .35, 8.9, 2.3], [28.05, 1.2, 9.6, 1.9], [28.5, 3.9, 11.4, .8]].map(([z, y, x, chord]) => ({ at: [x, wingAt(27.4) + y, z * s], chord, thick: .09 }) as Station), true), edge));
    const engine = new THREE.Group(); engine.position.set(narrow ? -8.2 : -9.2, narrow ? -2.95 : -3.15, 9.9 * s); if (narrow) engine.scale.setScalar(.84);
    const cowl = new THREE.LatheGeometry([[1.42, .55], [1.5, .12], [1.66, 0], [1.82, .16], [1.96, 1.1], [1.94, 2.6], [1.7, 4.3], [1.45, 5.1], [1.36, 5.05], [1.3, 3.6]].map(p => new THREE.Vector2(p[0], p[1])), 64);
    const lip = new THREE.LatheGeometry([[1.4, .6], [1.5, .12], [1.66, -.012], [1.83, .16], [1.875, .42]].map(p => new THREE.Vector2(p[0], p[1])), 64);
    const core = new THREE.LatheGeometry([[1.0, 3.8], [.92, 5.2], [.62, 6.2], [.5, 6.2], [.34, 6.5], [.02, 7.3]].map(p => new THREE.Vector2(p[0], p[1])), 48);
    for (const [g, m] of [[cowl, paintPlain()], [lip, metal], [core, metal]] as const) { const mesh = new THREE.Mesh(g, m); mesh.rotation.z = -Math.PI / 2; engine.add(mesh); }
    const blade = new THREE.PlaneGeometry(.3, 1.16, 1, 6), bp = blade.attributes.position;
    for (let i = 0; i < bp.count; i++) { const h = bp.getY(i) / 1.16 + .5, a = .5 + h * .75, w = bp.getX(i) * (1.2 + h * .4); bp.setXYZ(i, w * Math.sin(a) * .9, .3 + h * 1.14, w * Math.cos(a) + .22 * h * h); }
    blade.computeVertexNormals();
    const fan = new THREE.InstancedMesh(blade, new THREE.MeshStandardMaterial({ color: '#5E7180', roughness: .35, metalness: .8, side: THREE.DoubleSide }), 18), m4 = new THREE.Matrix4();
    for (let i = 0; i < 18; i++) fan.setMatrixAt(i, m4.makeRotationX((i / 18) * Math.PI * 2)); fan.position.x = .8;
    const spinner = new THREE.Mesh(new THREE.ConeGeometry(.36, .75, 32), dark); spinner.rotation.z = Math.PI / 2; spinner.position.x = .55;
    const back = new THREE.Mesh(new THREE.CircleGeometry(1.5, 40), dark); back.rotation.y = -Math.PI / 2; back.position.x = 1.25;
    const pylon = new THREE.Mesh(loft([{ at: [2.2, 1.5, 0], chord: 5.6, thick: .07 }, { at: [4.6, 2.5, 0], chord: 4.4, thick: .07 }], true), white);
    engine.add(fan, spinner, back, pylon); shell.add(engine);
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(.17, .17, 3), metal); leg.position.set(3.4, -3.2, 4.6 * s); if (!up) shell.add(leg);
    for (const dx of [-.75, .75]) for (const dz of [-.42, .42]) wheel(3.4 + dx, 4.6 * s + dz, .66);
  }
  function paintPlain() { return new THREE.MeshPhysicalMaterial({ color: narrow ? accent : '#E9EEF1', roughness: .3, clearcoat: .8, side: THREE.DoubleSide }); }
  function wheel(x: number, z: number, r: number) { if (up) return; const t = new THREE.Mesh(new THREE.CylinderGeometry(r, r, .4, 28), dark), h = new THREE.Mesh(new THREE.CylinderGeometry(r * .5, r * .5, .42, 20), metal); for (const w of [t, h]) { w.rotation.x = Math.PI / 2; w.position.set(x, GROUND + r, z); shell.add(w); } }
  wheel(-24.4, .28, .5); wheel(-24.4, -.28, .5);
  const nose = new THREE.Mesh(new THREE.CylinderGeometry(.12, .12, 2.6), metal); nose.position.set(-24.4, -3.6, 0); if (!up) shell.add(nose);
  shell.add(new THREE.Mesh(loft([[2.2, 17.2, 10.6, .1], [4, 20.2, 8.2, .1], [12, 27.4, 3.3, .09], [12.4, 28.2, 2.1, .06]].map(([y, x, chord, thick]) => ({ at: [x, y, 0], chord, thick })), true), tint));
  // Flap track fairings, antennas, belly fairing, lights and wipers.
  const kit = new Kit(); for (const s of [1, -1]) { for (const [z, x] of [[6.5, 2.6], [12.6, 4.3], [16.4, 5.9], [20.4, 7.6]]) kit.add(new THREE.SphereGeometry(1, 16, 10), '#AEBAC2', new THREE.Matrix4().makeScale(1.75, .27, .23).setPosition(x, wingAt(z) - .34, z * s)); kit.ball(narrow ? 8.7 : 11.2, wingAt(narrow ? 27.3 : 29.2) + .05, (narrow ? 27.4 : 29.1) * s, .13, s > 0 ? '#FF2418' : '#19E07A', 2, 9).ball(narrow ? 11 : 12.4, wingAt(narrow ? 27.4 : 29.6), (narrow ? 27.5 : 29.7) * s, .1, '#FFFFFF', 2, 7).box(-9.2, -1.6, 2.5 * s, .4, .16, .3, '#FFF3DA', 2, 5); kit.ball(-24.6, -2.75, .45 * s, .11, '#FFF3DA', 2, 8); }
  kit.add(new THREE.SphereGeometry(1, 28, 16), '#C8D1D7', new THREE.Matrix4().makeScale(9.8, 1.05, 2.85).setPosition(-2, -2.25, 0)); for (const x of [-18, -3.5, 8.5]) kit.box(x, -3.12, 0, .5, .45, .05, '#DDE4E8', 0, 1, 0, .3); kit.ball(-1, -3.4, 0, .16, '#FF2418', 2, 9).ball(30.95, 2.1, 0, .12, '#FFFFFF', 2, 7);
  if (!up) for (const s of [1, -1]) { kit.box(1.4, -3.15, 2.2 * s, 2.6, .08, 1.6, '#AEBAC2', 0, 1, s * .9).beam(new THREE.Vector3(3.4, -2.3, 3.2 * s), new THREE.Vector3(3.4, -4, 4.6 * s), .13, '#8A979F').box(-24.2, -3.35, .55 * s, 1.7, 1, .05, '#D9E0E4'); }
  const parts = new THREE.Mesh(kit.geometry(), painted({ value: -1 }, 0, .4)); shell.add(parts);
  shell.traverse((o: any) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  root.add(shell, crown);
  return { root, shell, crown, skin, hull };
}
