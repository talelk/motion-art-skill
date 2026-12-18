import { chordDirected, ribbonArrow } from "d3-chord";
import { arc } from "d3-shape";
import { descending } from "d3-array";
import { select } from "d3-selection";
import "d3-transition";
import { Studio } from "../base";

export class Visual extends Studio {
  constructor(o: any) { super(o, "chord"); }
  protected draw(changed: boolean) {
    const names = this.distinct("Source", "Target"), at = new Map(names.map((n, i) => [n, i]));
    this.stage.replaceChildren();
    const svg = select(this.stage).append("svg").attr("width", this.width).attr("height", this.height).attr("role", "img").attr("aria-label", "Flows between entities");
    const time = this.still || !changed ? 0 : 700;
    const faded = (i: number) => (this.chosen < 0 || i === this.chosen ? 0.75 : 0.1);
    const bind = (s: any) => s.style("cursor", "pointer").on("click", (_: any, d: any) => this.pick(this.rows[d.at])).on("pointermove", (e: PointerEvent, d: any) => this.hover(this.rows[d.at], e.clientX, e.clientY)).on("pointerleave", () => this.hover(undefined));
    if (this.variant === "arc") {
      const pad = 60, x = (n: string) => pad + (at.get(n) * (this.width - 2 * pad)) / Math.max(1, names.length - 1), y = this.height - 46, max = Math.max(...this.rows.map(r => r.Value));
      const tall = Math.min(1, (y - 12) / ((this.width - 2 * pad) / 2));
      bind(svg.selectAll("path").data(this.rows.map((r, i) => ({ r, at: i }))).join("path")).attr("fill", "none").attr("stroke", (d: any) => this.color(String(d.r.Source))).attr("stroke-width", (d: any) => 1.5 + (14 * d.r.Value) / max)
        .attr("d", (d: any) => { const a = x(String(d.r.Source)), b = x(String(d.r.Target)), r = Math.abs(b - a) / 2; return `M${a},${y}A${r},${r * tall} 0 0 ${a < b ? 1 : 0} ${b},${y}`; })
        .attr("pathLength", 1).attr("stroke-dasharray", 1).attr("stroke-dashoffset", time ? 1 : 0).attr("opacity", (d: any) => faded(d.at)).transition().duration(time).attr("stroke-dashoffset", 0);
      const node = svg.selectAll("g").data(names).join("g").attr("transform", d => `translate(${x(d)},${y})`);
      node.append("circle").attr("r", 7).attr("fill", d => this.color(d));
      node.append("text").attr("y", 26).attr("text-anchor", "middle").attr("font-weight", 600).attr("fill", this.ink).text(d => d);
    } else {
      const matrix = names.map(() => names.map(() => 0)), index = new Map<string, number>();
      this.rows.forEach((r, i) => { const a = at.get(String(r.Source)), b = at.get(String(r.Target)); matrix[a][b] += Math.max(0, r.Value); if (!index.has(`${a},${b}`)) index.set(`${a},${b}`, i); });
      const R = Math.max(30, Math.min(this.width - 150, this.height - 50) / 2), chords = chordDirected().padAngle(0.05).sortSubgroups(descending)(matrix);
      const g = svg.append("g").attr("transform", `translate(${this.width / 2},${this.height / 2})`);
      bind(g.selectAll("path.r").data(chords.map(c => ({ ...c, at: index.get(`${c.source.index},${c.target.index}`) }))).join("path")).attr("d", ribbonArrow().radius(R - 12).headRadius(10) as any).attr("fill", (d: any) => this.color(names[d.source.index])).attr("opacity", 0).transition().duration(time).delay((_: any, i: number) => (time ? i * 30 : 0)).attr("opacity", (d: any) => faded(d.at));
      const group = g.selectAll("g").data(chords.groups).join("g");
      group.append("path").attr("d", arc<any>().innerRadius(R - 9).outerRadius(R)).attr("fill", d => this.color(names[d.index]));
      group.append("text").each(function (d) { const a = (d.startAngle + d.endAngle) / 2 - Math.PI / 2; select(this).attr("x", Math.cos(a) * (R + 8)).attr("y", Math.sin(a) * (R + 12)).attr("dy", "0.35em").attr("text-anchor", Math.abs(Math.cos(a)) < 0.2 ? "middle" : Math.cos(a) > 0 ? "start" : "end"); })
        .attr("fill", this.ink).attr("font-weight", 600).text(d => names[d.index]);
    }
    return new Promise<void>(done => setTimeout(done, time + (time ? 30 * this.rows.length : 0) + 40));
  }
}
