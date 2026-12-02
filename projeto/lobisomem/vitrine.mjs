import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); const d = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : f.endsWith(".html") ? "text/html" : "application/octet-stream" }); r.end(d); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }); const p = await b.newPage({ viewport: { width: 1600, height: 900 } }); p.on("pageerror", (e) => console.error("ERRO", String(e).slice(0, 300)));
await p.goto(`http://127.0.0.1:${srv.address().port}/vitrine.html`); await p.waitForFunction(() => window.__ok);
const [out, cols, ...lista] = process.argv.slice(2); await p.evaluate(() => { window.CLONA = true; }); const r = await p.evaluate(([l, c]) => window.vitrine(l, c), [lista, +cols]);
fs.writeFileSync(out, Buffer.from(r.img.split(",")[1], "base64")); console.log(r.info.join("\n")); await b.close(); srv.close();
