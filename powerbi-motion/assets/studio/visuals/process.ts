import { Graph } from "@antv/x6";
import { Studio } from "../base";

export class Visual extends Studio {
  private graph?: Graph;
  constructor(o: any) { super(o, "process"); }
  /** Value is the time spent on the link from Source to Target. The slowest link is the bottleneck. */
  protected draw() {
    this.clear();
    this.stage.replaceChildren();
    const names = this.distinct("Source", "Target"), level = new Map(names.map(n => [n, 0])), across = this.variant === "horizontal";
    for (let i = 0; i < names.length; i++) for (const r of this.rows) level.set(String(r.Target), Math.max(level.get(String(r.Target)), Math.min(names.length - 1, level.get(String(r.Source)) + 1)));
    const used = [...new Set(level.values())].sort((a, b) => a - b), lanes = used.map(l => names.filter(n => level.get(n) === l));
    const most = Math.max(...lanes.map(l => l.length)), slow = Math.max(...this.rows.map(r => r.Value));
    const cw = this.width / (across ? lanes.length : most), ch = this.height / (across ? most : lanes.length), w = Math.max(70, Math.min(150, cw * 0.58)), h = Math.max(30, Math.min(54, ch * 0.45));
    const holder = this.element(this.stage, "div");
    const graph = (this.graph = new Graph({ container: holder, width: this.width, height: this.height, interacting: false, background: { color: this.paper }, async: false } as any));
    lanes.forEach((lane, i) => lane.forEach((id, j) => {
      const a = (i + 0.5) / lanes.length, b = (j + 0.5) / lane.length, x = (across ? a : b) * this.width, y = (across ? b : a) * this.height;
      graph.addNode({ id, shape: "rect", x: x - w / 2, y: y - h / 2, width: w, height: h, label: id, attrs: { body: { fill: this.paper, stroke: this.color(id), strokeWidth: 2, rx: 8, ry: 8 }, label: { fill: this.ink, fontSize: 12, fontWeight: 600, textWrap: { width: -12, height: -6, ellipsis: true } } } });
    }));
    for (const r of this.rows) {
      const worst = r.Value === slow, on = this.chosen < 0 || this.chosen === r.index, color = worst ? this.risk(1) : this.muted;
      const edge = graph.addEdge({ id: "e" + r.index, source: String(r.Source), target: String(r.Target), connector: { name: "smooth", args: { direction: across ? "H" : "V" } }, attrs: { line: { stroke: color, strokeWidth: 1.5 + (4 * r.Value) / slow, opacity: on ? 1 : 0.25, targetMarker: "classic", strokeDasharray: "10 5" } }, labels: [{ attrs: { label: { text: this.format(r.Value) + (worst ? "  ● slowest" : ""), fill: color, fontWeight: 700, fontSize: 12 }, body: { fill: this.paper } } }] } as any);
      if (!this.still) holder.querySelector(`[data-cell-id="${edge.id}"]`)?.querySelectorAll("path").forEach(p => p.animate([{ strokeDashoffset: 30 }, { strokeDashoffset: 0 }], { duration: 600 + (2600 * r.Value) / slow, iterations: Infinity }));
    }
    graph.on("edge:click", ({ edge }: any) => this.pick(this.rows.find(r => "e" + r.index === edge.id)));
    graph.on("edge:mousemove", ({ edge, e }: any) => this.hover(this.rows.find(r => "e" + r.index === edge.id), e.clientX, e.clientY));
    graph.on("edge:mouseleave", () => this.hover(undefined));
    return new Promise<void>(done => requestAnimationFrame(() => done()));
  }
  protected clear() { this.graph?.dispose(); this.graph = undefined; }
}
