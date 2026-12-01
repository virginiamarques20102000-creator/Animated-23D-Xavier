import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { let d; try { d = fs.readFileSync(path.join(raiz, decodeURIComponent(q.url.split("?")[0]))); } catch { r.writeHead(404); r.end(); return; } r.writeHead(200, { "Content-Type": q.url.endsWith(".js") ? "text/javascript" : q.url.endsWith(".html") ? "text/html" : "application/octet-stream" }); r.end(d); }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }); const p = await b.newPage();
await p.goto(`http://127.0.0.1:${srv.address().port}/video.html`); await p.waitForFunction(() => window.__hf && window.__hf.buildReady, null, { timeout: 120000 }); await p.evaluate(() => window.__hf.buildReady.cena);
console.log(await p.evaluate(() => ["Walk_Loop", "Jog_Fwd_Loop", "Sprint_Loop", "Walk_Formal_Loop", "Walk_Carry_Loop", "Crouch_Fwd_Loop"].map((c) => c + "=" + window.VP(c).toFixed(2) + " (" + window.DUR_CLIP(c).toFixed(2) + "s)").join("  ")));
await b.close(); srv.close();
