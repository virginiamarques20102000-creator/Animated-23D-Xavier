// mostra os erros de carregamento da página do vídeo
import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, q.url === "/" ? "video.html" : q.url.split("?")[0]); const buf = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : "text/html" }); r.end(buf); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch(); const p = await b.newPage(); p.on("pageerror", (e) => console.log("ERRO", String(e).slice(0, 400))); p.on("console", (m) => { if (m.type() === "error") console.log("console", m.text().slice(0, 300)); });
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await new Promise((r) => setTimeout(r, 6000)); console.log("MEIOS", await p.evaluate(() => (window.MEIOS || []).length)); await b.close(); srv.close();
