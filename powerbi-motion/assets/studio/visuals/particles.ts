import "pixi.js/unsafe-eval"; // Avoids runtime code generation, which strict hosts block.
import { Application, Container, Graphics, Particle, ParticleContainer, Text } from "pixi.js";
import { Studio } from "../base";

type Stream = { from: number[]; to: number[]; speed: number; dots: { p: Particle; t: number; off: number }[] };
export class Visual extends Studio {
  private app?: Application;
  private scene?: Container;
  private streams: Stream[] = [];
  constructor(o: any) { super(o, "particles"); }
  protected async draw(changed: boolean) {
    if (!this.app) {
      this.stage.replaceChildren();
      const app = new Application();
      await app.init({ width: this.width, height: this.height, backgroundAlpha: 0, antialias: true, preference: "webgl", autoDensity: true, resolution: Math.min(2, devicePixelRatio || 1) });
      this.app = app;
      this.stage.append(app.canvas);
      app.ticker.add(t => this.tick(this.still ? 0 : t.deltaMS));
      changed = true;
    }
    this.app.renderer.resize(this.width, this.height);
    this.scene?.destroy({ children: true });
    const scene = (this.scene = new Container()), w = this.width, h = this.height;
    this.app.stage.addChild(scene);
    const total = this.rows.reduce((s, r) => s + Math.max(0, r.Value), 0) || 1;
    const column = (role: string, x: number) => {
      const names = this.distinct(role), gap = 14, free = h - 30 - gap * (names.length - 1); let y = 15;
      return new Map(names.map(n => { const size = Math.max(4, (free * this.rows.filter(r => String(r[role]) === n).reduce((s, r) => s + Math.max(0, r.Value), 0)) / total), slot = { x, y, size, used: 0 }; y += size + gap; return [n, slot]; }));
    };
    const left = column("Source", 110), right = column("Target", w - 122);
    const dot = this.app.renderer.generateTexture(new Graphics().circle(4, 4, 4).fill("#ffffff"));
    this.streams = this.rows.filter(r => r.Value > 0).map(r => {
      const a = left.get(String(r.Source)), b = right.get(String(r.Target)), ha = (a.size * r.Value) / sum(this.rows, "Source", r), hb = (b.size * r.Value) / sum(this.rows, "Target", r);
      const ya = a.y + a.used, yb = b.y + b.used, color = this.color(String(r.Source)), mid = (a.x + b.x) / 2, on = this.chosen < 0 || this.chosen === r.index;
      a.used += ha; b.used += hb;
      const band = new Graphics().moveTo(a.x + 12, ya).bezierCurveTo(mid, ya, mid, yb, b.x, yb).lineTo(b.x, yb + hb).bezierCurveTo(mid, yb + hb, mid, ya + ha, a.x + 12, ya + ha).closePath().fill({ color, alpha: on ? 0.16 : 0.04 });
      band.eventMode = "static"; band.cursor = "pointer";
      band.on("pointertap", () => this.pick(r)); band.on("pointermove", e => this.hover(r, e.clientX, e.clientY)); band.on("pointerout", () => this.hover(undefined));
      const box = new ParticleContainer({ dynamicProperties: { position: true } });
      const dots = Array.from({ length: on ? Math.round(8 + (420 * r.Value) / total) : 0 }, () => { const p = new Particle({ texture: dot, tint: color, scaleX: 0.55, scaleY: 0.55, alpha: 0.9 }); box.addParticle(p); return { p, t: Math.random(), off: Math.random() }; });
      box.eventMode = "none";
      scene.addChild(band, box);
      return { from: [a.x + 12, ya, ha], to: [b.x, yb, hb], speed: 0.00016 + Math.random() * 0.00004, dots };
    });
    for (const [side, map] of [[0, left], [1, right]] as const) for (const [name, s] of map) {
      scene.addChild(new Graphics().roundRect(s.x, s.y, 12, s.size, 3).fill(side ? this.muted : this.color(name)));
      const t = new Text({ text: name, style: { fontFamily: "Segoe UI, Arial", fontSize: 13, fontWeight: "600", fill: this.ink } });
      t.anchor.set(side ? 0 : 1, 0.5); t.position.set(side ? s.x + 20 : s.x - 8, s.y + s.size / 2);
      scene.addChild(t);
    }
    this.tick(0);
    this.app.render();
  }
  private tick(ms: number) {
    for (const s of this.streams) for (const d of s.dots) {
      d.t = (d.t + ms * s.speed) % 1;
      const t = d.t, e = t * t * (3 - 2 * t), [x0, y0, h0] = s.from, [x1, y1, h1] = s.to;
      d.p.x = x0 + (x1 - x0) * t - 2; d.p.y = y0 + (y1 - y0) * e + d.off * Math.max(0, h0 + (h1 - h0) * e - 4);
    }
  }
  protected clear() { this.streams = []; this.app?.destroy(true, { children: true, texture: true }); this.app = this.scene = undefined; }
}
const sum = (rows: any[], role: string, r: any) => rows.filter(x => x[role] === r[role]).reduce((s, x) => s + Math.max(0, x.Value), 0) || 1;
