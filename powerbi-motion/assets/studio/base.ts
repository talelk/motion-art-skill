import type powerbi from "powerbi-visuals-api";
import manifest from "./manifest.json";

type Host = powerbi.extensibility.visual.IVisualHost;
export type Row = { index: number; id: powerbi.visuals.ISelectionId; [role: string]: any };
export const number = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? v : v === null || v === "" || isNaN(Number(v)) ? null : Number(v));

/** Shared Power BI adapter. A renderer only implements draw() and, when it holds resources, clear(). */
export abstract class Studio implements powerbi.extensibility.visual.IVisual {
  protected stage: HTMLElement;
  protected rows: Row[] = [];
  protected width = 0;
  protected height = 0;
  protected variant: string;
  protected motion = true;
  protected dark = false;
  protected text: Record<string, string> = {};
  protected title = "Value";
  protected chosen = -1;
  private root: HTMLElement;
  private reader: HTMLElement;
  private note: HTMLElement;
  private host: Host;
  private selection: powerbi.extensibility.ISelectionManager;
  private turn = 0;
  private spec: any;
  private queue: Promise<void> = Promise.resolve();

  constructor(options: powerbi.extensibility.visual.VisualConstructorOptions, protected key: string) {
    this.host = options.host;
    this.spec = (manifest as any)[key];
    this.variant = this.spec.variants[0];
    this.selection = this.host.createSelectionManager();
    this.root = this.element(options.element, "div", "studio");
    this.stage = this.element(this.root, "div", "stage");
    this.note = this.element(this.root, "div", "note");
    this.reader = this.element(this.root, "div", "reader");
    this.root.addEventListener("contextmenu", e => {
      e.preventDefault();
      this.selection.showContextMenu?.(this.rows[this.chosen]?.id ?? ({} as any), { x: e.clientX, y: e.clientY });
    });
  }

  /** Resolve only once the first real frame is on screen: Power BI export waits for it. */
  protected abstract draw(changed: boolean): Promise<void> | void;
  protected clear(): void {}

  protected element<K extends keyof HTMLElementTagNameMap>(parent: HTMLElement, tag: K, cls = "", text = "") {
    const el = document.createElement(tag);
    el.className = cls;
    el.textContent = text;
    parent.appendChild(el);
    return el;
  }
  protected get ink() { return this.dark ? "#F6FAFC" : "#102B44"; }
  protected get muted() { return this.dark ? "#B6CBDD" : "#53667B"; }
  protected get line() { return this.dark ? "#2E495C" : "#D9E3EC"; }
  protected get paper() { return this.dark ? "#10283C" : "#FFFFFF"; }
  protected get still() { return !this.motion || matchMedia("(prefers-reduced-motion: reduce)").matches; }
  protected color(name: string): string { return this.host.colorPalette.getColor(name).value; }
  protected format(v: number) { return new Intl.NumberFormat(this.host.locale || "en-US", { maximumFractionDigits: Math.abs(v) < 10 ? 2 : 0 }).format(v); }
  protected distinct(...roles: string[]): string[] { return [...new Set(this.rows.flatMap(r => roles.map(k => String(r[k]))))]; }
  /** Good, warning or bad from a 0-1 risk score. */
  protected risk(v: number) { return v >= 0.66 ? (this.dark ? "#FF9A87" : "#B1201F") : v >= 0.33 ? (this.dark ? "#FFBB62" : "#95510A") : this.dark ? "#58D9BE" : "#00776C"; }

  protected pick(row?: Row) {
    if ((this.host as any).hostCapabilities?.allowInteractions === false) return;
    const same = !row || row.index === this.chosen;
    this.chosen = same ? -1 : row.index;
    Promise.resolve(same ? this.selection.clear() : this.selection.select(row.id, false)).catch(() => { this.chosen = -1; });
    this.run(false);
  }
  protected hover(row: Row | undefined, x = 0, y = 0) {
    const tips = this.host.tooltipService;
    if (!tips?.enabled()) return;
    if (!row) return tips.hide({ immediately: true, isTouchEvent: false });
    const dataItems = Object.keys(this.spec.roles).filter(k => row[k] != null && !Array.isArray(row[k]))
      .map(k => ({ displayName: k, value: typeof row[k] === "number" ? this.format(row[k]) : String(row[k]) }));
    tips.show({ coordinates: [x, y], isTouchEvent: false, dataItems, identities: [row.id] });
  }

  public update(options: powerbi.extensibility.visual.VisualUpdateOptions) {
    this.host.eventService.renderingStarted(options);
    const before = JSON.stringify([this.rows.map(({ id, ...r }) => r), this.variant, this.dark, this.motion, this.text]);
    const view = options.dataViews?.[0], table = view?.table, look: any = view?.metadata?.objects?.look ?? {};
    ({ width: this.width, height: this.height } = options.viewport);
    this.variant = this.spec.variants.includes(look.variant) ? look.variant : this.spec.variants[0];
    this.motion = look.motion !== false;
    this.dark = look.dark === true;
    this.text = Object.fromEntries(Object.keys(this.spec.text ?? {}).map(k => [k, String(look[k] ?? "")]));
    this.root.style.cssText = `width:${this.width}px;height:${this.height}px;color:${this.ink};background:${this.paper};--paper:${this.paper}`;
    this.rows = (table?.rows ?? []).map((cells, index) => {
      const row: Row = { index, id: this.host.createSelectionIdBuilder().withTable(table, index).createSelectionId() };
      table.columns.forEach((c, i) => {
        for (const role of Object.keys(c.roles ?? {})) {
          const kind = this.spec.roles[role], v = kind === "Grouping" ? cells[i] : number(cells[i]);
          if (kind === "Measures") (row[role] ??= []).push(v); else row[role] = v;
          if (role === "Value") this.title = c.displayName;
        }
      });
      return row;
    }).filter(r => Object.entries(this.spec.roles).every(([k, kind]) => (kind === "Grouping" ? r[k] != null && r[k] !== "" : k !== "Value" || r[k] != null)));
    const after = JSON.stringify([this.rows.map(({ id, ...r }) => r), this.variant, this.dark, this.motion, this.text]);
    const picked = this.selection.getSelectionIds() as powerbi.visuals.ISelectionId[];
    this.chosen = this.rows.find(r => picked.some(p => r.id.equals(p)))?.index ?? -1;
    this.read();
    this.run(before !== after, options);
  }

  private run(changed: boolean, options?: powerbi.extensibility.visual.VisualUpdateOptions) {
    const turn = ++this.turn;
    this.queue = this.queue.then(async () => {
      if (turn !== this.turn && !changed) { if (options) this.host.eventService.renderingFinished(options); return; }
      try {
        const empty = !this.rows.length;
        this.note.textContent = empty ? `${this.spec.label}: add ${Object.keys(this.spec.roles).filter(k => !["Reference", "Extra"].includes(k)).join(", ")}.` : "";
        if (empty) { this.clear(); this.stage.replaceChildren(); } else await this.draw(changed);
        if (options) this.host.eventService.renderingFinished(options);
      } catch (e) {
        console.error(`${this.spec.label}: showing a table instead.`, e);
        this.clear();
        this.stage.replaceChildren();
        this.element(this.stage, "div", "plain").append(this.reader.firstElementChild?.cloneNode(true) ?? "");
        if (options) this.host.eventService.renderingFailed(options, String(e));
      }
    });
  }

  /** Text equivalent for screen readers, reused as the visible fallback. */
  private read() {
    const roles = Object.keys(this.spec.roles).filter(k => this.rows.some(r => r[k] != null && !Array.isArray(r[k])));
    const table = document.createElement("table");
    const line = (cells: string[], tag: "th" | "td") => { const tr = table.insertRow(); cells.forEach(c => { const el = document.createElement(tag); el.textContent = c; tr.append(el); }); };
    line(roles.map(k => (k === "Value" ? this.title : k)), "th");
    this.rows.slice(0, 200).forEach(r => line(roles.map(k => (typeof r[k] === "number" ? this.format(r[k]) : String(r[k] ?? ""))), "td"));
    this.reader.replaceChildren(table);
  }

  public getFormattingModel(): powerbi.visuals.FormattingModel {
    const slice = (name: string, displayName: string, type: string, value: unknown, extra = {}) => ({ uid: `look_${name}`, displayName, control: { type, properties: { descriptor: { objectName: "look", propertyName: name }, value, ...extra } } });
    return { cards: [{ uid: "look", displayName: "Look", groups: [{ uid: "look_group", displayName: "Look", slices: [
      slice("variant", "Type", "Dropdown", this.variant),
      slice("dark", "Dark background", "ToggleSwitch", this.dark),
      slice("motion", "Animate", "ToggleSwitch", this.motion),
      ...Object.entries(this.spec.text ?? {}).map(([k, label]) => slice(k, label as string, "TextInput", this.text[k] ?? "", { placeholder: "" })),
    ] }], revertToDefaultDescriptors: ["variant", "dark", "motion", ...Object.keys(this.spec.text ?? {})].map(propertyName => ({ objectName: "look", propertyName })) }] } as any;
  }
  public destroy() { this.clear(); this.root.remove(); }
}
