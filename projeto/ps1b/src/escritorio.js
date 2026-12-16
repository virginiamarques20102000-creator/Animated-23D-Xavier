// 10:00 — call center: baias cinzas, monitores de tubo, luz fluorescente fria, carpete manchado.
// Zé de headset atende; o chefe vem por trás e grita.
import * as THREE from "three";
import { mat, tex, noise, stains, box, boxM, plane, cyl, esfera, seg, lerp, ease, clamp, rng } from "./motor.js";
import { criaBoneco, pose, mistura, aplica, olhos, boca, SENTADO, parado, fecharMao } from "./boneco.js";

function monitor(pai, x, y, z, ry, telaMat) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; pai.add(g);
  const bege = mat(tex(8, 8, (k) => noise(k, 8, 8, [196, 188, 160], 10, 61)), 0xffffff);
  boxM(0.36, 0.3, 0.3, bege, 0, 0.17, -0.05, g, 0.4);
  box(0.3, 0.24, 0.01, telaMat, 0, 0.18, 0.105, g);
  box(0.16, 0.03, 0.16, bege, 0, 0.015, -0.02, g);
  return g;
}

export function criaEscritorio() {
  const cena = new THREE.Scene();
  cena.fog = new THREE.Fog(0x0c1210, 4, 15);
  const R = rng(55);
  const carpete = mat(tex(64, 64, (g) => { noise(g, 64, 64, [70, 74, 82], 20, 50, 2); stains(g, 64, 64, "rgb(40,38,30)", 18, 51, 0.35); }, [6, 6]), 0xffffff);
  const parede = mat(tex(32, 32, (g) => { noise(g, 32, 32, [176, 178, 160], 10, 52, 2); stains(g, 32, 32, "rgb(80,80,50)", 10, 53, 0.25); }, [4, 1]), 0xffffff);
  const divisoria = mat(tex(16, 16, (g) => { noise(g, 16, 16, [96, 104, 116], 16, 54); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, 0, 16, 1); }), 0xffffff);
  const mesa = mat(tex(16, 16, (g) => noise(g, 16, 16, [170, 160, 140], 10, 56)), 0xffffff);
  const metal = mat(null, 0x3a3c40);
  const p = plane(10, 16, carpete); p.rotation.x = -Math.PI / 2; p.position.z = -4; cena.add(p);
  const te = plane(10, 16, mat(tex(32, 32, (g) => { noise(g, 32, 32, [200, 200, 190], 8, 57); g.fillStyle = "rgba(0,0,0,0.3)"; for (let i = 0; i < 32; i += 16) { g.fillRect(i, 0, 1, 32); g.fillRect(0, i, 32, 1); } }), 0xffffff, {}), [8, 12]);
  te.rotation.x = Math.PI / 2; te.position.set(0, 2.7, -4); cena.add(te);
  const pa = (w, x, z, ry) => { const m = plane(w, 2.7, parede, [w / 2.5, 1]); m.position.set(x, 1.35, z); m.rotation.y = ry; cena.add(m); };
  pa(10, 0, -12, 0); pa(16, -5, -4, Math.PI / 2); pa(16, 5, -4, -Math.PI / 2); pa(10, 0, 4, Math.PI);
  // placa de metas na parede
  box(1.6, 0.6, 0.02, mat(tex(64, 24, (g) => { g.fillStyle = "#d8d8d0"; g.fillRect(0, 0, 64, 24); g.fillStyle = "#b01818"; g.font = "bold 9px monospace"; g.fillText("META: 200", 5, 10); g.fillStyle = "#202020"; g.font = "7px monospace"; g.fillText("LIGACOES/DIA", 6, 19); }), 0xffffff, { emissive: 0x303030, ei: 0.4 }), -1.2, 2.0, -11.98, cena);
  // luminárias fluorescentes
  const fluo = mat(null, 0x000000, { emissive: 0xe8fff4, ei: 1.3, solo: 1 });
  const luzes = [];
  for (let z = 2; z >= -10; z -= 3) for (const x of [-1.6, 1.6]) box(0.25, 0.04, 1.3, fluo, x, 2.68, z, cena, false);
  for (const z of [1, -3, -7]) { const l = new THREE.PointLight(0xd8f4e8, 7, 8, 1.3); l.position.set(0, 2.5, z); cena.add(l); luzes.push(l); }
  luzes[0].castShadow = true; luzes[0].shadow.mapSize.set(1024, 1024); luzes[0].shadow.bias = -0.003;
  const hemi = new THREE.HemisphereLight(0xc0e0d0, 0x302820, 0.45); cena.add(hemi);
  // telas dos monitores (verde-azulado com linhas de "sistema")
  const telaTex = tex(32, 24, (g) => { g.fillStyle = "#0a2a40"; g.fillRect(0, 0, 32, 24); g.fillStyle = "#2a6aa0"; g.fillRect(0, 0, 32, 3); g.fillStyle = "#9ad0ff"; for (let y = 6; y < 22; y += 3) g.fillRect(2, y, 6 + ((y * 7) % 18), 1); g.fillStyle = "#ff5040"; g.fillRect(24, 6, 6, 4); });
  const telaMat = new THREE.MeshBasicMaterial({ map: telaTex, color: 0xffffff });
  const telaZe = new THREE.MeshBasicMaterial({ map: telaTex, color: 0xffffff });

  // fileiras de baias: 2 colunas de cada lado do corredor, várias fileiras
  const gente = [];
  for (let row = 0; row < 5; row++) for (const sx of [-1, 1]) {
    const z = -row * 2.2, x0 = sx * 1.7;
    const baia = new THREE.Group(); baia.position.set(x0, 0, z); cena.add(baia);
    boxM(1.8, 0.04, 0.7, mesa, 0, 0.74, -0.2, baia, 0.4);
    for (const lx of [-0.88, 0.88]) cyl(0.025, 0.025, 0.74, 5, metal, lx, 0.37, -0.2, baia);
    boxM(1.9, 1.25, 0.05, divisoria, 0, 0.62, -0.58, baia, 0.4);
    boxM(0.05, 1.25, 0.8, divisoria, sx * -0.95, 0.62, -0.2, baia, 0.4);
    for (const mx of [-0.42, 0.42]) {
      const eZe = row === 0 && sx === -1 && mx > 0;
      monitor(baia, mx, 0.76, -0.3, 0, eZe ? telaZe : telaMat);
      box(0.32, 0.02, 0.12, mat(null, 0x2a2a2a), mx, 0.77, 0.0, baia);
      if (eZe) continue;
      if (R() < 0.75) {
        const b = criaBoneco({ camisa: [0x6a2a2a, 0x2a4a3a, 0x4a4a5a, 0x7a6a3a, 0x3a3a6a][Math.floor(R() * 5)], calca: 0x22242a, seed: 20 + row * 7 + mx * 3 + sx, fone: true, careca: R() < 0.2, barba: R() < 0.5, bigode: R() < 0.3, idade: R() });
        b.position.set(x0 + mx, 0, z + 0.45); b.rotation.y = Math.PI; cena.add(b);
        gente.push({ b, fase: R() * 6 });
      }
    }
  }
  const bon = criaBoneco({ camisa: 0x3a4a6a, calca: 0x2a3040, mangaLonga: true, seed: 4, bigode: true, idade: 1, fone: true });
  bon.position.set(-1.7 + 0.42, 0, 0.45); bon.rotation.y = Math.PI; cena.add(bon);
  // luz do monitor no rosto
  const luzTela = new THREE.PointLight(0x7ab8ff, 1.6, 1.4, 1.2); luzTela.position.set(-1.28, 1.0, -0.05); cena.add(luzTela);
  // chefe: careca, barriga, gravata vermelha
  const chefe = criaBoneco({ camisa: 0xd8dce0, gravata: "#8a1010", careca: true, barriga: 1.4, bravo: true, calca: 0x1c1c22, sapato: 0x101010, seed: 17, bigode: true, barba: false, idade: 1.4, largura: 1.12, mancha: false });
  chefe.position.set(-0.35, 0, 1.15); cena.add(chefe);
  return { cena, bon, chefe, gente, luzes, fluo, hemi, telaZe };
}

const ATENDE = pose({ ...SENTADO, cx: 0.1, px: 0.12, beX: -0.9, beZ: 0.1, ceX: -0.85, bdX: -0.9, bdZ: -0.1, cdX: -0.85 });
const MAOFONE = pose({ ...ATENDE, bdX: -1.2, bdZ: -0.55, bdY: 0.2, cdX: -2.3 });

export function quadroEscritorio(E, u) {
  const pv = 0.94 + 0.06 * Math.sin(u * 110);
  E.fluo.emissiveIntensity = 1.3 * pv;
  E.gente.forEach((g) => {
    const k = Math.sin(u * 2.2 + g.fase);
    aplica(g.b, pose({ ...ATENDE, py: Math.sin(u * 0.7 + g.fase) * 0.15, cdX: -0.85 + k * 0.08, cx: 0.08 + 0.02 * k }));
    boca(g.b, Math.floor(u * 7 + g.fase * 3) % 3 === 0 ? "aberta" : "fechada");
    olhos(g.b, (u + g.fase) % 3.1 < 0.12 ? "fechado" : "meio");
  });
  // Zé: atende, segura o microfone; quando o chefe grita, se encolhe
  const enc = seg(u, 4.6, 5.0);
  let p = mistura(ATENDE, MAOFONE, seg(u, 0.6, 1.2));
  p = { ...p, py: lerp(Math.sin(u * 0.6) * 0.05, -0.45, enc), px: lerp(p.px, 0.32, enc), cx: p.cx + enc * 0.12 };
  aplica(E.bon, p);
  boca(E.bon, enc > 0.5 ? "fechada" : Math.floor(u * 6) % 3 === 0 ? "aberta" : "fechada");
  olhos(E.bon, enc > 0.5 ? "meio" : u % 2.6 < 0.12 ? "fechado" : "meio");
  fecharMao(E.bon, 0.6, "d");
  // chefe: chega por trás e grita, apontando
  const gr = seg(u, 4.2, 4.7);
  const pc = parado(u, 0, 1);
  aplica(E.chefe, pose({ ...pc, px: -0.15 - 0.15 * gr + Math.sin(u * 18) * 0.03 * gr, cx: -0.05 + 0.15 * gr, py: -0.35 * gr, cy: -0.25 * gr,
    bdX: -1.45 * gr, bdZ: -0.15, bdY: 0.4 * gr, cdX: -0.15, beZ: 0.25, ceX: -0.5 * gr }));
  E.chefe.rotation.y = lerp(0.2, -0.55, gr) + Math.PI;
  boca(E.chefe, gr > 0.4 ? (Math.floor(u * 9) % 4 === 0 ? "aberta" : "grito") : "fechada");
  olhos(E.chefe, gr > 0.4 ? "arregalado" : "aberto");
}
