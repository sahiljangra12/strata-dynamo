// One chart component for the whole site. Every figure carries its title, unit, source and dates into its exports.
import { scaleLinear, scaleLog } from "d3-scale"; import { line, area, stack } from "d3-shape"; import { CAT, anomalyColor, css } from "../lib/science.js";
const NS = "http://www.w3.org/2000/svg"; let INK, DIM, GRID, AXIS, BACK, BAND;
/** On the page the colors follow light or dark. An exported picture is always the dark version, with fixed colors. */
const tone = out => [INK, DIM, GRID, AXIS, BACK, BAND] = out ? ["#EDF5F7", "#A6B8C5", "#17303a", "#48606b", "#03080B", "#0f2a33"] : ["var(--L-ink)", "var(--L-mute)", "var(--L-line)", "var(--L-line2)", "var(--L-bg)", "var(--L-2)"]; tone(false);
const el = (n, a = {}, t) => { const e = document.createElementNS(NS, n); for (const k in a) if (a[k] != null) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; return e; };
const h = (n, a = {}, ...c) => { const e = document.createElement(n); for (const k in a) k.startsWith("on") ? e.addEventListener(k.slice(2), a[k]) : a[k] != null && e.setAttribute(k, a[k]); e.append(...c); return e; };
export const fmt = (v, d) => v == null || !Number.isFinite(v) ? "no data" : v.toLocaleString("en-US", { maximumFractionDigits: d ?? (Math.abs(v) >= 100 ? 0 : Math.abs(v) >= 10 ? 1 : 2) }).replace("-", "−");
const wrap = (s, n) => { const o = [""]; for (const w of String(s).split(" ")) (o.at(-1) + " " + w).length > n && o.at(-1) ? o.push(w) : o[o.length - 1] += (o.at(-1) ? " " : "") + w; return o; };
const csvSafe = v => { v = v == null ? "" : String(v); if (/^[=+@\t\r]|^-(?![\d.])/.test(v)) v = "'" + v; return /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v; };

/* spec: {type, title, sub, unit, source, series:[{name, color, data:[[x,y]], dash}], x:{label, fmt}, y:{min,max,log}, notes:[{x,text}], bars:[{name,v,color}], points:[[x,y,label]]} */
export function table(s) {
  const X = s.xLabel || "Year";
  if (s.type === "bars") return { head: [s.catLabel || "Item", s.unit], rows: s.bars.map(b => [b.name, b.v]) };
  if (s.type === "dumbbell") return { head: [s.catLabel || "Item", ...s.names], rows: s.bars.map(b => [b.name, b.a, b.b]) };
  if (s.type === "scatter") return { head: [s.xLabel, s.yLabel, ...(s.points[0]?.[2] != null ? ["Label"] : [])], rows: s.points };
  const xs = [...new Set(s.series.flatMap(q => q.data.map(d => d[0])))].sort((a, b) => a - b), m = s.series.map(q => new Map(q.data));
  return { head: [X, ...s.series.map(q => q.name)], rows: xs.map(x => [s.xDates ? xText(s, x) : x, ...m.map(q => q.get(x) ?? null)]) };
}
export function xText(s, x) {
  if (s.xDates === "month") { const y = Math.floor(x + 1e-6), k = Math.min(11, Math.floor((x - y) * 12 + 1e-6)); return `${"Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ")[k]} ${y}`; }
  if (s.xDates === "hour") return new Date(x).toLocaleString("en-US", { timeZone: "America/New_York", month: "short", day: "numeric", hour: "numeric" });
  return String(x);
}
export function draw(s, W, H, exporting) {
  tone(exporting); const narrow = W < 520, fs = exporting ? 15 : 13, svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, xmlns: NS, "font-family": "Mona Sans, 'Helvetica Neue', Arial, sans-serif", "font-size": fs, role: "img", "aria-label": `${s.title}. ${s.sub || ""}` });
  let top = 14, bottom = 30;
  if (exporting) {
    svg.append(el("rect", { width: W, height: H, fill: BACK }));
    const t = wrap(s.title, Math.floor(W / 13)); t.forEach((l, i) => svg.append(el("text", { x: 28, y: 44 + i * 28, fill: INK, "font-size": 24, "font-weight": 600 }, l))); top = 52 + t.length * 28;
    const sb = wrap([s.sub, s.unit].filter(Boolean).join(" · "), Math.floor(W / 7.5)); sb.forEach((l, i) => svg.append(el("text", { x: 28, y: top + i * 20, fill: DIM }, l))); top += sb.length * 20 + 12;
    if (s.series?.length > 1 && s.type !== "stripes") { let x = 28, y = top; for (const [i, q] of s.series.entries()) { const w = q.name.length * 8 + 34; if (x + w > W - 20) { x = 28; y += 22; } svg.append(el("rect", { x, y: y - 9, width: 12, height: 12, rx: 2, fill: q.color || CAT[i % 8] }), el("text", { x: x + 18, y: y + 2, fill: INK }, q.name)); x += w; } top = y + 24; }
    const src = wrap(`Source: ${s.source}. StrataDynamo, a division of Sahil Labs.`, Math.floor(W / 7.2)); src.forEach((l, i) => svg.append(el("text", { x: 28, y: H - 16 - (src.length - 1 - i) * 18, fill: DIM, "font-size": 13 }, l))); bottom = 40 + src.length * 18;
  }
  const color = (q, i) => q.color || CAT[i % 8];
  if (s.type === "stripes") {
    const d = s.series[0].data, w = W / d.length, b = H - bottom; d.forEach(([, v], i) => svg.append(el("rect", { x: i * w, y: top, width: w + .6, height: b - top, fill: v == null ? "#222" : css(anomalyColor(v, 1.3)) })));
    for (const y of [d[0][0], 1900, 1950, 2000, d.at(-1)[0]]) { const i = d.findIndex(q => q[0] === y); if (i >= 0 && !(narrow && y === 1900)) svg.append(el("text", { x: Math.min(W - 18, Math.max(18, (i + .5) * w)), y: b + 20, fill: DIM, "text-anchor": "middle" }, y)); }
    return { svg, hit: x => { const i = Math.min(d.length - 1, Math.max(0, Math.floor(x / w))); return { px: (i + .5) * w, x: d[i][0], rows: [["", css(anomalyColor(d[i][1], 1.3)), d[i][1]]] }; }, top, bottom: b };
  }
  if (s.type === "bars" || s.type === "dumbbell") {
    const L = Math.min(W * .4, Math.max(...s.bars.map(b => b.name.length)) * 7.4 + 14), n = s.bars.length, bh = (H - top - bottom) / n, all = s.type === "bars" ? s.bars.map(b => b.v) : s.bars.flatMap(b => [b.a, b.b]);
    const x = scaleLinear([Math.min(0, ...all), Math.max(0, ...all)], [L + (all.some(v => v < 0) && s.type === "bars" ? 44 : 0), W - 58]).nice(5);
    for (const t of x.ticks(narrow ? 3 : 6)) svg.append(el("line", { x1: x(t), x2: x(t), y1: top, y2: H - bottom, stroke: GRID }), el("text", { x: x(t), y: H - bottom + 20, fill: DIM, "text-anchor": "middle" }, fmt(t)));
    s.bars.forEach((b, i) => {
      const y = top + i * bh, c = y + bh / 2; svg.append(el("text", { x: L - 10, y: c + 4, fill: INK, "text-anchor": "end" }, b.name));
      if (s.type === "bars") { const a = x(0), e = x(b.v), t = Math.min(22, bh - 4); svg.append(el("rect", { x: Math.min(a, e), y: c - t / 2, width: Math.max(1, Math.abs(e - a)), height: t, rx: 3, fill: b.color || CAT[0] }), el("text", { x: e + (b.v < 0 ? -6 : 6), y: c + 4, fill: INK, "text-anchor": b.v < 0 ? "end" : "start" }, fmt(b.v))); }
      else svg.append(el("line", { x1: x(b.a), x2: x(b.b), y1: c, y2: c, stroke: AXIS, "stroke-width": 3 }), el("circle", { cx: x(b.a), cy: c, r: 6, fill: CAT[0], stroke: BACK, "stroke-width": 2 }), el("rect", { x: x(b.b) - 5.5, y: c - 5.5, width: 11, height: 11, fill: CAT[1], stroke: BACK, "stroke-width": 2 }));
    });
    return { svg, hitY: y => { const i = Math.floor((y - top) / bh); const b = s.bars[i]; return b && { i, py: top + (i + .5) * bh, name: b.name, rows: s.type === "bars" ? [["", b.color || CAT[0], b.v]] : [[s.names[0], CAT[0], b.a], [s.names[1], CAT[1], b.b]] }; } };
  }
  const pts = s.type === "scatter" ? s.points : null; let stacked;
  if (s.type === "stack") { const t = table(s); const keys = s.series.map((_, i) => i + 1); stacked = stack().keys(keys).value((r, k) => r[k] ?? 0)(t.rows.map(r => [r[0], ...r.slice(1)])); }
  const xs = pts ? pts.map(p => p[0]) : s.series.flatMap(q => q.data.filter(d => d[1] != null).map(d => d[0])), ys = pts ? pts.map(p => p[1]) : stacked ? [0, ...stacked.at(-1).map(d => d[1])] : s.series.flatMap(q => q.data.map(d => d[1])).filter(v => v != null);
  let y0 = s.y?.min ?? Math.min(...ys), y1 = s.y?.max ?? Math.max(...ys); if (s.type === "columns" || s.zero) y0 = Math.min(0, y0);
  const yS = (s.y?.log ? scaleLog() : scaleLinear()).domain([y0, y1]).nice(s.y?.log ? undefined : 5), ticks = yS.ticks(5).filter((t, i, a) => !s.y?.log || a.length < 8 || /^[125]/.test(String(t).replace(/^0\.0*/, "")));
  const L = Math.max(34, ...ticks.map(t => fmt(t).length * 7.4 + 12)), rl = s.type === "line" && s.series.length > 1 && s.series.length <= 4 && !narrow && !exporting ? Math.max(...s.series.map(q => q.name.length)) * 7 + 16 : 16;
  const x = scaleLinear([Math.min(...xs), Math.max(...xs)], [L, W - rl]); if (pts) x.nice(5); yS.range([H - bottom - (s.xTitle || pts ? 18 : 0), top]); const b = yS.range()[0];
  for (const t of ticks) svg.append(el("line", { x1: L, x2: W - rl, y1: yS(t), y2: yS(t), stroke: t === 0 ? AXIS : GRID }), el("text", { x: L - 8, y: yS(t) + 4, fill: DIM, "text-anchor": "end" }, fmt(t)));
  const span = x.domain()[1] - x.domain()[0], xt = s.xDates === "hour" ? Array.from({ length: Math.floor(span / 864e5) + 1 }, (_, i) => Math.ceil((x.domain()[0] - 5 * 36e5) / 864e5) * 864e5 + 5 * 36e5 + i * 864e5).filter(t => t <= x.domain()[1]).filter((_, i) => !narrow || i % 2 === 0) : x.ticks(narrow ? 4 : 8).filter(t => pts || Number.isInteger(t));
  for (const t of xt) svg.append(el("text", { x: x(t), y: b + 20, fill: DIM, "text-anchor": "middle" }, s.xDates === "hour" ? new Date(t).toLocaleDateString("en-US", { timeZone: "America/New_York", month: "short", day: "numeric" }) : pts ? fmt(t) : t));
  if (pts) { svg.append(el("text", { x: (L + W - rl) / 2, y: b + 40, fill: DIM, "text-anchor": "middle" }, s.xLabel)); }
  for (const n of s.notes || []) svg.append(el("line", { x1: x(n.x), x2: x(n.x), y1: top, y2: b, stroke: AXIS, "stroke-dasharray": "3 4" }), el("text", { x: x(n.x) + 6, y: top + 10, fill: DIM }, n.text));
  if (s.band) svg.append(el("rect", { x: x(s.band[0]), y: top, width: x(s.band[1]) - x(s.band[0]), height: b - top, fill: BAND }), el("text", { x: (x(s.band[0]) + x(s.band[1])) / 2, y: top + 14, fill: DIM, "text-anchor": "middle" }, narrow ? "ref." : "reference period"));
  if (pts) pts.forEach(p => svg.append(el("circle", { cx: x(p[0]), cy: yS(p[1]), r: 4, fill: s.color || CAT[0], "fill-opacity": .75, stroke: BACK, "stroke-width": 1 })));
  else if (stacked) stacked.forEach((q, i) => svg.append(el("path", { d: area().x(d => x(d.data[0])).y0(d => yS(d[0])).y1(d => yS(d[1]))(q), fill: color(s.series[i], i), stroke: BACK, "stroke-width": 1.2 })));
  else if (s.type === "columns") { const q = s.series[0], w = Math.max(1, (W - rl - L) / (span + 1) - 1); q.data.forEach(([a, v]) => v != null && svg.append(el("rect", { x: x(a) - w / 2, width: w, y: Math.min(yS(0), yS(v)), height: Math.max(.5, Math.abs(yS(v) - yS(0))), fill: s.diverging ? css(anomalyColor(v, 1.6)) : color(q, 0) }))); }
  else {
    const ends = []; s.series.forEach((q, i) => { const g = line().defined(d => d[1] != null).x(d => x(d[0])).y(d => yS(d[1])); if (s.type === "area") svg.append(el("path", { d: area().defined(d => d[1] != null).x(d => x(d[0])).y0(b).y1(d => yS(d[1]))(q.data), fill: color(q, i), "fill-opacity": .16 })); svg.append(el("path", { d: g(q.data), fill: "none", stroke: color(q, i), "stroke-width": q.width || 2, "stroke-dasharray": q.dash, "stroke-linejoin": "round" })); const e = q.data.findLast(d => d[1] != null); if (e) ends.push({ y: yS(e[1]) + 4, x: x(e[0]) + 8, n: q.name }); });
    if (rl > 16) { ends.sort((a, c) => a.y - c.y); for (let k = 1; k < ends.length; k++) ends[k].y = Math.max(ends[k].y, ends[k - 1].y + 15); const over = ends.at(-1)?.y - b; if (over > 0) ends.forEach(e => e.y -= over); ends.forEach(e => svg.append(el("text", { x: W - rl + 8, y: e.y, fill: INK }, e.n))); }
  }
  if (pts) return { svg, hitXY: (px, py) => { let m = 1e9, k; pts.forEach(p => { const d = (x(p[0]) - px) ** 2 + (yS(p[1]) - py) ** 2; if (d < m) { m = d; k = p; } }); return m < 900 && { px: x(k[0]), py: yS(k[1]), name: k[2], rows: [[s.xLabel, null, k[0]], [s.yLabel, null, k[1]]] }; } };
  const X = [...new Set(xs)].sort((a, c) => a - c), M = s.series.map(q => new Map(q.data));
  return { svg, X, hit: (px, xi) => { const v = xi ?? x.invert(px); let lo = 0, hi = X.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; X[m] < v ? lo = m : hi = m; } const k = Math.abs(X[lo] - v) < Math.abs(X[hi] - v) ? X[lo] : X[hi]; return { px: x(k), x: k, rows: s.series.map((q, i) => [q.name, color(q, i), M[i].get(k)]) }; }, top, bottom: b };
}
const save = (blob, name) => { const a = h("a", { href: URL.createObjectURL(blob), download: name }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4e3); };
export const slug = t => t.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60);
export async function exportChart(s, kind) {
  const n = "stratadynamo-" + slug(s.title);
  if (kind === "csv") { const t = table(s); return save(new Blob([`# ${s.title}\n# Unit: ${s.unit}\n# Source: ${s.source}\n` + [t.head, ...t.rows].map(r => r.map(csvSafe).join()).join("\n") + "\n"], { type: "text/csv" }), n + ".csv"); }
  if (kind === "json") return save(new Blob([JSON.stringify(s, null, 1)], { type: "application/json" }), n + ".json");
  const { svg } = draw(s, 1200, s.type === "bars" || s.type === "dumbbell" ? Math.max(675, s.bars.length * 30 + 220) : 675, true), x = new XMLSerializer().serializeToString(svg); tone(false);
  if (kind === "svg") return save(new Blob([x], { type: "image/svg+xml" }), n + ".svg");
  const im = new Image(); await new Promise((r, j) => { im.onload = r; im.onerror = j; im.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(x); });
  const c = h("canvas", { width: svg.getAttribute("width") * 2, height: svg.getAttribute("height") * 2 }); c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); c.toBlob(b => save(b, n + ".png"));
}
export function mount(fig, s) {
  fig.replaceChildren(); fig.classList.add("chart"); const cap = h("figcaption", {}, h("h3", {}, s.title), h("p", {}, [s.sub, s.unit && `Unit: ${s.unit}`].filter(Boolean).join(" ")));
  const box = h("div", { class: "plot", tabindex: "0", role: "group", "aria-label": `${s.title}. Use left and right arrow keys to read values.` }), tip = h("div", { class: "tip", "aria-live": "polite", hidden: "" });
  fig.append(cap); if (s.series?.length > 1 && s.type !== "stripes") fig.append(h("ul", { class: "legend" }, ...s.series.map((q, i) => h("li", {}, h("i", { style: `background:${q.color || CAT[i % 8]}` }), q.name)))); if (s.type === "dumbbell") fig.append(h("ul", { class: "legend" }, ...s.names.map((q, i) => h("li", {}, h("i", { style: `background:${CAT[i]};border-radius:${i ? 0 : 9}px` }), q))));
  fig.append(box); const src = h("p", { class: "src" }, `Source: ${s.source}`), act = h("div", { class: "acts" }); for (const k of ["png", "svg", "csv", "json"]) act.append(h("button", { type: "button", onclick: () => exportChart(s, k), "aria-label": `Download ${s.title} as ${k.toUpperCase()}` }, k.toUpperCase()));
  const det = h("details", {}, h("summary", {}, "Data table")); det.addEventListener("toggle", () => { if (!det.open || det.children[1]) return; const t = table(s), rows = t.rows.slice(-400); det.append(h("div", { class: "scroll", tabindex: "0", role: "region", "aria-label": "Data table" }, h("table", {}, h("thead", {}, h("tr", {}, ...t.head.map(c => h("th", { scope: "col" }, c)))), h("tbody", {}, ...rows.map(r => h("tr", {}, ...r.map((c, i) => h("td", {}, typeof c === "number" && (i || s.type === "scatter") ? fmt(c, 3) : c ?? "no data")))))), t.rows.length > 400 ? h("p", {}, "Latest 400 rows. The CSV has all of them.") : "")); });
  fig.append(src, h("div", { class: "foot" }, act, det)); let D, cur, mk;
  const show = r => { if (!r) { tip.hidden = true; mk?.remove(); return; } tip.replaceChildren(h("b", {}, r.name ?? xText(s, r.x)), ...r.rows.map(([n, c, v]) => h("span", {}, c ? h("i", { style: `background:${c}` }) : "", `${n ? n + " " : ""}${fmt(v)}`))); tip.hidden = false; mk?.remove(); if (r.px != null && D.hit) { mk = el("line", { x1: r.px, x2: r.px, y1: D.top, y2: D.bottom, stroke: INK, "stroke-opacity": .6 }); D.svg.append(mk); } else if (r.px != null) { mk = el("circle", { cx: r.px, cy: r.py, r: 8, fill: "none", stroke: INK, "stroke-width": 2 }); D.svg.append(mk); } const w = box.clientWidth, tw = tip.offsetWidth, px = r.px ?? w / 2; tip.style.left = Math.max(0, Math.min(w - tw, px + (px > w / 2 ? -tw - 12 : 12))) + "px"; tip.style.top = (r.py != null ? Math.max(0, r.py - tip.offsetHeight - 12) : 6) + "px"; };
  const paint = () => { const w = Math.round(box.clientWidth); if (!w) return; const n = s.bars?.length; D = draw(s, w, n ? n * 32 + 44 : s.height || Math.max(260, Math.min(460, w * .5))); box.replaceChildren(D.svg, tip); tip.hidden = true; };
  box.addEventListener("pointermove", e => { const r = box.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; cur = D.hit ? D.hit(x) : D.hitY ? D.hitY(y) : D.hitXY(x, y); show(cur); }); box.addEventListener("pointerleave", () => show()); box.addEventListener("blur", () => show());
  box.addEventListener("keydown", e => { const d = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 1, ArrowUp: -1 }[e.key]; if (!d) return; e.preventDefault(); if (D.X) { const i = cur ? D.X.indexOf(cur.x) + d : D.X.length - 1; cur = D.hit(0, D.X[Math.max(0, Math.min(D.X.length - 1, i))]); } else if (D.hitY) { const i = Math.max(0, Math.min(s.bars.length - 1, (cur?.i ?? -1) + d)); cur = D.hitY(14 + (i + .5) * ((box.firstChild.getAttribute("height") - 44) / s.bars.length)); } else if (D.hit && s.type === "stripes") { const n = s.series[0].data, w = box.clientWidth / n.length, i = cur ? n.findIndex(q => q[0] === cur.x) + d : n.length - 1; cur = D.hit((Math.max(0, Math.min(n.length - 1, i)) + .5) * w); } show(cur); });
  let W0; new ResizeObserver(() => { if (box.clientWidth !== W0) { W0 = box.clientWidth; paint(); } }).observe(box);
}
export function mountAll(root = document) { root.querySelectorAll("figure[data-chart]").forEach(f => { const s = JSON.parse(f.querySelector("script").textContent); const io = new IntersectionObserver(e => { if (e[0].isIntersecting) { io.disconnect(); mount(f, s); } }, { rootMargin: "500px" }); io.observe(f); }); }
