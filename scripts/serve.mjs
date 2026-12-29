// Serves dist under /strata-dynamo/ the way GitHub Pages does, including the 404 page.
import http from "node:http"; import fs from "node:fs"; import path from "node:path";
const T={html:"text/html; charset=utf-8",js:"text/javascript",css:"text/css",json:"application/json",geojson:"application/geo+json",svg:"image/svg+xml",webp:"image/webp",png:"image/png",jpg:"image/jpeg",woff2:"font/woff2",csv:"text/csv",xml:"application/xml",txt:"text/plain"};
const D=path.resolve("dist"),B="/strata-dynamo";
http.createServer((q,s)=>{let u=decodeURIComponent(new URL(q.url,"http://x").pathname);if(!u.startsWith(B)){s.writeHead(302,{location:B+"/"});return s.end()}let f=path.join(D,u.slice(B.length));if(!f.startsWith(D)){s.writeHead(403);return s.end()}
 if(fs.existsSync(f)&&fs.statSync(f).isDirectory()){if(!u.endsWith("/")){s.writeHead(301,{location:u+"/"});return s.end()}f=path.join(f,"index.html")}
 let c=200;if(!fs.existsSync(f)){f=path.join(D,"404.html");c=404}s.writeHead(c,{"content-type":T[path.extname(f).slice(1)]||"application/octet-stream"});fs.createReadStream(f).pipe(s)}).listen(process.env.PORT||4321,()=>console.log("http://localhost:"+(process.env.PORT||4321)+B+"/"));
