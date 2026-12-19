import { Deck, MapView, _GlobeView as GlobeView, LinearInterpolator } from "@deck.gl/core";
import { ArcLayer, ColumnLayer, GeoJsonLayer, ScatterplotLayer } from "@deck.gl/layers";
import { TripsLayer } from "@deck.gl/geo-layers";
import { geoInterpolate } from "d3-geo";
import { number, Studio } from "../base";
import { land } from "../land";

const rgb = (hex: string, a = 255): [number, number, number, number] => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16)).concat(a) as any;
type Route = { at: number; a: [number, number]; b: [number, number]; path: [number, number][]; color: string; value: number; start: number };
export class Visual extends Studio {
  private deck?: Deck<any>;
  private timer = 0;
  private routes: Route[] = [];
  private mode = "";
  constructor(o: any) { super(o, "routes"); }
  protected async draw(changed: boolean) {
    const max = Math.max(1e-9, ...this.rows.map(r => r.Value));
    this.routes = this.rows.map((r, i) => {
      const a: [number, number] = [number(r.FromLon), number(r.FromLat)], b: [number, number] = [number(r.ToLon), number(r.ToLat)];
      if ([...a, ...b].some(v => v === null) || Math.max(Math.abs(a[1]), Math.abs(b[1])) > 90) return null;
      const at = geoInterpolate(a, b);
      return { at: r.index, a, b, path: Array.from({ length: 65 }, (_, k) => at(k / 64)), color: this.color(String(r.From)), value: r.Value / max, start: (i * 37) % 100 };
    }).filter(Boolean);
    if (!this.routes.length) throw Error("No usable latitude and longitude pairs.");
    const globe = this.variant === "globe", mode = globe ? "globe" : "map", view = this.frame(globe);
    if (this.deck && this.mode !== mode) this.clear();
    if (!this.deck) {
      this.mode = mode;
      this.stage.replaceChildren();
      const canvas = this.element(this.stage, "canvas");
      await new Promise<void>((done, fail) => {
        const limit = setTimeout(() => fail(Error("The graphics device did not start.")), 8000);
        this.deck = new Deck({ canvas, width: this.width, height: this.height, views: globe ? new GlobeView({ resolution: 5 }) : new MapView({ repeat: false }), initialViewState: view, controller: true, layers: this.layers(100),
          onClick: (i: any) => this.pick(this.rows.find(r => r.index === i.object?.at)), onHover: (i: any) => this.hover(this.rows.find(r => r.index === i.object?.at), i.x, i.y),
          onError: (e: Error) => fail(e), onAfterRender: () => { clearTimeout(limit); done(); } });
      });
    } else {
      this.deck.setProps({ width: this.width, height: this.height, ...(changed ? { initialViewState: { ...view, transitionDuration: this.still ? 0 : 900, transitionInterpolator: new LinearInterpolator(["longitude", "latitude", "zoom"]) } } : {}), layers: this.layers(100) });
    }
    cancelAnimationFrame(this.timer);
    if (!this.still && this.variant !== "columns") {
      const begin = performance.now(), tick = () => { if (!document.hidden) this.deck?.setProps({ layers: this.layers(((performance.now() - begin) / 28) % 200) }); this.timer = requestAnimationFrame(tick); };
      this.timer = requestAnimationFrame(tick);
    }
    await new Promise(done => setTimeout(done, 150));
  }
  private frame(globe: boolean): any {
    const xs = this.routes.flatMap(r => r.path.map(p => p[0])), ys = this.routes.flatMap(r => r.path.map(p => p[1]));
    const [w, e, s, n] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)], tilt = this.variant !== "trips";
    const merc = (d: number) => Math.log(Math.tan(Math.PI / 4 + (Math.max(-80, Math.min(80, d)) * Math.PI) / 360));
    const zoom = Math.log2(Math.min((this.width * 0.82) / (Math.max(2, e - w) / 360), (this.height * 0.78) / (Math.max(0.04, merc(n) - merc(s)) / (2 * Math.PI))) / 512);
    return { longitude: (w + e) / 2, latitude: (s + n) / 2 - (tilt && !globe ? 4 : 0), zoom: globe ? Math.log2((0.44 * Math.min(this.width, this.height)) / 81.5) : Math.max(0, Math.min(7, zoom)), pitch: tilt && !globe ? 42 : 0, bearing: 0, minZoom: globe ? -1 : 0, maxZoom: 9 };
  }
  private layers(time: number): any[] {
    const on = (r: Route) => this.chosen < 0 || r.at === this.chosen, shade = (r: Route, a: number) => rgb(r.color, on(r) ? a : 30), key = [this.chosen, this.dark], data = this.routes;
    const ends = data.flatMap(r => [{ p: r.a, at: r.at, value: 0.4 }, { p: r.b, at: r.at, value: r.value }]);
    const out: any[] = [new GeoJsonLayer({ id: "land", data: land, filled: true, stroked: true, getFillColor: rgb(this.dark ? "#1B3A52" : "#E3EAF0"), getLineColor: rgb(this.paper), lineWidthMinPixels: 0.7, updateTriggers: { getFillColor: key, getLineColor: key } })];
    if (this.variant === "columns") out.push(new ColumnLayer({ id: "col", data, pickable: true, diskResolution: 24, radius: 55000, extruded: true, getPosition: (r: Route) => r.b, getElevation: (r: Route) => r.value * 1400000, getFillColor: (r: Route) => shade(r, 235), updateTriggers: { getFillColor: key } }));
    if (this.variant === "arcs" || this.variant === "columns") out.push(new ArcLayer({ id: "arc", data, pickable: true, getSourcePosition: (r: Route) => r.a, getTargetPosition: (r: Route) => r.b, getSourceColor: (r: Route) => shade(r, 60), getTargetColor: (r: Route) => shade(r, 230), getWidth: (r: Route) => 1.5 + 5 * r.value, updateTriggers: { getSourceColor: key, getTargetColor: key } }));
    if (this.variant === "trips" || this.variant === "globe") {
      const trips = (id: string, props: any) => new TripsLayer({ id, data, getPath: (r: Route) => r.path, getTimestamps: (r: Route) => r.path.map((_, k) => r.start + (k * 100) / 64), capRounded: true, jointRounded: true, widthUnits: "pixels", ...props });
      out.push(trips("track", { pickable: true, fadeTrail: false, currentTime: 1e6, trailLength: 1e9, getColor: (r: Route) => shade(r, 70), getWidth: (r: Route) => 1 + 2 * r.value, updateTriggers: { getColor: key } }));
      out.push(trips("trail", { currentTime: time, trailLength: 34, getColor: (r: Route) => shade(r, 255), getWidth: (r: Route) => 2.5 + 5 * r.value, updateTriggers: { getColor: key } }));
    }
    out.push(new ScatterplotLayer({ id: "ends", data: ends, pickable: true, radiusUnits: "pixels", getPosition: (d: any) => d.p, getRadius: (d: any) => 3 + 4 * d.value, getFillColor: rgb(this.ink), updateTriggers: { getFillColor: key } }));
    return out;
  }
  protected clear() { cancelAnimationFrame(this.timer); this.deck?.finalize(); this.deck = undefined; }
}
