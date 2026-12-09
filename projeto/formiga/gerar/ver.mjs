import { createRequire } from "module"; import http from "http"; import fs from "fs"; import path from "path"; const { chromium } = createRequire(import.meta.url)("playwright");
const raiz = "/home/user/Animated-23D-Xavier/projeto/formiga/cena";
const tipos = { ".html": "text/html", ".js": "text/javascript", ".bin": "application/octet-stream", ".exr": "application/octet-stream", ".png": "image/png", ".jpg": "image/jpeg" };
const srv = http.createServer((q, s) => { const p = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { "Content-Type": tipos[path.extname(p)] || "application/octet-stream" }); s.end(d); }); }).listen(8765);
const nav = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const pg = await nav.newPage({ viewport: { width: 900, height: 900 } }); pg.on("console", (m) => console.log(m.text())); pg.on("pageerror", (e) => console.log("ERRO", e.message));
for (const [i, a] of process.argv.slice(3).entries()) {
  await pg.goto(`http://localhost:8765/ver.html?${a}`); await pg.waitForFunction("window.pronto", null, { timeout: 120000 });
  await pg.locator("canvas").screenshot({ path: `${process.argv[2]}_${i}.png` });
}
await nav.close(); srv.close();
