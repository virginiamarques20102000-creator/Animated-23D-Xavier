// Fotografa cenários soltos para conferir: node teste_sets.mjs pasta "id,z,d,y" ...
import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path"; import { execSync } from "child_process";
execSync("../node_modules/.bin/esbuild src/teste/sets.ts --bundle --format=esm --outfile=cena/teste.js --log-level=warning");
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); const buf = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : f.endsWith(".html") ? "text/html" : "application/octet-stream" }); r.end(buf); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }); const p = await b.newPage({ viewport: { width: 400, height: 300 } }); p.on("pageerror", (e) => console.log("ERRO", String(e))); p.on("console", (m) => { if (m.type() === "error") console.log("log", m.text()); });
await p.goto(`http://127.0.0.1:${srv.address().port}/teste.html`); await p.waitForFunction(() => window.foto);
const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
for (const a of process.argv.slice(3)) { const [id, z, d, y] = a.split(","); const t0 = Date.now(); try { const u = await p.evaluate(([id, z, d, y]) => window.foto(id, +z, +d, +y), [id, z, d, y]); fs.writeFileSync(`${out}/${id.replace(/[@.]/g, "_")}.jpg`, Buffer.from(u.split(",")[1], "base64")); console.log(id, ((Date.now() - t0) / 1000).toFixed(1) + "s"); } catch (e) { console.log("FALHOU", id, String(e).slice(0, 300)); } }
await b.close(); srv.close();
