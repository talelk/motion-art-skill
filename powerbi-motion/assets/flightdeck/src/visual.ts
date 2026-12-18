import '../style/visual.less';
import * as THREE from 'three';
import powerbi from 'powerbi-visuals-api';
import { best, HOLDS, outcome, type Departure } from './decision';
import { read, type Deck as Data } from './model';
import { Deck, type Pose } from './scene';

type View = 'apron' | 'cabin';
const STUDIO = { eye: [-92, 96, 118], look: [1.3, -5.1, 5], fov: 17.5 } as Pick<Pose, 'eye' | 'look' | 'fov'>;
const CAMERA: Record<View, Pick<Pose, 'eye' | 'look' | 'fov'>> = { apron: { eye: [-53, 17.5, 59], look: [-8.5, -3.6, 12.5], fov: 35 }, cabin: { eye: [-36, 17, 31], look: [-1, .5, 0], fov: 34 } };
const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls: string, parent: HTMLElement, text = '') => { const e = document.createElement(tag); e.className = cls; e.textContent = text; parent.appendChild(e); return e; };
const mix = (a: number, b: number, t: number) => a + (b - a) * t;

export class Visual implements powerbi.extensibility.visual.IVisual {
  private root: HTMLElement; private canvas: HTMLCanvasElement; private deck: Deck | null = null; private data: Data | null = null; private dep!: Departure; private key = '';
  private title: HTMLElement; private detail: HTMLElement; private tags: HTMLElement; private runway: HTMLElement; private picks: HTMLElement; private note: HTMLElement; private views: HTMLElement; private table: HTMLTableElement;
  private host: powerbi.extensibility.visual.IVisualHost; private picker: powerbi.extensibility.ISelectionManager; private ids: powerbi.visuals.ISelectionId[] = [];
  private hold = 0; private shown = 0; private settle = 1; private view: View = 'apron'; private blend = 0; private intro = 0; private turn = 0; private tilt = 0; private raf = 0; private last = 0; private w = 1; private h = 1; private bound: number | null = null; private filmed = false;
  private studio = false; private dark = false;
  private quiet = matchMedia('(prefers-reduced-motion: reduce)').matches;

  constructor(o: powerbi.extensibility.visual.VisualConstructorOptions) {
    this.host = o.host; this.picker = o.host.createSelectionManager();
    this.root = el('div', 'deck', o.element); this.canvas = el('canvas', 'stage', this.root); this.canvas.setAttribute('aria-hidden', 'true');
    this.tags = el('div', 'tags', this.root); const head = el('div', 'head', this.root); this.title = el('h2', 'finding', head); this.title.setAttribute('aria-live', 'polite'); this.detail = el('p', 'detail', head);
    this.views = el('div', 'views', this.root); for (const [v, label] of [['apron', 'Passengers'], ['cabin', 'Seat sales']] as const) { const b = el('button', '', this.views, label); b.dataset.view = v; b.onclick = () => { this.view = v; this.text(); this.go(); }; }
    this.picks = el('div', 'picks', this.root); this.runway = el('div', 'runway', this.root); this.note = el('div', 'note', this.root); this.table = el('table', 'reader', this.root);
    this.grab();
    this.root.oncontextmenu = e => { e.preventDefault(); this.picker.showContextMenu({} as any, { x: e.clientX, y: e.clientY }); };
  }
  private grab() {
    let x = 0, y = 0, down = false;
    this.canvas.onpointerdown = e => { down = true; x = e.clientX; y = e.clientY; this.canvas.setPointerCapture(e.pointerId); };
    this.canvas.onpointermove = e => { if (!down) return; this.turn = Math.max(-.9, Math.min(.9, this.turn - (e.clientX - x) * .004)); this.tilt = Math.max(-.28, Math.min(.5, this.tilt + (e.clientY - y) * .003)); x = e.clientX; y = e.clientY; this.go(); };
    this.canvas.onpointerup = this.canvas.onpointercancel = () => { down = false; };
  }
  update(o: powerbi.extensibility.visual.VisualUpdateOptions) {
    this.host.eventService.renderingStarted(o);
    try {
      this.w = Math.max(1, o.viewport.width); this.h = Math.max(1, o.viewport.height); this.root.style.width = this.w + 'px'; this.root.style.height = this.h + 'px'; this.root.style.setProperty('--u', Math.max(.52, Math.min(1.6, Math.min(this.w / 1280, this.h / 720))) + 'px');
      const view = o.dataViews?.[0]?.table, data = view?.rows?.length ? read(view) : 'Add connecting flights and the departure costs to see who makes the flight.';
      this.root.classList.toggle('empty', typeof data === 'string'); this.note.textContent = typeof data === 'string' ? data : '';
      if (typeof data === 'string') { this.data = null; cancelAnimationFrame(this.raf); this.raf = 0; return this.host.eventService.renderingFinished(o); }
      const studio = (o.dataViews[0].metadata?.objects as any)?.look?.style === 'model'; if (studio !== this.studio || data.dark !== this.dark) { this.studio = studio; this.dark = data.dark; this.deck?.dispose(); this.deck = null; const c = this.canvas.cloneNode() as HTMLCanvasElement; this.canvas.replaceWith(c); this.canvas = c; this.grab(); } this.root.classList.toggle('model', studio); this.root.classList.toggle('dark', studio && data.dark);
      this.data = data; this.ids = view!.rows!.map((_, i) => this.host.createSelectionIdBuilder().withTable(view!, i).createSelectionId());
      if (data.hold !== null && data.hold !== this.bound) { this.bound = data.hold; this.hold = HOLDS.reduce((a, b) => (Math.abs(b - data.hold!) < Math.abs(a - data.hold!) ? b : a)); }
      const key = JSON.stringify([data.departures, data.seats]); if (key !== this.key) { this.key = key; this.choose(data.departures.find(d => d.name === this.dep?.name) ?? data.departures[0]); }
      if (!this.deck && !this.root.classList.contains('flat')) try { this.deck = new Deck(this.canvas, this.studio, this.dark); this.deck.setData(this.dep, data.seats); this.canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); if (e.target !== this.canvas) return; // a canvas already replaced by a change of look
        this.deck = null; this.root.classList.add('flat'); }); } catch { this.deck = null; this.root.classList.add('flat'); }
      this.deck?.resize(this.w, this.h); if (this.quiet || this.studio) this.intro = 1; this.text(); this.step(0); this.host.eventService.renderingFinished(o); if (!this.filmed) this.go();
    } catch (e) { this.host.eventService.renderingFailed(o, String((e as Error).message)); }
  }
  private choose(d: Departure) { this.dep = d; this.deck?.setData(d, this.data!.seats); this.shown = this.hold; this.settle = 1; }
  private money(n: number) { return Math.round(n).toLocaleString(this.host.locale || 'en-US') + ' MAD'; }
  setHold(h: number) { this.hold = h; this.settle = 0; this.text(); this.go(); }
  private text() {
    const d = this.dep, now = outcome(d, this.hold), zero = outcome(d, 0), low = best(d), all = now.made + now.missed, gain = zero.cost - now.cost, s = this.data!.seats;
    this.root.dataset.view = this.view;
    if (this.view === 'cabin') {
      const avg = (f: (x: typeof s[0]) => boolean) => { const a = s.filter(f); return a.length ? Math.round(a.reduce((n, x) => n + x.share, 0) / a.length * 100) : 0; }, middle = (x: typeof s[0]) => !x.business && 'BEJ'.includes(x.letter);
      this.title.textContent = `Middle seats sell ${avg(middle)}% of days, the rest ${avg(x => !middle(x))}%`; this.detail.textContent = `Column height is the share of days each seat was sold. Blue seats sell least.`;
    } else {
      this.title.textContent = !this.hold ? `${d.name}: leave on time and ${now.missed} people miss it` : gain > 0 ? `${d.name}: wait ${this.hold} minutes and save ${this.money(gain)}` : `${d.name}: waiting ${this.hold} minutes costs ${this.money(-gain)} more`;
      this.detail.textContent = `${now.made} of ${all} connecting passengers board. ` + (this.hold ? `${now.delayed.toLocaleString(this.host.locale || 'en-US')} people leave late${now.delayed > d.booked ? `, ${d.next} of them on the next flight` : ''}.` : 'Nobody else is delayed.');
    }
    this.views.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.view === this.view)));
    const deps = this.data!.departures; this.picks.replaceChildren(); if (deps.length > 1) for (const q of deps) { const b = el('button', '', this.picks, q.name); b.setAttribute('aria-pressed', String(q === d)); b.onclick = () => { this.choose(q); this.text(); this.go(); }; }
    // Cost of every hold, with the control on the same axis.
    const costs = HOLDS.map(h => outcome(d, h)), top = Math.max(...costs.map(c => c.cost)), keep = this.runway.querySelector('input') === document.activeElement; this.runway.replaceChildren();
    const bars = el('div', 'bars', this.runway); for (const c of costs) { const b = el('button', 'bar' + (c.hold === this.hold ? ' on' : '') + (c.hold === low.hold ? ' low' : ''), bars); b.tabIndex = -1; b.onclick = () => this.setHold(c.hold); b.title = `${c.hold} min: ${this.money(c.cost)}`; el('span', 'cost', b, Math.round(c.cost / 1000) + 'k'); const k = el('span', 'stack', b); el('i', 'wait', k).style.height = `calc(${(c.holding / top).toFixed(4)} * var(--tall))`; el('i', 'miss', k).style.height = `calc(${(c.rebooking / top).toFixed(4)} * var(--tall))`; }
    const line = el('div', 'line', this.runway), input = el('input', '', line); Object.assign(input, { type: 'range', min: '0', max: '40', step: '5' }); input.value = String(this.hold); input.setAttribute('aria-label', 'Hold in minutes'); input.setAttribute('aria-valuetext', `${this.hold} minutes. ${this.title.textContent}`); input.oninput = () => this.setHold(+input.value); if (keep) input.focus();
    const ticks = el('div', 'ticks', this.runway); for (const c of costs) el('span', c.hold === low.hold ? 'low' : '', ticks, c.hold === low.hold ? `${c.hold}, lowest cost` : String(c.hold));
    const key = el('div', 'key', this.runway); el('span', 'k-miss', key, 'Rebooking people who miss it'); el('span', 'k-wait', key, 'Delaying everyone else'); el('span', '', key, 'Minutes held, cost in thousand MAD');
    this.table.replaceChildren(); for (const r of [['Inbound', 'People', 'Minutes short', 'Outcome'], ...d.inbound.map(i => [i.name, String(i.people), String(i.short), i.short <= this.hold ? 'Boards' : 'Misses'])]) { const tr = el('tr', '', this.table); for (const c of r) el('td', '', tr, c); }
    this.label();
  }
  private label() { // one tag per group still on the apron
    this.tags.replaceChildren(); const d = this.dep;
    if (this.studio) { const all = d.inbound.reduce((n, g) => n + g.people, 0), b = el('span', 'tag seats', this.tags); b.dataset.seats = '1'; el('b', '', b, String(d.booked - all)); el('span', '', b, 'already seated'); }
    d.inbound.forEach((g, i) => { const b = el('button', 'tag' + (g.short <= this.hold ? ' in' : ''), this.tags); b.dataset.group = String(i); el('b', '', b, g.name); el('span', '', b, `${g.people} people, ${g.short} min away`); b.onclick = () => this.picker.select(this.ids[g.row]); });
    if (d.next) el('span', 'next', this.tags).dataset.next = '1';
  }
  private place(p: Pose) {
    if (!this.deck) return; const quiet = p.rise > .02 || p.roll > 0 || this.intro < .75;
    for (const t of this.tags.children as any as HTMLElement[]) {
      let at: { x: number; y: number; shown: boolean }, on = !quiet;
      if (t.dataset.group) { const g = this.dep.inbound[+t.dataset.group], left = g.short - p.hold; const v = this.deck.approach(+t.dataset.group, Math.max(.2, left) + g.people * .15); v.y += 2.6; at = this.deck.project(v, this.w, this.h); on = on && left > 0; (t.lastChild as HTMLElement).textContent = this.studio ? (g.short > this.hold && p.settle === 1 ? `${g.people} miss it by ${Math.ceil(left)} min` : `${g.people} on the way, ${Math.max(0, Math.ceil(left))} min`) : `${g.people} people, ${Math.ceil(left)} min away`; t.classList.toggle('late', this.studio && g.short > this.hold && p.settle === 1); }
      else if (t.dataset.seats) at = this.deck.project(new THREE.Vector3(9, 2.6, 0), this.w, this.h);
      else { at = this.deck.project(this.studio ? this.deck.crowdCentre.clone().add(new THREE.Vector3(-13, 3.4, 0)) : this.deck.crowdCentre, this.w, this.h); const late = p.hold > this.dep.buffer; t.textContent = late ? (this.studio ? `Next flight, ${this.dep.next} people leave late` : `${this.dep.next} people on the next flight leave late too`) : this.studio ? `Next flight, ${this.dep.next} people on time` : `${this.dep.next} people wait for the next flight`; t.classList.toggle('late', late); }
      t.style.transform = `translate(${at.x.toFixed(1)}px,${at.y.toFixed(1)}px) translate(-50%,-100%)${this.studio ? ' translateY(-16px)' : ''}`; t.style.opacity = on && at.shown && at.x > 40 && at.x < this.w - 40 && ((this.studio && at.y > this.h * .06 && at.y < this.h * .93) || (!this.studio && at.y > this.h * (t.dataset.next ? .27 : .16) && at.y < this.h * .8)) ? '1' : '0';
    }
  }
  private go() { if (!this.raf && !this.filmed && this.data) { this.last = performance.now(); this.raf = requestAnimationFrame(t => this.loop(t)); } }
  private loop(t: number) { this.raf = 0; const dt = Math.min(.05, (t - this.last) / 1000); this.last = t; if (this.step(this.quiet ? 10 : dt)) this.raf = requestAnimationFrame(n => this.loop(n)); }
  /** Advance the eased state; returns true while something still moves, so an idle report costs nothing. */
  private step(dt: number) {
    const gap = this.hold - this.shown, pace = Math.max(7, Math.abs(gap) * 1.4) * dt; this.shown = Math.abs(gap) <= pace ? this.hold : this.shown + Math.sign(gap) * pace;
    if (this.shown === this.hold) this.settle = Math.min(1, this.settle + dt * .8);
    const want = this.view === 'cabin' ? 1 : 0; this.blend = want > this.blend ? Math.min(1, this.blend + dt * .55) : Math.max(0, this.blend - dt * .8); this.intro = Math.min(1, this.intro + dt * .22);
    this.draw(); return this.shown !== this.hold || this.settle < 1 || this.blend !== want || this.intro < 1;
  }
  private draw() {
    const s = (t: number) => t * t * t * (t * (t * 6 - 15) + 10), b = s(this.blend), i = s(this.intro), from: [number, number, number] = [-58, -2.2, 35];
    const a = this.studio ? STUDIO : CAMERA.apron, c = CAMERA.cabin, eye = new THREE.Vector3(...a.eye.map((v, k) => mix(mix(from[k], v, i), c.eye[k], b)) as [number, number, number]), look = new THREE.Vector3(...a.look.map((v, k) => mix(v, c.look[k], b)) as [number, number, number]);
    const off = eye.sub(look), sp = new THREE.Spherical().setFromVector3(off); sp.theta += this.turn; sp.phi = Math.max(.25, Math.min(1.5, sp.phi - this.tilt)); sp.radius *= Math.max(1, (this.studio ? 1.5 : 1.62) / (this.w / this.h)); eye.setFromSpherical(sp).add(look);
    this.frame({ hold: this.shown, settle: this.settle, cut: mix(-32, 34, i), lift: b, rise: Math.max(0, b * 1.6 - .6), leave: this.studio && this.shown === this.hold ? this.settle : 0, roll: 0, eye: eye.toArray() as any, look: look.toArray() as any, fov: a.fov });
  }
  frame(p: Pose, time = performance.now() / 1000) { this.deck?.pose(p, p.hold === this.hold ? -1 : time); this.place(p); }
  /** Scripted playback for recordings: the caller supplies every frame, the visual supplies every number. */
  film(p: Pose, hold: number, view: View, time: number) { this.filmed = true; cancelAnimationFrame(this.raf); this.raf = 0; this.intro = 1; if (hold !== this.hold || view !== this.view) { this.hold = hold; this.view = view; this.text(); } this.deck?.pose(p, time); this.place(p); }
  get facts() { return { departure: this.dep, outcomes: HOLDS.map(h => outcome(this.dep, h)), best: best(this.dep), seats: this.data!.seats.length, drawn: !!this.deck }; }
  destroy() { cancelAnimationFrame(this.raf); this.deck?.dispose(); this.deck = null; }
}
