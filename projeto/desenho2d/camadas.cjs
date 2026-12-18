// renderiza as camadas fixas do cenário: node camadas.cjs <pasta_do_desenho> <saida>
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const dir = path.resolve(process.argv[2]), out = path.resolve(process.argv[3]);
  const b = await chromium.launch();
  let p = await b.newPage({ viewport: { width: 3840, height: 2160 } });
  await p.goto('file://' + dir + '/camadas.html?c=fundo'); await p.waitForTimeout(500); await p.screenshot({ path: out + '/fundo.png' });
  p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + dir + '/camadas.html?c=papel'); await p.waitForTimeout(500); await p.screenshot({ path: out + '/papel.png', omitBackground: true });
  await b.close();
})();
