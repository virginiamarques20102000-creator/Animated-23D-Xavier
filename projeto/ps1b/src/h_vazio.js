// O "vazio do holerite": escuridão total, o chão é o próprio holerite gigante, um holofote vermelho
// de cima no Zé e no monte de dinheiro. Cada desconto é um objeto do dia a dia que ganha vida e come
// a sua parte: arquivo do INSS, ônibus do VT, cápsula do plano, a sombra do próprio Zé (adiantamento)
// e a casa do aluguel, que engole o resto.
import * as THREE from "three";
import { mat, tex, noise, box, boxM, plane, cyl, esfera, lerp, ease, seg, clamp, rng } from "./motor.js";
import { criaBoneco, pose, aplica, olhos, boca, parado, mistura } from "./boneco.js";
import { criaZe, holeriteTex, nota } from "./h_comum.js";

const emi = (c, ei = 2) => mat(null, 0x000000, { emissive: c, ei, solo: 1 });
function placa(txt, cor) {
  const t = tex(64, 16, (g) => { g.fillStyle = "#050505"; g.fillRect(0, 0, 64, 16); g.fillStyle = cor; g.font = "bold 11px monospace"; g.textAlign = "center"; g.fillText(txt, 32, 12); });
  const m = mat(t, 0x000000, { emissive: 0xffffff, ei: 1.4, solo: 1 }); m.emissiveMap = t; return m;
}
function dentes(pai, larg, x, y, z, n, baixo = false, esc = 1) {
  const m = mat(null, 0xe8e0c8);
  for (let i = 0; i < n; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.035 * esc, 0.1 * esc, 4), m); c.position.set(x - larg / 2 + (i + 0.5) * larg / n, y, z); if (baixo) c.rotation.z = Math.PI; pai.add(c); }
}
function olhosBrilho(pai, cor, x, y, z, r = 0.05) {
  for (const s of [-1, 1]) { const e = esfera(r, 6, 4, emi(cor, 3), s * x, y, z, pai); e.castShadow = false; }
}

// -------------------------------------------------- monstros
function mINSS() { // arquivo de aço: a gaveta de cima é a boca
  const g = new THREE.Group(); const aco = mat(tex(16, 32, (k) => { noise(k, 16, 32, [120, 124, 128], 10, 401); k.fillStyle = "rgba(0,0,0,0.4)"; for (let y = 8; y < 32; y += 8) k.fillRect(0, y, 16, 1); }), 0xffffff);
  boxM(0.8, 1.5, 0.7, aco, 0, 0.75, 0, g, 1);
  const gav = new THREE.Group(); gav.position.set(0, 1.18, 0.35); g.add(gav);
  boxM(0.72, 0.3, 0.6, mat(null, 0x2a0808), 0, 0, -0.28, gav, 1);
  box(0.76, 0.32, 0.03, aco, 0, 0, 0.02, gav);
  dentes(gav, 0.66, 0, 0.12, -0.05, 8, true); dentes(g, 0.66, 0, 1.35, 0.3, 8, false);
  olhosBrilho(g, 0xff2010, 0.2, 1.45, 0.36);
  const pl = box(0.5, 0.12, 0.02, placa("INSS", "#ff4030"), 0, 0.8, 0.36, g, false);
  g.userData = { boca: (k) => { gav.position.z = 0.35 + k * 0.45; }, cor: 0xff3020 };
  return g;
}
function mVT() { // frente de ônibus: faróis são olhos, a porta é a boca
  const g = new THREE.Group();
  const lata = mat(tex(16, 16, (k) => { noise(k, 16, 16, [210, 200, 170], 10, 402); k.fillStyle = "#c08018"; k.fillRect(0, 10, 16, 3); }), 0xffffff);
  boxM(1.5, 1.9, 1.0, lata, 0, 1.0, 0, g, 1);
  box(1.3, 0.6, 0.02, mat(null, 0x050608), 0, 1.45, 0.51, g);
  box(1.0, 0.16, 0.02, placa("VT 6%", "#ffa020"), 0, 1.86, 0.51, g, false);
  olhosBrilho(g, 0xfff0c0, 0.55, 0.45, 0.52, 0.09);
  const port = []; for (const s of [-1, 1]) { const pp = new THREE.Group(); pp.position.set(s * 0.32, 0.75, 0.52); g.add(pp); box(0.3, 0.9, 0.03, mat(null, 0x30343a), -s * 0.15, 0, 0, pp); port.push(pp); }
  box(0.6, 0.9, 0.02, mat(null, 0x3a0606), 0, 0.75, 0.48, g);
  dentes(g, 0.56, 0, 1.15, 0.5, 6, true); dentes(g, 0.56, 0, 0.35, 0.5, 6, false);
  g.userData = { boca: (k) => { port[0].rotation.y = k * 1.3; port[1].rotation.y = -k * 1.3; }, cor: 0xffb040 };
  return g;
}
function mPlano() { // cápsula de remédio: a metade de cima levanta
  const g = new THREE.Group();
  const baixo = new THREE.Mesh(new THREE.CapsuleGeometry(0.4, 0.5, 4, 10), mat(null, 0xf0ece0)); baixo.position.y = 0.6; baixo.scale.y = 0.7; g.add(baixo);
  const tampa = new THREE.Group(); tampa.position.set(0, 0.9, -0.35); g.add(tampa);
  const cima = new THREE.Mesh(new THREE.CapsuleGeometry(0.41, 0.4, 4, 10), mat(null, 0x20a060)); cima.position.set(0, 0.35, 0.35); cima.scale.y = 0.7; tampa.add(cima);
  olhosBrilho(tampa, 0x60ffb0, 0.15, 0.45, 0.72, 0.05);
  dentes(tampa, 0.5, 0, 0.12, 0.62, 6, true); dentes(g, 0.5, 0, 0.98, 0.3, 6, false);
  const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.12), placa("PLANO", "#60ffb0")); pl.position.set(0, 0.55, 0.42); g.add(pl);
  g.userData = { boca: (k) => { tampa.rotation.x = -k * 0.9; }, cor: 0x40ff90 };
  return g;
}
function mCasa() { // casa: janelas acesas são olhos, a porta cai e vira boca
  const g = new THREE.Group();
  const reb = mat(tex(32, 32, (k) => { noise(k, 32, 32, [170, 150, 120], 18, 404, 2); k.fillStyle = "rgba(60,40,20,0.5)"; for (let i = 0; i < 12; i++) k.fillRect((i * 37) % 32, (i * 13) % 32, 3, 1); }), 0xffffff);
  boxM(2.2, 1.9, 1.8, reb, 0, 0.95, 0, g, 1);
  const tel = new THREE.Mesh(new THREE.ConeGeometry(1.75, 1.0, 4), mat(null, 0x8a3a1c)); tel.position.y = 2.4; tel.rotation.y = Math.PI / 4; tel.castShadow = true; g.add(tel);
  for (const s of [-1, 1]) box(0.45, 0.4, 0.02, emi(0xffc040, 2.5), s * 0.6, 1.4, 0.91, g, false);
  box(0.9, 1.0, 0.02, mat(null, 0x200404), 0, 0.5, 0.9, g);
  const porta = new THREE.Group(); porta.position.set(0, 0.0, 0.92); g.add(porta);
  box(0.9, 1.0, 0.04, mat(null, 0x5a3418), 0, 0.5, 0, porta);
  dentes(g, 0.85, 0, 0.94, 0.92, 7, true, 1.3);
  dentes(porta, 0.85, 0, 1.0, 0.04, 7, false, 1.3);
  box(1.2, 0.2, 0.02, placa("ALUGUEL", "#ffc040"), 0, 1.78, 0.92, g, false);
  g.userData = { boca: (k) => { porta.rotation.x = k * 1.35; }, cor: 0xffb030 };
  return g;
}
function mSombra() { // o próprio Zé, gigante, escuro, olhos acesos
  const b = criaBoneco({ camisaTex: tex(8, 8, (k) => noise(k, 8, 8, [18, 18, 22], 6, 405)), calca: 0x0a0a0e, sapato: 0x050505, pele: [38, 30, 30], cabelo: [6, 6, 6], seed: 4, bigode: true, idade: 1, mancha: false });
  const cab = b.userData.J.cab;
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.075, 6, 4), emi(0xff1808, 4)); e.position.set(s * 0.31, 0.12, 0.86); cab.add(e); }
  b.scale.setScalar(2.6);
  b.userData.cor = 0xff1010;
  return b;
}

export function criaVazio() {
  const cena = new THREE.Scene();
  cena.fog = new THREE.FogExp2(0x020102, 0.075);
  cena.background = new THREE.Color(0x020102);
  // chão: o holerite gigante
  const ht = holeriteTex(); const chao = new THREE.Mesh(new THREE.PlaneGeometry(13.5, 18), new THREE.MeshLambertMaterial({ map: ht }));
  chao.rotation.x = -Math.PI / 2; chao.rotation.z = 0.25; chao.position.set(0.5, 0, -2.5); chao.receiveShadow = true; cena.add(chao);
  // poeira no ar
  const R = rng(410); const pts = new Float32Array(600 * 3); for (let i = 0; i < 600; i++) { pts[i * 3] = (R() - 0.5) * 8; pts[i * 3 + 1] = R() * 5; pts[i * 3 + 2] = (R() - 0.5) * 8 - 1; }
  const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.BufferAttribute(pts, 3));
  const poeira = new THREE.Points(pg, new THREE.PointsMaterial({ color: 0xffa080, size: 0.018, transparent: true, opacity: 0.5 })); cena.add(poeira);
  // holofote vermelho de teatro
  const sp = new THREE.SpotLight(0xff5038, 95, 16, 0.42, 0.45, 1.4); sp.position.set(0.3, 7.5, 1.0); sp.target.position.set(0, 0, 0);
  sp.castShadow = true; sp.shadow.mapSize.set(2048, 2048); sp.shadow.bias = -0.0006; cena.add(sp, sp.target);
  const rec = new THREE.PointLight(0x8090ff, 1.2, 6, 1.5); rec.position.set(-2, 1.5, 3); cena.add(rec);
  cena.add(new THREE.HemisphereLight(0x301018, 0x000000, 0.25));

  // monte de dinheiro: 50 notas de R$ 50
  const notas = [];
  const NR = rng(420);
  for (let i = 0; i < 50; i++) {
    const n = nota(); const camada = Math.floor(i / 9), a = NR() * 6.28, rr = (0.06 + NR() * 0.22) * (1 - camada * 0.13);
    const p0 = new THREE.Vector3(0.75 + Math.cos(a) * rr, 0.004 + camada * 0.022 + NR() * 0.008, 0.25 + Math.sin(a) * rr);
    n.position.copy(p0); n.rotation.set((NR() - 0.5) * 0.3, NR() * 6.28, (NR() - 0.5) * 0.3); cena.add(n);
    notas.push({ n, p0, r0: n.rotation.clone(), ordem: 49 - i });
  }
  notas.sort((a, b) => a.ordem - b.ordem); // de cima pra baixo

  const zeh = criaZe(); zeh.position.set(0, 0, 0.35); cena.add(zeh);
  const M = {
    inss: { g: mINSS(), de: [-1.6, 0, -1.6], ate: [0.2, 0, -0.75], ry: 0.4 },
    vt: { g: mVT(), de: [3.8, 0, -2.0], ate: [1.65, 0, -0.75], ry: -0.55 },
    plano: { g: mPlano(), de: [-2.5, 0, 2.6], ate: [0.72, 0, 1.0], ry: Math.PI },
    casa: { g: mCasa(), de: [0.6, 0, -6.5], ate: [0.75, 0, -1.4], ry: 0 },
  };
  for (const k in M) { const m = M[k]; m.g.position.set(...m.de); m.g.rotation.y = m.ry; m.g.visible = false; cena.add(m.g); m.luz = new THREE.PointLight(m.g.userData.cor, 0, 6, 1.2); cena.add(m.luz); }
  const sombra = mSombra(); sombra.position.set(-0.6, 0, -3.2); sombra.visible = false; cena.add(sombra);
  const luzSombra = new THREE.PointLight(0xff2a18, 0, 9, 1.1); cena.add(luzSombra);
  return { cena, zeh, notas, M, sombra, luzSombra, poeira, sp };
}

// linha do tempo (u em segundos dentro do vazio). Cada mordida leva um lote de notas.
// [monstro, chega, morde, vai embora, notas]
export const MORDIDAS = [["inss", 0.2, 2.4, 3.0, 4], ["vt", 3.2, 5.3, 6.2, 3], ["plano", 7.0, 9.0, 10.0, 2], ["sombra", 10.6, 14.4, 99, 20], ["casa", 16.2, 17.4, 99, 21]];

const _v = new THREE.Vector3();
export function quadroVazio(Z, u) {
  Z.poeira.rotation.y = u * 0.03; Z.poeira.position.y = Math.sin(u * 0.3) * 0.05;
  // Zé: em pé, cansado, vira para cada monstro
  let alvo = null, medo = 0;
  for (const [nm, ch, mo, sai] of MORDIDAS) if (u > ch - 0.3 && u < sai) { alvo = nm; medo = seg(u, mo - 0.4, mo) * (1 - seg(u, mo + 0.5, mo + 1.2)); }
  let p = parado(u, 0.8);
  const zw = Z.zeh.position;
  if (alvo) {
    const ob = alvo === "sombra" ? Z.sombra : Z.M[alvo].g;
    const a = Math.atan2(ob.position.x - zw.x, ob.position.z - zw.z);
    const py = clamp(a, -1.6, 1.6);
    p = { ...p, py: lerp(0, py * 0.65, 0.8), cy: py * 0.3, px: alvo === "sombra" ? lerp(p.px, -0.55, seg(u, 12.0, 12.8)) : p.px - medo * 0.2, cx: p.cx - medo * 0.12, beX: -medo * 0.6, ceX: -medo * 1.4, bdX: -medo * 0.6, cdX: -medo * 1.4 };
  }
  aplica(Z.zeh, p);
  olhos(Z.zeh, medo > 0.3 || alvo === "sombra" ? "arregalado" : u % 3 < 0.12 ? "fechado" : "meio");
  boca(Z.zeh, medo > 0.6 ? "aberta" : "fechada");

  // monstros
  let usadas = 0;
  for (const [nm, ch, mo, sai, qt] of MORDIDAS) {
    const lote = Z.notas.slice(usadas, usadas + qt); usadas += qt;
    let ob, bocaPos;
    if (nm === "sombra") {
      ob = Z.sombra; const vis = u > ch; ob.visible = vis;
      const sobe = seg(u, ch, ch + 1.2);
      ob.position.set(-0.6, lerp(-4.5, 0, sobe), lerp(-3.0, -2.2, seg(u, ch + 1.6, mo - 0.6)));
      const desce = seg(u, mo - 1.4, mo - 0.3) * (1 - seg(u, mo + 0.8, mo + 1.8));
      aplica(ob, pose({ px: 0.15 + desce * 0.55, cx: desce * 0.55, py: 0.25, beZ: 0.15, bdX: -desce * 1.0, bdZ: -0.15, cdX: -desce * 0.8, ceX: -0.2 }));
      olhos(ob, "arregalado"); boca(ob, desce > 0.5 ? "grito" : "fechada");
      Z.luzSombra.position.set(0.4, 2.6, -0.6); Z.luzSombra.intensity = vis ? 30 * sobe : 0;
      ob.updateMatrixWorld(true); ob.userData.J.cab.getWorldPosition(_v); bocaPos = _v.clone().add(new THREE.Vector3(0.05, -0.2, 0.3));
    } else {
      const m = Z.M[nm]; ob = m.g;
      const chega = seg(u, ch, ch + 1.3), vai = seg(u, sai, sai + 0.9);
      ob.visible = u > ch && vai < 1;
      const pp = new THREE.Vector3(...m.de).lerp(new THREE.Vector3(...m.ate), chega).lerp(new THREE.Vector3(...m.de), vai);
      const pulo = Math.abs(Math.sin(u * 7)) * 0.12 * (chega < 1 || (vai > 0 && vai < 1) ? 1 : 0.15);
      ob.position.set(pp.x, pulo, pp.z);
      ob.rotation.z = Math.sin(u * 7) * 0.05 * (chega < 1 ? 1 : 0.2);
      const k = seg(u, mo - 0.6, mo - 0.15) * (1 - seg(u, mo + 0.35, mo + 0.7));
      ob.userData.boca(Math.max(k, nm === "casa" ? seg(u, mo - 0.6, mo - 0.15) * (1 - seg(u, mo + 0.9, mo + 1.3)) : 0));
      if (nm === "casa") ob.scale.setScalar(lerp(0.6, 1.25, chega));
      m.luz.position.set(ob.position.x + 0.3, 1.4, ob.position.z + (nm === "plano" ? -1.4 : nm === "casa" ? 2.2 : 1.1)); m.luz.intensity = ob.visible ? (nm === "casa" ? 6 : nm === "plano" ? 2.2 : 8) * chega * (1 - vai) : 0;
      ob.updateMatrixWorld(true);
      const bl = nm === "inss" ? [0, 1.2, 0.6] : nm === "vt" ? [0, 0.75, 0.6] : nm === "plano" ? [0, 1.0, 0.4] : [0, 0.6, 1.0];
      bocaPos = ob.localToWorld(new THREE.Vector3(...bl));
    }
    // notas voam para a boca, uma atrás da outra
    lote.forEach((o, i) => {
      const t0 = mo - 0.45 + i * (nm === "sombra" || nm === "casa" ? 0.04 : 0.09);
      const k = clamp((u - t0) / 0.45);
      if (k <= 0) { o.n.visible = true; o.n.position.copy(o.p0); o.n.rotation.copy(o.r0); return; }
      if (k >= 1) { o.n.visible = false; return; }
      const e = k * k; o.n.visible = true;
      o.n.position.lerpVectors(o.p0, bocaPos, e); o.n.position.y += Math.sin(k * Math.PI) * 0.5;
      o.n.rotation.set(o.r0.x + k * 9, o.r0.y + k * 6, o.r0.z + k * 4);
    });
  }
}
