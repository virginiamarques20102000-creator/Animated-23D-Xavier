// DOUTOR EMO no estilo LOW POLY novo (corpo.js + rostolowpoly), mantendo a identidade dele:
// pele pálida, franja emo preta comprida tapando um olho (com mecha roxa), olheiras/sombra escura, boca roxa com
// piercing, jaleco branco comprido (aba abaixo do quadril), camisa preta com gravata, crachá "DR. EMO", estetoscópio.
//
// criaDoutorLowPoly(op) devolve um boneco com a MESMA interface do criaEmo({ jaleco: true }) (chiclete/src/emo.js):
//   userData.J com quadril, coluna, pescoco, cab, ombro/cot/pulso/mao/palma/dedos/coxa/joelho/pe, olhar, boca, rostos,
//   matRosto — então olhos(bon, ...) e boca(bon, ...) do ps1b/src/boneco.js, fecharMao, segura, aplicaPose continuam
//   funcionando (olhos/boca agora mexem no rosto low poly). Também dá pra usar a API nova direto:
//   expressao(bon, "choque", t), falar(bon, env), olhar(bon, x, y) do rostolowpoly (bon.userData.RL).
//   J.exprRosto = "riso"  → expressão de base usada quando o filme só chama olhos()/boca().
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { criaCorpo } from "./corpo.js";
import { expressao, falar } from "../rosto/rostolowpoly.js";

const PI = Math.PI;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const tab = (T, y) => { if (y <= T[0][0]) return T[0][1]; for (let i = 1; i < T.length; i++) if (y <= T[i][0]) return lerp(T[i - 1][1], T[i][1], (y - T[i - 1][0]) / (T[i][0] - T[i - 1][0])); return T[T.length - 1][1]; };
// forma da cabeça do rostolowpoly (unidades da cabeça): meia largura e fundo da frente por altura
const TA = [[-1, 0.3], [-0.7, 0.62], [-0.4, 0.76], [-0.08, 0.82], [0.28, 0.85], [0.46, 0.84], [0.64, 0.8], [0.8, 0.68], [0.92, 0.46], [1.02, 0.2]];
const TF = [[-1, 0.52], [-0.7, 0.7], [-0.4, 0.76], [-0.08, 0.77], [0.1, 0.72], [0.28, 0.82], [0.46, 0.8], [0.64, 0.74], [0.8, 0.6], [0.92, 0.42], [1.02, 0.18]];
function superficie(x, y) {   // ponto da frente da cabeça + normal aproximada
  const A = tab(TA, y), D = tab(TF, y), n = 2.7;
  const s = Math.min(1, Math.abs(x) / A) ** (n / 2), c = Math.sqrt(Math.max(0, 1 - s * s));
  const z = D * c ** (2 / n);
  return { p: new THREE.Vector3(x, y, z), n: new THREE.Vector3(x / A * 0.9, (y - 0.1) * 0.55, z / D).normalize() };
}

// mecha facetada (prisma triangular afinando) que segue a superfície da cabeça, da coroa até a ponta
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

export function criaDoutorLowPoly(op = {}) {
  const preto = [12, 10, 16], pele = [214, 204, 210];
  const bon = criaCorpo({
    pele, camisa: 0xeeeef2, jaleco: true, calca: 0x141218, sapato: 0x0c0c0e, largura: 0.86, magro: 0.45, seed: 21, barraJaleco: 0.6,
    gravata: op.gravata ?? 0x5a1890, corCamisaDentro: 0x16141a,
    rosto: { pele, cabelo: preto, sobrancelhaCor: [20, 16, 24], penteado: "curto", barba: 0, bigode: false, idade: 0, olheira: 1, iris: [150, 34, 44],
      batom: "rgba(80,22,96,1)", cilios: true, seed: 21, nariz: 1.05, largura: 0.96, queixo: 1.1, ...(op.rosto || {}) },
    pescocoExtra: 0.012, ...op.corpo,
  });
  const J = bon.userData.J, RL = bon.userData.RL;

  // ---------- maquiagem emo pintada na base do rosto (sombra roxa-preta borrada + lápis escorrendo)
  { const g = RL.base.getContext("2d"), HW = RL.base.width, HH = RL.base.height;
    const X = (th) => HW * (th / (2 * PI) + 0.5), Y = (y) => HH * (1 - (y + 1.1) / 2.2);
    for (const s of [-1, 1]) {
      const ex = X(s * 0.39), ey = Y(0.1);
      const gr = g.createRadialGradient(ex, ey, 4, ex, ey + 4, 46); gr.addColorStop(0, "rgba(40,8,50,0.0)"); gr.addColorStop(0.35, "rgba(34,6,44,0.75)"); gr.addColorStop(1, "rgba(34,6,44,0)");
      g.save(); g.translate(ex, ey); g.scale(1, 0.62); g.translate(-ex, -ey); g.fillStyle = gr; g.fillRect(ex - 50, ey - 50, 100, 100); g.restore();
      g.fillStyle = "rgba(12,6,16,0.55)"; g.fillRect(ex + s * 4, ey + 14, 3, 20); g.fillRect(ex - s * 8, ey + 14, 2, 12);
    }
  }
  RL.sujo = true;

  // ---------- franja emo facetada (cobre o olho direito dele) + mecha roxa + espetos atrás
  const matCab = new THREE.MeshLambertMaterial({ color: 0x141018, flatShading: true });
  const matRoxo = new THREE.MeshLambertMaterial({ color: 0x7a20c0, emissive: 0x2a0848, flatShading: true });
  const pretas = [], roxas = [];
  for (let i = 0; i < 9; i++) {
    const xr = 0.5 - i * 0.1, yr = 0.86 + Math.sin(i) * 0.03, xt = 0.1 - i * 0.085, yt = 0.3 - i * 0.075 - (i > 2 ? (i - 2) * 0.05 : 0);
    (i === 2 ? roxas : pretas).push(mecha(xr, yr, xt, yt, i === 2 ? 0.07 : 0.14 + (i % 3) * 0.02, 0.07, 0.12));
  }
  for (let i = 0; i < 4; i++) pretas.push(mecha(0.25 - i * 0.18, 0.98, -0.3 - i * 0.2, 0.6 - i * 0.08, 0.16, 0.08, 0.05));   // volume em cima
  const franja = new THREE.Mesh(mergeGeometries(pretas), matCab); franja.castShadow = true; RL.cabeca.add(franja);
  const roxa = new THREE.Mesh(mergeGeometries(roxas), matRoxo); RL.cabeca.add(roxa);
  for (let i = 0; i < 6; i++) {
    const a = -1.0 + i * 0.4, c = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.55, 4), matCab);
    c.position.set(Math.sin(a) * 0.55, 0.62 - Math.abs(a) * 0.15, -0.62 + Math.abs(a) * 0.1); c.rotation.set(-2.0 + Math.abs(a) * 0.2, 0, -a * 0.9); c.castShadow = true; RL.cabeca.add(c);
  }
  // piercings: argola no lábio (canto esquerdo dele) e dois na sobrancelha
  const prata = new THREE.MeshLambertMaterial({ color: 0xc8ccd4, emissive: 0x303038 });
  { const s = superficie(0.22, -0.67); const ar = new THREE.Mesh(new THREE.TorusGeometry(0.055, 0.014, 4, 8), prata); ar.position.copy(s.p).addScaledVector(s.n, 0.03); ar.rotation.set(0, 0.4, 0); RL.cabeca.add(ar); }
  for (const [x, y] of [[0.4, 0.36], [0.48, 0.31]]) { const s = superficie(x, y); const b = new THREE.Mesh(new THREE.OctahedronGeometry(0.028, 0), prata); b.position.copy(s.p).addScaledVector(s.n, 0.035); RL.cabeca.add(b); }

  // ---------- acessórios do jaleco (presos na coluna; posições pela superfície do tronco)
  const Y0 = 0.95 + 0.04, col = J.coluna, sup = J.superficie;
  const noPeito = (obj, x, y, folga = 0.006) => { obj.position.set(x, y - Y0, sup(y, x) + folga); const z2 = sup(y, x + 0.01); obj.rotation.y = -Math.atan2(z2 - sup(y, x), 0.01); col.add(obj); return obj; };
  const tc = document.createElement("canvas"); tc.width = 48; tc.height = 24; const k = tc.getContext("2d");
  k.fillStyle = "#f4f4f8"; k.fillRect(0, 0, 48, 24); k.fillStyle = "#7a20c0"; k.fillRect(0, 0, 48, 6); k.fillStyle = "#141018"; k.font = "bold 8px monospace"; k.fillText("DR. EMO", 4, 16); k.fillStyle = "#c01830"; k.fillRect(3, 19, 20, 2);
  const tCr = new THREE.CanvasTexture(tc); tCr.colorSpace = THREE.SRGBColorSpace; tCr.magFilter = THREE.NearestFilter;
  const cracha = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.036), new THREE.MeshLambertMaterial({ map: tCr })); noPeito(cracha, 0.085, 1.35, 0.008);
  const caneta = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.07, 5), matRoxo); noPeito(caneta, 0.095, 1.405, 0.012);
  // estetoscópio: tubo escuro em volta do pescoço caindo no peito, disco prateado
  const metal = new THREE.MeshLambertMaterial({ color: 0x2a2a34 });
  const pts = [[-0.035, 1.48, 0], [-0.07, 1.56, -0.06], [0, 1.6, -0.085], [0.07, 1.56, -0.06], [0.035, 1.48, 0]];   // atrás do pescoço
  const P = (x, y, dz = 0) => new THREE.Vector3(x, y - Y0, sup(y, x) + 0.014 + dz);
  const curva = new THREE.CatmullRomCurve3([P(-0.035, 1.3), P(-0.06, 1.42), P(-0.07, 1.53), new THREE.Vector3(-0.07, 1.58 - Y0, -0.02), new THREE.Vector3(0, 1.6 - Y0, -0.07), new THREE.Vector3(0.07, 1.58 - Y0, -0.02), P(0.07, 1.53), P(0.065, 1.42), P(0.03, 1.28)]);
  const tubo = new THREE.Mesh(new THREE.TubeGeometry(curva, 24, 0.008, 4, false), metal); tubo.castShadow = true; col.add(tubo);
  const disco = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.024, 0.012, 8), prata); disco.rotation.x = PI / 2; disco.position.copy(P(0.03, 1.27, 0.004)); col.add(disco);
  void pts;

  // ---------- compatibilidade com olhos()/boca() do boneco.js (o filme antigo troca "textura"; aqui vira o rosto low poly)
  let tR = 0;
  const OLHO = { aberto: 1, meio: 0.5, fechado: 0, arregalado: 1.55 };
  const BOCA = { fechada: [0, "M"], meia: [0.35, "E"], aberta: [0.7, "A"], grito: [1, "A"], o: [0.75, "O"] };
  J.exprRosto = "neutro";
  J.matRosto = { get map() { return null; }, set map(_) {
    tR += 1 / 30; expressao(bon, J.exprRosto, tR, 1, { semPiscar: true });
    const ab = OLHO[J.olhar] ?? 1; RL.S.ab = [ab, ab]; if (J.olhar === "arregalado") { RL.S.olhoEsc = [1.3, 1.3]; RL.S.pup = 0.6; RL.S.sAlt = [0.8, 0.8]; }
    const [e, v] = BOCA[J.boca] ?? BOCA.fechada; falar(bon, e, v); RL.sujo = true; } };
  bon.userData.nome = "doutor";
  return bon;
}
