// Builds every logo file from one geometry. Construction: a disc of radius 46 in a 100-unit square, cut by
// three field-line curves 6 units wide, then tilted 23.4° (Earth's axial tilt). The cuts leave four strata.
import fs from "node:fs";
const O="public/branding/"; fs.mkdirSync(O,{recursive:true});
const cut=[29,50,71].map(y=>`M-10 ${y+7}C22 ${y+7} 26 ${y-9} 50 ${y-3}S78 ${y+3} 110 ${y-9}`).join("");
export const symbol=(fill,id="m",hot=fill)=>`<g transform="rotate(-23.4 50 50)"><mask id="${id}"><rect x="-10" y="-10" width="120" height="120" fill="#fff"/><path d="${cut}" fill="none" stroke="#000" stroke-width="6"/></mask><g mask="url(#${id})"><circle cx="50" cy="50" r="46" fill="${fill}"/>${hot!==fill?`<clipPath id="${id}c"><circle cx="50" cy="50" r="46"/></clipPath><path clip-path="url(#${id}c)" d="M-10 36C22 36 26 20 50 26S78 32 110 20V41C78 53 74 53 50 47S22 57 -10 57Z" fill="${hot}"/>`:""}</g></g>`;
const svg=(w,h,b)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="StrataDynamo">${b}</svg>`;
// Wordmark letters are drawn as strokes, so no font is needed.
const G={S:"M38 6C34 1 28 0 20 0C8 0 2 5 2 13C2 21 8 24 20 27C33 30 39 33 39 42C39 50 32 55 20 55C10 55 4 53 0 47",T:"M0 0H40M20 0V55",R:"M2 55V0H22C34 0 39 6 39 15C39 25 33 30 22 30H2M22 30L40 55",A:"M0 55L21 0L42 55M8 37H34",D:"M2 0V55H18C33 55 41 45 41 27C41 10 33 0 18 0Z",Y:"M0 0L20 28L40 0M20 28V55",N:"M2 55V0L38 55V0",M:"M2 55V0L24 34L46 0V55",O:"M23 0C8 0 1 11 1 27C1 44 8 55 23 55C38 55 45 44 45 27C45 11 38 0 23 0Z"};
const Wd={S:40,T:40,R:41,A:42,D:42,Y:40,N:40,M:48,O:46};
export function word(color,x0=0,y0=0,s=1){let x=0,o="";for(const c of "STRATADYNAMO"){o+=`<path transform="translate(${x} 0)" d="${G[c]}"/>`;x+=Wd[c]+17}return{w:(x-17)*s,g:`<g transform="translate(${x0} ${y0}) scale(${s})" fill="none" stroke="${color}" stroke-width="7.5" stroke-linejoin="bevel">${o}</g>`}}
const W="#EDF5F7",K="#0C2023",E="#00C896",EL="#007B62";
const lock=(c,h)=>{const w=word(c,128,23,1);return svg(Math.ceil(128+w.w+6),100,symbol(c,"m",h)+w.g)};
fs.writeFileSync(O+"symbol-dark.svg",svg(100,100,symbol(W,"m",E)));fs.writeFileSync(O+"symbol-light.svg",svg(100,100,symbol(K,"m",EL)));
fs.writeFileSync(O+"symbol-mono-white.svg",svg(100,100,symbol("#fff")));fs.writeFileSync(O+"symbol-mono-black.svg",svg(100,100,symbol("#000")));
fs.writeFileSync(O+"logo-dark.svg",lock(W,E));fs.writeFileSync(O+"logo-light.svg",lock(K,EL));fs.writeFileSync(O+"logo-mono-white.svg",lock("#fff","#fff"));fs.writeFileSync(O+"logo-mono-black.svg",lock("#000","#000"));
const w=word("currentColor",4,5);fs.writeFileSync(O+"wordmark.svg",svg(Math.ceil(w.w+8),65,w.g));
fs.writeFileSync("public/favicon.svg",svg(100,100,`<rect width="100" height="100" rx="22" fill="#03080B"/><g transform="translate(13 13) scale(.74)">${symbol(W,"m",E)}</g>`));
