import '../style/visual.less';
import * as THREE from 'three';
import powerbi from 'powerbi-visuals-api';
import { parse, type View } from './model';
import { World } from './world';

/** Power BI adapter. One text measure carries the figures and the selection. `look.view` chooses the form of the cloud. */
export class Visual implements powerbi.extensibility.visual.IVisual {
  private root: HTMLElement; private canvas = document.createElement('canvas'); private layer = document.createElement('div'); private table = document.createElement('table');
  private world: World | null = null; private nodes: HTMLElement[] = []; private text = ''; private view: View = 'brain'; private time = 0; private last = 0; private raf = 0; private busy = 0; private filmed = false; private w = 0; private h = 0;
  private quiet = matchMedia('(prefers-reduced-motion: reduce)').matches; private events: powerbi.extensibility.IVisualEventService;
  constructor(options: powerbi.extensibility.visual.VisualConstructorOptions) {
    this.root = options.element; this.events = options.host.eventService; this.root.classList.add('mind'); this.layer.className = 'layer'; this.root.append(this.canvas, this.layer, this.table);
    try { this.world = new World(new THREE.WebGLRenderer({ canvas: this.canvas, antialias: false, powerPreference: 'high-performance' })); } catch { this.root.classList.add('plain'); }
    let drag: [number, number] | null = null; const wake = () => { this.busy = performance.now(); this.run(); };
    this.canvas.onpointerdown = e => { drag = [e.clientX, e.clientY]; this.canvas.setPointerCapture(e.pointerId); wake(); }; this.canvas.onpointerup = this.canvas.onpointercancel = () => (drag = null);
    this.canvas.onpointermove = e => { wake(); if (!drag || !this.world) return; this.world.turn += (e.clientX - drag[0]) * .006; this.world.tilt = Math.max(-.7, Math.min(.7, this.world.tilt + (e.clientY - drag[1]) * .004)); drag = [e.clientX, e.clientY]; if (this.quiet) this.draw(); };
    this.canvas.ondblclick = () => { if (this.world) this.world.turn = this.world.tilt = 0; wake(); if (this.quiet) this.draw(); };
  }
  update(options: powerbi.extensibility.visual.VisualUpdateOptions) {
    this.events.renderingStarted(options);
    try {
      const data = options.dataViews?.[0], field = (role: string) => { const i = data?.table?.columns?.findIndex(c => c.roles?.[role]) ?? -1; return i < 0 ? undefined : data!.table!.rows?.[0]?.[i]; }, cell = field('Scene'), past = field('Before'), from = data?.metadata?.objects?.look?.from as View | undefined, view = (data?.metadata?.objects?.look?.view as View) || 'brain', { width, height } = options.viewport;
      if (width !== this.w || height !== this.h) { this.w = width; this.h = height; this.world?.size(width, height, Math.min(2, devicePixelRatio || 1)); }
      if (typeof cell === 'string' && cell && (cell !== this.text || view !== this.view)) {
        const model = parse(cell); this.text = cell; this.view = view; this.world?.show(view, model, this.time, typeof past === 'string' && past && from ? { view: from, model: parse(past) } : undefined); this.nodes = []; this.layer.replaceChildren();
        this.table.replaceChildren(...model.items.map(i => { const r = document.createElement('tr'); [i.name, i.note, String(i.values[view === 'signal' ? 4 : 0]).replace('.', ',')].forEach(x => (r.insertCell().textContent = x)); return r; }));
      }
      this.busy = performance.now(); if (this.quiet) { this.time += 30; this.draw(); } else this.run();
      this.events.renderingFinished(options);
    } catch (e) { this.events.renderingFailed(options, String(e)); }
  }
  /** Draws an exact moment, for a recording. */
  film(t: number) { this.filmed = true; cancelAnimationFrame(this.raf); this.raf = 0; this.time = t; this.draw(); }
  private run() { // rests after 60 seconds without a gesture
    if (this.raf || this.filmed || this.quiet || !this.world || !this.text) return; this.last = performance.now();
    const loop = (now: number) => { this.time += Math.min(.05, Math.max(0, now - this.last) / 1000); this.last = now; this.draw(); this.raf = now - this.busy < 60000 ? requestAnimationFrame(loop) : 0; }; this.raf = requestAnimationFrame(loop);
  }
  private draw() {
    const world = this.world; if (!world || !this.text || !this.w) return; world.render(this.time);
    world.tags.forEach((tag, i) => {
      const n = (this.nodes[i] ??= (() => { const e = document.createElement('div'); for (const [k, v] of [['b', tag.value], ['span', tag.title], ['i', tag.note]]) { if (!v) continue; const c = document.createElement(k); c.textContent = v; e.append(c); } e.className = tag.small ? 'small' : ''; e.style.setProperty('--c', tag.tint); this.layer.append(e); return e; })());
      n.style.transform = `translate(${(tag.x + (tag.dx ?? 0)).toFixed(1)}px,${(tag.y + (tag.dy ?? 0)).toFixed(1)}px) translate(-50%,-50%)`; n.style.opacity = tag.o.toFixed(3);
    });
  }
  destroy() { cancelAnimationFrame(this.raf); this.world?.dispose(); }
}
