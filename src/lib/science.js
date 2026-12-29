// Small, tested scientific helpers shared by the build and the browser.
export const R_KM = 6371.0088; // IUGG mean Earth radius
const rad = Math.PI / 180;
export const cToF = c => c * 9 / 5 + 32;
export const cToK = c => c + 273.15;
export const kToC = k => k - 273.15;
export const diffCToF = d => d * 9 / 5; // a temperature difference has no 32° offset
/** NDVI from surface reflectance. Returns null for missing, negative or zero-sum input instead of a made-up number. */
export function ndvi(red, nir) {
  if (![red, nir].every(Number.isFinite) || red < 0 || nir < 0) return null;
  const s = nir + red; return s === 0 ? null : (nir - red) / s;
}
export function distanceKm([a, b], [c, d]) {
  const x = Math.sin((d - b) * rad / 2) ** 2 + Math.cos(b * rad) * Math.cos(d * rad) * Math.sin((c - a) * rad / 2) ** 2;
  return 2 * R_KM * Math.asin(Math.min(1, Math.sqrt(x)));
}
/** Area of a simple lon/lat ring on the authalic sphere, km². Crossing 180° is handled; rings that contain a pole return null. */
export function ringAreaKm2(ring) {
  const p = ring.slice(); const [f, l] = [p[0], p[p.length - 1]]; if (f[0] === l[0] && f[1] === l[1]) p.pop();
  if (p.length < 3) return 0;
  let s = 0, turn = 0;
  for (let i = 0; i < p.length; i++) {
    const [x1, y1] = p[i], [x2, y2] = p[(i + 1) % p.length]; let d = x2 - x1; d = ((d + 540) % 360) - 180; turn += d;
    const a = Math.tan(y1 * rad / 2), b = Math.tan(y2 * rad / 2);
    s += 2 * Math.atan2(Math.tan(d * rad / 2) * (a + b), 1 + a * b); // spherical excess under each great-circle edge
  }
  if (Math.abs(turn) > 180) return null;
  return Math.abs(s) * R_KM * R_KM;
}
export const wrapLon = x => ((x + 540) % 360 + 360) % 360 - 180;
/** Point where the Sun is overhead (low-precision solar position, good to about 0.01° in latitude and a few hundredths in longitude). */
export function subsolar(date = new Date()) {
  const n = date / 864e5 - 10957.5, g = (357.528 + 0.9856003 * n) * rad, q = 280.460 + 0.9856474 * n;
  const L = (q + 1.915 * Math.sin(g) + 0.020 * Math.sin(2 * g)) * rad, e = (23.439 - 4e-7 * n) * rad;
  const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)) / rad, dec = Math.asin(Math.sin(e) * Math.sin(L)) / rad;
  const gmst = 280.46061837 + 360.98564736629 * n; return { lat: dec, lon: wrapLon(ra - gmst) };
}
/** Read the temperature grid: 2° cells, north to south, 180°W to 180°E. */
export function cell(lat, lon) { return { r: Math.min(89, Math.max(0, Math.floor((90 - lat) / 2))), c: Math.floor((wrapLon(lon) + 180) / 2) % 180 }; }
export function gridValue(a, slice, lat, lon) { const { r, c } = cell(lat, lon), v = a[slice * 16200 + r * 180 + c]; return v === -128 || v === undefined ? null : v / 10; }
export function gridSeries(a, slices, lat, lon) { return Array.from({ length: slices }, (_, i) => gridValue(a, i, lat, lon)); }
export const mean = v => { const x = v.filter(Number.isFinite); return x.length ? x.reduce((s, y) => s + y, 0) / x.length : null; };

// Color. Diverging blue–grey–red for anomalies, one-hue ramps for amounts.
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
export const RAMPS = {
  anomaly: ["#7cc4ff", "#3f93dc", "#235a94", "#1b3a55", "#2c3338", "#5a342b", "#a84a2c", "#e66d35", "#ffb45e"],
  heat: ["#1b2a3a", "#4a3044", "#8b3a3f", "#cc5533", "#f28a3c", "#ffcf70"],
  green: ["#12261f", "#12503d", "#0d7f5e", "#12b183", "#7ce3bd"],
  blue: ["#0e2234", "#154a78", "#2276bd", "#4da3ea", "#a9d6ff"],
  violet: ["#1d1d38", "#3c3579", "#6557bb", "#9887ef", "#cfc6ff"],
};
const cache = {};
export function ramp(name, t) {
  const c = cache[name] ||= RAMPS[name].map(hex); t = Math.min(1, Math.max(0, t)) * (c.length - 1); const i = Math.min(c.length - 2, Math.floor(t)), f = t - i;
  return c[i].map((v, k) => Math.round(v + (c[i + 1][k] - v) * f));
}
export const css = a => `rgb(${a.join()})`;
export const anomalyColor = (v, m = 4) => ramp("anomaly", (v + m) / (2 * m));
export const CAT = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"];
export const ENERGY = [["coal", "Coal", "#9887ef"], ["gas", "Gas", "#eb6263"], ["oil", "Oil", "#338ced"], ["nuclear", "Nuclear", "#e76624"], ["hydro", "Hydro", "#00a888"], ["wind", "Wind", "#d28e05"], ["solar", "Solar", "#e24d8b"], ["other", "Other renewables", "#0aac23"]];
