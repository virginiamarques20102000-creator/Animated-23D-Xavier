// índices dos planos cujo set casa com um padrão: node lista_idx.mjs "quarto|multi"
import { createRequire } from "module"; const require = createRequire(import.meta.url); const { chromium } = require("playwright");
import http from "http"; import fs from "fs"; import path from "path";
const raiz = path.resolve("cena"); const srv = http.createServer((q, r) => { try { const f = path.join(raiz, q.url === "/" ? "placas.html" : q.url.split("?")[0]); const buf = fs.readFileSync(f); r.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : "text/html" }); r.end(buf); } catch { r.writeHead(404); r.end(); } }).listen(0);
const b = await chromium.launch(); const p = await b.newPage(); await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction(() => window.PLACAS);
const re = new RegExp(process.argv[2]); console.log((await p.evaluate(() => window.PLACAS.map((x) => (x.set ?? "") + "|" + x.e))).map((s, i) => re.test(s) ? i : -1).filter((i) => i >= 0).join(",")); await b.close(); srv.close();
