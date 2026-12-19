// Duas salas novas do vídeo do cocô:
//  - criaCasinha(): dentro do banheiro de madeira do Jurandir (tábuas, privada, papel, luz entrando pela lua
//    da porta, teia de aranha, moscas, luz VERMELHA subindo da privada quando ele olha).
//  - criaConsultorio(): a SALA DO DOUTOR (só o doutor é o mesmo da série): consultório branco limpo como na
//    foto de perfil do canal, com lousa, diploma, pôster de coração partido, prateleira com caveira, mesa,
//    negatoscópio com raio-x de intestino, luz fria. Nada do laboratório roxo do vídeo anterior.
import * as THREE from "three";
import { mat, tex, noise, stains, rng, box, cyl, esfera } from "../../ps1b/src/motor.js";
import { criaEmo } from "../../chiclete/src/emo.js";

export function criaCasinha() {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x100804);
  const madeira = mat(tex(64, 64, (g) => { noise(g, 64, 64, [140, 92, 54], 20, 1801, 1); g.fillStyle = "rgba(40,22,10,0.8)"; for (let x = 0; x < 64; x += 10) g.fillRect(x, 0, 2, 64); stains(g, 64, 64, "rgb(60,40,20)", 20, 1802, 0.4); }), 0xffffff, { double: true });
  madeira.map.wrapS = madeira.map.wrapT = THREE.RepeatWrapping;
  const sala = new THREE.Group(); cena.add(sala);
  box(1.4, 0.05, 1.4, madeira, 0, 0, 0, sala); box(1.4, 0.05, 1.4, madeira, 0, 2.2, 0, sala);
  box(0.05, 2.2, 1.4, madeira, -0.7, 1.1, 0, sala); box(0.05, 2.2, 1.4, madeira, 0.7, 1.1, 0, sala); box(1.4, 2.2, 0.05, madeira, 0, 1.1, -0.7, sala);
  const porta = box(1.4, 2.2, 0.05, madeira, 0, 1.1, 0.7, sala);
  // privada branca
  const louca = mat(null, 0xf2f0ea);
  const priv = new THREE.Group(); priv.position.set(0, 0, -0.3); sala.add(priv);
  cyl(0.16, 0.12, 0.38, 12, louca, 0, 0.19, 0, priv); const borda = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.04, 6, 14), mat(null, 0x3a2a1a)); borda.rotation.x = Math.PI / 2; borda.position.y = 0.4; priv.add(borda);
  box(0.4, 0.4, 0.15, louca, 0, 0.6, -0.27, priv);
  const agua = new THREE.Mesh(new THREE.CircleGeometry(0.15, 12), mat(null, 0x6a90a0, { emissive: 0x102030 })); agua.rotation.x = -Math.PI / 2; agua.position.y = 0.33; priv.add(agua);
  const vermelho = new THREE.PointLight(0xff1020, 0, 2.5, 1.4); vermelho.position.set(0, 0.5, 0.05); priv.add(vermelho);
  // papel higiênico, teia, lâmpada pelada
  const papel = cyl(0.06, 0.06, 0.1, 10, mat(null, 0xfafaf0), 0.55, 0.9, -0.2, sala); papel.rotation.x = Math.PI / 2;
  const teia = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide, map: tex(64, 64, (g) => { g.strokeStyle = "rgba(240,240,240,0.7)"; g.lineWidth = 1; for (let a = 0; a < 7; a++) { g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a / 4) * 90, Math.sin(a / 4) * 90); g.stroke(); } for (let r = 10; r < 64; r += 10) { g.beginPath(); g.arc(0, 0, r, 0, Math.PI / 2); g.stroke(); } }) }));
  teia.position.set(-0.66, 2.12, -0.66); teia.rotation.set(0, Math.PI / 4, Math.PI); sala.add(teia);
  const lamp = esfera(0.05, 6, 5, new THREE.MeshBasicMaterial({ color: 0xffe0a0 }), 0, 1.95, 0, sala);
  cena.add(new THREE.HemisphereLight(0xffd8a0, 0x402010, 0.55));
  const luz = new THREE.PointLight(0xffc880, 1.6, 4, 1.5); luz.position.set(0, 1.9, 0.1); luz.castShadow = true; cena.add(luz);
  const raio = new THREE.SpotLight(0xfff0c0, 2.5, 4, 0.25, 0.6, 1); raio.position.set(0, 1.6, 0.8); raio.target.position.set(0, 0.6, -0.4); cena.add(raio); cena.add(raio.target);
  const rostoL = new THREE.PointLight(0xffe8d0, 0.35, 3, 1.5); cena.add(rostoL);
  const moscas = []; for (let i = 0; i < 5; i++) moscas.push(esfera(0.012, 4, 3, mat(null, 0x080808), 0, 1.5, 0, cena));
  return { cena, priv, vermelho, agua, porta, luz, rostoL, moscas };
}

export function criaConsultorio(op = {}) {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0xeceef2);
  cena.add(new THREE.HemisphereLight(0xffffff, 0xb8bcc8, 1.4));
  const sol = new THREE.DirectionalLight(0xffffff, 1.5); sol.position.set(2, 4, 3); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); cena.add(sol);
  const rostoL = new THREE.PointLight(0xf4f0ff, 0.5, 4, 1.5); cena.add(rostoL);
  const parede = mat(tex(32, 32, (g) => noise(g, 32, 32, [238, 240, 244], 4, 1901, 2)), 0xffffff);
  const piso = mat(tex(64, 64, (g) => { noise(g, 64, 64, [214, 218, 226], 6, 1902, 2); g.fillStyle = "rgba(120,125,140,0.35)"; for (let i = 0; i < 64; i += 16) { g.fillRect(i, 0, 1, 64); g.fillRect(0, i, 64, 1); } }), 0xffffff);
  piso.map.wrapS = piso.map.wrapT = THREE.RepeatWrapping; piso.map.repeat.set(6, 6);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), piso); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), parede); fundo.position.set(0, 2.5, -2.2); fundo.receiveShadow = true; cena.add(fundo);
  for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(8, 5), parede); l.position.set(sx * 3, 2.5, 0); l.rotation.y = -sx * Math.PI / 2; cena.add(l); }
  const rod = new THREE.Mesh(new THREE.BoxGeometry(12, 0.1, 0.03), mat(null, 0xc8ccd6)); rod.position.set(0, 0.05, -2.18); cena.add(rod);
  const quadroP = (w, h, desenho, x, y) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w + 0.06, h + 0.06, 0.03), mat(null, 0x16141a)); m.position.set(x, y, -2.18); cena.add(m);
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat(tex(128, Math.round(128 * h / w), desenho), 0xffffff)); p.position.set(x, y, -2.163); cena.add(p); return p;
  };
  quadroP(0.5, 0.38, (g) => { g.fillStyle = "#f6f2e6"; g.fillRect(0, 0, 128, 98); g.strokeStyle = "#7a20c0"; g.lineWidth = 3; g.strokeRect(6, 6, 116, 86);
    g.fillStyle = "#1a1420"; g.font = "bold 11px monospace"; g.textAlign = "center"; g.fillText("DIPLOMA", 64, 30); g.font = "9px monospace"; g.fillText("Dr. Emo", 64, 50); g.fillText("Ciência Emo", 64, 64);
    g.fillStyle = "#c01830"; g.beginPath(); g.arc(98, 80, 7, 0, 7); g.fill(); }, 0.75, 2.0);
  quadroP(0.45, 0.62, (g) => { g.fillStyle = "#121016"; g.fillRect(0, 0, 128, 177); g.fillStyle = "#ff3d8e";
    g.beginPath(); g.moveTo(64, 120); g.bezierCurveTo(10, 80, 20, 40, 64, 62); g.bezierCurveTo(108, 40, 118, 80, 64, 120); g.fill();
    g.strokeStyle = "#121016"; g.lineWidth = 4; g.beginPath(); g.moveTo(64, 60); g.lineTo(56, 78); g.lineTo(70, 92); g.lineTo(60, 120); g.stroke();
    g.fillStyle = "#e8e4ee"; g.font = "bold 14px monospace"; g.textAlign = "center"; g.fillText("XOXO", 64, 160); }, 1.5, 1.75);
  // lousa (troca a textura: bumbum / tabela)
  const mold = new THREE.Mesh(new THREE.BoxGeometry(1.36, 0.94, 0.04), mat(null, 0x8a6a4a)); mold.position.set(-1.05, 1.6, -2.18); cena.add(mold);
  const quadro = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 0.85), mat(op.quadro, 0xffffff)); quadro.position.set(-1.05, 1.6, -2.155); cena.add(quadro);
  quadro.material = quadro.material.clone(); if (quadro.material.map) quadro.material.map.magFilter = THREE.NearestFilter;
  // negatoscópio com raio-x de intestino
  const neg = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.6), new THREE.MeshBasicMaterial({ map: tex(64, 78, (g) => { g.fillStyle = "#1a2a3a"; g.fillRect(0, 0, 64, 78); g.strokeStyle = "#cfe6ff"; g.lineWidth = 5;
    g.beginPath(); g.moveTo(14, 60); g.lineTo(14, 18); g.lineTo(50, 18); g.lineTo(50, 60); g.stroke(); g.lineWidth = 2; g.beginPath(); for (let k = 0; k < 6; k++) { g.moveTo(22, 26 + k * 5); g.bezierCurveTo(30, 22 + k * 5, 36, 32 + k * 5, 44, 26 + k * 5); } g.stroke(); }) }));
  neg.position.set(2.95, 1.7, -0.6); neg.rotation.y = -Math.PI / 2; cena.add(neg);
  // prateleira com caveira, livros e um vidro com cubinho de cocô de vombate (souvenir)
  const prat = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.03, 0.22), mat(null, 0x1a181e)); prat.position.set(0.85, 1.32, -2.08); cena.add(prat);
  const cav = esfera(0.07, 8, 6, mat(null, 0xf0ece4), 0.55, 1.41, -2.05, cena); for (const sx of [-1, 1]) esfera(0.018, 5, 4, mat(null, 0x101010), 0.55 + sx * 0.025, 1.42, -1.99, cena);
  [[0x7a20c0, 0.8], [0x101014, 0.85], [0xc01830, 0.9]].forEach(([c, x]) => box(0.04, 0.2, 0.15, mat(null, c), x, 1.44, -2.08, cena));
  const pote = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.16, 10), new THREE.MeshStandardMaterial({ color: 0xd0f0ff, transparent: true, opacity: 0.35 })); pote.position.set(1.12, 1.42, -2.06); cena.add(pote);
  box(0.06, 0.06, 0.06, mat(null, 0x5a3418), 1.12, 1.37, -2.06, cena);
  // mesa do doutor com computador velho e vela preta
  const mesa = box(1.5, 0.06, 0.7, mat(null, 0x22202a), 0.3, 0.78, -1.2, cena); box(1.4, 0.75, 0.05, mat(null, 0x2a2832), 0.3, 0.4, -1.52, cena);
  box(0.42, 0.34, 0.36, mat(null, 0xd8d4c8), 0.75, 1.0, -1.3, cena); box(0.34, 0.26, 0.01, mat(null, 0x30a060, { emissive: 0x104020 }), 0.75, 1.02, -1.115, cena);
  cyl(0.025, 0.025, 0.14, 6, mat(null, 0x111111), -0.2, 0.88, -1.25, cena);
  const chama = esfera(0.014, 5, 4, new THREE.MeshBasicMaterial({ color: 0xffc060 }), -0.2, 0.97, -1.25, cena, [1, 1.8, 1]);
  // o doutor (o MESMO de sempre)
  const dr = criaEmo({ jaleco: true }); cena.add(dr); dr.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return { cena, dr, quadro, rostoL, chama, tela: mesa };
}
