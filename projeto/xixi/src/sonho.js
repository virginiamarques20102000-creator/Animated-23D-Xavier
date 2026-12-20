// Versão 4 (DREAMCORE / psicodélica / nostálgica) dos cenários do vídeo do cocô:
//  - deixaSonho(O): pega o deserto do outback e transforma num deserto de SONHO: areia rosa-lilás, céu de fim de tarde
//    eterno (azul-petróleo -> lilás -> pêssego) com estrelas de dia, lua gigante com anel, olho gigante no horizonte
//    que segue a câmera, portas soltas no meio do nada (com luz saindo), cubos de cocô flutuando e girando,
//    caminho de piso xadrez, piscininha de azulejo com água brilhando, TV de tubo velha chiando na areia,
//    colunas gregas quebradas, folhas das árvores em rosa/ciano, nuvens rosadas.
//  - criaTrono(): o banheiro do vô Jurandir virou um "poolroom": sala infinita de azulejo branco com água
//    rasa brilhando, uma privada sozinha no meio, porta solta, luz de cima, névoa.
//  - criaSalaEmo(): sala do doutor, emo + medicina: paredes roxo-escuras, piso xadrez preto e branco, cruz de
//    farmácia em neon rosa (rachada), letreiro "CIÊNCIA EMO" em neon, esqueleto com franja emo, maca com lençol
//    preto e travesseiro de caveira, soro roxo, monitor cardíaco com batimento rosa, raio-x, pôsteres de anatomia
//    com coração partido, vidro com rosas pretas, velas, varal de luzinhas. O DOUTOR é o MESMO (criaEmo).
import * as THREE from "three";
import { mat, tex, noise, stains, rng, box, cyl, esfera } from "../../ps1b/src/motor.js";
import { criaEmo } from "../../chiclete/src/emo.js";

const pix = (t) => { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; };
function xadrez(n = 8, a = "#f4f0f8", b = "#18121e", px = 8) {
  const t = tex(n * px, n * px, (g) => { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { g.fillStyle = (x + y) % 2 ? b : a; g.fillRect(x * px, y * px, px, px); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return pix(t);
}
function porta(cor = 0xffb0d8) {
  const g = new THREE.Group(); const batente = mat(null, 0xfaf6ff);
  box(0.12, 2.3, 0.14, batente, -0.56, 1.15, 0, g); box(0.12, 2.3, 0.14, batente, 0.56, 1.15, 0, g); box(1.24, 0.12, 0.14, batente, 0, 2.3, 0, g);
  const luz = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 2.24), new THREE.MeshBasicMaterial({ color: 0xfff4d8 })); luz.position.set(0, 1.12, -0.02); g.add(luz);
  const fol = new THREE.Group(); fol.position.set(-0.5, 0, 0.02); g.add(fol);
  box(1.0, 2.22, 0.05, mat(null, cor), 0.5, 1.12, 0, fol); esfera(0.04, 6, 4, mat(null, 0xffd040), 0.88, 1.1, 0.05, fol);
  fol.rotation.y = -0.6; g.userData.folha = fol; return g;
}

export function deixaSonho(O) {
  const { cena } = O; const R = rng(4100);
  // céu
  O.ceu.material.map = pix(tex(32, 128, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 128);
    gr.addColorStop(0, "#1c1a5a"); gr.addColorStop(0.22, "#4a3a9a"); gr.addColorStop(0.38, "#b064c8"); gr.addColorStop(0.47, "#ff9ac0"); gr.addColorStop(0.52, "#ffd8b0"); gr.addColorStop(1, "#ffc8d8");
    g.fillStyle = gr; g.fillRect(0, 0, 32, 128); g.fillStyle = "#fff8e0"; for (let i = 0; i < 70; i++) g.fillRect(R() * 32 | 0, R() * 48 | 0, 1, 1);
  }));
  cena.fog = new THREE.Fog(0xf0b0d0, 16, 95);
  O.nuvens.forEach((n) => n.traverse((o) => { if (o.isMesh) o.material = mat(null, 0xffd0e8, { emissive: 0xc080b0, basic: true, fog: false }); }));
  O.sol.material.color.setHex(0xfff0c0); O.sol.scale.setScalar(1.6);
  // chão rosa-lilás
  const areia = pix(tex(64, 64, (g) => { noise(g, 64, 64, [236, 168, 196], 18, 4101, 2); stains(g, 64, 64, "rgb(190,130,210)", 40, 4102, 0.35); stains(g, 64, 64, "rgb(255,214,200)", 30, 4103, 0.35); }));
  areia.wrapS = areia.wrapT = THREE.RepeatWrapping; areia.repeat.set(60, 60); O.chao.material = mat(areia, 0xffffff);
  O.toca.material = mat(null, 0xe0a0c8); O.morro.material = mat(null, 0xa070d0, { emissive: 0x301050 }); O.morro.scale.multiplyScalar(1.15);
  // luzes de sonho: céu lilás, chão rosa
  cena.children.filter((o) => o.isHemisphereLight).forEach((h) => { h.color.setHex(0xc0b0ff); h.groundColor.setHex(0xff90b0); h.intensity = 1.35; });
  O.luz.color.setHex(0xffe0d0);
  // folhas e capim
  const rosa = mat(null, 0xff8ac8, { emissive: 0x401030 }), ciano = mat(null, 0x8ae0ff, { emissive: 0x103040 }), lil = mat(null, 0xc8a0ff);
  cena.traverse((o) => { if (!o.isMesh || !o.material?.color) return; const c = o.material.color.getHex();
    if (c === 0x7a9a50) o.material = rosa; else if (c === 0x5a7a40) o.material = ciano; else if (c === 0xa8b048) o.material = lil; else if (c === 0x889a3a) o.material = rosa; });
  // lua gigante com anel
  const lua = esfera(26, 20, 14, mat(pix(tex(32, 32, (g) => { noise(g, 32, 32, [236, 232, 255], 14, 4104, 1); stains(g, 32, 32, "rgb(190,180,230)", 12, 4105, 0.6); })), 0xffffff, { basic: true, fog: false }), -120, 95, -230, cena);
  const anel = new THREE.Mesh(new THREE.RingGeometry(34, 46, 40), mat(null, 0xffc8f0, { basic: true, fog: false, double: true, transp: true, opacity: 0.7 })); anel.position.copy(lua.position); anel.rotation.set(1.2, 0.3, 0.2); cena.add(anel);
  // olho gigante no horizonte (segue a câmera)
  const olho = new THREE.Group(); olho.position.set(38, 14, -110); cena.add(olho);
  esfera(9, 22, 16, mat(null, 0xfff8f0, { basic: true, fog: false }), 0, 0, 0, olho);
  const iris = new THREE.Group(); olho.add(iris);
  esfera(4.6, 18, 12, mat(null, 0x40c8d0, { basic: true, fog: false }), 0, 0, 7.6, iris, [1, 1, 0.35]); esfera(2.2, 14, 10, mat(null, 0x080408, { basic: true, fog: false }), 0, 0, 8.9, iris, [1, 1, 0.3]);
  const palp = esfera(9.6, 22, 16, mat(null, 0xd070a0, { basic: true, fog: false }), 0, 0, 0, olho); palp.scale.set(1.02, 0.02, 1.02);
  // portas soltas, cubos flutuando, colunas, TV, piscina, caminho xadrez
  const portas = [[-3.4, -5.4, 0.4, 0xffb0d8], [5.8, -6.5, -0.5, 0x9ad8ff], [-8.5, -11, 0.9, 0xfff0a0], [9, 3.5, -1.3, 0xc8a0ff]].map(([x, z, r, c]) => { const p = porta(c); p.position.set(x, 0, z); p.rotation.y = r; cena.add(p); return p; });
  const marrom = mat(null, 0x6a3a1a, { emissive: 0x200c04 });
  const flutua = Array.from({ length: 14 }, (_, i) => { const m = box(1, 1, 1, marrom, 0, 0, 0, cena); m.scale.setScalar(0.4 + R() * 0.7);
    const a = R() * 6.28, d = 6 + R() * 14; m.userData = { x: Math.cos(a) * d, z: Math.sin(a) * d - 6, y: 2.5 + R() * 6, f: R() * 6 }; return m; });
  const marmore = mat(null, 0xf8eef8);
  for (const [x, z, h] of [[-6.5, -3, 2.6], [-7.6, -3.4, 1.2], [6.8, -2.2, 3.1], [7.9, -1.5, 0.9], [-2, -9, 2]]) { cyl(0.26, 0.3, h, 10, marmore, x, h / 2, z, cena); box(0.75, 0.16, 0.75, marmore, x, h + 0.08, z, cena); box(0.8, 0.14, 0.8, marmore, x, 0.07, z, cena); }
  const tv = new THREE.Group(); tv.position.set(-2.9, 0, 1.6); tv.rotation.set(0, 0.7, 0.1); cena.add(tv);
  box(0.62, 0.5, 0.5, mat(null, 0xd8d0c0), 0, 0.25, 0, tv);
  const chiado = [0, 1, 2].map((s) => pix(tex(32, 24, (g) => { const r = rng(4200 + s); for (let y = 0; y < 24; y++) for (let x = 0; x < 32; x++) { const v = r() * 255 | 0; g.fillStyle = `rgb(${v},${v},${v + 20})`; g.fillRect(x, y, 1, 1); } })));
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.46, 0.36), new THREE.MeshBasicMaterial({ map: chiado[0] })); tela.position.set(0, 0.27, 0.252); tv.add(tela);
  const pisc = new THREE.Group(); pisc.position.set(3.4, 0, 4.4); cena.add(pisc);
  const azulejo = pix(tex(16, 16, (g) => { g.fillStyle = "#e8f8ff"; g.fillRect(0, 0, 16, 16); g.fillStyle = "#9ad0e8"; g.fillRect(0, 15, 16, 1); g.fillRect(15, 0, 1, 16); })); azulejo.wrapS = azulejo.wrapT = THREE.RepeatWrapping; azulejo.repeat.set(8, 2);
  box(3.2, 0.3, 0.2, mat(azulejo), 0, 0.15, -1.1, pisc); box(3.2, 0.3, 0.2, mat(azulejo), 0, 0.15, 1.1, pisc); box(0.2, 0.3, 2.4, mat(azulejo), -1.6, 0.15, 0, pisc); box(0.2, 0.3, 2.4, mat(azulejo), 1.6, 0.15, 0, pisc);
  const agua = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 2.0), mat(null, 0x50e8ff, { emissive: 0x20a0c0, transp: true, opacity: 0.85 })); agua.rotation.x = -Math.PI / 2; agua.position.y = 0.2; pisc.add(agua);
  const cam1 = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 70), mat(xadrez(2), 0xffffff)); cam1.material = cam1.material.clone(); cam1.material.map = xadrez(2); cam1.material.map.repeat.set(2, 88);
  cam1.rotation.set(-Math.PI / 2, 0, 0.18); cam1.position.set(-0.2, 0.012, -30); cam1.receiveShadow = true; cena.add(cam1);
  // casinha do banheiro: pintada de lilás e azulejo
  O.corpoC.traverse((o) => { if (o.isMesh && o.material.map) o.material = mat(null, 0xc8a0ff); });
  O.portaC.traverse((o) => { if (o.isMesh && o.geometry.type === "BoxGeometry") o.material = mat(null, 0xff8ac8); });
  // trailer pastel
  O.trailer.traverse((o) => { if (o.isMesh && o.material.map) o.material = mat(null, 0xd0f4ff); });
  // arco-íris de verdade (faixas) atrás do morro
  const arco = new THREE.Group(); arco.position.set(-30, -4, -120); cena.add(arco);
  ["#ff5a7a", "#ffa050", "#ffe060", "#70e070", "#60c0ff", "#a070ff"].forEach((c, i) => { const r = new THREE.Mesh(new THREE.TorusGeometry(44 - i * 2.2, 1.1, 4, 40, Math.PI), mat(null, new THREE.Color(c).getHex(), { basic: true, fog: false, transp: true, opacity: 0.55 })); arco.add(r); });
  Object.assign(O, { lua, olho, iris, palp, portas, flutua, tv, tela, chiado, piscina: pisc, agua });
}

export function quadroSonho(O, t, cam) {
  O.flutua.forEach((m, i) => { const u = m.userData; m.position.set(u.x + Math.sin(t * 0.3 + u.f) * 0.6, u.y + Math.sin(t * 0.8 + u.f) * 0.5, u.z); m.rotation.set(t * 0.4 + u.f, t * 0.6 + i, 0); });
  if (cam) { O.iris.lookAt(cam.position); O.iris.rotateY(0); }
  const pisca = (t % 4.3) < 0.18 ? 1 - Math.abs(((t % 4.3) / 0.18) * 2 - 1) : 0; O.palp.scale.y = 0.02 + pisca * 1.0;
  O.tela.material.map = O.chiado[Math.floor(t * 15) % 3];
  O.portas.forEach((p, i) => (p.userData.folha.rotation.y = -0.6 - Math.sin(t * 0.7 + i) * 0.35));
  O.agua.material.emissive.setHSL(0.52 + Math.sin(t) * 0.04, 0.8, 0.3);
}

// ---------- o "trono" do vô: poolroom de azulejo ----------
export function criaTrono() {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0xd8f0f4); cena.fog = new THREE.Fog(0xd8f0f4, 4, 22);
  const az = pix(tex(16, 16, (g) => { g.fillStyle = "#f6fbfc"; g.fillRect(0, 0, 16, 16); g.fillStyle = "#a8c8d0"; g.fillRect(0, 15, 16, 1); g.fillRect(15, 0, 1, 16); })); az.wrapS = az.wrapT = THREE.RepeatWrapping;
  const azM = (rx, ry) => { const t = az.clone(); t.needsUpdate = true; t.repeat.set(rx, ry); return mat(t, 0xffffff, { double: true }); };
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), azM(80, 80)); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
  // paredes com arcos (corredores infinitos)
  for (const [x, z, ry] of [[0, -6, 0], [-6, 0, Math.PI / 2], [6, 0, -Math.PI / 2]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), azM(24, 10)); p.position.set(x, 2.5, z); p.rotation.y = ry; cena.add(p);
    for (const k of [-3, 0, 3]) { const a = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 2.6), new THREE.MeshBasicMaterial({ color: 0x182830 })); a.position.set(x + (ry ? 0 : k), 1.3, z + (ry ? k : 0)); a.rotation.y = ry; a.translateZ(0.01); cena.add(a); } }
  const teto = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), azM(24, 24)); teto.rotation.x = Math.PI / 2; teto.position.y = 5; cena.add(teto);
  const agua = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), mat(null, 0x7ae0f0, { transp: true, opacity: 0.35, emissive: 0x2a8090, solo: 1 })); agua.rotation.x = -Math.PI / 2; agua.position.y = 0.05; cena.add(agua);
  // privada sozinha no meio, num degrauzinho xadrez
  const deg = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.12, 1.4), mat(xadrez(4, "#ffffff", "#ff7ab8", 4))); deg.position.set(0, 0.06, -0.3); deg.receiveShadow = true; cena.add(deg);
  const louca = mat(null, 0xfafafa);
  const priv = new THREE.Group(); priv.position.set(0, 0.12, -0.3); cena.add(priv);
  cyl(0.16, 0.12, 0.38, 14, louca, 0, 0.19, 0, priv); const borda = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.04, 8, 18), mat(null, 0xff8ac8)); borda.rotation.x = Math.PI / 2; borda.position.y = 0.4; priv.add(borda);
  box(0.4, 0.4, 0.15, louca, 0, 0.6, -0.27, priv);
  const vermelho = new THREE.PointLight(0xff1030, 0, 3, 1.3); vermelho.position.set(0, 0.5, 0.05); priv.add(vermelho);
  // porta solta atrás e rolo de papel flutuando
  const pt = porta(0xff8ac8); pt.position.set(1.6, 0, -2.2); pt.rotation.y = -0.4; cena.add(pt);
  const papel = cyl(0.07, 0.07, 0.11, 12, mat(null, 0xffffff), -0.7, 1.3, -0.5, cena); papel.rotation.x = Math.PI / 2;
  cena.add(new THREE.HemisphereLight(0xffffff, 0x80d0e0, 1.0));
  const luz = new THREE.SpotLight(0xfff4e0, 6, 9, 0.45, 0.5, 1); luz.position.set(0, 4.6, 0.4); luz.target.position.set(0, 0, -0.3); luz.castShadow = true; cena.add(luz); cena.add(luz.target);
  const rostoL = new THREE.PointLight(0xffe8d0, 0.35, 3, 1.5); cena.add(rostoL);
  return { cena, priv, vermelho, agua, papel, porta: pt, luz, rostoL, moscas: [] };
}

// ---------- sala do doutor: emo + medicina ----------
export function criaSalaEmo(op = {}) {
  const N = op.natal, X = op.xixi; const cena = new THREE.Scene(); const fundoC = X ? 0x041816 : N ? 0x06140c : 0x140a1e; cena.background = new THREE.Color(fundoC); cena.fog = new THREE.Fog(fundoC, 6, 14);
  const R = rng(4300);
  const parede = mat(pix(tex(32, 32, (g) => { noise(g, 32, 32, X ? [26, 74, 70] : N ? [22, 54, 36] : [58, 30, 78], 8, 4301, 2); g.fillStyle = X ? "rgba(200,170,20,0.45)" : N ? "rgba(90,10,20,0.6)" : "rgba(20,8,30,0.55)"; for (let x = 0; x < 32; x += 8) g.fillRect(x, 0, 2, 32); stains(g, 32, 32, "rgb(30,10,40)", 10, 4302, 0.5); })), 0xffffff);
  parede.map.wrapS = parede.map.wrapT = THREE.RepeatWrapping; parede.map.repeat.set(4, 2);
  const piso = xadrez(8, "#ece6f0", "#120c16", 8); piso.repeat.set(5, 5);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), mat(piso, 0xffffff)); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), parede); fundo.position.set(0, 2.5, -2.2); fundo.receiveShadow = true; cena.add(fundo);
  for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(8, 5), parede); l.position.set(sx * 3, 2.5, 0); l.rotation.y = -sx * Math.PI / 2; cena.add(l); }
  // rodapé de "azulejo de hospital" verde-água
  const az = pix(tex(16, 16, (g) => { g.fillStyle = "#7ac8b8"; g.fillRect(0, 0, 16, 16); g.fillStyle = "#3a7a70"; g.fillRect(0, 15, 16, 1); g.fillRect(15, 0, 1, 16); })); az.wrapS = az.wrapT = THREE.RepeatWrapping; az.repeat.set(24, 2);
  box(12, 0.9, 0.04, mat(az), 0, 0.45, -2.17, cena, false);
  // luzes: roxa ambiente, neon rosa, vela
  cena.add(new THREE.HemisphereLight(X ? 0xd8fff0 : N ? 0xffd8a0 : 0xb090ff, X ? 0x0a2a24 : N ? 0x0a2412 : 0x301838, 1.0));
  const sol = new THREE.DirectionalLight(N ? 0xfff0d0 : 0xffe8f4, 1.2); sol.position.set(2, 4, 3); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); cena.add(sol);
  const rostoL = new THREE.PointLight(0xf4e8ff, 0.7, 4, 1.5); cena.add(rostoL);
  const neonL = new THREE.PointLight(X ? 0xffd020 : N ? 0xff2a2a : 0xff3a9a, 2.2, 5, 1.5); neonL.position.set(0.6, 2.6, -1.6); cena.add(neonL);
  // letreiro neon CIÊNCIA EMO + cruz de farmácia rachada
  const letreiro = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.42), new THREE.MeshBasicMaterial({ transparent: true, map: tex(256, 64, (g) => {
    g.font = "bold 34px monospace"; g.textAlign = "center"; g.shadowColor = X ? "#ffd020" : "#ff2a90"; g.shadowBlur = 12; g.fillStyle = "#ffd0ec"; g.fillText("CIÊNCIA EMO", 128, 44); g.fillText("CIÊNCIA EMO", 128, 44); }) }));
  letreiro.position.set(0.55, 2.75, -2.15); cena.add(letreiro);
  const cruz = new THREE.Group(); cruz.position.set(-1.75, 2.55, -2.14); cena.add(cruz);
  const neonM = new THREE.MeshBasicMaterial({ color: X ? 0xffe030 : 0xff4aa8 });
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
  const dr = criaEmo({ jaleco: true }); cena.add(dr); dr.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return { cena, dr, quadro, rostoL, chamas, luzinhas, ecgC, ecgT, neonL, bolsa, letreiro, natal: !!N, xixi: !!X };
}

export function quadroSalaEmo(D, t) {
  D.chamas.forEach((c, i) => (c.scale.y = 1.6 + Math.sin(t * 13 + i * 2) * 0.35));
  D.luzinhas.forEach((l, i) => D.xixi ? l.material.color.setHex([0xffe030, 0x40f0d0][(i + Math.floor(t * 3)) % 2]).multiplyScalar(0.5 + 0.5 * Math.max(0, Math.sin(t * 3 + i))) : D.natal ? l.material.color.setHex([0xff2020, 0x20ff50, 0xffc020][(i + Math.floor(t * 3)) % 3]).multiplyScalar(0.5 + 0.5 * Math.max(0, Math.sin(t * 3 + i))) : l.material.color.setHSL((((i * 0.13 + t * 0.15) % 1) + 1) % 1, 0.8, 0.5 + 0.25 * Math.max(0, Math.sin(t * 3 + i))));
  D.neonL.intensity = 2.0 + (Math.sin(t * 37) > 0.93 ? -1.4 : 0);
  const g = D.ecgC.getContext("2d"); g.fillStyle = "#06120c"; g.fillRect(0, 0, 64, 40); g.fillStyle = "#ff4aa8";
  for (let x = 0; x < 64; x++) { const u = (x / 64) * 2 + t * 1.3; const f = u % 1; const y = f > 0.4 && f < 0.44 ? -12 : f > 0.44 && f < 0.48 ? 8 : f > 0.6 && f < 0.7 ? -3 : 0; g.fillRect(x, 22 + y, 1, 2); }
  g.fillStyle = "#ff9ad0"; g.fillRect(48, 4, 12, 2); D.ecgT.needsUpdate = true;
}
