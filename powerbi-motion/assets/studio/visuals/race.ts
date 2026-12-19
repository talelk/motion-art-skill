import { gsap } from "gsap";
import { Studio, Row } from "../base";

type Bar = { box: HTMLElement; fill: HTMLElement; value: HTMLElement; mark: HTMLElement; shown: { n: number }; row: Row };
export class Visual extends Studio {
  private bars = new Map<string, Bar>();
  constructor(o: any) { super(o, "race"); }
  protected draw() {
    const rows = [...this.rows].sort((a, b) => b.Value - a.Value).slice(0, Math.max(1, Math.floor(this.height / 34)));
    const max = Math.max(1e-9, ...rows.flatMap(r => [r.Value, r.Reference ?? 0])), step = Math.min(110, this.height / rows.length), air = Math.max(step * 0.18, (step - 44) / 2);
    const keep = new Set(rows.map(r => String(r.Label))), left = Math.min(150, this.width * 0.28), span = this.width - left - 84, time = this.still ? 0 : 0.9;
    for (const [k, b] of this.bars) if (!keep.has(k)) { b.box.remove(); this.bars.delete(k); }
    rows.forEach((row, i) => {
      const name = String(row.Label);
      let b = this.bars.get(name);
      if (!b) {
        const box = this.element(this.stage, "button");
        box.style.cssText = "position:absolute;left:0;top:0;width:100%;border:0;background:none;font:inherit;text-align:left;cursor:pointer;padding:0";
        const label = this.element(box, "span", "", name), track = this.element(box, "span");
        label.style.cssText = `position:absolute;left:10px;width:${left - 16}px;top:50%;transform:translateY(-50%);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600`;
        track.style.cssText = `position:absolute;left:${left}px;width:${span}px`;
        const fill = this.element(track, "span"), mark = this.element(track, "span"), value = this.element(track, "span");
        mark.style.cssText = "position:absolute;top:-3px;bottom:-3px;width:3px";
        value.style.cssText = "position:absolute;top:50%;transform:translateY(-50%);font-weight:700;padding-left:8px";
        b = { box, fill, value, mark, shown: { n: 0 }, row };
        gsap.set(box, { y: this.height });
        gsap.set([fill, mark, value], { left: 0 });
        gsap.set(fill, { width: 0 });
        this.element(fill, "span").style.cssText = "position:absolute;right:-9px;top:50%;width:18px;height:18px;border-radius:50%;transform:translateY(-50%)"; // head of the lollipop
        this.bars.set(name, b);
        const bar = b;
        box.onclick = () => this.pick(bar.row);
        box.onpointermove = e => this.hover(bar.row, e.clientX, e.clientY);
        box.onpointerleave = () => this.hover(undefined);
      }
      b.row = row;
      const w = (span * Math.max(0, row.Value)) / max, thin = this.variant === "lollipop";
      const mark = row.Reference == null ? -99 : (span * row.Reference) / max, room = thin ? 60 : 52; // a value the target line would cross goes after the line
      const at = mark > w - 4 && mark < w + room ? mark : w;
      b.box.style.height = step + "px";
      Object.assign((b.fill.parentElement as HTMLElement).style, { top: air + "px", bottom: air + "px" });
      b.box.style.color = this.ink;
      b.box.setAttribute("aria-pressed", String(row.index === this.chosen));
      Object.assign(b.fill.style, { position: "absolute", top: thin ? "calc(50% - 2px)" : "0", height: thin ? "4px" : "100%", borderRadius: "4px", background: this.color(name) });
      Object.assign((b.fill.firstElementChild as HTMLElement).style, { display: thin ? "block" : "none", background: this.color(name) });
      b.value.style.paddingLeft = thin ? "16px" : "8px";
      b.mark.style.background = this.ink;
      b.mark.style.display = row.Reference == null ? "none" : "block";
      const bar = b;
      gsap.to(b.box, { y: i * step, opacity: this.chosen < 0 || row.index === this.chosen ? 1 : 0.35, duration: time, ease: "power3.inOut" });
      gsap.to(b.fill, { width: w, duration: time, ease: "power3.out" });
      gsap.to(b.value, { left: at, duration: time, ease: "power3.out" });
      gsap.to(b.mark, { left: (span * (row.Reference ?? 0)) / max, duration: time });
      gsap.to(b.shown, { n: row.Value, duration: time, onUpdate: () => { bar.value.textContent = this.format(bar.shown.n); } });
    });
    return new Promise<void>(done => setTimeout(done, time * 1000 + 60));
  }
  protected clear() { gsap.killTweensOf([...this.bars.values()].flatMap(b => [b.box, b.fill, b.value, b.mark, b.shown])); this.bars.clear(); }
}
