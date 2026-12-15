// Exporta as camadas desenhadas por código (PNG com transparência) para camadas/
import { createServer } from "node:http"; import { readFile, writeFile, mkdir } from "node:fs/promises"; import path from "node:path";
import { createRequire } from "node:module"; const { chromium } = createRequire(import.meta.url)("playwright");
const raiz = path.resolve("cena"), filtro = process.argv[2] ? new RegExp(process.argv[2]) : null;
const T = { ".html": "text/html", ".js": "text/javascript" };
const s = createServer(async (q, r) => { try { const p = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); r.writeHead(200, { "Content-Type": T[path.extname(p)] || "application/octet-stream" }); r.end(await readFile(p)); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch(); const pg = await b.newPage();
pg.on("pageerror", (e) => console.log("ERR", e.message));
await pg.goto(`http://127.0.0.1:${s.address().port}/camadas.html`); await pg.waitForFunction(() => window.pronto);
await mkdir("camadas", { recursive: true });
for (const n of await pg.evaluate(() => window.lista)) {
  if (filtro && !filtro.test(n)) continue;
  const d = await pg.evaluate((n) => window.camada(n), n);
  await writeFile(`camadas/${n}.png`, Buffer.from(d.split(",")[1], "base64"));
}
console.log("ok"); await b.close(); s.close();
