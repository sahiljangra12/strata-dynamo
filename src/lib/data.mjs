import fs from "node:fs"; import path from "node:path";
const D = path.resolve("public/data"); export const J = f => JSON.parse(fs.readFileSync(path.join(D, f), "utf8"));
export const B = "/strata-dynamo/";
export const manifest = J("manifest.json"), temp = J("temperature.json"), grid = J("grid.json"), co2 = J("co2.json"), ch4 = J("ch4.json"), n2o = J("n2o.json"), carbon = J("carbon.json"), carbonW = J("carbon_world.json"), energy = J("energy.json"), air = J("air.json"), balt = J("baltimore.geojson");
export const S1 = J("research/SD-001.json"), S2 = J("research/SD-002.json"), S3 = J("research/SD-003.json"), S4 = J("research/SD-004.json");
export const NAV = [["Earth", "earth/"], ["Climate", "climate/"], ["Satellites", "satellites/"], ["Cities", "cities/"], ["Environment", "environment/"], ["Energy", "energy/"], ["Research", "research/"], ["Data", "datasets/"]];
export const MORE = [["Search", "search/"], ["Compare countries", "compare/"], ["Map Studio", "map-studio/"], ["Chart Studio", "chart-studio/"], ["Field Notes", "stories/"], ["Methods", "methods/"], ["Sources", "sources/"], ["Calendar", "calendar/"], ["Updates", "updates/"], ["Corrections", "corrections/"], ["About", "about/"]];
const MO = "January February March April May June July August September October November December".split(" ");
export const monthName = s => { const [y, m] = s.split("-"); return `${MO[m - 1]} ${y}`; };
export const isoDay = s => { const d = new Date(s); return `${d.getUTCDate()} ${MO[d.getUTCMonth()]} ${d.getUTCFullYear()}`; };
export const f = (v, d = 2) => v == null ? "no data" : (+v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }).replace("-", "−");
export const sg = (v, d = 2) => (v > 0 ? "+" : "") + f(v, d);
export const monthly = a => a.map(([y, m, v]) => [+(y + (m - .5) / 12).toFixed(4), v]);
export const at = (o, k, y, s) => o?.[k]?.[y - s] ?? null;
export const lastOf = (o, k, s) => { const a = o?.[k]; if (!a) return null; for (let i = a.length - 1; i >= 0; i--) if (a[i] != null) return [s + i, a[i]]; return null; };
export const series = (o, k, s, from = 0) => (o?.[k] || []).map((v, i) => [s + i, v]).filter(d => d[0] >= from);
export const SRC = { gis: "NASA GISS, GISTEMP v4", gml: "NOAA Global Monitoring Laboratory", gcb: "Global Carbon Budget via Our World in Data", ember: "Ember and Energy Institute via Our World in Data", heat: "Landsat 8/9, ESA WorldCover and census data, from the Baltimore Heat Atlas", air: "U.S. EPA AirNow hourly data, preliminary, via Baltimore Air" };
// grid access at build time
export const gridBytes = () => { const b = fs.readFileSync(path.join(D, "grid.bin")); return new Int8Array(b.buffer, b.byteOffset, b.length); };
