import lottie, { AnimationItem } from "lottie-web/build/player/lottie_light";
import { Studio } from "../base";

const still = (k: any) => ({ a: 0, k }), ease = { i: { x: [0.4], y: [1] }, o: { x: [0.6], y: [0] } };
const move = (...keys: [number, any][]) => ({ a: 1, k: keys.map(([t, s]) => ({ t, s: Array.isArray(s) ? s : [s], ...ease })) });
const rgb = (hex: string) => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255).concat(1);
const layer = (ind: number, shapes: any[], ks = {}) => ({ ddd: 0, ind, ty: 4, nm: "l" + ind, sr: 1, ao: 0, ip: 0, op: 90, st: 0, bm: 0, ks: { o: still(100), r: still(0), p: still([50, 50, 0]), a: still([0, 0, 0]), s: still([100, 100, 100]), ...ks }, shapes: [{ ty: "gr", nm: "g", it: [...shapes, { ty: "tr", p: still([0, 0]), a: still([0, 0]), s: still([100, 100]), r: still(0), o: still(100) }] }] });
const path = (points: number[][], closed = false) => ({ ty: "sh", nm: "p", ks: still({ i: points.map(() => [0, 0]), o: points.map(() => [0, 0]), v: points, c: closed }) });
const stroke = (c: string, w: number) => ({ ty: "st", nm: "s", c: still(rgb(c)), o: still(100), w: still(w), lc: 2, lj: 2 });
const ring = (d: number) => ({ ty: "el", nm: "e", p: still([0, 0]), s: still([d, d]) });
const trim = { ty: "tm", nm: "t", s: still(0), e: move([10, 0], [45, 100]), o: still(0), m: 1 };

/** Original animation data built here, so no third-party artwork is embedded. state: 0 good, 1 warning, 2 bad. */
export function signal(state: number, color: string) {
  const mark = [[[-16, 1], [-5, 12], [17, -12]], [[0, -16], [0, 6]], [[-12, -12], [12, 12]]][state];
  const layers: any[] = [layer(1, [path(mark), stroke(color, 7), trim])];
  if (state === 1) layers.push(layer(2, [path([[0, 17], [0, 17.1]]), stroke(color, 8)]));
  if (state === 2) layers.push(layer(2, [path([[12, -12], [-12, 12]]), stroke(color, 7), trim]));
  layers.push(layer(3, [ring(70), stroke(color, 5)]));
  if (state) layers.push(layer(4, [ring(70), stroke(color, 3)], { s: move([0, [100, 100, 100]], [80, [138, 138, 100]]), o: move([0, 70], [80, 0]) }));
  return { v: "5.7.0", fr: 30, ip: 0, op: 90, w: 100, h: 100, nm: "signal", ddd: 0, assets: [], layers };
}
export class Visual extends Studio {
  private players: AnimationItem[] = [];
  constructor(o: any) { super(o, "signals"); }
  protected draw(changed: boolean) {
    this.clear();
    this.stage.replaceChildren();
    const n = this.rows.length, cols = Math.max(1, Math.min(n, Math.round(Math.sqrt((n * this.width) / this.height / 1.9)))), lower = this.variant === "lowerIsBetter";
    this.stage.style.cssText = `display:grid;grid-template-columns:repeat(${cols},1fr);gap:10px;padding:10px;overflow:auto`;
    for (const r of this.rows) {
      const gap = r.Reference ? ((r.Value - r.Reference) / Math.abs(r.Reference)) * (lower ? -1 : 1) : 0, state = gap >= 0 ? 0 : gap >= -0.1 ? 1 : 2, color = this.risk(state / 2);
      const tile = this.element(this.stage, "button");
      tile.style.cssText = `display:flex;align-items:center;gap:12px;border:1px solid ${r.index === this.chosen ? color : this.line};border-radius:10px;background:none;color:${this.ink};font:inherit;text-align:left;padding:8px 12px;cursor:pointer;min-height:70px`;
      tile.onclick = () => this.pick(r);
      const icon = this.element(tile, "span"), words = this.element(tile, "span");
      icon.style.cssText = "width:62px;height:62px;flex:none";
      this.element(words, "div", "", String(r.Label)).style.cssText = `color:${this.muted};font-weight:600`;
      this.element(words, "div", "", this.format(r.Value)).style.cssText = "font-size:24px;font-weight:700";
      this.element(words, "div", "", ["On target", "Close to target", "Off target"][state]).style.cssText = `color:${color};font-weight:600`;
      const p = lottie.loadAnimation({ container: icon, renderer: "svg", loop: state > 0 && !this.still, autoplay: changed && !this.still, animationData: signal(state, color) });
      if (this.still || !changed) p.goToAndStop(60, true);
      this.players.push(p);
    }
    return new Promise<void>(done => setTimeout(done, this.still ? 40 : 1600));
  }
  protected clear() { this.players.forEach(p => p.destroy()); this.players = []; }
}
