import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); const buf = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : f.endsWith(".html") ? "text/html" : "application/octet-stream" }); r.end(buf); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on("pageerror", (e) => console.log("ERRO", String(e))); p.on("console", (m) => console.log("log", m.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/${process.argv[2]}`); await p.waitForFunction(() => window.foto);
for (const t of process.argv.slice(4)) { await p.evaluate((t) => window.foto(+t), t); await p.screenshot({ path: `${process.argv[3]}_${t}.png` }); }
await b.close(); srv.close();
