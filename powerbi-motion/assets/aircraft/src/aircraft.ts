// Projection orthographique avec tampon de profondeur. Axe X du nez vers la queue.
const pi = Math.PI,
  T = 2 * pi,
  c = Math.cos,
  s = Math.sin;
function model(wide) {
  const triangles = [],
    tri = (a, b, d, col) => triangles.push([a, b, d, col]),
    quad = (a, b, d, e, col) => {
      tri(a, b, d, col);
      tri(a, d, e, col);
    };
  const white = 0xeceff2,
    red = 0xcf1332,
    dark = 0x172638,
    metal = 0x8996aa;
  function lathe(profile, cy, cz, n, color) {
    let ring;
    for (let k = 0; k < profile.length; k++) {
      let [x, r, h = 0] = profile[k],
        row = [];
      for (let j = 0; j <= n; j++) {
        let a = (T * j) / n;
        row.push([x, cy + h + r * c(a), cz + r * s(a)]);
        if (k && j)
          quad(
            ring[j - 1],
            row[j - 1],
            row[j],
            ring[j],
            typeof color === "function" ? color(k, j, x, a) : color,
          );
      }
      ring = row;
    }
  }
  const r = wide ? 1.49 : 1.57;
  lathe(
    [
      [-15, 0.04, -0.38],
      [-14.91, 0.36, -0.35],
      [-14.68, 0.68, -0.31],
      [-14.28, 0.99, -0.26],
      [-13.54, 1.24, -0.16],
      [-12.7, r * 0.96, -0.03],
      [-12, r],
      [8.7, r],
      [10, r * 0.94, 0.08],
      [12, 1, 0.29],
      [14, 0.52, 0.62],
      [15, 0.28, 0.78],
      [15.13, 0.01, 0.78],
    ],
    0,
    0,
    56,
    (k, j, x, a) =>
      (k === 5 && c(a) > 0.24 && c(a) < 0.7) ||
      (k === 4 && c(a) > 0.24 && c(a) < 0.72)
        ? dark
        : white,
  );
  const box = (a, b, d, e, th, col) => {
    let pts = [a, b, d, e],
      back = pts.map((p) => [p[0], p[1] - th, p[2]]);
    quad(a, b, d, e, col);
    quad(back[0], back[1], back[2], back[3], metal);
    for (let j = 0; j < 4; j++) {
      let k = (j + 1) % 4;
      quad(pts[j], pts[k], back[k], back[j], j === 3 ? 0xabb9c9 : col);
    }
  };
  for (let t of [-1, 1]) {
    const rect = (x1, x2, y1, y2, z, col) =>
      quad(
        [x1, y1, z * t],
        [x2, y1, z * t],
        [x2, y2, z * t],
        [x1, y2, z * t],
        col,
      );
    rect(-12, 9, -0.34, -0.2, r + 0.015, red);
    rect(-12, 9, -0.46, -0.4, r + 0.018, 0xbd9360);

    for (let i = 0; i < 51; i++) {
      let x = -11.6 + i * 0.406;
      if ([2, 21, 22, 44].includes(i)) continue;
      rect(x, x + 0.16, 0.04, 0.3, r + 0.02, dark);
    }
    for (let x of [-11, -3.05, 6.2]) {
      rect(x, x + 0.47, -0.54, 0.72, r + 0.035, metal);
      rect(x + 0.036, x + 0.434, -0.5, 0.68, r + 0.05, white);
      rect(x + 0.16, x + 0.29, 0.12, 0.3, r + 0.068, dark);
    }
    for (let i = 0; i < 5; i++)
      rect(
        7.55 + i * 0.22,
        7.66 + i * 0.22,
        0.45,
        0.63,
        r + 0.09,
        i === 2 ? 0x178366 : red,
      );
    let span = wide ? 14.8 : 12.9;
    let W = (a, b, d, e) =>
      box(
        ...([a, b, d, e].map(([x, y, z]) => [x, y, z * t]) as [
          number[],
          number[],
          number[],
          number[],
        ]),
        0.17,
        0xd5dfea,
      );
    W(
      [-3.6, -0.31, 0.8],
      [3.65, -0.31, 0.8],
      [5.3, -0.08, 5],
      [-1.2, -0.08, 5],
    );
    W(
      [-1.2, -0.08, 5],
      [5.3, -0.08, 5],
      [8.64, 1.1, span - 1],
      [7.38, 1.1, span - 1],
    );
    W(
      [7.38, 1.1, span - 1],
      [8.64, 1.1, span - 1],
      [9.33, 1.45, span],
      [8.9, 1.45, span],
    );
    if (!wide)
      quad(
        [8.9, 1.45, span * t],
        [9.33, 1.45, span * t],
        [9.8, 2.8, span * t],
        [9.46, 2.78, span * t],
        red,
      );
    for (let a of [0.24, 0.51, 0.8]) {
      let z = (5 + (span - 6) * a) * t,
        x = 5.3 + 3.34 * a,
        y = -0.08 + a * 1.18;
      lathe(
        [
          [x - 1, 0],
          [x - 0.3, 0.13],
          [x + 0.54, 0.09],
          [x + 0.89, 0],
        ],
        y - 0.2,
        z,
        9,
        white,
      );
    }
    W(
      [10.8, 0.68, 0.2],
      [14.2, 0.71, 0.2],
      [15.35, 1.2, 5.56],
      [14.3, 1.2, 5.56],
    );
    let z = 4.65 * t,
      cy = -1.65;
    box(
      [-2.85, -0.46, z - 0.12],
      [0.8, -0.02, z - 0.12],
      [0.8, -0.02, z + 0.12],
      [-2.85, -0.46, z + 0.12],
      0.61,
      metal,
    );
    lathe(
      [
        [-4.05, 0.01],
        [-4.05, 0.92],
        [-4.36, 1.05],
        [-4.31, 1.19],
        [-4.05, 1.25],
        [-2.95, 1.24],
        [-1, 1.12],
        [-0.87, 0.91],
        [-0.8, 0.77],
        [0.05, 0.66],
        [0.36, 0.31],
        [0.55, 0.01],
      ],
      cy,
      z,
      42,
      (k) =>
        k < 3 ? dark : k < 5 ? metal : k < 7 ? white : k === 7 ? metal : dark,
    );
    for (let j = 0; j < 18; j++) {
      let a = (T * j) / 18;
      tri(
        [-4.08, cy, z],
        [-4.08, cy + 0.92 * c(a), z + 0.92 * s(a)],
        [-4.08, cy + 0.8 * c(a + 0.19), z + 0.8 * s(a + 0.19)],
        0x536475,
      );
    }
    lathe(
      [
        [-4.42, 0.01],
        [-4.08, 0.23],
      ],
      cy,
      z,
      12,
      metal,
    );
    // Dérive et étoile
    const v = (x, y, z = 0.105) => [x, y, z * t];
    quad(v(7.9, 1.32), v(13.83, 0.86), v(14.77, 5.43), v(13.15, 5.43), red);
    quad(v(13.15, 5.43), v(14.77, 5.43), v(14.82, 5.64), v(13.38, 5.64), white);
    for (let i = 0; i < 10; i++) {
      let pt = (j) =>
        v(
          12.76 + (j % 2 ? 0.42 : 1.08) * s((j * pi) / 5),
          3.12 + (j % 2 ? 0.42 : 1.08) * c((j * pi) / 5),
          0.13,
        );
      tri(v(12.76, 3.12, 0.13), pt(i), pt(i + 1), white);
    }
  }
  return triangles.map(([a, b, d, col]) => {
    const u = b.map((x, i) => x - a[i]),
      v = d.map((x, i) => x - a[i]),
      n = [
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
      ],
      l = Math.hypot(...n) || 1;
    return [a, b, d, col, ...n.map((x) => x / l)];
  });
}
export function bindPlane(canvas, wide, root, auto) {
  canvas.width = 1200;
  canvas.height = 760;
  const ctx = canvas.getContext("2d"),
    geo = model(wide);
  let yaw = -0.85,
    pitch = 0.36,
    drag = null;
  const w = canvas.width,
    h = canvas.height;
  const im = ctx.createImageData(w, h),
    pixels = new Uint32Array(im.data.buffer),
    depth = new Float32Array(w * h);
  function draw() {
    pixels.fill(0);
    depth.fill(-Infinity);
    let A = c(yaw),
      B = s(yaw),
      C = c(pitch),
      D = s(pitch),
      scale = Math.min(w / 40, h / Math.max(25, 43 * Math.abs(D) + 6));
    const project = ([x, y, z]) => [
      w * 0.49 + scale * (x * A - z * B),
      h * 0.506 + scale * ((x * B + z * A) * D - y * C),
      (x * B + z * A) * C + y * D,
    ];
    for (let [a, b, d, col, nx, ny, nz] of geo) {
      let [x, y, z] = project(a),
        [X, Y, Z] = project(b),
        [xx, yy, zz] = project(d);
      let du = X - x,
        dv = Y - y,
        eu = xx - x,
        ev = yy - y,
        det = du * ev - dv * eu;
      if (Math.abs(det) < 0.01) continue;
      let flip = (nx * B + nz * A) * C + ny * D > 0 ? 1 : -1;
      let lum =
        0.79 +
        0.2 * ny * flip +
        0.12 * flip * (-nx * 0.7 + nz * 0.45) +
        0.075 * Math.abs(nx * B + nz * A);
      let channel = (shift, k) =>
        Math.min(
          255,
          Math.round(((col >> shift) & 255) * lum + k * (1.07 - lum)),
        );
      let ink =
        (255 << 24) |
        (channel(0, 61) << 16) |
        (channel(8, 30) << 8) |
        channel(16, 4);
      let x0 = Math.max(0, Math.floor(Math.min(x, X, xx))),
        x1 = Math.min(w - 1, Math.ceil(Math.max(x, X, xx))),
        y1 = Math.min(h - 1, Math.ceil(Math.max(y, Y, yy)));
      for (let j = Math.max(0, Math.floor(Math.min(y, Y, yy))); j <= y1; j++) {
        for (let i = x0; i <= x1; i++) {
          let u = ((i - x) * ev - (j - y) * eu) / det,
            v = ((j - y) * du - (i - x) * dv) / det;
          if (u < -0.000001 || v < -0.000001 || u + v > 1.000001) continue;
          let dep = z + u * (Z - z) + v * (zz - z),
            idx = j * w + i;
          if (dep > depth[idx]) {
            depth[idx] = dep;
            pixels[idx] = ink;
          }
        }
      }
    }
    ctx.putImageData(im, 0, 0);
    if (Math.abs(A) > 0.27 && C > 0.42 && pitch > -0.65) {
      const side = A > 0 ? 1 : -1;
      const textPoint = (x, y) =>
        project([x, y, side * Math.sqrt((wide ? 1.49 : 1.57) ** 2 - y * y)]);
      const [tx, ty] = textPoint(A > 0 ? -10.07 : -4.38, 0.53);
      const [bx, by] = textPoint(A > 0 ? -4.38 : -10.07, 0.53);
      const [ux, uy] = textPoint(A > 0 ? -10.07 : -4.38, 0.95);
      ctx.save();
      ctx.setTransform(
        (bx - tx) / 340,
        (by - ty) / 340,
        (tx - ux) / 30,
        (ty - uy) / 30,
        tx,
        ty,
      );
      ctx.font = "bold 33px Arial";
      ctx.fillStyle = "#b61632";
      ctx.fillText("ROYAL AIR MAROC", 0, 0, 340);
      ctx.restore();
    }
  }
  draw();

  const buttons = Array.from(
    root.querySelectorAll("button"),
  ) as HTMLButtonElement[];
  let movement =
      auto && !window.matchMedia("(prefers-reduced-motion: reduce)").matches,
    frame,
    last = 0;
  const show = (i) =>
    buttons.forEach((b, j) => {
      b.classList.toggle("on", j === i + 1);
      b.setAttribute("aria-pressed", String(j === i + 1));
    });
  const pause = () => {
    movement = false;
    cancelAnimationFrame(frame);
    show(-2);
  };
  function turn(t) {
    if (!movement) return;
    if (t - last >= 40) {
      yaw += Math.min(85, t - last) * 0.00028;
      last = t;
      draw();
    }
    frame = requestAnimationFrame(turn);
  }
  function spin() {
    movement = true;
    show(-1);
    last = performance.now();
    frame = requestAnimationFrame(turn);
  }
  if (movement) spin();
  canvas.onpointerdown = (e) => {
    pause();
    drag = [e.clientX, e.clientY];
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onlostpointercapture = () => (drag = null);
  canvas.onpointermove = (e) => {
    if (drag) {
      yaw += (e.clientX - drag[0]) * 0.012;
      pitch = Math.max(
        -1.53,
        Math.min(1.53, pitch + (e.clientY - drag[1]) * 0.009),
      );
      drag = [e.clientX, e.clientY];
      draw();
    }
  };
  canvas.onkeydown = (e) => {
    if (e.key.startsWith("Arrow")) {
      e.preventDefault();
      pause();
      yaw += e.key === "ArrowLeft" ? -0.2 : e.key === "ArrowRight" ? 0.2 : 0;
      pitch += e.key === "ArrowUp" ? 0.12 : e.key === "ArrowDown" ? -0.12 : 0;
      pitch = Math.max(-1.57, Math.min(1.57, pitch));
      draw();
    }
  };
  buttons.forEach(
    (b, j) =>
      (b.onclick = () => {
        let i = j - 1,
          was = movement;
        pause();
        if (i === -1) {
          if (!was) spin();
          return;
        }
        show(i);
        [yaw, pitch] = [
          [-0.85, 0.36],
          [0, 1.57],
          [-1.57, 0.035],
          [0, 0.04],
        ][i];
        draw();
      }),
  );
  return () => {
    pause();
    canvas.onpointermove =
      canvas.onpointerdown =
      canvas.onkeydown =
      canvas.onlostpointercapture =
        null;
    buttons.forEach((b) => (b.onclick = null));
  };
}
