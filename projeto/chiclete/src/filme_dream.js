// "Engoli um chiclete" — versão DREAMCORE de 1 minuto: Kevin, o emo esquisito, num mundo de sonho low poly
// (noite roxa, sol gigante com rosto, caminho de cáusticas, cogumelos, gnomo, trono-privada com monstro).
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng, textoPixel } from "../../ps1b/src/motor.js";
import { criaPos } from "./pos_dream.js";
import { pose, mistura, aplica, olhos, boca, fecharMao, segura, andar, parado, SENTADO } from "../../ps1b/src/boneco.js";
import { criaSonho, quadroSonho } from "./sonho.js";
import { criaEstomago, quadroEstomago } from "./estomago.js";
import { criaLab, quadroLab } from "./lab.js";
import { ENV, T } from "../cena_dream/dados.js";

const DUR = T.fim;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, W, H, { bloom: 0.6, raio: 0.6, limiar: 0.72 });
const cam = new THREE.PerspectiveCamera(60, W / H, 0.02, 600);
const ov = document.getElementById("ov").getContext("2d");
const S = criaSonho(), E = criaEstomago({ dream: true });
const K = S.kevin;
const L = criaLab(), D = L.dr;
const luzRosto = new THREE.PointLight(0xd8c8ff, 1.6, 4, 1.5); S.cena.add(luzRosto);

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const _h = new THREE.Vector3(), _q = new THREE.Quaternion();
const env = (t) => ENV[clamp(Math.floor(t * 30), 0, ENV.length - 1)] || 0;
const cabeca = (bon) => { bon.updateMatrixWorld(true); return bon.userData.J.cab.getWorldPosition(_h).clone(); };
const eixos = (bon) => { bon.userData.J.cab.getWorldQuaternion(_q); return { n: V3(0, 0, 1).applyQuaternion(_q).normalize(), up: V3(0, 1, 0).applyQuaternion(_q).normalize() }; };
// câmera "flutuando" de sonho
const treme = (t, a = 1) => V3(Math.sin(t * 0.9) * 0.01 + Math.sin(t * 2.3) * 0.003, Math.sin(t * 1.1) * 0.008 + Math.sin(t * 2.9) * 0.002, 0).multiplyScalar(a);
function mira(p, alvo, fov, t, a = 1, rolo = 0) { cam.fov = fov; cam.updateProjectionMatrix(); cam.position.copy(p).add(treme(t, a)); cam.up.set(Math.sin(rolo), Math.cos(rolo), 0); cam.lookAt(alvo); }
function close(bon, dist, lado, cima, fov, t, a = 1, olhaY = 0, rolo = 0) {
  const h = cabeca(bon); const { n, up } = eixos(bon);
  const sd = new THREE.Vector3().crossVectors(up, n).normalize();
  mira(h.clone().addScaledVector(n, dist).addScaledVector(sd, lado).addScaledVector(up, cima), h.clone().addScaledVector(up, olhaY), fov, t, a, rolo);
}
function voa(s, d, a0, a1, l0, l1, fov, a = 1, rolo = 0) { const k = ease(s / d); mira(V3(...a0).lerp(V3(...a1), k), V3(...l0).lerp(V3(...l1), k), fov, s, a, rolo); }
function boca3(bon, t, f = 1) { const v = env(t) * f; boca(bon, v > 0.55 ? "grito" : v > 0.18 ? "aberta" : "fechada"); }
const NARRA = ["n1", "f4", "f5", "n2", "f6", "f7", "f8", "f9", "n3"];
const narrando = (t) => NARRA.some((k) => t >= T[k][0] - 0.05 && t <= T[k][1] + 0.05);
function falaK(t, f = 1.15, senao = "masca") { if (narrando(t)) boca3(K, t, f); else if (senao === "masca") mascando(K, t); else boca(K, senao); }
// apresentador (doutor emo) no laboratório: atrás da bancada, gesticulando, boca na voz
const ELE = T.n1[0] + 1.55, SOLRI = T.n3[0] + 2.4;
function apresenta(t, s, gesto = "fala", cam0 = 1.9, cam1 = 1.6, lado = 0.15) {
  D.position.set(0, 0, 0); D.rotation.set(0, 0, 0);
  const g = gesto === "aponta" ? { bdX: -1.4, bdZ: -0.9, cdX: -0.3 } : gesto === "quadro" ? { beX: -1.2, beZ: 1.0, ceX: -0.4, py: 0.35 } : gesto === "masca" ? { bdX: -0.5, cdX: -1.6, beX: -0.5, ceX: -1.6 } : { bdX: -0.7 - Math.sin(t * 5) * 0.2, cdX: -1.4 - Math.sin(t * 5 + 1) * 0.3, bdZ: -0.15, beX: -0.5, ceX: -1.2, beZ: 0.1 };
  aplica(D, pose({ ...parado(t), cx: 0.08, px: Math.sin(t * 1.3) * 0.06 - 0.05, pz: 0.1 + Math.sin(t * 0.9) * 0.05, ...g }));
  fecharMao(D, gesto === "aponta" ? 0.8 : 0.3); olhos(D, Math.floor(t * 1.6) % 6 === 0 ? "fechado" : "meio"); boca3(D, t, 1.15);
  D.updateMatrixWorld(true); const h = D.userData.J.cab.getWorldPosition(V3(0, 0, 0));
  const d = lerp(cam0, cam1, ease(clamp(s / 2.5)));
  mira(V3(h.x + lado, h.y - 0.05, h.z + d), V3(h.x + (gesto === "quadro" ? -0.6 : 0), h.y - 0.22, h.z), gesto === "quadro" ? 46 : 38, s, 1.2, Math.sin(t * 0.7) * 0.06);
}
function mascando(bon, t) { boca(bon, Math.floor(t * 4) % 2 ? "aberta" : "fechada"); }
function bolaNaBoca(bon, raio) {
  const h = cabeca(bon); const { n, up } = eixos(bon);
  S.bola.visible = raio > 0.004; S.bola.scale.setScalar(raio);
  S.bola.position.copy(h).addScaledVector(up, -0.07).addScaledVector(n, 0.12 + raio * 0.9);
}

// Kevin: corcunda, balançando devagar, cabeça caída (não dorme há 3 dias)
const balanca = (t) => ({ cx: 0.28 + Math.sin(t * 0.9) * 0.05, cz: Math.sin(t * 0.7) * 0.06, px: 0.22 + Math.sin(t * 1.3) * 0.06, pz: Math.sin(t * 0.8 + 1) * 0.12, py: Math.sin(t * 0.5) * 0.15 });
const SENTA = (t) => pose({ ...SENTADO, ...balanca(t), beX: -0.2, beZ: 0.1, ceX: -0.5, bdX: -0.2, bdZ: -0.1, cdX: -0.5 });
const ENGOLE = pose({ ...SENTADO, cx: 0.05, px: -0.3, bdX: -1.2, bdZ: -0.35, cdX: -1.9, beX: -0.2, ceX: -0.5 });
const LEMBRA = (t) => pose({ ...SENTADO, cx: 0.1, px: -0.45, py: 0.2 + Math.sin(t) * 0.05, pz: 0.1, beX: -0.2, ceX: -0.5, bdX: -0.2, cdX: -0.5 });
const ALIVIO = (t) => pose({ ...parado(t), ...balanca(t), cx: 0.15, beZ: 0.3, bdZ: -0.3 });
const DESPEJA = (t) => pose({ ...parado(t), px: -0.6, cx: -0.1, bdX: -2.7, bdZ: 0.15, cdX: -0.6, beX: -0.2, beZ: 0.2 });
const SENTA_VASO = (t) => pose({ ...SENTADO, cx: 0.35 + Math.sin(t * 22) * 0.015, px: 0.15, beX: -0.6, ceX: -1.2, bdX: -0.6, cdX: -1.2, beZ: 0.2, bdZ: -0.2 });
const KPOS = V3(1.9, 0, 1.5), KROT = -0.7;
function kSentado(t, p = SENTA(t)) { K.position.copy(KPOS); K.rotation.set(0, KROT, 0); K.visible = true; aplica(K, p); fecharMao(K, 0.35); }
const GNPOS = V3(-2.2, 0.32, -1.2);

let pumUsadas = 0;
function nuvemPum(o, idade, forca = 1, n = 12, dir = V3(0, 0.3, -1)) {
  if (idade < 0 || idade > 3) return;
  const R = rng(Math.floor(o.x * 100 + o.z * 37) + n);
  for (let i = 0; i < n && pumUsadas < S.pum.length; i++) {
    const m = S.pum[pumUsadas++]; const k = clamp(idade / (0.6 + R() * 0.6));
    const dx = V3((R() - 0.5) * 1.4, R() * 0.9 + 0.2, (R() - 0.5) * 1.4).add(dir.clone().multiplyScalar(0.8)).multiplyScalar(forca * ease(k) * 0.9);
    m.visible = true; m.position.copy(o).add(dx); m.position.y += idade * 0.25;
    m.scale.setScalar((0.08 + R() * 0.12) * forca * (0.4 + ease(k) * 1.4)); m.rotation.set(i, i * 2, idade);
    m.material.opacity = 0.65 * (1 - clamp((idade - 1.2) / 1.6));
  }
}
const bunda = (bon) => { bon.updateMatrixWorld(true); const p = bon.userData.J.quadril.getWorldPosition(V3(0, 0, 0)); const { n } = eixos(bon); return p.addScaledVector(n, -0.2); };
function suando(t, bon) { const h = cabeca(bon); S.suor.forEach((g, i) => { const f = (t * 1.3 + i / 6) % 1; const l = i % 2 ? 1 : -1; g.position.set(h.x + l * (0.09 + (i % 3) * 0.015), h.y + 0.08 - f * 0.25, h.z + 0.05); }); }
function gnomo(t) {
  const G = S.gnomo; G.position.copy(GNPOS); G.rotation.set(0, 0.5, 0); G.visible = true;
  if (t < T.m2[0] - 0.05) { aplica(G, pose({ ...SENTADO, cx: 0.05, px: 0.05 + Math.sin(t * 2) * 0.04 })); olhos(G, "aberto"); boca(G, "fechada"); }
  else if (t < T.pum2 + 0.25) { aplica(G, pose({ ...SENTADO, bdX: -2.05, bdZ: 0.35, cdX: -2.3, px: 0.15, cx: -0.15, beZ: 0.6 })); olhos(G, "arregalado"); boca3(G, t, 1.2); }
  else { const q = seg(t, T.pum2 + 0.25, T.pum2 + 0.75); G.rotation.set(-1.6 * q, 0.5, 0); G.position.set(GNPOS.x, GNPOS.y - 0.25 * q, GNPOS.z - 0.25 * q); aplica(G, pose({ ...SENTADO, beZ: 1.3 * q, bdZ: -1.3 * q })); olhos(G, "fechado"); boca(G, "grito"); }
}
function kevinNoTrono(t) { K.position.set(0, 1.03, -20.42); K.rotation.set(0, 0, 0); K.visible = true; aplica(K, SENTA_VASO(t)); fecharMao(K, 0.9); }
function monstroOlho(tipo) { S.monstro.material[0].map = S.rostosM[tipo]; }
function solRosto(tipo) { S.solM.map = S.rostos[tipo]; }

const reset = () => {
  S.mae.visible = false; S.bola.visible = false; S.caixa.visible = false; S.pedacos.forEach((p) => (p.position.y = -10));
  S.pum.forEach((m) => (m.visible = false)); S.suor.forEach((g) => (g.position.y = -10)); S.mascara.visible = false;
  S.trono.rotation.set(0, 0, 0); S.trono.position.set(0, 0, -20); monstroOlho("aberto"); solRosto("dorme");
  S.ceu.material.map = S.ceuN; S.sol.scale.setScalar(1); S.maeLuz.intensity = 0; pos.bloom.strength = 0.6; S.gnomo.visible = true; S.gnomo.position.copy(GNPOS); S.gnomo.rotation.set(0, 0.5, 0);
  aplica(S.gnomo, pose({ ...SENTADO })); E.amigo.position.y = -10;
  const u = pos.fin.uniforms; u.sat.value = 1.35; u.quente.value = 0.0; u.vin.value = 0.45; u.sharp.value = 0.6; u.ca.value = 5.0; u.barril.value = 0.14; u.onda.value = 0;
};

const Fm = (T.f3[0] + T.f3[1]) / 2;
const PATH_FIM = V3(0, 0, -18.6);
const PL = [
  // --- abertura: céu roxo, sol dormindo, desce até o Kevin no cogumelo
  [0, T.n1[0], S, (t, s) => { kSentado(t); mascando(K, t); olhos(K, "meio");
    voa(s, T.n1[0], [0.5, 9, 12], [2.6, 1.6, 5.4], [3, 22, -70], [1.9, 0.9, 1.5], 62, 1); }],
  // --- "Esse é o Kevin. Ele é emo, não dorme há três dias..."
  [T.n1[0], ELE, L, (t, s) => apresenta(t, s, s < 0.7 ? "fala" : "aponta", 1.7, 1.55)],
  [ELE, T.n1[0] + 2.9, S, (t, s) => { kSentado(t); mascando(K, t); olhos(K, Math.floor(t * 1.3) % 5 === 0 ? "fechado" : "meio");
    close(K, lerp(1.1, 0.75, ease(s / 2.9)), 0.15, 0.0, 40, s, 1.5, 0, Math.sin(t * 0.8) * 0.05); }],
  [T.n1[0] + 2.9, T.sol_olha, S, (t, s) => { kSentado(t); olhos(K, "meio"); mascando(K, t);
    voa(s, T.sol_olha - T.n1[0] - 2.9, [2.5, 1.3, 2.6], [2.4, 1.35, 2.3], [3, 20, -70], [3.5, 24, -72], 55); }],
  [T.sol_olha, T.f1[0], S, (t, s) => { kSentado(t); solRosto("olha"); S.sol.scale.setScalar(1 + 0.04 * Math.sin(s * 30) * (1 - seg(s, 0, 0.5)));
    mira(V3(3.6, 21, -30), V3(4, 26, -75), lerp(50, 36, ease(s / 0.3)), s, 3); const u = pos.fin.uniforms; u.quente.value = 0.06; }],
  // --- rádio (voz de rádio) e a bola de chiclete
  [T.f1[0], T.f1[0] + 2.0, S, (t, s) => { kSentado(t); mascando(K, t); const v = env(t); S.radio.scale.set(1 + v * 0.03, 1 + v * 0.05, 1 + v * 0.03);
    voa(s, 2, [3.3, 1.08, 2.05], [3.2, 1.02, 1.9], [2.75, 0.82, 1.3], [2.75, 0.82, 1.3], 42, 0.6); }],
  [T.f1[0] + 2.0, T.gulp - 0.03, S, (t, s) => { kSentado(t); olhos(K, "meio"); boca(K, "fechada"); const d = T.gulp - T.f1[0] - 2.0;
    bolaNaBoca(K, lerp(0.015, 0.16, ease(s / d))); close(K, lerp(1.0, 0.75, ease(s / d)), 0.3, -0.05, 40, s); }],
  [T.gulp - 0.03, T.boom, S, (t, s) => { kSentado(t, ENGOLE); olhos(K, "arregalado"); boca(K, "aberta"); bolaNaBoca(K, 0.16 * clamp(1 - s / 0.1)); close(K, 0.6, 0.05, -0.02, 40, s, 3); }],
  // --- ZOOM DE MEME + "É o quê?!"
  [T.boom, T.m1[1] + 0.3, S, (t, s) => { kSentado(t, ENGOLE); olhos(K, "arregalado"); boca(K, "grito");
    close(K, 0.6, 0.0, -0.02, lerp(40, 22, ease(s / 0.12)), s, 6 * (1 - seg(s, 0.2, 0.9)));
    const u = pos.fin.uniforms; u.sat.value = 2.0; u.quente.value = 0.1; u.sharp.value = 2.2; u.ca.value = 10; }, 1.15],
  // --- voz abafada: lembra da mãe (tela ondulando)
  [T.m1[1] + 0.3, T.f2[1] + 0.1, S, (t, s) => { const d = T.f2[1] + 0.1 - (T.m1[1] + 0.3);
    kSentado(t, mistura(ENGOLE, LEMBRA(t), seg(s, 0.1, 0.5))); olhos(K, s < 0.4 ? "arregalado" : "meio"); boca(K, "fechada");
    close(K, lerp(0.8, 0.5, ease(s / d)), -0.12, 0.02, 38, s, 1, 0, Math.sin(t) * 0.08);
    const u = pos.fin.uniforms; u.onda.value = seg(s, 0.3, d) * 0.9; u.tempo.value = t; u.vin.value = lerp(0.45, 0.9, seg(s, 0.5, d)); }, 0.95],
  // --- a MÃE GIGANTE no céu cantando em coral
  [T.f2[1] + 0.1, Fm, S, (t, s) => { kSentado(t, LEMBRA(t)); olhos(K, "arregalado"); S.mae.visible = true; boca3(S.mae, t); olhos(S.mae, "arregalado");
    aplica(S.mae, pose({ px: Math.sin(t * 2) * 0.05, pz: Math.sin(t * 1.5) * 0.08 })); 
    voa(s, Fm - T.f2[1], [2.4, 1.2, 3.4], [2.3, 1.0, 3.2], [-1, 14, -50], [-1, 18, -50], 44, 1, -0.05); const u = pos.fin.uniforms; u.onda.value = 0.5; u.tempo.value = t; }, 1.0],
  [Fm, T.dun, S, (t, s) => { kSentado(t, LEMBRA(t)); S.mae.visible = true; boca3(S.mae, t, 1.3); olhos(S.mae, env(t) > 0.5 ? "fechado" : "arregalado");
    aplica(S.mae, pose({ px: Math.sin(t * 2.2) * 0.08, pz: Math.sin(t * 1.7) * 0.12 }));  const h = cabeca(S.mae);
    mira(V3(0, 5, 8), h.clone().add(V3(0, -1.5, 0)), lerp(30, 24, ease((t - Fm) / (T.dun - Fm))), s, 1.5); const u = pos.fin.uniforms; u.onda.value = 0.5; u.tempo.value = t; }, 1.0],
  // --- "dun dun duuun"
  [T.dun, T.scratch, S, (t, s) => { kSentado(t, LEMBRA(t)); olhos(K, "arregalado"); boca(K, "aberta");
    const z = s < 0.28 ? 0 : s < 0.56 ? 1 : 2; close(K, [0.9, 0.62, 0.4][z], [0.3, -0.25, 0][z], 0.02, 40, s, z === 2 ? 2 : 0.6, 0, [0.1, -0.1, 0][z]);
    const u = pos.fin.uniforms; u.sat.value = 1.2; u.quente.value = 0.1 + z * 0.04; u.vin.value = 0.6 + z * 0.15; }, 0.9],
  // --- arranhão: "Calma. Isso é mentira."
  [T.scratch, T.f4[1] + 0.1, L, (t, s) => { apresenta(t, s, "fala", 1.3, 1.1, -0.1); if (s < 0.38) pos.fin.uniforms.sat.value = 0; }],
  // --- estômago (neon), chiclete com olhinhos, depois o amigo feijão
  [T.f4[1] + 0.1, T.f5[0] + 1.6, E, (t, s) => { const g = E.chiclete.position; voa(s, 1.75, [g.x, g.y + 0.5, g.z + 4.5], [g.x, g.y + 0.25, g.z + 1.4], [g.x, g.y, g.z - 1], [g.x, g.y, g.z], 66); }],
  [T.f5[0] + 1.6, T.f5[0] + 3.3, E, (t, s) => { const g = E.chiclete.position; mira(g.clone().add(V3(0.12, 0.22, lerp(0.95, 0.75, s / 1.7))), g.clone().add(V3(0, 0.06, 0)), 46, s); }],
  [T.f5[0] + 3.3, T.n2[0], L, (t, s) => apresenta(t, s, "quadro", 3.9, 3.6, -0.6)],
  [T.n2[0], T.f6[0], E, (t, s) => { const g = E.chiclete.position; const pula = Math.abs(Math.sin(t * 6)) * 0.08;
    E.amigo.position.set(g.x + 0.42, g.y - 0.02 + Math.abs(Math.sin(t * 6 + 1.5)) * 0.08, g.z + 0.05); E.amigo.rotation.set(0, -0.4 + Math.sin(t * 6) * 0.3, Math.sin(t * 6) * 0.25);
    E.chiclete.position.y += pula; E.chiclete.rotation.z = -Math.sin(t * 6) * 0.25;
    mira(g.clone().add(V3(0.25, 0.2, 1.15)), g.clone().add(V3(0.2, 0.0, 0)), 50, s, 1, Math.sin(t * 3) * 0.06); }],
  // --- "E em poucos dias..." (céu vira galáxia em espiral, sol girando)
  [T.f6[0], T.pum1, S, (t, s) => { kSentado(t); olhos(K, "meio"); mascando(K, t); gnomo(t); S.ceu.material.map = S.ceuE; S.sol.rotation.z = s * 5;
    voa(s, T.pum1 - T.f6[0], [0.5, 1.0, 6], [0.4, 1.2, 5.5], [1, 14, -40], [0.5, 4, -10], 66, 1, Math.sin(s) * 0.1); const u = pos.fin.uniforms; u.onda.value = 0.4; u.tempo.value = t; }],
  // --- PRRT
  [T.pum1, T.m2[0], S, (t, s) => { kSentado(t); K.position.y = Math.max(0, Math.sin(s * 40)) * 0.015 * (1 - seg(s, 0.1, 0.4)); gnomo(t);
    olhos(K, s < 0.15 ? "meio" : "arregalado"); boca(K, "fechada"); nuvemPum(bunda(K), s, 0.5, 6, V3(0, 0, -1));
    close(K, 0.7, 0.2, 0.0, 42, s, 1 + 3 * (1 - seg(s, 0.05, 0.35))); }],
  // --- gnomo: "Eita, que fedô!"
  [T.m2[0], T.pum2, S, (t, s) => { kSentado(t); olhos(K, "meio"); boca(K, "fechada"); gnomo(t); nuvemPum(bunda(K), t - T.pum1, 0.6, 6, V3(0, 0, -1));
    close(S.gnomo, lerp(0.8, 0.6, ease(s / 1.6)), 0.2, 0.05, 44, s); }],
  // --- PUMZÃO: gnomo desmaia, nuvem verde gigante
  [T.pum2, T.corre, S, (t, s) => { kSentado(t, pose({ ...SENTA(t), cx: -0.1, px: -0.3 })); olhos(K, "fechado"); boca(K, "grito"); gnomo(t);
    K.position.y = Math.max(0, Math.sin(s * 30)) * 0.04 * (1 - seg(s, 0.2, 0.9));
    nuvemPum(bunda(K), s, 1.8, 26, V3(0, 0.1, 0.2));
    voa(s, T.corre - T.pum2, [0.2, 1.7, 5.4], [0.3, 2.0, 6.0], [0, 0.6, 0.3], [0, 0.8, 0.3], 58, 1 + 5 * (1 - seg(s, 0, 0.7))); }],
  // --- correndo no caminho brilhante até o trono (coral: "Ele... sai no banheiro!")
  [T.corre, T.porta + 0.15, S, (t, s) => { gnomo(t); const d = T.porta + 0.15 - T.corre; const k = ease(clamp(s / (d - 0.05)));
    const p = V3(1.9, 0, 1.5).lerp(V3(0.3, 0, -1), clamp(k * 4)).lerp(PATH_FIM, clamp((k - 0.25) / 0.75)); K.position.copy(p); K.rotation.set(0, Math.PI + (k < 0.25 ? 0.5 : 0), 0);
    aplica(K, pose({ ...andar(s * 3.2, 1.5), cx: 0.35, px: -0.1, beX: -0.4, bdX: 0.6, cdX: -1.2 })); olhos(K, "arregalado"); boca(K, "grito");
    for (const tp of [0.15, 0.45, 0.8]) nuvemPum(p.clone().add(V3(0, 0.8, 1.2)), s - tp, 0.5, 4, V3(0, 0, 1));
    mira(p.clone().add(V3(0.35, 1.0, 2.4)), p.clone().add(V3(0, 0.9, -4)), 64, s, 2); }],
  // --- no trono-privada: força, suor, monstro olhando
  [T.porta + 0.15, T.treme, S, (t, s) => { kevinNoTrono(t); olhos(K, Math.floor(s * 2.5) % 2 ? "fechado" : "arregalado"); boca(K, Math.floor(s * 2.5) % 2 ? "grito" : "fechada"); suando(t, K);
    monstroOlho(s > 0.8 ? "arregalado" : "aberto"); const h = cabeca(K); mira(V3(0.5, 1.7, -17.9), V3(h.x, h.y + 0.3, h.z), 62, s, 1.5); }, 1.0],
  // --- tremendo: nuvem verde, monstro fecha os olhos, descarga, PLIM
  [T.treme, T.f8[0], S, (t, s) => { kevinNoTrono(t); olhos(K, "fechado"); boca(K, "grito"); const k = 0.03 * (1 - seg(t, T.descarga, T.descarga + 0.4));
    S.trono.rotation.set(Math.sin(t * 47) * k * 0.5, 0, Math.sin(t * 61) * k); monstroOlho(t < T.plim ? "fechado" : "arregalado");
    for (let i = 0; i < 4; i++) nuvemPum(V3(0, 1.6, -20.4), s - i * 0.33, 1.0, 6, V3(0, 1, 0.5));
    voa(s, T.f8[0] - T.treme, [-1.2, 0.6, -14.2], [-0.9, 0.7, -14.8], [0, 2.6, -21], [0, 2.8, -21], 60, 1 + 2 * k / 0.03); }],
  // --- "Ou seja: pode mascar tranquilo."
  [T.f8[0], T.f9[0], L, (t, s) => apresenta(t, s, s > 1.4 ? "masca" : "fala", 1.5, 1.25, 0.2)],
  // --- "Só não engole a caixa inteeeira!" (coral)
  [T.f9[0], T.enche, S, (t, s) => { K.position.set(0.2, 0, -17.6); K.rotation.set(0, 0.1, 0); aplica(K, DESPEJA(t)); fecharMao(K, 0.6, "d"); olhos(K, "arregalado"); boca(K, "grito");
    S.caixa.visible = true; segura(K, "d", S.caixa, 0.05, 2.2, 0.02);
    const h = cabeca(K); const { n, up } = eixos(K); const bocaP = h.clone().addScaledVector(up, -0.07).addScaledVector(n, 0.1);
    S.pedacos.forEach((p, i) => { const f = ((s * 1.6 + i / 9) % 1); p.position.copy(S.caixa.position.clone().lerp(bocaP, f)); p.rotation.set(i + s * 9, i * 2, s * 5); });
    voa(s, T.enche - T.f9[0], [0.4, 1.75, -16.2], [0.4, 1.8, -16.4], [0.2, 1.6, -17.6], [0.2, 1.7, -17.6], 52); }],
  [T.enche, T.pow, S, (t, s) => { K.position.set(0.2, 0, -17.6); K.rotation.set(0, 0.1, 0); aplica(K, ALIVIO(t)); olhos(K, "arregalado"); boca(K, "fechada");
    bolaNaBoca(K, lerp(0.02, 0.45, Math.pow(clamp(s / (T.pow - T.enche)), 1.6))); close(K, 1.2, 0.05, 0.0, 46, s, 1 + seg(s, 1.0, 1.6) * 2); }],
  // --- depois do POW: cara coberta de chiclete + trombone triste
  [T.pow, T.n3[0], S, (t, s) => { K.position.set(0.2, 0, -17.6); K.rotation.set(0, 0.1, 0);
    aplica(K, pose({ ...parado(t), beZ: 1.0 + Math.sin(t * 3) * 0.1, bdZ: -1.0, ceX: -0.6, cdX: -0.6, px: 0.25 * seg(s, 0.6, 2.2) })); olhos(K, "arregalado");
    const h = cabeca(K); const { n } = eixos(K); S.mascara.visible = true; S.mascara.position.copy(h).addScaledVector(n, 0.02); S.mascara.quaternion.setFromUnitVectors(V3(0, 1, 0), n); S.mascara.scale.set(1.15, 1, 1.35);
    close(K, lerp(0.9, 1.4, ease(s / 2.4)), 0.1, 0.05, 44, s, 1); }],
  // --- "Moral da história: nunca confie num sol que sorri."
  [T.n3[0], SOLRI - 0.15, L, (t, s) => apresenta(t, s, s < 1.2 ? "fala" : "aponta", 1.6, 1.15)],
  [SOLRI - 0.15, T.fim + 1, S, (t, s) => { solRosto("sorri"); const z = seg(s, 0, 1.0);
    voa(s, T.fim - SOLRI, [1.5, 12, -38], [2.8, 20, -52], [3.2, 24, -75], [4, 26, -75], lerp(58, 44, z)); const u = pos.fin.uniforms; u.onda.value = 0.3 + z * 0.6; u.tempo.value = t; u.quente.value = 0.05 * z; }],
];
const INICIO = { [S.cena.uuid]: 0, [E.cena.uuid]: T.f4[1] + 0.1, [L.cena.uuid]: 0 };

// ---------- sobreposições 2D ----------
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 16; } g.putImageData(img, 0, 0); return c; });
function nuvem(g, cx, cy, w, h, k) {
  const px = 12; g.save(); g.translate(cx, cy); g.scale(k, k);
  const bolas = [[0, 0, w * 0.5, h * 0.5], [-w * 0.32, -h * 0.1, h * 0.42, h * 0.42], [w * 0.32, -h * 0.12, h * 0.45, h * 0.45], [-w * 0.1, -h * 0.3, h * 0.4, h * 0.4], [w * 0.14, h * 0.25, h * 0.38, h * 0.36]];
  for (const [cor, d] of [["#141414", px], ["#fbf8ee", 0]]) {
    g.fillStyle = cor;
    for (let y = -h; y < h; y += px) for (let x = -w * 0.9; x < w * 0.9; x += px) {
      const dentro = bolas.some(([bx, by, rx, ry]) => ((x - bx) / (rx + d)) ** 2 + ((y - by) / (ry + d)) ** 2 < 1);
      if (dentro) g.fillRect(Math.round(x), Math.round(y), px, px);
    }
  }
  // bolinhas do pensamento
  for (const [x, y, rr] of [[-w * 0.18, h * 0.85, 26], [-w * 0.26, h * 1.2, 16]]) { g.fillStyle = "#141414"; g.fillRect(x - rr - 6, y - rr - 6, rr * 2 + 12, rr * 2 + 12); g.fillStyle = "#fbf8ee"; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  g.restore();
}
function onoma(txt, x, y, px, esc, cor, t0, t, dur = 0.9, rot = 0) {
  if (t < t0 || t > t0 + dur) return;
  const k = clamp((t - t0) / 0.08); const sc = lerp(1.8, 1, ease(k)) * (1 + Math.sin((t - t0) * 40) * 0.03);
  ov.save(); ov.translate(x, y); ov.rotate(rot); ov.scale(sc, sc); textoPixel(ov, txt, 0, 0, px, esc, cor); ov.restore();
}
function overlay(t) {
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  onoma("KEVIN", W / 2, 300, 20, 9, "#d8b0ff", ELE + 0.1, t, 1.6);
  onoma("(emo)", W / 2, 430, 12, 5, "#ff5a9a", ELE + 0.9, t, 1.0);
  onoma("É O QUÊ?!", W / 2, 1450, 18, 8, "#ffe030", T.m1[0] - 0.05, t, T.m1[1] - T.m1[0] + 0.35, -0.05);
  if (t > Fm && t < T.dun) { const k = Math.min(1, (t - Fm) / 0.15); const b = 1 + Math.sin(t * 18) * 0.02; nuvem(ov, W / 2, 1480, 640, 250, k * b); if (k >= 1) { textoPixel(ov, "7 ANOS", W / 2, 1380, 20, 7, "#d02020"); textoPixel(ov, "NA BARRIGA!", W / 2, 1520, 14, 4, "#141414"); } }
  const tm = T.f4[0] + 0.85;
  if (t > tm && t < T.f4[1] + 0.1) {
    const k = clamp((t - tm) / 0.12); const sc = lerp(2.4, 1, ease(k));
    ov.save(); ov.translate(W / 2, 1480); ov.rotate(-0.18); ov.scale(sc, sc); ov.globalAlpha = 0.92; ov.strokeStyle = "#d01818"; ov.lineWidth = 22; ov.strokeRect(-300, -110, 600, 220); ov.restore(); ov.globalAlpha = 1;
    if (k >= 1) { ov.save(); ov.translate(W / 2, 1480); ov.rotate(-0.18); textoPixel(ov, "MITO!", 0, -95, 22, 11, "#e01c1c"); ov.restore(); }
  }
  onoma("<3", 700, 700, 20, 9, "#ff60b0", T.n2[0] + 1.6, t, 1.4);
  if (t > T.f6[0] && t < T.grilos + 0.4) textoPixel(ov, "2 DIAS DEPOIS...", W / 2, 260, 14, 6, "#fff4c0");
  onoma("cri cri cri", W / 2, 1500, 12, 5, "#e8f0d0", T.grilos, t, 0.6);
  onoma("PRRT!", 700, 1250, 16, 8, "#9ad040", T.pum1, t, 0.55, 0.12);
  onoma("PRRRRRRRRT!!", W / 2, 520, 18, 7, "#8ad030", T.pum2, t, 1.0, -0.08);
  onoma("BRRRUM", W / 2, 420, 16, 7, "#8ad030", T.treme + 0.05, t, 0.6, 0.1);
  onoma("PRRT", 300, 700, 14, 6, "#8ad030", T.treme + 0.7, t, 0.5, -0.15);
  onoma("PLIM!", W / 2, 360, 18, 8, "#fff8a0", T.plim, t, 0.6);
  if (t >= T.pow && t < T.pow + 0.55) {
    const k = clamp((t - T.pow) / 0.1) * (1 - clamp((t - T.pow - 0.35) / 0.2)); ov.fillStyle = `rgba(255,110,176,${k})`; ov.fillRect(0, 0, W, H);
    const R = rng(55); ov.fillStyle = `rgba(255,61,150,${k})`; for (let i = 0; i < 40; i++) { const x = R() * W, y = R() * H, s2 = 30 + R() * 120; ov.fillRect(x, y, s2, s2 * 0.6); }
    if (t > T.pow + 0.05 && k > 0.5) textoPixel(ov, "POW!", W / 2, 820, 24, 12, "#ffffff");
  }
  const f = Math.max(clamp(1 - t / 0.8), clamp((t - (T.fim - 0.8)) / 0.8));
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
}

window.__seek = async (t) => {
  const pl = PL.find((p) => t >= p[0] && t < p[1]) || PL[PL.length - 1];
  const C = pl[2]; const u = t - INICIO[C.cena.uuid];
  reset(); pumUsadas = 0;
  if (C === E) quadroEstomago(E, u, cam); else if (C === L) quadroLab(L, t); else quadroSonho(S, t);
  K.userData.meleca(0.02 + 0.12 * Math.pow((t * 0.4) % 1, 1.5));   // meleca escorre devagar e ele funga
  pl[3](t, t - pl[0], u);
  if (C === E) { E.lanterna.position.copy(cam.position).add(V3(0.3, 0.4, 0)); E.lanterna.intensity = 2.2; }
  luzRosto.position.copy(cam.position).add(V3(0.2, 0.3, 0)); luzRosto.visible = C === S;
  L.rostoL.position.copy(cam.position).add(V3(0.3, 0.3, 0));
  r.toneMappingExposure = pl[4] ?? (C === E ? 0.75 : 1.0); if (C === E) pos.bloom.strength = 0.3; if (C === L) pos.bloom.strength = 0.45;
  if (t >= T.f2[1] + 0.1 && t < T.dun) { const uu = pos.fin.uniforms; uu.sat.value = 0.45; uu.quente.value = 0.12; uu.vin.value = 0.8; }
  pos.render(C.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
