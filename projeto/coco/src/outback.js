// Cenário NOVO do vídeo do cocô: deserto vermelho da Austrália, de DIA (nada de noite roxa/dreamcore).
// Chão de areia laranja com dunas low poly, morro vermelho gigante no horizonte, eucaliptos de tronco branco,
// moitas de capim espinhento, pedras vermelhas, toca do vombate, trailer velho do Jurandir com mesa de
// camping e balde de beterraba, casinha de madeira (banheiro) com lua na porta, placa "CUIDADO: VOMBATES",
// céu azul forte com nuvens low poly e sol estourado.
import * as THREE from "three";
import { mat, tex, noise, stains, rng, box, cyl, esfera } from "../../ps1b/src/motor.js";
import { criaVombate, criaCoala, criaCanguru, criaPassaro, criaRolo } from "./props.js";

const areia = () => { const t = tex(64, 64, (g) => { noise(g, 64, 64, [214, 112, 58], 22, 1601, 2); stains(g, 64, 64, "rgb(160,60,30)", 40, 1602, 0.35); stains(g, 64, 64, "rgb(240,170,100)", 30, 1603, 0.3); }); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };

export function criaOutback() {
  const cena = new THREE.Scene(); const R = rng(1600);
  cena.fog = new THREE.Fog(0xf0c8a0, 25, 140);
  // céu
  const ct = tex(64, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#1a5ad8"); gr.addColorStop(0.42, "#4a9af0"); gr.addColorStop(0.5, "#f8e0c0"); gr.addColorStop(1, "#f0c090"); g.fillStyle = gr; g.fillRect(0, 0, 64, 256); });
  const ceuM = new THREE.MeshBasicMaterial({ map: ct, side: THREE.BackSide, fog: false });
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(300, 24, 16), ceuM); cena.add(ceu);
  const nuvens = [];
  for (let i = 0; i < 12; i++) {
    const n = new THREE.Group(); const a = R() * Math.PI * 2, d = 120 + R() * 80;
    for (let k = 0; k < 4; k++) esfera(6 + R() * 6, 6, 4, mat(null, 0xffffff, { emissive: 0xb0b8d0, basic: true, fog: false }), k * 7 - 10, R() * 3, R() * 4, n, [1.4, 0.6, 1]);
    n.position.set(Math.cos(a) * d, 40 + R() * 40, Math.sin(a) * d - 40); n.userData.x0 = n.position.x; cena.add(n); nuvens.push(n);
  }
  const sol = esfera(12, 12, 8, new THREE.MeshBasicMaterial({ color: 0xfff6d0, fog: false }), 60, 120, -200, cena);
  // luzes de deserto: sol forte e quente, céu azul por cima, chão laranja refletindo
  cena.add(new THREE.HemisphereLight(0x8ab8ff, 0xd06830, 1.15));
  const luz = new THREE.DirectionalLight(0xfff0d8, 2.6); luz.position.set(8, 14, 6); luz.castShadow = true;
  luz.shadow.mapSize.set(2048, 2048); Object.assign(luz.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 50 }); luz.shadow.bias = -0.0005;
  cena.add(luz); cena.add(luz.target);
  // chão: plano com dunas longe do centro
  const g = new THREE.PlaneGeometry(260, 260, 90, 90); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z); const k = Math.max(0, Math.min(1, (d - 9) / 20)); p.setY(i, k * (Math.sin(x * 0.11) * 2.2 + Math.cos(z * 0.08 + x * 0.03) * 2.6 + (R() - 0.5) * 0.8)); }
  g.computeVertexNormals();
  const at = areia(); at.repeat.set(60, 60);
  const chao = new THREE.Mesh(g, mat(at, 0xffffff)); chao.receiveShadow = true; cena.add(chao);
  // morro vermelho no horizonte
  const morroG = new THREE.CylinderGeometry(1, 1.15, 1, 14, 3); const mp = morroG.attributes.position;
  for (let i = 0; i < mp.count; i++) mp.setXYZ(i, mp.getX(i) * (1 + (R() - 0.5) * 0.08), mp.getY(i), mp.getZ(i) * (1 + (R() - 0.5) * 0.08));
  morroG.computeVertexNormals();
  const morro = new THREE.Mesh(morroG, mat(tex(32, 32, (gg) => { noise(gg, 32, 32, [190, 70, 36], 20, 1604, 2); gg.fillStyle = "rgba(90,20,10,0.4)"; for (let y = 4; y < 32; y += 6) gg.fillRect(0, y, 32, 1); }), 0xffffff));
  morro.scale.set(34, 14, 12); morro.position.set(-25, 6, -95); cena.add(morro);
  // eucaliptos
  const tronco = mat(tex(8, 32, (gg) => { noise(gg, 8, 32, [228, 222, 210], 14, 1605, 1); stains(gg, 8, 32, "rgb(150,140,120)", 8, 1606, 0.4); }), 0xffffff);
  const folha = mat(null, 0x7a9a50), folha2 = mat(null, 0x5a7a40);
  function eucalipto(x, z, h = 4, s = 1) {
    const a = new THREE.Group(); a.position.set(x, 0, z); cena.add(a);
    const t = cyl(0.09 * s, 0.16 * s, h, 7, tronco, 0, h / 2, 0, a); t.rotation.z = (R() - 0.5) * 0.15;
    for (let k = 0; k < 3; k++) { const gl = cyl(0.04 * s, 0.07 * s, h * 0.4, 5, tronco, (k - 1) * 0.35 * s, h * (0.7 + k * 0.08), 0, a); gl.rotation.z = (k - 1) * 0.6; }
    for (let k = 0; k < 7; k++) esfera((0.55 + R() * 0.4) * s, 6, 4, R() < 0.5 ? folha : folha2, (R() - 0.5) * 1.8 * s, h * (0.85 + R() * 0.3), (R() - 0.5) * 1.2 * s, a, [1.3, 0.7, 1.1]);
    return a;
  }
  for (const [x, z, h] of [[-6, -5, 5], [7, -8, 6], [-11, 3, 4.5], [12, 2, 5], [-3, -14, 6.5], [4, -18, 5], [-16, -12, 5], [16, -14, 6]]) eucalipto(x, z, h, 1 + (h - 5) * 0.1);
  // árvore do coala (perto)
  const arvK = eucalipto(-2.6, -1.8, 3.6, 0.9);
  const galho = cyl(0.05, 0.07, 1.3, 6, tronco, 0.45, 2.0, 0, arvK); galho.rotation.z = -1.25;
  const coala = criaCoala(); coala.position.set(-2.6 + 0.75, 2.24, -1.8); cena.add(coala);
  // capim espinhento
  const capins = [];
  const capim = mat(null, 0xa8b048), capim2 = mat(null, 0x889a3a);
  for (let i = 0; i < 160; i++) {
    const x = (R() - 0.5) * 40, z = (R() - 0.5) * 40 - 4; if (Math.abs(x) < 1.6 && z > -3 && z < 5) continue;
    const m = new THREE.Group(); m.position.set(x, 0, z); cena.add(m); capins.push(m);
    for (let k = 0; k < 5; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.35 + R() * 0.2, 3), R() < 0.5 ? capim : capim2); c.position.set((R() - 0.5) * 0.25, 0.15, (R() - 0.5) * 0.25); c.rotation.set((R() - 0.5) * 0.9, 0, (R() - 0.5) * 0.9); c.castShadow = true; m.add(c); }
  }
  // pedras vermelhas
  const pedraM = mat(tex(16, 16, (gg) => noise(gg, 16, 16, [170, 64, 40], 26, 1607, 1)), 0xffffff);
  const pedra = (x, z, s, sy = 0.7) => { const m = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), pedraM); m.scale.set(1.3, sy, 1); m.position.set(x, s * sy * 0.6, z); m.rotation.y = R() * 3; m.castShadow = m.receiveShadow = true; cena.add(m); return m; };
  for (let i = 0; i < 30; i++) { const x = (R() - 0.5) * 36, z = (R() - 0.5) * 36 - 4; if (Math.abs(x) < 2 && z > -3 && z < 6) continue; pedra(x, z, 0.15 + R() * 0.5); }
  const pedraT = pedra(-1.2, 1.2, 0.32, 0.75);                    // pedra do território (cubo em cima)
  const rampa = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.25, 0.9), pedraM); rampa.position.set(2.2, 0.3, 2.6); rampa.rotation.z = 0.28; rampa.castShadow = rampa.receiveShadow = true; cena.add(rampa);
  // toca do vombate
  const toca = new THREE.Mesh(new THREE.SphereGeometry(0.75, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), mat(areia(), 0xe09060)); toca.scale.set(1.2, 0.5, 1); toca.position.set(0.6, 0, -0.6); toca.receiveShadow = true; cena.add(toca);
  const buraco = new THREE.Mesh(new THREE.CircleGeometry(0.28, 10), mat(null, 0x1a0804)); buraco.position.set(0.6, 0.17, -0.02); buraco.rotation.x = -0.25; buraco.scale.set(1.2, 0.8, 1); cena.add(buraco);
  // placa
  const placa = new THREE.Group(); placa.position.set(-1.9, 0, 2.6); placa.rotation.y = 0.5; cena.add(placa);
  cyl(0.03, 0.03, 1.2, 5, mat(null, 0x6a4a2a), 0, 0.6, 0, placa);
  const pt = tex(128, 96, (gg) => { gg.fillStyle = "#f0c020"; gg.beginPath(); gg.moveTo(64, 2); gg.lineTo(126, 48); gg.lineTo(64, 94); gg.lineTo(2, 48); gg.fill(); gg.strokeStyle = "#111"; gg.lineWidth = 4; gg.stroke();
    gg.fillStyle = "#111"; gg.beginPath(); gg.ellipse(60, 52, 22, 13, 0, 0, 7); gg.fill(); gg.beginPath(); gg.ellipse(84, 48, 10, 9, 0, 0, 7); gg.fill(); for (const x of [46, 70]) gg.fillRect(x, 60, 5, 10);
    gg.font = "bold 11px monospace"; gg.textAlign = "center"; gg.fillText("VOMBATES", 64, 30); });
  const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.75, 0.56), mat(pt, 0xffffff, { double: true })); pl.position.y = 1.2; placa.add(pl);
  // trailer velho do Jurandir
  const trailer = new THREE.Group(); trailer.position.set(4.2, 0, -2.4); trailer.rotation.y = -0.5; cena.add(trailer);
  const lata = mat(tex(64, 32, (gg) => { noise(gg, 64, 32, [228, 220, 196], 10, 1608, 2); gg.fillStyle = "#3a8ac0"; gg.fillRect(0, 16, 64, 4); stains(gg, 64, 32, "rgb(150,90,40)", 20, 1609, 0.4); }), 0xffffff);
  const corpoT = box(3.2, 1.7, 1.8, lata, 0, 1.25, 0, trailer);
  esfera(0.9, 10, 6, lata, 0, 2.05, 0, trailer, [1.75, 0.18, 0.98]);
  const vidro = mat(null, 0x203040, { emissive: 0x101820 });
  box(0.7, 0.45, 0.02, vidro, -0.9, 1.45, 0.91, trailer); box(0.5, 0.45, 0.02, vidro, 1.1, 1.45, 0.91, trailer);
  const porta = box(0.55, 1.2, 0.03, mat(null, 0xd8d0b8), 0.25, 1.0, 0.92, trailer);
  for (const x of [-0.8, 0.8]) { const r = cyl(0.32, 0.32, 0.2, 10, mat(null, 0x1a1a1a), x, 0.32, 0.9, trailer); r.rotation.x = Math.PI / 2; }
  box(0.6, 0.3, 0.5, mat(null, 0x6a6a6a), 0.25, 0.15, 1.2, trailer);      // degrau
  // mesa de camping, cadeira de plástico, balde de beterraba
  const mesa = new THREE.Group(); mesa.position.set(2.3, 0, 0.4); mesa.rotation.y = -0.3; cena.add(mesa);
  box(1.0, 0.04, 0.6, mat(null, 0xe0e0e0), 0, 0.72, 0, mesa); for (const [x, z] of [[-0.45, -0.25], [0.45, -0.25], [-0.45, 0.25], [0.45, 0.25]]) cyl(0.015, 0.015, 0.72, 4, mat(null, 0x888888), x, 0.36, z, mesa);
  const balde = new THREE.Group(); balde.position.set(0.2, 0.74, 0); mesa.add(balde);
  const bm = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.12, 0.24, 10, 1, true), mat(null, 0xd03020, { double: true })); bm.position.y = 0.12; balde.add(bm);
  const liq = new THREE.Mesh(new THREE.CircleGeometry(0.14, 10), mat(null, 0x7a0830, { emissive: 0x300010 })); liq.rotation.x = -Math.PI / 2; liq.position.y = 0.2; balde.add(liq);
  for (let k = 0; k < 6; k++) esfera(0.045, 6, 5, mat(null, 0x8a1040, { emissive: 0x200410 }), Math.cos(k) * 0.07, 0.22, Math.sin(k) * 0.07, balde);
  const cadeira = new THREE.Group(); cadeira.position.set(2.3, 0, 1.15); cadeira.rotation.y = Math.PI - 0.3; cena.add(cadeira);
  const plast = mat(null, 0xf0f0e8);
  box(0.48, 0.04, 0.45, plast, 0, 0.45, 0, cadeira); box(0.48, 0.5, 0.04, plast, 0, 0.72, -0.22, cadeira); for (const [x, z] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]]) cyl(0.02, 0.02, 0.45, 4, plast, x, 0.22, z, cadeira);
  // casinha (banheiro) de madeira com lua na porta
  const casinha = new THREE.Group(); casinha.position.set(-4.4, 0, -3.2); casinha.rotation.y = 0.55; cena.add(casinha);
  const madeira = mat(tex(32, 32, (gg) => { noise(gg, 32, 32, [150, 100, 60], 18, 1610, 1); gg.fillStyle = "rgba(50,30,15,0.7)"; for (let x = 0; x < 32; x += 6) gg.fillRect(x, 0, 1, 32); }), 0xffffff);
  const corpoC = new THREE.Group(); casinha.add(corpoC);
  box(1.1, 2.0, 1.1, madeira, 0, 1.0, 0, corpoC);
  const telhado = box(1.35, 0.06, 1.35, mat(null, 0x8a9098), 0, 2.05, 0, corpoC); telhado.rotation.x = 0.12;
  const portaC = new THREE.Group(); portaC.position.set(-0.45, 0, 0.56); corpoC.add(portaC);
  box(0.9, 1.8, 0.04, madeira, 0.45, 0.95, 0, portaC);
  const lua = new THREE.Mesh(new THREE.CircleGeometry(0.09, 10), mat(null, 0x150a04)); lua.position.set(0.45, 1.6, 0.025); portaC.add(lua);
  const luaC = new THREE.Mesh(new THREE.CircleGeometry(0.08, 10), mat(tex(4, 4, (gg) => { gg.fillStyle = "#9a6438"; gg.fillRect(0, 0, 4, 4); }), 0xffffff)); luaC.position.set(0.49, 1.62, 0.026); portaC.add(luaC);
  // vombate
  const vombate = criaVombate(); vombate.visible = false; cena.add(vombate);
  // moscas
  const moscas = []; for (let i = 0; i < 8; i++) { const m = esfera(0.015, 4, 3, mat(null, 0x101010), 0, -10, 0, cena); moscas.push(m); }
  // figurantes: cangurus pulando no fundo, pássaros voando, rolo de capim rolando
  const cangurus = [criaCanguru(), criaCanguru()]; cangurus.forEach((k) => cena.add(k));
  const passaros = Array.from({ length: 6 }, (_, i) => { const p = criaPassaro(i % 3 ? 0xf4f4f4 : 0xe8a0b0); cena.add(p); return p; });
  const rolo = criaRolo(); cena.add(rolo);
  return { cena, capins, cangurus, passaros, rolo, ceu, nuvens, sol, luz, chao, coala, arvK, pedraT, rampa, toca, trailer, porta, mesa, balde, cadeira, casinha, corpoC, portaC, vombate, moscas, placa, morro };
}

export function quadroOutback(O, t) {
  O.capins.forEach((m, i) => (m.rotation.z = Math.sin(t * 2.2 + m.position.x * 0.7) * 0.12));
  O.cangurus.forEach((k, i) => { const v = 1.6, faixa = 30; const x = ((t * v + i * 17) % faixa) - faixa / 2; const fase = t * 1.7 + i * 0.5;
    k.position.set(i ? -x : x, k.userData.pula(fase), i ? -9 : -6.5); k.rotation.y = i ? -Math.PI / 2 : Math.PI / 2; });
  O.passaros.forEach((p, i) => { const a = t * 0.35 + i * 1.05; p.position.set(Math.cos(a) * (7 + i), 5 + Math.sin(t * 0.8 + i) * 0.6 + i * 0.3, -4 + Math.sin(a) * (5 + i * 0.5)); p.rotation.y = -a; p.userData.bate(t + i); });
  { const x = ((t * 1.3) % 24) - 12; O.rolo.position.set(x, 0.25 + Math.abs(Math.sin(t * 4)) * 0.12, 4.5); O.rolo.rotation.z = -t * 5; }
  O.vombate.userData.anima(t, O.vombate.userData.anda || 0);
  O.nuvens.forEach((n, i) => (n.position.x = n.userData.x0 + t * 0.4 * (i % 2 ? 1 : -1)));
  O.coala.userData.respira?.(t);
  O.moscas.forEach((m, i) => { const c = O.corpoC.getWorldPosition(new THREE.Vector3()); m.position.set(c.x + Math.sin(t * (5 + i) + i) * 0.5, 1.4 + Math.sin(t * (7 + i * 0.7)) * 0.4, c.z + Math.cos(t * (6 + i) + i * 2) * 0.5 + 0.6); });
}
