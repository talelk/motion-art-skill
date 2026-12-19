// Draws the cloud and carries it from one form to the next. A frame depends on the time only.
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { C, N, form, raw, sm, stars, type Cloud, type Form, type Tag } from './forms';
import type { Model, View } from './model';

export const MORPH = 3.2; // seconds
const GROUPS = 12, VERT = `attribute vec4 pa,na,ta,ka,pb,nb,tb,kb,seed;uniform mat4 ma,mb;uniform float morph,time,scale,show,calm,wa[${GROUPS}],wb[${GROUPS}];varying vec3 c;
 vec3 shade(vec4 p,vec4 n,vec4 t,vec4 k,mat4 m,float w,vec3 v,out float head){vec3 nn=mat3(m)*n.xyz;float solid=step(.5,dot(nn,nn)),face=dot(normalize(nn+1e-5),normalize(-v)),lit=mix(1.,mix(.05,1.,smoothstep(-.05,.45,face)),solid);
  float rim=solid*pow(1.-clamp(abs(face),0.,1.),2.5)*step(0.,face),wave=solid*pow(.5+.5*sin(p.x*1.3-time*1.5+p.y*.8),16.)*t.w;head=k.y*pow(fract(k.x-time*.3),24.)*w;
  return (t.rgb*((.1+1.15*t.w*t.w)*lit+rim*.5)+vec3(.7,.9,1.)*wave*lit*.55)*n.w*w*(.78+.45*sin(time*1.7+seed.w*62.8))+mix(t.rgb,vec3(.8,.93,1.),.6)*head*lit*(.4+n.w);}
 void main(){float e=clamp(morph*1.75-seed.w*.75,0.,1.);e=e*e*e*(e*(e*6.-15.)+10.);vec3 a=(ma*vec4(pa.xyz,1.)).xyz,b=(mb*vec4(pb.xyz,1.)).xyz;float fly=sin(3.14159*e)*calm;
  vec3 q=mix(a,b,e);float an=fly*1.1;q.xz=mat2(cos(an),-sin(an),sin(an),cos(an))*q.xz;q+=seed.xyz*fly*1.5+vec3(0.,sin(q.x*1.2+time)*.25,0.)*fly;
  vec4 v=viewMatrix*vec4(q,1.);float ha,hb;vec3 x=shade(pa,na,ta,ka,ma,wa[int(ka.z)],v.xyz,ha),y=shade(pb,nb,tb,kb,mb,wb[int(kb.z)],v.xyz,hb);c=mix(x,y,e)*show+mix(ta.rgb,tb.rgb,e)*fly*.16*show;
  gl_Position=projectionMatrix*v;gl_PointSize=clamp(scale*(mix(pa.w,pb.w,e)+1.3*mix(ha,hb,e))/(-v.z),1.,48.);}`;
const FRAG = 'varying vec3 c;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;gl_FragColor=vec4(c*exp(-r*r*3.2),1.);}';
const FULL = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,1.,1.);}';
const EDGE = { // melts into the page colour, with a little grain against banding
  uniforms: { tDiffuse: { value: null }, night: { value: new THREE.Color(C.night).convertLinearToSRGB() } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position,1.);}',
  fragmentShader: 'uniform sampler2D tDiffuse;uniform vec3 night;varying vec2 v;void main(){vec3 c=texture2D(tDiffuse,v).rgb;float e=smoothstep(0.,.1,v.x)*smoothstep(0.,.05,1.-v.x)*smoothstep(0.,.1,v.y)*smoothstep(0.,.08,1.-v.y);float g=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5;gl_FragColor=vec4(mix(night,c+g*.012,e),1.);}',
};
export class World {
  readonly camera = new THREE.PerspectiveCamera(24, 1, .1, 200); turn = 0; tilt = 0; tags: (Tag & { x: number; y: number; o: number })[] = [];
  private scene = new THREE.Scene(); private composer: EffectComposer; private points: THREE.Points[] = []; private a: Form | null = null; private b: Form | null = null; private view: View = 'brain'; private key = ''; private pick = ''; private was = ''; private start = 0; private since = 0; private w = 1; private h = 1; private ratio = 1; private calm = 1; private seed: THREE.BufferAttribute; private sky: THREE.Points;

  constructor(private renderer: THREE.WebGLRenderer) {
    renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15; this.camera.position.z = 17; this.scene.background = new THREE.Color(C.night);
    const seed = new Float32Array(N * 4); let s = 21; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); for (let i = 0; i < N; i++) { seed.set([r() * 2 - 1, r() * 2 - 1, r() * 2 - 1, .55 * r() + .45 * i / N], i * 4); } this.seed = new THREE.BufferAttribute(seed, 4);
    const back = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { n: { value: new THREE.Color(C.night) }, a: { value: new THREE.Color(C.sky) }, b: { value: new THREE.Color(C.violet) }, o: { value: new THREE.Color(C.orange) } }, vertexShader: FULL,
      fragmentShader: 'uniform vec3 n,a,b,o;varying vec2 v;void main(){vec2 q=(v-.5)*vec2(1.7,1.);gl_FragColor=vec4(n*2.3+a*exp(-dot(q,q)*5.)*.034+b*exp(-dot(q-vec2(.6,-.35),q-vec2(.6,-.35))*6.)*.06+o*exp(-dot(q-vec2(.75,.4),q-vec2(.75,.4))*9.)*.012,1.);}' })); back.frustumCulled = false; back.renderOrder = -1; this.scene.add(back);
    this.sky = this.make(stars(), stars()); this.scene.add(this.sky);
    this.composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType })); this.composer.addPass(new RenderPass(this.scene, this.camera)); this.composer.addPass(new UnrealBloomPass(new THREE.Vector2(4, 4), .42, .7, .33)); this.composer.addPass(new OutputPass()); this.composer.addPass(new ShaderPass(EDGE));
  }
  private make(a: Cloud, b: Cloud) {
    const g = new THREE.BufferGeometry(); ([['pa', a.P], ['na', a.N], ['ta', a.T], ['ka', a.K], ['pb', b.P], ['nb', b.N], ['tb', b.T], ['kb', b.K]] as [string, Float32Array][]).forEach(([k, v]) => g.setAttribute(k, new THREE.BufferAttribute(v, 4))); g.setAttribute('seed', this.seed); g.setDrawRange(0, a.n);
    const ones = () => ({ value: new Array(GROUPS).fill(1) }), m = new THREE.ShaderMaterial({ uniforms: { ma: { value: new THREE.Matrix4() }, mb: { value: new THREE.Matrix4() }, morph: { value: 1 }, time: { value: 0 }, scale: { value: 1 }, show: { value: 1 }, calm: { value: 1 }, wa: ones(), wb: ones() }, vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending });
    const p = new THREE.Points(g, m); p.frustumCulled = false; return p;
  }
  size(w: number, h: number, ratio: number) { this.w = w; this.h = h; this.ratio = ratio; this.renderer.setPixelRatio(ratio); this.renderer.setSize(w, h, false); this.composer.setPixelRatio(ratio); this.composer.setSize(w, h); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); }

  show(view: View, model: Model, time: number, before?: { view: View; model: Model }) {
    const key = view + JSON.stringify(model.items) + (view === 'signal' ? model.pick : ''); this.was = this.pick; this.pick = model.pick; this.since = time; if (key === this.key) return;
    this.a = this.b ?? (before ? form(before.view, before.model.items, before.model.pick) : raw()); this.b = form(view, model.items, model.pick); this.calm = this.key && this.view === view ? .12 : 1; if (this.calm < 1) this.b.spin = 0; // in Power BI each page has its own copy, which starts from the form of the page before
    this.was = this.pick; this.view = view; this.key = key; this.start = time;
    this.points.forEach(p => { p.geometry.dispose(); (p.material as THREE.Material).dispose(); this.scene.remove(p); });
    this.points = [this.make(this.a.body, this.b.body), ...this.a.extras.map(e => this.make(e, e)), ...this.b.extras.map(e => this.make(e, e))]; this.scene.add(...this.points); this.tags = this.b.tags.map(t => ({ ...t, x: 0, y: 0, o: 0 }));
  }
  private matrix(f: Form, t: number, settled: number) {
    const m = new THREE.Matrix4(), e = new THREE.Euler(f.rot[0] + .03 * Math.sin(t * .21) + this.tilt, f.rot[1] + .11 * Math.sin(t * .27) + this.turn + f.spin * (1 - settled), f.rot[2]);
    if (f.face) { const k = sm(0, 1.5, t - this.since), a = f.face(this.was), b = f.face(this.pick); e.x += (a[0] + (b[0] - a[0]) * k) * Math.PI / 180; e.y -= (a[1] + (b[1] - a[1]) * k) * Math.PI / 180; }
    return m.makeRotationFromEuler(e).setPosition(f.at[0], f.at[1], f.at[2]);
  }
  render(time: number) {
    if (!this.a || !this.b) return; const age = time - this.start, morph = Math.min(1, Math.max(0, age / MORPH)), k = sm(0, .8, time - this.since), ease = 1 - Math.pow(1 - Math.min(1, age / 4.4), 3), ma = this.matrix(this.a, time, 1), mb = this.matrix(this.b, time, ease);
    const on = (pick: string, name: string) => (!pick || !name ? 1 : pick === name ? 1.35 : .13), w = this.b.groups.map(n => (this.view === 'signal' ? 1 : on(this.was, n) * (1 - k) + on(this.pick, n) * k)); while (w.length < GROUPS) w.push(1);
    const extrasA = this.a.extras.length; [this.sky, ...this.points].forEach((p, i) => { const u = (p.material as THREE.ShaderMaterial).uniforms; u.time.value = time; u.calm.value = this.calm; u.scale.value = this.h * this.ratio * .06; if (!i) return; const body = i === 1, old = !body && i < 2 + extrasA; u.ma.value = old || body ? ma : mb; u.mb.value = old ? ma : mb; u.morph.value = body ? morph : 1; u.show.value = body ? 1 : old ? 1 - sm(0, .3, morph) : sm(.75, 1, morph); if (!old) u.wb.value = w; if (!old && !body) u.wa.value = w; });
    const v = new THREE.Vector3(); this.tags.forEach((t, i) => { v.fromArray(t.at).applyMatrix4(mb).project(this.camera); t.x = (v.x + 1) / 2 * this.w; t.y = (1 - v.y) / 2 * this.h; const face = t.normal ? sm(.02, .22, v.fromArray(t.normal).transformDirection(mb).z) : 1, lit = (p: string) => (this.view === 'signal' || !p || !t.name || p === t.name ? 1 : .1); t.o = face * sm(MORPH * .78 + i * .09, MORPH * .78 + .5 + i * .09, age) * (lit(this.was) * (1 - k) + lit(this.pick) * k); });
    this.composer.render();
  }
  dispose() { this.points.forEach(p => { p.geometry.dispose(); (p.material as THREE.Material).dispose(); }); this.composer.dispose(); this.renderer.dispose(); }
}
