import { Rive, Layout, Fit, Alignment } from "@rive-app/canvas-single";
import { Studio } from "../base";

/** No artwork is bundled. Paste a .riv file you have the rights to, as base64, in the format pane. */
export class Visual extends Studio {
  private rive?: Rive;
  constructor(o: any) { super(o, "rive"); }
  protected async draw(changed: boolean) {
    if (changed || !this.rive) {
      this.clear();
      this.stage.replaceChildren();
      if (!this.text.asset) {
        this.element(this.stage, "div", "note", "Paste a Rive file as base64 under Look. Use a file you may redistribute.");
        return;
      }
      const bytes = Uint8Array.from(atob(this.text.asset.replace(/^data:[^,]*,/, "").replace(/\s/g, "")), c => c.charCodeAt(0));
      const canvas = this.element(this.stage, "canvas");
      canvas.width = this.width; canvas.height = this.height;
      await new Promise<void>((done, fail) => {
        this.rive = new Rive({ canvas, buffer: bytes.buffer, autoplay: !this.still, stateMachines: this.text.machine || undefined, enableRiveAssetCDN: false, shouldDisableRiveListeners: false,
          layout: new Layout({ fit: this.variant === "cover" ? Fit.Cover : Fit.Contain, alignment: Alignment.Center }), onLoad: () => done(), onLoadError: e => fail(Error("Rive could not read this file. " + String((e as any)?.data ?? ""))) });
      });
    }
    this.rive?.resizeDrawingSurfaceToCanvas();
    if (this.text.machine && this.text.input) {
      const input = this.rive.stateMachineInputs(this.text.machine)?.find(i => i.name === this.text.input);
      if (!input) throw Error(`No input named ${this.text.input} in ${this.text.machine}.`);
      input.value = this.rows[0].Value;
    }
    await new Promise(done => setTimeout(done, 120));
  }
  protected clear() { this.rive?.cleanup(); this.rive = undefined; }
}
