// renderiza um clipe SVG quadro a quadro: node render.cjs <clip.html> <dados.json|-> <pasta_saida> <fps> <dur> [quadros a-b ou lista]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [page, dataF, out, fpsS, durS, sel] = process.argv.slice(2); const fps = +fpsS, dur = +durS;
  fs.mkdirSync(out, { recursive: true });
  const data = dataF && dataF !== '-' ? JSON.parse(fs.readFileSync(dataF, 'utf8')) : {}; data.dur = data.dur || dur;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.addInitScript((d) => { window.DATA = d; }, data);
  await p.goto('file://' + path.resolve(page)); await p.waitForTimeout(800);
  let frames = [...Array(Math.ceil(dur * fps)).keys()];
  if (sel) frames = sel.includes('-') ? (([a, c]) => frames.slice(a, c + 1))(sel.split('-').map(Number)) : sel.split(',').map(Number);
  for (const fr of frames) {
    await p.evaluate((t) => window.frame(t), fr / fps);
    await p.screenshot({ path: path.join(out, 'f' + String(fr).padStart(4, '0') + '.png') });
    if (fr % 24 === 0) console.log('quadro', fr);
  }
  await b.close();
})();
