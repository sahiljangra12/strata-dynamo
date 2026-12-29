// Drawing engine shared by the globe and the flat map. Everything is painted in longitude/latitude degrees (plate carrée), so both views show identical data.
import { feature, mesh } from "topojson-client"; import { geoContains } from "d3-geo";
import { ramp, css, anomalyColor, gridValue } from "../lib/science.js"; import { gibsUrl, colormapUrl, readColormap } from "../lib/layers.js";
const J = (b, f) => (J[f] ||= fetch(b + "data/" + f).then(r => { if (!r.ok) throw Error(f + " " + r.status); return r.json(); }).catch(e => { delete J[f]; throw e; }));
export const loadJson = J;
/** Lines break where they cross 180°. Rings that cross it are unwrapped and drawn on both edges, so fills never smear across the map. */
export function unwrap(r) { const o = [r[0].slice()]; for (let i = 1; i < r.length; i++) { let x = r[i][0]; const p = o[i - 1][0]; while (x - p > 180) x -= 360; while (x - p < -180) x += 360; o.push([x, r[i][1]]); } return o; }
function toPath(g) { const p = new Path2D(), put = (r, s = 0) => r.forEach(([x, y], i) => i ? p.lineTo(x + s, y) : p.moveTo(x + s, y));
  const line = r => r.forEach(([x, y], i) => i && Math.abs(x - r[i - 1][0]) < 180 ? p.lineTo(x, y) : p.moveTo(x, y));
  const ring = r => { const u = unwrap(r), n = u.length - 1; if (Math.abs(u[0][0] - u[n][0]) > 1) { put(r); p.closePath(); return; } put(u); p.closePath(); const lo = Math.min(...u.map(q => q[0])), hi = Math.max(...u.map(q => q[0])); if (hi > 180.001) { put(u, -360); p.closePath(); } if (lo < -180.001) { put(u, 360); p.closePath(); } };
  const go = g => g.type === "GeometryCollection" ? g.geometries.forEach(go) : g.type === "Polygon" ? g.coordinates.forEach(ring) : g.type === "MultiPolygon" ? g.coordinates.flat().forEach(ring) : g.type === "LineString" ? line(g.coordinates) : g.type === "MultiLineString" ? g.coordinates.forEach(line) : 0; go(g); return p; }
export class World {
  constructor(base) { this.base = base; this.imgs = new Map(); }
  async init() {
    const [t, C] = await Promise.all([J(this.base, "world.json"), J(this.base, "countries.json")]); const o = t.objects.countries;
    this.countries = feature(t, o).features.map(f => ({ f, path: toPath(f.geometry), iso: C[f.id]?.[0], name: C[f.id]?.[1] || f.properties.name })); this.lines = toPath(mesh(t, o)); return this;
  }
  async grid() { return this.G ||= await fetch(this.base + "data/grid.bin").then(r => { if (!r.ok) throw Error("grid " + r.status); return r.arrayBuffer(); }).then(b => new Int8Array(b)); }
  async prepare(l) { if (l.kind === "grid") { this.gm = await J(this.base, "grid.json"); await this.grid(); } if (l.kind === "country") l.d = await J(this.base, l.id === "co2pc" ? "carbon.json" : "energy.json"); }
  times(l) { if (l.kind === "grid") { const a = []; for (let y = this.gm.years[0]; y <= this.gm.years[1]; y++) a.push(String(y)); return [...a, this.gm.latestMonth]; } if (l.kind === "country") { const a = []; for (let y = l.d.start; y <= l.d.end; y++) a.push(String(y)); return a; } return null; }
  slice(t) { return t.length === 4 ? +t - this.gm.years[0] : this.gm.slices - 1; }
  value(l, t, lat, lon, iso) { if (l.kind === "grid") return gridValue(this.G, this.slice(t), lat, lon); const c = l.d.countries[iso]; return c?.[l.key]?.[+t - l.d.start] ?? null; }
  at(lat, lon) { return this.countries.find(c => geoContains(c.f, [lon, lat])); }
  image(l, date, box, w, h) { const u = gibsUrl(l, date, box, w, h); if (this.imgs.has(u)) return this.imgs.get(u); const p = new Promise((ok, no) => { const i = new Image(); i.crossOrigin = "anonymous"; const t = setTimeout(() => { i.src = ""; no(Error("NASA GIBS did not answer in time")); }, 45e3); i.onload = () => { clearTimeout(t); ok(i); }; i.onerror = () => { clearTimeout(t); no(Error("NASA GIBS has no picture for this date, or could not be reached")); }; i.src = u; }); this.imgs.set(u, p); p.catch(() => this.imgs.delete(u)); if (this.imgs.size > 24) this.imgs.delete(this.imgs.keys().next().value); return p; }
  async colormap(l) { return l.cm ||= await fetch(colormapUrl(l)).then(r => { if (!r.ok) throw Error("no color map"); return r.text(); }).then(t => readColormap(new DOMParser().parseFromString(t, "text/xml"))); }
  /** Exact lookup: ask GIBS for a tiny picture around the point and translate its center color with NASA's own color table. */
  async probe(l, date, lat, lon) { const cm = await this.colormap(l), d = .005; const i = await this.image({ ...l, fmt: "image/png" }, date, [lon - d, lat - d, lon + d, lat + d], 5, 5); const c = new OffscreenCanvas(5, 5), x = c.getContext("2d"); x.drawImage(i, 0, 0); const [r, g, b, a] = x.getImageData(2, 2, 1, 1).data; if (a < 200) return { nodata: true }; const e = cm.lookup.get(`${r},${g},${b}`); return e ? { ...e, units: cm.units } : { unknown: true }; }
  /** view: {k: px per degree, x: left lon, y: top lat, w, h} */
  paint(ctx, v, l, t, img) {
    ctx.save(); if (l?.kind === "grid") { const s = this.slice(t) * 16200, q = 2 * v.k; for (let r = 0; r < 90; r++) { const y = (v.y - 90 + 2 * r) * v.k; if (y > v.h || y + q < 0) continue; for (let c = 0; c < 180; c++) { const x = (c * 2 - 180 - v.x) * v.k; if (x > v.w || x + q < 0) continue; const z = this.G[s + r * 180 + c]; ctx.fillStyle = z === -128 ? "#0b1013" : css(anomalyColor(z / 10)); ctx.fillRect(Math.floor(x), Math.floor(y), Math.ceil(q) + 1, Math.ceil(q) + 1); } } }
    if (l?.kind === "gibs" && img) ctx.drawImage(img.i, (img.b[0] - v.x) * v.k, (v.y - img.b[3]) * v.k, (img.b[2] - img.b[0]) * v.k, (img.b[3] - img.b[1]) * v.k);
    const T = ctx.getTransform(); ctx.transform(v.k, 0, 0, -v.k, -v.x * v.k, v.y * v.k);
    if (l?.kind === "country") for (const c of this.countries) { const z = this.value(l, t, 0, 0, c.iso); ctx.fillStyle = z == null ? "#23292d" : css(ramp(l.ramp, z / l.max)); ctx.fill(c.path); }
    if (v.lines !== false) { ctx.strokeStyle = v.lines || "rgba(255,255,255,.42)"; ctx.lineWidth = (v.lw || 1) / v.k; ctx.stroke(this.lines); } ctx.setTransform(T); ctx.restore();
  }
}
export class Flat {
  constructor(host, base, o = {}) { this.host = host; this.o = o; this.c = document.createElement("canvas"); this.c.setAttribute("aria-hidden", "true"); host.append(this.c); this.x = this.c.getContext("2d"); this.lon = 0; this.lat = 15; this.k = 0; this.bg = new Image(); this.bg.src = base + "textures/day-2k.webp"; this.bg.onload = () => this.draw(); new ResizeObserver(() => this.size()).observe(host); this.ctl(); }
  size() { const w = this.host.clientWidth, h = this.host.clientHeight; if (!w) return; const d = this.d = Math.min(2, devicePixelRatio); this.w = w; this.h = h; this.c.width = w * d; this.c.height = h * d; this.c.style.width = w + "px"; this.c.style.height = h + "px"; this.min = Math.max(w / 360, h / 180) * .999; this.k = Math.max(this.k || this.min, Math.min(w / 360, h / 180)); this.clamp(); this.moved(); }
  clamp() { const lo = Math.min(this.w / 360, this.h / 180); this.k = Math.min(9000, Math.max(lo, this.k)); const a = this.w / this.k / 2, b = this.h / this.k / 2; this.lon = a >= 180 ? 0 : Math.max(-180 + a, Math.min(180 - a, this.lon)); this.lat = b >= 90 ? 0 : Math.max(-90 + b, Math.min(90 - b, this.lat)); }
  view() { return { k: this.k, x: this.lon - this.w / this.k / 2, y: this.lat + this.h / this.k / 2, w: this.w, h: this.h }; }
  box() { const v = this.view(); return [Math.max(-180, v.x), Math.max(-90, v.y - v.h / v.k), Math.min(180, v.x + v.w / v.k), Math.min(90, v.y)]; }
  px(lat, lon) { const v = this.view(); return { x: (lon - v.x) * v.k, y: (v.y - lat) * v.k }; } ll(x, y) { const v = this.view(); return { lon: v.x + x / v.k, lat: v.y - y / v.k }; }
  moved() { this.draw(); clearTimeout(this.t); this.t = setTimeout(() => this.o.onmove?.(), 260); }
  draw() { if (this.rq || !this.w) return; this.rq = requestAnimationFrame(() => { this.rq = 0; const x = this.x, v = this.view(); x.setTransform(this.d, 0, 0, this.d, 0, 0); x.fillStyle = "#03080B"; x.fillRect(0, 0, this.w, this.h); if (this.bg.complete && this.bg.naturalWidth) { x.globalAlpha = .55; x.drawImage(this.bg, (-180 - v.x) * v.k, (v.y - 90) * v.k, 360 * v.k, 180 * v.k); x.globalAlpha = 1; } this.o.paint?.(x, v); }); }
  zoom(f, px = this.w / 2, py = this.h / 2) { const a = this.ll(px, py); this.k *= f; this.clamp(); const b = this.ll(px, py); this.lon += a.lon - b.lon; this.lat += a.lat - b.lat; this.clamp(); this.moved(); }
  to(lat, lon, k) { this.lat = lat; this.lon = lon; if (k) this.k = k; this.clamp(); this.moved(); }
  ctl() { const c = this.c, P = new Map(); let pin, mv, t0; c.style.touchAction = "none"; c.style.cursor = "crosshair"; const at = e => { const b = c.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
    c.addEventListener("pointerdown", e => { c.setPointerCapture(e.pointerId); P.set(e.pointerId, at(e)); mv = 0; t0 = e.timeStamp; if (P.size === 2) { const [a, b] = [...P.values()]; pin = Math.hypot(a[0] - b[0], a[1] - b[1]); } });
    c.addEventListener("pointermove", e => { const q = at(e), p = P.get(e.pointerId); this.o.onhover?.(this.ll(...q)); if (!p) return; P.set(e.pointerId, q); const dx = q[0] - p[0], dy = q[1] - p[1]; mv += Math.abs(dx) + Math.abs(dy); if (P.size === 2) { const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); this.zoom(d / pin, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); pin = d; return; } if (mv > 5) { this.lon -= dx / this.k; this.lat += dy / this.k; this.clamp(); this.moved(); } });
    const up = e => { if (P.delete(e.pointerId) && !P.size && e.type === "pointerup" && mv < 6 && e.timeStamp - t0 < 600) this.o.onpick?.(this.ll(...at(e))); }; c.addEventListener("pointerup", up); c.addEventListener("pointercancel", up);
    c.addEventListener("wheel", e => { e.preventDefault(); this.zoom(Math.exp(-e.deltaY * .0015), ...at(e)); }, { passive: false }); }
}
