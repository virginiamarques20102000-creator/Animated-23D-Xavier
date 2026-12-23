import { createServer } from "node:http"; import { readFile, writeFile } from "node:fs/promises"; import { createRequire } from "node:module"; import path from "node:path";
const { chromium } = createRequire(import.meta.url)("playwright"); const raiz = process.env.CENA, [out, ts] = process.argv.slice(2);
const TIPOS = { ".html": "text/html", ".js": "text/javascript" };
const srv = createServer(async (q, r) => { try { const p = path.join(raiz, q.url === "/" ? "index.html" : q.url.split("?")[0]); const b = await readFile(p); r.writeHead(200, { "Content-Type": TIPOS[path.extname(p)] || "application/octet-stream" }); r.end(b); } catch { r.writeHead(404); r.end(); } }).listen(0);
const nav = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }); const pag = await nav.newPage({ viewport: { width: 540, height: 960 } });
let ruim = false; pag.on("pageerror", (e) => { ruim = true; console.log("ERRO", String(e.stack).slice(0, 600)); }); pag.on("console", (m) => { if (m.type() === "error") console.log(m.text().slice(0, 300)); });
await pag.goto(`http://127.0.0.1:${srv.address().port}/`); const t0 = Date.now(); while (!ruim && Date.now() - t0 < 50000 && !(await pag.evaluate(() => !!window.__pronto))) await new Promise((k) => setTimeout(k, 200));
if (!ruim) for (const t of ts.split(",")) { try { const d = await pag.evaluate(async (t) => { await window.__seek(+t); return document.getElementById("gl").toDataURL("image/jpeg", 0.9); }, t); await writeFile(`${out}/f_${t}.jpg`, Buffer.from(d.split(",")[1], "base64")); } catch (e) { console.log(t, String(e).slice(0, 500)); } }
console.log("fim", Math.round((Date.now() - t0) / 1000)); await nav.close(); srv.close();
