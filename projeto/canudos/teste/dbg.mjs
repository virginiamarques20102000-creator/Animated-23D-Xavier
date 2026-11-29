import { createRequire } from "node:module"; const { chromium } = createRequire(import.meta.url)("playwright");
import { createServer } from "node:http"; import { readFile } from "node:fs/promises"; import path from "node:path";
const raiz = path.resolve(process.argv[2]);
const srv = createServer(async (q, r) => { try { const p = path.join(raiz, q.url === "/" ? "/index.html" : q.url); r.writeHead(200, { "Content-Type": p.endsWith(".js") ? "text/javascript" : p.endsWith(".html") ? "text/html" : "application/octet-stream" }); r.end(await readFile(p)); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
pg.on("pageerror", (e) => console.log("ERR", e.stack || e)); pg.on("console", (m) => console.log("C", m.type(), m.text()));
await pg.goto(`http://127.0.0.1:${srv.address().port}/`); await pg.waitForTimeout(4000);
await pg.evaluate((t) => window.dispatchEvent(new CustomEvent("hf-seek", { detail: { time: +t } })), process.argv[3] || "4");
await pg.waitForTimeout(500); await b.close(); srv.close();
