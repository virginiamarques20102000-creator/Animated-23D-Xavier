// fotos de conferência de planos: node fotos.mjs pasta i1,i2,... (índice do plano; foto no meio dele)  ou  t:12.3,t:44
import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const [pasta, lista] = process.argv.slice(2); fs.mkdirSync(pasta, { recursive: true }); const raiz = path.resolve("cena");
const T = { ".js": "text/javascript", ".html": "text/html", ".jpg": "image/jpeg", ".png": "image/png", ".gltf": "model/gltf+json", ".glb": "model/gltf-binary", ".fbx": "application/octet-stream" };
const srv = http.createServer((q, r) => { let d; const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); try { d = fs.readFileSync(f); } catch { r.writeHead(404); r.end(); return; } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "application/octet-stream" }); r.end(d); }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
p.on("pageerror", (e) => console.error("ERRO", String(e).slice(0, 300))); p.on("console", (m) => { if (m.type() === "error") console.error("console", m.text().slice(0, 200)); });
await p.goto(`http://127.0.0.1:${srv.address().port}/video.html`); await p.waitForFunction(() => window.__hf && window.__hf.buildReady, null, { timeout: 120000 }); await p.evaluate(() => window.__hf.buildReady.cena);
const MEIOS = await p.evaluate(() => window.MEIOS), INFO = await p.evaluate(() => window.INFO);
const itens = lista.split(",").flatMap((it) => { if (!it.startsWith("s:")) return [it]; const i = +it.slice(2), a = INFO[i].t0, b = INFO[i + 1]?.t0 ?? a + 3; return Array.from({ length: 8 }, (_, k) => "t:" + (a + 0.05 + ((b - a - 0.1) * k) / 7).toFixed(2)); });
for (const it of itens) { const t = it.startsWith("t:") ? +it.slice(2) : MEIOS[+it]; await p.evaluate(async (t) => await window.__seek(t), t); await p.screenshot({ path: `${pasta}/${it.replace(":", "")}.jpg`, type: "jpeg", quality: 80 }); }
console.log("ok", itens.length); await b.close(); srv.close();
