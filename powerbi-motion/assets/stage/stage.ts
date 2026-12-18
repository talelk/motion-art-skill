// Shared base for 3D objects that sit inside a dashboard page: transparent canvas, studio light, labels, drag, selection, idle when still.
import * as THREE from 'three';
import powerbi from 'powerbi-visuals-api';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

export const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls: string, parent: Element, text = '') => { const e = document.createElement(tag); e.className = cls; e.textContent = text; parent.appendChild(e); return e; };
export const ease = (t: number) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
export interface Label { at: THREE.Vector3; node: HTMLElement; side?: number; hidden?: boolean }
export const column = (table: any, role: string) => table.columns.findIndex((c: any) => c.roles?.[role]);

export abstract class Stage implements powerbi.extensibility.visual.IVisual {
  protected root: HTMLElement; protected canvas: HTMLCanvasElement; protected tags: HTMLElement; protected wires: SVGSVGElement; protected tip: HTMLElement; protected note: HTMLElement; protected reader: HTMLTableElement;
  protected host: powerbi.extensibility.visual.IVisualHost; protected picker: powerbi.extensibility.ISelectionManager;
  protected renderer: THREE.WebGLRenderer | null = null; protected scene = new THREE.Scene(); protected camera = new THREE.PerspectiveCamera(20, 1, 1, 900);
  protected w = 1; protected h = 1; protected dark = false; protected turn = 0; protected tilt = 0; protected labels: Label[] = []; protected env: THREE.Texture | null = null;
  protected quiet = matchMedia('(prefers-reduced-motion: reduce)').matches; private raf = 0; private last = 0; private filmed = false; private shape = '';
  protected ink = { teal: '#0F7F8B', soft: '#7FC4CC', amber: '#F2A01F', red: '#DC4437', quiet: '#DCE5E8', ink: '#0B2730' };

  constructor(o: powerbi.extensibility.visual.VisualConstructorOptions, name: string) {
    this.host = o.host; this.picker = o.host.createSelectionManager();
    this.root = el('div', 'stage3d ' + name, o.element); this.canvas = el('canvas', 'canvas', this.root); this.canvas.setAttribute('aria-hidden', 'true');
    this.wires = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); this.wires.setAttribute('class', 'wires'); this.root.appendChild(this.wires);
    this.tags = el('div', 'tags', this.root); this.tip = el('div', 'tip', this.root); this.note = el('div', 'note', this.root); this.reader = el('table', 'reader', this.root);
    let x = 0, y = 0, down = false, moved = 0;
    this.canvas.onpointerdown = e => { down = true; moved = 0; x = e.clientX; y = e.clientY; this.canvas.setPointerCapture(e.pointerId); };
    this.canvas.onpointermove = e => {
      if (down) { moved += Math.abs(e.clientX - x) + Math.abs(e.clientY - y); this.turn -= (e.clientX - x) * .004; this.tilt += (e.clientY - y) * .003; x = e.clientX; y = e.clientY; this.bound(); this.go(); return; }
      const r = this.canvas.getBoundingClientRect(), k = this.w / r.width, hit = this.renderer ? this.hover(this.ray((e.clientX - r.left) * k, (e.clientY - r.top) * k)) : ''; this.canvas.style.cursor = hit ? 'pointer' : 'grab';
      this.tip.textContent = hit; this.tip.style.opacity = hit ? '1' : '0'; this.tip.style.transform = `translate(${Math.min(this.w - 190, (e.clientX - r.left) * k + 14)}px,${Math.max(4, (e.clientY - r.top) * k - 40)}px)`;
    };
    this.canvas.onpointerleave = () => { this.tip.style.opacity = '0'; };
    this.canvas.onpointerup = e => { down = false; if (moved < 5) { const r = this.canvas.getBoundingClientRect(), k = this.w / r.width; this.click(this.ray((e.clientX - r.left) * k, (e.clientY - r.top) * k), e.ctrlKey || e.metaKey); } };
    this.canvas.onpointercancel = () => { down = false; };
    this.root.oncontextmenu = e => { e.preventDefault(); this.picker.showContextMenu({} as any, { x: e.clientX, y: e.clientY }); };
  }
  /** Colours set by the report as JSON, for example {"teal":"#004899"}. They also reach the labels. */
  protected palette: Record<string, string> = {};
  /** Read rows. Return a message when fields are missing, otherwise an empty string. */
  protected abstract read(table: any, objects: any): string;
  protected abstract build(): void; // fill the empty scene from the data
  protected abstract pose(): void; // camera and moving parts for the current state
  protected abstract step(dt: number): boolean; // advance motion, true while something moves
  protected abstract hover(ray: THREE.Raycaster): string;
  protected abstract click(ray: THREE.Raycaster, more: boolean): void;
  protected bound() { this.turn = Math.max(-.6, Math.min(.6, this.turn)); this.tilt = Math.max(-.3, Math.min(.3, this.tilt)); }
  protected ray(x: number, y: number) { const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(x / this.w * 2 - 1, 1 - y / this.h * 2), this.camera); return r; }

  update(o: powerbi.extensibility.visual.VisualUpdateOptions) {
    this.host.eventService.renderingStarted(o);
    try {
      this.w = Math.max(1, o.viewport.width); this.h = Math.max(1, o.viewport.height); this.root.style.width = this.w + 'px'; this.root.style.height = this.h + 'px'; this.wires.setAttribute('viewBox', `0 0 ${this.w} ${this.h}`);
      const view = o.dataViews?.[0], table = view?.table, dark = !!table?.rows?.length && column(table, 'Dark') >= 0 && table.rows[0][column(table, 'Dark')] === 1;
      const message = table?.rows?.length ? this.read(table, view.metadata?.objects ?? {}) : 'Nothing matches this selection. Clear a filter to see the model.';
      this.note.textContent = message; this.root.classList.toggle('empty', !!message); if (message) return this.host.eventService.renderingFinished(o);
      if (!this.renderer && !this.root.classList.contains('flat')) try { this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: true }); this.light();
        this.canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.renderer = null; this.root.classList.add('flat'); }); } catch { this.renderer = null; this.root.classList.add('flat'); }
      const shape = this.key() + dark; if (shape !== this.shape) { this.shape = shape; this.dark = dark; this.root.classList.toggle('dark', dark); this.theme(); this.clear(); if (this.renderer) this.build(); }
      this.resize(); this.change(); this.step(0); this.draw(); this.host.eventService.renderingFinished(o); if (!this.filmed) this.go();
    } catch (e) { this.host.eventService.renderingFailed(o, String((e as Error).message)); }
  }
  protected abstract key(): string; // scene is rebuilt only when this changes
  protected abstract change(): void; // new selection or values on the same scene
  private theme() { this.ink = this.dark ? { teal: '#3FB2BD', soft: '#2C6E78', amber: '#FFB53E', red: '#FF7364', quiet: '#29474F', ink: '#F1F8F9' } : { teal: '#0F7F8B', soft: '#7FC4CC', amber: '#F2A01F', red: '#DC4437', quiet: '#DCE5E8', ink: '#0B2730' }; Object.assign(this.ink, this.palette); for (const [k, v] of Object.entries(this.palette)) this.root.style.setProperty('--' + k, v); }
  private light() {
    const r = this.renderer!; r.setClearColor(0, 0); r.toneMapping = THREE.NeutralToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
    const p = new THREE.PMREMGenerator(r); this.env = p.fromScene(new RoomEnvironment(), .04).texture; p.dispose();
  }
  private clear() {
    this.scene.traverse((o: any) => { o.geometry?.dispose(); for (const m of [o.material].flat()) m?.dispose?.(); }); this.scene.clear(); this.tags.replaceChildren(); this.wires.replaceChildren(); this.labels = [];
    this.scene.environment = this.env; this.scene.environmentIntensity = this.dark ? .42 : .66; if (this.renderer) this.renderer.toneMappingExposure = this.dark ? .95 : 1.08;
  }
  private resize() { const r = this.renderer; if (!r) return; r.setPixelRatio(Math.min(2, devicePixelRatio)); r.setSize(this.w, this.h, false); this.camera.aspect = this.w / this.h; this.camera.updateProjectionMatrix(); }
  protected project(v: THREE.Vector3) { const p = v.clone().project(this.camera); return { x: (p.x * .5 + .5) * this.w, y: (-p.y * .5 + .5) * this.h }; }
  protected draw() { if (!this.renderer) return; this.pose(); this.camera.updateMatrixWorld(); this.place(); this.renderer.render(this.scene, this.camera); }
  /** Default labels stand above their point on a short pin. */
  protected place() { for (const l of this.labels) { const p = this.project(l.at); l.node.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px) translate(-50%,-100%) translateY(${-22 - (l.side ?? 0)}px)`; l.node.style.setProperty('--pin', 21 + (l.side ?? 0) + 'px'); l.node.style.opacity = l.hidden ? '0' : '1'; } }
  protected go() { if (!this.raf && !this.filmed && this.renderer) { this.last = performance.now(); this.raf = requestAnimationFrame(t => this.loop(t)); } }
  private loop(t: number) { this.raf = 0; if (t - this.last < 30) { this.raf = requestAnimationFrame(n => this.loop(n)); return; } // 30 frames a second is enough for slow motion
    const dt = this.quiet ? 10 : Math.min(.05, (t - this.last) / 1000); this.last = t; const more = this.step(dt); this.draw(); if (more) this.raf = requestAnimationFrame(n => this.loop(n)); }
  /** Scripted playback: advance by a fixed time, for recordings. */
  film(dt: number) { this.filmed = true; cancelAnimationFrame(this.raf); this.raf = 0; this.step(dt); this.draw(); }
  destroy() { cancelAnimationFrame(this.raf); this.clear(); this.env?.dispose(); this.renderer?.dispose(); this.renderer = null; }
}
