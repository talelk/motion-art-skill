import powerbi from "powerbi-visuals-api";
import { bindPlane } from "./aircraft";
import "../style/visual.less";
export class Visual implements powerbi.extensibility.visual.IVisual {
  private root: HTMLElement;
  private model: string;
  private flight: HTMLElement;
  private type: HTMLElement;
  private handler;
  private events;
  private auto = true;
  public getFormattingModel() {
    return {
      cards: [
        {
          displayName: "Animation",
          uid: "motionCard",
          groups: [
            {
              displayName: "Vue 3D",
              uid: "motionGroup",
              slices: [
                {
                  displayName: "Rotation automatique",
                  uid: "motionAuto",
                  control: {
                    type: "ToggleSwitch",
                    properties: {
                      descriptor: {
                        objectName: "motion",
                        propertyName: "auto",
                      },
                      value: this.auto,
                    },
                  },
                },
              ],
            },
          ],
          revertToDefaultDescriptors: [
            { objectName: "motion", propertyName: "auto" },
          ],
        },
      ],
    } as powerbi.visuals.FormattingModel;
  }
  constructor(opts: powerbi.extensibility.visual.VisualConstructorOptions) {
    this.events = opts.host.eventService;
    this.root = document.createElement("div");
    this.root.className = "ram3d";
    opts.element.appendChild(this.root);
    const add = (tag, cls, parent = this.root, text = "") => {
      let n = document.createElement(tag);
      n.className = cls;
      n.textContent = text;
      parent.appendChild(n);
      return n;
    };
    add("div", "dots");
    add("div", "orbit");
    let canvas = add("canvas", "jet");
    canvas.tabIndex = 0;
    canvas.setAttribute(
      "aria-label",
      "Avion en trois dimensions, utiliser les flèches pour le faire pivoter",
    );
    let top = add("div", "toprow"),
      a = add("div", "", top);
    add("small", "", a, "ROYAL AIR MAROC    /    3D");
    this.type = add("div", "", a);
    this.flight = add("div", "", top);
    let foot = add("div", "base");
    add("span", "", foot, "Glissez pour tourner la vue");
    let ctl = add("div", "controls", foot);
    ["Rotation", "Perspective", "Dessus", "Face", "Profil"].forEach((t, i) => {
      let b = add("button", "", ctl, t);
      b.dataset.view = String(i - 1);
    });
  }
  public update(opts: powerbi.extensibility.visual.VisualUpdateOptions) {
    this.events.renderingStarted(opts);
    const [code, id, reg, extra] = String(
      opts.dataViews?.[0]?.single?.value ?? "",
    ).split("|");
    if (
      !["787-9", "737-800"].includes(code) ||
      !id?.trim() ||
      !reg?.trim() ||
      extra !== undefined
    ) {
      this.handler?.();
      this.handler = undefined;
      this.model = "";
      this.type.textContent = "Sélectionnez un vol";
      this.flight.textContent = "";
      this.root.querySelector("canvas").style.visibility = "hidden";
      this.root.querySelector<HTMLElement>(".base").style.visibility = "hidden";
      this.events.renderingFinished(opts);
      return;
    }
    this.root.querySelector("canvas").style.visibility = "visible";
    this.root.querySelector<HTMLElement>(".base").style.visibility = "visible";
    this.type.textContent = "Boeing " + code;
    this.flight.textContent = id + "   /   " + reg;
    this.root.style.height = opts.viewport.height + "px";
    this.root.style.width = opts.viewport.width + "px";
    const auto = opts.dataViews?.[0]?.metadata?.objects?.motion?.auto !== false;
    if (this.model !== code || auto !== this.auto) {
      this.auto = auto;
      this.handler?.();
      this.model = code;
      this.handler = bindPlane(
        this.root.querySelector("canvas"),
        code === "787-9",
        this.root,
        this.auto,
      );
    }
    this.events.renderingFinished(opts);
  }
  public destroy() {
    this.handler?.();
  }
}
