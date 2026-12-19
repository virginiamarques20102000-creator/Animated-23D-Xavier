// Laboratório emo do apresentador (o doutor emo de jaleco): azulejo branco sujo iluminado de roxo, letreiro
// neon "CIÊNCIA EMO", bancada preta com frascos de líquido verde e rosa borbulhando, cérebro no pote,
// caveira, velas, pôster de coração partido, quadro-negro com o desenho do estômago, lâmpada piscando.
import * as THREE from "three";
import { mat, tex, noise, rng } from "../../ps1b/src/motor.js";
import { criaEmo } from "./emo.js";

export function criaLab(op = {}) {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x120818); cena.fog = new THREE.FogExp2(0x120818, 0.05);
  cena.add(new THREE.HemisphereLight(0x9a80c0, 0x201028, 0.55));
  const teto = new THREE.PointLight(0xe8f0ff, 3, 8, 1.6); teto.position.set(0, 2.9, 0.6); teto.castShadow = true; cena.add(teto);
  const roxa = new THREE.PointLight(0xa040ff, 2.2, 7, 1.5); roxa.position.set(-1.8, 2.0, -1.0); cena.add(roxa);
  const verde = new THREE.PointLight(0x60ff60, 0.6, 1.2, 1.5); verde.position.set(0.85, 1.15, 0.5); cena.add(verde);
  const rostoL = new THREE.PointLight(0xf0e8ff, 0.6, 4, 1.5); cena.add(rostoL);
  // azulejos
  const azul = mat(tex(64, 64, (g) => { noise(g, 64, 64, [214, 214, 224], 10, 901, 2); g.fillStyle = "rgba(60,50,80,0.45)"; for (let i = 0; i < 64; i += 16) { g.fillRect(i, 0, 1, 64); g.fillRect(0, i, 64, 1); }
    const R = rng(4); for (let i = 0; i < 14; i++) { g.fillStyle = `rgba(70,60,40,${0.1 + R() * 0.15})`; g.fillRect(R() * 64, R() * 64, 2 + R() * 6, 6 + R() * 18); } }), 0xffffff);
  azul.map.wrapS = azul.map.wrapT = THREE.RepeatWrapping; azul.map.repeat.set(5, 3);
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(8, 4), azul); fundo.position.set(0, 2, -1.6); fundo.receiveShadow = true; cena.add(fundo);
  for (const sx of [-1, 1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(5, 4), azul); p.position.set(sx * 2.6, 2, 0.6); p.rotation.y = -sx * Math.PI / 2; cena.add(p); }
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), mat(tex(32, 32, (g) => { for (let y = 0; y < 32; y += 8) for (let x = 0; x < 32; x += 8) { g.fillStyle = (x + y) / 8 % 2 ? "#1a1420" : "#d8d4e0"; g.fillRect(x, y, 8, 8); } }), 0xffffff));
  chao.material.map.wrapS = chao.material.map.wrapT = THREE.RepeatWrapping; chao.material.map.repeat.set(6, 6); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
  // letreiro neon
  const neon = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.4), new THREE.MeshBasicMaterial({ transparent: true, map: tex(256, 64, (g) => {
    g.clearRect(0, 0, 256, 64); g.font = "bold 34px monospace"; g.textAlign = "center"; g.shadowColor = "#ff3d9a"; g.shadowBlur = 12; g.fillStyle = "#ffd0e8"; g.fillText("CIÊNCIA EMO", 128, 44); g.fillText("CIÊNCIA EMO", 128, 44); }) }));
  neon.position.set(0.1, 2.55, -1.58); cena.add(neon);
  const neonL = new THREE.PointLight(0xff3d9a, 1.2, 2.5, 1.5); neonL.position.set(0.1, 2.5, -1.2); cena.add(neonL);
  // quadro-negro com estômago + "7 ANOS?" riscado
  const quadro = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.75), mat(op.quadro || tex(176, 120, (g) => {
    g.fillStyle = "#1c2420"; g.fillRect(0, 0, 176, 120); g.strokeStyle = "#e8e8d8"; g.lineWidth = 2;
    g.beginPath(); g.moveTo(40, 20); g.bezierCurveTo(30, 60, 50, 100, 90, 95); g.bezierCurveTo(130, 92, 120, 50, 90, 45); g.bezierCurveTo(70, 42, 60, 30, 60, 18); g.stroke();
    g.fillStyle = "#ff7ab8"; g.beginPath(); g.arc(80, 75, 7, 0, 7); g.fill();
    g.beginPath(); g.moveTo(90, 95); g.lineTo(100, 115); g.stroke();
    g.fillStyle = "#e8e8d8"; g.font = "bold 14px monospace"; g.fillText("7 ANOS?", 110, 30); g.strokeStyle = "#ff4040"; g.lineWidth = 3; g.beginPath(); g.moveTo(106, 34); g.lineTo(172, 18); g.stroke();
    g.font = "11px monospace"; g.fillText("sai em", 120, 60); g.fillText("poucos dias", 104, 74); g.fillText(":(", 140, 92);
    g.strokeStyle = "#8a6a4a"; g.lineWidth = 6; g.strokeRect(0, 0, 176, 120); }), 0xffffff));
  quadro.material.map.magFilter = THREE.NearestFilter;
  quadro.position.set(-1.25, 1.65, -1.57); cena.add(quadro);
  // pôster de coração partido
  const poster = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.7), mat(tex(64, 90, (g) => { g.fillStyle = "#121016"; g.fillRect(0, 0, 64, 90); g.fillStyle = "#ff3d8e"; g.beginPath(); g.moveTo(32, 62); g.bezierCurveTo(4, 40, 10, 18, 32, 30); g.bezierCurveTo(54, 18, 60, 40, 32, 62); g.fill(); g.strokeStyle = "#121016"; g.lineWidth = 3; g.beginPath(); g.moveTo(32, 30); g.lineTo(27, 40); g.lineTo(35, 48); g.lineTo(30, 62); g.stroke(); }), 0xffffff));
  poster.position.set(1.35, 1.75, -1.57); cena.add(poster);
  // bancada preta
  const tampo = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.06, 0.7), mat(null, 0x16141a)); tampo.position.set(0, 0.95, 0.55); tampo.castShadow = tampo.receiveShadow = true; cena.add(tampo);
  const base = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.92, 0.6), mat(null, 0x2a2232)); base.position.set(0, 0.46, 0.55); cena.add(base);
  // frascos borbulhantes
  const bolhas = [];
  const frasco = (x, z, cor, h, r) => {
    const vidro = new THREE.MeshStandardMaterial({ color: 0xe8f0ff, transparent: true, opacity: 0.25, roughness: 0.1 });
    const liq = new THREE.MeshStandardMaterial({ color: cor, emissive: cor, emissiveIntensity: 0.9 });
    const v = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.4, r, h, 10), vidro); v.position.set(x, 0.98 + h / 2, z); cena.add(v);
    const l = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.75, r * 0.95, h * 0.5, 10), liq); l.position.set(x, 0.98 + h * 0.25, z); cena.add(l);
    for (let i = 0; i < 5; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(r * 0.15, 5, 4), liq); b.userData = { x, z, y0: 0.98 + h * 0.1, h: h * 0.8, f: i / 5 }; cena.add(b); bolhas.push(b); }
  };
  frasco(0.75, 0.45, 0x50ff50, 0.28, 0.08); frasco(0.95, 0.6, 0xff4aa8, 0.22, 0.07); frasco(-0.85, 0.5, 0x9a50ff, 0.3, 0.07);
  // cérebro no pote, caveira, velas
  const pote = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.26, 12), new THREE.MeshStandardMaterial({ color: 0x80ff90, transparent: true, opacity: 0.35 })); pote.position.set(-0.55, 1.11, 0.62); cena.add(pote);
  const cerebro = new THREE.Mesh(new THREE.SphereGeometry(0.07, 9, 7), mat(tex(16, 16, (g) => { noise(g, 16, 16, [230, 150, 170], 30, 9, 1); }), 0xffffff)); cerebro.scale.set(1.2, 0.85, 1); cerebro.position.set(-0.55, 1.1, 0.62); cena.add(cerebro);
  const cav = new THREE.Mesh(new THREE.SphereGeometry(0.075, 8, 6), mat(null, 0xf0ece0)); cav.position.set(1.05, 1.06, 0.35); cena.add(cav);
  for (const sx of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.02, 5, 4), mat(null, 0x101010)); o.position.set(1.05 + sx * 0.028, 1.07, 0.415); cena.add(o); }
  const chamas = [];
  for (const [x, z] of [[-1.05, 0.4], [-0.95, 0.75]]) { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.16, 6), mat(null, 0x1a1a1a)); v.position.set(x, 1.06, z); cena.add(v);
    const c = new THREE.Mesh(new THREE.SphereGeometry(0.014, 5, 4), new THREE.MeshBasicMaterial({ color: 0xffc060 })); c.scale.set(1, 1.8, 1); c.position.set(x, 1.16, z); cena.add(c); chamas.push(c); }
  // o doutor
  const dr = criaEmo({ jaleco: true }); dr.position.set(0, 0, 0); cena.add(dr);
  dr.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return { cena, dr, teto, rostoL, bolhas, chamas, quadro };
}

export function quadroLab(L, t) {
  // lâmpada fluorescente piscando
  const pisca = Math.sin(t * 37) > 0.93 || (Math.floor(t * 3) % 11 === 0) ? 0.25 : 1;
  L.teto.intensity = 3 * pisca;
  for (const b of L.bolhas) { const f = (t * 0.7 + b.userData.f) % 1; b.position.set(b.userData.x + Math.sin(t * 5 + b.userData.f * 9) * 0.01, b.userData.y0 + f * b.userData.h, b.userData.z); b.scale.setScalar(0.5 + f); }
  L.chamas.forEach((c, i) => (c.scale.y = 1.6 + Math.sin(t * 13 + i * 2) * 0.3));
}
