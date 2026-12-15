// node fotos.mjs t1 t2 ... -> fotos/f_<t>.jpg  (confere quadros soltos)
import { createRequire } from "node:module"; const { chromium } = createRequire(import.meta.url)("playwright");
import fs from "node:fs";
const out = new URL("./fotos/", import.meta.url).pathname; fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on("console", (m) => { if (m.type() === "error" || m.type() === "warning") console.log("console:", m.text()); });
p.on("pageerror", (e) => console.log("pageerror:", e.message));
await p.goto("http://127.0.0.1:8765/bruno_grito/cena2/index.html");
await p.waitForFunction(() => window.pronto, null, { timeout: 120000 });
for (const t of process.argv.slice(2).map(Number)) {
  const t0 = Date.now(); await p.evaluate((t) => window.desenhar(t), t);
  await p.screenshot({ path: `${out}f_${t.toFixed(2)}.jpg`, type: "jpeg", quality: 85 }); console.log(t, Date.now() - t0, "ms");
}
await b.close();
