// "O Holerite" — peças comuns: Zé com uniforme de fábrica, o papel do holerite, as notas de dinheiro.
import * as THREE from "three";
import { tex, noise, mat, rng } from "./motor.js";
import { criaBoneco } from "./boneco.js";

// uniforme de fábrica: camisa cinza-chumbo com faixa refletiva laranja/prata e crachá
export function uniformeTex() {
  return tex(64, 64, (g) => {
    noise(g, 64, 64, [92, 98, 104], 12, 301, 2);
    const R = rng(302);
    for (let i = 0; i < 30; i++) { g.fillStyle = `rgba(0,0,0,${0.06 + R() * 0.1})`; g.fillRect(R() * 64, R() * 64, 1, 5 + R() * 12); }
    // faixas refletivas no peito
    for (const y of [30, 38]) { g.fillStyle = "#e06818"; g.fillRect(0, y, 64, 5); g.fillStyle = "#d8dce0"; g.fillRect(0, y + 1, 64, 2); }
    // crachá
    g.fillStyle = "#f0f0e8"; g.fillRect(40, 14, 9, 12); g.fillStyle = "#1a4aa0"; g.fillRect(40, 14, 9, 3); g.fillStyle = "#8a6a50"; g.fillRect(42, 18, 4, 4);
    g.fillStyle = "rgba(60,40,20,0.5)"; g.fillRect(14, 46, 4, 3); g.fillRect(22, 52, 2, 2); // graxa
  });
}

export function criaZe(extra = {}) {
  return criaBoneco({ camisaTex: uniformeTex(), calca: 0x24324a, sapato: 0x3a2618, seed: 4, bigode: true, idade: 1, mangaLonga: false, ...extra });
}

// o holerite em papel (textura nítida, letras de computador)
export const LINHAS = [
  ["SALARIO BASE", "2.500,00", ""],
  ["INSS", "", "202,23"],
  ["VALE-TRANSP. 6%", "", "150,00"],
  ["PLANO DE SAUDE", "", "89,90"],
  ["ADIANTAMENTO", "", "1.000,00"],
];
export function holeriteTex(destaque = -1) {
  const c = document.createElement("canvas"); c.width = 360; c.height = 480;
  const g = c.getContext("2d");
  g.fillStyle = "#ece6d4"; g.fillRect(0, 0, 360, 480);
  const R = rng(77);
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(120,100,60,${R() * 0.06})`; g.fillRect(R() * 360, R() * 480, 2, 2); }
  g.fillStyle = "#1c1c20"; g.font = "bold 17px monospace"; g.fillText("RECIBO DE PAGAMENTO", 70, 38);
  g.font = "12px monospace"; g.fillText("METALURGICA SAO JORGE LTDA", 22, 64); g.fillText("FUNC.: JOSE DA SILVA   CBO 7241", 22, 82); g.fillText("REF.: MES 11            CLT", 22, 100);
  g.fillRect(16, 112, 328, 2);
  g.font = "bold 12px monospace"; g.fillText("DESCRICAO", 22, 130); g.fillText("VENC.", 200, 130); g.fillText("DESC.", 280, 130);
  g.fillRect(16, 138, 328, 1);
  LINHAS.forEach(([d, v, ds], i) => {
    const y = 162 + i * 28;
    if (i === destaque) { g.fillStyle = "rgba(220,40,30,0.28)"; g.fillRect(16, y - 16, 328, 24); }
    g.fillStyle = "#1c1c20"; g.font = "13px monospace"; g.fillText(d, 22, y);
    g.fillText(v, 190, y); g.fillStyle = "#a01818"; g.fillText(ds, 276, y);
  });
  g.fillStyle = "#1c1c20"; g.fillRect(16, 312, 328, 2);
  g.font = "bold 13px monospace"; g.fillText("TOTAL VENC.  2.500,00", 22, 336); g.fillStyle = "#a01818"; g.fillText("TOTAL DESC. 1.442,13", 22, 356);
  g.fillStyle = "#1c1c20"; g.fillRect(16, 370, 328, 2);
  g.font = "bold 18px monospace"; g.fillText("LIQUIDO: R$ 1.057,87", 40, 406);
  g.font = "10px monospace"; g.fillStyle = "#5a5a5a"; g.fillText("DECLARO TER RECEBIDO A IMPORTANCIA LIQUIDA", 30, 440);
  g.fillRect(90, 462, 180, 1);
  for (let i = 0; i < 6; i++) { g.fillStyle = `rgba(90,60,20,${0.05 + R() * 0.08})`; g.beginPath(); g.arc(R() * 360, R() * 480, 10 + R() * 40, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
}
export function papel(w = 0.21, h = 0.28, t = holeriteTex()) {
  const g = new THREE.PlaneGeometry(w, h, 4, 4);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 25) * 0.004 + Math.abs(p.getY(i)) * 0.03);
  g.computeVertexNormals();
  const grp = new THREE.Group();
  const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: t })); m.castShadow = true; m.receiveShadow = true; grp.add(m);
  const v = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: 0xd8d2c0 })); v.rotation.y = Math.PI; v.receiveShadow = true; grp.add(v);
  grp.userData.frente = m; return grp;
}

// nota de R$ 50 (marrom-alaranjada) estilizada
export const notaMat = mat(tex(32, 16, (g) => {
  noise(g, 32, 16, [196, 140, 78], 18, 311);
  g.fillStyle = "#8a5020"; g.fillRect(2, 2, 28, 1); g.fillRect(2, 13, 28, 1);
  g.fillStyle = "#6a3a14"; g.fillRect(4, 5, 7, 6); g.fillStyle = "#f0e0c0"; g.fillRect(20, 5, 8, 6);
  g.fillStyle = "#4a2a10"; g.font = "bold 6px monospace"; g.fillText("50", 21, 10);
}), 0xffffff);
export function nota() {
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.004, 0.07), notaMat); m.castShadow = true; m.receiveShadow = true; return m;
}
