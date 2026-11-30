import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : "text/html" }); r.end(fs.readFileSync(f)); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }); const p = await b.newPage();
p.on("pageerror", (e) => console.error("ERRO", String(e).slice(0, 400))); p.on("console", (m) => { if (m.type() === "error") console.error("console", m.text().slice(0, 300)); });
await p.goto(`http://127.0.0.1:${srv.address().port}/placas.html`); await p.waitForTimeout(4000);
console.log(await p.evaluate(() => window.PLACAS ? "placas " + window.PLACAS.length : "sem PLACAS"));
await b.close(); srv.close();
