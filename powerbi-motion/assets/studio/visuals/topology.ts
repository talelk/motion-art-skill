import { Graph } from "@antv/g6";
import { Studio } from "../base";

export class Visual extends Studio {
  private graph?: Graph;
  constructor(o: any) { super(o, "topology"); }
  /** Value is the risk of the source node, from 0 to 1. Selecting a link highlights everything downstream of its source. */
  protected async draw(changed: boolean) {
    const names = this.distinct("Source", "Target"), own = new Map<string, number>();
    this.rows.forEach(r => own.set(String(r.Source), Math.max(own.get(String(r.Source)) ?? 0, r.Value)));
    const start = this.rows.find(r => r.index === this.chosen), reached = new Set<string>(start ? [String(start.Source)] : names);
    if (start) for (let grew = true; grew; ) { grew = false; for (const r of this.rows) if (reached.has(String(r.Source)) && !reached.has(String(r.Target))) { reached.add(String(r.Target)); grew = true; } }
    const size = Math.max(16, Math.min(38, 260 / Math.sqrt(names.length)));
    const data = {
      nodes: names.map(id => ({ id, style: { size, fill: own.has(id) ? this.risk(own.get(id)) : this.muted, stroke: this.paper, lineWidth: 2, opacity: reached.has(id) ? 1 : 0.2, labelText: id, labelFill: this.ink, labelFontSize: 12, labelStroke: this.paper, labelLineWidth: 4, labelFontWeight: 600, labelPlacement: "bottom", halo: !!start && reached.has(id), haloStroke: this.risk(1), haloStrokeOpacity: 0.25, haloLineWidth: 10 } })),
      edges: this.rows.map(r => { const live = reached.has(String(r.Source)); return { id: "e" + r.index, source: String(r.Source), target: String(r.Target), style: { stroke: live ? (start ? this.risk(1) : this.muted) : this.line, lineWidth: live && start ? 3 : 1.5, opacity: live ? 0.9 : 0.35, endArrow: true, endArrowSize: 8 } }; }),
    } as any;
    const layouts: any = { layered: { type: "antv-dagre", rankdir: "LR", nodesep: 18, ranksep: 60 }, radial: { type: "radial", unitRadius: Math.max(size * 3.4, Math.min(this.width, this.height) / 4), preventOverlap: true, nodeSize: size + 44 }, circular: { type: "circular", radius: Math.min(this.width, this.height) / 2.7 }, force: { type: "force", linkDistance: 90, nodeStrength: 900, preventOverlap: true, nodeSize: size + 14, animated: false } };
    if (changed || !this.graph) {
      this.clear();
      this.stage.replaceChildren();
      const holder = this.element(this.stage, "div");
      holder.style.cssText = "position:absolute;inset:0";
      this.graph = new Graph({ container: holder, width: this.width, height: this.height, data, layout: layouts[this.variant], autoFit: "view", padding: 34, animation: !this.still, node: { type: "circle" }, edge: { type: this.variant === "layered" ? "cubic-horizontal" : "line" }, behaviors: ["zoom-canvas", "drag-canvas", "drag-element"] });
      this.graph.on("edge:click", (e: any) => this.pick(this.rows.find(r => "e" + r.index === e.target.id)));
      this.graph.on("node:click", (e: any) => this.pick(this.rows.find(r => String(r.Source) === e.target.id)));
      this.graph.on("canvas:click", () => this.chosen >= 0 && this.pick());
      await this.graph.render();
    } else {
      this.graph.setSize(this.width, this.height);
      this.graph.updateData(data);
      await this.graph.draw();
    }
  }
  protected clear() { this.graph?.destroy(); this.graph = undefined; }
}
