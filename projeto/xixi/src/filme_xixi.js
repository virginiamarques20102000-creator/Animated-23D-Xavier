// "Você já tremeu fazendo xixi?" — Ciência Emo. O DOUTOR emo de jaleco é o MESMO de sempre (criaEmo), numa sala
// emo + medicina com cores novas (verde-água + amarelo). Protagonista novo: SEU VALDOMIRO, caminhoneiro de regata.
// Cenário novo: banheiro de posto de estrada à noite (dreamcore) + o posto lá fora + a BEXIGA por dentro, com o
// doutor em miniatura num patinho de borracha boiando no xixi e os nervos dando curto-circuito.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng, textoPixel, padraoLiso, tex, mat, esfera } from "../../ps1b/src/motor.js";
import { olhos, boca, fecharMao, segura } from "../../ps1b/src/boneco.js";
import { criaPos } from "./pos.js";
import { criaEstomago, quadroEstomago } from "../../chiclete/src/estomago.js";
import { criaSalaEmo, quadroSalaEmo } from "./sonho.js";
import { criaBanheiro, quadroBanheiro, criaPosto, quadroPosto, criaValdomiro, criaPato } from "./posto.js";
import { criaEmo } from "../../chiclete/src/emo.js";
import { carregaAnimacoes, poseSeq, aplicaPose } from "./anima.js";
import { ENV, T } from "../cena/dados.js";

padraoLiso(true);
const DUR = T.fim, RW = W / 2, RH = H / 2;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, RW, RH, { bloom: 0.4, raio: 0.5, limiar: 0.78 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.02, 700);
const ov = document.getElementById("ov").getContext("2d");
// lousa do doutor: o arrepio pós-miccional
const lousa = tex(128, 88, (g) => { g.fillStyle = "#12302a"; g.fillRect(0, 0, 128, 88); g.fillStyle = "#f0f0e0"; g.font = "bold 9px monospace"; g.textAlign = "center";
  g.fillText("SÍNDROME DO", 64, 13); g.fillText("ARREPIO", 64, 24); g.fillStyle = "#ffe040"; g.fillText("PÓS-MICCIONAL", 64, 35);
  g.fillStyle = "#80f0d0"; g.fillText("RELAXA", 30, 56); g.fillStyle = "#ff6060"; g.fillText("ALERTA", 98, 56); g.fillStyle = "#ffe040"; g.fillText("⚡", 64, 58);
  g.strokeStyle = "#f0f0e0"; g.beginPath(); g.moveTo(48, 54); g.lineTo(58, 54); g.moveTo(80, 54); g.lineTo(70, 54); g.stroke();
  g.fillStyle = "#f0f0e0"; g.fillText("= BRRRR", 64, 78); });
lousa.magFilter = THREE.NearestFilter;
const B = criaBanheiro(), P = criaPosto(), E = criaEstomago({ dream: true });
const D = criaSalaEmo({ quadro: lousa, xixi: true }), DR = D.dr;
const VA = criaValdomiro(); B.cena.add(VA);
const VAp = criaValdomiro(); P.cena.add(VAp);      // o mesmo Valdomiro, lá fora no posto
const MIC = B.mics[2];
// pote de "amostra" amarelo na mesa do doutor e a pílula encolhedora
for (const [x, h] of [[0.35, 0.16], [0.5, 0.12]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, h, 10), mat(null, 0xffe040, { emissive: 0x403000, transp: true, opacity: 0.85 })); p.position.set(x, 0.81 + h / 2, -1.5); D.cena.add(p); }
const pilula = new THREE.Group(); { const a = new THREE.Mesh(new THREE.CapsuleGeometry(0.018, 0.03, 3, 8), mat(null, 0xe02030, { emissive: 0x300000 })); a.rotation.z = Math.PI / 2; a.position.x = -0.012; pilula.add(a);
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.018, 0.03, 3, 8), mat(null, 0xf4f4f0)); b.rotation.z = Math.PI / 2; b.position.x = 0.012; pilula.add(b); } D.cena.add(pilula);
const garrafa = new THREE.Group(); { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.22, 10), mat(null, 0xc02020)); garrafa.add(c); const t2 = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.04, 10), mat(null, 0x202020)); t2.position.y = 0.13; garrafa.add(t2); } P.cena.add(garrafa);
await carregaAnimacoes();

// ---------- a BEXIGA por dentro: túnel verde-água, lago de XIXI amarelo, nervos, patinho ----------
{ const m = E.tubo.material; m.map = tex(64, 64, (g) => { const R = rng(9301); g.fillStyle = "#3a9a8a"; g.fillRect(0, 0, 64, 64);
    for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${R() > 0.5 ? "20,70,60" : "120,220,200"},${R() * 0.4})`; g.fillRect(R() * 64 | 0, R() * 64 | 0, 2, 2); }
    g.strokeStyle = "rgba(255,120,140,0.55)"; g.lineWidth = 1; for (let i = 0; i < 10; i++) { g.beginPath(); let x = R() * 64, y = R() * 64; g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (R() - 0.5) * 16; y += (R() - 0.5) * 16; g.lineTo(x, y); } g.stroke(); } });
  m.map.wrapS = m.map.wrapT = THREE.RepeatWrapping; m.map.repeat.set(3, 8); m.emissive.setHex(0x06302a); m.needsUpdate = true; }
E.dobras.forEach((d) => { d.material = d.material.clone(); d.material.color.setHex(0x4ab0a0); d.material.emissive.setHex(0x083a30); });
E.suco.material = E.suco.material.clone(); E.suco.material.color.setHex(0xffe020); E.suco.material.emissive.setHex(0x806000); E.suco.material.opacity = 0.92;
E.bolhas.forEach((o) => { o.b.material = o.b.material.clone(); o.b.material.color.setHex(0xfff080); o.b.material.emissive.setHex(0x605000); });
E.cena.background.setHex(0x031a16); E.cena.fog.color.setHex(0x0a3a30);
E.comida.forEach((c) => (c.m.visible = false)); E.amigo.visible = false; E.chiclete.visible = false;
const PATO = criaPato(1.3); E.cena.add(PATO);
const MINI = criaEmo({ jaleco: true }); MINI.traverse((o) => { if (o.isMesh) o.castShadow = true; }); E.cena.add(MINI);
// nervos: um verde-água (RELAXA) e um vermelho (ALERTA) que se trombam no meio
const nervo = (pts, cor) => { const c = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))); const m = new THREE.Mesh(new THREE.TubeGeometry(c, 40, 0.045, 6), new THREE.MeshBasicMaterial({ color: cor })); E.cena.add(m); return { c, m }; };
const NV = [nervo([[-1.5, 0.9, 0], [-0.9, 0.5, -0.3], [-0.4, 0.55, -0.2], [0, 0.45, -0.25]], 0x40f0d0), nervo([[1.5, 0.95, 0.2], [0.9, 0.6, -0.4], [0.4, 0.5, -0.2], [0, 0.45, -0.25]], 0xff3040)];
const SINAIS = NV.map((n, i) => esfera(0.07, 8, 6, new THREE.MeshBasicMaterial({ color: i ? 0xff8080 : 0xb0fff0 }), 0, -10, 0, E.cena));
const FAIS = Array.from({ length: 26 }, (_, i) => { const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.03, 0), new THREE.MeshBasicMaterial({ color: i % 2 ? 0xffff60 : 0xffffff })); m.visible = false; E.cena.add(m); return m; });
const luzAlerta = new THREE.PointLight(0xff2020, 0, 8, 1.2); E.cena.add(luzAlerta);
const luzRelax = new THREE.PointLight(0x40f0d0, 0, 8, 1.2); E.cena.add(luzRelax);
const NIVEL0 = E.suco.position.y;

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const _h = new THREE.Vector3();
const env = (t) => ENV[clamp(Math.floor(t * 30), 0, ENV.length - 1)] || 0;
const bate = (t) => Math.max(0, env(t) - env(t - 2 / 30));
const cabeca = (bon) => { bon.updateMatrixWorld(true); return bon.userData.J.cab.getWorldPosition(_h).clone(); };
const frente = (bon) => V3(Math.sin(bon.rotation.y), 0, Math.cos(bon.rotation.y));
const treme = (t, a = 1) => V3(Math.sin(t * 0.9) * 0.01 + Math.sin(t * 2.3) * 0.003, Math.sin(t * 1.1) * 0.008 + Math.sin(t * 2.9) * 0.002, 0).multiplyScalar(a);
let SHOT = 0;
function mira(p, alvo, fov, t, a = 1, rolo = 0) {
  const soco = 1 - 0.14 * Math.exp(-SHOT * 9);
  cam.fov = fov * soco; cam.updateProjectionMatrix(); cam.position.copy(p).add(treme(t, a)); cam.up.set(Math.sin(rolo), Math.cos(rolo), 0); cam.lookAt(alvo);
}
function deFrente(bon, dist, lado, cima, fov, t, a = 1, olhaY = 0, rolo = 0) {
  const h = cabeca(bon); const n = frente(bon); const sd = V3(n.z, 0, -n.x);
  mira(h.clone().addScaledVector(n, dist).addScaledVector(sd, lado).add(V3(0, cima, 0)), h.clone().add(V3(0, olhaY, 0)), fov, t, a, rolo);
}
function voa(s, d, a0, a1, l0, l1, fov, a = 1, rolo = 0) { const k = ease(clamp(s / d)); mira(V3(...a0).lerp(V3(...a1), k), V3(...l0).lerp(V3(...l1), k), fov, s, a, rolo); }
function boca3(bon, t, f = 1) {
  const v = ((env(t) + env(t - 1 / 30)) / 2) * f, sob = env(t) - env(t - 2 / 30);
  boca(bon, v > 0.62 ? "grito" : v > 0.4 ? (sob > 0.08 ? "o" : "aberta") : v > 0.14 ? "meia" : "fechada");
}
const pisca = (t, fase = 0) => ((t + fase) % 2.9) < 0.11;
function anima(bon, seq, t, extra = {}) { aplicaPose(bon, poseSeq(seq, t), extra); }

// ---------- doutor ----------
const FALA = ["agree", "Yes", "idle", "headShake", "ThumbsUp", "agree", "No", "idle"];
function doutorFala(t, t0, lista = FALA, troca = 1.6) {
  const seq = [[lista[0], t0, { desde: 0.2 }]]; for (let k = 1; t0 + k * troca <= t + 0.01; k++) seq.push([lista[k % lista.length], t0 + k * troca, { desde: 0.2 }]);
  anima(DR, seq, t, { cabeca: [bate(t) * 0.7 - 0.05, Math.sin(t * 0.8) * 0.08, Math.sin(t * 0.6) * 0.06] });
}
function rostoDr(t, tipo = "fala") {
  olhos(DR, tipo === "canta" ? (env(t) > 0.5 ? "fechado" : "meio") : pisca(t) ? "fechado" : env(t) > 0.85 ? "arregalado" : (t % 5) < 2.5 ? "meio" : "aberto");
  boca3(DR, t, 1.25); fecharMao(DR, 0.35);
}
// doutor CENTRALIZADO, de frente e de CORPO INTEIRO
function apresenta(t, s, d0, d1, lado = 0.1, fov = 40, rolo = 0, desce = 0.3) {
  DR.position.set(0, 0, 0); DR.rotation.set(0, 0, 0); rostoDr(t, D.modo);
  DR.updateMatrixWorld(true); const h = DR.userData.J.cab.getWorldPosition(V3(0, 0, 0)); const d = lerp(d0, d1, ease(clamp(s / 2.5)));
  mira(V3(h.x + lado, h.y - 0.05, h.z + d), V3(h.x, h.y - desce, h.z), fov, s, 1.2, rolo + Math.sin(t * 0.7) * 0.05);
}
const danca = (t, t0, desde = 3) => { D.modo = "canta"; anima(DR, [["SambaDance", t0, { desde }]], t); };

// ---------- Seu Valdomiro ----------
// no mictório do meio, de COSTAS pra câmera do banheiro (olhando a parede); "tremendo" = arrepio
const MPOS = V3(0, 0, -1.5);
function valdo(t, seq, extra = {}, x = MPOS.x, z = MPOS.z, rot = Math.PI) { VA.visible = true; VA.position.set(x, 0, z); VA.rotation.set(0, rot, 0); anima(VA, seq, t, extra); fecharMao(VA, 0.5); }
const vOlhos = (t, tipo) => olhos(VA, pisca(t, 0.8) && tipo !== "fechado" ? "fechado" : tipo);
const noMictorio = (t) => [["idle", 0, { desde: 1 }]];
// ARREPIO: o corpo todo chacoalha (cabeça, ombros, quadril) por d segundos a partir de t0
function arrepio(t, t0, d = 0.9, forca = 1) {
  const u = t - t0; if (u < 0 || u > d) return { cabeca: [0, 0, 0] };
  const k = Math.sin(Math.PI * u / d) * forca; const J = VA.userData.J;
  J.ombroe.rotation.z += Math.sin(t * 95) * 0.25 * k; J.ombrod.rotation.z += Math.sin(t * 95 + 1) * 0.25 * k;
  J.coluna.rotation.z += Math.sin(t * 70) * 0.08 * k; VA.position.x += Math.sin(t * 110) * 0.015 * k;
  return { cabeca: [Math.sin(t * 60) * 0.12 * k, Math.sin(t * 85) * 0.25 * k, Math.sin(t * 75) * 0.1 * k] };
}
// câmera "do ponto de vista do mictório": a cara do Valdomiro de frente, de pertinho
function povMictorio(t, s, dist = 0.75, a = 1, rolo = 0, cima = 0.02) {
  const h = cabeca(VA); mira(h.clone().add(V3(0.05, cima, -dist)), h.clone().add(V3(0, -0.04, 0)), 46, s, a, rolo);
}
function mictorio(t, fala = 0, olho = "aberto", pula = 0) {
  MIC.userData.fala(fala); MIC.userData.olhos(olho === "aberto" && pisca(t, 0.4) ? "fechado" : olho, t);
  MIC.position.y = Math.abs(Math.sin(t * 7)) * 0.06 * pula; MIC.rotation.z = Math.sin(t * 7) * 0.06 * pula;
}
function vapor(t, forca = 1) { const o = V3(MPOS.x, 0.6, -2.0); B.vapor.forEach((v, i) => { const f = ((t * 0.4 + i / B.vapor.length) % 1); v.position.set(o.x + Math.sin(i * 2.4 + t) * 0.2 * f, o.y + f * 1.6, o.z + Math.cos(i * 1.7) * 0.15 * f); v.scale.setScalar((0.6 + f * 2.2) * forca); v.material.opacity = 0.35 * (1 - f) * forca; }); }

// ---------- dentro da bexiga ----------
function patoMini(t, dancando = true, t0 = 0, nivel = 0) {
  const g = E.chiclete.position; PATO.visible = true; PATO.position.set(g.x, NIVEL0 + nivel - 0.02 + Math.sin(t * 2.3) * 0.02, g.z); PATO.rotation.set(Math.sin(t * 1.7) * 0.08, Math.sin(t * 0.6) * 0.4, Math.sin(t * 1.3) * 0.07);
  MINI.visible = true; MINI.scale.setScalar(0.19); MINI.position.copy(PATO.position).add(V3(0, 0.2, -0.09)); MINI.rotation.set(0, PATO.rotation.y * 0.5, 0);
  if (dancando) anima(MINI, [["SambaDance", t0, { desde: 9 }]], t); else anima(MINI, [["idle", t0]], t);
  olhos(MINI, dancando ? (env(t) > 0.5 ? "fechado" : "meio") : pisca(t) ? "fechado" : "aberto"); boca3(MINI, t, 1.3); fecharMao(MINI, 0.35);
}
const alvoE = (alt = 0.6) => V3(E.chiclete.position.x, NIVEL0 + alt, E.chiclete.position.z);
const NOFF = () => V3(E.chiclete.position.x, NIVEL0 - 0.05, E.chiclete.position.z - 0.2);
function sinal(i, k) { const n = NV[i]; const p = n.c.getPoint(clamp(k)); SINAIS[i].position.copy(p).add(NOFF()); }
function nervos(vis = true) { NV.forEach((n) => { n.m.visible = vis; n.m.position.copy(NOFF()); }); }
function faiscas(t, forca = 1) { const c = NV[0].c.getPoint(1).add(NOFF()); const R = rng(Math.floor(t * 20));
  FAIS.forEach((f) => { f.visible = true; const a = R() * 6.3, b = R() * 3.1, rr = (0.1 + R() * 0.6) * forca; f.position.copy(c).add(V3(Math.cos(a) * Math.sin(b) * rr, Math.cos(b) * rr, Math.sin(a) * Math.sin(b) * rr)); f.scale.setScalar(0.6 + R() * 1.6); f.rotation.set(R() * 6, R() * 6, 0); }); }

const reset = () => {
  VA.visible = false; VAp.visible = false; PATO.visible = false; MINI.visible = false; garrafa.position.y = -10;
  SINAIS.forEach((s) => (s.position.y = -10)); FAIS.forEach((f) => (f.visible = false)); nervos(false); luzAlerta.intensity = 0; luzRelax.intensity = 0; E.suco.position.y = NIVEL0;
  DR.scale.setScalar(1); pilula.position.y = -10; D.modo = "fala"; B.neve.visible = false; B.vapor.forEach((v) => (v.position.y = -10)); MIC.userData.fala(0); MIC.userData.olhos("aberto", 0); MIC.position.y = 0; MIC.rotation.z = 0;
  pos.bloom.strength = 0.5;
  const u = pos.fin.uniforms; u.tom.value = 0.42; u.desbota.value = 0.35; u.sat.value = 1.15; u.quente.value = 0.0; u.vin.value = 0.5; u.sharp.value = 0.35; u.ca.value = 2.2; u.barril.value = 0.09; u.onda.value = 0; u.whip.value = 0; u.flash.value = 0; u.psico.value = 0; u.vhs.value = 0.7; u.niveis.value = 22;
  u.sombraCor.value.set(0.04, 0.3, 0.26); u.luzCor.value.set(1.0, 0.92, 0.45);    // sombras verde-água, luzes amarelo-xixi
};
const meme = (forte = 1) => { const u = pos.fin.uniforms; u.sat.value = 1.9; u.sharp.value = 1.4; u.ca.value = 8 * forte; u.barril.value = 0.18; u.psico.value = 0.5 * forte; };
const sonho = (k = 1) => { const u = pos.fin.uniforms; u.onda.value = 0.3 * k; u.psico.value = Math.max(u.psico.value, 0.12 * k); };
const frio = (k = 1) => { const u = pos.fin.uniforms; u.luzCor.value.set(lerp(1.0, 0.7, k), lerp(0.92, 0.95, k), lerp(0.45, 1.2, k)); u.quente.value = -0.06 * k; };

const em = (k, f) => T[k][0] + (T[k][1] - T[k][0]) * f;
const S1B = em("s1", 0.4), S1C = em("s1", 0.72);
const N1A = em("n1", 0.25);
const R1A = em("r1", 0.55);
const N2A = em("n2", 0.3), N2B = em("n2", 0.68);            // "Esse é o Seu Valdomiro." | "dez horas de estrada, três garrafas de café" | "bexiga estourando"
const N3A = em("n3", 0.42);                                  // "correu pro banheiro do posto" | "E aí... o alívio."
const K1B = T.brrr1;
const N4A = em("n4", 0.55);
const S2B = em("s2", 0.5);
const N5A = T.plimE + 0.2;
const N6A = em("n6", 0.36), N6B = em("n6", 0.62);           // modo relaxado | bexiga esvazia | modo alerta
const S3B = em("s3", 0.55);
const N8A = em("n8", 0.5);
const R2A = em("r2", 0.45);
const N9A = em("n9", 0.5);
const S4B = em("s4", 0.42);

const PL = [
  // ===== GANCHO: banheiro do posto, luz piscando, Valdomiro no mictório... BRRRRR! =====
  [0, T.s1[0], B, (t, s) => { valdo(t, noMictorio(t), arrepio(t, T.brrr0, 0.8, 1.3)); vOlhos(t, t > T.brrr0 ? "arregalado" : "fechado"); boca(VA, t > T.brrr0 ? "grito" : "meia");
    if (t < T.brrr0) mira(V3(0.7, 1.7, 0.6), V3(0, 1.4, -1.9), 50, s, 0.5);
    else { const k = ease(clamp((t - T.brrr0) / 0.12)); const h = cabeca(VA); mira(h.clone().add(V3(lerp(0.7, 0.05, k), lerp(0.3, 0.02, k), lerp(-2.4, -0.7, k))), h.clone().add(V3(0, -0.04, 0)), 46, s, 5 * Math.exp(-(t - T.brrr0) * 4)); meme(0.4); }
    sonho(0.3); }],
  // o doutor DANÇA e canta em coral: "Você já tremeu... fazendo xixiii?"
  [T.s1[0], S1B, D, (t, s) => { danca(t, T.s1[0], 3); apresenta(t, s, 3.6, 3.3, 0.15, 40, 0, 0.02); sonho(0.4); }],
  // a cara do Valdomiro tremendo (visão do mictório)
  [S1B, S1C, B, (t, s) => { valdo(t, noMictorio(t), arrepio(t, S1B - 0.1, S1C - S1B + 0.2, 1)); vOlhos(t, "arregalado"); boca(VA, Math.floor(t * 14) % 2 ? "meia" : "aberta");
    povMictorio(t, s, lerp(0.85, 0.7, s), 2.5, Math.sin(t * 40) * 0.03); sonho(0.5); }],
  [S1C, T.n1[0], D, (t, s) => { danca(t, T.s1[0], 3); apresenta(t, s, 2.8, 2.5, -0.05, 40, -0.1, 0.0); pos.fin.uniforms.psico.value = 0.4; pos.bloom.strength = 0.6; }],
  // "Não mente."
  [T.n1[0], N1A, D, (t, s) => { anima(DR, [["No", T.n1[0] - 0.3]], t); apresenta(t, s, 2.4, 2.2, 0.1, 38, 0, 0.35); }],
  // "Aquele arrepio do nada, bem no meio do xixi." — o banheiro todo, ele de costas, mictório olhando
  [N1A, T.boom, B, (t, s) => { valdo(t, noMictorio(t), arrepio(t, N1A + 0.9, 1.2, 0.8)); vOlhos(t, "meio"); boca(VA, "fechada"); mictorio(t, 0, "meio");
    voa(s, T.boom - N1A, [-1.8, 1.75, 2.2], [1.6, 1.7, 2.0], [0, 1.1, -1.8], [0.2, 1.1, -1.9], 48, 0.6); sonho(0.3); }],
  // ZOOM DE MEME no MICTÓRIO: "É o quê?!"
  [T.boom, T.r1[0], B, (t, s) => { mictorio(t, env(t) * 1.3, "arregalado"); valdo(t, noMictorio(t)); const h = MIC.localToWorld(V3(0, 1.0, 0.2));
    mira(h.clone().add(V3(-0.15, 0.05, lerp(1.9, 0.9, ease(clamp(s / 0.12))))), h, 44, s, 6 * (1 - seg(s, 0.25, 0.9))); meme(); pos.fin.uniforms.onda.value = 0.8; }, 1.1],
  // RÁDIO do posto: "Plantão do posto..." — o radinho na prateleira tremendo com a voz
  [T.r1[0], R1A, B, (t, s) => { valdo(t, noMictorio(t)); B.radio.position.x = -0.12 + Math.sin(t * 50) * 0.004 * env(t); B.radio.rotation.z = Math.sin(t * 37) * 0.03 * env(t);
    const p = B.radio.getWorldPosition(V3(0, 0, 0)).add(V3(0, 0.12, 0)); mira(p.clone().add(V3(lerp(0.9, 0.6, ease(s / 2)), 0.05, 0.25)), p, 44, s, 0.8); pos.fin.uniforms.vhs.value = 1.2; }],
  // "...tremeu no banheiro. De novo." — o Valdomiro olha pro rádio, sem graça
  [R1A, T.n2[0], B, (t, s) => { B.radio.rotation.z = Math.sin(t * 37) * 0.03 * env(t); valdo(t, noMictorio(t), { cabeca: [0, 0.9, 0] }); vOlhos(t, "meio"); boca(VA, "fechada");
    const h = cabeca(VA); mira(h.clone().add(V3(-0.9, 0.05, -0.55)), h.clone().add(V3(0, -0.05, 0)), 44, s, 0.8); }],
  // ===== O POSTO lá fora: a carreta chega buzinando =====
  [T.n2[0], N2A, P, (t, s) => { const k = ease(clamp(s / 1.4)); P.carreta.position.set(2.6, 0, lerp(14, 1, k)); VAp.visible = false;
    voa(s, N2A - T.n2[0], [-6, 2.2, 12], [-4.5, 2.6, 9], [2, 1.5, 6], [1.5, 1.8, 0], 52, 0.6); sonho(0.3); }],
  // "Esse é o Seu Valdomiro." — ele desce e dá TCHAU, com o café na mão
  [N2A, N2B, P, (t, s) => { VAp.visible = true; VAp.position.set(-0.6, 0, 4.8); VAp.rotation.set(0, -0.2, 0); anima(VAp, [["Wave", N2A - 0.2]], t); olhos(VAp, pisca(t) ? "fechado" : "aberto"); boca(VAp, "meia"); fecharMao(VAp, 0.5);
    segura(VAp, "e", garrafa, 0.05, 0, 0); deFrente(VAp, lerp(3.4, 3.0, ease(s / 1.5)), 0.2, 0.15, 44, s, 1, -0.35); }],
  // "...três garrafas de café... e a bexiga estourando" — ele vira o café, pernas cruzadas de aperto
  [N2B, T.n3[0], P, (t, s) => { VAp.visible = true; VAp.position.set(-0.6, 0, 4.8); VAp.rotation.set(0, -0.2, 0); anima(VAp, [["idle", 0]], t, { cabeca: [-0.5, 0, 0] });
    const J = VAp.userData.J; J.ombroe.rotation.set(-1.6, 0, 0.5); J.cote.rotation.set(-1.4, 0, 0); segura(VAp, "e", garrafa, 0.05, 0, 0); garrafa.rotation.x = -1.2;
    J.quadril.position.x = Math.sin(t * 18) * 0.02; olhos(VAp, "fechado"); boca(VAp, "o"); deFrente(VAp, 2.2, -0.3, 0.1, 44, s, 1.2 + s * 0.8, -0.25); }],
  // "Ele correu pro banheiro do posto." — CORRE com a mão na frente até a porta BANHEIRO
  [T.n3[0], T.porta, P, (t, s) => { const k = clamp(s / (T.porta - T.n3[0])); const p0 = V3(-0.6, 0, 4.8), p1 = V3(-4.7, 0, -4.8);
    VAp.visible = true; VAp.position.lerpVectors(p0, p1, k); VAp.rotation.set(0, Math.atan2(p1.x - p0.x, p1.z - p0.z), 0); anima(VAp, [["Running", T.n3[0], { vel: 1.3 }]], t);
    olhos(VAp, "arregalado"); boca(VAp, "grito"); mira(VAp.position.clone().add(V3(1.6, 1.7, 3.2)), VAp.position.clone().add(V3(0, 1.0, 0)), 50, s, 1.5); }],
  // PÁ! entra no banheiro (a porta bate)... e o alívio
  [T.porta, T.xixi1, B, (t, s) => { valdo(t, [["Walking", T.porta - 0.3, { vel: 1.6 }]], {}, 0, lerp(1.6, -1.5, ease(clamp(s / 0.9))), Math.PI); vOlhos(t, "arregalado"); boca(VA, "aberta");
    mira(V3(0.3, 1.6, 2.8), cabeca(VA).add(V3(0, -0.4, 0)), 50, s, 3 * Math.exp(-s * 4) + 0.6); }],
  // "...o alívio." — visão do mictório: a cara de ALÍVIO
  [T.xixi1, T.k1[0], B, (t, s) => { valdo(t, noMictorio(t), { cabeca: [-0.35, 0, 0] }); vOlhos(t, "fechado"); boca(VA, "o"); povMictorio(t, s, lerp(0.95, 0.75, ease(s)), 0.5, 0, 0.0); sonho(0.7); pos.fin.uniforms.onda.value = 0.5; pos.bloom.strength = 0.8; }],
  // Valdomiro: "Aaai, que alívio..." e o BRRRRR!
  [T.k1[0], T.n4[0], B, (t, s) => { valdo(t, noMictorio(t), t < K1B ? { cabeca: [-0.3, 0, 0] } : arrepio(t, K1B, 1.0, 1.5)); vOlhos(t, t < K1B ? "fechado" : "arregalado"); boca3(VA, t, 1.2);
    if (t > K1B) boca(VA, "grito");
    povMictorio(t, s, t < K1B ? 0.8 : 0.62, t < K1B ? 0.6 : 5 * Math.exp(-(t - K1B) * 2.5), t > K1B ? Math.sin(t * 50) * 0.04 : 0); if (t > K1B) meme(0.5); }],
  // ===== "Tem até nome científico..." — o doutor na lousa =====
  [T.n4[0], N4A, D, (t, s) => { doutorFala(t, T.n4[0]); const q = D.quadro.position; rostoDr(t); mira(V3(q.x + 0.15, q.y, q.z + 2.0), V3(q.x, q.y - 0.05, q.z), 40, s, 0.4); }],
  [N4A, T.s2[0], D, (t, s) => { doutorFala(t, N4A, ["agree", "ThumbsUp"], 1.2); apresenta(t, s, 2.5, 2.2, 0.1, 38, 0, 0.35); }],
  // ===== "ARREPIO DO XIXIII!" (coral) — doutor sambando / Valdomiro sambando no banheiro =====
  [T.s2[0], S2B, D, (t, s) => { danca(t, T.s2[0], 3); apresenta(t, s, 3.8, 3.5, 0.1, 40, 0, 0.1); sonho(0.4); }],
  [S2B, T.n5[0], B, (t, s) => { valdo(t, [["SambaDance", S2B, { desde: 9 }]], {}, 0, -0.4, 0); vOlhos(t, "fechado"); boca(VA, "aberta"); mictorio(t, 0.3 + Math.sin(t * 8) * 0.3, "fechado", 1);
    deFrente(VA, 2.9, 0.15, 0.1, 46, s, 1.2, -0.35); sonho(0.6); pos.fin.uniforms.psico.value = 0.35; }],
  // ===== "A ciência ainda não tem certeza..." — o doutor TOMA A PÍLULA e ENCOLHE =====
  [T.n5[0], N5A, D, (t, s) => { doutorFala(t, T.n5[0], ["headShake", "idle", "agree"], 1.3); const J = DR.userData.J;
    if (t > T.glup - 0.6) { const k = ease(clamp((t - (T.glup - 0.6)) / 0.35)); J.ombrod.rotation.set(-1.3 * k, 0, -0.3 * k); J.cotd.rotation.set(-1.9 * k, 0, 0); DR.updateMatrixWorld(true);
      if (t < T.glup) { const m = J.maod.getWorldPosition(V3(0, 0, 0)); pilula.position.copy(m).add(V3(0, -0.02, 0.05)); pilula.rotation.set(0, 0, t * 3); } }
    apresenta(t, s, 2.5, 2.2, 0.1, 38, 0, 0.35);
    if (t > T.glup) olhos(DR, "arregalado"); if (t > T.glup && t < T.encolhe) boca(DR, "o");
    const enc = ease(clamp((t - T.encolhe) / (T.plimE - T.encolhe + 0.05))); DR.scale.setScalar(lerp(1, 0.04, enc)); DR.position.y = 0;
    const u = pos.fin.uniforms; if (t > T.encolhe) { u.onda.value = 0.8; u.psico.value = 0.6; } u.flash.value = Math.max(0, 1 - Math.abs(t - T.plimE) * 8) * 0.7; }],
  // dentro da BEXIGA: o doutorzinho boiando num patinho no lago de xixi
  [N5A, T.n6[0], E, (t, s) => { patoMini(t, false, N5A); const a = alvoE(0.45); mira(a.clone().add(V3(lerp(1.0, 0.4, ease(s / 1.2)), 0.3, lerp(2.2, 1.5, ease(s / 1.2)))), a, 50, s, 0.8); pos.fin.uniforms.onda.value = 0.4; }],
  // "No xixi, o corpo fica no modo RELAXADO." — luz verde-água calminha, o doutorzinho deitado relaxando
  [T.n6[0], N6A, E, (t, s) => { patoMini(t, false, T.n6[0]); luzRelax.intensity = 3; luzRelax.position.copy(alvoE(1.2)); nervos(true); sinal(0, (s * 0.6) % 1);
    const J = MINI.userData.J; J.ombroe.rotation.set(0, 0, 2.6); J.ombrod.rotation.set(0, 0, -2.6); olhos(MINI, "fechado");
    mira(alvoE(0.45).add(V3(0.5 + Math.sin(s) * 0.2, 0.25, 1.4)), alvoE(0.45), 50, s, 0.5); sonho(0.5); }],
  // "A bexiga esvazia..." — o nível do xixi DESCE (a pressão cai)
  [N6A, N6B, E, (t, s) => { const k = ease(clamp(s / (N6B - N6A))); E.suco.position.y = NIVEL0 - 0.35 * k; patoMini(t, false, N6A, -0.35 * k); olhos(MINI, "arregalado"); nervos(true);
    mira(alvoE(0.3).add(V3(1.3, 0.9, 1.8)), alvoE(0.1 - 0.35 * k), 52, s, 0.8); }],
  // "...e o cérebro liga o modo ALERTA de uma vez." — luz vermelha piscando, sirene
  [N6B, T.n7[0], E, (t, s) => { E.suco.position.y = NIVEL0 - 0.35; patoMini(t, false, N6B, -0.35); olhos(MINI, "arregalado"); boca(MINI, "grito"); nervos(true); sinal(1, (s * 0.8) % 1);
    luzAlerta.intensity = Math.sin(t * 14) > 0 ? 6 : 0.5; luzAlerta.position.copy(alvoE(1.2)); mira(alvoE(0.2).add(V3(0.6, 0.3, 1.3)), alvoE(0.15), 50, s, 1.5); pos.fin.uniforms.psico.value = 0.25; }],
  // "Os dois sinais se trombam nos nervos..." — as bolinhas correndo pelos nervos, uma contra a outra
  [T.n7[0], T.s3[0], E, (t, s) => { E.suco.position.y = NIVEL0 - 0.35; patoMini(t, false, T.n7[0], -0.35); nervos(true); const k = clamp(s / (T.s3[0] - T.n7[0]));
    sinal(0, k); sinal(1, k); luzRelax.intensity = 2; luzAlerta.intensity = 2; luzRelax.position.copy(alvoE(1).add(V3(-1, 0, 0))); luzAlerta.position.copy(alvoE(1).add(V3(1, 0, 0)));
    const c = NV[0].c.getPoint(1).add(NOFF()); mira(c.clone().add(V3(0.1, 0.15, lerp(2.0, 1.3, ease(k)))), c, 50, s, 0.6 + k * 2); }],
  // ===== "CURTO-CIRCUITOOO!" (coral) — FAÍSCAS! o doutorzinho sambando eletrocutado =====
  [T.s3[0], S3B, E, (t, s) => { E.suco.position.y = NIVEL0 - 0.35; patoMini(t, true, T.s3[0], -0.35); nervos(true); faiscas(t, 1.4); NV.forEach((n) => n.m.material.color.setHex(Math.sin(t * 30) > 0 ? 0xffffff : 0xffe040));
    luzAlerta.intensity = 4 + Math.sin(t * 40) * 3; luzAlerta.position.copy(alvoE(1)); const u = pos.fin.uniforms; u.flash.value = Math.max(0, Math.sin(t * 25)) ** 6 * 0.6; u.psico.value = 0.7; pos.bloom.strength = 0.9;
    const c = NV[0].c.getPoint(1).add(NOFF()); mira(c.clone().add(V3(Math.sin(s * 3) * 0.5, 0.2, 1.8)), c.clone().add(V3(0, -0.2, 0)), 54, s, 3, Math.sin(s * 5) * 0.12); }],
  [S3B, T.n8[0], D, (t, s) => { danca(t, T.s3[0], 7); apresenta(t, s, 3.8, 3.5, 0.1, 40, 0, 0.1); const u = pos.fin.uniforms; u.flash.value = Math.max(0, Math.sin(t * 25)) ** 8 * 0.3; u.psico.value = 0.5; }],
  // NV volta à cor normal depois do canto (cada plano recalcula)
  // ===== "E mais: o xixi sai a trinta e sete graus." — vapor amarelinho subindo =====
  [T.n8[0], N8A, B, (t, s) => { valdo(t, noMictorio(t)); vOlhos(t, "fechado"); boca(VA, "meia"); vapor(t, 1.2);
    mira(V3(1.5, 1.55, 0.5), V3(0, 1.0, -1.9), 46, s, 0.6); sonho(0.4); }],
  // "Você perde calor, e o corpo treme pra esquentar." — arrepio de novo
  [N8A, T.r2[0], B, (t, s) => { valdo(t, noMictorio(t), arrepio(t, N8A + 0.5, 1.4, 1.2)); vOlhos(t, "arregalado"); boca(VA, "grito"); vapor(t, 0.6);
    povMictorio(t, s, 0.75, 2 + Math.sin(t * 40) * 0.5, Math.sin(t * 40) * 0.03); frio(0.4); }],
  // RÁDIO: "Banheiro do posto: doze graus..." — NEVE caindo dentro do banheiro
  [T.r2[0], R2A, B, (t, s) => { B.neve.visible = true; valdo(t, noMictorio(t)); B.radio.rotation.z = Math.sin(t * 37) * 0.03 * env(t);
    const p = B.radio.getWorldPosition(V3(0, 0, 0)).add(V3(0, 0.12, 0)); mira(p.clone().add(V3(lerp(1.2, 0.7, ease(s / 2)), -0.05, -0.3)), p, 46, s, 0.8); frio(0.8); pos.fin.uniforms.vhs.value = 1.2; }],
  // "Sensação térmica: bunda congelada." — Valdomiro congelando, dente batendo
  [R2A, T.n9[0], B, (t, s) => { B.neve.visible = true; valdo(t, noMictorio(t), arrepio(t, R2A, 10, 0.7)); vOlhos(t, "arregalado"); boca(VA, Math.floor(t * 16) % 2 ? "meia" : "fechada");
    mira(V3(1.2, 1.4, 0.2), cabeca(VA).add(V3(0, -0.5, 0)), 48, s, 1.2); frio(1); }],
  // ===== "Moral: é normal, não é doença." — o doutor =====
  [T.n9[0], N9A, D, (t, s) => { doutorFala(t, T.n9[0], ["agree", "ThumbsUp", "Yes"], 1.2); apresenta(t, s, 2.5, 2.1, 0.1, 38, 0, 0.35); }],
  // "Só não treme pro lado errado, Seu Valdomiro." — ele treme... e olha pro sapato: SPLASH
  [N9A, T.m2[0], B, (t, s) => { valdo(t, noMictorio(t), t > T.respingo ? { cabeca: [0.7, 0, 0] } : arrepio(t, N9A + 0.3, 1.3, 1)); vOlhos(t, t > T.respingo ? "arregalado" : "meio"); boca(VA, t > T.respingo ? "o" : "fechada");
    mira(V3(1.5, 1.45, 0.4), V3(0, t > T.respingo ? 0.5 : 1.1, -1.5), 46, s, t > T.respingo ? 3 * Math.exp(-(t - T.respingo) * 3) : 0.8); }],
  // o MICTÓRIO: "Ô, LAVA A MÃO, PORCO!"
  [T.m2[0], T.s4[0], B, (t, s) => { mictorio(t, env(t) * 1.3, "arregalado"); valdo(t, noMictorio(t), { cabeca: [0, 1.0, 0] }); vOlhos(t, "arregalado"); boca(VA, "o");
    const h = MIC.localToWorld(V3(0, 1.0, 0.2)); mira(h.clone().add(V3(-0.35, 0.05, lerp(1.6, 1.1, ease(clamp(s / 0.15))))), h, 44, s, 4 * (1 - seg(s, 0.2, 0.8))); meme(0.7); }],
  // ===== "TREME, TREME, VALDOMIROOO!" (coral) — o doutor sambando / Valdomiro e o mictório sambando =====
  [T.s4[0], S4B, D, (t, s) => { danca(t, T.s4[0], 6); apresenta(t, s, 3.8, 3.5, 0.1, 40, 0, 0.1); pos.fin.uniforms.psico.value = 0.4; }],
  [S4B, T.fim + 1, B, (t, s) => { valdo(t, [["SambaDance", S4B, { desde: 9 }]], {}, -0.3, -0.5, 0); vOlhos(t, "fechado"); boca(VA, "aberta"); mictorio(t, 0.3 + Math.sin(t * 8) * 0.3, "fechado", 1);
    voa(Math.max(0, s - 1.6), T.fim - S4B - 1.6, [0.3, 1.5, 2.6], [0.3, 2.8, 3.4], [0.2, 1.0, -1.6], [0.2, 2.9, -1.0], 50); sonho(0.6); }],
];
const INICIO = { [B.cena.uuid]: 0, [P.cena.uuid]: 0, [E.cena.uuid]: N5A - 1, [D.cena.uuid]: 0 };

// ---------- sobreposições 2D (cada texto só vive DENTRO do seu plano) ----------
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 14; } g.putImageData(img, 0, 0); return c; });
let PLANO = [0, 0];
function onoma(txt, x, y, px, esc, cor, t0, t, dur = 0.9, rot = 0) {
  if (t < t0 || t > t0 + dur || t0 < PLANO[0] - 0.05 || t >= PLANO[1]) return;
  const k = clamp((t - t0) / 0.08); const sc = lerp(1.8, 1, ease(k)) * (1 + Math.sin((t - t0) * 40) * 0.03);
  ov.save(); ov.translate(x, y); ov.rotate(rot); ov.scale(sc, sc);
  textoPixel(ov, txt, 6, 6, px, esc, "#000"); textoPixel(ov, txt, 0, 0, px, esc, cor); ov.restore();
}
function treme2(txt, x, y, px, esc, cor, t0, t, dur) {   // texto TREMENDO (arrepio)
  if (t < t0 || t > t0 + dur || t0 < PLANO[0] - 0.05 || t >= PLANO[1]) return;
  ov.save(); ov.translate(x + Math.sin(t * 90) * 10, y + Math.sin(t * 70) * 6); ov.rotate(Math.sin(t * 50) * 0.05);
  textoPixel(ov, txt, 6, 6, px, esc, "#000"); textoPixel(ov, txt, 0, 0, px, esc, cor); ov.restore();
}
function cartao(nome, sub, cor, t0, t, dur, y = 1460) {
  if (t < t0 || t > t0 + dur) return; const k = ease(clamp((t - t0) / 0.18)) * (1 - ease(clamp((t - t0 - dur + 0.15) / 0.15)));
  ov.save(); ov.translate(lerp(-W, 0, k), y); ov.rotate(-0.06);
  ov.fillStyle = "#111"; ov.fillRect(40, -20, 980, 230); ov.fillStyle = cor; ov.fillRect(60, -40, 980, 200);
  textoPixel(ov, nome, 540, -10, 22, 6.4, "#111"); if (sub) textoPixel(ov, sub, 540, 110, 10, 3.2, "#111"); ov.restore();
}
function cantado(txt, t, a, b, y, cor, esc = 5.2) { if (t < a || t > b + 0.2) return; const k = 1 + Math.sin(t * 16) * 0.03; ov.save(); ov.translate(W / 2, y); ov.scale(k, k); textoPixel(ov, txt, 6, 6, 22, esc, "#000"); textoPixel(ov, txt, 0, 0, 22, esc, cor); ov.restore(); }
function barra(t, rot, nivel, cor, y = 1640) {   // medidor (bexiga)
  ov.save(); ov.translate(W / 2, y); ov.fillStyle = "#000"; ov.fillRect(-300, -40, 600, 80); ov.fillStyle = "#1a3a34"; ov.fillRect(-290, -30, 580, 60);
  ov.fillStyle = cor; ov.fillRect(-290, -30, 580 * clamp(nivel), 60); ov.restore(); textoPixel(ov, rot, W / 2 + 4, y - 96, 11, 4.4, "#000"); textoPixel(ov, rot, W / 2, y - 100, 11, 4.4, "#ffffff");
}
function overlay(t) {
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  if (t > T.s1[0] - 0.1 && t < T.s1[1] + 0.15) { const b = 1 + Math.max(0, Math.sin(t * 9.6)) ** 6 * 0.06; ov.save(); ov.translate(W / 2, 0); ov.scale(b, b);
    textoPixel(ov, "VOCÊ JÁ", 6, 216, 18, 7, "#000"); textoPixel(ov, "VOCÊ JÁ", 0, 210, 18, 7, "#ffffff"); textoPixel(ov, "TREMEU", 8 + Math.sin(t * 80) * 6, 348, 22, 9, "#000"); textoPixel(ov, "TREMEU", Math.sin(t * 80) * 6, 340, 22, 9, "#ffe030");
    textoPixel(ov, "FAZENDO XIXI?", 8, 508, 16, 6.2, "#000"); textoPixel(ov, "FAZENDO XIXI?", 0, 500, 16, 6.2, "#60f0d0"); ov.restore(); }
  treme2("BRRRR!", W / 2, 1350, 20, 8, "#60f0d0", T.brrr0, t, 0.4);
  treme2("BRRRR!", W / 2, 1450, 18, 7, "#ffe030", S1B, t, S1C - S1B);
  onoma("NÃO MENTE!", W / 2, 1450, 18, 7.2, "#ffffff", T.n1[0] + 0.1, t, N1A - T.n1[0] - 0.1, -0.06);
  onoma("NO MEIO DO XIXI", W / 2, 330, 13, 5.2, "#ffe030", N1A + 0.8, t, T.boom - N1A - 0.8, 0.04);
  onoma("É O QUÊ?!", W / 2, 1450, 18, 8, "#ffe030", T.boom, t, T.m1[1] - T.boom + 0.3, -0.05);
  if (t > T.r1[0] + 0.1 && t < T.n2[0]) { ov.save(); ov.translate(W / 2, 300); ov.rotate(-0.04); ov.fillStyle = "#c01818"; ov.fillRect(-420, -80, 840, 150); textoPixel(ov, "PLANTÃO DO POSTO", 0, -50, 12, 4.6, "#ffffff"); ov.restore();
    if (Math.floor(t * 3) % 2) { ov.fillStyle = "#ff2020"; ov.beginPath(); ov.arc(180, 420, 16, 0, 7); ov.fill(); } textoPixel(ov, "AO VIVO", 210, 410, 8, 3, "#ffffff", "left"); }
  onoma("DE NOVO.", W / 2, 1480, 16, 6.5, "#ffffff", R1A + 0.6, t, T.n2[0] - R1A - 0.6, -0.04);
  onoma("FOM FOOOM!", W / 2, 1380, 14, 6, "#ffe030", T.buzina, t, 0.8, 0.05);
  cartao("SEU VALDOMIRO", "caminhoneiro • rei da BR", "#ffe030", N2A + 0.1, t, N2B - N2A - 0.1);
  if (t > N2B && t < T.n3[0]) { onoma("3 GARRAFAS DE CAFÉ", W / 2, 300, 11, 4.4, "#ffffff", N2B, t, T.n3[0] - N2B); const k = clamp((t - N2B) / (T.n3[0] - N2B - 0.3)); barra(t, "BEXIGA", 0.55 + 0.5 * k, k > 0.7 && Math.floor(t * 8) % 2 ? "#ff3030" : "#ffe030"); }
  onoma("CORRE!", W / 2, 1450, 20, 8, "#ff4040", T.n3[0] + 0.1, t, T.porta - T.n3[0] - 0.1, -0.05);
  onoma("PÁ!", W / 2, 1350, 22, 9, "#ffffff", T.porta, t, 0.35, 0.1); onoma("ZÍÍÍP", 760, 1150, 12, 5, "#60f0d0", T.ziper, t, 0.4, -0.1);
  onoma("ALÍVIO...", W / 2, 360, 18, 7, "#ffe030", T.xixi1 + 0.1, t, T.k1[0] - T.xixi1, 0.03);
  treme2("BRRRRRR!", W / 2, 1450, 20, 8, "#60f0d0", K1B, t, T.n4[0] - K1B);
  onoma("(É SÉRIO!)", W / 2, 1480, 14, 5.6, "#60f0d0", N4A + 0.3, t, T.s2[0] - N4A - 0.3, -0.04);
  cantado("ARREPIO DO XIXIII", t, T.s2[0], T.s2[1], 1480, "#ffe030", 4.4);
  onoma("NINGUÉM SABE CERTO", W / 2, 330, 11, 4.6, "#ffffff", T.n5[0] + 0.2, t, T.glup - T.n5[0] - 0.8, 0.03);
  onoma("GLUP!", 700, 1250, 14, 6, "#ffffff", T.glup, t, 0.45, 0.1); onoma("PLIM!", W / 2, 1300, 20, 8, "#ffe060", T.plimE - 0.05, t, 0.3);
  if (t > N5A + 0.1 && t < N5A + 1.4) { textoPixel(ov, "MODO MINIATURA", W / 2 + 4, 1604, 11, 4.4, "#000"); textoPixel(ov, "MODO MINIATURA", W / 2, 1600, 11, 4.4, "#ffe060"); }
  if (t > N5A + 0.2 && t < T.n6[0]) { textoPixel(ov, "A BEXIGA", W / 2 + 5, 285, 18, 7, "#000"); textoPixel(ov, "A BEXIGA", W / 2, 280, 18, 7, "#ffe030"); textoPixel(ov, "(POR DENTRO)", W / 2, 400, 10, 4, "#60f0d0"); }
  onoma("MODO RELAXADO", W / 2, 330, 14, 5.6, "#60f0d0", T.n6[0] + 0.2, t, N6A - T.n6[0] - 0.2, 0.03);
  if (t > N6A && t < N6B) { barra(t, "PRESSÃO", 1 - 0.85 * clamp((t - N6A) / (N6B - N6A)), "#60f0d0", 330 + 200); }
  onoma("MODO ALERTA!", W / 2, 330, 15, 6, Math.floor(t * 8) % 2 ? "#ff3030" : "#ffffff", N6B + 0.1, t, T.n7[0] - N6B - 0.1, -0.04);
  if (t > T.n7[0] + 0.2 && t < T.s3[0]) { textoPixel(ov, "RELAXA", 270, 300, 12, 4.8, "#60f0d0"); textoPixel(ov, "VS", W / 2, 300, 12, 4.8, "#ffffff"); textoPixel(ov, "ALERTA", 810, 300, 12, 4.8, "#ff4040"); }
  cantado("CURTO-CIRCUITOOO", t, T.s3[0], T.s3[1], 1480, "#ffe030", 4.4);
  onoma("ZZZT!", W / 2, 360, 22, 9, "#ffffff", T.zap, t, 0.6, 0.08);
  if (t > T.n8[0] + 0.2 && t < N8A) { textoPixel(ov, "37°C", W / 2 + 6, 306, 30, 10, "#000"); textoPixel(ov, "37°C", W / 2, 300, 30, 10, "#ffe030"); }
  onoma("PERDE CALOR", W / 2, 330, 15, 6, "#60f0d0", N8A + 0.1, t, T.r2[0] - N8A - 0.1, 0.03);
  if (t > T.r2[0] + 0.1 && t < R2A) { ov.save(); ov.translate(W / 2, 300); ov.rotate(-0.04); ov.fillStyle = "#1a60c0"; ov.fillRect(-420, -80, 840, 150); textoPixel(ov, "PREVISÃO DO TEMPO", 0, -50, 11, 4.4, "#ffffff"); ov.restore(); }
  if (t > R2A && t < T.n9[0]) { textoPixel(ov, "12°C", W / 2 + 6, 276, 26, 9, "#000"); textoPixel(ov, "12°C", W / 2, 270, 26, 9, "#a0e8ff"); }
  treme2("BUNDA CONGELADA", W / 2, 1480, 12, 4.8, "#a0e8ff", R2A + 1.0, t, T.n9[0] - R2A - 1.0);
  onoma("É NORMAL ✔", W / 2, 330, 16, 6.5, "#60f0d0", T.n9[0] + 0.5, t, N9A - T.n9[0] - 0.5, 0.03);
  onoma("SPLASH!", W / 2, 1400, 18, 7.5, "#ffe030", T.respingo, t, T.m2[0] - T.respingo + 0.05, -0.08);
  onoma("LAVA A MÃO, PORCO!", W / 2, 1460, 12, 5, "#ffffff", T.m2[0] + 0.1, t, T.m2[1] - T.m2[0] + 0.1, 0.04);
  if (t > T.s4[0] && t < T.s4[1] + 0.4) { const y = t < S4B ? 300 : 1540; cantado("TREME, TREME,", t, T.s4[0], T.s4[1] + 0.2, y, "#60f0d0"); cantado("VALDOMIRO!", t, T.s4[0], T.s4[1] + 0.2, y + 150, "#ffe030", 6); }
  const f = Math.max(clamp(1 - t / 0.12), clamp((t - (T.fim - 0.8)) / 0.8));
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
}

window.__seek = async (t) => {
  const i = PL.findIndex((p) => t >= p[0] && t < p[1]); const pl = PL[i < 0 ? PL.length - 1 : i];
  PLANO = [pl[0], pl[1]];
  const Cn = pl[2]; const u = t - INICIO[Cn.cena.uuid];
  reset(); SHOT = t - pl[0];
  NV.forEach((n, k) => n.m.material.color.setHex(k ? 0xff3040 : 0x40f0d0));
  if (Cn === E) { quadroEstomago(E, u, cam); E.chiclete.visible = false; } else if (Cn === B) quadroBanheiro(B, t); else if (Cn === P) quadroPosto(P, t); else if (Cn === D) quadroSalaEmo(D, t);
  pl[3](t, t - pl[0], u);
  if (Cn === E) { E.lanterna.position.copy(cam.position).add(V3(0.3, 0.4, 0)); E.lanterna.intensity = 2.2; }
  B.rostoL.position.copy(cam.position).add(V3(0.2, 0.3, 0)); P.rostoL.position.copy(cam.position).add(V3(0.2, 0.3, 0)); D.rostoL.position.copy(cam.position).add(V3(0.3, 0.3, 0));
  for (const c of T.cortes) if (t >= c && t < c + 0.14) pos.fin.uniforms.whip.value = 1 - (t - c) / 0.14;
  pos.fin.uniforms.tempo.value = t;
  r.toneMappingExposure = pl[4] ?? (Cn === E ? 0.85 : Cn === P ? 0.8 : 1.0); if (Cn === P) pos.bloom.strength = 0.25;
  pos.render(Cn.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
