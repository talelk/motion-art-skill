import { Engine } from "@babylonjs/core/Engines/engine";
import { Scene } from "@babylonjs/core/scene";
import { ArcRotateCamera } from "@babylonjs/core/Cameras/arcRotateCamera";
import { HemisphericLight } from "@babylonjs/core/Lights/hemisphericLight";
import { DirectionalLight } from "@babylonjs/core/Lights/directionalLight";
import { Color3, Color4 } from "@babylonjs/core/Maths/math.color";
import { Matrix, Vector3 } from "@babylonjs/core/Maths/math.vector";
import { MeshBuilder } from "@babylonjs/core/Meshes/meshBuilder";
import { StandardMaterial } from "@babylonjs/core/Materials/standardMaterial";
import { PointerEventTypes } from "@babylonjs/core/Events/pointerEvents";
import "@babylonjs/core/Culling/ray";
import { Row, Studio } from "../base";

export class Visual extends Studio {
  private engine?: Engine;
  private scene?: Scene;
  private camera?: ArcRotateCamera;
  constructor(o: any) { super(o, "twin"); }
  /** Value is a 0-1 load. Height or fill shows it, and color repeats it as good, warning or bad. */
  protected async draw(changed: boolean) {
    if (!this.engine) {
      this.stage.replaceChildren();
      const canvas = this.element(this.stage, "canvas");
      canvas.style.cssText = "width:100%;height:100%;touch-action:none";
      canvas.tabIndex = 0;
      canvas.setAttribute("aria-label", "3D scene. Arrow keys orbit.");
      this.engine = new Engine(canvas, true, { preserveDrawingBuffer: true, stencil: false, disableWebGL2Support: false });
    }
    this.engine.resize();
    const old = this.camera && !changed ? [this.camera.alpha, this.camera.beta, this.camera.radius] : null;
    this.scene?.dispose();
    const scene = (this.scene = new Scene(this.engine)), c3 = (h: string) => Color3.FromHexString(h);
    scene.clearColor = Color4.FromColor3(c3(this.paper));
    new HemisphericLight("sky", new Vector3(0.2, 1, 0.1), scene).intensity = 0.85;
    new DirectionalLight("sun", new Vector3(-0.6, -1, -0.5), scene).intensity = 0.65;
    const paint = new Map<string, StandardMaterial>();
    const material = (hex: string, alpha = 1) => { const k = hex + alpha; if (!paint.has(k)) { const m = new StandardMaterial(k, scene); m.diffuseColor = c3(hex); m.specularColor = new Color3(0.08, 0.08, 0.08); m.alpha = alpha; paint.set(k, m); } return paint.get(k); };
    const groups = this.distinct("Group"), lanes = groups.map(g => this.rows.filter(r => String(r.Group) === g)), longest = Math.max(...lanes.map(l => l.length));
    const gapX = this.variant === "floor" ? 1.5 : 1.7, gapZ = this.variant === "floor" ? 1.5 : 2.9, w = longest * gapX, d = groups.length * gapZ;
    const ground = MeshBuilder.CreateBox("ground", { width: w + 2.4, depth: d + 1.6, height: 0.12 }, scene);
    ground.position.y = -0.07; ground.material = material(this.dark ? "#1B3A52" : "#B4C2CE");
    const labels: [string, Vector3][] = [];
    lanes.forEach((lane, j) => {
      const z = (j - (groups.length - 1) / 2) * gapZ;
      labels.push([groups[j], new Vector3(-w / 2 - 1.3, 0, z)]);
      lane.forEach((r, i) => this.place(scene, material, r, (i - (longest - 1) / 2) * gapX, z));
    });
    this.camera = new ArcRotateCamera("eye", old?.[0] ?? -Math.PI / 2.9, old?.[1] ?? 0.98, old?.[2] ?? Math.max(w * 1.15, d * 1.9, 8) * Math.max(1, 1.5 / (this.width / this.height)), new Vector3(0, 0.6, 0), scene);
    this.camera.upperBetaLimit = 1.45; this.camera.lowerRadiusLimit = 4; this.camera.wheelDeltaPercentage = 0.01;
    this.camera.attachControl(true);
    this.camera.useAutoRotationBehavior = !this.still;
    if (this.camera.autoRotationBehavior) this.camera.autoRotationBehavior.idleRotationSpeed = 0.08;
    scene.onPointerObservable.add(info => {
      const at = info.pickInfo?.pickedMesh?.metadata?.at ?? scene.pick(scene.pointerX, scene.pointerY)?.pickedMesh?.metadata?.at, row = this.rows.find(r => r.index === at);
      if (info.type === PointerEventTypes.POINTERTAP) this.pick(row); else if (info.type === PointerEventTypes.POINTERMOVE) this.hover(row, (info.event as PointerEvent).clientX, (info.event as PointerEvent).clientY);
    });
    this.stage.querySelectorAll(".tag").forEach(t => t.remove());
    const tags = labels.map(([name, p]) => [this.element(this.stage, "div", "tag", name), p] as const);
    tags.forEach(([el]) => { el.style.transform = "translate(-100%,-50%)"; });
    scene.onAfterRenderObservable.add(() => tags.forEach(([el, p]) => { const v = Vector3.Project(p, Matrix.IdentityReadOnly, scene.getTransformMatrix(), this.camera.viewport.toGlobal(this.width, this.height)); el.style.left = v.x + "px"; el.style.top = v.y + "px"; }));
    this.engine.stopRenderLoop();
    await scene.whenReadyAsync();
    scene.render();
    this.engine.runRenderLoop(() => { if (!document.hidden) scene.render(); });
  }
  private place(scene: Scene, material: (h: string, a?: number) => StandardMaterial, r: Row, x: number, z: number) {
    const load = Math.max(0, Math.min(1, r.Value)), on = this.chosen < 0 || this.chosen === r.index, hue = this.risk(load), alpha = on ? 1 : 0.25, shell = this.dark ? "#3B5A70" : "#AEBECB";
    const add = (mesh: any, y: number, mat: StandardMaterial) => { mesh.position.set(x, y, z); mesh.material = mat; mesh.metadata = { at: r.index }; return mesh; };
    if (this.variant === "towers") { const h = 0.2 + 3.4 * load; add(MeshBuilder.CreateBox("t", { width: 1.1, depth: 1.1, height: h }, scene), h / 2, material(hue, alpha)); add(MeshBuilder.CreateBox("c", { width: 1.2, depth: 1.2, height: 0.08 }, scene), h + 0.04, material(shell, alpha)); }
    else if (this.variant === "tanks") { const h = Math.max(0.05, 2.2 * load); add(MeshBuilder.CreateCylinder("l", { diameter: 1.15, height: h, tessellation: 32 }, scene), h / 2, material(hue, alpha)); add(MeshBuilder.CreateCylinder("g", { diameter: 1.28, height: 2.3, tessellation: 32 }, scene), 1.15, material(shell, 0.24)); }
    else if (this.variant === "floor") add(MeshBuilder.CreateBox("f", { width: 1.3, depth: 1.3, height: 0.16 + 0.5 * load }, scene), 0.08 + 0.25 * load, material(hue, alpha));
    else { // racks: ten units, lit up to the load
      add(MeshBuilder.CreateBox("r", { width: 1.12, depth: 1.5, height: 2.5 }, scene), 1.25, material(this.dark ? "#0B1B29" : "#2B4156", alpha));
      for (let u = 0; u < 10; u++) { const unit = add(MeshBuilder.CreateBox("u", { width: 0.94, depth: 0.06, height: 0.17 }, scene), 0.2 + u * 0.232, material(u < Math.round(load * 10) ? hue : shell, alpha)); unit.position.z = z - 0.77; }
    }
  }
  protected clear() { this.scene?.dispose(); this.engine?.dispose(); this.scene = this.engine = this.camera = undefined; }
}
