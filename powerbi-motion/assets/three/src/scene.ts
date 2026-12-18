import * as T from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";

export type Site = { name: string; value: number; index: number };
export class Scene {
  private view = new T.Scene();
  private camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.1, 150);
  private controls: OrbitControls;
  private gl: T.WebGLRenderer;
  private frame = 0;
  private buildings: T.Mesh[] = [];
  private gold = new T.MeshStandardMaterial({
    color: 0xf1c77d,
    roughness: 0.36,
    metalness: 0.25,
  });
  private green = new T.MeshStandardMaterial({
    color: 0x46bd9c,
    roughness: 0.38,
    metalness: 0.24,
  });
  private start?: [number, number];
  private spinning = false;
  private disposed = false;
  private rendering = false;
  private last = 0;
  private span = 15;
  private box = new T.BoxGeometry(1, 1, 1);

  constructor(
    private canvas: HTMLCanvasElement,
    data: Site[],
    pick: (i: number) => void,
  ) {
    const context = canvas.getContext("webgl2", {
      alpha: true,
      antialias: true,
    });
    if (!context) throw Error("WebGL2 required");
    this.gl = new T.WebGLRenderer({
      canvas,
      context,
      alpha: true,
      antialias: true,
    });
    this.gl.setPixelRatio(Math.min(devicePixelRatio || 1, 1.65));
    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.enablePan = false;
    this.controls.minZoom = 0.55;
    this.controls.maxZoom = 3;
    this.controls.minPolarAngle = 0.06;
    this.controls.maxPolarAngle = 1.37;
    this.controls.target.set(0, 1.15, 0);
    this.controls.autoRotateSpeed = 0.58;
    this.camera.position.set(11, 11, 15);
    this.controls.update();
    this.controls.addEventListener("change", this.redraw);
    this.view.add(new T.HemisphereLight(0xe6fff6, 0x275652, 2.0));
    const light = new T.DirectionalLight(0xffedcd, 2.35);
    light.position.set(-6, 14, 6);
    this.view.add(light);
    const material = (color: number) =>
      new T.MeshStandardMaterial({ color, roughness: 0.7 });
    const dark = material(0x113d3e),
      trim = material(0xffefd2),
      glass = material(0x133333),
      base = material(0x25625e);
    const block = (
      parent: T.Object3D,
      mat: T.Material,
      x: number,
      y: number,
      z: number,
      w: number,
      h: number,
      d: number,
    ) => {
      const m = new T.Mesh(this.box, mat);
      m.position.set(x, y, z);
      m.scale.set(w, h, d);
      parent.add(m);
      return m;
    };
    const grid = new T.GridHelper(65, 65, 0x3e776d, 0x265655);
    const gm = grid.material as T.LineBasicMaterial;
    gm.transparent = true;
    gm.opacity = 0.34;
    this.view.add(grid);
    const ring = (r: number) => {
      const m = new T.Mesh(
        new T.RingGeometry(r, r + 0.018, 160),
        new T.MeshBasicMaterial({
          color: 0x4d9481,
          transparent: true,
          opacity: 0.75,
        }),
      );
      m.rotation.x = -Math.PI / 2;
      m.position.y = 0.02;
      this.view.add(m);
    };
    const max = Math.max(1e-10, ...data.map((r) => r.value));
    const rad = data.length === 1 ? 0 : Math.max(3, data.length * 0.52);
    this.span = Math.max(13, rad * 2 + 6);
    ring(rad + 1.82);
    if (rad > 2) ring(rad - 1.65);
    data.forEach((row, i) => {
      const g = new T.Group(),
        a = (i * 2 * Math.PI) / data.length + 0.25;
      g.position.set(rad * Math.cos(a), 0, rad * Math.sin(a));
      g.userData.site = i;
      this.view.add(g);
      const slab = new T.Mesh(
        new T.CylinderGeometry(1.29, 1.38, 0.24, 48),
        base,
      );
      slab.position.y = 0.14;
      g.add(slab);
      block(g, dark, 0, 0.34, 0, 1.76, 0.16, 1.43);
      block(g, trim, 0, 0.46, 0, 1.64, 0.08, 1.35);
      const h = (2.85 * row.value) / max;
      block(g, glass, 0, 0.91, 0, 1.39, 0.83, 1.08);
      for (const side of [-1, 1]) {
        for (let j = -2; j <= 2; j++)
          block(g, trim, j * 0.33, 0.91, 0.555 * side, 0.06, 0.83, 0.065);
        for (const z of [-0.35, 0, 0.35])
          block(g, trim, side * 0.7, 0.91, z, 0.05, 0.8, 0.05);
      }
      block(g, trim, 0, 1.35, 0, 1.61, 0.1, 1.34);
      const tower = block(
        g,
        this.green,
        0,
        1.42 + h / 2,
        0,
        1.29,
        Math.max(0.01, h),
        1.02,
      );
      this.buildings.push(tower);
      for (let floor = 0.22; floor < h; floor += 0.33)
        block(g, dark, 0, 1.42 + floor, 0, 1.31, 0.04, 1.04);
      block(g, trim, 0, 1.47 + h, 0, 1.4, 0.1, 1.12);
      block(g, dark, 0, 1.55 + h, 0, 0.77, 0.08, 0.58);
    });
    canvas.onpointerdown = (e) => {
      this.start = [e.clientX, e.clientY];
    };
    canvas.onpointercancel = () => {
      this.start = undefined;
    };
    canvas.onpointerup = (e) => {
      const from = this.start;
      this.start = undefined;
      if (!from || Math.hypot(e.clientX - from[0], e.clientY - from[1]) > 5)
        return;
      const r = canvas.getBoundingClientRect(),
        ray = new T.Raycaster();
      ray.setFromCamera(
        new T.Vector2(
          (2 * (e.clientX - r.left)) / r.width - 1,
          1 - (2 * (e.clientY - r.top)) / r.height,
        ),
        this.camera,
      );
      const hit = ray
        .intersectObjects(this.view.children, true)
        .find((h) => h.object.parent?.userData.site !== undefined);
      if (hit) pick(hit.object.parent.userData.site);
    };
  }
  resize(w: number, h: number) {
    if (w < 1 || h < 1) return;
    const aspect = w / h,
      half = (this.span / 2) * Math.max(1 / aspect, 0.89);
    Object.assign(this.camera, {
      left: -half * aspect,
      right: half * aspect,
      top: half,
      bottom: -half,
    });
    this.camera.updateProjectionMatrix();
    this.gl.setSize(w, h, false);
    this.redraw();
  }
  mark(i: number) {
    this.buildings.forEach(
      (b, j) => (b.material = i === j ? this.gold : this.green),
    );
    this.redraw();
  }
  home(top = false) {
    this.camera.position.set(
      ...((top ? [0.5, 20, 0.3] : [11, 11, 15]) as [number, number, number]),
    );
    this.camera.zoom = 1;
    this.camera.updateProjectionMatrix();
    this.controls.update();
    this.redraw();
  }
  spin(on: boolean) {
    this.spinning = on;
    this.controls.autoRotate = on;
    this.last = 0;
    this.redraw();
  }
  private redraw = () => {
    if (!this.disposed && !this.frame && !this.rendering)
      this.frame = requestAnimationFrame(this.draw);
  };
  private draw = (t: number) => {
    this.frame = 0;
    if (this.disposed) return;
    this.rendering = true;
    if (this.spinning && !document.hidden)
      this.controls.update(Math.min(0.08, (t - (this.last || t)) / 1000));
    this.last = t;
    this.gl.render(this.view, this.camera);
    this.rendering = false;
    if (this.spinning) this.redraw();
  };
  destroy() {
    this.disposed = true;
    cancelAnimationFrame(this.frame);
    this.canvas.onpointerdown =
      this.canvas.onpointerup =
      this.canvas.onpointercancel =
        null;
    this.controls.removeEventListener("change", this.redraw);
    this.controls.dispose();
    const resources = new Set<{ dispose(): void }>([
      this.green,
      this.gold,
      this.box,
    ]);
    this.view.traverse((o) => {
      if (o instanceof T.Mesh || o instanceof T.Line) {
        resources.add(o.geometry);
        for (const m of [o.material].flat()) resources.add(m);
      }
    });
    resources.forEach((r) => r.dispose());
    this.gl.dispose();
  }
}
