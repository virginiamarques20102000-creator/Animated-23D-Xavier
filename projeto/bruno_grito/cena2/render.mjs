// Renderiza o vídeo inteiro em N pedaços paralelos (retoma se parar) e junta com o áudio.
import { createRequire } from "node:module"; const { chromium } = createRequire(import.meta.url)("playwright");
import fs from "node:fs"; import { spawn, execSync } from "node:child_process";
const FPS = 30, N = Number(process.argv[2] || 3);
const D = new URL("./out/", import.meta.url).pathname; fs.mkdirSync(D, { recursive: true });
const tl = JSON.parse(fs.readFileSync(new URL("../som/timeline.json", import.meta.url)));
const total = Math.ceil(tl.dur * FPS), per = Math.ceil(total / N);
async function chunk(i) {
  const a = i * per, b = Math.min(total, a + per), out = `${D}c_${i}.mp4`;
  if (fs.existsSync(out)) return;
  const br = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("pageerror", e.message));
  await p.goto("http://127.0.0.1:8765/bruno_grito/cena2/index.html");
  await p.waitForFunction(() => window.pronto, null, { timeout: 120000 });
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out + ".tmp.mp4"]);
  const t0 = Date.now();
  for (let f = a; f < b; f++) {
    await p.evaluate((t) => window.desenhar(t), f / FPS);
    const buf = await p.screenshot({ type: "jpeg", quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    if ((f - a) % 150 === 0) console.log(`pedaço ${i}: ${f - a}/${b - a}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); fs.renameSync(out + ".tmp.mp4", out);
  await br.close(); console.log(`pedaço ${i} pronto`);
}
await Promise.all([...Array(N).keys()].map(chunk));
fs.writeFileSync(`${D}lista.txt`, [...Array(N).keys()].map((i) => `file '${D}c_${i}.mp4'`).join("\n"));
execSync(`ffmpeg -v error -y -f concat -safe 0 -i ${D}lista.txt -i ${new URL("../som/mix.wav", import.meta.url).pathname} -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart ${D}../o_bode_comeu_minha_licao.mp4`);
console.log("VÍDEO PRONTO");
