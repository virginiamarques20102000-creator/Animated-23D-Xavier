// Boneco low poly estilo PS1: peças de 4 lados (troncos de pirâmide), cabeça em caixa com rosto pintado
// numa textura 16x16, articulações em grupos. Poses = objetos de ângulos, misturados com lerp.
import * as THREE from "three";
import { mat, tex, noise, lerp } from "./motor.js";

function membro(rt, rb, h, prof, m) {
  const g = new THREE.CylinderGeometry(rt, rb, h, 4, 1);
  g.rotateY(Math.PI / 4); g.scale(1, 1, prof); g.translate(0, -h / 2, 0);
  return new THREE.Mesh(g, m);
}

function rostoTex(o) {
  return tex(16, 16, (g) => {
    const [r, gg, b] = o.pele;
    noise(g, 16, 16, [r, gg, b], 10, o.seed || 3);
    g.fillStyle = `rgb(${o.cabelo.join(",")})`; g.fillRect(0, 0, 16, 3); g.fillRect(0, 3, 2, 3); g.fillRect(14, 3, 2, 3);
    // sobrancelhas
    g.fillStyle = "rgb(40,28,20)"; g.fillRect(3, 5, 4, 1); g.fillRect(9, 5, 4, 1);
    // olhos
    g.fillStyle = "rgb(235,230,220)"; g.fillRect(4, 7, 3, 2); g.fillRect(9, 7, 3, 2);
    g.fillStyle = "rgb(30,20,15)"; g.fillRect(5, 7, 1, 2); g.fillRect(10, 7, 1, 2);
    // olheira
    g.fillStyle = `rgba(60,30,40,0.45)`; g.fillRect(4, 9, 3, 1); g.fillRect(9, 9, 3, 1);
    // nariz
    g.fillStyle = `rgb(${r * 0.75},${gg * 0.7},${b * 0.7})`; g.fillRect(7, 9, 2, 2);
    // barba por fazer
    if (o.barba) { g.fillStyle = "rgba(40,30,25,0.45)"; g.fillRect(3, 11, 10, 4); }
    // boca
    g.fillStyle = "rgb(110,50,45)"; g.fillRect(6, 12, 4, 1);
  });
}

export function criaBoneco(o) {
  o = { pele: [176, 120, 86], cabelo: [28, 22, 18], camisa: 0x5a6b7c, calca: 0x2d3340, sapato: 0x1d1a18, barba: true, ...o };
  const pele = mat(tex(8, 8, (g) => noise(g, 8, 8, o.pele, 8, 5)), 0xffffff);
  const camisa = mat(o.camisaTex || null, o.camisa);
  const calca = mat(tex(8, 8, (g) => noise(g, 8, 8, [200, 200, 205], 30, 7)), o.calca);
  const sapato = mat(null, o.sapato);
  const cabelo = mat(null, (o.cabelo[0] << 16) | (o.cabelo[1] << 8) | o.cabelo[2]);
  const rosto = mat(rostoTex(o), 0xffffff);

  const raiz = new THREE.Group();
  const quadril = new THREE.Group(); quadril.position.y = 0.95; raiz.add(quadril);
  const pelve = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.2, 0.21), calca); quadril.add(pelve);
  const coluna = new THREE.Group(); coluna.position.y = 0.06; quadril.add(coluna);
  const tg = new THREE.CylinderGeometry(0.25, 0.2, 0.56, 4, 1); tg.rotateY(Math.PI / 4); tg.scale(1, 1, 0.62); tg.translate(0, 0.28, 0);
  const tronco = new THREE.Mesh(tg, camisa); coluna.add(tronco);
  const pescoco = new THREE.Group(); pescoco.position.y = 0.56; coluna.add(pescoco);
  const pesc = membro(0.06, 0.06, 0.08, 1, pele); pesc.position.y = 0.08; pescoco.add(pesc);
  const cab = new THREE.Mesh(new THREE.BoxGeometry(0.21, 0.25, 0.23), [pele, pele, cabelo, pele, rosto, cabelo]);
  cab.position.set(0, 0.17, 0.01); pescoco.add(cab);
  const topo = new THREE.Mesh(new THREE.BoxGeometry(0.225, 0.06, 0.245), cabelo); topo.position.set(0, 0.3, 0); pescoco.add(topo);
  const nuca = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.16, 0.04), cabelo); nuca.position.set(0, 0.22, -0.11); pescoco.add(nuca);

  const J = { raiz, quadril, coluna, pescoco };
  for (const [lado, sx] of [["e", 1], ["d", -1]]) {
    const ombro = new THREE.Group(); ombro.position.set(0.22 * sx, 0.5, 0); coluna.add(ombro);
    const manga = membro(0.08, 0.07, 0.17, 0.9, camisa); ombro.add(manga);
    const braco = membro(0.06, 0.055, 0.3, 0.9, o.mangaLonga ? camisa : pele); ombro.add(braco);
    const cot = new THREE.Group(); cot.position.y = -0.3; ombro.add(cot);
    const ante = membro(0.055, 0.045, 0.26, 0.9, o.mangaLonga ? camisa : pele); cot.add(ante);
    const mao = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.11, 0.08), pele); mao.position.y = -0.31; cot.add(mao);
    const coxa = new THREE.Group(); coxa.position.set(0.1 * sx, -0.02, 0); quadril.add(coxa);
    coxa.add(membro(0.09, 0.07, 0.45, 1, calca));
    const joelho = new THREE.Group(); joelho.position.y = -0.45; coxa.add(joelho);
    joelho.add(membro(0.07, 0.055, 0.43, 1, calca));
    const pe = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.08, 0.26), sapato); pe.position.set(0, -0.45, 0.05); joelho.add(pe);
    J["ombro" + lado] = ombro; J["cot" + lado] = cot; J["coxa" + lado] = coxa; J["joelho" + lado] = joelho; J["mao" + lado] = mao;
  }
  raiz.userData.J = J;
  return raiz;
}

// pose: ângulos em radianos. Frente do boneco = +z. Braço para frente = bX negativo.
export const POSE0 = { y: 0, qx: 0, cx: 0, cy: 0, cz: 0, px: 0, py: 0,
  beX: 0, beZ: 0.08, ceX: 0, bdX: 0, bdZ: -0.08, cdX: 0,
  peX: 0, peZ: 0, jeX: 0, pdX: 0, pdZ: 0, jdX: 0 };

export function pose(p) { return { ...POSE0, ...p }; }
export function mistura(a, b, t) { const r = {}; for (const k in POSE0) r[k] = lerp(a[k] ?? 0, b[k] ?? 0, t); return r; }

export function aplica(bon, p) {
  const J = bon.userData.J;
  J.quadril.position.y = 0.95 + p.y; J.quadril.rotation.x = p.qx;
  J.coluna.rotation.set(p.cx, p.cy, p.cz); J.pescoco.rotation.set(p.px, p.py, 0);
  J.ombroe.rotation.set(p.beX, 0, p.beZ); J.cote.rotation.x = p.ceX;
  J.ombrod.rotation.set(p.bdX, 0, p.bdZ); J.cotd.rotation.x = p.cdX;
  J.coxae.rotation.set(p.peX, 0, p.peZ); J.joelhoe.rotation.x = p.jeX;
  J.coxad.rotation.set(p.pdX, 0, p.pdZ); J.joelhod.rotation.x = p.jdX;
}

// ciclo de caminhada (fase em ciclos)
export function andar(fase, forca = 1) {
  const s = Math.sin(fase * Math.PI * 2), c = Math.cos(fase * Math.PI * 2);
  return pose({
    y: -0.025 * Math.abs(c) * forca, cy: 0.06 * s * forca, cx: 0.06,
    peX: -0.45 * s * forca, pdX: 0.45 * s * forca,
    jeX: Math.max(0, c) * 0.7 * forca + 0.05, jdX: Math.max(0, -c) * 0.7 * forca + 0.05,
    beX: 0.35 * s * forca, bdX: -0.35 * s * forca, ceX: -0.25, cdX: -0.25,
  });
}

// respiração/balanço parado
export function parado(t, cansado = 0) {
  const r = Math.sin(t * 1.7);
  return pose({ cx: 0.02 * r + cansado * 0.12, px: 0.04 + cansado * 0.2, beZ: 0.08, bdZ: -0.08, y: -0.005 * r });
}
