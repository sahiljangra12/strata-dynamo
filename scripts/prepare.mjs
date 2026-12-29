// Small static lookups: country outlines (Natural Earth via world-atlas, public domain) and ISO codes.
import fs from "node:fs"; import iso from "i18n-iso-countries"; import { createRequire } from "node:module"; const q = createRequire(import.meta.url);
const t = JSON.parse(fs.readFileSync(q.resolve("world-atlas/countries-50m.json"))); delete t.objects.land; fs.writeFileSync("public/data/world.json", JSON.stringify(t));
const C = {}; const own = JSON.parse(fs.readFileSync("public/data/carbon.json")).countries, en = JSON.parse(fs.readFileSync("public/data/energy.json")).countries;
for (const g of t.objects.countries.geometries) { const a = iso.numericToAlpha3(g.id); if (a) C[g.id] = [a, own[a]?.n || en[a]?.n || g.properties.name]; }
fs.writeFileSync("public/data/countries.json", JSON.stringify(C)); console.log(Object.keys(C).length, "countries");
