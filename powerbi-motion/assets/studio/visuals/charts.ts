import * as echarts from "echarts/core";
import { SunburstChart, TreemapChart, SankeyChart, RadarChart, FunnelChart, PieChart, HeatmapChart, CandlestickChart, BarChart } from "echarts/charts";
import { GridComponent, TooltipComponent, VisualMapComponent, CalendarComponent, RadarComponent } from "echarts/components";
import { UniversalTransition, LabelLayout } from "echarts/features";
import { SVGRenderer } from "echarts/renderers";
import { Studio, Row } from "../base";
echarts.use([SunburstChart, TreemapChart, SankeyChart, RadarChart, FunnelChart, PieChart, HeatmapChart, CandlestickChart, BarChart, GridComponent, TooltipComponent, VisualMapComponent, CalendarComponent, RadarComponent, UniversalTransition, LabelLayout, SVGRenderer]);

export class Visual extends Studio {
  private chart?: echarts.ECharts;
  constructor(o: any) { super(o, "charts"); }
  protected draw() {
    if (!this.chart || this.chart.isDisposed()) {
      this.stage.replaceChildren();
      this.chart = echarts.init(this.stage, null, { renderer: "svg", width: this.width, height: this.height });
      this.chart.on("click", (p: any) => this.pick(this.rows[p.data?.at]));
      this.chart.on("mousemove", (p: any) => this.hover(this.rows[p.data?.at], p.event?.event?.clientX, p.event?.event?.clientY));
      this.chart.on("mouseout", () => this.hover(undefined));
    }
    const chart = this.chart;
    chart.resize({ width: this.width, height: this.height });
    return new Promise<void>(done => {
      const end = () => { chart.off("finished", end); done(); };
      chart.on("finished", end);
      setTimeout(end, 2500);
      chart.setOption({ animation: !this.still, animationDuration: 900, textStyle: { color: this.ink, fontFamily: "Segoe UI, Arial" }, ...this.option() } as any, true);
    });
  }
  private option(): any {
    const rows = this.rows, groups = this.distinct("Group"), labels = this.distinct("Label"), ink = { color: this.ink };
    const look = (r: Row, name = String(r.Group)) => ({ color: this.color(name), opacity: this.chosen < 0 || this.chosen === r.index ? 1 : 0.3 });
    const leaf = (r: Row) => ({ name: String(r.Label), value: r.Value, at: r.index, itemStyle: look(r) });
    const tree = groups.map(g => ({ name: g, itemStyle: { color: this.color(g) }, children: rows.filter(r => String(r.Group) === g).map(leaf) }));
    const axis = { axisLine: { lineStyle: { color: this.line } }, axisLabel: { color: this.muted }, splitLine: { lineStyle: { color: this.line } } };
    const grid = { left: 12, right: 16, top: 20, bottom: 10, containLabel: true };
    const values = rows.map(r => r.Value), lo = Math.min(...values), hi = Math.max(...values), scale = { show: false, min: lo, max: hi === lo ? lo + 1 : hi, inRange: { color: [this.line, this.color("scale")] } };
    const border = { borderColor: this.paper, borderWidth: 2 };
    switch (this.variant) {
      case "treemap": return { series: [{ type: "treemap", id: "s", data: tree, roam: false, nodeClick: false, breadcrumb: { show: false }, left: 0, top: 0, width: "100%", height: "100%", upperLabel: { show: true, height: 24, color: this.ink, fontWeight: "bold" }, label: { color: "#fff" }, levels: [{ upperLabel: { show: false }, itemStyle: { gapWidth: 3 } }, { itemStyle: { gapWidth: 2, borderColor: this.paper, borderWidth: 2 } }], universalTransition: true }] };
      case "sankey": return { series: [{ type: "sankey", left: 12, right: 110, top: 14, bottom: 14, nodeGap: 12, data: [...new Set([...groups, ...labels])].map(name => ({ name, itemStyle: { color: this.color(name) } })), links: rows.map(r => ({ source: String(r.Group), target: String(r.Label), value: r.Value, at: r.index })), lineStyle: { color: "gradient", opacity: 0.45 }, label: { ...ink, fontWeight: 600 } }] };
      case "radar": return { radar: { radius: "80%", center: ["50%", "54%"], indicator: labels.map(name => ({ name, max: Math.max(...rows.filter(r => String(r.Label) === name).map(r => r.Value)) * 1.1 || 1 })), axisName: ink, splitArea: { show: false }, splitLine: { lineStyle: { color: this.line } }, axisLine: { lineStyle: { color: this.line } } }, tooltip: { show: true }, series: [{ type: "radar", data: groups.map(g => ({ name: g, value: labels.map(l => rows.find(r => String(r.Group) === g && String(r.Label) === l)?.Value ?? 0), lineStyle: { color: this.color(g), width: 3 }, itemStyle: { color: this.color(g) }, areaStyle: { color: this.color(g), opacity: 0.18 } })) }] };
      case "funnel": return { series: [{ type: "funnel", left: "10%", width: "80%", top: 14, bottom: 14, sort: "descending", gap: 3, label: { position: "inside", color: "#fff", fontWeight: 600, formatter: (p: any) => `${p.name}  ${this.format(p.value)}` }, data: rows.map(r => ({ ...leaf(r), itemStyle: look(r, String(r.Label)) })) }] };
      case "rose": return { series: [{ type: "pie", roseType: "radius", radius: ["18%", "78%"], itemStyle: { borderRadius: 5, ...border }, label: ink, data: rows.map(r => ({ ...leaf(r), itemStyle: { ...look(r, String(r.Label)), borderRadius: 5, ...border } })) }] };
      case "heatmap": return { grid, visualMap: scale, xAxis: { type: "category", data: labels, ...axis, splitLine: { show: false } }, yAxis: { type: "category", data: groups, ...axis, splitLine: { show: false } }, series: [{ type: "heatmap", data: rows.map(r => ({ value: [String(r.Label), String(r.Group), r.Value], at: r.index })), itemStyle: { ...border, borderRadius: 4 } }] };
      case "calendar": {
        const day = (r: Row) => new Date(r.Label).toISOString().slice(0, 10), days = rows.map(day).sort();
        return { visualMap: scale, calendar: { range: [days[0], days[days.length - 1]], top: 30, left: 44, right: 14, bottom: 14, cellSize: "auto", itemStyle: { color: "transparent", borderColor: this.line }, splitLine: { lineStyle: { color: this.muted } }, dayLabel: { color: this.muted }, monthLabel: ink, yearLabel: { show: false } }, series: [{ type: "heatmap", coordinateSystem: "calendar", data: rows.map(r => ({ value: [day(r), r.Value], at: r.index })) }] };
      }
      case "candlestick": { // Extra holds open, low and high. Value is the close.
        if (rows.some(r => (r.Extra?.length ?? 0) < 3)) throw Error("Candlestick needs open, low and high in Extra.");
        const up = this.risk(0), down = this.risk(1);
        return { grid, xAxis: { type: "category", data: labels, ...axis }, yAxis: { scale: true, ...axis }, series: [{ type: "candlestick", itemStyle: { color: up, color0: down, borderColor: up, borderColor0: down }, data: rows.map(r => ({ value: [r.Extra[0], r.Value, r.Extra[1], r.Extra[2]], at: r.index })) }] };
      }
      case "waterfall": {
        let run = 0; const base: number[] = [], bars = rows.map(r => { const total = String(r.Group).toLowerCase() === "total"; const from = total ? 0 : run; run = total ? r.Value : run + r.Value; base.push(Math.min(from, run)); return { value: Math.abs(run - from), at: r.index, itemStyle: { color: total ? this.muted : r.Value >= 0 ? this.risk(0) : this.risk(1), borderRadius: 3 }, label: { show: true, position: "top", color: this.ink, formatter: this.format(r.Value) } }; });
        return { grid: { ...grid, top: 30 }, xAxis: { type: "category", data: rows.map(r => String(r.Label)), ...axis }, yAxis: { type: "value", ...axis }, series: [{ type: "bar", stack: "w", silent: true, itemStyle: { color: "transparent" }, data: base }, { type: "bar", stack: "w", data: bars }] };
      }
      default: return { series: [{ type: "sunburst", id: "s", radius: ["16%", "94%"], data: tree, nodeClick: false, itemStyle: { borderRadius: 4, ...border }, label: { color: "#fff", minAngle: 12 }, universalTransition: true }] };
    }
  }
  protected clear() { this.chart?.dispose(); this.chart = undefined; }
}
