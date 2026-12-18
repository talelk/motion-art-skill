// Builds many small painted parts into one mesh, so a detailed set stays cheap to draw.
import * as THREE from 'three';
export class Kit {
  private pos: number[] = []; private nor: number[] = []; private col: number[] = []; private part: number[] = []; private stack = [new THREE.Matrix4()];
  at(x: number, y: number, z: number, ry: number, draw: () => void) { this.stack.push(this.stack.at(-1)!.clone().multiply(new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z))); draw(); this.stack.pop(); return this; }
  /** part: 0 painted, 1 takes the instance color, 2 glows, 3 and 4 legs, 5 and 6 arms. */
  add(g: THREE.BufferGeometry, color: string, m = new THREE.Matrix4(), part = 0, gain = 1) {
    const flat = g.index ? g.toNonIndexed() : g, c = new THREE.Color(color).multiplyScalar(gain); flat.applyMatrix4(this.stack.at(-1)!.clone().multiply(m));
    const p = flat.attributes.position.array, n = flat.attributes.normal.array; for (let i = 0; i < p.length; i += 3) { this.pos.push(p[i], p[i + 1], p[i + 2]); this.nor.push(n[i], n[i + 1], n[i + 2]); this.col.push(c.r, c.g, c.b); this.part.push(part); }
    flat.dispose(); g.dispose(); return this;
  }
  box(x: number, y: number, z: number, w: number, h: number, d: number, color: string, part = 0, gain = 1, rx = 0, rz = 0) { return this.add(new THREE.BoxGeometry(w, h, d), color, new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, 0, rz)).setPosition(x, y, z), part, gain); }
  tube(x: number, y: number, z: number, r: number, h: number, color: string, axis: 'x' | 'y' | 'z' = 'y', part = 0, gain = 1, top = r) { return this.add(new THREE.CylinderGeometry(top, r, h, 14), color, new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(axis === 'z' ? Math.PI / 2 : 0, 0, axis === 'x' ? Math.PI / 2 : 0)).setPosition(x, y, z), part, gain); }
  ball(x: number, y: number, z: number, r: number, color: string, part = 0, gain = 1, sy = 1) { return this.add(new THREE.SphereGeometry(r, 12, 9), color, new THREE.Matrix4().makeScale(1, sy, 1).setPosition(x, y, z), part, gain); }
  beam(a: THREE.Vector3, b: THREE.Vector3, w: number, color: string, part = 0, gain = 1) { const d = b.clone().sub(a), m = new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(.5), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()), new THREE.Vector3(1, 1, 1)); return this.add(new THREE.BoxGeometry(w, d.length(), w), color, m, part, gain); }
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3)); g.setAttribute('part', new THREE.Float32BufferAttribute(this.part, 1)); return g; }
}
/** Painted material that understands parts. walk is a shared clock; instance color only tints part 1. */
export const tone = { self: 1, rim: 1 }; // the studio look turns self-light down
export function painted(walk: { value: number } = { value: 0 }, self = 0, rough = .62) {
  const m = new THREE.MeshStandardMaterial({ roughness: rough, metalness: .05, vertexColors: true });
  m.onBeforeCompile = s => {
    s.uniforms.uWalk = walk;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float part; varying float vPart; varying vec3 vTint; uniform float uWalk;')
      .replace('#include <color_vertex>', 'vColor = vec4(1.0); vColor.rgb *= color; vPart = part; vTint = vec3(1.0);\n#ifdef USE_INSTANCING_COLOR\nvTint = instanceColor.rgb; if (part > 0.5 && part < 1.5) vColor.rgb *= instanceColor.rgb;\n#endif')
      .replace('#include <begin_vertex>', `vec3 transformed = vec3(position);
      #ifdef USE_INSTANCING
      if (part > 2.5 && uWalk >= 0.0) { float ph = uWalk * 6.5 + instanceMatrix[3].x * 2.3 + instanceMatrix[3].z * 3.1; float sg = part < 3.5 || part > 5.5 ? 1.0 : -1.0; float a = sin(ph) * 0.5 * sg * (part > 4.5 ? 0.8 : 1.0); float py = part > 4.5 ? 1.36 : 0.88; vec2 q = vec2(transformed.x, transformed.y - py); transformed.x = q.x * cos(a) - q.y * sin(a); transformed.y = q.x * sin(a) + q.y * cos(a) + py; }
      #endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vPart; varying vec3 vTint;')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\nfloat rim = pow(clamp(1.0 - abs(dot(normal, normalize(vViewPosition))), 0.0, 1.0), 2.0);
      if (vPart > 1.5 && vPart < 2.5) totalEmissiveRadiance += diffuseColor.rgb; else totalEmissiveRadiance += (diffuseColor.rgb * 0.45 + vTint * rim * ${(.55 * tone.rim).toFixed(2)}) * float(${(self * tone.self).toFixed(2)});`);
  };
  return m;
}
export function walker(bag: boolean) { // adult with jacket, moving legs and arms, optional cabin trolley. Faces -x.
  const k = new Kit();
  for (const [z, leg, arm] of [[.1, 3, 5], [-.1, 4, 6]] as const) { k.tube(0, .47, z, .062, .8, '#1B2530', 'y', leg, 1, .085); k.box(-.05, .045, z, .27, .09, .1, '#0B0E12', leg); k.tube(0, 1.09, z * 2.35, .04, .56, '#FFFFFF', 'y', arm === 5 ? 5 : 6, 1, .052); k.ball(0, .79, z * 2.35, .045, '#B9805F', arm); }
  k.add(new THREE.CapsuleGeometry(.155, .36, 5, 12), '#FFFFFF', new THREE.Matrix4().makeScale(.8, 1, 1.12).setPosition(0, 1.15, 0), 1);
  k.tube(0, 1.49, 0, .052, .1, '#B9805F').ball(-.01, 1.63, 0, .105, '#C08A68', 0, 1, 1.18).ball(.022, 1.67, 0, .111, '#1A1311', 0, 1, 1.05);
  k.box(.13, 1.17, 0, .11, .36, .26, '#2A3742');
  if (bag) { k.box(.42, .37, -.3, .24, .56, .38, '#33566B'); k.tube(.36, .84, -.3, .012, .5, '#AAB7BF'); for (const z of [-.43, -.17]) k.ball(.42, .05, z, .045, '#0B0E12'); }
  return k.geometry();
}
export function sitter() { const k = new Kit(); for (const z of [.09, -.09]) { k.tube(-.2, .5, z, .07, .42, '#1B2530', 'x'); k.tube(-.4, .27, z, .05, .46, '#1B2530'); k.beam(new THREE.Vector3(.03, 1.0, z * 2.1), new THREE.Vector3(-.22, .68, z * 1.9), .075, '#FFFFFF', 1); }
  k.add(new THREE.CapsuleGeometry(.15, .34, 5, 12), '#FFFFFF', new THREE.Matrix4().makeScale(.8, 1, 1.1).setPosition(.06, .84, 0), 1); k.tube(.04, 1.15, 0, .05, .1, '#B9805F').ball(.02, 1.28, 0, .103, '#C08A68', 0, 1, 1.18).ball(.05, 1.32, 0, .109, '#1A1311', 0, 1, 1.05); return k.geometry(); }
export function chair(pod: boolean) {
  const k = new Kit(), w = pod ? .62 : .42, c = '#FFFFFF';
  k.box(0, .4, 0, .48, .13, w, c, 1).box(.25, .78, 0, .1, .72, w, c, 1, 1, 0, -.16).box(.29, 1.17, 0, .085, .2, w * .72, '#5E7482', 0, 1, 0, -.16).box(.315, .8, 0, .02, .66, w * .94, '#28353F', 0, 1, 0, -.16);
  for (const z of [-1, 1]) k.box(.02, .6, z * (w / 2 + .012), .44, .05, .04, '#1E2932').box(.16, .18, z * w * .36, .05, .36, .03, '#8D9AA3');
  k.box(.335, .98, 0, .012, .2, .31, '#69B9E8', 2, 1.1);
  if (pod) { k.box(-.62, .42, 0, .5, .1, .5, '#8FA3AF').box(-.95, .62, 0, .07, 1.05, .9, '#42525D').box(-.2, .58, .46, 1.5, .95, .05, '#536571').box(-.905, .86, 0, .012, .32, .52, '#7CC7F0', 2, 1.2).box(.2, .72, -.42, .5, .06, .2, '#C9A26B'); }
  return k.geometry();
}
