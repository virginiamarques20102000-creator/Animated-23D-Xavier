// Parque de dia, ensolarado (como o da referência): grama, calçada, banco de praça com um rádio velho,
// árvores low poly, prédios brancos e de tijolo ao fundo, poste, grade, banheiro químico azul.
import * as THREE from "three";
import { mat, tex, noise, stains, box, boxM, plane, cyl, esfera, rng, lerp, clamp } from "../../ps1b/src/motor.js";
import { criaBoneco, pose, aplica, olhos, boca, fecharMao, segura } from "../../ps1b/src/boneco.js";

function ceuAzul() {
  const t = tex(256, 128, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, "#2f6fd8"); gr.addColorStop(0.35, "#5a9af0"); gr.addColorStop(0.5, "#a8cdf5"); gr.addColorStop(0.55, "#d8e8f5"); gr.addColorStop(1, "#d8e8f5");
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const R = rng(12);
    for (let i = 0; i < 22; i++) {
      const cx = R() * w, cy = h * (0.12 + R() * 0.3), n = 5 + (R() * 8 | 0);
      for (let j = 0; j < n; j++) { g.fillStyle = `rgba(255,255,255,${0.55 + R() * 0.4})`; const rw = 6 + R() * 14, rh = 2 + R() * 4; g.fillRect(cx + (R() - 0.5) * 24 | 0, cy + (R() - 0.5) * 5 | 0, rw | 0, rh | 0); }
    }
  });
  t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
  return new THREE.Mesh(new THREE.SphereGeometry(300, 24, 12), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false }));
}

function arvore(R, x, z, s = 1) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s);
  cyl(0.12, 0.2, 2.6, 7, mat(tex(16, 32, (k) => noise(k, 16, 32, [92, 70, 50], 30, 40, 2)), 0xffffff), 0, 1.3, 0, g);
  const verdes = [0x3f7a2a, 0x4f8c30, 0x356a24, 0x5a9a38];
  for (let i = 0; i < 6; i++) {
    const geo = new THREE.IcosahedronGeometry(0.9 + R() * 0.5, 1);
    const p = geo.attributes.position;
    for (let j = 0; j < p.count; j++) { const k = 1 + (Math.sin(p.getX(j) * 7 + i) * Math.cos(p.getZ(j) * 5) * 0.12); p.setXYZ(j, p.getX(j) * k, p.getY(j) * k, p.getZ(j) * k); }
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, mat(null, verdes[i % 4])); m.castShadow = true; m.receiveShadow = true;
    m.position.set((R() - 0.5) * 1.6, 2.7 + R() * 1.1, (R() - 0.5) * 1.6); g.add(m);
  }
  return g;
}

function predio(x, z, w, h, d, cor, janela, tijolo = false) {
  const t = tex(64, 64, (g) => {
    noise(g, 64, 64, cor, tijolo ? 26 : 10, x * 7 + 3, 2);
    if (tijolo) { g.fillStyle = "rgba(60,30,20,0.35)"; for (let y = 0; y < 64; y += 4) { g.fillRect(0, y, 64, 1); for (let xx = (y / 4) % 2 * 4; xx < 64; xx += 8) g.fillRect(xx, y, 1, 4); } }
    for (let y = 6; y < 60; y += 16) for (let xx = 6; xx < 60; xx += 16) {
      g.fillStyle = "#2a2a30"; g.fillRect(xx - 1, y - 1, 10, 10);
      g.fillStyle = janela; g.fillRect(xx, y, 8, 8); g.fillStyle = "rgba(255,255,255,0.45)"; g.fillRect(xx, y, 3, 8);
      g.fillStyle = "#e8e8e0"; g.fillRect(xx - 1, y + 9, 10, 2);
    }
  });
  return boxM(w, h, d, mat(t, 0xffffff), x, h / 2, z, null, 4);
}

export function criaParque() {
  const cena = new THREE.Scene();
  cena.background = new THREE.Color(0xa8cdf5);
  cena.fog = new THREE.Fog(0xc8dcf0, 18, 70);
  cena.add(ceuAzul());
  const R = rng(900);

  const grama = mat(tex(64, 64, (g) => { noise(g, 64, 64, [86, 140, 52], 34, 901, 2); stains(g, 64, 64, "rgb(60,100,30)", 40, 902, 0.35); stains(g, 64, 64, "rgb(140,170,70)", 20, 903, 0.25); }, [30, 30]), 0xffffff);
  const chao = plane(120, 120, grama); chao.rotation.x = -Math.PI / 2; cena.add(chao);
  const concreto = mat(tex(32, 32, (g) => { noise(g, 32, 32, [178, 174, 166], 16, 904, 2); g.fillStyle = "rgba(60,60,60,0.5)"; g.fillRect(0, 0, 32, 1); g.fillRect(0, 0, 1, 32); stains(g, 32, 32, "rgb(90,90,80)", 8, 905, 0.25); }, [20, 1]), 0xffffff);
  boxM(60, 0.06, 2.0, concreto, 0, 0.03, 1.6, cena, 2);                 // calçada na frente do banco
  boxM(60, 0.12, 0.18, mat(null, 0x9a968e), 0, 0.06, 2.65, cena, 1);    // meio-fio
  const asf = mat(tex(32, 32, (g) => { noise(g, 32, 32, [70, 72, 76], 14, 906, 2); g.fillStyle = "#e8e0b0"; g.fillRect(0, 15, 12, 2); }, [16, 1]), 0xffffff);
  const rua = plane(60, 5, asf); rua.rotation.x = -Math.PI / 2; rua.position.set(0, 0.01, 5.3); cena.add(rua);

  // banco de praça (ripas de madeira, pés de ferro)
  const banco = new THREE.Group(); cena.add(banco);
  const mad = mat(tex(32, 8, (g) => { noise(g, 32, 8, [150, 96, 52], 26, 907, 1); g.fillStyle = "rgba(60,30,10,0.4)"; g.fillRect(0, 7, 32, 1); }), 0xffffff);
  const ferro = mat(null, 0x2a2e2a);
  for (let i = 0; i < 3; i++) box(2.1, 0.04, 0.11, mad, 0, 0.45, -0.12 + i * 0.13, banco);
  for (let i = 0; i < 2; i++) { const r = box(2.1, 0.1, 0.035, mad, 0, 0.62 + i * 0.15, -0.29, banco); r.rotation.x = -0.15; }
  for (const sx of [-0.95, 0.95]) { box(0.05, 0.45, 0.05, ferro, sx, 0.225, 0.12, banco); box(0.05, 0.85, 0.05, ferro, sx, 0.42, -0.27, banco); box(0.05, 0.05, 0.45, ferro, sx, 0.43, -0.05, banco); }

  // rádio velho em cima do banco
  const radio = new THREE.Group(); radio.position.set(0.62, 0.47, -0.02); radio.rotation.y = -0.35; cena.add(radio);
  const cxRadio = mat(tex(32, 16, (g) => {
    g.fillStyle = "#7a2a1e"; g.fillRect(0, 0, 32, 16); noise(g, 32, 16, [122, 42, 30], 18, 908, 1);
    g.fillStyle = "#c8c0a8"; g.fillRect(2, 2, 15, 12); g.fillStyle = "#3a3028"; for (let y = 3; y < 14; y += 2) for (let x = 3; x < 17; x += 2) g.fillRect(x, y, 1, 1);
    g.fillStyle = "#e8d890"; g.fillRect(19, 3, 11, 4); g.fillStyle = "#a01010"; g.fillRect(23, 3, 1, 4);
    g.fillStyle = "#d8d0c0"; g.fillRect(20, 9, 4, 4); g.fillRect(26, 9, 4, 4);
  }), 0xffffff);
  const corpo = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.2, 0.12), [mat(null, 0x6a2418), mat(null, 0x6a2418), mat(null, 0x6a2418), mat(null, 0x6a2418), cxRadio, mat(null, 0x5a2014)]);
  corpo.position.y = 0.1; corpo.castShadow = true; radio.add(corpo);
  const alca = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.012, 4, 10, Math.PI), ferro); alca.position.y = 0.2; radio.add(alca);
  const antena = cyl(0.004, 0.006, 0.5, 4, mat(null, 0xd0d0d0), 0.13, 0.42, 0, radio); antena.rotation.z = -0.5;

  // árvores, arbustos, poste, grade, prédios
  for (const [x, z, s] of [[-3.2, -2.2, 1.1], [3.4, -3.5, 1.0], [-7, -6, 1.3], [7.5, -7, 1.2], [-1, -9, 1.4], [11, -3, 1.1], [-11, -2.5, 1.2], [4.5, -12, 1.5]]) cena.add(arvore(R, x, z, s));
  for (let i = 0; i < 10; i++) { const b = esfera(0.4 + R() * 0.35, 7, 5, mat(null, [0x3a7428, 0x4a8a30][i % 2]), -12 + i * 2.6 + R(), 0.25, -1.4 - R() * 0.6, cena, [1.3, 0.8, 1]); }
  const poste = new THREE.Group(); poste.position.set(-1.9, 0, 0.6); cena.add(poste);
  cyl(0.05, 0.07, 4.2, 7, mat(null, 0x50565a), 0, 2.1, 0, poste); box(0.18, 0.28, 0.18, mat(null, 0xe8e4d0, { emissive: 0x302810 }), 0, 4.3, 0, poste);
  const grade = mat(null, 0x2a2c30);
  for (let x = -20; x <= 20; x += 0.22) box(0.03, 1.5, 0.03, grade, x, 0.75, -10.5, cena, false);
  box(40, 0.05, 0.05, grade, 0, 1.45, -10.5, cena); box(40, 0.05, 0.05, grade, 0, 0.2, -10.5, cena);
  boxM(40, 0.5, 0.3, mat(tex(16, 16, (g) => noise(g, 16, 16, [190, 186, 178], 12, 909, 2))), 0, 0.25, -10.7, cena, 1);
  cena.add(predio(-9, -17, 8, 9, 6, [236, 236, 230], "#7aa0c8"));
  cena.add(predio(0, -19, 7, 12, 6, [176, 84, 60], "#6a90b8", true));
  cena.add(predio(8.5, -17, 8, 8, 6, [228, 226, 216], "#88aad0"));
  cena.add(predio(16, -20, 6, 14, 6, [214, 220, 226], "#5a80b0"));

  // banheiro químico azul
  const wc = new THREE.Group(); wc.position.set(4.2, 0, 0.4); wc.rotation.y = -0.4; cena.add(wc);
  const azul = mat(tex(16, 32, (g) => { noise(g, 16, 32, [36, 88, 190], 14, 910, 1); g.fillStyle = "rgba(0,0,0,0.25)"; for (let x = 1; x < 16; x += 3) g.fillRect(x, 0, 1, 32); }), 0xffffff);
  boxM(1.15, 2.2, 1.15, azul, 0, 1.1, 0, wc, 1);
  const teto = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.66, 0.16, 12), mat(null, 0xe8ecf0)); teto.position.y = 2.28; teto.castShadow = true; wc.add(teto);
  const portaPiv = new THREE.Group(); portaPiv.position.set(-0.5, 0, 0.585); wc.add(portaPiv);
  const portaTex = mat(tex(32, 64, (g) => {
    noise(g, 32, 64, [40, 96, 200], 10, 911, 1); g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(0, 0, 1, 64); g.fillRect(31, 0, 1, 64);
    g.fillStyle = "#f0f0f0"; g.fillRect(6, 10, 20, 8); g.fillStyle = "#1a3a8a"; g.font = "bold 7px monospace"; g.fillText("WC", 11, 17);
    g.fillStyle = "#30c040"; g.fillRect(22, 30, 6, 3); g.fillStyle = "#202020"; g.fillRect(4, 32, 2, 6);
  }), 0xffffff);
  const porta = box(0.98, 2.0, 0.04, portaTex, 0.49, 1.02, 0, portaPiv); porta.castShadow = true;
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.001), mat(null, 0xffffff)); wc.add(placa);
  const luzWC = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.05, 0.02), mat(null, 0x000000, { emissive: 0xff2020, ei: 2, solo: 1 })); luzWC.position.set(0.22, 1.25, 0.6); wc.add(luzWC);

  // luz do sol
  cena.add(new THREE.HemisphereLight(0xcfe2ff, 0x5a7a3a, 1.25));
  const sol = new THREE.DirectionalLight(0xfff0d6, 2.8); sol.position.set(6, 11, 7); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); const sc = sol.shadow.camera; sc.left = -9; sc.right = 9; sc.top = 9; sc.bottom = -9; sc.near = 1; sc.far = 40; sol.shadow.bias = -0.0006; sol.shadow.normalBias = 0.02;
  cena.add(sol, sol.target);

  // Zé (camisa polo verde, calça cáqui) e a mãe (vestido florido, cabelo comprido)
  const ze = criaBoneco({ camisa: 0x2c5a3c, calca: 0x9a8662, sapato: 0x4a3828, seed: 4, bigode: true, idade: 1, mancha: false });
  ze.position.set(-0.1, 0, -0.05); cena.add(ze);
  const vestido = tex(64, 64, (g) => { noise(g, 64, 64, [196, 90, 120], 10, 912, 2); const RR = rng(913); for (let i = 0; i < 60; i++) { g.fillStyle = ["#f8e8a0", "#ffffff", "#f0a0c0"][i % 3]; const x = RR() * 64, y = RR() * 64; g.fillRect(x, y, 2, 2); g.fillRect(x - 1, y + 1, 1, 1); } });
  const mae = criaBoneco({ camisaTex: vestido, calca: 0xc45a78, sapato: 0x5a2a2a, pele: [176, 124, 92], cabelo: [40, 26, 20], seed: 9, barba: false, bigode: false, idade: 1, largura: 1.05, mancha: false });
  { const cab = mat(tex(16, 16, (g) => noise(g, 16, 16, [40, 26, 20], 22, 914, 1)), 0xffffff);
    const nuca = new THREE.Mesh(new THREE.CapsuleGeometry(0.1, 0.22, 3, 8), cab); nuca.position.set(0, 0.12, -0.06); nuca.scale.set(1.1, 1, 0.6); nuca.castShadow = true; mae.userData.J.pescoco.add(nuca);
    const coque = esfera(0.065, 8, 6, cab, 0, 0.33, -0.08, mae.userData.J.pescoco); }
  // saia do vestido
  { const saia = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.33, 0.55, 10, 1, true), mat(vestido, 0xffffff, { double: true })); saia.position.y = -0.22; saia.castShadow = true; mae.userData.J.quadril.add(saia); }
  mae.position.set(0.2, 0, 1.55); mae.rotation.y = Math.PI; mae.visible = false; cena.add(mae);

  // bola de chiclete, caixa de chiclete, pedacinhos caindo
  const rosa = mat(null, 0xff6fae, { emissive: 0x401020, transp: true, opacity: 0.92, solo: 1 });
  const bola = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), rosa); bola.castShadow = true; bola.visible = false; cena.add(bola);
  const caixa = new THREE.Group(); cena.add(caixa); caixa.visible = false;
  const rotulo = mat(tex(32, 16, (g) => { g.fillStyle = "#ff5aa0"; g.fillRect(0, 0, 32, 16); g.fillStyle = "#ffffff"; g.font = "bold 7px monospace"; g.fillText("CHICLE", 3, 7); g.fillStyle = "#ffe040"; g.fillText("TUTTI", 5, 14); }), 0xffffff);
  const cx = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.09, 0.06), [mat(null, 0xff5aa0), mat(null, 0xff5aa0), mat(null, 0xff8ac0), mat(null, 0xff5aa0), rotulo, rotulo]); cx.castShadow = true; caixa.add(cx);
  const pedacos = []; for (let i = 0; i < 9; i++) { const p = box(0.03, 0.012, 0.02, mat(null, 0xffc0dc), 0, -10, 0, cena); pedacos.push(p); }


  // pedestre (passa na calçada e sente o cheiro)
  const ped = criaBoneco({ camisa: 0xd8a030, calca: 0x2a2c3a, sapato: 0x1a1a1a, pele: [120, 80, 56], cabelo: [20, 16, 14], seed: 13, bigode: false, idade: 1, largura: 1.1, barriga: 1, bone: 0xc02020, mancha: false });
  ped.position.set(-6, 0, 1.7); ped.rotation.y = Math.PI / 2; cena.add(ped);

  // dentro do banheiro químico (cenário separado, longe do parque)
  const dentro = new THREE.Group(); dentro.position.set(40, 0, 0); cena.add(dentro);
  const parAzul = mat(tex(16, 32, (g) => { noise(g, 16, 32, [44, 104, 200], 12, 920, 1); g.fillStyle = "rgba(0,0,0,0.2)"; for (let x = 1; x < 16; x += 3) g.fillRect(x, 0, 1, 32); g.fillStyle = "rgba(20,20,20,0.6)"; g.fillRect(4, 12, 1, 3); g.fillRect(9, 20, 3, 1); }), 0xffffff);
  const sala = new THREE.Mesh(new THREE.BoxGeometry(1.25, 2.3, 1.6), parAzul); sala.material = sala.material.clone(); sala.material.side = THREE.BackSide; sala.position.set(0, 1.15, 0.2); sala.receiveShadow = true; dentro.add(sala);
  const branco = mat(null, 0xe8ecef), preto = mat(null, 0x202020);
  cyl(0.17, 0.2, 0.42, 10, branco, 0, 0.21, -0.25, dentro); const assento = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.035, 5, 12), preto); assento.rotation.x = Math.PI / 2; assento.position.set(0, 0.43, -0.25); dentro.add(assento);
  box(0.42, 0.5, 0.16, branco, 0, 0.7, -0.5, dentro);
  const rolo = cyl(0.05, 0.05, 0.1, 8, mat(null, 0xfafafa), 0.45, 0.8, -0.2, dentro); rolo.rotation.z = Math.PI / 2;
  const lamp = new THREE.PointLight(0xfff0d0, 3, 4, 1.2); lamp.position.set(0, 2.1, 0.2); dentro.add(lamp);
  box(0.4, 0.06, 0.04, mat(null, 0x000000, { emissive: 0xfff4c0, ei: 2, solo: 1 }), 0, 2.27, 0.2, dentro, false);
  // gotas de suor
  const suor = []; for (let i = 0; i < 6; i++) { const g = esfera(0.012, 6, 4, mat(null, 0xa0d8ff, { emissive: 0x204060, transp: true, opacity: 0.85, solo: 1 }), 0, -10, 0, cena, [1, 1.5, 1]); suor.push(g); }

  // nuvem de pum: bolotas verdes transparentes
  const pum = []; for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), mat(null, 0x9ad040, { emissive: 0x2a4a08, transp: true, opacity: 0.6, solo: 1 })); m.visible = false; cena.add(m); pum.push(m); }
  // máscara de chiclete no rosto (fim)
  const mascara = new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 9, 0, Math.PI * 2, 0, Math.PI * 0.62), mat(null, 0xff6fae, { emissive: 0x401020, solo: 1 })); mascara.visible = false; cena.add(mascara);
  return { cena, ze, mae, radio, antena, bola, caixa, pedacos, wc, portaPiv, luzWC, sol, banco, ped, dentro, suor, pum, mascara };
}

export { pose, aplica, olhos, boca, fecharMao, segura };
