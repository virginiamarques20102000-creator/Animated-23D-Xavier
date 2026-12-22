// Sala do DOUTOR EMO para o vídeo da MANGA: a MESMA sala/doutor do xixi (criaSalaEmo) com a paleta nova
// verde-manga + laranja (op.manga). O doutor (criaEmo) NÃO muda.
import * as THREE from "three";
import { mat, tex, noise, stains, rng, box, cyl, esfera } from "../../ps1b/src/motor.js";
import { criaDoutorLowPoly } from "../../equipe/corpo/doutor.js";
const pix = (t) => { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; };
function xadrez(n = 8, a = "#f4f0f8", b = "#18121e", px = 8) {
  const t = tex(n * px, n * px, (g) => { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { g.fillStyle = (x + y) % 2 ? b : a; g.fillRect(x * px, y * px, px, px); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return pix(t);
}
// ---------- sala do doutor: emo + medicina ----------
export function criaSalaEmo(op = {}) {
  const N = op.natal, X = op.xixi, MG = op.manga; const cena = new THREE.Scene(); const fundoC = MG ? 0x14200a : X ? 0x041816 : N ? 0x06140c : 0x140a1e; cena.background = new THREE.Color(fundoC); cena.fog = new THREE.Fog(fundoC, 6, 14);
  const R = rng(4300);
  const parede = mat(pix(tex(32, 32, (g) => { noise(g, 32, 32, MG ? [60, 92, 30] : X ? [26, 74, 70] : N ? [22, 54, 36] : [58, 30, 78], 8, 4301, 2); g.fillStyle = MG ? "rgba(255,140,20,0.5)" : X ? "rgba(200,170,20,0.45)" : N ? "rgba(90,10,20,0.6)" : "rgba(20,8,30,0.55)"; for (let x = 0; x < 32; x += 8) g.fillRect(x, 0, 2, 32); stains(g, 32, 32, "rgb(30,10,40)", 10, 4302, 0.5); })), 0xffffff);
  parede.map.wrapS = parede.map.wrapT = THREE.RepeatWrapping; parede.map.repeat.set(4, 2);
  const piso = xadrez(8, "#ece6f0", "#120c16", 8); piso.repeat.set(5, 5);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), mat(piso, 0xffffff)); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), parede); fundo.position.set(0, 2.5, -2.2); fundo.receiveShadow = true; cena.add(fundo);
  for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(8, 5), parede); l.position.set(sx * 3, 2.5, 0); l.rotation.y = -sx * Math.PI / 2; cena.add(l); }
  // rodapé de "azulejo de hospital" verde-água
  const az = pix(tex(16, 16, (g) => { g.fillStyle = MG ? "#ffb040" : "#7ac8b8"; g.fillRect(0, 0, 16, 16); g.fillStyle = MG ? "#a85a10" : "#3a7a70"; g.fillRect(0, 15, 16, 1); g.fillRect(15, 0, 1, 16); })); az.wrapS = az.wrapT = THREE.RepeatWrapping; az.repeat.set(24, 2);
  box(12, 0.9, 0.04, mat(az), 0, 0.45, -2.17, cena, false);
  // luzes: roxa ambiente, neon rosa, vela
  cena.add(new THREE.HemisphereLight(MG ? 0xfff0c8 : X ? 0xd8fff0 : N ? 0xffd8a0 : 0xb090ff, MG ? 0x2a3a10 : X ? 0x0a2a24 : N ? 0x0a2412 : 0x301838, 1.0));
  const sol = new THREE.DirectionalLight(N ? 0xfff0d0 : 0xffe8f4, 1.2); sol.position.set(2, 4, 3); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); cena.add(sol);
  const rostoL = new THREE.PointLight(0xf4e8ff, 0.7, 4, 1.5); cena.add(rostoL);
  const neonL = new THREE.PointLight(MG ? 0xff9a1a : X ? 0xffd020 : N ? 0xff2a2a : 0xff3a9a, 2.2, 5, 1.5); neonL.position.set(0.6, 2.6, -1.6); cena.add(neonL);
  // letreiro neon CIÊNCIA EMO + cruz de farmácia rachada
  const letreiro = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.42), new THREE.MeshBasicMaterial({ transparent: true, map: tex(256, 64, (g) => {
    g.font = "bold 34px monospace"; g.textAlign = "center"; g.shadowColor = MG ? "#ff9a1a" : X ? "#ffd020" : "#ff2a90"; g.shadowBlur = 12; g.fillStyle = "#ffd0ec"; g.fillText("CIÊNCIA EMO", 128, 44); g.fillText("CIÊNCIA EMO", 128, 44); }) }));
  letreiro.position.set(0.55, 2.75, -2.15); cena.add(letreiro);
  const cruz = new THREE.Group(); cruz.position.set(-1.75, 2.55, -2.14); cena.add(cruz);
  const neonM = new THREE.MeshBasicMaterial({ color: MG ? 0x9aff40 : X ? 0xffe030 : 0xff4aa8 });
  box(0.42, 0.13, 0.03, neonM, 0, 0, 0, cruz, false); box(0.13, 0.42, 0.03, neonM, 0, 0, 0, cruz, false);
  const racha = box(0.02, 0.24, 0.035, mat(null, 0x140a1e), 0.02, 0.04, 0.005, cruz, false); racha.rotation.z = 0.5;
  // lousa (troca a textura)
  const mold = new THREE.Mesh(new THREE.BoxGeometry(1.36, 0.94, 0.04), mat(null, 0x101012)); mold.position.set(-1.05, 1.6, -2.18); cena.add(mold);
  const quadro = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 0.85), mat(op.quadro, 0xffffff)); quadro.position.set(-1.05, 1.6, -2.155); cena.add(quadro);
  quadro.material = quadro.material.clone(); if (quadro.material.map) quadro.material.map.magFilter = THREE.NearestFilter;
  // pôster de coração partido (anatomia) e raio-x
  const poster = (w, h, x, y, desenho) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat(pix(tex(64, Math.round(64 * h / w), desenho)), 0xffffff)); p.position.set(x, y, -2.16); cena.add(p); return p; };
  poster(0.5, 0.7, 1.55, 1.75, (g) => { g.fillStyle = "#f2e6d0"; g.fillRect(0, 0, 64, 90); g.fillStyle = "#c01838"; g.beginPath(); g.moveTo(32, 66); g.bezierCurveTo(4, 44, 10, 20, 32, 32); g.bezierCurveTo(54, 20, 60, 44, 32, 66); g.fill();
    g.strokeStyle = "#f2e6d0"; g.lineWidth = 3; g.beginPath(); g.moveTo(32, 30); g.lineTo(27, 42); g.lineTo(36, 50); g.lineTo(30, 64); g.stroke(); g.fillStyle = "#3a2030"; g.font = "bold 8px monospace"; g.textAlign = "center"; g.fillText("CORAÇÃO", 32, 12); g.fillText("PARTIDO", 32, 82); });
  const rx = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.6), new THREE.MeshBasicMaterial({ map: pix(tex(48, 58, (g) => { g.fillStyle = "#0c1a26"; g.fillRect(0, 0, 48, 58); g.strokeStyle = "#cfe6ff"; g.lineWidth = 2;
    g.beginPath(); g.arc(24, 14, 8, 0, 7); g.stroke(); g.beginPath(); g.moveTo(24, 22); g.lineTo(24, 46); g.stroke(); for (let k = 0; k < 5; k++) { g.beginPath(); g.moveTo(24, 26 + k * 4); g.quadraticCurveTo(12, 28 + k * 4, 14, 34 + k * 4); g.moveTo(24, 26 + k * 4); g.quadraticCurveTo(36, 28 + k * 4, 34, 34 + k * 4); g.stroke(); } })) }));
  rx.position.set(2.95, 1.7, -0.6); rx.rotation.y = -Math.PI / 2; cena.add(rx);
  // esqueleto com franja emo, encostado na parede da esquerda
  const osso = mat(null, 0xf2ecdc); const esq = new THREE.Group(); esq.position.set(-2.3, 0, -1.4); esq.rotation.y = 0.7; cena.add(esq);
  const cr = esfera(0.12, 10, 8, osso, 0, 1.62, 0, esq, [1, 1.1, 1]); for (const sx of [-1, 1]) esfera(0.03, 6, 4, mat(null, 0x101010), sx * 0.045, 1.64, 0.1, esq);
  const franja = esfera(0.13, 8, 6, mat(null, 0x0a0a0c), -0.03, 1.7, 0.03, esq, [1.1, 0.8, 1.05]); esfera(0.08, 6, 4, mat(null, 0x0a0a0c), 0.05, 1.63, 0.1, esq, [0.6, 1.2, 0.3]);
  esfera(0.04, 5, 4, mat(null, 0x9a40ff), -0.08, 1.76, 0.06, esq, [0.6, 1.4, 0.6]);
  cyl(0.02, 0.02, 0.6, 5, osso, 0, 1.2, 0, esq); for (let k = 0; k < 5; k++) { const c = new THREE.Mesh(new THREE.TorusGeometry(0.1 - k * 0.008, 0.012, 4, 10), osso); c.position.set(0, 1.42 - k * 0.07, 0.02); c.rotation.x = Math.PI / 2; esq.add(c); }
  box(0.22, 0.08, 0.1, osso, 0, 0.88, 0, esq); for (const sx of [-1, 1]) { cyl(0.018, 0.018, 0.75, 5, osso, sx * 0.08, 0.48, 0, esq); const b = cyl(0.015, 0.015, 0.6, 5, osso, sx * 0.16, 1.2, 0, esq); b.rotation.z = sx * 0.15; }
  cyl(0.02, 0.02, 1.7, 5, mat(null, 0x8a8a90), 0, 0.85, -0.12, esq);
  // maca com lençol preto e travesseiro de caveira, soro roxo
  const maca = new THREE.Group(); maca.position.set(2.0, 0, -1.2); maca.rotation.y = -0.25; cena.add(maca);
  const metal = mat(null, 0xb8bcc8);
  for (const [x, z] of [[-0.9, -0.3], [0.9, -0.3], [-0.9, 0.3], [0.9, 0.3]]) cyl(0.02, 0.02, 0.6, 5, metal, x, 0.3, z, maca);
  box(1.9, 0.1, 0.7, mat(null, 0x121014), 0, 0.62, 0, maca); const trav = box(0.45, 0.12, 0.5, mat(pix(tex(16, 16, (g) => { g.fillStyle = "#1a1620"; g.fillRect(0, 0, 16, 16); g.fillStyle = "#e8e0f0"; g.fillRect(5, 4, 6, 5); g.fillRect(6, 9, 4, 2); g.fillStyle = "#1a1620"; g.fillRect(6, 5, 1, 2); g.fillRect(9, 5, 1, 2); })), 0xffffff), -0.65, 0.73, 0, maca);
  const soro = new THREE.Group(); soro.position.set(2.85, 0, -1.7); cena.add(soro); cyl(0.015, 0.015, 1.9, 5, metal, 0, 0.95, 0, soro);
  const bolsa = box(0.16, 0.24, 0.05, mat(null, 0xa040ff, { emissive: 0x401080, transp: true, opacity: 0.85 }), 0.08, 1.75, 0, soro);
  // monitor cardíaco com linha rosa animada
  const mon = new THREE.Group(); mon.position.set(1.15, 0.78 + 0.4, -1.75); cena.add(mon);
  box(0.5, 0.38, 0.3, mat(null, 0x2a2a30), 0, 0, 0, mon);
  const ecgC = document.createElement("canvas"); ecgC.width = 64; ecgC.height = 40; const ecgT = pix(new THREE.CanvasTexture(ecgC));
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.3), new THREE.MeshBasicMaterial({ map: ecgT })); tela.position.z = 0.152; mon.add(tela);
  box(1.6, 0.06, 0.7, mat(null, 0x1c1820), 0.6, 0.78, -1.6, cena); box(1.5, 0.75, 0.05, mat(null, 0x24202a), 0.6, 0.4, -1.92, cena);
  // vidro com rosas pretas, velas, caveira, pílulas
  const pote = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.26, 12), new THREE.MeshStandardMaterial({ color: 0xd0f0ff, transparent: true, opacity: 0.3 })); pote.position.set(0.0, 0.94, -1.55); cena.add(pote);
  for (let k = 0; k < 3; k++) { cyl(0.006, 0.006, 0.2, 4, mat(null, 0x204020), -0.02 + k * 0.02, 1.0, -1.55, cena); esfera(0.03, 6, 5, mat(null, 0x0a0608), -0.02 + k * 0.02, 1.12 + k * 0.02, -1.55, cena); }
  const chamas = [];
  for (const [x, h] of [[-0.25, 0.14], [-0.15, 0.2], [1.38, 0.12]]) { cyl(0.025, 0.025, h, 6, mat(null, 0x111111), x, 0.81 + h / 2, -1.5, cena); chamas.push(esfera(0.014, 5, 4, new THREE.MeshBasicMaterial({ color: 0xffc060 }), x, 0.83 + h, -1.5, cena, [1, 1.8, 1])); }
  const vela = new THREE.PointLight(0xffa040, 0.8, 2.5, 1.5); vela.position.set(-0.2, 1.1, -1.4); cena.add(vela);
  // varal de luzinhas
  const luzinhas = [];
  for (let i = 0; i < 22; i++) { const x = -2.8 + i * 0.27; const y = 3.15 - Math.sin((i / 21) * Math.PI) * 0.35; luzinhas.push(esfera(0.025, 6, 4, new THREE.MeshBasicMaterial({ color: [0xff6ac8, 0xb080ff, 0x80e0ff][i % 3] }), x, y, -2.12, cena)); }
  // o doutor (o MESMO de sempre)
  const dr = criaDoutorLowPoly({ jaleco: true }); cena.add(dr); dr.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return { cena, dr, quadro, rostoL, chamas, luzinhas, ecgC, ecgT, neonL, bolsa, letreiro, natal: !!N, xixi: !!X, manga: !!MG };
}

export function quadroSalaEmo(D, t) {
  D.chamas.forEach((c, i) => (c.scale.y = 1.6 + Math.sin(t * 13 + i * 2) * 0.35));
  D.luzinhas.forEach((l, i) => D.manga ? l.material.color.setHex([0xff9a1a, 0x8ae040, 0xffd040][(i + Math.floor(t * 3)) % 3]).multiplyScalar(0.5 + 0.5 * Math.max(0, Math.sin(t * 3 + i))) : D.xixi ? l.material.color.setHex([0xffe030, 0x40f0d0][(i + Math.floor(t * 3)) % 2]).multiplyScalar(0.5 + 0.5 * Math.max(0, Math.sin(t * 3 + i))) : D.natal ? l.material.color.setHex([0xff2020, 0x20ff50, 0xffc020][(i + Math.floor(t * 3)) % 3]).multiplyScalar(0.5 + 0.5 * Math.max(0, Math.sin(t * 3 + i))) : l.material.color.setHSL((((i * 0.13 + t * 0.15) % 1) + 1) % 1, 0.8, 0.5 + 0.25 * Math.max(0, Math.sin(t * 3 + i))));
  D.neonL.intensity = 2.0 + (Math.sin(t * 37) > 0.93 ? -1.4 : 0);
  const g = D.ecgC.getContext("2d"); g.fillStyle = "#06120c"; g.fillRect(0, 0, 64, 40); g.fillStyle = "#ff4aa8";
  for (let x = 0; x < 64; x++) { const u = (x / 64) * 2 + t * 1.3; const f = u % 1; const y = f > 0.4 && f < 0.44 ? -12 : f > 0.44 && f < 0.48 ? 8 : f > 0.6 && f < 0.7 ? -3 : 0; g.fillRect(x, 22 + y, 1, 2); }
  g.fillStyle = "#ff9ad0"; g.fillRect(48, 4, 12, 2); D.ecgT.needsUpdate = true;
}
