// Vídeo do XIXI (Ciência Emo): cenário e personagens NOVOS. Paleta: verde-água de hospital + amarelo xixi.
//  - criaBanheiro(): banheiro de posto de estrada à noite, DREAMCORE: azulejo verde-água encardido até o teto,
//    lâmpada fluorescente piscando com mariposas, 3 mictórios (o da direita TEM CARA e fala), pia com espelho
//    rachado e o RADINHO de pilha na prateleira, cabines com pichação, poça amarela, janelinha alta com o neon
//    do posto, porta solta brilhando no fim do corredor de azulejo infinito, patinhos de borracha flutuando.
//  - criaPosto(): o posto lá fora: cobertura com luz fluorescente, bombas, a carreta do Valdomiro, a lojinha
//    com a porta "BANHEIRO", lua gigante amarela com anel, estrada vazia.
//  - criaValdomiro(): o SEU VALDOMIRO (protagonista): caminhoneiro tiozão de REGATA encardida, barrigão, boné,
//    bigodão, corrente de ouro, rosto estilo FOTO de PS2 com cabeça triangular+quadrada e careta.
//  - criaMictorio(cara), criaRadio(), criaPato(): mictório falante, radinho e o patinho de borracha.
import * as THREE from "three";
import { mat, tex, noise, stains, rng, box, cyl, esfera } from "../../ps1b/src/motor.js";
import { criaBoneco } from "../../ps1b/src/boneco.js";
import { aplicaRostoFoto } from "./rostofoto.js";

const pix = (t) => { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; };

function regata(seed = 9001) {
  return tex(64, 64, (g) => {
    noise(g, 64, 64, [236, 232, 214], 10, seed, 2);
    stains(g, 64, 64, "rgb(214,190,90)", 14, seed + 1, 0.35);                     // manchas amareladas
    g.fillStyle = "rgba(200,170,60,0.5)"; g.beginPath(); g.ellipse(6, 26, 8, 12, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(58, 26, 8, 12, 0, 0, 7); g.fill(); // sovaco
    g.fillStyle = "rgba(150,90,40,0.45)"; g.beginPath(); g.arc(36, 44, 4, 0, 7); g.fill();  // mancha de café
    g.fillStyle = "rgba(120,60,30,0.35)"; for (let i = 0; i < 6; i++) g.fillRect(20 + i * 5, 50 + (i % 2) * 2, 2, 2);
  });
}

export function criaValdomiro() {
  const bon = criaBoneco({ pele: [214, 158, 118], cabelo: [70, 52, 40], camisaTex: regata(), calca: 0x2c3e66, sapato: 0x3a2618,
    seed: 91, barba: false, bigode: false, idade: 1, largura: 1.22, barriga: 1.75, olheira: 0.7, iris: [90, 70, 40], mangaLonga: false, mancha: false, careca: true });
  const J = bon.userData.J;
  aplicaRostoFoto(bon, { pele: [206, 146, 108], cabelo: [70, 50, 38], seed: 91, idade: 1, careta: true, bigode: true, barba: true, iris: [90, 70, 40], olheira: 0.9 });
  // boné de caminhoneiro feito na medida da cabeça "foto" (frente amarela, tela verde-água atrás)
  const bm = mat(null, 0xe8c020), tela = mat(null, 0x3aa090);
  const copa = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), bm); copa.scale.set(0.15, 0.11, 0.155); copa.position.set(0, 0.272, -0.005); J.pescoco.add(copa);
  const tras = new THREE.Mesh(new THREE.SphereGeometry(1.02, 16, 8, Math.PI * 1.15, Math.PI * 0.7, 0.15, Math.PI * 0.35), tela); tras.scale.copy(copa.scale); tras.position.copy(copa.position); J.pescoco.add(tras);
  const aba = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.012, 14, 1, false, -Math.PI / 2, Math.PI), bm); aba.position.set(0, 0.278, 0.12); aba.rotation.x = 0.1; J.pescoco.add(aba);
  const logo = new THREE.Mesh(new THREE.CircleGeometry(0.03, 10), mat(null, 0xc02020)); logo.position.set(0, 0.33, 0.135); logo.rotation.x = -0.6; J.pescoco.add(logo);
  // corrente de ouro e palito de dente
  const ouro = mat(null, 0xe8b020, { emissive: 0x302000 });
  const corrente = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.008, 5, 16), ouro); corrente.position.set(0, 0.02, 0.03); corrente.rotation.x = 1.25; J.pescoco.add(corrente);
  esfera(0.018, 6, 4, ouro, 0, -0.06, 0.08, J.pescoco);
  bon.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return bon;
}

// MICTÓRIO de porcelana; com cara: olhos esbugalhados em cima e a boca no ralo
export function criaMictorio(cara = false) {
  const g = new THREE.Group(); const porc = mat(null, 0xf4f4ee, { emissive: 0x101410 });
  const casca = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.2, 0.72, 16, 1, true, -Math.PI / 2, Math.PI), porc); casca.material = casca.material.clone(); casca.material.side = THREE.DoubleSide; casca.position.set(0, 0.88, 0); g.add(casca);
  box(0.5, 0.08, 0.06, porc, 0, 1.25, -0.02, g); const fundo = box(0.46, 0.74, 0.03, porc, 0, 0.88, -0.02, g);
  const base = cyl(0.21, 0.19, 0.06, 16, porc, 0, 0.53, 0.04, g); base.scale.z = 0.8;
  const agua = new THREE.Mesh(new THREE.CircleGeometry(0.17, 14), mat(null, 0xf0d830, { emissive: 0x403000 })); agua.rotation.x = -Math.PI / 2; agua.position.set(0, 0.565, 0.06); g.add(agua);
  cyl(0.015, 0.015, 0.5, 6, mat(null, 0xb8bcc0), 0, 1.5, -0.03, g);   // cano da descarga
  const ud = { agua };
  if (cara) {
    const olhos = []; for (const s of [-1, 1]) { const o = esfera(0.065, 12, 10, mat(null, 0xffffff, { emissive: 0x404040 }), s * 0.085, 1.08, 0.17, g); const p = esfera(0.03, 10, 8, mat(null, 0x080808), 0, 0, 0.05, o); olhos.push({ o, p }); }
    const palp = olhos.map(({ o }) => { const m = esfera(0.068, 12, 8, porc, 0, 0, 0, o); m.scale.set(1.03, 0.05, 1.03); return m; });
    const sob = []; for (const s of [-1, 1]) { const b = box(0.09, 0.016, 0.02, mat(null, 0x202020), s * 0.085, 1.17, 0.2, g); b.rotation.z = -s * 0.25; sob.push(b); }
    const boca = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), mat(null, 0x3a0a10)); boca.position.set(0, 0.86, 0.19); boca.scale.set(1, 0.15, 0.4); g.add(boca);
    const dentes = box(0.1, 0.025, 0.02, mat(null, 0xffffff), 0, 0.88, 0.22, g);
    Object.assign(ud, {
      fala(v) { boca.scale.set(1, 0.12 + v * 0.9, 0.4 + v * 0.2); dentes.position.y = 0.88 + v * 0.06; },
      olhos(tipo, t = 0) { const a = tipo === "fechado" ? 1 : tipo === "meio" ? 0.55 : 0.05; palp.forEach((p) => (p.scale.y = a)); const k = tipo === "arregalado" ? 1.4 : 1; olhos.forEach(({ o, p }, i) => { o.scale.setScalar(k); p.position.set(Math.sin(t * 2 + i) * 0.015, Math.cos(t * 1.7) * 0.01, 0.05); }); sob.forEach((b, i) => (b.position.y = tipo === "arregalado" ? 1.21 : 1.17)); },
    });
  }
  g.userData = ud; g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return g;
}

export function criaRadio() {
  const g = new THREE.Group(); const corpo = mat(null, 0x2a6a5a, { emissive: 0x041210 });
  box(0.34, 0.2, 0.1, corpo, 0, 0.1, 0, g); box(0.36, 0.03, 0.11, mat(null, 0xd0c8a0), 0, 0.215, 0, g);
  const grade = new THREE.Mesh(new THREE.CircleGeometry(0.07, 14), mat(pix(tex(16, 16, (c) => { c.fillStyle = "#1a1a1a"; c.fillRect(0, 0, 16, 16); c.fillStyle = "#c0b890"; for (let y = 1; y < 16; y += 3) for (let x = 1; x < 16; x += 3) c.fillRect(x, y, 1, 1); })), 0xffffff));
  grade.position.set(-0.07, 0.1, 0.052); g.add(grade);
  const dial = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.05), new THREE.MeshBasicMaterial({ map: pix(tex(32, 12, (c) => { c.fillStyle = "#ffe060"; c.fillRect(0, 0, 32, 12); c.fillStyle = "#402a00"; for (let x = 2; x < 32; x += 3) c.fillRect(x, 2, 1, 4); c.fillStyle = "#e02020"; c.fillRect(19, 0, 1, 12); })) }));
  dial.position.set(0.09, 0.13, 0.052); g.add(dial);
  for (const x of [0.06, 0.12]) { const k = cyl(0.016, 0.016, 0.02, 8, mat(null, 0x1a1a1a), x, 0.06, 0.06, g); k.rotation.x = Math.PI / 2; }
  const ant = cyl(0.004, 0.004, 0.42, 4, mat(null, 0xc8c8d0), 0.12, 0.42, -0.02, g); ant.rotation.z = -0.35;
  const luz = esfera(0.01, 5, 4, new THREE.MeshBasicMaterial({ color: 0xff3030 }), -0.14, 0.18, 0.052, g);
  g.userData = { luz, grade };
  return g;
}

export function criaPato(esc = 1) {
  const g = new THREE.Group(); const am = mat(null, 0xffd820, { emissive: 0x403000 });
  esfera(0.12 * esc, 12, 9, am, 0, 0.09 * esc, 0, g, [1.2, 0.85, 1]); esfera(0.075 * esc, 12, 9, am, 0.0, 0.21 * esc, 0.07 * esc, g);
  const bico = new THREE.Mesh(new THREE.ConeGeometry(0.03 * esc, 0.07 * esc, 8), mat(null, 0xff7a10)); bico.rotation.x = Math.PI / 2; bico.position.set(0, 0.2 * esc, 0.15 * esc); g.add(bico);
  for (const s of [-1, 1]) { esfera(0.014 * esc, 6, 4, mat(null, 0x101010), s * 0.035 * esc, 0.235 * esc, 0.13 * esc, g); }
  const rabo = new THREE.Mesh(new THREE.ConeGeometry(0.04 * esc, 0.08 * esc, 6), am); rabo.rotation.x = -2.2; rabo.position.set(0, 0.14 * esc, -0.14 * esc); g.add(rabo);
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return g;
}

function azulejo(cor1, cor2, rejunte, seed, sujo = 0.35) {
  return pix(tex(32, 32, (g) => {
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 5 === 0 ? cor2 : cor1; g.fillRect(x * 8, y * 8, 8, 8); }
    const R = rng(seed); for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(0,0,0,${R() * 0.08})`; g.fillRect(R() * 32 | 0, R() * 32 | 0, 1, 1); }
    stains(g, 32, 32, "rgb(150,140,60)", 8, seed + 1, sujo);
    g.fillStyle = rejunte; for (let k = 0; k < 32; k += 8) { g.fillRect(0, k, 32, 1); g.fillRect(k, 0, 1, 32); }
  }));
}

export function criaBanheiro() {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x071a18); cena.fog = new THREE.Fog(0x0a2422, 6, 18);
  const R = rng(9100);
  const az = azulejo("#8ed0c0", "#7ac0b0", "#3a6a60", 9101); az.wrapS = az.wrapT = THREE.RepeatWrapping; az.repeat.set(9, 4);
  const parede = mat(az, 0xffffff);
  const pis = azulejo("#d8d0a8", "#c8c088", "#6a6440", 9102, 0.6); pis.wrapS = pis.wrapT = THREE.RepeatWrapping; pis.repeat.set(10, 12);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(7, 26), mat(pis)); chao.rotation.x = -Math.PI / 2; chao.position.z = -8; chao.receiveShadow = true; cena.add(chao);
  const teto = new THREE.Mesh(new THREE.PlaneGeometry(7, 26), mat(null, 0x5a7a74)); teto.rotation.x = Math.PI / 2; teto.position.set(0, 3.1, -8); cena.add(teto);
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(7, 3.1), parede); fundo.position.set(0, 1.55, -2.5); fundo.receiveShadow = true; cena.add(fundo);
  const azL = az.clone(); azL.needsUpdate = true; azL.repeat.set(30, 4); const paredeL = mat(azL, 0xffffff);
  for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(26, 3.1), paredeL); l.position.set(sx * 3, 1.55, -8 + 5); l.rotation.y = -sx * Math.PI / 2; l.receiveShadow = true; cena.add(l); }
  // faixa amarela "de hospital" e rodapé
  box(7, 0.12, 0.03, mat(null, 0xe8c420, { emissive: 0x302400 }), 0, 1.3, -2.48, cena, false);
  // corredor de azulejo infinito à esquerda (poolroom) com a porta solta brilhando lá no fim
  const vao = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 2.3), new THREE.MeshBasicMaterial({ color: 0x0c2a26 })); vao.position.set(-2.98, 1.15, 0.9); vao.rotation.y = Math.PI / 2; cena.add(vao);
  const porta = new THREE.Group(); porta.position.set(-2.97, 0, 0.9); porta.rotation.y = Math.PI / 2; cena.add(porta);
  const luzP = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 1.1), new THREE.MeshBasicMaterial({ color: 0xfff6c8, fog: false })); luzP.position.set(0, 0.7, 0.01); porta.add(luzP);
  // 3 mictórios na parede do fundo (o da direita tem cara)
  const mics = [-1.4, 0, 1.4].map((x, i) => { const m = criaMictorio(i === 2); m.position.set(x, 0, -2.46); cena.add(m); return m; });
  for (const x of [-0.7, 0.7]) box(0.04, 0.9, 0.45, mat(null, 0xb8c8c0), x, 1.05, -2.25, cena);   // divisórias
  // poça amarela no chão
  const poca = new THREE.Mesh(new THREE.CircleGeometry(0.5, 16), mat(null, 0xe8d020, { emissive: 0x302800, transp: true, opacity: 0.7 })); poca.rotation.x = -Math.PI / 2; poca.position.set(0.15, 0.006, -1.7); poca.scale.set(1.4, 0.7, 1); cena.add(poca);
  // pia + espelho rachado + prateleira com o RADINHO na parede da esquerda
  const pia = new THREE.Group(); pia.position.set(-2.96, 0, -1.2); pia.rotation.y = Math.PI / 2; cena.add(pia);
  const porc = mat(null, 0xf0f0e8);
  box(0.6, 0.18, 0.45, porc, 0, 0.85, 0.22, pia); cyl(0.07, 0.09, 0.85, 8, porc, 0, 0.42, 0.15, pia);
  const tor = cyl(0.015, 0.015, 0.14, 6, mat(null, 0xc0c4c8), 0, 1.0, 0.08, pia); const bico = cyl(0.012, 0.012, 0.1, 6, mat(null, 0xc0c4c8), 0, 1.06, 0.13, pia); bico.rotation.x = Math.PI / 2;
  const espelho = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.72), new THREE.MeshBasicMaterial({ map: pix(tex(32, 36, (g) => { const gr = g.createLinearGradient(0, 0, 32, 36); gr.addColorStop(0, "#8ab8b0"); gr.addColorStop(1, "#2a4a46"); g.fillStyle = gr; g.fillRect(0, 0, 32, 36); g.strokeStyle = "#e8fff8"; g.lineWidth = 1; g.beginPath(); g.moveTo(4, 3); g.lineTo(14, 16); g.lineTo(11, 25); g.moveTo(14, 16); g.lineTo(26, 20); g.stroke(); g.fillStyle = "rgba(255,255,255,0.2)"; g.fillRect(20, 2, 3, 30); })) }));
  espelho.position.set(0, 1.55, 0.02); pia.add(espelho); box(0.68, 0.78, 0.02, mat(null, 0x506a64), 0, 1.55, 0.0, pia);
  box(0.7, 0.03, 0.2, mat(null, 0x9aa8a4), 0.0, 2.02, 0.1, pia);
  const radio = criaRadio(); radio.position.set(-0.12, 2.035, 0.1); pia.add(radio);
  const papel = box(0.24, 0.32, 0.12, mat(null, 0xd8dcd8), 0.55, 1.4, 0.06, pia);
  // cabines com portas pichadas na parede da direita
  const pich = pix(tex(32, 64, (g) => { g.fillStyle = "#3a8a7a"; g.fillRect(0, 0, 32, 64); stains(g, 32, 64, "rgb(30,60,50)", 10, 9103, 0.4);
    g.font = "bold 6px monospace"; g.fillStyle = "#101010"; g.fillText("VALDO", 3, 14); g.fillStyle = "#c02020"; g.fillText("♥ BR-116", 2, 22); g.fillStyle = "#202020"; g.fillText("SORRIA", 4, 36); g.fillText("VC TA", 5, 46); g.fillText("TREMENDO", 1, 54); }));
  for (const z of [-1.3, 0.1, 1.5]) { const c = new THREE.Group(); c.position.set(2.97, 0, z); c.rotation.y = -Math.PI / 2; cena.add(c); box(1.2, 2.0, 0.04, mat(pich), 0, 1.1, 0.02, c); box(0.04, 2.0, 0.9, mat(null, 0x2a6a5a), 0.62, 1.1, 0.45, c); esfera(0.025, 6, 4, mat(null, 0xd0d0d0), -0.45, 1.05, 0.06, c); }
  // janelinha alta com o neon amarelo do posto lá fora
  const jan = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.4), new THREE.MeshBasicMaterial({ fog: false, map: pix(tex(44, 16, (g) => { g.fillStyle = "#020a14"; g.fillRect(0, 0, 44, 16); g.fillStyle = "#ffe030"; g.fillRect(6, 4, 14, 5); g.fillStyle = "#30f0c0"; g.fillRect(26, 6, 10, 3); g.fillStyle = "#fff8c0"; g.beginPath(); g.arc(38, 3, 2.5, 0, 7); g.fill(); g.strokeStyle = "#e8fff8"; g.strokeRect(0.5, 0.5, 43, 15); g.fillRect(21, 0, 1, 16); })) }));
  jan.position.set(0.7, 2.55, -2.48); cena.add(jan);
  // lâmpada fluorescente no teto (pisca!) + mariposas
  const tubo = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 1.6, 3, 8), new THREE.MeshBasicMaterial({ color: 0xe8fff4 })); tubo.rotation.z = Math.PI / 2; tubo.position.set(0, 3.0, -1.0); cena.add(tubo);
  box(1.9, 0.04, 0.2, mat(null, 0xc8d0cc), 0, 3.07, -1.0, cena, false);
  const tubo2 = tubo.clone(); tubo2.material = tubo.material.clone(); tubo2.position.z = -5.5; cena.add(tubo2);
  const mariposas = []; for (let i = 0; i < 7; i++) mariposas.push(esfera(0.018, 4, 3, mat(null, 0x6a5a40), 0, 0, 0, cena, [1.6, 0.4, 1]));
  // patinhos de borracha flutuando (sonho)
  const patos = []; for (let i = 0; i < 6; i++) { const p = criaPato(1.2 + R() * 0.8); p.userData = { x: -2.2 + R() * 4.4, y: 1.7 + R() * 1.1, z: -2.0 + R() * 3.5, f: R() * 6 }; cena.add(p); patos.push(p); }
  // neve DENTRO do banheiro (só na hora do frio)
  const nG = new THREE.BufferGeometry(); const NN = 500; const np = new Float32Array(NN * 3); for (let i = 0; i < NN; i++) { np[i * 3] = (R() - 0.5) * 6; np[i * 3 + 1] = R() * 3.1; np[i * 3 + 2] = -2.4 + R() * 5; }
  nG.setAttribute("position", new THREE.BufferAttribute(np, 3)); const neveBase = np.slice();
  const neve = new THREE.Points(nG, new THREE.PointsMaterial({ color: 0xe8fffa, size: 0.035, transparent: true, opacity: 0.9 })); neve.visible = false; cena.add(neve);
  // vapor amarelinho (xixi quentinho)
  const vapor = []; for (let i = 0; i < 14; i++) { const v = esfera(0.06, 6, 4, new THREE.MeshBasicMaterial({ color: 0xfff0a0, transparent: true, opacity: 0.35 }), 0, -10, 0, cena); vapor.push(v); }
  // luzes
  cena.add(new THREE.HemisphereLight(0xd8fff0, 0x2a3a20, 0.75));
  const luz = new THREE.PointLight(0xe8fff4, 3.2, 9, 1.1); luz.position.set(0, 2.85, -0.9); luz.castShadow = true; luz.shadow.mapSize.set(1024, 1024); cena.add(luz);
  const rostoL = new THREE.PointLight(0xfff0e0, 0.35, 4, 1.5); cena.add(rostoL);
  const amarela = new THREE.PointLight(0xffd020, 0.9, 5, 1.2); amarela.position.set(0.7, 2.3, -2.0); cena.add(amarela);
  return { cena, mics, radio, pia, tubo, tubo2, luz, amarela, mariposas, patos, neve, neveBase, vapor, poca, rostoL, luzP };
}

export function quadroBanheiro(B, t, pisca = 1) {
  // a lâmpada fluorescente falha de vez em quando (tlec-tlec)
  const f = Math.sin(t * 23) * Math.sin(t * 3.7) > 0.86 ? 0.25 : Math.sin(t * 61) > 0.97 ? 0.5 : 1;
  const k = pisca ? f : 1; B.luz.intensity = 3.2 * k; B.tubo.material.color.setScalar(0.4 + 0.6 * k);
  B.mariposas.forEach((m, i) => m.position.set(Math.sin(t * (3 + i * 0.4) + i) * 0.5, 2.85 + Math.sin(t * (5 + i)) * 0.12, -1.0 + Math.cos(t * (4 + i * 0.3) + i * 2) * 0.3));
  B.patos.forEach((p, i) => { const u = p.userData; p.position.set(u.x + Math.sin(t * 0.3 + u.f) * 0.2, u.y + Math.sin(t * 0.9 + u.f) * 0.12, u.z); p.rotation.set(Math.sin(t * 0.7 + i) * 0.2, t * 0.4 + i, Math.sin(t * 0.5 + i) * 0.15); });
  B.radio.userData.luz.material.color.setHex(Math.sin(t * 6) > 0 ? 0xff3030 : 0x401010);
  if (B.neve.visible) { const p = B.neve.geometry.attributes.position.array; for (let i = 0; i < p.length; i += 3) { p[i + 1] = ((B.neveBase[i + 1] - t * 0.35) % 3.1 + 3.1) % 3.1; p[i] = B.neveBase[i] + Math.sin(t * 0.8 + i) * 0.12; } B.neve.geometry.attributes.position.needsUpdate = true; }
}

// ---------- o posto lá fora ----------
export function criaPosto() {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x020c14); cena.fog = new THREE.Fog(0x041418, 25, 90);
  const R = rng(9200);
  const asf = pix(tex(32, 32, (g) => { noise(g, 32, 32, [40, 46, 48], 14, 9201, 1); stains(g, 32, 32, "rgb(20,24,26)", 12, 9202, 0.5); })); asf.wrapS = asf.wrapT = THREE.RepeatWrapping; asf.repeat.set(20, 20);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), mat(asf)); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
  for (let i = 0; i < 14; i++) box(0.15, 0.01, 1.4, mat(null, 0xe8c020, { emissive: 0x302400 }), 9, 0.01, -40 + i * 6, cena, false);   // faixa da estrada
  // cobertura com luz fluorescente verde-água
  const cob = new THREE.Group(); cob.position.set(0, 0, -2); cena.add(cob);
  box(9, 0.5, 6, mat(null, 0xe8e8e0), 0, 4.6, 0, cob); box(9.1, 0.3, 6.1, mat(null, 0xe8c020, { emissive: 0x403000 }), 0, 4.9, 0, cob);
  const painel = new THREE.Mesh(new THREE.PlaneGeometry(8.6, 5.6), new THREE.MeshBasicMaterial({ color: 0xc8fff0 })); painel.rotation.x = Math.PI / 2; painel.position.y = 4.34; cob.add(painel);
  for (const [x, z] of [[-3.5, -2], [3.5, -2], [-3.5, 2], [3.5, 2]]) box(0.3, 4.4, 0.3, mat(null, 0xd8d8d0), x, 2.2, z, cob);
  // bombas
  for (const x of [-1.6, 1.6]) { const b = new THREE.Group(); b.position.set(x, 0, -2); cena.add(b); box(0.7, 0.2, 1.4, mat(null, 0x909890), 0, 0.1, 0, b); box(0.5, 1.4, 0.4, mat(null, 0xe8c020), 0, 0.9, 0, b);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.2), new THREE.MeshBasicMaterial({ color: 0x30f0c0 })); tela.position.set(0, 1.2, 0.205); b.add(tela); box(0.06, 0.3, 0.06, mat(null, 0x202020), 0.28, 0.9, 0.1, b); }
  const luzCob = new THREE.PointLight(0xc8fff0, 4, 16, 1.2); luzCob.position.set(0, 4, -2); luzCob.castShadow = true; luzCob.shadow.mapSize.set(1024, 1024); cena.add(luzCob);
  // lojinha + banheiro
  const loja = new THREE.Group(); loja.position.set(-6.5, 0, -6.5); cena.add(loja);
  box(6, 3, 3, mat(null, 0x6ab0a0), 0, 1.5, 0, loja); box(6.2, 0.3, 3.2, mat(null, 0xe8c020, { emissive: 0x403000 }), 0, 3.1, 0, loja);
  const vitrine = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.3), new THREE.MeshBasicMaterial({ color: 0xfff0b0 })); vitrine.position.set(-1.2, 1.5, 1.51); loja.add(vitrine);
  const portaB = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 2.0), new THREE.MeshBasicMaterial({ color: 0xe8fff4 })); portaB.position.set(1.8, 1.0, 1.51); loja.add(portaB);
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.4), new THREE.MeshBasicMaterial({ transparent: true, map: tex(128, 36, (g) => { g.fillStyle = "#1a3a34"; g.fillRect(0, 0, 128, 36); g.font = "bold 22px monospace"; g.textAlign = "center"; g.shadowColor = "#30f0c0"; g.shadowBlur = 8; g.fillStyle = "#c8fff0"; g.fillText("BANHEIRO", 64, 26); }) }));
  placa.position.set(1.8, 2.35, 1.53); loja.add(placa);
  const luzLoja = new THREE.PointLight(0xfff0b0, 2.5, 8, 1.3); luzLoja.position.set(-6.5, 2, -4.2); cena.add(luzLoja);
  // totem "POSTO BEXIGA 24H"
  const totem = new THREE.Group(); totem.position.set(5.5, 0, -7); cena.add(totem); box(0.3, 6, 0.3, mat(null, 0x808880), 0, 3, 0, totem);
  const tp = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.6), new THREE.MeshBasicMaterial({ map: tex(128, 96, (g) => { g.fillStyle = "#e8c020"; g.fillRect(0, 0, 128, 96); g.fillStyle = "#103a34"; g.font = "bold 24px monospace"; g.textAlign = "center"; g.fillText("POSTO", 64, 34); g.fillText("BEXIGA", 64, 62); g.font = "bold 16px monospace"; g.fillStyle = "#c02020"; g.fillText("24 HORAS", 64, 86); }) }));
  tp.position.set(0, 6.4, 0.16); totem.add(tp); box(2.3, 1.7, 0.3, mat(null, 0x30403c), 0, 6.4, 0, totem);
  // a CARRETA do Valdomiro
  const carreta = new THREE.Group(); carreta.position.set(2.6, 0, 1); carreta.rotation.y = -0.15; cena.add(carreta);
  const cab = new THREE.Group(); carreta.add(cab); box(2.1, 2.0, 2.2, mat(null, 0xc02828), 0, 1.6, 2.4, cab); box(2.0, 0.8, 0.05, new THREE.MeshBasicMaterial({ color: 0x103040 }), 0, 2.1, 3.52, cab);
  box(2.2, 0.5, 0.2, mat(null, 0xb0b4b8), 0, 0.7, 3.55, cab);
  const farois = []; for (const s of [-1, 1]) farois.push(box(0.35, 0.22, 0.05, new THREE.MeshBasicMaterial({ color: 0xfff8d0 }), s * 0.75, 0.95, 3.6, cab));
  const bau = box(2.3, 2.6, 6.5, mat(tex(64, 32, (g) => { g.fillStyle = "#e8e8e0"; g.fillRect(0, 0, 64, 32); g.fillStyle = "#2a8a7a"; g.font = "bold 9px monospace"; g.fillText("VALDOMIRO", 6, 14); g.fillStyle = "#c8a010"; g.fillText("TRANSPORTES", 2, 26); })), 0, 1.9, -2.2, carreta);
  for (const z of [2.8, -0.5, -3.8, -4.8]) for (const s of [-1, 1]) { const w = cyl(0.45, 0.45, 0.3, 12, mat(null, 0x181818), s * 1.1, 0.45, z, carreta); w.rotation.z = Math.PI / 2; }
  const farolL = new THREE.SpotLight(0xfff0c0, 8, 30, 0.5, 0.6, 1); farolL.position.set(2.6, 1.0, 4.6); farolL.target.position.set(2.0, 0, 14); cena.add(farolL); cena.add(farolL.target);
  // céu: LUA GIGANTE amarela com anel, estrelas
  const lua = new THREE.Group(); lua.position.set(-14, 22, -48); cena.add(lua);
  esfera(7, 24, 16, new THREE.MeshBasicMaterial({ color: 0xfff0a0, fog: false }), 0, 0, 0, lua);
  const anel = new THREE.Mesh(new THREE.TorusGeometry(11, 0.5, 4, 48), new THREE.MeshBasicMaterial({ color: 0x80f0d8, fog: false })); anel.rotation.x = 1.2; lua.add(anel);
  const eG = new THREE.BufferGeometry(); const ep = new Float32Array(600 * 3); for (let i = 0; i < 600; i++) { const a = R() * Math.PI * 2, b = R() * 0.45 + 0.08; ep[i * 3] = Math.cos(a) * Math.cos(b) * 80; ep[i * 3 + 1] = Math.sin(b) * 80; ep[i * 3 + 2] = Math.sin(a) * Math.cos(b) * 80; }
  eG.setAttribute("position", new THREE.BufferAttribute(ep, 3)); cena.add(new THREE.Points(eG, new THREE.PointsMaterial({ color: 0xffffff, size: 0.25, fog: false })));
  // patos gigantes flutuando no céu (sonho)
  const patos = []; for (let i = 0; i < 4; i++) { const p = criaPato(5 + R() * 3); p.userData = { x: -20 + i * 12, y: 12 + R() * 6, z: -35 - R() * 10, f: R() * 6 }; cena.add(p); patos.push(p); }
  cena.add(new THREE.HemisphereLight(0x80c0d0, 0x101818, 0.9)); const lojaL = new THREE.PointLight(0xffe8a0, 3, 14, 1.2); lojaL.position.set(-1, 3, 7); cena.add(lojaL);
  const rostoL = new THREE.PointLight(0xfff0e0, 1.2, 5, 1.5); cena.add(rostoL);
  return { cena, carreta, cab, farois, farolL, loja, portaB, painel, patos, rostoL, lua };
}

export function quadroPosto(P, t) {
  P.painel.material.color.setHex(Math.sin(t * 29) * Math.sin(t * 2.1) > 0.9 ? 0x406058 : 0xc8fff0);
  P.patos.forEach((p, i) => { const u = p.userData; p.position.set(u.x + Math.sin(t * 0.2 + u.f) * 2, u.y + Math.sin(t * 0.5 + u.f), u.z); p.rotation.y = t * 0.2 + i; });
  P.lua.rotation.z = Math.sin(t * 0.2) * 0.05;
}
