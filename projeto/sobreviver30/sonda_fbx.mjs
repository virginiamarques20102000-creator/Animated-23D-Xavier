import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); const d = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : "text/html" }); r.end(d); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }); const p = await b.newPage(); p.on("pageerror", (e) => console.error("ERRO", String(e).slice(0, 400)));
await p.goto(`http://127.0.0.1:${srv.address().port}/sonda.html`); await p.waitForFunction(() => window.R, null, { timeout: 60000 }); console.log(JSON.stringify(await p.evaluate(() => window.R), null, 0)); await b.close(); srv.close();
