// "Você já cagou quadrado?" — Ciência Emo sobre COCÔ, versão 4: DREAMCORE, psicodélico, nostálgico, escrachado.
// O DOUTOR emo de jaleco é o MESMO de sempre (criaEmo), agora numa sala emo + medicina. Os bonecos se mexem com
// ANIMAÇÕES PRONTAS (dança, tchau, sim, não, joinha, correr, sentar, pular, desmaiar...) transferidas para o nosso
// esqueleto (anima.js). Mundo: deserto de sonho rosa-lilás (sonho.js), banheiro "poolroom" do vô Jurandir,
// intestino psicodélico. Imagem: 3D em meia resolução ampliado pixelado + fita VHS + cores girando.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng, textoPixel, padraoLiso } from "../../ps1b/src/motor.js";
import { olhos, boca, fecharMao, segura } from "../../ps1b/src/boneco.js";
import { criaPos } from "./pos.js";
import { criaEstomago, quadroEstomago } from "../../chiclete/src/estomago.js";
import { criaOutback, quadroOutback } from "./outback.js";
import { deixaSonho, quadroSonho, criaTrono, criaSalaEmo, quadroSalaEmo } from "./sonho.js";
import { criaJurandir } from "./jurandir.js";
import { criaCubos, criaBeterraba, criaBacterias, quadroBumbum } from "./props.js";
import { carregaAnimacoes, poseSeq, aplicaPose } from "./anima.js";
import { ENV, T } from "../cena/dados.js";

padraoLiso(true);
const DUR = T.fim, RW = W / 2, RH = H / 2;      // 3D renderizado em 540x960 e ampliado sem suavizar (low poly nostálgico)
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, RW, RH, { bloom: 0.35, raio: 0.5, limiar: 0.8 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.02, 700);
const ov = document.getElementById("ov").getContext("2d");
const O = criaOutback(); deixaSonho(O);
const C = criaTrono(), E = criaEstomago({ dream: true });
const QB = quadroBumbum();
const D = criaSalaEmo({ quadro: QB }), DR = D.dr;
const J = criaJurandir(); O.cena.add(J);
const JC = criaJurandir(); C.cena.add(JC);
const VB = O.vombate, KO = O.coala;
const luzRosto = new THREE.PointLight(0xffe8f0, 0.8, 4, 1.5); O.cena.add(luzRosto);
await carregaAnimacoes();

// objetos
const cubos = criaCubos(40); cubos.forEach((c) => O.cena.add(c));
const cuboAbre = criaCubos(1)[0]; O.cena.add(cuboAbre);
const beterJ = criaBeterraba(); O.cena.add(beterJ);
const beterD = criaBeterraba(); beterD.scale.setScalar(1.6); D.cena.add(beterD);
const bacs = criaBacterias(E.cena, 18);
const corMarrom = new THREE.Color(0x5a3010);
E.chiclete.material = E.chiclete.material.clone();
const cuboOlho = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.42, 0.42), new THREE.MeshLambertMaterial({ color: 0x5a3416, flatShading: true }));
for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.075, 10, 8), new THREE.MeshLambertMaterial({ color: 0xffffff, emissive: 0x303030 })); o.position.set(s * 0.1, 0.08, 0.21); cuboOlho.add(o); const p = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshLambertMaterial({ color: 0x101010 })); p.position.z = 0.055; o.add(p); }
E.cena.add(cuboOlho);
const nuvemMat = new THREE.MeshLambertMaterial({ color: 0x9ad040, emissive: 0x3a6a08, transparent: true, opacity: 0.6, flatShading: true });
const fazPum = (cena) => Array.from({ length: 40 }, () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), nuvemMat); m.visible = false; cena.add(m); return m; });
const PUM = { [O.cena.uuid]: fazPum(O.cena), [E.cena.uuid]: fazPum(E.cena), [C.cena.uuid]: fazPum(C.cena) };
const poeira = Array.from({ length: 14 }, () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), new THREE.MeshLambertMaterial({ color: 0xffc0e0, transparent: true, opacity: 0.7, flatShading: true })); m.visible = false; O.cena.add(m); return m; });

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const _h = new THREE.Vector3();
const env = (t) => ENV[clamp(Math.floor(t * 30), 0, ENV.length - 1)] || 0;
const bate = (t) => Math.max(0, env(t) - env(t - 2 / 30));
const cabeca = (bon) => { bon.updateMatrixWorld(true); return bon.userData.J.cab.getWorldPosition(_h).clone(); };
const frente = (bon) => V3(Math.sin(bon.rotation.y), 0, Math.cos(bon.rotation.y));
const treme = (t, a = 1) => V3(Math.sin(t * 0.9) * 0.01 + Math.sin(t * 2.3) * 0.003, Math.sin(t * 1.1) * 0.008 + Math.sin(t * 2.9) * 0.002, 0).multiplyScalar(a);
let SHOT = 0;
function mira(p, alvo, fov, t, a = 1, rolo = 0) {
  const soco = 1 - 0.16 * Math.exp(-SHOT * 9);
  cam.fov = fov * soco; cam.updateProjectionMatrix(); cam.position.copy(p).add(treme(t, a)); cam.up.set(Math.sin(rolo), Math.cos(rolo), 0); cam.lookAt(alvo);
}
// câmera de frente pro rosto do boneco (pela direção do CORPO, não da cabeça: fica estável mesmo dançando)
function deFrente(bon, dist, lado, cima, fov, t, a = 1, olhaY = 0, rolo = 0) {
  const h = cabeca(bon); const n = frente(bon); const sd = V3(n.z, 0, -n.x);
  mira(h.clone().addScaledVector(n, dist).addScaledVector(sd, lado).add(V3(0, cima, 0)), h.clone().add(V3(0, olhaY, 0)), fov, t, a, rolo);
}
function voa(s, d, a0, a1, l0, l1, fov, a = 1, rolo = 0) { const k = ease(clamp(s / d)); mira(V3(...a0).lerp(V3(...a1), k), V3(...l0).lerp(V3(...l1), k), fov, s, a, rolo); }
function verTodo(centro, largura, ang, alt, fov, t, a = 0.6, folga = 1.35) {
  const hf = 2 * Math.atan(Math.tan((fov * Math.PI) / 360) * (W / H)); const d = (largura * folga) / 2 / Math.tan(hf / 2);
  mira(V3(centro.x + Math.sin(ang) * d, centro.y + alt, centro.z + Math.cos(ang) * d), centro, fov, t, a);
}
function boca3(bon, t, f = 1) {
  const v = ((env(t) + env(t - 1 / 30)) / 2) * f, sob = env(t) - env(t - 2 / 30);
  boca(bon, v > 0.62 ? "grito" : v > 0.4 ? (sob > 0.08 ? "o" : "aberta") : v > 0.14 ? "meia" : "fechada");
}
const pisca = (t, fase = 0) => ((t + fase) % 2.9) < 0.11;

// ---------- animação pronta + toques à mão ----------
// seq: [[clipe, inicio(s no tempo do vídeo), {vel, desde, segure}], ...]
function anima(bon, seq, t, extra = {}) { aplicaPose(bon, poseSeq(seq, t), extra); }
// o doutor falando: alterna animações prontas de quem explica + acenos de cabeça no ritmo da voz
const FALA = ["agree", "Yes", "idle", "headShake", "ThumbsUp", "agree", "No", "idle"];
function doutorFala(t, t0, lista = FALA, troca = 1.6) {
  const seq = [[lista[0], t0, { desde: 0.2 }]]; for (let k = 1; t0 + k * troca <= t + 0.01; k++) seq.push([lista[k % lista.length], t0 + k * troca, { desde: 0.2 }]);
  anima(DR, seq, t, { cabeca: [bate(t) * 0.7 - 0.05, Math.sin(t * 0.8) * 0.08, Math.sin(t * 0.6) * 0.06] });
}
function rostoDr(t, tipo = "fala") {
  olhos(DR, tipo === "canta" ? (env(t) > 0.5 ? "fechado" : "meio") : pisca(t) ? "fechado" : env(t) > 0.85 ? "arregalado" : (t % 5) < 2.5 ? "meio" : "aberto");
  boca3(DR, t, 1.25); fecharMao(DR, 0.35);
}
// enquadra o doutor sempre CENTRALIZADO, de frente (corrige o "segundo 53" do v3)
function apresenta(t, s, d0 = 1.9, d1 = 1.6, lado = 0.1, fov = 38, rolo = 0, desce = 0.2) {
  DR.position.set(0, 0, 0); DR.rotation.set(0, 0, 0); rostoDr(t, D.modo);
  DR.updateMatrixWorld(true); const h = DR.userData.J.cab.getWorldPosition(V3(0, 0, 0)); const d = lerp(d0, d1, ease(clamp(s / 2.5)));
  mira(V3(h.x + lado, h.y - 0.05, h.z + d), V3(h.x, h.y - desce, h.z), fov, s, 1.2, rolo + Math.sin(t * 0.7) * 0.05);
}
// ---------- Jurandir ----------
function jura(bon, t, x, z, rot, seq, extra = {}) {
  bon.visible = true; bon.position.set(x, 0, z); bon.rotation.set(0, rot, 0); anima(bon, seq, t, extra);
  bon.userData.fios(t); bon.userData.meleca(0.03 + 0.11 * Math.pow((t * 0.45) % 1, 1.6)); fecharMao(bon, 0.4 + Math.sin(t * 2) * 0.2);
}
const jOlhos = (bon, t, tipo) => olhos(bon, pisca(t, 1.3) && tipo !== "fechado" ? "fechado" : tipo);

// ---------- vombate e coala ----------
const VPOS = V3(0.6, 0, 0.55);
function vombate(x, z, rot, t, anda = 0) { VB.visible = true; VB.position.set(x, anda ? Math.abs(Math.sin(t * 10)) * 0.025 : 0, z); VB.rotation.set(0, rot, anda ? Math.sin(t * 10) * 0.04 : 0); VB.userData.anima(t, anda); }
const traseira = (rot) => V3(VB.position.x - Math.sin(rot) * 0.5, 0.25, VB.position.z - Math.cos(rot) * 0.5);
function cuboSai(c, ini, t, base, dir, dist) {
  const s = t - ini; if (s < 0) { c.position.y = -10; return; }
  const k = clamp(s / 0.22); c.position.set(base.x + dir.x * dist * k, lerp(base.y, 0.043, k * k), base.z + dir.z * dist * k); c.rotation.set(0, 0, 0);
}
const KOPOS = KO.position.clone();
function coala(t, fala = 0, olho = "aberto", cai = 0) {
  KO.userData.fala(fala); KO.userData.olhos(olho === "aberto" && pisca(t, 0.7) ? "fechado" : olho);
  if (cai > 0) { const k = clamp(cai); KO.position.set(KOPOS.x + k * 0.3, lerp(KOPOS.y, 0.25, k * k), KOPOS.z + k * 0.2); KO.rotation.set(-1.4 * k, 0, 0.8 * k); }
  else { KO.position.copy(KOPOS); KO.rotation.set(0, 0, 0); }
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
const bunda = (bon) => { bon.updateMatrixWorld(true); const p = bon.userData.J.quadril.getWorldPosition(V3(0, 0, 0)); return p.addScaledVector(frente(bon), -0.25); };

const reset = () => {
  for (const k in PUM) { PUM[k].forEach((m) => (m.visible = false)); PUM[k].used = 0; }
  poeira.forEach((m) => (m.visible = false));
  VB.visible = false; J.visible = false; cubos.forEach((c) => (c.position.y = -10)); cuboAbre.position.y = -10;
  beterJ.visible = false; beterD.visible = false; bacs.forEach((b) => (b.position.y = -10)); cuboOlho.visible = false; E.chiclete.visible = true; E.chiclete.scale.setScalar(1);
  C.vermelho.intensity = 0; D.quadro.material.map = QB; D.modo = "fala"; coala(0); O.portaC.rotation.y = 0; O.corpoC.position.set(0, 0, 0); O.corpoC.rotation.set(0, 0, 0); O.porta.rotation.y = 0;
  pos.bloom.strength = 0.35;
  const u = pos.fin.uniforms; u.sat.value = 1.22; u.quente.value = 0.03; u.vin.value = 0.42; u.sharp.value = 0.35; u.ca.value = 2.2; u.barril.value = 0.09; u.onda.value = 0; u.whip.value = 0; u.flash.value = 0; u.psico.value = 0; u.vhs.value = 0.7; u.niveis.value = 22;
};
const meme = (forte = 1) => { const u = pos.fin.uniforms; u.sat.value = 1.9; u.sharp.value = 1.4; u.ca.value = 8 * forte; u.barril.value = 0.18; u.psico.value = 0.5 * forte; };
const sonho = (k = 1) => { const u = pos.fin.uniforms; u.onda.value = 0.35 * k; u.psico.value = Math.max(u.psico.value, 0.12 * k); };

const em = (k, f) => T[k][0] + (T[k][1] - T[k][0]) * f;
const N1A = em("n1", 0.18), N1V = em("n1", 0.42);           // "Não?" | "Pois esse bicho aqui..." | "...caga cubo. Todo santo dia."
const N2A = em("n2", 0.34), N2B = em("n2", 0.6);           // cem cubinhos | empilha nas pedras | território, otário
const N5A = em("n5", 0.36);                                // "Esse é o vô Jurandir." | "Ontem ele comeu..."
const N7A = em("n7", 0.3), N7B = em("n7", 0.62);           // água | fibra, comida velha | bactérias peidando
const N11A = em("n11", 0.42), N11B = em("n11", 0.66);      // moral | ou é um vombate | ou corre pro médico, cagão
const S3B = em("s3", 0.5);
const A1 = 1.25;

const PL = [
  // ===== GANCHO: cubo GIGANTE de cocô cai do céu de sonho, TUM =====
  [0, A1, O, (t, s) => {
    const k = clamp(s / 0.95); const pT = O.pedraT.position; cuboAbre.scale.setScalar(2.4);
    cuboAbre.position.set(pT.x, lerp(5, pT.y + 0.35, k * k) + (k >= 1 ? Math.abs(Math.sin((s - 0.95) * 16)) * 0.06 * Math.exp(-(s - 0.95) * 6) : 0), pT.z); cuboAbre.rotation.set(s * 3 * (1 - k), s * 4 * (1 - k), 0);
    if (s > 0.95) poeira.forEach((m, i) => { const a = i / 14 * Math.PI * 2, q = (s - 0.95); m.visible = true; m.position.set(pT.x + Math.cos(a) * (0.3 + q * 1.4), pT.y + 0.1 + q * 0.4, pT.z + Math.sin(a) * (0.3 + q * 1.4)); m.scale.setScalar(0.05 + q * 0.12); });
    mira(V3(pT.x + 0.9, 0.5, pT.z + 2.7), V3(pT.x, Math.max(0.55, cuboAbre.position.y + 0.2), pT.z), 54, s, k >= 1 ? 5 * Math.exp(-(s - 0.95) * 8) : 0.5); sonho(0.6); }],
  // o doutor DANÇA e canta em coral: "Você já cagou... quadradooo?"
  [A1, em("s1", 0.55), D, (t, s) => { D.modo = "canta"; anima(DR, [["SambaDance", A1, { desde: 3 }]], t); apresenta(t, s, 3.6, 3.3, 0.15, 40, 0, 0.02); sonho(0.4); }],
  [em("s1", 0.55), T.n1[0], D, (t, s) => { D.modo = "canta"; anima(DR, [["SambaDance", A1, { desde: 3 }]], t); apresenta(t, s, 2.8, 2.5, -0.05, 40, -0.1, 0.0); pos.fin.uniforms.psico.value = 0.45; pos.bloom.strength = 0.6; }],
  // "Não?" — balança a cabeça, cara de deboche
  [T.n1[0], N1A, D, (t, s) => { anima(DR, [["No", T.n1[0] - 0.3]], t); apresenta(t, s, 2.4, 2.2, 0.1, 38, 0, 0.35); }],
  // "Pois esse bicho aqui..." — o vombate sai da toca, INTEIRO na tela, cartão de nome
  [N1A, N1V, O, (t, s) => { const k = ease(clamp(s / 0.45)); vombate(0.6, lerp(-0.7, VPOS.z, k), 0, t, k < 1); coala(t); verTodo(V3(0.6, 0.3, 0.1), 1.6, 0.35, 0.35, 44, s); sonho(0.3); }],
  // "...caga CUBO. Todo santo dia." — de lado, os cubos saindo um atrás do outro
  [N1V, T.boom, O, (t, s) => { const rot = -Math.PI / 2; vombate(VPOS.x, VPOS.z, rot, t); const b = traseira(rot);
    const t1 = T.cubos; cubos.slice(0, 3).forEach((c, i) => cuboSai(c, t1 + i * 0.22, t, b, V3(1, 0, 0), 0.12 + i * 0.11));
    cuboSai(cubos[3], N1V + 0.25, t, b, V3(1, 0, 0.6), 0.5);
    VB.position.y = [0, 0.22, 0.44].some((d) => t - t1 > d && t - t1 < d + 0.08) ? 0.03 : 0;
    verTodo(V3(VPOS.x + 0.25, 0.28, VPOS.z), 1.5, 0.12, 0.25, 42, s); }],
  // ZOOM DE MEME no coala: "É o quê?!" (trovão, tudo derrete)
  [T.boom, T.n2[0], O, (t, s) => { coala(t, env(t) * 1.2, "arregalado"); const h = KO.position.clone().add(V3(0, 0.27, 0));
    mira(h.clone().add(V3(0, 0.02, lerp(1.8, 0.9, ease(clamp(s / 0.12))))), h, 40, s, 6 * (1 - seg(s, 0.25, 0.9))); meme(); pos.fin.uniforms.onda.value = 0.8; }, 1.1],
  // ===== "Quase cem cubinhos de bosta por noite!" — chuva de cubos + contador =====
  [T.n2[0], N2A, O, (t, s) => { const rot = -Math.PI / 2 - 0.4; vombate(VPOS.x, VPOS.z, rot, t); const b = traseira(rot);
    const n = Math.min(40, Math.floor(s * 18)); const R = rng(9);
    cubos.forEach((c, i) => { if (i >= n) { c.position.y = -10; return; } const a = R() * 6.28, rr = 0.15 + R() * 0.35, cm = Math.floor(i / 12); c.position.set(b.x + 0.25 + Math.cos(a) * rr * 0.6, 0.043 + cm * 0.085, b.z + Math.sin(a) * rr * 0.6); c.rotation.set(0, R() * 3, 0); });
    verTodo(V3(VPOS.x + 0.3, 0.25, VPOS.z), 1.7, -0.5 - s * 0.25, 0.7, 46, s); sonho(0.3); }],
  // "E ele empilha tudo em cima das pedras" — torre de cubos na pedra, vombate do lado
  [N2A, N2B, O, (t, s) => { const pT = O.pedraT.position; vombate(pT.x + 0.85, pT.z + 0.1, -Math.PI / 2, t);
    for (let i = 0; i < 4; i++) { const c = cubos[i]; const k = clamp((s - i * 0.3) / 0.3); c.position.set(pT.x + (i % 2) * 0.02, lerp(1.2, pT.y + 0.27 + i * 0.085, k * k), pT.z); c.rotation.set(0, 0.4 + i * 0.3, 0); }
    verTodo(V3(pT.x + 0.4, 0.35, pT.z), 1.9, -0.25, 0.45, 44, s); }],
  // "pra avisar: esse território é meu, otário." — o vombate encara a câmera
  [N2B, T.n3[0], O, (t, s) => { const pT = O.pedraT.position; vombate(pT.x + 0.7, pT.z + 0.5, 0.25, t);
    for (let i = 0; i < 4; i++) { const c = cubos[i]; c.position.set(pT.x + (i % 2) * 0.02, pT.y + 0.27 + i * 0.085, pT.z); c.rotation.set(0, 0.4 + i * 0.3, 0); }
    const h = VB.position.clone().add(V3(0, 0.3, 0.3)); mira(h.clone().add(V3(0.1, 0.12, lerp(1.4, 1.0, ease(s / 2)))), h, 42, s, 0.8); sonho(0.25); }],
  // ===== "E o mais bizarro: o cubo não é feito no..." — o doutor chega pertinho (segredo) =====
  [T.n3[0], T.en[0] - 0.15, D, (t, s) => { anima(DR, [["sneak_pose", T.n3[0]]], t, { cabeca: [0.15, 0, 0.1] }); apresenta(t, s, 2.4, 1.8, 0.1, 38, 0, 0.3); }],
  // "Anus." — lousa do bumbum, preto e branco
  [T.en[0] - 0.15, T.n4[0], D, (t, s) => { doutorFala(t, T.en[0]); rostoDr(t); const q = D.quadro.position; mira(V3(q.x + 0.15, q.y, q.z + 1.35), V3(q.x, q.y - 0.05, q.z), 40, s, 0.4); const u = pos.fin.uniforms; u.sat.value = 0.1; u.vin.value = 0.85; }],
  // "...ou, em bom português..."
  [T.n4[0], T.s2[0], D, (t, s) => { anima(DR, [["agree", T.n4[0]]], t); apresenta(t, s, 2.5, 2.2, 0.3, 38, 0.06, 0.35); }],
  // "ÂNUUUS!" (coral) — o doutor sambando, câmera girando, flashes rosa
  [T.s2[0], T.n4b[0], D, (t, s) => { D.modo = "canta"; anima(DR, [["SambaDance", T.s2[0], { desde: 1.5 }]], t); apresenta(t, s, 1.4, 1.2, 0, 40);
    const h = cabeca(DR); const a = s * 0.9 - 0.4; mira(V3(h.x + Math.sin(a) * 3.4, h.y - 0.2, h.z + Math.cos(a) * 3.4), V3(h.x, h.y - 0.6, h.z), 40, s, 1, Math.sin(s * 3) * 0.1);
    const u = pos.fin.uniforms; u.flash.value = Math.max(0, Math.sin(s * 9)) ** 8 * 0.25; u.psico.value = 0.5; pos.bloom.strength = 0.6; }],
  // ===== "É o intestino que esmaga a bosta e faz as quinas." — a bola vira cubo =====
  [T.n4b[0], T.n5[0], E, (t, s) => { const k = seg(s, 1.4, 1.7); const g = E.chiclete;
    g.material.color.copy(corMarrom); g.material.emissive.setHex(0x100800);
    const aperta = 1 - 0.28 * Math.max(0, Math.sin(s * 9)); g.scale.set(aperta * (1 - k) + 0.001, (2 - aperta) * (1 - k) + 0.001, 1 - k + 0.001); g.visible = k < 1;
    cuboOlho.visible = k > 0; cuboOlho.position.copy(g.position); cuboOlho.scale.setScalar(k * (1 + Math.sin(s * 20) * 0.05 * (1 - seg(s, 1.7, 2.2))) + 0.001); cuboOlho.rotation.set(0, Math.sin(s * 2) * 0.4, 0);
    mira(g.position.clone().add(V3(0.15, 0.3, 1.25)), g.position.clone().add(V3(0, 0.02, 0)), 52, s, 0.8); pos.fin.uniforms.psico.value = 0.6; pos.fin.uniforms.onda.value = 0.5; }],
  // ===== "Esse é o vô Jurandir." — sai do trailer dando TCHAU (animação pronta) =====
  [T.n5[0], N5A, O, (t, s) => { O.porta.rotation.y = -1.6 * seg(s, 0, 0.15);
    jura(J, t, 3.7, -0.95, -0.15, [["Walking", T.n5[0] - 1], ["Wave", T.n5[0] + 0.35]]); J.position.z = lerp(-1.4, -0.95, ease(clamp(s / 0.4))); jOlhos(J, t, "arregalado"); boca(J, "aberta");
    deFrente(J, lerp(3.0, 2.6, ease(s / 1.5)), 0.2, 0.0, 44, s, 1, -0.5); sonho(0.3); }],
  // "Ontem ele comeu um balde inteiro de beterraba..." — sentado, NHAC NHAC
  [N5A, T.n6[0], O, (t, s) => { jura(J, t, 2.3, 1.15, Math.PI - 0.3, [["Sitting", N5A - 2, { segure: true }]]);
    const Jj = J.userData.J; Jj.ombrod.rotation.set(-1.3 + Math.max(0, Math.sin(t * 7)) * 0.35, 0, -0.3); Jj.cotd.rotation.set(-1.9, 0, 0);
    boca(J, Math.floor(t * 5) % 2 ? "aberta" : "fechada"); jOlhos(J, t, "meio"); beterJ.visible = true; segura(J, "d", beterJ, 0.06, 0, 0.02);
    deFrente(J, 2.1, -0.15, 0.1, 44, s, 1.2, -0.45); }],
  // ===== "Hoje de manhã..." — ele CORRE pela areia até a casinha, a porta BATE =====
  [T.n6[0], T.trono, O, (t, s) => { const cP = O.casinha.position; const k = clamp(s / 0.7); const dest = V3(cP.x + 0.6, 0, cP.z + 1.0);
    jura(J, t, lerp(dest.x + 2.4, dest.x, k), lerp(dest.z + 1.5, dest.z, k), -2.1, [["Running", T.n6[0], { vel: 1.4 }]]); jOlhos(J, t, "arregalado"); boca(J, "grito"); J.visible = k < 1;
    mira(V3(cP.x + 4.2, 1.6, cP.z + 5.6), V3(cP.x + 0.8, 0.9, cP.z + 1.0), 46, s, 0.8); sonho(0.4); }],
  // ===== no TRONO (sala de azulejo infinita): PRRT, SPLASH, ele olha pra baixo... vermelho =====
  [T.trono, T.boom2, C, (t, s) => { const olha = seg(t, T.olha, T.olha + 0.3);
    jura(JC, t, 0, -0.12, 0, [["Sitting", T.trono - 2, { segure: true }]], { cabeca: [0.2 + olha * 0.7, 0, 0], dy: 0.05 }); jOlhos(JC, t, olha > 0.5 ? "arregalado" : "meio"); boca(JC, "fechada");
    nuvemPum(C.cena, bunda(JC), t - T.pum0, 0.35, 5, V3(0, 0, -1)); C.vermelho.intensity = t > T.splash ? 1.2 + olha * 1.5 : 0;
    const h = cabeca(JC); mira(V3(0.9, 1.5, 1.9), V3(h.x, h.y - 0.35, h.z), 52, s, 0.8); sonho(0.4); }],
  // "SOCORRO! TÔ CAGANDO SANGUE!" — pula da privada gritando
  [T.boom2, em("k1", 0.6), C, (t, s) => { jura(JC, t, 0, -0.12, 0, [["Jump", T.boom2 - 0.15, { segure: true }]]); jOlhos(JC, t, "arregalado"); boca3(JC, t, 1.4); C.vermelho.intensity = 2.5;
    deFrente(JC, 2.9, 0, -0.25, lerp(52, 42, ease(clamp(s / 0.15))), s, 5 * (1 - seg(s, 0.3, 1.0))); meme(0.7); pos.fin.uniforms.quente.value = 0.12; }, 0.85],
  // ...e lá fora a casinha inteira pula, o coala acorda assustado
  [em("k1", 0.6), T.dun, O, (t, s) => { const pula = Math.abs(Math.sin(s * 14)) * 0.12 * (1 - seg(s, 0.6, 1.1)); O.corpoC.position.y = pula; O.corpoC.rotation.z = Math.sin(s * 23) * 0.05;
    coala(t, 0, "arregalado"); const cP = O.casinha.position; mira(V3(cP.x + 3.4, 1.4, cP.z + 4.6), V3(cP.x + 1.0, 1.2, cP.z + 0.5), 52, s, 2.5); sonho(0.6); }],
  // tun tun tuuun — 3 zooms na cara dele
  [T.dun, T.s3[0], C, (t, s) => { jura(JC, t, 0, -0.12, 0, [["Sitting", T.dun - 2, { segure: true }]], { cabeca: [-0.1, 0, 0], dy: 0.05 }); jOlhos(JC, t, "arregalado"); boca(JC, "aberta"); C.vermelho.intensity = 2.0;
    const z = s < 0.28 ? 0 : s < 0.56 ? 1 : 2; deFrente(JC, [1.0, 0.68, 0.42][z], [0.3, -0.25, 0][z], 0.0, 44, s, z === 2 ? 2 : 0.6, 0, [0.1, -0.1, 0][z]);
    const u = pos.fin.uniforms; u.sat.value = 1.3; u.quente.value = 0.1 + z * 0.05; u.vin.value = 0.6 + z * 0.15; u.psico.value = z * 0.2; }, 0.95],
  // ===== "Calma, é só a beterraaaba!" (coral) — o doutor com a beterraba / o vô DANÇA de alívio =====
  [T.s3[0], S3B, D, (t, s) => { D.modo = "canta"; anima(DR, [["SambaDance", T.s3[0], { desde: 7 }]], t); beterD.visible = true; segura(DR, "d", beterD, 0.07, 0, 0.02); apresenta(t, s, 3.5, 3.1, 0.1, 40, 0, 0.55); sonho(0.4); }],
  [S3B, T.n7[0], O, (t, s) => { const cP = O.casinha.position; O.portaC.rotation.y = -1.4; jura(J, t, cP.x + 0.8, cP.z + 1.3, 0.55, [["SambaDance", S3B, { desde: 4 }]]); jOlhos(J, t, "fechado"); boca(J, "aberta");
    deFrente(J, lerp(3.5, 3.1, ease(s / 1.6)), 0.1, -0.2, 46, s, 0.8, -0.6); sonho(0.7); }],
  // ===== "Bosta é três quartos água." =====
  [T.n7[0], N7A, E, (t, s) => { E.chiclete.material.color.copy(corMarrom); E.suco.material.color.setHex(0x30c0ff); const g = E.chiclete.position;
    mira(g.clone().add(V3(-0.35, 0.3, 1.2)), g.clone().add(V3(0, 0.0, 0)), 54, s, 0.8); pos.fin.uniforms.psico.value = 0.4; }],
  // "O resto? Fibra, comida velha..." — comida passando
  [N7A, N7B, E, (t, s) => { E.chiclete.material.color.copy(corMarrom); const g = E.chiclete.position;
    mira(g.clone().add(V3(0.5, 0.15, 1.6 - s * 0.2)), g.clone().add(V3(0, -0.1, -0.5)), 54, s, 0.8, 0.1); pos.fin.uniforms.psico.value = 0.4; }],
  // "...e bilhões de bactérias peidando lá dentro." — bactérias dançando e soltando nuvenzinhas
  [N7B, T.pum1, E, (t, s) => { E.chiclete.material.color.copy(corMarrom); const g = E.chiclete.position; const q = seg(s, 0, 0.5);
    bacs.forEach((b, i) => { const ud = b.userData, a = t * ud.v + ud.f; b.position.set(g.x + Math.cos(a) * ud.r * q, g.y + ud.h + Math.sin(t * 6 + i) * 0.04, g.z + Math.sin(a) * ud.r * q); b.rotation.y = -a;
      if (i % 3 === 0) nuvemPum(E.cena, b.position, (s - i * 0.04 + 1.2) % 1.2, 0.18, 2, V3(0, 0.5, 0), i); });
    mira(g.clone().add(V3(0.3, 0.45, 1.2)), g.clone().add(V3(0, 0.02, 0)), 56, s, 0.8, Math.sin(s * 2) * 0.08); pos.fin.uniforms.psico.value = 0.6; pos.fin.uniforms.onda.value = 0.4; }],
  // PRRRRRT! lá fora: a porta da casinha abre e sai a nuvem verde
  [T.pum1, T.m2[0], O, (t, s) => { const cP = O.casinha.position; O.portaC.rotation.y = -1.4 * seg(t, T.pum1 - 0.1, T.pum1 + 0.1);
    jura(J, t, cP.x + 0.8, cP.z + 1.2, 0.55, [["idle", T.pum1]]); jOlhos(J, t, "fechado"); boca(J, "meia"); coala(t, 0, "aberto");
    nuvemPum(O.cena, V3(cP.x + 0.6, 0.8, cP.z + 0.9), t - T.pum1, 2.2, 30, V3(1.2, 0.3, 0.6));
    mira(V3(cP.x + 1.4, 1.2, cP.z + 4.6), V3(cP.x + 0.6, 1.0, cP.z + 0.6), 52, s, 1 + 4 * (1 - seg(s, 0, 0.6))); sonho(0.5); }],
  // coala: "Eita, que fedô!" ...e desmaia, cai do galho (PLOFT só aqui dentro)
  [T.m2[0], T.n11[0], O, (t, s) => { const cai = seg(t, T.m2[1] + 0.05, T.m2[1] + 0.4); coala(t, t < T.m2[1] ? env(t) * 1.3 : 0, t < T.m2[1] ? "arregalado" : "fechado", cai);
    nuvemPum(O.cena, KOPOS.clone().add(V3(1.2, -1.2, 0.2)), 1.0 + s * 0.3, 1.2, 14, V3(0.3, -0.5, 0));
    const h = KOPOS.clone().add(V3(0, 0.2 - cai * 1.2, 0)); mira(V3(h.x + 0.3, h.y + 0.1, h.z + 1.6 + cai * 1.2), h, 42, s, 0.8 + cai * 3); pos.fin.uniforms.psico.value = 0.3; }],
  // ===== "Moral da história: se você cagou quadrado..." — o doutor de frente, centralizado =====
  [T.n11[0], N11A, D, (t, s) => { doutorFala(t, T.n11[0], ["agree", "ThumbsUp", "Yes"], 1.2); apresenta(t, s, 2.5, 2.1, 0.1, 38, 0, 0.35); }],
  // "...ou você é um vombate," — o vombate de frente, INTEIRO, com a torre de cubos
  [N11A, N11B, O, (t, s) => { vombate(VPOS.x, VPOS.z, 0.2, t); cubos.slice(0, 4).forEach((c, i) => { c.position.set(VPOS.x + 0.45 + (i % 2) * 0.1, 0.043 + Math.floor(i / 2) * 0.085, VPOS.z - 0.2); c.rotation.set(0, 0, 0); });
    verTodo(V3(VPOS.x + 0.15, 0.3, VPOS.z), 1.3, 0.2, 0.3, 42, s); sonho(0.3); }],
  // "...ou corre pro médico, cagão." — o vô CORRE desesperado em direção à câmera
  [N11B, T.s5[0], O, (t, s) => { jura(J, t, 1.2, lerp(-3, 1.2, ease(clamp(s / 1.8))), 0, [["Running", N11B, { vel: 1.3 }]]); jOlhos(J, t, "arregalado"); boca(J, "grito");
    deFrente(J, 3.0, 0.15, 0.0, 46, s, 1.6, -0.55); sonho(0.6); }],
  // "VOMBAAATE!" (coral) — o vô e o vombate dançando, câmera sobe pro céu de sonho
  [T.s5[0], T.fim + 1, O, (t, s) => { vombate(VPOS.x, VPOS.z, 0.2, t); VB.position.y = Math.abs(Math.sin(t * 8)) * 0.06; coala(t, 0, "aberto");
    jura(J, t, VPOS.x + 0.85, VPOS.z + 0.05, -0.35, [["SambaDance", T.s5[0], { desde: 9 }]]); jOlhos(J, t, "fechado"); boca(J, "aberta");
    cubos.slice(0, 4).forEach((c, i) => { c.position.set(VPOS.x + 0.45 + (i % 2) * 0.1, 0.043 + Math.floor(i / 2) * 0.085, VPOS.z - 0.2); });
    const c0 = V3(VPOS.x + 0.45, 0.6, VPOS.z); voa(Math.max(0, s - 1.4), T.fim - T.s5[0] - 1.4, [c0.x, 1.0, c0.z + 4.4], [c0.x + 0.4, 8, c0.z + 9], [c0.x, 0.5, c0.z], [c0.x + 20, 30, -150], 44); sonho(0.8); pos.fin.uniforms.psico.value = 0.5; }],
];
const INICIO = { [O.cena.uuid]: 0, [E.cena.uuid]: T.n4b[0] - 2, [C.cena.uuid]: 0, [D.cena.uuid]: 0 };

// ---------- sobreposições 2D (cada texto só vive DENTRO do seu plano) ----------
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 14; } g.putImageData(img, 0, 0); return c; });
let PLANO = [0, 0];
function onoma(txt, x, y, px, esc, cor, t0, t, dur = 0.9, rot = 0) {
  if (t < t0 || t > t0 + dur || t0 < PLANO[0] - 0.05 || t >= PLANO[1]) return;     // nunca vaza pro plano seguinte
  const k = clamp((t - t0) / 0.08); const sc = lerp(1.8, 1, ease(k)) * (1 + Math.sin((t - t0) * 40) * 0.03);
  ov.save(); ov.translate(x, y); ov.rotate(rot); ov.scale(sc, sc);
  textoPixel(ov, txt, 6, 6, px, esc, "#000"); textoPixel(ov, txt, 0, 0, px, esc, cor); ov.restore();
}
function cartao(nome, sub, cor, t0, t, dur, y = 1460) {
  if (t < t0 || t > t0 + dur) return; const k = ease(clamp((t - t0) / 0.18)) * (1 - ease(clamp((t - t0 - dur + 0.15) / 0.15)));
  ov.save(); ov.translate(lerp(-W, 0, k), y); ov.rotate(-0.06);
  ov.fillStyle = "#111"; ov.fillRect(40, -20, 980, 230); ov.fillStyle = cor; ov.fillRect(60, -40, 980, 200);
  textoPixel(ov, nome, 540, -10, 22, 7.5, "#111"); if (sub) textoPixel(ov, sub, 540, 110, 10, 3.2, "#111"); ov.restore();
}
function contador(t) {
  if (t < T.n2[0] || t > N2A) return; const n = Math.min(100, Math.floor((t - T.n2[0]) / (N2A - T.n2[0] - 0.2) * 100));
  textoPixel(ov, "×" + n, W / 2 + 6, 306, 26, 9, "#000"); textoPixel(ov, "×" + n, W / 2, 300, 26, 9, "#ffd040"); textoPixel(ov, "POR NOITE", W / 2 + 4, 484, 12, 5, "#000"); textoPixel(ov, "POR NOITE", W / 2, 480, 12, 5, "#ffffff");
}
// carimbo de VHS: "PLAY ▶" + data, piscando (nostalgia de fita)
function vhs(t) {
  if (Math.floor(t * 1.2) % 2 === 0) textoPixel(ov, "PLAY ▶", 70, 70, 12, 4, "#f0f0f0", "left");
  textoPixel(ov, "SP  0:" + String(Math.floor(t)).padStart(2, "0"), 70, 140, 9, 3.4, "#f0f0f0", "left");
  textoPixel(ov, "DEZ. 19 1998", 640, H - 150, 10, 3.6, "#f0e0a0", "left");
}
function overlay(t) {
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  if (t > 0.2 && t < T.s1[1] + 0.15) { const b = 1 + Math.max(0, Math.sin(t * 9.6)) ** 6 * 0.06; ov.save(); ov.translate(W / 2, 0); ov.scale(b, b);
    textoPixel(ov, "VOCÊ JÁ", 6, 216, 18, 7, "#000"); textoPixel(ov, "VOCÊ JÁ", 0, 210, 18, 7, "#ffffff"); textoPixel(ov, "CAGOU", 8, 348, 22, 9, "#000"); textoPixel(ov, "CAGOU", 0, 340, 22, 9, "#ffd060");
    textoPixel(ov, "QUADRADO?", 8, 508, 20, 8, "#000"); textoPixel(ov, "QUADRADO?", 0, 500, 20, 8, "#ff70b0"); ov.restore(); }
  onoma("TUM!", 760, 1250, 16, 7, "#ffffff", T.tum0, t, 0.3, 0.1);
  onoma("NÃO?", W / 2, 1450, 20, 8, "#ffffff", T.n1[0], t, N1A - T.n1[0], -0.06);
  cartao("VOMBATE", "Austrália • caga cubo", "#ffd040", N1A + 0.1, t, N1V - N1A - 0.05);
  onoma("CAGA CUBO", W / 2, 330, 16, 6.5, "#ffe0a0", N1V + 0.05, t, T.cubos - N1V, -0.04);
  onoma("PLOC!", 330, 1150, 14, 6, "#c08a50", T.cubos, t, 0.3, -0.1); onoma("PLOC!", 700, 1050, 14, 6, "#c08a50", T.cubos + 0.22, t, 0.3, 0.1); onoma("PLOC!", 520, 1250, 14, 6, "#c08a50", T.cubos + 0.44, t, 0.3);
  onoma("É O QUÊ?!", W / 2, 1450, 18, 8, "#ffe030", T.boom, t, T.m1[1] - T.boom + 0.3, -0.05);
  contador(t);
  onoma("TORRE DE BOSTA", W / 2, 340, 13, 5.2, "#ffd040", N2A + 0.3, t, N2B - N2A - 0.3, 0.04);
  onoma("TERRITÓRIO MEU", W / 2, 320, 13, 5.2, "#ff4060", N2B + 0.1, t, 1.5, -0.08);
  onoma("OTÁRIO", W / 2, 1450, 22, 9, "#ffffff", T.n3[0] - 0.9, t, 0.9, 0.06);
  if (t > T.en[0] - 0.1 && t < T.n4[0]) { textoPixel(ov, "EM INGLÊS:", W / 2, 1380, 12, 4, "#e8e8e8"); textoPixel(ov, "ANUS", W / 2, 1460, 22, 9, "#ffffff"); }
  if (t > T.s2[0] && t < T.s2[1] + 0.2) { const b = 1 + Math.sin(t * 16) * 0.03; ov.save(); ov.translate(W / 2, 1480); ov.scale(b, b); textoPixel(ov, "ÂNUUUS", 6, 6, 24, 8, "#000"); textoPixel(ov, "ÂNUUUS", 0, 0, 24, 8, "#ff70b0"); ov.restore(); }
  if (t > T.n4b[0] + 0.1 && t < T.n5[0]) { textoPixel(ov, "INTESTINO", W / 2 + 5, 285, 18, 7, "#000"); textoPixel(ov, "INTESTINO", W / 2, 280, 18, 7, "#ffb0c8"); }
  onoma("COCÔ COM QUINA!", W / 2, 1480, 14, 5.6, "#ffd040", T.n4b[0] + 1.75, t, T.n5[0] - T.n4b[0] - 1.8, -0.06);
  cartao("VÔ JURANDIR", "comeu 1 balde de beterraba", "#7ad0ff", T.n5[0] + 0.15, t, N5A - T.n5[0] + 0.2);
  onoma("1 BALDE", W / 2, 340, 18, 7, "#ff4a7a", N5A + 0.3, t, T.n6[0] - N5A - 0.3, 0.05);
  onoma("NHAC", 760, 900, 12, 5, "#ff6090", T.nhac0, t, 0.25); onoma("NHAC", 330, 1000, 12, 5, "#ff6090", T.nhac2, t, 0.25); onoma("NHAC", 720, 1100, 12, 5, "#ff6090", T.nhac4, t, 0.25);
  if (t > T.n6[0] && t < T.trono) textoPixel(ov, "NO DIA SEGUINTE...", W / 2, 260, 13, 5, "#fff4c0");
  onoma("BLAM!", W / 2, 1300, 16, 7, "#ffffff", T.porta - 0.02, t, 0.3, -0.1);
  onoma("PRRT", 300, 1300, 12, 6, "#8ad030", T.pum0, t, 0.4, -0.1); onoma("SPLASH", 720, 1350, 12, 6, "#a0d8ff", T.splash, t, 0.4, 0.1);
  onoma("SOCORRO!", W / 2, 1500, 18, 7, "#ff3030", T.boom2, t, em("k1", 0.6) - T.boom2, -0.04);
  if (t > T.n7[0] + 0.2 && t < N7A) textoPixel(ov, "75% ÁGUA", W / 2, 300, 18, 7, "#80d8ff");
  if (t > N7A && t < N7B) { textoPixel(ov, "FIBRA +", W / 2, 260, 16, 6, "#ffe0a0"); textoPixel(ov, "COMIDA VELHA", W / 2, 370, 14, 5.4, "#ffe0a0"); }
  if (t > N7B && t < T.pum1) { textoPixel(ov, "BACTÉRIAS", W / 2, 260, 18, 7, "#c0f040"); textoPixel(ov, "PEIDANDO", W / 2, 390, 18, 7, "#8ad030"); }
  onoma("PRRRRRRRT!!", W / 2, 520, 18, 7, "#8ad030", T.pum1, t, 0.85, -0.08);
  onoma("EITA!", W / 2, 1450, 18, 8, "#ffe030", T.m2[0], t, T.m2[1] - T.m2[0], 0.05);
  onoma("PLOFT", 640, 1250, 14, 6, "#ffffff", T.m2[1] + 0.4, t, 0.3, 0.1);
  onoma("CAGÃO!", W / 2, 1480, 24, 9, "#ff70b0", em("n11", 0.85), t, T.s5[0] - em("n11", 0.85), 0.05);
  if (t > T.s5[0] && t < T.s5[1] + 0.3) { const b = 1 + Math.sin(t * 16) * 0.03; ov.save(); ov.translate(W / 2, 360); ov.scale(b, b); textoPixel(ov, "VOMBAAATE", 6, 6, 20, 7.5, "#000"); textoPixel(ov, "VOMBAAATE", 0, 0, 20, 7.5, "#ffd040"); ov.restore(); }
  // (carimbo de VHS removido a pedido do usuário)
  const f = Math.max(clamp(1 - t / 0.15), clamp((t - (T.fim - 0.8)) / 0.8));
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
}

window.__seek = async (t) => {
  const i = PL.findIndex((p) => t >= p[0] && t < p[1]); const pl = PL[i < 0 ? PL.length - 1 : i];
  PLANO = [pl[0], pl[1]];
  const Cn = pl[2]; const u = t - INICIO[Cn.cena.uuid];
  reset(); SHOT = t - pl[0];
  if (Cn === E) quadroEstomago(E, u, cam); else if (Cn === O) quadroOutback(O, t); else if (Cn === D) quadroSalaEmo(D, t);
  pl[3](t, t - pl[0], u);
  if (Cn === O) quadroSonho(O, t, cam);
  if (Cn === E) { E.lanterna.position.copy(cam.position).add(V3(0.3, 0.4, 0)); E.lanterna.intensity = 2.2; }
  if (Cn === C) C.agua.material.emissive.setHSL(0.5 + Math.sin(t) * 0.05, 0.6, 0.25);
  luzRosto.position.copy(cam.position).add(V3(0.2, 0.3, 0)); C.rostoL.position.copy(cam.position).add(V3(0.2, 0.3, 0)); D.rostoL.position.copy(cam.position).add(V3(0.3, 0.3, 0));
  for (const c of T.cortes) if (t >= c && t < c + 0.14) pos.fin.uniforms.whip.value = 1 - (t - c) / 0.14;
  pos.fin.uniforms.tempo.value = t;
  r.toneMappingExposure = pl[4] ?? (Cn === E ? 0.8 : Cn === O ? 0.95 : Cn === C ? 0.85 : 1.05);
  pos.render(Cn.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__dbg = () => ({ cam: cam.position.toArray().map((v) => +v.toFixed(2)), fov: cam.fov, J: J.position.toArray(), vis: J.visible });
window.__pronto = true;
