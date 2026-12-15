// Render: abre cena/index.html (270x480) no Chromium, fotografa cada quadro e amplia 4x sem suavizar.
//   node render.mjs saida.mp4 [--fps 30] [--de 0] [--ate 11] [--audio som.wav]
//   node render.mjs fotos/ --fotos 1,3.5,7
import { createServer } from "node:http";
import { readFile, mkdir } from "node:fs/promises";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import path from "node:path";
const { chromium } = createRequire(import.meta.url)("playwright");

const args = process.argv.slice(2);
const opt = (n, d) => { const i = args.indexOf("--" + n); return i >= 0 ? args[i + 1] : d; };
const saida = args[0];
const raiz = path.resolve(path.dirname(new URL(import.meta.url).pathname), "cena");
const TIPOS = { ".html": "text/html", ".js": "text/javascript" };
const srv = createServer(async (req, res) => {
  try { const p = path.join(raiz, req.url === "/" ? "index.html" : req.url.split("?")[0]); const b = await readFile(p); res.writeHead(200, { "Content-Type": TIPOS[path.extname(p)] || "application/octet-stream" }); res.end(b); }
  catch { res.writeHead(404); res.end(); }
}).listen(0);
const nav = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const pag = await nav.newPage({ viewport: { width: 270, height: 480 }, deviceScaleFactor: 1 });
const erros = []; pag.on("pageerror", (e) => erros.push(String(e))); pag.on("console", (m) => { if (m.type() === "error" || m.type() === "warning") erros.push(m.text()); });
await pag.goto(`http://127.0.0.1:${srv.address().port}/`);
await pag.waitForFunction(() => window.__pronto, null, { timeout: 120000 }).catch(() => {});
if (erros.length) console.error("página:\n" + erros.join("\n"));
const dur = await pag.evaluate(() => +document.getElementById("raiz").dataset.duration);
const ir = (t) => pag.evaluate((t) => window.__seek(t), t);
const fotos = opt("fotos", null);
if (fotos) {
  await mkdir(saida, { recursive: true });
  for (const t of fotos.split(",").map(Number)) {
    await ir(t);
    const f = path.join(saida, `f_${t.toFixed(2)}.png`);
    await pag.screenshot({ path: f + ".raw.png" });
    await new Promise((ok) => spawn("ffmpeg", ["-y", "-v", "error", "-i", f + ".raw.png", "-vf", "scale=iw*3:ih*3:flags=neighbor", f]).on("close", ok));
  }
} else {
  const fps = +opt("fps", 30), de = +opt("de", 0), ate = Math.min(+opt("ate", dur), dur);
  const ff = ["-y", "-v", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "png", "-i", "-"];
  if (opt("audio")) ff.push("-ss", String(de), "-i", opt("audio"));
  ff.push("-vf", "scale=1080:1920:flags=neighbor", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p");
  if (opt("audio")) ff.push("-c:a", "aac", "-b:a", "192k", "-shortest");
  ff.push(saida);
  const p = spawn("ffmpeg", ff, { stdio: ["pipe", "inherit", "inherit"] });
  const n = Math.round((ate - de) * fps);
  for (let i = 0; i < n; i++) {
    await ir(de + i / fps);
    const buf = await pag.screenshot({ type: "png" });
    if (!p.stdin.write(buf)) await new Promise((ok) => p.stdin.once("drain", ok));
    if (i % 60 === 0) process.stdout.write(`${i}/${n} `);
  }
  p.stdin.end(); await new Promise((ok) => p.on("close", ok)); console.log("\nok", saida);
}
await nav.close(); srv.close();
