import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); const buf = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : f.endsWith(".html") ? "text/html" : "application/octet-stream" }); r.end(buf); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch(); const p = await b.newPage(); p.on("pageerror", (e) => console.log("ERRO", String(e)));
await p.goto(`http://127.0.0.1:${srv.address().port}/${process.argv[2]}`); await p.waitForFunction(() => window.SONDA, null, { timeout: 120000 });
fs.writeFileSync(process.argv[3], JSON.stringify(await p.evaluate(() => window.SONDA), null, 1)); await b.close(); srv.close();
