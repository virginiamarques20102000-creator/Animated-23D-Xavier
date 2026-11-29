import { desenharBoneco, POSE_PADRAO, CARTAO } from "./boneco.js";
import * as F from "./figurinos.js";
export async function criarCena(canvas) {
  const g = canvas.getContext("2d");
  const lista = [F.CONSELHEIRO, F.SERTANEJO(0), F.SERTANEJO(1), F.SERTANEJA(0), F.SERTANEJA(1), F.CRIANCA(0), F.IDOSO, F.SOLDADO(0), F.SOLDADO(1), F.FEBRONIO, F.MOREIRA, F.ARTUR, F.POLITICO(0), F.POLITICO(1), F.POLITICO(2), F.CORONEL, F.AUTORIDADE, F.EUCLIDES];
  const c = document.createElement("canvas"); c.width = CARTAO.CW; c.height = CARTAO.CH; const cg = c.getContext("2d");
  return { quadro() {
    g.fillStyle = "#d8c4a0"; g.fillRect(0, 0, 1080, 1920);
    lista.forEach((Fi, i) => { const P = POSE_PADRAO(); P.dir = 0.2; desenharBoneco(cg, Fi, P); const col = i % 4, row = Math.floor(i / 4); const s = 0.3 * (Fi.escala || 1); g.drawImage(c, 20 + col * 265 + (CARTAO.CW * (0.3 - s)) / 2, 30 + row * 375 + CARTAO.CH * (0.3 - s), CARTAO.CW * s, CARTAO.CH * s); });
  } };
}
