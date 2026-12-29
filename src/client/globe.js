// The globe: NASA day and night imagery, lit from the Sun's real position at the shown time. Data layers replace the lighting with flat color so they read true.
import { WebGLRenderer, Scene, PerspectiveCamera, SphereGeometry, ShaderMaterial, Mesh, Vector3, TextureLoader, CanvasTexture, SRGBColorSpace, NoColorSpace, LinearFilter, LinearMipmapLinearFilter, BackSide, AdditiveBlending, RepeatWrapping } from "three";
import { subsolar, wrapLon } from "../lib/science.js";
const rad = Math.PI / 180;
export const toVec = (lat, lon, r = 1) => new Vector3(r * Math.cos(lat * rad) * Math.cos(lon * rad), r * Math.sin(lat * rad), -r * Math.cos(lat * rad) * Math.sin(lon * rad));
const V = `varying vec3 n; varying vec2 u; varying vec3 w; void main(){ n = normalize(position); u = uv; w = (modelMatrix*vec4(position,1.)).xyz; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
export function webgl() { try { const c = document.createElement("canvas"); return !!c.getContext("webgl2"); } catch { return false; } }
export class Globe {
  constructor(host, o = {}) {
    this.o = { dist: 3.2, shift: [0, 0], base: "", interactive: true, spin: .8, lat: 18, lon: 0, ...o }; this.host = host; const small = innerWidth < 800 || navigator.deviceMemory <= 4; this.small = small;
    const r = this.r = new WebGLRenderer({ antialias: true, alpha: false, powerPreference: small ? "low-power" : "default" }); r.setClearColor(0x000000); r.outputColorSpace = SRGBColorSpace; host.append(r.domElement); r.domElement.setAttribute("aria-hidden", "true");
    this.scene = new Scene(); this.cam = new PerspectiveCamera(32, 1, .01, 50); this.lat = this.o.lat; this.lon = this.o.lon; this.dist = this.o.dist; this.v = [0, 0]; this.time = null; this.playing = !matchMedia("(prefers-reduced-motion: reduce)").matches;
    const px = new CanvasTexture(Object.assign(document.createElement("canvas"), { width: 2, height: 2 }));
    this.mat = new ShaderMaterial({ uniforms: { day: { value: px }, night: { value: px }, data: { value: px }, mixD: { value: 0 }, op: { value: 1 }, sun: { value: new Vector3(1, 0, 0) }, eye: { value: new Vector3() }, lit: { value: 1 }, ready: { value: 0 } }, vertexShader: V, fragmentShader: `
      varying vec3 n; varying vec2 u; varying vec3 w; uniform sampler2D day, night, data; uniform float mixD, op, lit, ready; uniform vec3 sun, eye;
      vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
      void main(){ vec3 N = normalize(n), E = normalize(eye - w); float c = dot(N, sun), d = smoothstep(-.10, .22, c);
        vec3 a = lin(texture2D(day, u).rgb), b = texture2D(night, u).rgb; float city = max(0., b.r - b.b*.55); vec3 nt = lin(vec3(1.,.72,.42)) * pow(city, 1.4) * 3.2 + a*.006;
        float ocean = smoothstep(.0,.12, a.b - a.r*1.05); vec3 H = normalize(sun + E); float spec = pow(max(dot(N,H),0.), 60.) * .5 * ocean * d;
        vec3 col = mix(nt, a * (.10 + 1.55*max(c,0.)) + spec*vec3(1.,.93,.8), d); float tw = exp(-pow((c-.02)/.09, 2.)); col += tw * a * vec3(.55,.2,.06);
        col = mix(a*.95, col, lit); float rim = pow(1. - max(dot(N,E),0.), 3.2); col += rim * vec3(.16,.42,.9) * mix(.5, .05 + 1.1*smoothstep(-.2,.5,c), lit);
        vec4 q = texture2D(data, u); vec3 dc = lin(q.rgb/max(q.a,.001)); col = mix(col, dc, q.a*mixD*op);
        gl_FragColor = vec4(pow(col*ready, vec3(1./2.2)), 1.); }` });
    this.ball = new Mesh(new SphereGeometry(1, small ? 96 : 160, small ? 64 : 100), this.mat); this.scene.add(this.ball);
    this.air = new Mesh(new SphereGeometry(1.085, 96, 64), new ShaderMaterial({ side: BackSide, blending: AdditiveBlending, transparent: true, depthWrite: false, uniforms: { sun: this.mat.uniforms.sun, eye: this.mat.uniforms.eye, lit: this.mat.uniforms.lit, ready: this.mat.uniforms.ready }, vertexShader: V, fragmentShader: `
      varying vec3 n; varying vec3 w; uniform vec3 sun, eye; uniform float lit, ready; void main(){ vec3 E = normalize(w-eye); float b = length(cross(eye, E)); float h = (b-1.)/.085; float a = h<0.?0.:exp(-h*5.)*(1.-smoothstep(.7,1.,h)); float c = dot(normalize(w), sun); gl_FragColor = vec4(vec3(.25,.55,1.)*a*ready*mix(.45, .03+1.05*smoothstep(-.25,.45,c), lit), a); }` })); this.scene.add(this.air);
    const L = new TextureLoader(), fix = t => { t.colorSpace = NoColorSpace; t.wrapS = RepeatWrapping; t.anisotropy = Math.min(8, r.capabilities.getMaxAnisotropy()); return t; };
    const get = q => Promise.all(["day", "night"].map(k => L.loadAsync(`${this.o.base}textures/${k}-${q}.webp`))).then(([a, b]) => { const U = this.mat.uniforms; U.day.value = fix(a); U.night.value = fix(b); this.kick(); });
    // The light pictures come first so the globe appears quickly. Large screens then get the sharp ones.
    this.loaded = get("2k").then(() => { this.t0 = performance.now(); this.kick(); this.o.onready?.(); if (!small) get("4k").catch(() => {}); });
    if (this.o.interactive) this.controls(r.domElement); new ResizeObserver(() => this.size()).observe(host); this.size();
    this.vis = true; new IntersectionObserver(e => { this.vis = e[0].isIntersecting; this.kick(); }).observe(host); document.addEventListener("visibilitychange", () => this.kick());
    r.domElement.addEventListener("webglcontextlost", e => { e.preventDefault(); this.lost = true; this.o.onlost?.(); }); r.domElement.addEventListener("webglcontextrestored", () => { this.lost = false; this.kick(); });
  }
  size() { const w = this.host.clientWidth, h = this.host.clientHeight; if (!w || !h) return; this.r.setPixelRatio(Math.min(devicePixelRatio, this.small ? 1.6 : 2)); this.r.setSize(w, h); this.cam.aspect = w / h; const s = this.o.shift; this.cam.setViewOffset(w, h, -s[0] * w, -s[1] * h, w, h); this.kick(); }
  kick() { this.dirty = true; if (!this.raf && !this.lost && this.vis && !document.hidden) this.raf = requestAnimationFrame(t => this.frame(t)); }
  frame(t) {
    this.raf = 0; const dt = Math.min(50, t - (this.last || t)); this.last = t; let more = false; const U = this.mat.uniforms;
    if (this.fly) { const k = Math.min(1, (t - this.fly.t) / this.fly.d), e = 1 - (1 - k) ** 3, f = this.fly; this.lat = f.a[0] + (f.b[0] - f.a[0]) * e; this.lon = f.a[1] + wrapLon(f.b[1] - f.a[1]) * e; this.dist = f.a[2] + (f.b[2] - f.a[2]) * e; if (k === 1) this.fly = null; more = true; }
    else if (!this.drag) { if (Math.abs(this.v[0]) + Math.abs(this.v[1]) > .001) { this.lon += this.v[0] * dt; this.lat += this.v[1] * dt; const f = Math.exp(-dt / 260); this.v = this.v.map(x => x * f); more = true; } else if (this.playing && this.o.spin) { this.lon += this.o.spin * dt / 1000; more = true; } }
    this.lat = Math.max(-88, Math.min(88, this.lat)); this.lon = wrapLon(this.lon); const s = subsolar(this.time || new Date()); U.sun.value.copy(toVec(s.lat, s.lon)); const p = toVec(this.lat, this.lon, this.dist); this.cam.position.copy(p); this.cam.up.set(0, 1, 0); this.cam.lookAt(0, 0, 0); U.eye.value.copy(p);
    if (this.t0 && U.ready.value < 1) { U.ready.value = matchMedia("(prefers-reduced-motion: reduce)").matches ? 1 : Math.min(1, (performance.now() - this.t0) / 1400); more = true; }
    this.r.render(this.scene, this.cam); this.o.onframe?.(this); if (more) this.kick();
  }
  setData(canvas, op = 1) { const U = this.mat.uniforms; if (this.tex) this.tex.dispose(); if (!canvas) { U.mixD.value = 0; U.lit.value = 1; this.tex = null; } else { const t = this.tex = new CanvasTexture(canvas); t.colorSpace = NoColorSpace; t.wrapS = RepeatWrapping; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.premultiplyAlpha = true; t.anisotropy = 8; U.data.value = t; U.mixD.value = 1; U.op.value = op; U.lit.value = 0; } this.kick(); }
  opacity(v) { this.mat.uniforms.op.value = v; this.kick(); }
  to(lat, lon, dist = this.dist, d = 1400) { this.v = [0, 0]; if (matchMedia("(prefers-reduced-motion: reduce)").matches) d = 1; this.fly = { a: [this.lat, this.lon, this.dist], b: [lat, lon, dist], t: performance.now(), d }; this.kick(); }
  zoom(f) { this.dist = Math.max(1.18, Math.min(6, this.dist * f)); this.kick(); }
  play(on) { this.playing = on; this.kick(); }
  pick(cx, cy) { const b = this.r.domElement.getBoundingClientRect(), v = new Vector3((cx - b.left) / b.width * 2 - 1, 1 - (cy - b.top) / b.height * 2, .5).unproject(this.cam).sub(this.cam.position).normalize(), o = this.cam.position, k = o.dot(v), d = k * k - o.lengthSq() + 1; if (d < 0) return null; const p = o.clone().addScaledVector(v, -k - Math.sqrt(d)); return { lat: Math.asin(p.y) / rad, lon: Math.atan2(-p.z, p.x) / rad }; }
  project(lat, lon) { const p = toVec(lat, lon), vis = p.dot(this.cam.position) > 1; p.project(this.cam); return { x: (p.x + 1) / 2 * this.host.clientWidth, y: (1 - p.y) / 2 * this.host.clientHeight, vis }; }
  controls(c) {
    const P = new Map(); let pin, moved, t0; c.style.touchAction = this.o.touch || "none"; c.style.cursor = "grab";
    c.addEventListener("pointerdown", e => { c.setPointerCapture(e.pointerId); P.set(e.pointerId, [e.clientX, e.clientY]); this.drag = true; this.fly = null; this.v = [0, 0]; moved = 0; t0 = e.timeStamp; if (P.size === 2) { const [a, b] = [...P.values()]; pin = Math.hypot(a[0] - b[0], a[1] - b[1]); } });
    c.addEventListener("pointermove", e => { const p = P.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; P.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.abs(dx) + Math.abs(dy); if (P.size === 2) { const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); this.zoom(pin / d); pin = d; return; } const k = (this.dist - 1) * 32 / this.host.clientHeight; this.lon -= dx * k; this.lat += dy * k; const dt = Math.max(8, e.timeStamp - (this.pt || 0)); this.pt = e.timeStamp; this.v = [-dx * k / dt, dy * k / dt]; this.kick(); });
    const up = e => { if (!P.delete(e.pointerId)) return; if (!P.size) { this.drag = false; if (e.timeStamp - (this.pt || 0) > 80) this.v = [0, 0]; if (e.type === "pointerup" && moved < 6 && e.timeStamp - t0 < 500) { const g = this.pick(e.clientX, e.clientY); if (g) this.o.onpick?.(g); } this.kick(); } }; c.addEventListener("pointerup", up); c.addEventListener("pointercancel", up);
    if (this.o.wheel !== false) c.addEventListener("wheel", e => { e.preventDefault(); this.zoom(Math.exp(e.deltaY * .0011)); }, { passive: false });
  }
}
