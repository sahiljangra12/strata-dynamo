import { S1, S2, S3 } from "./data.mjs";
export const STUDIES = [
 { id: "sd-001", key: "SD-001", title: "Averaging every map pixel equally exaggerates global warming", topic: "Climate", q: "What goes wrong if you average a global temperature map without weighting by area, and how much does the reference period change the headline number?", refs: ["lenssen"], short: `An unweighted average gives ${S1.last_values.unweighted.toFixed(2)} °C for ${S1.last}. NASA's figure is ${S1.last_values.published.toFixed(2)} °C.` },
 { id: "sd-002", key: "SD-002", title: "The poverty and heat link in Baltimore depends on how you draw the neighborhoods", topic: "Cities", q: "How sensitive are neighborhood heat estimates to population weighting and to the lines used to group people?", refs: ["voogt", "huang", "robinson"], short: `Same city, same data: across ${S2.draws.toLocaleString("en-US")} random zonings the correlation runs from ${S2.rho_pov.zones[0].toFixed(2)} to ${S2.rho_pov.zones[2].toFixed(2)}.` },
 { id: "sd-003", key: "SD-003", title: "Counting imports reshuffles the emissions table", topic: "Carbon", q: "How do territorial and consumption-based measures change international comparisons of CO₂ per person?", refs: ["peters", "gcb"], short: `${S3.importers} of ${S3.n} countries use more CO₂ than they make.` },
];
export const STORIES = [
 { id: "ground-and-air", title: "The ground is not the air", cat: "Cities Under Heat", blurb: "Why a satellite can report 45 °C on a day the forecast says 32." },
 { id: "reference-periods", title: "Warmer than what?", cat: "The Atmosphere", blurb: "Slide the reference period and watch every number move while the trend stays put." },
 { id: "greenness-from-space", title: "Measuring green from space", cat: "Understanding Satellite Data", blurb: "Two colors of light and one small formula." },
 { id: "capacity-and-generation", title: "A big plant is not always a busy plant", cat: "The Energy Transition", blurb: "Why 100 MW of solar and 100 MW of nuclear make very different amounts of electricity." },
 { id: "lines-on-a-map", title: "Lines on a map change the answer", cat: "Environmental Inequality", blurb: "One city, one thousand ways to group its neighborhoods." },
];
