import powerbi from "powerbi-visuals-api";
import { Scene, Site } from "./scene";
import "../style/visual.less";

export class Visual implements powerbi.extensibility.visual.IVisual {
  private scene?: Scene;
  private readonly root: HTMLElement;
  private readonly stage: HTMLElement;
  private readonly canvas: HTMLCanvasElement;
  private readonly side: HTMLElement;
  private readonly list: HTMLElement;
  private readonly hero: HTMLElement;
  private readonly detail: HTMLElement;
  private readonly note: HTMLElement;
  private readonly message: HTMLElement;
  private readonly title: HTMLElement;
  private readonly rotate: HTMLButtonElement;
  private selection: powerbi.extensibility.ISelectionManager;
  private keys: powerbi.visuals.ISelectionId[] = [];
  private data: Site[] = [];
  private signature = "";
  private chosen = -1;
  private spin = false;
  private webgl = true;
  private listOnly = false;
  public getFormattingModel() {
    return {
      cards: [
        {
          displayName: "Display",
          uid: "displayCard",
          groups: [
            {
              displayName: "Layout",
              uid: "layoutGroup",
              slices: [
                {
                  displayName: "Use ranked list only",
                  uid: "listOnly",
                  control: {
                    type: "ToggleSwitch",
                    properties: {
                      descriptor: {
                        objectName: "view",
                        propertyName: "listOnly",
                      },
                      value: this.listOnly,
                    },
                  },
                },
              ],
            },
          ],
          revertToDefaultDescriptors: [
            { objectName: "view", propertyName: "listOnly" },
          ],
        },
      ],
    } as powerbi.visuals.FormattingModel;
  }
  private events: powerbi.extensibility.IVisualEventService;
  private host: powerbi.extensibility.visual.IVisualHost;
  private fmt = new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 });
  constructor(opts: powerbi.extensibility.visual.VisualConstructorOptions) {
    this.host = opts.host;
    this.events = opts.host.eventService;
    this.selection = this.host.createSelectionManager();
    const root = (this.root = this.add(opts.element, "div", "motion-sites"));
    this.stage = this.add(root, "div", "scene");
    this.canvas = this.add(this.stage, "canvas", "");
    this.canvas.setAttribute(
      "aria-label",
      "3D sites. Drag to orbit. Use the adjacent list to select.",
    );
    this.canvas.addEventListener("webglcontextlost", this.loss);
    const header = this.add(this.stage, "div", "title");
    this.title = this.add(header, "div", "caption");
    this.hero = this.add(header, "div", "total");
    this.detail = this.add(header, "div", "selected");
    const controls = this.add(this.stage, "div", "controls");
    this.rotate = this.button(controls, "Orbit", () =>
      this.setSpin(!this.spin),
    );
    this.button(controls, "Top", () => {
      this.setSpin(false);
      this.scene?.home(true);
    });
    this.button(controls, "Reset", () => {
      this.setSpin(false);
      this.scene?.home();
    });
    this.side = this.add(root, "div", "side");
    const key = this.add(this.side, "div", "key");
    this.add(key, "div", "caption", "Site ranking");
    this.button(key, "Clear", () => this.pick(-1));
    this.message = this.add(this.side, "div", "flat-message");
    this.note = this.add(this.side, "div", "note");
    this.list = this.add(this.side, "div", "list");
    const about = this.add(this.side, "details", "note");
    this.add(about, "summary", "", "Three.js · License");
    this.add(
      about,
      "p",
      "",
      'The MIT License\n\nCopyright \u00a9 2010-2026 three.js authors\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the "Software"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in\nall copies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN\nTHE SOFTWARE.\n',
    );
  }
  private add<K extends keyof HTMLElementTagNameMap>(
    p: HTMLElement,
    tag: K,
    cls: string,
    text = "",
  ) {
    const el = document.createElement(tag);
    el.className = cls;
    el.textContent = text;
    p.appendChild(el);
    return el;
  }
  private button(p: HTMLElement, text: string, fn: () => void) {
    const b = this.add(p, "button", "", text);
    b.type = "button";
    b.onclick = fn;
    return b;
  }
  private loss = () => {
    this.webgl = false;
    this.setSpin(false);
    this.root.classList.add("flat");
    this.message.textContent = "Graphics context lost. Showing ranked values.";
  };
  private setSpin(v: boolean) {
    this.spin = v;
    this.scene?.spin(v);
    this.rotate.setAttribute("aria-pressed", String(v));
  }
  private mark(i: number) {
    this.chosen = i;
    this.scene?.mark(i);
    Array.from(this.list.children).forEach((button, j) =>
      button.setAttribute("aria-pressed", String(i === j)),
    );
    this.hero.textContent = i < 0 ? "Site comparison" : this.data[i].name;
    this.detail.textContent =
      i < 0
        ? "Drag to orbit · Select a building or a row"
        : this.fmt.format(this.data[i].value);
  }
  private pick(i: number) {
    if (this.host.hostCapabilities?.allowInteractions === false) return;
    if (i === this.chosen) i = -1;
    this.mark(i);
    const request =
      i < 0
        ? this.selection.clear()
        : this.selection.select(this.keys[i], false);
    Promise.resolve(request).catch(() => {
      this.mark(-1);
      this.note.textContent = "Host selection unavailable.";
    });
  }
  public update(opts: powerbi.extensibility.visual.VisualUpdateOptions) {
    this.events.renderingStarted(opts);
    try {
      const { width, height } = opts.viewport;
      this.root.style.width = width + "px";
      this.root.style.height = height + "px";
      const cat = opts.dataViews?.[0]?.categorical,
        col = cat?.categories?.[0],
        metric = cat?.values?.[0];
      const rows: Site[] = [];
      col?.values.forEach((label, i) => {
        const v = metric?.values[i];
        if (
          label != null &&
          String(label).trim() &&
          typeof v === "number" &&
          Number.isFinite(v) &&
          v >= 0
        )
          rows.push({ name: String(label), value: v, index: i });
      });
      rows.sort((a, b) => b.value - a.value || a.index - b.index);
      this.data = rows.slice(0, 12);
      this.keys = this.data.map((r) =>
        this.host
          .createSelectionIdBuilder()
          .withCategory(col, r.index)
          .createSelectionId(),
      );
      this.title.textContent = metric?.source?.displayName || "Site comparison";
      this.note.textContent = rows.length
        ? "Top " +
          this.data.length +
          " of " +
          rows.length +
          " valid rows received · Relative heights · Schematic layout"
        : "Add a site and a nonnegative numeric measure.";
      const sig = JSON.stringify(this.data);
      this.listOnly =
        opts.dataViews?.[0]?.metadata?.objects?.view?.listOnly === true;
      const compact = width < 530 || height < 300 || this.listOnly;
      if (sig !== this.signature) {
        this.scene?.destroy();
        this.scene = undefined;
        this.signature = sig;
        this.list.replaceChildren();
        const max = this.data[0]?.value || 1;
        this.data.forEach((r, i) => {
          const btn = this.button(this.list, "", () => this.pick(i));
          btn.className = "entry";
          const label = this.add(btn, "span", "label");
          this.add(label, "span", "", r.name);
          this.add(label, "b", "", this.fmt.format(r.value));
          const track = this.add(btn, "div", "track");
          this.add(track, "div", "fill").style.width =
            (100 * r.value) / max + "%";
        });
      }
      if (this.webgl && !compact && this.data.length && !this.scene) {
        try {
          this.scene = new Scene(this.canvas, this.data, (i) => this.pick(i));
          this.setSpin(this.spin);
        } catch (e) {
          this.webgl = false;
          console.warn("3D unavailable. Using ranked list.", e);
        }
      }
      const flat = !this.scene || compact || !this.webgl;
      this.root.classList.toggle("flat", flat);
      this.message.textContent =
        this.title.textContent +
        (this.data.length
          ? compact
            ? " · Compact view"
            : " · 3D unavailable"
          : "");
      if (flat) this.setSpin(false);
      else this.scene.resize(this.stage.clientWidth, this.stage.clientHeight);
      const selected = this.selection.getSelectionIds();
      this.mark(
        this.keys.findIndex((k) =>
          selected.some((s) => k.equals(s as powerbi.visuals.ISelectionId)),
        ),
      );
      this.events.renderingFinished(opts);
    } catch (e) {
      this.events.renderingFailed(opts, String(e));
      throw e;
    }
  }
  public destroy() {
    this.canvas.removeEventListener("webglcontextlost", this.loss);
    this.scene?.destroy();
    this.root.remove();
  }
}
