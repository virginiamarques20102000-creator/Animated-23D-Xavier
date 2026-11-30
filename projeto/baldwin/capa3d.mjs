// gera a capa realista: node capa3d.mjs saida.jpg [variante]
import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const T = { ".js": "text/javascript", ".html": "text/html" };
const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); const buf = fs.readFileSync(f); r.writeHead(200, { "Content-Type": T[path.extname(f)] || "application/octet-stream" }); r.end(buf); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }); const p = await b.newPage({ viewport: { width: 800, height: 450 } });
p.on("pageerror", (e) => console.log("ERRO", String(e))); p.on("console", (m) => { if (m.type() === "error") console.log("console", m.text()); });
await p.goto(`http://127.0.0.1:${srv.address().port}/capa3d.html?v=${process.argv[3] ?? 0}`); await p.waitForFunction(() => window.capa);
await p.evaluate(() => window.capa(), null, { timeout: 0 }); const d = await p.evaluate(() => window.RESULT);
fs.writeFileSync(process.argv[2], Buffer.from(d.split(",")[1], "base64")); console.log("ok", process.argv[2]); await b.close(); srv.close();
