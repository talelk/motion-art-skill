// One continuous set: an apron at blue hour. A light is a person. Distance from the door is minutes.
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { buildAircraft, DOOR, FLOOR, GROUND } from './aircraft';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { chair, Kit, painted, sitter, tone, walker } from './kit';
import { buildAirport, MASTS, paintStand, paintStudio } from './airport';
import type { Departure } from './decision';

export interface SeatRow { seat: string; row: number; letter: string; business: boolean; share: number }
export interface Pose { hold: number; settle: number; cut: number; lift: number; rise: number; leave: number; roll: number; eye: [number, number, number]; look: [number, number, number]; fov: number }
export const METRES = .95; // metres on the apron per minute
const AMBER = new THREE.Color('#FF9226'), COLD = new THREE.Color('#7FA6BF'), CORAL = new THREE.Color('#FF3B2A'), SEAT = new THREE.Color('#3C5566');
const UP = new THREE.Vector3(0, 1, 0);
// Studio states: on the way, boarded, missed or delayed, already seated.
const INK = { way: new THREE.Color('#F2A01F'), in: new THREE.Color('#F2A01F'), miss: new THREE.Color('#DC4437'), seated: new THREE.Color('#0F7F8B'), seat: new THREE.Color('#B4C6CC') };
const ease = (t: number) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
const hash = (n: number) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
const FOOT = new THREE.Vector3(-21, GROUND, 22);

export function seatPlace(s: SeatRow) {
  const letter = 'ABCDEFHJK'.indexOf(s.letter), bay = s.business ? { A: 2.2, E: .62, F: -.62, K: -2.2 }[s.letter] ?? 0 : 2.3 - letter * .46 - Math.floor(letter / 3) * .46;
  return new THREE.Vector3(s.business ? -22.6 + (s.row - 1) * 1.42 : -11.2 + (s.row - 10) * .84, FLOOR, bay);
}
const NOISE = `float hh(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5); } float nn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y); } float fbm(vec2 p){ float a=0.5,s=0.0; for(int i=0;i<6;i++){ s+=a*nn(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=0.5; } return s; }`;
const SKY = `${NOISE} vec3 sky(vec3 d){ float h=max(d.y,0.0), w=0.5+0.5*dot(normalize(d.xz+1e-5),normalize(vec2(0.86,-0.50))); float sun=pow(max(w,0.0),16.0);
  vec3 low=mix(vec3(0.045,0.10,0.16),vec3(0.50,0.15,0.06),sun), mid=mix(vec3(0.016,0.048,0.098),vec3(0.085,0.045,0.075),pow(max(w,0.0),5.0)), top=vec3(0.0035,0.011,0.032);
  vec3 c=mix(low,mid,smoothstep(0.0,0.13,h)); c=mix(c,top,smoothstep(0.08,0.5,h));
  vec2 p=d.xz/(h+0.10)*0.55; float cl=fbm(p*vec2(1.0,2.2)+3.0), den=smoothstep(0.47,0.78,cl)*smoothstep(0.015,0.10,h)*(1.0-smoothstep(0.42,0.75,h)); float edge=clamp((cl-fbm(p*vec2(1.0,2.2)+vec2(3.12,2.94)))*4.0+0.45,0.0,1.0);
  vec3 cc=mix(vec3(0.012,0.026,0.046),mix(vec3(0.05,0.085,0.12),vec3(0.50,0.13,0.07),pow(max(w,0.0),6.0)),edge); c=mix(c,cc,den*0.85);
  vec2 sp=d.xz/(h+0.25)*70.0; float st=step(0.988,hh(floor(sp)))*smoothstep(0.35,0.0,length(fract(sp)-0.5))*smoothstep(0.18,0.5,h)*(1.0-den); return c+vec3(0.8,0.9,1.0)*st*0.7; }`;

export class Deck {
  readonly scene = new THREE.Scene(); readonly camera = new THREE.PerspectiveCamera(30, 16 / 9, .5, 900);
  readonly renderer: THREE.WebGLRenderer; readonly composer: EffectComposer; readonly bloom: UnrealBloomPass;
  private plane!: ReturnType<typeof buildAircraft>; private mirror!: THREE.Group; private world = new THREE.Group(); private craft = new THREE.Group(); private ghost = new THREE.Group(); private bridge!: THREE.Mesh; private bars!: THREE.InstancedMesh;
  private seats!: THREE.InstancedMesh; private sitters!: THREE.InstancedMesh; private walkers!: THREE.InstancedMesh; private crowd!: THREE.InstancedMesh; private pools!: THREE.InstancedMesh;
  private seatRows: SeatRow[] = []; private places: THREE.Vector3[] = []; private queue: { group: number; n: number; seat: number }[] = []; private booked = new Set<number>(); private saved = new Set<number>(); private dep!: Departure;
  private m = new THREE.Matrix4(); private c = new THREE.Color(); private walk = { value: 0 }; private pods!: THREE.InstancedMesh; private set: { root: THREE.Group; solid: THREE.Mesh } | null = null; private paint: THREE.Mesh | null = null; crowdCentre = new THREE.Vector3();

  constructor(canvas: HTMLCanvasElement, readonly studio = false, readonly dark = false) {
    tone.self = studio ? .25 : 1; tone.rim = studio ? 0 : 1; this.plane = buildAircraft('#0F5C6B', studio);
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: studio, powerPreference: 'high-performance', preserveDrawingBuffer: true });
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.toneMappingExposure = .92;
    this.composer = new EffectComposer(this.renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
    this.bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .3, .5, 1);
    this.composer.addPass(new RenderPass(this.scene, this.camera)); this.composer.addPass(new ShaderPass({ uniforms: { tDiffuse: { value: null } }, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying vec2 u; uniform sampler2D tDiffuse; void main(){ vec3 c=texture2D(tDiffuse,u).rgb; float m=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(m>5.0?c*5.0/m:c,1.0); }' })); this.composer.addPass(this.bloom); this.composer.addPass(new OutputPass());
    if (studio) { this.lightTable(); return; }
    const dome = new THREE.Mesh(new THREE.SphereGeometry(600, 64, 40), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: `varying vec3 d; ${SKY} void main(){ gl_FragColor=vec4(sky(normalize(d)),1.0); }` }));
    const room = new THREE.Scene(); room.add(dome.clone());
    const pm = new THREE.PMREMGenerator(this.renderer); this.scene.environment = pm.fromScene(room, .02, 1, 900).texture; pm.dispose();
    this.scene.add(dome, this.world); this.scene.fog = new THREE.FogExp2('#0B1B27', .0030);
    const sun = new THREE.DirectionalLight('#FF7A3C', .55); sun.position.set(80, 13, -46); this.scene.add(sun, new THREE.HemisphereLight('#4C7FA6', '#141B22', .55));
    MASTS.forEach(([x, z], i) => { const l = new THREE.SpotLight(i % 2 ? '#CFE2F0' : '#FFDDB0', i === 0 ? 3300 : i === 1 ? 1500 : 1100, 150, .78, .7, 1.75); l.position.set(x, GROUND + 21.6, z); l.target.position.set(x * .12, GROUND, z * .12); if (i < 2) { l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.camera.near = 8; l.shadow.camera.far = 130; l.shadow.bias = -.0006; l.shadow.normalBias = .06; l.shadow.radius = 3; } this.scene.add(l, l.target); });
    this.renderer.shadowMap.enabled = true; this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.craft.add(this.plane.root); this.world.add(this.craft); this.apron();
  }
  /** Bright product-shot lighting on a transparent floor, for use inside a dashboard page. */
  private lightTable() {
    const r = this.renderer; r.setClearColor(0, 0); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = this.dark ? .92 : 1.08; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
    const pm = new THREE.PMREMGenerator(r); this.scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; this.scene.environmentIntensity = this.dark ? .42 : .66; pm.dispose();
    const key = new THREE.DirectionalLight('#FFF6E8', this.dark ? 1.9 : 2.3); key.position.set(-38, 74, 30); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); Object.assign(key.shadow.camera, { left: -62, right: 62, top: 62, bottom: -62, near: 10, far: 190 }); key.shadow.bias = -.0004; key.shadow.normalBias = .05; key.shadow.radius = 5; this.scene.add(key, new THREE.DirectionalLight('#CFE6EE', .5));
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ color: this.dark ? '#000000' : '#0B2730', opacity: this.dark ? .42 : .17 })); floor.rotation.x = -Math.PI / 2; floor.position.y = GROUND; floor.receiveShadow = true; this.scene.add(floor, this.world);
    this.craft.add(this.plane.root); this.world.add(this.craft); this.cabin(); this.glaze();
  }
  private apron() {
    const m = new THREE.MeshStandardMaterial({ color: '#59646B', roughness: .85, metalness: 0, transparent: true });
    m.onBeforeCompile = s => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.0)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; ${NOISE} float puddle = 0.0;`)
        .replace('#include <color_fragment>', `#include <color_fragment>
          vec2 g = vW.xz; float far = length(vViewPosition), near = 1.0 - smoothstep(70.0, 260.0, far); vec2 sl = floor(g / 6.0); vec2 j = abs(fract(g / 6.0) - 0.5) * 6.0; float joint = smoothstep(2.93, 2.965, max(j.x, j.y));
          float grain = nn(g * 9.0) * 0.5 + nn(g * 31.0) * 0.5; diffuseColor.rgb *= 0.74 + 0.22 * hh(sl) + (0.20 * grain + 0.22 * fbm(g * 0.35) - 0.2) * near; diffuseColor.rgb *= 1.0 - 0.68 * joint * near;
          float crack = 1.0 - smoothstep(0.0, 0.012, abs(fbm(g * 0.23 + 7.0) - 0.5)); diffuseColor.rgb *= 1.0 - 0.35 * crack * step(0.72, hh(sl + 3.0)) * near;
          float wet = fbm(g * vec2(0.10, 0.17) + 11.0) + 0.10 * nn(g * 0.9) - 0.10 * hh(sl + 9.0); puddle = smoothstep(0.60, 0.635, wet); float damp = smoothstep(0.42, 0.60, wet); diffuseColor.rgb *= 1.0 - 0.42 * damp; diffuseColor.a = mix(0.985, 0.42, puddle);`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor - 0.33 * damp, 0.11, puddle);')
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nfloat rough2 = (1.0 - puddle) * near; normal = normalize(normal + (viewMatrix * vec4(nn(g * 14.0) - 0.5, 0.0, nn(g.yx * 14.0 + 5.0) - 0.5, 0.0)).xyz * 0.16 * rough2);');
    };
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400), m); ground.rotation.x = -Math.PI / 2; ground.position.y = GROUND; ground.renderOrder = -2; ground.receiveShadow = true; this.scene.add(ground);
    const dots: number[] = [], tint: number[] = [], add = (x: number, y: number, z: number, hex: string, k = 1) => { const c = new THREE.Color(hex).multiplyScalar(k); dots.push(x, GROUND + y, z); tint.push(c.r, c.g, c.b); };
    for (let i = 0; i < 70; i++) { add(90 + i * 9, .3, 40, '#FFE9C4', 2.4); add(90 + i * 9, .3, 85, '#FFE9C4', 2.4); if (i % 2) add(-300 + i * 9, .2, 110, '#27E39A', 2); add(60 + i * 8, .3, -58, '#3B7BFF', 2.4); } for (let i = 0; i < 700; i++) add(-420 + hash(i) * 840, 1 + hash(i + .5) * 16 * hash(i + .2), -330 - hash(i + .7) * 60, hash(i + .9) > .3 ? '#FFB869' : '#CFE6F2', .4 + hash(i + .1));
    MASTS.forEach(([x, z]) => { for (let i = 0; i < 6; i++) add(x - 2.1 + i * .84, 21.7, z - Math.sign(z) * .7, '#FFE2B4', 3); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(dots, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(tint, 3)); this.world.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 2.2, vertexColors: true, transparent: true, map: this.glow(), depthWrite: false, blending: THREE.AdditiveBlending, fog: false })));
    this.cabin();
    for (const [x, z, r, c] of [[92, -14, .0, '#7A3524'], [-98, -40, .35, '#3E5B34'], [58, -62, Math.PI / 2 * 3, '#5A4A1E']] as const) { const p = buildAircraft(c); p.crown.visible = false; p.shell.position.set(x, 0, z); p.shell.rotation.y = r; p.shell.traverse((o: any) => { o.castShadow = false; }); this.world.add(p.shell); }
    this.glaze();
  }
  private cabin() {
    // Cabin: carpet, aisle lights, galleys and lavatories. Moves with the aircraft.
    const k = new Kit(); k.box(-4, FLOOR - .05, 0, 40, .08, 5.1, '#1D3440'); for (const z of [.69 + .0, -.69]) for (const s of [-.2, .2]) k.box(2, FLOOR + .01, z * 1.08 + s, 26.5, .02, .03, '#FFB869', 2, 2.2); for (const z of [1.3, -1.3]) for (const s of [-.28, .28]) k.box(-18.2, FLOOR + .01, z + s, 9.6, .02, .03, '#FFB869', 2, 2.2);
    for (const [x, w] of [[-25, 1.5], [16.6, 1.5]]) for (const z of [-1.3, 0, 1.3]) { k.box(x, FLOOR + .7, z, w, 1.4, .95, '#5F707A').box(x + (x < 0 ? 1 : -1) * (w / 2 + .01), FLOOR + .8, z, .02, .8, .8, '#25343D').box(x + (x < 0 ? 1 : -1) * (w / 2 + .02), FLOOR + 1.25, z, .02, .06, .75, '#FFD9A6', 2, 2); } k.box(-12.6, FLOOR + .95, 0, .5, 1.9, 1.5, '#8E9FA9').box(-12.6, FLOOR + 1.93, 0, .52, .05, 1.52, '#FFD9A6', 2, 3);
    const cabin = new THREE.Mesh(k.geometry(), painted({ value: -1 }, .5)); this.craft.add(cabin);
  }
  private glaze() {
    this.bridge = new THREE.Mesh(this.ramp(), new THREE.MeshPhysicalMaterial({ color: '#A9D3E4', transparent: true, opacity: .13, roughness: .06, side: THREE.DoubleSide, depthWrite: false })); this.bridge.renderOrder = 6; this.world.add(this.bridge);
  }
  private ramp() { const pos: number[] = [], idx: number[] = []; const N = 24; for (let i = 0; i <= N; i++) { const p = this.walkway(1 + i / N * .31); for (const [x, y] of [[-1.45, 0], [-1.45, 2.65], [1.45, 2.65], [1.45, 0]]) pos.push(p.x + x, p.y + y, p.z); } for (let i = 0; i < N; i++) for (let j = 0; j < 3; j++) { const a = i * 4 + j; idx.push(a, a + 1, a + 4, a + 1, a + 5, a + 4); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; }
  private glow() { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!, g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(.25, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); }
  /** u from 1 (foot of the bridge) to 1.32 (door). */
  walkway(u: number) { const t = Math.min(1, (u - 1) / .32); return new THREE.Vector3(FOOT.x + (DOOR.x - FOOT.x) * t, GROUND + (FLOOR - GROUND) * ease(t), FOOT.z + (DOOR.z - FOOT.z) * t); }
  /** Point on the apron for a group, a number of minutes away from the bridge. */
  approach(group: number, minutes: number) { const n = Math.max(1, this.dep.inbound.length - 1), a = (28 + (group / n) * 128) * Math.PI / 180, d = minutes * METRES, bend = .16 * Math.sin(d * .045) * (group % 2 ? 1 : -1); return new THREE.Vector3(FOOT.x + Math.cos(a + bend) * d, GROUND, FOOT.z + Math.sin(a + bend) * d); }

  setData(dep: Departure, seats: SeatRow[]) {
    this.dep = dep; this.seatRows = seats; this.places = seats.map(seatPlace); this.queue = [];
    for (const o of [this.seats, this.sitters, this.walkers, this.crowd, this.pools, this.bars, this.pods]) if (o) { o.removeFromParent(); o.geometry.dispose(); }
    if (this.mirror) this.scene.remove(this.mirror);
    const connecting = dep.inbound.reduce((n, i) => n + i.people, 0);
    const order = seats.map((s, i) => [hash(i + 3) - s.share * .5, i]).sort((a, b) => a[0] - b[0]).map(x => x[1]).slice(0, Math.min(dep.booked, seats.length)); // the best-selling seats fill first
    const late = order.map((i, k) => [hash(k + 77), i]).sort((a, b) => a[0] - b[0]).slice(0, connecting).map(x => x[1]); this.booked = new Set(order); this.saved = new Set(late);
    let k = 0; dep.inbound.forEach((g, gi) => { for (let n = 0; n < g.people; n++) this.queue.push({ group: gi, n, seat: late[k++ % late.length] }); });
    const make = (g: THREE.BufferGeometry, m: THREE.Material, n: number, to = this.world, shade = true) => { const i = new THREE.InstancedMesh(g, m, Math.max(1, n)); i.frustumCulled = false; i.castShadow = shade; i.receiveShadow = shade; to.add(i); return i; };
    this.seats = make(chair(false), painted({ value: -1 }, .35), seats.length, this.craft, false); this.pods = make(chair(true), painted({ value: -1 }, .35), seats.length, this.craft, false);
    const bar = new THREE.BoxGeometry(.4, 1, .4); bar.translate(0, .5, 0); const glow = new THREE.MeshStandardMaterial({ color: '#fff', roughness: .35 }); glow.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vH; varying float vS;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvH = position; vS = length(instanceMatrix[1].xyz);'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vH; varying float vS;').replace('#include <emissivemap_fragment>', 'float tick = smoothstep(0.03, 0.05, abs(fract(vH.y * vS / 0.6 + 0.5) - 0.5) * 0.6); float cap = smoothstep(0.985, 1.0, vH.y); totalEmissiveRadiance = diffuseColor.rgb * (0.05 + 0.55 * vH.y * vH.y * tick + 1.5 * cap);'); };
    this.bars = make(bar, glow, seats.length, this.craft, false);
    this.sitters = make(sitter(), painted({ value: -1 }, 1), seats.length, this.craft, false); this.walkers = make(walker(true), painted(this.walk, .8), this.queue.length); this.crowd = make(walker(false), painted({ value: -1 }, .55), dep.next, this.world, false);
    const pool = new THREE.PlaneGeometry(3.4, 3.4); pool.rotateX(-Math.PI / 2);
    this.pools = make(pool, new THREE.MeshBasicMaterial({ map: this.glow(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .2 }), this.queue.length); this.pools.renderOrder = 2;
    const spokes = dep.inbound.map((_, gi) => Array.from({ length: 90 }, (_, i) => this.approach(gi, i * .5)));
    if (this.paint) { this.world.remove(this.paint); (this.paint.material as THREE.MeshStandardMaterial).map?.dispose(); (this.paint.material as THREE.Material).dispose(); this.paint.geometry.dispose(); } this.paint = this.studio ? paintStudio(FOOT, METRES, spokes, this.dark) : paintStand(FOOT, METRES, spokes); this.paint.renderOrder = -1; this.world.add(this.paint);
    if (this.set) { this.world.remove(this.set.root); this.set.root.traverse((o: any) => o.geometry?.dispose()); } this.set = buildAirport(u => this.walkway(u), dep.inbound.map((_, i) => { const p = this.approach(i, 43), q = this.approach(i, 42); return [p.x, p.z, Math.atan2(p.z - q.z, -(p.x - q.x)) + Math.PI] as [number, number, number]; }), this.studio); this.world.add(this.set.root);
    this.crowdCentre = new THREE.Vector3(6, GROUND + 1.2, -26.5);
    const mirror = this.mirror = new THREE.Group(); this.ghost = new THREE.Group(); this.ghost.add(this.plane.shell.clone()); mirror.add(new THREE.Mesh(this.set!.solid.geometry, this.set!.solid.material)); mirror.add(this.ghost, ...[this.walkers, this.crowd].map(o => { const c = new THREE.InstancedMesh(o.geometry, o.material, o.count); c.instanceMatrix = o.instanceMatrix; c.frustumCulled = false; return c; })); mirror.scale.y = -1; mirror.position.y = GROUND * 2; if (!this.studio) this.scene.add(mirror);
  }
  pose(p: Pose, time = 0) {
    const d = this.dep, s = this.plane.skin; this.walk.value = time; s.cut.value = p.cut; s.lift.value = p.lift; this.craft.position.x = this.ghost.position.x = -p.roll; this.bridge.visible = p.lift < .5 && p.roll < .01; this.plane.crown.visible = p.lift < .99; const at = new THREE.Vector3(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), none = new THREE.Vector3(0, 0, 0);
    const seated = new Set<number>();
    this.queue.forEach((w, i) => {
      const g = d.inbound[w.group], lag = (Math.floor(w.n / 2)) * .62, away = g.short - p.hold - p.settle * 4 + lag, made = g.short <= p.hold + 1e-6, side = (w.n % 2 - .5) * .95; let scale = one;
      if (away > 0 || !made) { const m = made ? away : Math.max(.2, g.short - p.hold + lag); at.copy(this.approach(w.group, m)); const b = this.approach(w.group, m + .5).sub(at).normalize().negate(); at.x += -b.z * side; at.z += b.x * side; q.setFromAxisAngle(UP, Math.atan2(b.z, -b.x)); if (b.lengthSq() < .5) q.identity(); }
      else { const u = -away / 2.2; if (u < 1) { const f = this.walkway(1 + u * .32).sub(this.walkway(1 + Math.min(1, u + .1) * .32)); q.setFromAxisAngle(UP, Math.atan2(-f.z, f.x)); } if (u < 1) at.copy(this.walkway(1 + u * .32)); else { seated.add(w.seat); scale = none; } }
      this.walkers.setMatrixAt(i, this.m.compose(at, q, scale)); const cold = made ? 0 : p.leave; if (this.studio) this.c.copy(INK.way).lerp(INK.miss, made ? 0 : p.leave); else this.c.copy(AMBER).lerp(COLD, cold).multiplyScalar(1.25 - cold * .85); this.walkers.setColorAt(i, this.c);
      this.pools.setMatrixAt(i, this.m.compose(at.setY(at.y + .05), q, scale)); this.pools.setColorAt(i, this.c.multiplyScalar(.6));
    });
    const turn = new THREE.Quaternion();
    this.seatRows.forEach((r, i) => {
      const pl = this.places[i], y = pl.y + p.rise * r.share * 6, open = this.saved.has(i) && !seated.has(i); at.set(pl.x, y, pl.z);
      this.seats.setMatrixAt(i, this.m.compose(at, turn, p.rise > .02 || r.business ? none : one)); this.pods.setMatrixAt(i, this.m.compose(at, turn, p.rise > .02 || !r.business ? none : one)); this.bars.setMatrixAt(i, this.m.compose(new THREE.Vector3(pl.x, pl.y, pl.z), turn, p.rise > .02 ? new THREE.Vector3(1, y - pl.y + .12, 1) : none)); this.bars.setColorAt(i, this.c.set('#2E7EA6').lerp(AMBER, Math.min(1, Math.max(0, (r.share - .6) / .2)))); this.c.copy(this.studio ? INK.seat : SEAT); if (open) this.c.set(this.studio ? '#FFD28A' : '#D8ECF5').multiplyScalar(this.studio ? 1 : 1.3); this.seats.setColorAt(i, this.c); this.pods.setColorAt(i, this.c);
      const on = this.booked.has(i) && !open && p.rise <= .02; at.y += .02; this.sitters.setMatrixAt(i, this.m.compose(at, turn, on ? one : none)); if (this.studio) this.c.copy(this.saved.has(i) ? INK.in : INK.seated); else this.c.copy(AMBER).multiplyScalar(this.saved.has(i) ? 1.5 : .5 + .25 * hash(i)); this.sitters.setColorAt(i, this.c);
    });
    const hit = ease((p.hold - d.buffer) / 4);
    for (let i = 0; i < d.next; i++) { const col = i % 24, row = Math.floor(i / 24), reach = ease(hit * 2 - col / 24); at.set(13 + (col - 11.5) * 1.28 + (hash(i) - .5) * .7, GROUND + .12, -28.4 - row * (9.4 / Math.max(1, Math.ceil(d.next / 24) - 1)) + (hash(i + .5) - .5) * .5); turn.setFromAxisAngle(UP, (hash(i + .2) - .5) * 2.4 - 1.57); this.crowd.setMatrixAt(i, this.m.compose(at, turn, p.rise > .02 ? none : one)); if (this.studio) this.c.copy(INK.seated).lerp(INK.miss, reach); else this.c.copy(AMBER).multiplyScalar(.6).lerp(CORAL.clone().multiplyScalar(1.05), reach); this.crowd.setColorAt(i, this.c); }
    for (const i of [this.walkers, this.pools, this.seats, this.sitters, this.crowd, this.bars, this.pods]) { i.instanceMatrix.needsUpdate = true; if (i.instanceColor) i.instanceColor.needsUpdate = true; }
    if (this.mirror) [this.walkers, this.crowd].forEach((o, i) => ((this.mirror.children[i + 1] as THREE.InstancedMesh).instanceColor = o.instanceColor));
    this.camera.position.set(...p.eye); this.camera.fov = p.fov; this.camera.lookAt(...p.look); this.camera.updateProjectionMatrix(); if (this.studio) this.renderer.render(this.scene, this.camera); else this.composer.render();
  }
  /** Screen position of a world point, in CSS pixels. */
  project(v: THREE.Vector3, w: number, h: number) { const p = v.clone().project(this.camera); return { x: (p.x * .5 + .5) * w, y: (-p.y * .5 + .5) * h, shown: p.z < 1 }; }
  resize(w: number, h: number, ratio = Math.min(2, devicePixelRatio)) { this.renderer.setPixelRatio(ratio); this.renderer.setSize(w, h, false); this.composer.setPixelRatio(ratio); this.composer.setSize(w, h); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); }
  dispose() { this.scene.traverse((o: any) => { o.geometry?.dispose(); for (const m of [o.material].flat()) m?.dispose?.(); }); this.composer.dispose(); this.renderer.dispose(); this.renderer.forceContextLoss(); }
}
