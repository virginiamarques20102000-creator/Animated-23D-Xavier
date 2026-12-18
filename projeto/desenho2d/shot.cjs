// tira print de uma página HTML (1920x1080). Uso: node shot.js <pagina.html> <saida.png>
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + require('path').resolve(process.argv[2])); await p.waitForTimeout(300);
  await p.screenshot({ path: process.argv[3] }); await b.close();
})();
