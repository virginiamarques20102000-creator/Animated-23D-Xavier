// 05:40 — dentro do ônibus lotado. Luz fluorescente, cidade passando pelas janelas. No fim as luzes
// falham e todos os passageiros viram a cabeça e encaram a câmera.
import * as THREE from "three";
import { mat, tex, noise, stains, box, boxM, plane, cyl, esfera, seg, lerp, ease, clamp, rng } from "./motor.js";
import { criaBoneco, pose, mistura, aplica, olhos, parado, SENTADO } from "./boneco.js";

const PELES = [[150, 104, 78], [110, 72, 52], [190, 140, 105], [90, 58, 42], [205, 165, 135], [130, 88, 62]];
const CABELOS = [[24, 20, 18], [60, 40, 25], [15, 12, 10], [90, 90, 90], [40, 25, 15]];
const ROUPAS = [0x6a2a2a, 0x2a4a3a, 0x8a7a5a, 0x3a3a5a, 0x5a5a5a, 0x9a4a1a, 0x1a3a6a, 0x7a6a8a, 0x2a2a2a, 0xa0a090];

export function criaOnibus(noite = false) {
  const cena = new THREE.Scene();
  cena.fog = new THREE.Fog(0x140c08, 4, 16);
  const R = rng(91);
  const int = new THREE.Group(); cena.add(int);
  const piso = mat(tex(16, 32, (g) => { noise(g, 16, 32, [70, 70, 72], 12, 70); g.fillStyle = "rgba(0,0,0,0.5)"; for (let y = 0; y < 32; y += 2) g.fillRect(0, y, 16, 1); stains(g, 16, 32, "rgb(30,25,20)", 6, 71, 0.4); }, [3, 12]), 0xffffff);
  const lat = mat(tex(32, 32, (g) => { noise(g, 32, 32, [190, 186, 172], 10, 72, 2); stains(g, 32, 32, "rgb(80,60,40)", 14, 73, 0.3); }, [6, 1]), 0xffffff);
  const assento = mat(tex(16, 16, (g) => { noise(g, 16, 16, [40, 70, 130], 22, 74); g.fillStyle = "rgba(200,180,60,0.5)"; for (let i = 0; i < 16; i += 4) g.fillRect(i, (i * 3) % 16, 2, 1); }), 0xffffff);
  const amarelo = mat(null, 0xd8a818);
  const L = 12, Wd = 2.4, Hh = 2.3;
  const p = plane(Wd, L, piso); p.rotation.x = -Math.PI / 2; int.add(p);
  const te = plane(Wd, L, mat(null, 0xd8d4c8)); te.rotation.x = Math.PI / 2; te.position.y = Hh; int.add(te);
  for (const sx of [-1, 1]) {
    const lw = plane(L, 1.0, lat, [6, 1]); lw.rotation.y = -sx * Math.PI / 2; lw.position.set(sx * Wd / 2, 0.5, 0); int.add(lw);
    const up = plane(L, 0.38, lat, [6, 0.4]); up.rotation.y = -sx * Math.PI / 2; up.position.set(sx * Wd / 2, Hh - 0.19, 0); int.add(up);
    // colunas entre janelas
    for (let z = -5.5; z <= 5.5; z += 1.1) box(0.06, 0.95, 0.12, lat, sx * (Wd / 2 - 0.03), 1.45, z, int, false);
    // cidade passando lá fora
    const fora = tex(256, 64, (g) => {
      const gr = g.createLinearGradient(0, 0, 0, 64); if (noite) { gr.addColorStop(0, "#010104"); gr.addColorStop(0.6, "#0a0c1c"); gr.addColorStop(0.75, "#1a1430"); gr.addColorStop(1, "#040208"); } else { gr.addColorStop(0, "#1a0604"); gr.addColorStop(0.55, "#9a3412"); gr.addColorStop(0.7, "#e07020"); gr.addColorStop(1, "#2a0e06"); }
      g.fillStyle = gr; g.fillRect(0, 0, 256, 64);
      const r2 = rng(80 + sx);
      for (let x = 0; x < 256;) { const w = 10 + r2() * 26, h = 14 + r2() * 26; g.fillStyle = "#120806"; g.fillRect(x, 64 - h, w, h); if (r2() < 0.5) { g.fillStyle = "#e0a040"; g.fillRect(x + 3, 64 - h + 5, 3, 3); if (noite) g.fillRect(x + 9, 64 - h + 12, 3, 3); } if (r2() < 0.3) { g.fillStyle = "#0a0404"; g.fillRect(x + w * 0.4, 64 - h - 30, 2, 30); g.fillStyle = "#ffb050"; g.fillRect(x + w * 0.4 - 2, 64 - h - 30, 5, 2); } x += w + r2() * 4; }
      g.fillStyle = "#070303"; g.fillRect(0, 60, 256, 4);
    });
    fora.wrapS = THREE.RepeatWrapping; fora.repeat.set(2, 1);
    const fm = new THREE.Mesh(new THREE.PlaneGeometry(40, 9), new THREE.MeshBasicMaterial({ map: fora, fog: false }));
    fm.rotation.y = -sx * Math.PI / 2; fm.position.set(sx * 4.5, 1.3, 0); int.add(fm);
    int.userData["fora" + sx] = fora;
  }
  // fundo e frente
  const fundo = plane(Wd, Hh, lat); fundo.position.set(0, Hh / 2, -L / 2); int.add(fundo);
  // barras amarelas no teto e postes
  for (const sx of [-0.38, 0.38]) { const b = cyl(0.02, 0.02, L - 1, 8, amarelo, sx, 2.0, 0, int); b.rotation.x = Math.PI / 2; }
  // fileiras de bancos
  const lugares = [];
  for (let z = 3.6, i = 0; z > -5.2; z -= 0.88, i++) for (const sx of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(sx * 0.78, 0, z); int.add(g);
    box(0.86, 0.1, 0.42, assento, 0, 0.45, 0, g); box(0.86, 0.55, 0.08, assento, 0, 0.75, -0.22, g); box(0.86, 0.04, 0.1, mat(null, 0x202020), 0, 1.03, -0.22, g);
    cyl(0.025, 0.025, 0.45, 6, mat(null, 0x555555), 0, 0.22, 0, g);
    if (i % 2 === 0) cyl(0.02, 0.02, 1.55, 8, amarelo, -sx * 0.45, 1.23, -0.22, g);
    for (const dx of [-0.21, 0.21]) lugares.push(new THREE.Vector3(sx * 0.78 + dx, 0, z));
  }
  // luzes no teto
  const fluo = mat(null, 0x000000, { emissive: 0xf0fff0, ei: 1, solo: 1 });
  for (let z = -5; z <= 5; z += 2) box(0.18, 0.03, 1.4, fluo, 0, Hh - 0.02, z, int, false);
  const luzes = [];
  for (const z of [3.5, 0, -3.5]) { const l = new THREE.PointLight(0xd8f0c8, 6, 6, 1.3); l.position.set(0, 2.1, z); int.add(l); luzes.push(l); }
  luzes[1].castShadow = true; luzes[1].shadow.mapSize.set(1024, 1024); luzes[1].shadow.bias = -0.003;
  const hemi = new THREE.HemisphereLight(noite ? 0x6070b0 : 0xffa070, 0x201010, 0.55); cena.add(hemi);
  if (noite) cena.fog.color.set(0x04050c);

  // passageiros
  const gente = [];
  lugares.forEach((pos, i) => {
    if (R() < 0.3) return;
    const b = criaBoneco({ pele: PELES[(R() * PELES.length) | 0], cabelo: CABELOS[(R() * CABELOS.length) | 0], camisa: ROUPAS[(R() * ROUPAS.length) | 0], calca: ROUPAS[(R() * ROUPAS.length) | 0], barba: R() < 0.4, seed: 100 + i, largura: 0.9 + R() * 0.3, barriga: R() < 0.3 ? 1.2 : 0, careca: R() < 0.12, bone: R() < 0.15 ? 0x202a40 : null, mangaLonga: R() < 0.5 });
    b.position.set(pos.x, 0, pos.z + 0.05); int.add(b);
    const olhar = R() < 0.5 ? (pos.x > 0 ? -0.9 : 0.9) * (0.5 + R() * 0.5) : (R() - 0.5) * 0.4;
    gente.push({ b, sentado: true, olhar, cair: R() * 0.35, fase: R() * 6 });
  });
  // em pé no corredor
  for (const [z, ry] of [[-0.4, -0.5], [-1.8, 2.6], [-3.4, 1.2]]) {
    const b = criaBoneco({ pele: PELES[(R() * PELES.length) | 0], cabelo: CABELOS[(R() * CABELOS.length) | 0], camisa: ROUPAS[(R() * ROUPAS.length) | 0], calca: ROUPAS[(R() * ROUPAS.length) | 0], barba: R() < 0.5, seed: 200 + z * 10, mangaLonga: true });
    b.position.set((R() - 0.5) * 0.3, 0, z); b.rotation.y = ry; int.add(b);
    gente.push({ b, sentado: false, olhar: (R() - 0.5) * 0.6, cair: 0.15, fase: R() * 6, braco: R() < 0.6 ? "d" : "e" });
  }
  // o trabalhador, em pé segurando a barra
  const bon = criaBoneco({ camisa: 0x2e3e5a, calca: 0x2a2f3a, mangaLonga: true, seed: 4 });
  const moch = esfera(0.17, 8, 6, mat(null, 0x1a1a1a), 0, 0.3, -0.19, null, [1, 1.3, 0.6]); bon.userData.J.coluna.add(moch);
  bon.position.set(0.12, 0, 2.2); bon.rotation.y = 1.15; int.add(bon);
  return { cena, int, gente, bon, luzes, fluo, hemi, noite };
}

function falha(u) {
  if (u < 8.6) return 1;
  const k = Math.floor(u * 24); const r = Math.abs(Math.sin(k * 78.233) * 43758.5453 % 1);
  if (u > 10.2) return u > 11.3 ? 0.12 : 0.35 + 0.1 * Math.sin(u * 50);
  return r > 0.55 ? 0.08 : 1;
}

export function quadroOnibus(B, u, cam) {
  const f = falha(u);
  const nf = B.noite ? 0.6 : 1; B.fluo.emissiveIntensity = f * nf; B.luzes.forEach((l) => (l.intensity = 7 * f * nf)); B.hemi.intensity = (0.2 + 0.35 * f) * nf;
  B.int.userData["fora1"].offset.x = u * 0.22; B.int.userData["fora-1"].offset.x = -u * 0.22;
  const bal = Math.sin(u * 1.4) * 0.012 + Math.sin(u * 3.7) * 0.004 + (Math.sin(u * 0.9) > 0.97 ? 0.01 : 0);
  B.int.rotation.z = bal;
  cam.position.set(0.05 + Math.sin(u * 1.1) * 0.02, 1.62 + Math.sin(u * 7) * 0.004, 5.2);
  const encara = seg(u, 9.4, 10.0);
  cam.updateMatrixWorld();
  const camW = cam.position.clone();
  B.gente.forEach((g, i) => {
    let p = g.sentado ? pose({ ...SENTADO, cx: 0.05 + g.cair * 0.4, px: 0.15 + g.cair, py: g.olhar, beX: -0.45, bdX: -0.45, ceX: -0.9, cdX: -0.9, beZ: 0.05, bdZ: -0.05 })
      : soma(parado(u, 0.6, g.fase), g.braco === "d" ? { bdX: -2.9, bdZ: 0.15, cdX: -0.2 } : { beX: -2.9, beZ: -0.15, ceX: -0.2 });
    p.cz = (p.cz || 0) - bal * 2.5 * (1 + (i % 3) * 0.3);
    // virar para a câmera
    const head = new THREE.Vector3(); g.b.getWorldPosition(head);
    const alvo = Math.atan2(camW.x - head.x, camW.z - head.z) - g.b.rotation.y;
    const al = Math.atan2(Math.sin(alvo), Math.cos(alvo));
    const e = clamp(encara * 1.25 - (i % 5) * 0.06);
    p.py = lerp(p.py, clamp(al * 0.6, -1.2, 1.2), e); p.cy = lerp(p.cy, clamp(al * 0.4, -0.8, 0.8), e);
    p.px = lerp(p.px, -0.08, e);
    aplica(g.b, p);
    olhos(g.b, e > 0.5 ? "vidrado" : (u + g.fase) % 4.3 < 0.13 ? "fechado" : "meio");
  });
  // trabalhador: balança, quase dorme em pé; no fim também encara
  let p = soma(parado(u, 0.9), { bdX: -2.95, bdZ: 0.1, cdX: -0.15 });
  p.cz = -bal * 3; p.px = 0.25 + Math.sin(u * 0.8) * 0.08 + seg(u, 3, 6) * 0.15;
  const e = seg(u, 10.0, 10.6);
  const head = new THREE.Vector3(); B.bon.getWorldPosition(head);
  const al = Math.atan2(camW.x - head.x, camW.z - head.z) - B.bon.rotation.y;
  p.py = lerp(0, al * 0.7, e); p.cy = lerp(0, al * 0.3, e); p.px = lerp(p.px, -0.05, e);
  aplica(B.bon, p);
  olhos(B.bon, e > 0.5 ? "vidrado" : u > 4 && u < 7 ? (Math.floor(u * 2) % 3 ? "fechado" : "meio") : "meio");

  cam.fov = lerp(64, 46, ease(u / 11)); cam.updateProjectionMatrix();
  cam.lookAt(lerp(0, 0.1, ease(u / 11)), lerp(1.3, 1.55, ease(u / 11)), 0.0);
}
function soma(a, d) { const r = { ...a }; for (const k in d) r[k] = d[k]; return r; }
