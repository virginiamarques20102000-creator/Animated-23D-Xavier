// node render.mjs saida.mp4 --fps 60 [--de 0 --ate 20] | node render.mjs pasta --fotos 1,5,9
import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path"; import { spawn } from "child_process";
const a = process.argv.slice(2), out = a[0], op = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0] === "/" ? "/index.html" : q.url.split("?")[0])); const d = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : f.endsWith(".html") ? "text/html" : "application/octet-stream" }); r.end(d); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }); const p = await b.newPage(); p.on("pageerror", (e) => console.error("ERRO", String(e).slice(0, 300)));
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction(() => window.iniciar, null, { timeout: 60000 }); console.log(JSON.stringify(await p.evaluate(() => window.iniciar())));
const fotos = op("--fotos");
if (fotos) { fs.mkdirSync(out, { recursive: true }); for (const t of fotos.split(",").map(Number)) { const d = await p.evaluate((t) => window.quadro(t), t); fs.writeFileSync(path.join(out, `f_${t.toFixed(2)}.jpg`), Buffer.from(d.split(",")[1], "base64")); } }
else { const fps = +op("--fps", 60), de = +op("--de", 0), ate = +op("--ate", 20), n = Math.round((ate - de) * fps);
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out]);
  const t0 = Date.now(); for (let i = 0; i < n; i++) { const d = await p.evaluate((t) => window.quadro(t), de + i / fps); if (!ff.stdin.write(Buffer.from(d.split(",")[1], "base64"))) await new Promise((r) => ff.stdin.once("drain", r)); if (i % 60 === 0) console.log(`quadro ${i}/${n} (${((Date.now() - t0) / 1000).toFixed(0)} s)`); }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); console.log("pronto", out); }
await b.close(); srv.close();
