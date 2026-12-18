// renderiza cenários extras: node camadas2.cjs <pasta> <saida> nome1 nome2 ...
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const dir = path.resolve(process.argv[2]), out = path.resolve(process.argv[3]);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 3840, height: 2160 } });
  for (const n of process.argv.slice(4)) { await p.goto('file://' + dir + '/camadas.html?c=' + n); await p.waitForTimeout(600); await p.screenshot({ path: out + '/' + n + '.png' }); }
  await b.close();
})();
