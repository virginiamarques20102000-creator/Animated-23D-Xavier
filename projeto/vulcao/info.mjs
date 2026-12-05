import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); const buf = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : "text/html" }); r.end(buf); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }); const p = await b.newPage();
await p.goto(`http://127.0.0.1:${srv.address().port}/placas.html`); await p.waitForFunction(() => window.PLACAS, null, { timeout: 60000 });
await p.goto(`http://127.0.0.1:${srv.address().port}/video.html`); await p.waitForFunction(() => window.INFO, null, { timeout: 60000 });
const info = await p.evaluate(() => window.INFO); fs.writeFileSync("som/info.json", JSON.stringify(info)); console.log(info.map((x, i) => `${i}:${x.set ?? "mapa"}@${x.t0}`).join("  "));
await b.close(); srv.close();
