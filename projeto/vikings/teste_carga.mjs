import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url === "/" ? "video.html" : q.url.split("?")[0])); const buf = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : f.endsWith(".html") ? "text/html" : "application/octet-stream" }); r.end(buf); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch(); const p = await b.newPage(); p.on("pageerror", (e) => console.log("ERRO", String(e))); p.on("console", (m) => { if (m.type() === "error") console.log("console", m.text()); });
await p.goto(`http://127.0.0.1:${srv.address().port}/video.html`); await p.waitForFunction(() => window.MEIOS, null, { timeout: 30000 }).catch(() => {});
console.log(await p.evaluate(() => window.MEIOS ? window.MEIOS.length + " planos, " + window.PLACAS.filter((x) => x.set).length + " cenários 3D" : "sem MEIOS")); await b.close(); srv.close();
