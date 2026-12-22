// ELENCO de "E SE O KEVIN VOMITASSE NO OCEANO ATLÂNTICO?" — corpo low poly da equipe (corpo.js: membros RETOS) + rosto low poly.
// KEVIN: grandão, CABEÇA GRANDE (cabeça ~1,75x), corpo robusto, japonês, emo: franja preta lisa caindo no rosto (mecha verde),
// espinhas, meleca (S.ranho), camiseta preta de banda genérica (caveira), all-star preto.
// Rosto feito com respeito: pele, cabelo liso preto, olho natural — nada de caricatura.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { rng } from "../../ps1b/src/motor.js";
import { criaCorpo } from "../../equipe/corpo/corpo.js";

const PI = Math.PI;
const lerp = (a, b, t) => a + (b - a) * t;
const tab = (T, y) => { if (y <= T[0][0]) return T[0][1]; for (let i = 1; i < T.length; i++) if (y <= T[i][0]) return lerp(T[i - 1][1], T[i][1], (y - T[i - 1][0]) / (T[i][0] - T[i - 1][0])); return T[T.length - 1][1]; };
// forma da cabeça do rostolowpoly (mesma tabela do doutor.js)
const TA = [[-1, 0.3], [-0.7, 0.62], [-0.4, 0.76], [-0.08, 0.82], [0.28, 0.85], [0.46, 0.84], [0.64, 0.8], [0.8, 0.68], [0.92, 0.46], [1.02, 0.2]];
const TF = [[-1, 0.52], [-0.7, 0.7], [-0.4, 0.76], [-0.08, 0.77], [0.1, 0.72], [0.28, 0.82], [0.46, 0.8], [0.64, 0.74], [0.8, 0.6], [0.92, 0.42], [1.02, 0.18]];
function superficie(x, y) {
  const A = tab(TA, y), D = tab(TF, y), n = 2.7;
  const s = Math.min(1, Math.abs(x) / A) ** (n / 2), c = Math.sqrt(Math.max(0, 1 - s * s));
  const z = D * c ** (2 / n);
  return { p: new THREE.Vector3(x, y, z), n: new THREE.Vector3(x / A * 0.9, (y - 0.1) * 0.55, z / D).normalize() };
}
function mecha(xr, yr, xt, yt, larg, esp, desc = 0.1) {
  const N = 7, P = [], pos = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N, x = lerp(xr, xt, u), y = lerp(yr, yt, u ** 1.25);
    const { p, n } = superficie(x, y); const off = lerp(0.1, 0.055, u) + desc * Math.sin(u * PI) * 0.4;
    P.push({ c: p.clone().addScaledVector(n, off), n, w: larg * (1 - u) ** 0.7 + 0.012, t: esp * (1 - u * 0.6) });
  }
  const anel = (i) => { const a = P[i], b = P[Math.min(N, i + 1)], a0 = P[Math.max(0, i - 1)];
    const tg = b.c.clone().sub(a0.c).normalize(); const sd = new THREE.Vector3().crossVectors(tg, a.n).normalize();
    return [a.c.clone().addScaledVector(sd, a.w).addScaledVector(a.n, -a.t * 0.3), a.c.clone().addScaledVector(a.n, a.t), a.c.clone().addScaledVector(sd, -a.w).addScaledVector(a.n, -a.t * 0.3)]; };
  const R = P.map((_, i) => anel(i));
  const tri = (a, b, c) => pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
  for (let i = 0; i < N; i++) for (let k = 0; k < 3; k++) { const a = R[i][k], b = R[i][(k + 1) % 3], c = R[i + 1][k], d = R[i + 1][(k + 1) % 3]; tri(a, c, b); tri(b, c, d); }
  const ponta = P[N].c.clone().addScaledVector(new THREE.Vector3().subVectors(P[N].c, P[N - 1].c).normalize(), 0.06);
  for (let k = 0; k < 3; k++) tri(R[N][k], ponta, R[N][(k + 1) % 3]);
  tri(R[0][0], R[0][1], R[0][2]);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); return g;
}
const sombra = (bon) => { bon.traverse((o) => { if (o.isMesh) o.castShadow = true; }); return bon; };
const lamb = (cor, o = {}) => new THREE.MeshLambertMaterial({ color: cor, flatShading: true, ...o });

export function criaKevin() {
  const pele = [226, 192, 158], preto = [14, 12, 16];
  const bon = criaCorpo({
    pele, camisa: 0x141216, caveira: true, calca: 0x1c2230, sapato: 0x101012, tenis: true, largura: 1.22, barriga: 0.45, magro: 0, seed: 17,
    cabeca: 1.75, pescocoExtra: 0.02, braco: 1.02,
    rosto: { pele, cabelo: preto, sobrancelhaCor: [20, 16, 18], penteado: "curto", barba: 0, bigode: false, idade: 0, olheira: 0.8, iris: [44, 30, 24],
      seed: 17, nariz: 0.92, narizLarg: 1.08, largura: 1.08, macas: 1.12, queixo: 0.96, olhos: 1.18, boca: 1.25, sobrancelha: 1.15, orelha: 1.0 },
  });
  const J = bon.userData.J, RL = bon.userData.RL;
  // espinhas + oleosidade pintadas na base do rosto
  { const g = RL.base.getContext("2d"), HW = RL.base.width, HH = RL.base.height;
    const X = (th) => HW * (th / (2 * PI) + 0.5), Y = (y) => HH * (1 - (y + 1.1) / 2.2); const R = rng(1717);
    const L = [[-0.25, 0.42], [0.18, 0.5], [0.3, 0.38], [-0.5, -0.2], [-0.42, -0.32], [0.5, -0.15], [0.44, -0.3], [0.36, -0.45], [-0.2, -0.82], [0.12, -0.86], [-0.6, -0.05], [0.62, -0.02], [0.05, 0.6], [-0.1, 0.34]];
    for (const [th, y] of L) { const x = X(th), yy = Y(y), r = (2 + R() * 2) * HW / 256;
      const gr = g.createRadialGradient(x, yy, 0, x, yy, r * 2.4); gr.addColorStop(0, "rgba(210,40,40,0.95)"); gr.addColorStop(0.5, "rgba(200,70,60,0.5)"); gr.addColorStop(1, "rgba(200,70,60,0)");
      g.fillStyle = gr; g.beginPath(); g.arc(x, yy, r * 2.4, 0, 7); g.fill();
      if (R() < 0.6) { g.fillStyle = "rgba(255,250,220,0.95)"; g.beginPath(); g.arc(x, yy - r * 0.2, r * 0.45, 0, 7); g.fill(); } }
    g.fillStyle = "rgba(255,255,235,0.16)"; g.beginPath(); g.ellipse(X(0), Y(0.55), HW * 0.06, HH * 0.02, 0, 0, 7); g.fill();
  }
  RL.sujo = true;
  // FRANJA emo: lisa, preta, caindo reta na testa e tapando um olho (o esquerdo dele) + mecha verde-vômito + volume atrás
  const matCab = lamb(0x121014), matVerde = lamb(0x8db82a, { emissive: 0x1a2a04 });
  const pretas = [], verdes = [];
  for (let i = 0; i < 10; i++) {
    const xr = 0.55 - i * 0.11, yr = 0.9 + Math.sin(i * 1.7) * 0.02, xt = 0.38 - i * 0.075, yt = 0.32 - (i > 3 ? (i - 3) * 0.045 : 0);
    (i === 6 ? verdes : pretas).push(mecha(xr, yr, xt, yt, i === 6 ? 0.07 : 0.15, 0.07, 0.08));
  }
  for (let i = 0; i < 5; i++) pretas.push(mecha(0.5 - i * 0.25, 1.0, 0.55 - i * 0.28, 0.55, 0.2, 0.08, 0.05));   // volume em cima
  const franja = new THREE.Mesh(mergeGeometries(pretas), matCab); franja.castShadow = true; RL.cabeca.add(franja);
  RL.cabeca.add(new THREE.Mesh(mergeGeometries(verdes), matVerde));
  for (let i = 0; i < 7; i++) {   // nuca/lados lisos caindo
    const a = -1.3 + i * 0.43; const c = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.75, 4), matCab);
    c.position.set(Math.sin(a) * 0.66, 0.35 - Math.abs(a) * 0.1, -0.45 + Math.abs(a) * 0.12 - 0.05); c.rotation.set(0.25, 0, 0); c.rotation.x = PI - 0.15; c.castShadow = true; RL.cabeca.add(c);
  }
  bon.userData.nome = "kevin";
  bon.userData.cabeloMats = [matCab];
  return sombra(bon);
}

// celular de flip (vibe 2016)
export function criaFlip() {
  const g = new THREE.Group(); const corpo = lamb(0x3a3a48), tela = new THREE.MeshBasicMaterial({ color: 0x80e0ff });
  const base = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.09, 0.014), corpo); base.position.y = -0.045; g.add(base);
  const tampa = new THREE.Group(); g.add(tampa); const tp = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.09, 0.012), corpo); tp.position.y = 0.045; tampa.add(tp);
  const tl = new THREE.Mesh(new THREE.PlaneGeometry(0.038, 0.05), tela); tl.position.set(0, 0.05, 0.0065); tampa.add(tl);
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.04, 4), corpo); ant.position.set(0.018, 0.1, 0); tampa.add(ant);
  g.userData = { tampa, tela }; return g;
}

export function criaPescador() {
  // jangadeiro cearense: sem camisa (torso pele), bermuda, chapéu de palha
  const pele = [176, 112, 70];
  const bon = criaCorpo({ pele, regata: true, camisa: 0xb07046, corRegata: 0xb07046, calca: 0x2a5a8a, bermuda: true, chinelo: 0xe0c030, barriga: 0.3, largura: 1.05, seed: 41,
    rosto: { pele, cabelo: [30, 24, 20], penteado: "curto", bigode: true, barba: 0.5, idade: 0.6, iris: [60, 40, 24], seed: 41, nariz: 1.15, olheira: 0.4 } });
  const RL = bon.userData.RL; const palha = lamb(0xe0c070);
  const ch = new THREE.Group(); ch.position.set(0, 0.72, -0.02); RL.cabeca.add(ch);
  const aba = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.5, 0.06, 10), palha); ch.add(aba);
  const copa = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.8, 0.55, 8), palha); copa.position.y = 0.28; ch.add(copa);
  const fita = new THREE.Mesh(new THREE.CylinderGeometry(0.81, 0.81, 0.1, 8), lamb(0xa02020)); fita.position.y = 0.06; ch.add(fita);
  bon.userData.chapeu = ch; bon.userData.nome = "pescador";
  return sombra(bon);
}

export function criaRosilene() {
  // Dona Rosilene da laje: bobes coloridos, vestido florido, chinelo
  const pele = [200, 150, 112];
  const bon = criaCorpo({ pele, feminino: true, vestido: 0xd86a9a, estampa: "florida", chinelo: 0x2a9a3a, barriga: 0.4, altura: 0.92, seed: 58,
    rosto: { pele, cabelo: [60, 36, 24], penteado: "cuia", barba: 0, batom: "rgba(200,60,80,1)", idade: 0.6, iris: [60, 40, 30], seed: 58, olheira: 0.5 } });
  const RL = bon.userData.RL; const B = [];
  const cores = [0xff70a0, 0x70c0ff, 0xffe060, 0x90e070];
  for (let i = 0; i < 9; i++) { const a = -1.2 + (i % 5) * 0.6, fila = Math.floor(i / 5);
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.42, 6), lamb(cores[i % 4]));
    b.position.set(Math.sin(a) * 0.62, 0.78 - fila * 0.32, Math.cos(a) * 0.2 - 0.15 - fila * 0.25); b.rotation.z = PI / 2; b.rotation.y = a; RL.cabeca.add(b); B.push(b); }
  bon.userData.bobes = B; bon.userData.nome = "rosilene";
  return sombra(bon);
}

export function criaAstronauta() {
  const bon = criaCorpo({ pele: [210, 170, 140], camisa: 0xf2f2f4, mangaLonga: true, calca: 0xeaeaee, sapato: 0xd0d0d8, largura: 1.15, seed: 90,
    rosto: { pele: [210, 170, 140], cabelo: [80, 60, 40], penteado: "curto", barba: 0, seed: 90 } });
  const RL = bon.userData.RL;
  const cap = new THREE.Mesh(new THREE.SphereGeometry(1.35, 12, 8), new THREE.MeshLambertMaterial({ color: 0xc8e8ff, transparent: true, opacity: 0.35, depthWrite: false })); RL.cabeca.add(cap);
  const aro = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.12, 4, 10), lamb(0xd8d8e0)); aro.rotation.x = PI / 2; aro.position.y = -0.95; RL.cabeca.add(aro);
  const mochila = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.42, 0.16), lamb(0xe8e8ec)); mochila.position.set(0, 0.28, -0.2); bon.userData.J.coluna.add(mochila);
  bon.userData.nome = "astronauta";
  return sombra(bon);
}

export function criaBalde() {
  const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.26, 8, 1, true), lamb(0x2a7ad8, { side: THREE.DoubleSide })); g.add(b);
  const f = new THREE.Mesh(new THREE.CircleGeometry(0.12, 8), lamb(0x2a7ad8)); f.rotation.x = -PI / 2; f.position.y = -0.13; g.add(f);
  const al = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.008, 3, 10, PI), lamb(0x888888)); al.position.y = 0.13; g.add(al);
  return sombra(g);
}
