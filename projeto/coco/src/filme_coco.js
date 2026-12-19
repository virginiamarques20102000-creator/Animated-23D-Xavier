// "Você já cagou quadrado?" — Ciência Emo sobre COCÔ, versão 2 (DINÂMICA).
// Só o DOUTOR emo de jaleco é o mesmo da série (agora num consultório branco). Cenário novo: deserto vermelho da
// Austrália, de dia. Protagonista novo: JURANDIR (careca queimado, vesgo, dentuço, narigão com meleca).
// Vizinhos: o vombate (sempre inteiro na tela) e um coala que dá os memes. Cortes rápidos com borrão + whoosh.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng, textoPixel, padraoLiso } from "../../ps1b/src/motor.js";
import { pose, mistura, aplica, olhos, boca, fecharMao, segura, andar, parado, SENTADO } from "../../ps1b/src/boneco.js";
import { criaPos } from "./pos.js";
import { criaEstomago, quadroEstomago } from "../../chiclete/src/estomago.js";
import { criaOutback, quadroOutback } from "./outback.js";
import { criaCasinha, criaConsultorio } from "./salas.js";
import { criaJurandir } from "./jurandir.js";
import { criaCubos, criaBeterraba, criaBacterias, quadroBumbum, quadroTabela, desenhaTipo } from "./props.js";
import { ENV, T } from "../cena/dados.js";

padraoLiso(true);                                 // bonecos e bichos REDONDOS, sombreado liso estilo PS2
const DUR = T.fim;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, W, H, { bloom: 0.25, raio: 0.5, limiar: 0.85 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.02, 700);
const ov = document.getElementById("ov").getContext("2d");
const O = criaOutback(), C = criaCasinha(), E = criaEstomago({});
const QB = quadroBumbum(), QT = quadroTabela();
const D = criaConsultorio({ quadro: QB }), DR = D.dr;
const J = criaJurandir(); O.cena.add(J);
const JC = criaJurandir(); C.cena.add(JC);              // o mesmo Jurandir dentro da casinha
const VB = O.vombate, KO = O.coala;
const luzRosto = new THREE.PointLight(0xffe8d0, 0.8, 4, 1.5); O.cena.add(luzRosto);

// objetos
const cubos = criaCubos(40); cubos.forEach((c) => O.cena.add(c));
const cuboAbre = criaCubos(1)[0]; O.cena.add(cuboAbre);
const bolaRola = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), cubos[0].material); bolaRola.castShadow = true; O.cena.add(bolaRola);
const beterJ = criaBeterraba(); O.cena.add(beterJ);
const beterD = criaBeterraba(); beterD.scale.setScalar(1.6); D.cena.add(beterD);
const bacs = criaBacterias(E.cena, 18);
const corVerde = new THREE.Color(0x60c020), corMarrom = new THREE.Color(0x4a2a10);
E.chiclete.material = E.chiclete.material.clone();
// cubo de cocô com olhinhos (o intestino aperta a bola e vira cubo)
const cuboOlho = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.42, 0.42), new THREE.MeshLambertMaterial({ color: 0x5a3416, flatShading: true }));
for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.075, 10, 8), new THREE.MeshLambertMaterial({ color: 0xffffff, emissive: 0x303030 })); o.position.set(s * 0.1, 0.08, 0.21); cuboOlho.add(o); const p = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshLambertMaterial({ color: 0x101010 })); p.position.z = 0.055; o.add(p); }
E.cena.add(cuboOlho);
// nuvens de pum (deserto, casinha e intestino)
const nuvemMat = new THREE.MeshLambertMaterial({ color: 0x9ad040, emissive: 0x3a6a08, transparent: true, opacity: 0.6, flatShading: true });
const fazPum = (cena) => Array.from({ length: 40 }, () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), nuvemMat); m.visible = false; cena.add(m); return m; });
const PUM = { [O.cena.uuid]: fazPum(O.cena), [E.cena.uuid]: fazPum(E.cena), [C.cena.uuid]: fazPum(C.cena) };
// poeira do cubo caindo
const poeira = Array.from({ length: 14 }, () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), new THREE.MeshLambertMaterial({ color: 0xe0a070, transparent: true, opacity: 0.7, flatShading: true })); m.visible = false; O.cena.add(m); return m; });

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const _h = new THREE.Vector3(), _q = new THREE.Quaternion();
const env = (t) => ENV[clamp(Math.floor(t * 30), 0, ENV.length - 1)] || 0;
const cabeca = (bon) => { bon.updateMatrixWorld(true); return bon.userData.J.cab.getWorldPosition(_h).clone(); };
const eixos = (bon) => { bon.userData.J.cab.getWorldQuaternion(_q); return { n: V3(0, 0, 1).applyQuaternion(_q).normalize(), up: V3(0, 1, 0).applyQuaternion(_q).normalize() }; };
const treme = (t, a = 1) => V3(Math.sin(t * 0.9) * 0.01 + Math.sin(t * 2.3) * 0.003, Math.sin(t * 1.1) * 0.008 + Math.sin(t * 2.9) * 0.002, 0).multiplyScalar(a);
let SHOT = 0;                                     // tempo dentro do plano (pro "soco" de zoom no começo de cada plano)
function mira(p, alvo, fov, t, a = 1, rolo = 0) {
  const soco = 1 - 0.16 * Math.exp(-SHOT * 9);     // cada plano entra um pouquinho mais fechado e abre: dá impacto
  cam.fov = fov * soco; cam.updateProjectionMatrix(); cam.position.copy(p).add(treme(t, a)); cam.up.set(Math.sin(rolo), Math.cos(rolo), 0); cam.lookAt(alvo);
}
function close(bon, dist, lado, cima, fov, t, a = 1, olhaY = 0, rolo = 0) {
  const h = cabeca(bon); const { n, up } = eixos(bon); const sd = new THREE.Vector3().crossVectors(up, n).normalize();
  mira(h.clone().addScaledVector(n, dist).addScaledVector(sd, lado).addScaledVector(up, cima), h.clone().addScaledVector(up, olhaY), fov, t, a, rolo);
}
function voa(s, d, a0, a1, l0, l1, fov, a = 1, rolo = 0) { const k = ease(clamp(s / d)); mira(V3(...a0).lerp(V3(...a1), k), V3(...l0).lerp(V3(...l1), k), fov, s, a, rolo); }
// enquadra um objeto INTEIRO: distância calculada pela largura e pelo campo de visão horizontal (tela em pé!)
function verTodo(centro, largura, ang, alt, fov, t, a = 0.6, folga = 1.35) {
  const hf = 2 * Math.atan(Math.tan((fov * Math.PI) / 360) * (W / H));
  const d = (largura * folga) / 2 / Math.tan(hf / 2);
  mira(V3(centro.x + Math.sin(ang) * d, centro.y + alt, centro.z + Math.cos(ang) * d), centro, fov, t, a);
}
function boca3(bon, t, f = 1) {
  const v = ((env(t) + env(t - 1 / 30)) / 2) * f, sob = env(t) - env(t - 2 / 30);
  boca(bon, v > 0.62 ? "grito" : v > 0.4 ? (sob > 0.08 ? "o" : "aberta") : v > 0.14 ? "meia" : "fechada");
}
// piscada natural (a cada ~2,5–3,5 s) e olhos arregalando nos picos da fala
const pisca = (t, fase = 0) => ((t + fase) % 2.9) < 0.11;
// GESTOS de quem explica: troca de gesto a cada ~0,9 s, misturando suave; energia vem da voz
const GESTOS = [
  { beX: -0.9, beZ: 0.5, ceX: -1.3, bdX: -0.9, bdZ: -0.5, cdX: -1.3 },            // palmas abertas
  { bdX: -2.1, bdZ: -0.25, cdX: -0.7, beX: -0.4, ceX: -0.9, cz: -0.05 },          // dedo pra cima
  { beX: -0.75, beZ: -0.15, ceX: -1.7, bdX: -0.75, bdZ: 0.15, cdX: -1.7 },        // mãos juntas
  { beX: -1.25, beZ: 0.7, ceX: -0.9, bdX: -0.3, cdX: -1.2, cy: 0.12 },            // explicando com a esquerda
  { beX: -0.35, beZ: 0.9, ceX: -1.4, bdX: -0.35, bdZ: -0.9, cdX: -1.4, cz: 0.06 },// ombros pra cima (dã)
  { bdX: -1.3, bdZ: -0.6, cdX: -1.0, beX: -0.5, ceX: -1.2, cy: -0.12 },           // explicando com a direita
];
function gestoFala(t, sem = 0) {
  const p = 0.9, i = Math.floor(t / p), k = ease(clamp((t / p - i) / 0.35));
  const h = (n) => Math.floor(Math.abs(Math.sin((n + sem) * 12.9898) * 43758.5453)) % GESTOS.length;
  const a = GESTOS[h(i - 1)], b = GESTOS[h(i)], r = {};
  for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) r[key] = lerp(a[key] ?? 0, b[key] ?? 0, k);
  const e = env(t), bate = (env(t) - env(t - 2 / 30)) * 1.4;
  r.bdX = (r.bdX ?? 0) - bate * 0.3; r.beX = (r.beX ?? 0) - bate * 0.25;
  r.px = 0.02 + bate * 0.5 + Math.sin(t * 2.3) * 0.04; r.pz = Math.sin(i * 1.7) * 0.12; r.py = Math.sin(i * 2.3) * 0.18;
  r.cx = (r.cx ?? 0) + 0.05 + e * 0.05;
  return r;
}
function mascando(bon, t) { boca(bon, Math.floor(t * 5) % 2 ? "aberta" : "fechada"); }

// ---------- Jurandir ----------
const respira = (t) => ({ cx: Math.sin(t * 1.7) * 0.03, px: 0.06 + Math.sin(t * 1.3) * 0.05 });
const JPORTA = V3(3.7, 0, -0.95), JROT = -0.5 + 0.35;
const CAD = V3(2.3, 0, 1.15), CADROT = Math.PI - 0.3;
function jura(bon, t, p, x, z, rot, y = 0) { bon.visible = true; bon.position.set(x, y, z); bon.rotation.set(0, rot, 0);
  const q = { ...p }; q.cy = (q.cy ?? 0) + Math.sin(t * 0.9) * 0.06; q.pz = (q.pz ?? 0) + Math.sin(t * 1.4) * 0.08; q.py = (q.py ?? 0) + Math.sin(t * 0.6) * 0.15;
  aplica(bon, q); bon.userData.fios(t); bon.userData.meleca(0.03 + 0.11 * Math.pow((t * 0.45) % 1, 1.6)); fecharMao(bon, 0.4 + Math.sin(t * 2) * 0.2); }
const jOlhos = (bon, t, tipo) => olhos(bon, pisca(t, 1.3) && tipo !== "fechado" ? "fechado" : tipo);
const COCA = (t) => pose({ ...parado(t), bdX: -0.4, bdZ: 0.35, cdX: -1.9 + Math.sin(t * 16) * 0.3, beX: -0.1, cx: -0.08, px: 0.2, py: 0.4 }); // coçando a barriga, olhando de lado
const COME = (t) => pose({ ...SENTADO, ...respira(t), cx: 0.15, px: 0.15, bdX: -1.3 + Math.max(0, Math.sin(t * 7)) * 0.35, bdZ: -0.3, cdX: -1.9, beX: -0.6, beZ: 0.2, ceX: -0.9 });
const TCHAU = (t) => pose({ ...parado(t), ...respira(t), bdX: -2.6, bdZ: -0.2 + Math.sin(t * 12) * 0.35, cdX: -0.4, cy: -0.4, py: -0.3 });
const SENTA_VASO = (t, olha = 0, susto = 0) => pose({ ...SENTADO, cx: 0.3 + olha * 0.5 - susto * 0.4 + Math.sin(t * 22) * 0.012, px: 0.1 + olha * 0.6 - susto * 0.5, beX: -0.6 - susto * 1.0, ceX: -1.2 + susto * 0.4, bdX: -0.6 - susto * 1.0, cdX: -1.2 + susto * 0.4, beZ: 0.2 + susto * 0.5, bdZ: -0.2 - susto * 0.5 });
const ALIVIO = (t) => pose({ ...parado(t), cx: -0.15, px: -0.25, beX: -0.4, beZ: 0.5, bdX: -0.4, bdZ: -0.5 });

// ---------- vombate ----------
const VPOS = V3(0.6, 0, 0.55);
function vombate(x, z, rot, t, anda = 0) { VB.visible = true; VB.position.set(x, anda ? Math.abs(Math.sin(t * 10)) * 0.025 : 0, z); VB.rotation.set(0, rot, anda ? Math.sin(t * 10) * 0.04 : 0); VB.userData.anima(t, anda); }
const traseira = (rot) => V3(VB.position.x - Math.sin(rot) * 0.5, 0.25, VB.position.z - Math.cos(rot) * 0.5);   // de onde sai o cubo
function cuboSai(c, ini, t, base, dir, dist) {
  const s = t - ini; if (s < 0) { c.position.y = -10; return; }
  const k = clamp(s / 0.22); c.position.set(base.x + dir.x * dist * k, lerp(base.y, 0.043, k * k), base.z + dir.z * dist * k); c.rotation.set(0, 0, 0);
}

// ---------- coala ----------
const KOPOS = KO.position.clone();
function coala(t, fala = 0, olho = "aberto", cai = 0) {
  KO.userData.fala(fala); KO.userData.olhos(olho === "aberto" && pisca(t, 0.7) ? "fechado" : olho);
  if (cai > 0) { const k = clamp(cai); KO.position.set(KOPOS.x + k * 0.3, lerp(KOPOS.y, 0.25, k * k), KOPOS.z + k * 0.2); KO.rotation.set(-1.4 * k, 0, 0.8 * k); }
  else { KO.position.copy(KOPOS); KO.rotation.set(0, 0, 0); }
}

// ---------- doutor (consultório novo) ----------
function apresenta(t, s, gesto = "fala", d0 = 1.9, d1 = 1.6, lado = 0.15, fov = 38, rolo = 0) {
  DR.position.set(0, 0, 0); DR.rotation.set(0, 0, 0);
  const g = gesto === "aponta" ? { bdX: -1.4, bdZ: -0.9, cdX: -0.3 } : gesto === "quadro" ? { beX: -1.2, beZ: 1.0, ceX: -0.4, py: 0.35 }
    : gesto === "canta" ? { bdX: -1.0, bdZ: -0.9, cdX: -0.5, beX: -1.0, beZ: 0.9, ceX: -0.5, cx: -0.12 } : gesto === "beterraba" ? { bdX: -1.5, bdZ: -0.2, cdX: -1.1, beX: -0.4, ceX: -1.0 }
    : gesto === "segredo" ? { cx: 0.3, px: 0.15, bdX: -1.2, bdZ: -0.3, cdX: -1.9 }
    : gestoFala(t);
  const extra = gesto === "fala" ? {} : { px: Math.sin(t * 1.3) * 0.06 - 0.05 + (env(t) - env(t - 2 / 30)) * 0.6, pz: 0.1 + Math.sin(t * 0.9) * 0.05, cy: Math.sin(t * 0.8) * 0.08 };
  if (gesto === "canta") Object.assign(g, { bdX: -1.0 - env(t) * 0.6, beX: -1.0 - env(t) * 0.6, pz: Math.sin(t * 3) * 0.15, cz: Math.sin(t * 3) * 0.05 });
  if (gesto === "quadro") Object.assign(g, { cy: 0.12, beX: -1.5 - Math.sin(t * 4) * 0.1, beZ: 0.9, ceX: -0.2, bdX: -0.6 - env(t) * 0.4, cdX: -1.3, bdZ: -0.3, py: Math.max(0, Math.sin(t * 1.2)) * 0.45 });
  aplica(DR, pose({ ...parado(t), cx: 0.08, ...extra, ...g }));
  DR.position.y = Math.abs(Math.sin(t * 2.6)) * 0.006;
  fecharMao(DR, gesto === "aponta" ? 0.8 : gesto === "beterraba" ? 0.7 : 0.3);
  olhos(DR, gesto === "canta" ? (env(t) > 0.5 ? "fechado" : "meio") : pisca(t) ? "fechado" : env(t) > 0.85 ? "arregalado" : (t % 5) < 2.5 ? "meio" : "aberto"); boca3(DR, t, 1.25);
  beterD.visible = gesto === "beterraba"; if (beterD.visible) segura(DR, "d", beterD, 0.07, 0, 0.02);
  DR.updateMatrixWorld(true); const h = DR.userData.J.cab.getWorldPosition(V3(0, 0, 0));
  const d = lerp(d0, d1, ease(clamp(s / 2.5)));
  const qx = gesto === "quadro" ? -0.05 : 0;
  mira(V3(h.x + lado, h.y - 0.05, h.z + d), V3(h.x + qx, h.y - 0.2, h.z), fov, s, 1.2, rolo + Math.sin(t * 0.7) * 0.05);
}

// ---------- pum ----------
function nuvemPum(cena, o, idade, forca = 1, n = 12, dir = V3(0, 0.3, -1), semente = 0) {
  if (idade < 0 || idade > 3) return; const lista = PUM[cena.uuid]; if (!lista) return;
  const R = rng(Math.floor(o.x * 100 + o.z * 37) + n + semente); let u = lista.used || 0;
  for (let i = 0; i < n && u < lista.length; i++, u++) {
    const m = lista[u]; const k = clamp(idade / (0.6 + R() * 0.6));
    const dx = V3((R() - 0.5) * 1.4, R() * 0.9 + 0.2, (R() - 0.5) * 1.4).add(dir.clone().multiplyScalar(0.8)).multiplyScalar(forca * ease(k) * 0.9);
    m.visible = true; m.position.copy(o).add(dx); m.position.y += idade * 0.25;
    m.scale.setScalar((0.08 + R() * 0.12) * forca * (0.4 + ease(k) * 1.4)); m.rotation.set(i, i * 2, idade);
  }
  lista.used = u; nuvemMat.opacity = 0.65 * (1 - clamp((idade - 1.4) / 1.6));
}
const bunda = (bon) => { bon.updateMatrixWorld(true); const p = bon.userData.J.quadril.getWorldPosition(V3(0, 0, 0)); const { n } = eixos(bon); return p.addScaledVector(n, -0.25); };

const reset = () => {
  for (const k in PUM) { PUM[k].forEach((m) => (m.visible = false)); PUM[k].used = 0; }
  poeira.forEach((m) => (m.visible = false));
  VB.visible = false; J.visible = false; cubos.forEach((c) => (c.position.y = -10)); cuboAbre.position.y = -10; bolaRola.position.y = -10;
  beterJ.visible = false; beterD.visible = false; bacs.forEach((b) => (b.position.y = -10)); cuboOlho.visible = false; E.chiclete.visible = true; E.chiclete.scale.setScalar(1);
  C.vermelho.intensity = 0; C.luz.intensity = 1.6; D.quadro.material.map = QB; coala(0); O.portaC.rotation.y = 0; O.corpoC.position.set(0, 0, 0); O.corpoC.rotation.set(0, 0, 0); O.porta.rotation.y = 0;
  O.sol.position.set(60, 120, -200); O.luz.color.setHex(0xfff0d8); O.luz.intensity = 2.6;
  pos.bloom.strength = 0.25;
  const u = pos.fin.uniforms; u.sat.value = 1.18; u.quente.value = 0.02; u.vin.value = 0.32; u.sharp.value = 0.55; u.ca.value = 3.0; u.barril.value = 0.07; u.onda.value = 0; u.whip.value = 0; u.flash.value = 0;
};
const meme = (forte = 1) => { const u = pos.fin.uniforms; u.sat.value = 1.9; u.sharp.value = 2.0; u.ca.value = 10 * forte; u.barril.value = 0.16; };

// marcos dentro das falas (proporção do tempo da fala)
const em = (k, f) => T[k][0] + (T[k][1] - T[k][0]) * f;
const N1V = em("n1", 0.66);                      // "...o vombate."
const N2A = em("n2", 0.36), N2B = em("n2", 0.58), N2C = em("n2", 0.8);
const N5A = em("n5", 0.24), N5B = em("n5", 0.6);
const N8B = em("n8", 0.42);
const N9P = em("n9", 0.55);
const N11A = em("n11", 0.42), N11B = em("n11", 0.7);
const S3B = em("s3", 0.5);
const A1 = 1.25;

const PL = [
  // ===== GANCHO: cubo cai do céu no deserto, TUM na pedra, poeira =====
  [0, A1, O, (t, s) => {
    const k = clamp(s / 0.95); const pT = O.pedraT.position; cuboAbre.scale.setScalar(1.8);
    cuboAbre.position.set(pT.x, lerp(4, pT.y + 0.3, k * k) + (k >= 1 ? Math.abs(Math.sin((s - 0.95) * 16)) * 0.05 * Math.exp(-(s - 0.95) * 6) : 0), pT.z); cuboAbre.rotation.set(s * 3 * (1 - k), s * 4 * (1 - k), 0);
    if (s > 0.95) poeira.forEach((m, i) => { const a = i / 14 * Math.PI * 2, q = (s - 0.95); m.visible = true; m.position.set(pT.x + Math.cos(a) * (0.3 + q * 1.4), pT.y + 0.1 + q * 0.4, pT.z + Math.sin(a) * (0.3 + q * 1.4)); m.scale.setScalar(0.05 + q * 0.12); });
    mira(V3(pT.x + 0.7, 0.6, pT.z + 2.4), V3(pT.x, Math.max(0.4, cuboAbre.position.y + 0.15), pT.z), 50, s, k >= 1 ? 4 * Math.exp(-(s - 0.95) * 8) : 0.5); }],
  // o doutor canta em coral: "Você já cagou... quadradooo?" (médio, depois soco no rosto no "quadrado")
  [A1, em("s1", 0.55), D, (t, s) => apresenta(t, s, "canta", 1.9, 1.5, 0.2, 38)],
  [em("s1", 0.55), T.n1[0], D, (t, s) => apresenta(t, s, "canta", 1.15, 0.95, -0.05, 36, -0.12)],
  // ===== "Pois tem um bicho que faz isso todo dia:" — câmera rasante pelo deserto até a toca =====
  [T.n1[0], N1V, O, (t, s) => { coala(t); voa(s, N1V - T.n1[0], [-3, 0.35, 7], [0.4, 0.5, 2.6], [0, 0.6, 0], [0.6, 0.25, -0.3], 50, 0.8); }],
  // "...o VOMBATE!" — sai da toca, inteiro na tela, cartão de nome
  [N1V, T.cubos, O, (t, s) => { const k = ease(clamp(s / 0.5)); vombate(0.6, lerp(-0.7, VPOS.z, k), 0, t, k < 1); verTodo(V3(0.6, 0.3, 0.1), 1.6, 0.35, 0.35, 44, s); }],
  // ploc ploc ploc: vista de lado, corpo inteiro
  [T.cubos, T.boom, O, (t, s) => { const rot = -Math.PI / 2; vombate(VPOS.x, VPOS.z, rot, t); const b = traseira(rot);
    cubos.slice(0, 3).forEach((c, i) => cuboSai(c, T.cubos + i * 0.22, t, b, V3(1, 0, 0), 0.12 + i * 0.11));
    VB.position.y = [0, 0.22, 0.44].some((d) => s > d && s < d + 0.08) ? 0.03 : 0;
    verTodo(V3(VPOS.x + 0.2, 0.28, VPOS.z), 1.5, 0.12, 0.25, 42, s); }],
  // ZOOM DE MEME no coala: "É o quê?!"
  [T.boom, T.n2[0], O, (t, s) => { coala(t, env(t) * 1.2, "arregalado"); const h = KO.position.clone().add(V3(0, 0.27, 0));
    mira(h.clone().add(V3(0, 0.02, lerp(1.8, 0.95, ease(clamp(s / 0.12))))), h, 40, s, 6 * (1 - seg(s, 0.25, 0.9))); meme(); }, 1.1],
  // ===== "Ele solta quase cem cubinhos por noite..." — chuva de cubos, contador =====
  [T.n2[0], N2A, O, (t, s) => { const rot = -Math.PI / 2 - 0.4; vombate(VPOS.x, VPOS.z, rot, t); const b = traseira(rot);
    const n = Math.min(40, Math.floor(s * 18)); const R = rng(9);
    cubos.forEach((c, i) => { if (i >= n) { c.position.y = -10; return; } const a = R() * 6.28, rr = 0.15 + R() * 0.35, cm = Math.floor(i / 12); c.position.set(b.x + 0.25 + Math.cos(a) * rr * 0.6, 0.043 + cm * 0.085, b.z + Math.sin(a) * rr * 0.6); c.rotation.set(0, R() * 3, 0); });
    verTodo(V3(VPOS.x + 0.3, 0.25, VPOS.z), 1.7, -0.5 - s * 0.25, 0.7, 46, s); }],
  // "...e empilha em cima das pedras," — cubo cai na pedra; vombate do lado, inteiro
  [N2A, N2B, O, (t, s) => { const pT = O.pedraT.position; vombate(pT.x + 0.85, pT.z + 0.1, -Math.PI / 2, t);
    const c = cubos[0]; const k = clamp(s / 0.35); c.position.set(pT.x, lerp(0.9, pT.y + 0.27, k * k), pT.z); c.rotation.set(0, 0.4, 0);
    verTodo(V3(pT.x + 0.4, 0.3, pT.z), 1.9, -0.25, 0.45, 44, s); }],
  // "...pra marcar território." — carimbo
  [N2B, N2C, O, (t, s) => { const pT = O.pedraT.position; vombate(pT.x + 0.7, pT.z + 0.35, -Math.PI / 2 - 0.6, t); const c = cubos[0]; c.position.set(pT.x, pT.y + 0.27, pT.z); c.rotation.set(0, 0.4, 0);
    verTodo(V3(pT.x + 0.35, 0.3, pT.z + 0.15), 1.6, -0.15, 0.4, 44, s); }],
  // "Cubo não sai rolando!" — na rampa de pedra: a bolinha rola, o cubo fica
  [N2C, T.n3[0], O, (t, s) => { const R0 = O.rampa; const topo = V3(R0.position.x + 0.55, R0.position.y + 0.125 + 0.55 * Math.sin(0.28) + 0.05, R0.position.z);
    const c = cubos[0]; c.position.set(topo.x - 0.05, topo.y - 0.01, topo.z - 0.2); c.rotation.set(0, 0, 0.28);
    const k = Math.max(0, s - 0.15); const dx = Math.min(1.7, k * k * 2.2); bolaRola.position.set(topo.x - 0.05 - dx * Math.cos(0.28), Math.max(0.06, topo.y + 0.02 - dx * Math.sin(0.28) - Math.max(0, dx - 1.15) * 0.6), topo.z + 0.2); bolaRola.rotation.z = k * 10;
    mira(V3(R0.position.x + 0.3, 1.1, R0.position.z + 3.4), V3(R0.position.x + 0.2, 0.4, R0.position.z), 44, s, 0.5); }],
  // ===== "E o mais doido: o cubo não é feito no..." — o doutor chega pertinho (segredo) =====
  [T.n3[0], T.en[0] - 0.15, D, (t, s) => apresenta(t, s, "segredo", 1.4, 0.8, 0.1, 36)],
  // "Anus." — lousa do bumbum, preto e branco
  [T.en[0] - 0.15, T.n4[0], D, (t, s) => { apresenta(t, s, "quadro", 3.6, 3.4, -0.7, 46); const q = D.quadro.position; mira(V3(q.x + 0.15, q.y, q.z + 1.35), V3(q.x, q.y - 0.05, q.z), 40, s, 0.4); const u = pos.fin.uniforms; u.sat.value = 0.1; u.vin.value = 0.85; }],
  // "...ou, em português..."
  [T.n4[0], T.s2[0], D, (t, s) => apresenta(t, s, "fala", 1.7, 1.4, 0.35, 36, 0.08)],
  // "ÂNUUUS!" (coral) — câmera girando em volta, flashes rosa
  [T.s2[0], T.n4b[0], D, (t, s) => { apresenta(t, s, "canta", 1.2, 1.0, 0, 38); const h = cabeca(DR); const a = s * 0.9 - 0.4; mira(V3(h.x + Math.sin(a) * 1.15, h.y - 0.05, h.z + Math.cos(a) * 1.15), V3(h.x, h.y - 0.12, h.z), 38, s, 1, Math.sin(s * 3) * 0.1);
    const u = pos.fin.uniforms; u.quente.value = 0.05; u.flash.value = Math.max(0, Math.sin(s * 9)) ** 8 * 0.25; pos.bloom.strength = 0.45; }],
  // ===== "É o intestino dele que aperta o cocô e faz as quinas!" — a bola vira cubo =====
  [T.n4b[0], T.n5[0], E, (t, s) => { const k = seg(s, 1.2, 1.5); const g = E.chiclete;
    g.material.color.copy(corMarrom); g.material.emissive.setHex(0x100800);
    const aperta = 1 - 0.25 * Math.max(0, Math.sin(s * 9)); g.scale.set(aperta * (1 - k) + 0.001, (2 - aperta) * (1 - k) + 0.001, 1 - k + 0.001); g.visible = k < 1;
    cuboOlho.visible = k > 0; cuboOlho.position.copy(g.position); cuboOlho.scale.setScalar(k * (1 + Math.sin(s * 20) * 0.05 * (1 - seg(s, 1.5, 2))) + 0.001); cuboOlho.rotation.set(0, Math.sin(s * 2) * 0.4, 0);
    mira(g.position.clone().add(V3(0.15, 0.3, 1.25)), g.position.clone().add(V3(0, 0.02, 0)), 52, s, 0.8); }],
  // ===== "Esse é o JURANDIR." — sai do trailer, cartão de nome =====
  [T.n5[0], N5A, O, (t, s) => { O.porta.rotation.y = -1.6 * seg(s, 0, 0.15); const k = ease(clamp(s / 0.4));
    jura(J, t, mistura(andar(s * 1.8), TCHAU(t), k), lerp(3.95, JPORTA.x, k), lerp(-1.4, JPORTA.z, k), JROT); jOlhos(J, t, "arregalado"); boca(J, "aberta");
    close(J, lerp(1.3, 1.05, ease(s / 1.5)), 0.25, -0.15, 42, s, 1.2, -0.2); }],
  // "Ele mora no deserto, vizinho dos vombates..." — plano aberto: trailer, deserto, o vombate passa e ele dá tchau
  [N5A, N5B, O, (t, s) => { jura(J, t, TCHAU(t), JPORTA.x, JPORTA.z, JROT - 0.7); jOlhos(J, t, "aberto"); boca(J, "meia"); J.position.y = Math.abs(Math.sin(t * 7)) * 0.05;
    vombate(2.2 - s * 0.45, 0.4, -Math.PI / 2, t, 1); coala(t);
    voa(s, N5B - N5A, [1.4, 1.5, 5.4], [1.9, 1.3, 4.8], [2.5, 0.7, -0.6], [2.4, 0.7, -0.4], 50); }],
  // "...e ontem comeu um balde de beterraba." — na mesinha, NHAC NHAC
  [N5B, T.n6[0], O, (t, s) => { jura(J, t, COME(t), CAD.x, CAD.z, CADROT); mascando(J, t); jOlhos(J, t, "meio"); beterJ.visible = true; segura(J, "d", beterJ, 0.06, 0, 0.02);
    const h = cabeca(J); mira(V3(h.x - 0.15, h.y + 0.15, h.z - 1.15), V3(h.x, h.y - 0.2, h.z), 44, s, 1.4); }],
  // ===== "Hoje de manhã..." — sol nascendo, ele corre pra casinha, a porta BATE =====
  [T.n6[0], T.trono, O, (t, s) => { O.sol.position.set(60, lerp(10, 40, ease(s / 0.8)), -200); O.luz.color.setHex(0xffb070);
    const cP = O.casinha.position; const k = clamp(s / 0.65); const dest = V3(cP.x + 0.6, 0, cP.z + 1.0);
    jura(J, t, andar(s * 3.2, 1.4), lerp(dest.x + 2.2, dest.x, k), lerp(dest.z + 1.4, dest.z, k), -2.1); jOlhos(J, t, "arregalado"); boca(J, "grito"); J.visible = k < 1;
    mira(V3(cP.x + 4.2, 1.6, cP.z + 5.6), V3(cP.x + 0.8, 0.9, cP.z + 1.0), 46, s, 0.8); }],
  // ===== dentro da casinha: PRRT, SPLASH, ele olha pra baixo... vermelho =====
  [T.trono, T.boom2, C, (t, s) => { const olha = seg(t, T.olha, T.olha + 0.3);
    jura(JC, t, SENTA_VASO(t, olha), 0, -0.22, 0); jOlhos(JC, t, olha > 0.5 ? "arregalado" : "meio"); boca(JC, "fechada");
    nuvemPum(C.cena, bunda(JC), t - T.pum0, 0.35, 5, V3(0, 0, -1)); C.vermelho.intensity = t > T.splash ? 1.2 + olha * 1.2 : 0;
    const h = cabeca(JC); mira(V3(0.35, 1.55, 0.6), V3(h.x, h.y - 0.3, h.z), 56, s, 0.8); }],
  // "SOCORRO! TÁ VERMELHO!" — rosto vermelho, grito...
  [T.boom2, em("k1", 0.55), C, (t, s) => { jura(JC, t, SENTA_VASO(t, 0, 1), 0, -0.22, 0); jOlhos(JC, t, "arregalado"); boca3(JC, t, 1.4); C.vermelho.intensity = 1.0; C.luz.intensity = 0.8;
    close(JC, 0.55, 0, -0.06, lerp(44, 30, ease(clamp(s / 0.15))), s, 5 * (1 - seg(s, 0.3, 1.0))); meme(0.6); pos.fin.uniforms.sat.value = 1.4; }, 0.75],
  // ...e a casinha inteira pula lá fora, o coala acorda assustado
  [em("k1", 0.55), T.dun, O, (t, s) => { const pula = Math.abs(Math.sin(s * 14)) * 0.12 * (1 - seg(s, 0.6, 1.1)); O.corpoC.position.y = pula; O.corpoC.rotation.z = Math.sin(s * 23) * 0.05;
    coala(t, 0, "arregalado"); const cP = O.casinha.position; mira(V3(cP.x + 3.4, 1.4, cP.z + 4.6), V3(cP.x + 1.0, 1.2, cP.z + 0.5), 52, s, 2.5); }],
  // tun tun tuuun — 3 zooms
  [T.dun, T.s3[0], C, (t, s) => { jura(JC, t, SENTA_VASO(t, 0, 1), 0, -0.22, 0); jOlhos(JC, t, "arregalado"); boca(JC, "aberta"); C.vermelho.intensity = 1.0; C.luz.intensity = 0.8;
    const z = s < 0.28 ? 0 : s < 0.56 ? 1 : 2; close(JC, [1.0, 0.68, 0.42][z], [0.3, -0.25, 0][z], 0.0, 44, s, z === 2 ? 2 : 0.6, 0, [0.1, -0.1, 0][z]);
    const u = pos.fin.uniforms; u.sat.value = 1.2; u.quente.value = 0.1 + z * 0.05; u.vin.value = 0.6 + z * 0.15; }, 0.95],
  // ===== "Calma, é só a beterraaaba!" (coral) — o doutor com a beterraba / Jurandir aliviado =====
  [T.s3[0], S3B, D, (t, s) => apresenta(t, s, "beterraba", 1.7, 1.1, 0.1, 38)],
  [S3B, T.n7[0], O, (t, s) => { const cP = O.casinha.position; O.portaC.rotation.y = -1.4; jura(J, t, ALIVIO(t), cP.x + 0.75, cP.z + 1.15, 0.55); jOlhos(J, t, "fechado"); boca(J, "aberta");
    close(J, lerp(1.6, 1.25, ease(s / 1.6)), 0.1, -0.1, 44, s, 0.8, -0.15); }],
  // ===== "Cocô normal é marrom por causa da bile, um suco verde que vem do fígado." =====
  [T.n7[0], T.n8[0], E, (t, s) => { const k = seg(t, T.n7[0] + 1.0, T.n7[1] - 0.2); E.chiclete.material.color.copy(corVerde).lerp(corMarrom, k); E.chiclete.material.emissive.setHex(0x101000);
    const g = E.chiclete.position; mira(g.clone().add(V3(0.25 - s * 0.1, 0.32, lerp(1.7, 1.05, ease(s / 3)))), g.clone().add(V3(0, 0.03, 0)), 50, s); }],
  // "Três quartos dele são água..." / "...e bilhões de bactérias" (dançando em volta)
  [T.n8[0], N8B, E, (t, s) => { E.chiclete.material.color.copy(corMarrom); E.suco.material.color.setHex(0x30c0ff); const g = E.chiclete.position;
    mira(g.clone().add(V3(-0.35, 0.3, 1.2)), g.clone().add(V3(0, 0.0, 0)), 54, s, 0.8); }],
  [N8B, T.n9[0], E, (t, s) => { E.chiclete.material.color.copy(corMarrom); const g = E.chiclete.position; const q = seg(t, N8B, N8B + 0.5);
    bacs.forEach((b, i) => { const ud = b.userData, a = t * ud.v + ud.f; b.position.set(g.x + Math.cos(a) * ud.r * q, g.y + ud.h + Math.sin(t * 6 + i) * 0.04, g.z + Math.sin(a) * ud.r * q); b.rotation.y = -a; });
    mira(g.clone().add(V3(0.3, 0.45, 1.2)), g.clone().add(V3(0, 0.02, 0)), 56, s, 0.8, Math.sin(s * 2) * 0.08); }],
  // "E o cheiro? São elas soltando gás." — as bactérias soltando nuvenzinhas
  [T.n9[0], N9P, E, (t, s) => { E.chiclete.material.color.copy(corMarrom); const g = E.chiclete.position;
    bacs.forEach((b, i) => { const ud = b.userData, a = t * ud.v + ud.f; b.position.set(g.x + Math.cos(a) * ud.r, g.y + ud.h, g.z + Math.sin(a) * ud.r); b.rotation.y = -a; if (i % 3 === 0) nuvemPum(E.cena, b.position, (s - i * 0.04 + 1.2) % 1.2, 0.18, 2, V3(0, 0.5, 0), i); });
    mira(g.clone().add(V3(-0.2, 0.5, 1.1)), g.clone().add(V3(0, 0.05, 0)), 56, s, 0.8); }],
  // ...PRRRRT! lá fora: a porta da casinha abre e sai a nuvem verde
  [N9P, T.m2[0], O, (t, s) => { const cP = O.casinha.position; O.portaC.rotation.y = -1.4 * seg(t, T.pum1 - 0.2, T.pum1);
    jura(J, t, ALIVIO(t), cP.x + 0.75, cP.z + 1.1, 0.55); jOlhos(J, t, "fechado"); boca(J, "fechada"); coala(t, 0, "aberto");
    nuvemPum(O.cena, V3(cP.x + 0.6, 0.8, cP.z + 0.9), t - T.pum1, 2.2, 30, V3(1.2, 0.3, 0.6));
    mira(V3(cP.x + 1.4, 1.2, cP.z + 4.6), V3(cP.x + 0.6, 1.0, cP.z + 0.6), 52, s, 1 + 4 * (t > T.pum1 ? 1 - seg(t, T.pum1, T.pum1 + 0.6) : 0)); }],
  // coala: "Eita, que fedô!" ...e desmaia, cai do galho
  [T.m2[0], T.n10[0], O, (t, s) => { const cai = seg(t, T.m2[1] + 0.05, T.m2[1] + 0.45); coala(t, t < T.m2[1] ? env(t) * 1.3 : 0, t < T.m2[1] ? "arregalado" : "fechado", cai);
    nuvemPum(O.cena, KOPOS.clone().add(V3(1.2, -1.2, 0.2)), 1.0 + s * 0.3, 1.2, 14, V3(0.3, -0.5, 0));
    const h = KOPOS.clone().add(V3(0, 0.2 - cai * 1.2, 0)); mira(V3(h.x + 0.3, h.y + 0.1, h.z + 1.6 + cai * 1.2), h, 42, s, 0.8 + cai * 3); }],
  // ===== "Os médicos têm até uma tabela com sete tipos de cocô." =====
  [T.n10[0], T.s4[0], D, (t, s) => { D.quadro.material.map = QT; apresenta(t, s, "quadro", 1.9, 1.6, -0.3, 44); }],
  // "Do tipo pedrinha... ao tipo sopinhaaa!" (coral) — tabela grande na tela
  [T.s4[0], T.n11[0], D, (t, s) => { D.quadro.material.map = QT; apresenta(t, s, "canta", 2.2, 1.7, 0.1, 40); }],
  // ===== "Moral da história: se você cagar quadrado..." =====
  [T.n11[0], N11A, D, (t, s) => apresenta(t, s, "aponta", 1.5, 1.15, 0.15, 36)],
  // "...ou você é um vombate," — o vombate de frente, INTEIRO, com seus cubinhos
  [N11A, N11B, O, (t, s) => { vombate(VPOS.x, VPOS.z, 0.2, t); cubos.slice(0, 4).forEach((c, i) => { c.position.set(VPOS.x + 0.45 + (i % 2) * 0.1, 0.043 + Math.floor(i / 2) * 0.085, VPOS.z - 0.2); c.rotation.set(0, 0, 0); });
    verTodo(V3(VPOS.x + 0.15, 0.3, VPOS.z), 1.3, 0.2, 0.3, 42, s); }],
  // "...ou precisa de um médico." — Jurandir olhando pra câmera, preocupado
  [N11B, T.s5[0], O, (t, s) => { jura(J, t, COCA(t), JPORTA.x, JPORTA.z, JROT - 0.3); jOlhos(J, t, "arregalado"); boca(J, "fechada");
    close(J, lerp(0.9, 0.6, ease(s / 1.5)), 0, -0.05, 40, s, 1.5); }],
  // "VOMBAAATE!" (coral) — o vombate inteiro, cubo sai, câmera sobe pro céu azul
  [T.s5[0], T.fim + 1, O, (t, s) => { vombate(VPOS.x, VPOS.z, 0.2, t); coala(t, 0, "aberto"); jura(J, t, TCHAU(t), VPOS.x + 1.3, VPOS.z - 0.4, -0.6); jOlhos(J, t, "aberto"); boca(J, "aberta");
    cubos.slice(0, 4).forEach((c, i) => { c.position.set(VPOS.x + 0.45 + (i % 2) * 0.1, 0.043 + Math.floor(i / 2) * 0.085, VPOS.z - 0.2); });
    cuboSai(cubos[4], T.s5[0] + 0.8, t, traseira(0.2), V3(-0.2, 0, -1), 0.2);
    const c0 = V3(VPOS.x + 0.5, 0.4, VPOS.z); const hf = 2 * Math.atan(Math.tan(21 * Math.PI / 180) * (W / H)); const d = 2.6 * 1.3 / 2 / Math.tan(hf / 2);
    voa(s, T.fim - T.s5[0], [c0.x + 0.6, 0.8, c0.z + d], [c0.x + 0.6, 9, c0.z + d + 6], [c0.x, 0.4, c0.z], [c0.x + 20, 40, -150], 42); }],
];
const INICIO = { [O.cena.uuid]: 0, [E.cena.uuid]: T.n4b[0] - 2, [C.cena.uuid]: 0, [D.cena.uuid]: 0 };

// ---------- sobreposições 2D ----------
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 12; } g.putImageData(img, 0, 0); return c; });
function onoma(txt, x, y, px, esc, cor, t0, t, dur = 0.9, rot = 0) {
  if (t < t0 || t > t0 + dur) return;
  const k = clamp((t - t0) / 0.08); const sc = lerp(1.8, 1, ease(k)) * (1 + Math.sin((t - t0) * 40) * 0.03);
  ov.save(); ov.translate(x, y); ov.rotate(rot); ov.scale(sc, sc);
  textoPixel(ov, txt, 6, 6, px, esc, "#000"); textoPixel(ov, txt, 0, 0, px, esc, cor); ov.restore();
}
// cartão de nome: faixa inclinada que entra deslizando
function cartao(nome, sub, cor, t0, t, dur, y = 1460) {
  if (t < t0 || t > t0 + dur) return; const k = ease(clamp((t - t0) / 0.18)) * (1 - ease(clamp((t - t0 - dur + 0.15) / 0.15)));
  ov.save(); ov.translate(lerp(-W, 0, k), y); ov.rotate(-0.06);
  ov.fillStyle = "#111"; ov.fillRect(40, -20, 980, 230); ov.fillStyle = cor; ov.fillRect(60, -40, 980, 200);
  textoPixel(ov, nome, 540, -10, 22, 7.5, "#111"); if (sub) textoPixel(ov, sub, 540, 110, 10, 3.2, "#111"); ov.restore();
}
const NOMES = ["PEDRINHA", "BOLINHAS", "LINGUIÇA", "PERFEITO", "MOLINHO", "PASTA", "SOPINHA"];
function tabela(t) {
  const a = T.s4[0] - 0.1, b = T.s4[1]; if (t < a || t > b + 0.4) return;
  const k = clamp((t - a) / 0.2) * (1 - clamp((t - b - 0.1) / 0.3)); const x0 = 90, y0 = 360, w = 900, hh = 150;
  ov.save(); ov.globalAlpha = k;
  ov.fillStyle = "#141018"; ov.fillRect(x0 - 16, y0 - 16, w + 32, hh * 7 + 32); ov.fillStyle = "#f4ead8"; ov.fillRect(x0, y0, w, hh * 7);
  const atual = Math.min(6, Math.floor(clamp((t - T.s4[0]) / (T.s4[1] - T.s4[0] - 0.3)) * 7));
  for (let i = 0; i < 7; i++) {
    const y = y0 + i * hh; if (i === atual) { ov.fillStyle = "#ff9ad0"; ov.fillRect(x0, y, w, hh); }
    ov.strokeStyle = "#141018"; ov.lineWidth = 6; ov.strokeRect(x0, y, w, hh);
    textoPixel(ov, String(i + 1), x0 + 60, y + 30, 16, 5, "#141018"); desenhaTipo(ov, i, x0 + 170, y + hh / 2, 7); textoPixel(ov, NOMES[i], x0 + 700, y + 45, 12, 3.6, "#141018");
  }
  ov.restore();
}
function contador(t) {
  if (t < T.n2[0] || t > N2A) return; const n = Math.min(100, Math.floor((t - T.n2[0]) / (N2A - T.n2[0] - 0.2) * 100));
  textoPixel(ov, "×" + n, W / 2 + 6, 306, 26, 9, "#000"); textoPixel(ov, "×" + n, W / 2, 300, 26, 9, "#ffd040"); textoPixel(ov, "POR NOITE", W / 2 + 4, 484, 12, 5, "#000"); textoPixel(ov, "POR NOITE", W / 2, 480, 12, 5, "#ffffff");
}
function overlay(t) {
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  if (t > 0.2 && t < T.s1[1] + 0.2) { const b = 1 + Math.max(0, Math.sin(t * 9.6)) ** 6 * 0.06; ov.save(); ov.translate(W / 2, 0); ov.scale(b, b);
    textoPixel(ov, "VOCÊ JÁ", 6, 266, 18, 7, "#000"); textoPixel(ov, "VOCÊ JÁ", 0, 260, 18, 7, "#ffffff"); textoPixel(ov, "CAGOU", 8, 408, 22, 9, "#000"); textoPixel(ov, "CAGOU", 0, 400, 22, 9, "#ffd060");
    textoPixel(ov, "QUADRADO?", 8, 578, 20, 8, "#000"); textoPixel(ov, "QUADRADO?", 0, 570, 20, 8, "#ff70b0"); ov.restore(); }
  onoma("TUM!", 760, 1250, 16, 7, "#ffffff", T.tum0, t, 0.35, 0.1);
  cartao("VOMBATE", "mora na Austrália • faz cocô em cubo", "#ffd040", N1V + 0.15, t, T.cubos - N1V);
  onoma("PLOC!", 330, 1150, 14, 6, "#c08a50", T.cubos, t, 0.3, -0.1); onoma("PLOC!", 700, 1050, 14, 6, "#c08a50", T.cubos + 0.22, t, 0.3, 0.1); onoma("PLOC!", 520, 1250, 14, 6, "#c08a50", T.cubos + 0.44, t, 0.35);
  onoma("É O QUÊ?!", W / 2, 1450, 18, 8, "#ffe030", T.m1[0] - 0.05, t, T.m1[1] - T.m1[0] + 0.3, -0.05);
  contador(t);
  onoma("TERRITÓRIO DO VOMBATE", W / 2, 360, 11, 4.4, "#ff4040", N2B + 0.05, t, N2C - N2B - 0.05, -0.08);
  onoma("NÃO ROLA!", W / 2, 360, 16, 6, "#fff4c0", N2C + 0.7, t, T.n3[0] - N2C - 0.7);
  if (t > T.en[0] - 0.1 && t < T.n4[0]) { textoPixel(ov, "EM INGLÊS:", W / 2, 1380, 12, 4, "#e8e8e8"); textoPixel(ov, "ANUS", W / 2, 1460, 22, 9, "#ffffff"); }
  if (t > T.s2[0] && t < T.s2[1] + 0.2) { const b = 1 + Math.sin(t * 16) * 0.03; ov.save(); ov.translate(W / 2, 1480); ov.scale(b, b); textoPixel(ov, "ÂNUUUS", 6, 6, 24, 8, "#000"); textoPixel(ov, "ÂNUUUS", 0, 0, 24, 8, "#ff70b0"); ov.restore(); }
  if (t > T.n4b[0] + 0.1 && t < T.n5[0]) { textoPixel(ov, "INTESTINO", W / 2 + 5, 285, 18, 7, "#000"); textoPixel(ov, "INTESTINO", W / 2, 280, 18, 7, "#ffb0c8"); }
  onoma("QUINAS!", W / 2, 1480, 18, 7, "#ffd040", T.n4b[0] + 1.25, t, T.n5[0] - T.n4b[0] - 1.3, -0.06);
  cartao("JURANDIR", "vizinho dos vombates", "#7ad0ff", T.n5[0] + 0.15, t, N5A - T.n5[0] + 0.3);
  onoma("1 BALDE", W / 2, 340, 18, 7, "#ff4a7a", N5B + 0.3, t, T.n6[0] - N5B - 0.3, 0.05);
  onoma("NHAC", 760, 900, 12, 5, "#ff6090", T.nhac0, t, 0.25); onoma("NHAC", 330, 1000, 12, 5, "#ff6090", T.nhac2, t, 0.25); onoma("NHAC", 720, 1100, 12, 5, "#ff6090", T.nhac4, t, 0.25);
  if (t > T.n6[0] && t < T.trono) textoPixel(ov, "NO DIA SEGUINTE...", W / 2, 260, 13, 5, "#fff4c0");
  onoma("BLAM!", W / 2, 1300, 16, 7, "#ffffff", T.porta, t, 0.3, -0.1);
  onoma("PRRT", 300, 1300, 12, 6, "#8ad030", T.pum0, t, 0.4, -0.1); onoma("SPLASH", 720, 1350, 12, 6, "#a0d8ff", T.splash, t, 0.4, 0.1);
  onoma("TÁ VERMELHO!", W / 2, 1500, 16, 6, "#ff3030", T.k1[0] + 0.5, t, em("k1", 0.55) - T.k1[0] - 0.5, -0.04);
  if (t > T.n7[0] + 0.5 && t < T.n7[1]) textoPixel(ov, "BILE", W / 2, 300, 18, 7, "#90e040");
  if (t > T.n8[0] + 0.1 && t < N8B) textoPixel(ov, "75% ÁGUA", W / 2, 300, 18, 7, "#80d8ff");
  if (t > N8B && t < T.n9[0]) { textoPixel(ov, "BILHÕES DE", W / 2, 260, 14, 5, "#c0f040"); textoPixel(ov, "BACTÉRIAS", W / 2, 360, 18, 7, "#c0f040"); }
  if (t > T.n9[0] && t < N9P) textoPixel(ov, "GÁS!", W / 2, 300, 20, 8, "#8ad030");
  onoma("PRRRRRRRT!!", W / 2, 520, 18, 7, "#8ad030", T.pum1, t, 0.9, -0.08);
  onoma("EITA!", W / 2, 1450, 18, 8, "#ffe030", T.m2[0], t, T.m2[1] - T.m2[0], 0.05);
  onoma("PLOFT", 700, 1300, 14, 6, "#ffffff", T.m2[1] + 0.45, t, 0.4, 0.1);
  tabela(t);
  const f = Math.max(clamp(1 - t / 0.2), clamp((t - (T.fim - 0.8)) / 0.8));
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
}

window.__seek = async (t) => {
  const pl = PL.find((p) => t >= p[0] && t < p[1]) || PL[PL.length - 1];
  const Cn = pl[2]; const u = t - INICIO[Cn.cena.uuid];
  reset(); SHOT = t - pl[0];
  if (Cn === E) quadroEstomago(E, u, cam); else if (Cn === O) quadroOutback(O, t);
  pl[3](t, t - pl[0], u);
  if (Cn === E) { E.lanterna.position.copy(cam.position).add(V3(0.3, 0.4, 0)); E.lanterna.intensity = 2.2; pos.bloom.strength = 0.3; }
  luzRosto.position.copy(cam.position).add(V3(0.2, 0.3, 0)); C.rostoL.position.copy(cam.position).add(V3(0.2, 0.3, 0)); D.rostoL.position.copy(cam.position).add(V3(0.3, 0.3, 0));
  C.moscas.forEach((m, i) => m.position.set(Math.sin(t * (5 + i) + i) * 0.4, 1.3 + Math.sin(t * (7 + i)) * 0.3, Math.cos(t * (6 + i)) * 0.3));
  D.chama.scale.y = 1.6 + Math.sin(t * 13) * 0.3;
  // corte rápido: borrão de movimento logo depois de cada corte marcado (com whoosh no áudio)
  for (const c of T.cortes) if (t >= c && t < c + 0.14) pos.fin.uniforms.whip.value = 1 - (t - c) / 0.14;
  r.toneMappingExposure = pl[4] ?? (Cn === E ? 0.75 : Cn === O ? 0.95 : Cn === C ? 0.8 : 1.0); if (Cn === C) r.toneMappingExposure = Math.min(r.toneMappingExposure, 0.8);
  pos.render(Cn.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__dbg = () => ({ cam: cam.position.toArray().map((v) => +v.toFixed(2)), fov: cam.fov, cubo: cuboAbre.position.toArray(), pT: O.pedraT.position.toArray(), J: J.position.toArray(), vis: J.visible });
window.__pronto = true;
