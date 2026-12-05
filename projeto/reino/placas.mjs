// Passo 1: fotografa as placas 3D dos planos [de, ate) e salva em cena/placas/NNN_b.jpg e NNN_f.png
import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const [de, ate] = [+process.argv[2] || 0, +process.argv[3] || 999]; const raiz = path.resolve("cena"); fs.mkdirSync("cena/placas", { recursive: true });
const T = { ".js": "text/javascript", ".html": "text/html" };
const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); const buf = fs.readFileSync(f); r.writeHead(200, { "Content-Type": T[path.extname(f)] || "application/octet-stream" }); r.end(buf); } catch { console.error("404", q.url); r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }); const p = await b.newPage({ viewport: { width: 400, height: 300 } });
p.on("pageerror", (e) => console.error("ERRO", String(e))); p.on("console", (m) => { if (m.type() === "error") console.error("console", m.text()); });
await p.goto(`http://127.0.0.1:${srv.address().port}/placas.html`); await p.waitForFunction(() => window.PLACAS, null, { timeout: 60000 });
const n = await p.evaluate(() => window.PLACAS.length);
const LISTA = process.env.LISTA ? process.env.LISTA.split(",").map(Number) : null;
for (let i = de; i < Math.min(ate, n); i++) { if (LISTA && !LISTA.includes(i)) continue;
  const nome = String(i).padStart(3, "0"); if (!process.env.FORCAR && fs.existsSync(`cena/placas/${nome}_f.png`)) continue;
  const t0 = Date.now(); const r = await p.evaluate(async (i) => await window.placa(i), i, { timeout: 0 });
  if (!r) { console.log(i, "sem placa"); continue; }
  fs.writeFileSync(`cena/placas/${nome}_b.jpg`, Buffer.from(r.fundo.split(",")[1], "base64")); fs.writeFileSync(`cena/placas/${nome}_f.png`, Buffer.from(r.frente.split(",")[1], "base64"));
  if (r.mascara) fs.writeFileSync(`cena/placas/${nome}_l.jpg`, Buffer.from(r.mascara.split(",")[1], "base64")); else fs.rmSync(`cena/placas/${nome}_l.jpg`, { force: true });
  console.log(i, "ok", ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
await b.close(); srv.close(); console.log("PLACAS FIM");
