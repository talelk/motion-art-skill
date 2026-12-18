// The whole cabin with its roof removed. Every seat is a data point colored by its share of days sold. Click a seat to cross-filter the page.
import '../style/visual.less';
import * as THREE from 'three';
import powerbi from 'powerbi-visuals-api';
import { Stage, column, ease, el } from './stage';
import { buildAircraft, FLOOR, GROUND, Livery } from './aircraft';
import { chair, Kit, painted, tone } from './kit';

interface Seat { name: string; row: number; letter: string; business: boolean; share: number; at: THREE.Vector3 }
// Twin aisle: rows 1 to 9 are business, economy is 3-3-3. Single aisle: 3-3 from row 1, recognised because no seat goes past letter F.
const single = (row: number, letter: string, rows: number) => { const i = 'ABCDEF'.indexOf(letter); return new THREE.Vector3(-22.3 + (row - 1) * 37.2 / Math.max(1, rows - 1), FLOOR, 2.2 - i * .74 - (i > 2 ? .7 : 0)); };
const place = (row: number, letter: string) => { const i = 'ABCDEFHJK'.indexOf(letter), b = row < 10; return new THREE.Vector3(b ? -22.6 + (row - 1) * 1.42 : -11.2 + (row - 10) * .84, FLOOR, b ? { A: 2.2, E: .62, F: -.62, K: -2.2 }[letter] ?? 0 : 2.3 - i * .46 - Math.floor(i / 3) * .46); };

export class Visual extends Stage {
  private seats: Seat[] = []; private on = new Set<string>(); private ids = new Map<string, powerbi.visuals.ISelectionId>(); private money = new Map<string, number>(); private picked = '';
  private chairs!: THREE.InstancedMesh; private pods!: THREE.InstancedMesh; private boxes!: THREE.InstancedMesh; private shown: number[] = []; private intro = 0; private narrow = false; private flight = false; private clock = 0; private craft?: THREE.Group; private livery: Livery & { accent?: string } = {};
  constructor(o: powerbi.extensibility.visual.VisualConstructorOptions) { super(o, 'cabin'); }
  protected read(t: any, objects: any) {
    const parse = (s: unknown) => { try { return JSON.parse(String(s || '{}')); } catch { return {}; } }; this.palette = parse(objects.look?.palette); this.livery = parse(objects.look?.livery); this.flight = objects.look?.view === 'flight'; this.root.classList.toggle('flight', this.flight); this.root.classList.toggle('plain', objects.look?.view === 'plain');
    const at = (r: string) => column(t, r); if (at('Seat') < 0 || at('Share') < 0) return 'Add these fields: seat, share of days sold.';
    const all = new Map<string, number>(), text = at('Everything') < 0 ? '' : String(t.rows.map((x: any[]) => x[at('Everything')]).find(Boolean) ?? ''); for (const m of text.matchAll(/(\d{1,2}[A-HJK]):(\d{1,3})/g)) all.set(m[1], +m[2] / 100);
    this.on.clear(); this.ids.clear(); this.money.clear();
    t.rows.forEach((x: any[], i: number) => { const n = String(x[at('Seat')] ?? ''); if (!/^\d{1,2}[A-HJK]$/.test(n) || x[at('Share')] == null) return; this.on.add(n); if (!all.has(n)) all.set(n, +x[at('Share')]); if (at('Revenue') >= 0) this.money.set(n, +x[at('Revenue')] || 0); this.ids.set(n, this.host.createSelectionIdBuilder().withTable(t, i).createSelectionId()); });
    const names = [...all.keys()], last = Math.max(0, ...names.map(n => parseInt(n))); this.narrow = !names.some(n => /[G-K]$/.test(n));
    this.seats = [...all].slice(0, 600).map(([name, share]) => { const row = parseInt(name), letter = name.slice(-1); return { name, row, letter, business: !this.narrow && row < 10, share: Math.min(1, Math.max(0, share)), at: this.narrow ? single(row, letter, last) : place(row, letter) }; });
    return this.seats.length ? '' : 'No seat in this selection. Clear a filter to see the cabin.';
  }
  protected key() { return String(this.flight) + JSON.stringify([this.palette, this.livery]) + this.seats.map(s => s.name + s.share).join(); }
  private tint(s: Seat) { return new THREE.Color(s.share < .6 ? this.ink.red : s.share < .75 ? this.ink.amber : s.share < .85 ? this.ink.soft : this.ink.teal); }
  protected build() {
    const s = this.scene, dark = this.dark; tone.self = .25; tone.rim = 0;
    const key = new THREE.DirectionalLight('#FFF6E8', dark ? 1.9 : 2.5); key.position.set(-34, 70, 22); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); Object.assign(key.shadow.camera, { left: -40, right: 40, top: 34, bottom: -34, near: 10, far: 160 }); key.shadow.bias = -.0004; key.shadow.normalBias = .03; key.shadow.radius = 4; s.add(key, new THREE.HemisphereLight(dark ? '#7FA9B5' : '#FFFFFF', dark ? '#0A1C23' : '#C4D4D9', dark ? .45 : .6));
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), new THREE.ShadowMaterial({ color: dark ? '#000000' : '#0B2730', opacity: dark ? .45 : .16 })); ground.rotation.x = -Math.PI / 2; ground.position.y = GROUND; ground.receiveShadow = true; s.add(ground);
    const craft = buildAircraft(this.livery.accent ?? '#0F5C6B', true, { ...this.livery, narrow: this.narrow, wheelsUp: this.flight }); craft.skin.cut.value = this.flight ? -40 : 18.4; craft.skin.lift.value = 1; craft.crown.visible = false; this.craft = craft.root; ground.visible = !this.flight; s.add(craft.root); if (!this.flight) s.add(this.interior());
    const n = this.seats.length, make = (g: THREE.BufferGeometry) => { const m = new THREE.InstancedMesh(g, painted({ value: -1 }, .5), n); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; s.add(m); return m; }; const seat = chair(false); if (this.narrow) seat.scale(1.5, 1.35, 1.52); this.chairs = make(seat); this.chairs.visible = !this.flight; this.pods = make(chair(true));
    const b = new THREE.BoxGeometry(.75, 1.2, .46); b.translate(0, .6, 0); this.boxes = new THREE.InstancedMesh(b, new THREE.MeshBasicMaterial({ visible: false }), n); const m4 = new THREE.Matrix4(); this.seats.forEach((q, i) => this.boxes.setMatrixAt(i, m4.makeTranslation(q.at.x, q.at.y, q.at.z))); this.boxes.computeBoundingSphere(); s.add(this.boxes);
    this.pods.visible = !this.flight; this.shown = this.seats.map(() => 1); this.intro = 0; this.clock = 0;
    this.reader.replaceChildren(); for (const row of [['Seat', 'Days sold'], ...[...this.seats].sort((a, c) => a.share - c.share).slice(0, 12).map(q => [q.name, Math.round(q.share * 100) + '%'])]) { const tr = el('tr', '', this.reader); for (const x of row) el('td', '', tr, x); }
  }
  private interior() { // carpet, aisle runners, side walls, galleys, lavatories, curtains, row marks and a flight deck
    const k = new Kit(), dark = this.dark, floor = dark ? '#1C3B45' : '#9FB4BC', run = dark ? '#132C35' : '#7E98A2', wall = dark ? '#6E8891' : '#EEF3F4', trim = '#0F5C6B';
    if (this.narrow) { const a = this.livery.accent ?? trim, pale = '#DCE7F2', mark = this.ink.amber; // one aisle, galley in front and behind, curtains, row marks
      k.box(-3.6, FLOOR - .05, 0, 43, .08, 5.3, '#AFC3D8').box(-3.7, FLOOR + .005, 0, 39.6, .02, .62, '#7F9CBC'); for (const s of [1, -1]) { k.box(-3.6, FLOOR + .26, 2.72 * s, 41.6, .5, .08, '#F4F8FC').box(-3.6, FLOOR + .54, 2.74 * s, 41.6, .05, .14, a); for (let x = -23.6; x < 16.6; x += .62) k.box(x, FLOOR + .34, 2.675 * s, .24, .2, .02, '#8FC6F0', 2, .8); }
      for (const [x, w] of [[-25, 1.5], [17, 1.3]]) for (const z of [-1.6, 1.6]) { k.box(x, FLOOR + .6, z, w, 1.2, 1.7, pale).box(x, FLOOR + 1.22, z, w + .04, .05, 1.74, '#FFFFFF'); for (let i = 0; i < 4; i++) k.box(x - w * .3 + i * w * .2, FLOOR + 1.28, z, w * .14, .07, 1, i % 2 ? '#8FA9C4' : '#C9D8E8'); }
      for (let r = 5; r <= 30; r += 5) k.box(-22.3 + (r - 1) * 37.2 / 29, FLOOR + .02, 0, .1, .02, .6, mark);
    } else { k.box(-3.6, FLOOR - .05, 0, 43, .08, 5.3, floor); for (const z of [.69, -.69]) k.box(2.1, FLOOR + .005, z * 1.0, 26.4, .02, .4, run); for (const z of [1.42, -1.42]) k.box(-18.3, FLOOR + .005, z, 9.4, .02, .5, run);
    for (const s of [1, -1]) { k.box(-3.6, FLOOR + .26, 2.72 * s, 41.6, .5, .08, wall).box(-3.6, FLOOR + .54, 2.74 * s, 41.6, .05, .14, trim); for (let x = -23.6; x < 16.6; x += .62) k.box(x, FLOOR + .34, 2.675 * s, .24, .2, .02, '#69B9E8', 2, dark ? .9 : .7); }
    const unit = (x: number, z: number, w: number, d: number) => k.box(x, FLOOR + .55, z, w, 1.1, d, dark ? '#8DA4AC' : '#DCE5E8').box(x, FLOOR + 1.12, z, w + .04, .05, d + .04, dark ? '#C6D6DA' : '#FFFFFF').box(x, FLOOR + .55, z + d / 2 + .006, w * .7, .8, .012, dark ? '#55707A' : '#A9BBC2');
    for (const [x, w] of [[-25.2, 1.5], [-13.4, 1.15], [16.7, 1.4]]) for (const z of [-1.7, 0, 1.7]) { unit(x, z, w, z ? 1.25 : 1.1); for (let i = 0; i < 4; i++) k.box(x - w * .3 + i * w * .2, FLOOR + 1.18, z, w * .14, .07, .5, i % 2 ? '#8FA5AE' : '#C9D6DA'); }
    for (const z of [.69, -.69]) k.box(-12.6, FLOOR + .6, z, .05, 1.2, .5, trim); for (const x of [-11.95, -24.15]) for (const z of [1.7, -1.7]) k.box(x, FLOOR + .5, z, .05, 1, 1.9, dark ? '#3F6570' : '#C3D2D7');
    for (let r = 10; r <= 40; r += 5) for (const z of [.69, -.69]) k.box(-11.2 + (r - 10) * .84, FLOOR + .02, z, .06, .02, .4, '#F2A01F'); }
    k.box(-28.35, FLOOR + .1, 0, .7, .5, 2.2, '#25343D').box(-28.1, FLOOR + .42, 0, .25, .12, 2.0, '#3E5663', 0, 1, 0, .5); for (const z of [.62, -.62]) { k.box(-27.2, FLOOR + .2, z, .5, .16, .5, '#41565F').box(-26.95, FLOOR + .55, z, .12, .7, .5, '#41565F', 0, 1, 0, -.15); for (let i = 0; i < 3; i++) k.box(-27.97, FLOOR + .46, z - .28 + i * .28, .02, .02, .2, '#69D2E8', 2, 1.3); }
    const m = new THREE.Mesh(k.geometry(), painted({ value: -1 }, .35)); m.castShadow = m.receiveShadow = true; return m;
  }
  protected change() {
    const mean = (f: (s: Seat) => boolean) => { const a = this.seats.filter(s => this.on.has(s.name) && f(s)); return a.length ? a.reduce((n, s) => n + s.share, 0) / a.length : -1; }, spot = (r: number, l: string) => this.seats.find(s => s.row === r && s.letter === l)?.at ?? place(r, l), mid = (s: Seat) => !s.business && 'BEJ'.includes(s.letter), rows = [...new Set(this.seats.map(s => s.row))].sort((a, b) => a - b), tail = rows.slice(-5);
    const notes = this.on.size < 2 ? this.seats.filter(s => this.on.has(s.name)).map(s => [`Seat ${s.name}`, s.share, s.at] as const) : this.flight ? [] : this.narrow ? [[`Rows ${rows[0]} to ${rows[4]}`, mean(s => s.row <= rows[4]), spot(rows[2], 'F')] as const, ['Middle seats', mean(mid), spot(rows[Math.floor(rows.length / 2)], 'E')] as const, [`Rows ${tail[0]} to ${tail[4]}`, mean(s => s.row >= tail[0]), spot(tail[2], 'F')] as const] : [['Business', mean(s => s.business), place(4, 'K')] as const, ['Middle seats', mean(mid), place(21, 'E')] as const, [`Rows ${tail[0]} to ${tail[4]}`, mean(s => s.row >= tail[0]), place(tail[2], 'K')] as const];
    this.tags.replaceChildren(); this.labels = []; for (const [name, v, at] of notes) { if (v < 0) continue; const c = el('div', 'chip pin ' + (v < .6 ? 'red' : v < .75 ? 'amber' : 'teal'), this.tags); el('i', '', c); el('b', '', c, name); el('span', '', c, `${Math.round(v * 100)}% of days sold`); this.labels.push({ at: at.clone().add(new THREE.Vector3(0, 1.2, 0)), node: c, side: name === 'Middle seats' ? 74 : 0 }); }
  }
  protected step(dt: number) { this.intro = Math.min(1, this.intro + dt * (this.flight ? .42 : .7)); this.clock += dt; let busy = this.intro < 1 || this.flight && this.clock < 40; const k = 1 - Math.exp(-dt * 7); this.seats.forEach((s, i) => { const to = this.on.has(s.name) ? 1 : 0, d = to - this.shown[i]; if (Math.abs(d) > .01) { this.shown[i] += d * k; busy = true; } else this.shown[i] = to; }); return busy; }
  protected pose() {
    if (this.flight) { // glides in from the right, then rides the air for a while and comes to rest
      const u = 1 - ease(this.intro), calm = 1 - ease((this.clock - 30) / 10), far = 122 * Math.max(1, 2.1 / (this.w / this.h)), az = -.42 - this.turn, up = .06 - this.tilt, t = this.clock; this.camera.fov = 19;
      this.camera.position.set(Math.sin(az) * Math.cos(up) * far, Math.sin(up) * far, Math.cos(az) * Math.cos(up) * far); this.camera.lookAt(0, 1.6, 0); this.camera.updateProjectionMatrix();
      this.craft!.position.set(u * 60, u * 10 + Math.sin(t * .8) * .35 * calm, 0); this.craft!.rotation.set(Math.sin(t * .55) * .022 * calm, 0, -.075 - u * .05 + Math.sin(t * .8 + 1) * .006 * calm); return; }
    const fit = Math.max(1, 4.4 / (this.w / this.h)), far = 132 * fit, el2 = .98 - this.tilt, az = -.10 - this.turn; this.camera.fov = 7.0; this.camera.position.set(-.4 + Math.sin(az) * Math.cos(el2) * far, Math.sin(el2) * far, Math.cos(az) * Math.cos(el2) * far); const low = this.narrow ? 3.7 : 0; this.camera.position.z -= low; this.camera.lookAt(-.9, -.2, -.15 - low); this.camera.updateProjectionMatrix(); // room above for the tail and the labels
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), none = new THREE.Vector3(1e-4, 1e-4, 1e-4), off = new THREE.Color(this.ink.quiet), at = new THREE.Vector3();
    this.seats.forEach((s, i) => { const up = ease(this.intro * 1.8 - (s.at.x + 23) / 48), c = off.clone().lerp(this.tint(s), ease(this.shown[i])); at.copy(s.at).setY(s.at.y + (1 - up) * .8); const size = s.name === this.picked ? one.clone().multiplyScalar(1.25) : one.clone().multiplyScalar(Math.max(1e-4, up)); this.chairs.setMatrixAt(i, m.compose(at, q, s.business ? none : size)); this.pods.setMatrixAt(i, m.compose(at, q, s.business ? size : none)); this.chairs.setColorAt(i, c); this.pods.setColorAt(i, c); });
    for (const x of [this.chairs, this.pods]) { x.instanceMatrix.needsUpdate = true; if (x.instanceColor) x.instanceColor.needsUpdate = true; }
  }
  private find(ray: THREE.Raycaster) { const h = ray.intersectObject(this.boxes)[0]; return h ? this.seats[h.instanceId!] : undefined; }
  protected hover(ray: THREE.Raycaster) { const s = this.find(ray), was = this.picked; this.picked = s?.name ?? ''; if (was !== this.picked) this.draw(); return s ? `${s.name}: ${Math.round(s.share * 100)}% of days sold${this.money.has(s.name) ? `, ${Math.round(this.money.get(s.name)!).toLocaleString('en-US')} ${this.narrow ? 'TND' : 'MAD'}` : ''}` : ''; }
  protected click(ray: THREE.Raycaster, more: boolean) { const s = this.find(ray), id = s && this.ids.get(s.name); if (id) this.picker.select(id, more); else this.picker.clear(); }
}
