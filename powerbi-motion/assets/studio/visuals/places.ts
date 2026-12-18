import * as maplibregl from "maplibre-gl";
import worker from "maplibre-worker"; // Text of the worker script, inlined by the build.
import { number, Studio, Row } from "../base";
import { land } from "../land";

let address = "";
export class Visual extends Studio {
  private map?: maplibregl.Map;
  private timer = 0;
  private tags: maplibregl.Marker[] = [];
  private look = "";
  constructor(o: any) { super(o, "places"); }
  protected async draw(changed: boolean) {
    const rows = this.rows.filter(r => number(r.Lat) !== null && number(r.Lon) !== null && Math.abs(number(r.Lat)) <= 85);
    if (!rows.length) throw Error("No usable latitude and longitude.");
    const max = Math.max(1e-9, ...rows.map(r => r.Value)), look = [this.variant, this.dark].join();
    const spots = (grow: number) => ({ type: "FeatureCollection", features: rows.map(r => ({ type: "Feature", id: r.index, properties: { at: r.index, size: Math.max(0, r.Value) / max, color: this.color(String(r.Place)), on: this.chosen < 0 || this.chosen === r.index ? 1 : 0.25 }, geometry: this.variant === "towers" ? square(r, grow) : { type: "Point", coordinates: [number(r.Lon), number(r.Lat)] } })) }) as any;
    const box = rows.reduce((b, r) => b.extend([number(r.Lon), number(r.Lat)]), new maplibregl.LngLatBounds());
    const span = Math.max(0.4, box.getEast() - box.getWest(), box.getNorth() - box.getSouth()), grow = span * 0.014;
    const fit = { padding: 56, maxZoom: 9, pitch: this.variant === "towers" ? 52 : 0 };
    if (this.map && this.look !== look) this.clear();
    if (!this.map) {
      this.look = look;
      this.stage.replaceChildren();
      const holder = this.element(this.stage, "div");
      holder.style.cssText = "position:absolute;inset:0";
      if (!address) { address = URL.createObjectURL(new Blob([worker], { type: "text/javascript" })); maplibregl.setWorkerUrl(address); }
      const color: any = ["get", "color"], on: any = ["get", "on"];
      const layer: any = {
        bubbles: [{ type: "circle", paint: { "circle-color": color, "circle-opacity": ["*", 0.75, on], "circle-radius": ["+", 5, ["*", 26, ["sqrt", ["get", "size"]]]], "circle-stroke-color": this.paper, "circle-stroke-width": 1.5 } }],
        pulse: [{ id: "ring", type: "circle", paint: { "circle-color": "transparent", "circle-radius": 10, "circle-stroke-color": color, "circle-stroke-width": 2 } }, { type: "circle", paint: { "circle-color": color, "circle-opacity": on, "circle-radius": ["+", 4, ["*", 9, ["get", "size"]]] } }],
        heat: [{ type: "heatmap", paint: { "heatmap-weight": ["get", "size"], "heatmap-radius": 55, "heatmap-intensity": 1.1, "heatmap-color": ["interpolate", ["linear"], ["heatmap-density"], 0, "rgba(0,0,0,0)", 0.3, "#F4C46C", 0.65, "#E2703A", 1, "#B1201F"] } }],
        towers: [{ type: "fill-extrusion", paint: { "fill-extrusion-color": color, "fill-extrusion-height": ["*", ["get", "size"], span * 26000], "fill-extrusion-opacity": 0.9 } }],
      };
      const map = (this.map = new maplibregl.Map({ container: holder, attributionControl: false, fadeDuration: 0, bounds: box, fitBoundsOptions: fit, style: { version: 8, sources: { land: { type: "geojson", data: land }, spots: { type: "geojson", data: spots(grow) } }, layers: [
        { id: "sea", type: "background", paint: { "background-color": this.paper } },
        { id: "land", type: "fill", source: "land", paint: { "fill-color": this.dark ? "#1B3A52" : "#E3EAF0" } },
        { id: "edge", type: "line", source: "land", paint: { "line-color": this.paper, "line-width": 1.2 } },
        ...layer[this.variant].map((l: any) => ({ id: "spots", source: "spots", ...l }))] } }));
      map.on("click", "spots", e => this.pick(this.rows.find(r => r.index === e.features[0].properties.at)));
      map.on("mousemove", "spots", e => this.hover(this.rows.find(r => r.index === e.features[0].properties.at), e.originalEvent.clientX, e.originalEvent.clientY));
      map.on("mouseleave", "spots", () => this.hover(undefined));
      await new Promise<void>((done, fail) => { const limit = setTimeout(() => fail(Error("The map did not finish loading.")), 9000); map.once("idle", () => { clearTimeout(limit); done(); }); map.on("error", e => fail(e.error)); });
    } else {
      this.map.resize();
      (this.map.getSource("spots") as maplibregl.GeoJSONSource).setData(spots(grow));
      if (changed) this.map.fitBounds(box, { ...fit, animate: !this.still });
    }
    this.tags.forEach(t => t.remove());
    this.tags = [...rows].sort((a, b) => b.Value - a.Value).slice(0, 12).map(r => {
      const el = document.createElement("div");
      el.textContent = String(r.Place);
      el.style.cssText = `font:600 12px "Segoe UI",Arial;color:${this.ink};text-shadow:0 0 4px ${this.paper},0 0 4px ${this.paper};pointer-events:none`;
      return new maplibregl.Marker({ element: el, anchor: "left", offset: [this.variant === "bubbles" ? 10 + 26 * Math.sqrt(Math.max(0, r.Value) / max) : 16, 0] }).setLngLat([number(r.Lon), number(r.Lat)]).addTo(this.map);
    });
    cancelAnimationFrame(this.timer);
    if (this.variant === "pulse" && !this.still) {
      const begin = performance.now(), tick = () => {
        const t = ((performance.now() - begin) / 1600) % 1;
        this.map.setPaintProperty("ring", "circle-radius", ["+", 5, ["*", t * 46, ["get", "size"]]]);
        this.map.setPaintProperty("ring", "circle-stroke-opacity", 1 - t);
        this.timer = requestAnimationFrame(tick);
      };
      this.timer = requestAnimationFrame(tick);
    }
  }
  protected clear() { cancelAnimationFrame(this.timer); this.tags = []; this.map?.remove(); this.map = undefined; }
}
function square(r: Row, d: number) {
  const x = number(r.Lon), y = number(r.Lat), k = d / Math.cos((y * Math.PI) / 180);
  return { type: "Polygon", coordinates: [[[x - k, y - d], [x + k, y - d], [x + k, y + d], [x - k, y + d], [x - k, y - d]]] };
}
