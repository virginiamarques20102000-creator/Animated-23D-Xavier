// "Você já cagou quadrado?" — Ciência Emo sobre COCÔ (1 min). O apresentador (doutor emo de jaleco) fala
// do laboratório emo; quem vive a história é o Kevin (espinhas, meleca). Mundo dreamcore low poly.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng, textoPixel } from "../../ps1b/src/motor.js";
import { pose, mistura, aplica, olhos, boca, fecharMao, segura, andar, parado, SENTADO } from "../../ps1b/src/boneco.js";
import { criaPos } from "../../chiclete/src/pos_dream.js";
import { criaSonho, quadroSonho } from "../../chiclete/src/sonho.js";
import { criaEstomago, quadroEstomago } from "../../chiclete/src/estomago.js";
import { criaLab, quadroLab } from "../../chiclete/src/lab.js";
import { criaVombate, criaCubos, criaBeterraba, criaBacterias, quadroBumbum, quadroTabela, desenhaTipo } from "./props.js";
import { ENV, T } from "../cena/dados.js";

const DUR = T.fim;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, W, H, { bloom: 0.6, raio: 0.6, limiar: 0.72 });
const cam = new THREE.PerspectiveCamera(60, W / H, 0.02, 600);
const ov = document.getElementById("ov").getContext("2d");
const S = criaSonho(), E = criaEstomago({ dream: true });
const QB = quadroBumbum(), QT = quadroTabela();
const L = criaLab({ quadro: QB }), D = L.dr;
const K = S.kevin;
const luzRosto = new THREE.PointLight(0xd8c8ff, 1.6, 4, 1.5); S.cena.add(luzRosto);

// objetos novos
const VB = criaVombate(); S.cena.add(VB);
const cubos = criaCubos(8); cubos.forEach((c) => S.cena.add(c));
const cuboAbre = criaCubos(1)[0]; S.cena.add(cuboAbre);
const bolaRola = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), cubos[0].material); S.cena.add(bolaRola);
const rampa = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.08, 0.6), new THREE.MeshLambertMaterial({ color: 0x6a5a8a })); rampa.position.set(0.7, 0.25, 3.9); rampa.visible = false; S.cena.add(rampa);
const pedra = new THREE.Mesh(new THREE.DodecahedronGeometry(0.22, 0), new THREE.MeshLambertMaterial({ color: 0x5a4a7a, flatShading: true })); pedra.position.set(-0.75, 0.15, 2.7); S.cena.add(pedra);
const beterK = criaBeterraba(); S.cena.add(beterK);
const beterD = criaBeterraba(); beterD.scale.setScalar(1.6); L.cena.add(beterD);
const bacs = criaBacterias(E.cena, 18);
const vermelho = new THREE.PointLight(0xff1020, 0, 3, 1.5); S.trono.add(vermelho); vermelho.position.set(0, 1.45, -0.45);
const poca = new THREE.Mesh(new THREE.CircleGeometry(0.16, 12), new THREE.MeshBasicMaterial({ color: 0xc01030 })); poca.rotation.x = -Math.PI / 2; poca.position.set(0, 1.48, -0.45); S.trono.add(poca);
const corVerde = new THREE.Color(0x60c020), corMarrom = new THREE.Color(0x4a2a10);
E.chiclete.material = E.chiclete.material.clone();

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const _h = new THREE.Vector3(), _q = new THREE.Quaternion();
const env = (t) => ENV[clamp(Math.floor(t * 30), 0, ENV.length - 1)] || 0;
const cabeca = (bon) => { bon.updateMatrixWorld(true); return bon.userData.J.cab.getWorldPosition(_h).clone(); };
const eixos = (bon) => { bon.userData.J.cab.getWorldQuaternion(_q); return { n: V3(0, 0, 1).applyQuaternion(_q).normalize(), up: V3(0, 1, 0).applyQuaternion(_q).normalize() }; };
const treme = (t, a = 1) => V3(Math.sin(t * 0.9) * 0.01 + Math.sin(t * 2.3) * 0.003, Math.sin(t * 1.1) * 0.008 + Math.sin(t * 2.9) * 0.002, 0).multiplyScalar(a);
function mira(p, alvo, fov, t, a = 1, rolo = 0) { cam.fov = fov; cam.updateProjectionMatrix(); cam.position.copy(p).add(treme(t, a)); cam.up.set(Math.sin(rolo), Math.cos(rolo), 0); cam.lookAt(alvo); }
function close(bon, dist, lado, cima, fov, t, a = 1, olhaY = 0, rolo = 0) {
  const h = cabeca(bon); const { n, up } = eixos(bon); const sd = new THREE.Vector3().crossVectors(up, n).normalize();
  mira(h.clone().addScaledVector(n, dist).addScaledVector(sd, lado).addScaledVector(up, cima), h.clone().addScaledVector(up, olhaY), fov, t, a, rolo);
}
function voa(s, d, a0, a1, l0, l1, fov, a = 1, rolo = 0) { const k = ease(clamp(s / d)); mira(V3(...a0).lerp(V3(...a1), k), V3(...l0).lerp(V3(...l1), k), fov, s, a, rolo); }
function boca3(bon, t, f = 1) { const v = env(t) * f; boca(bon, v > 0.55 ? "grito" : v > 0.18 ? "aberta" : "fechada"); }
function mascando(bon, t) { boca(bon, Math.floor(t * 4) % 2 ? "aberta" : "fechada"); }

// --- Kevin
const balanca = (t) => ({ cx: 0.28 + Math.sin(t * 0.9) * 0.05, cz: Math.sin(t * 0.7) * 0.06, px: 0.22 + Math.sin(t * 1.3) * 0.06, pz: Math.sin(t * 0.8 + 1) * 0.12, py: Math.sin(t * 0.5) * 0.15 });
const SENTA = (t) => pose({ ...SENTADO, ...balanca(t), beX: -0.2, beZ: 0.1, ceX: -0.5, bdX: -0.2, bdZ: -0.1, cdX: -0.5 });
const COME = (t) => pose({ ...SENTADO, ...balanca(t), cx: 0.1, px: 0.05, bdX: -1.25 + Math.max(0, Math.sin(t * 6)) * 0.25, bdZ: -0.35, cdX: -1.9, beX: -0.2, ceX: -0.5 });
const SUSTO = pose({ ...SENTADO, cx: 0.05, px: -0.35, beX: -1.6, beZ: 0.5, ceX: -1.2, bdX: -1.6, bdZ: -0.5, cdX: -1.2 });
const KPOS = V3(1.9, 0, 1.5), KROT = -0.7;
function kSentado(t, p = SENTA(t)) { K.position.copy(KPOS); K.rotation.set(0, KROT, 0); K.visible = true; aplica(K, p); fecharMao(K, 0.35); }
const SENTA_VASO = (t, olha = 0) => pose({ ...SENTADO, cx: 0.35 + olha * 0.5 + Math.sin(t * 22) * 0.012, px: 0.15 + olha * 0.6, beX: -0.6, ceX: -1.2, bdX: -0.6, cdX: -1.2, beZ: 0.2, bdZ: -0.2 });
function kevinNoTrono(t, p) { K.position.set(0, 1.03, -20.42); K.rotation.set(0, 0, 0); K.visible = true; aplica(K, p || SENTA_VASO(t)); fecharMao(K, 0.9); }
const GNPOS = V3(-2.2, 0.32, -1.2);
function gnomo(t) {
  const G = S.gnomo; G.position.copy(GNPOS); G.rotation.set(0, 0.5, 0); G.visible = true;
  if (t < T.m2[0] - 0.05) { aplica(G, pose({ ...SENTADO, cx: 0.05 })); olhos(G, "aberto"); boca(G, "fechada"); }
  else if (t < T.m2[1] + 0.1) { aplica(G, pose({ ...SENTADO, bdX: -2.05, bdZ: 0.35, cdX: -2.3, px: 0.15, cx: -0.15, beZ: 0.6 })); olhos(G, "arregalado"); boca3(G, t, 1.2); }
  else { const q = seg(t, T.m2[1] + 0.1, T.m2[1] + 0.6); G.rotation.set(-1.6 * q, 0.5, 0); G.position.set(GNPOS.x, GNPOS.y - 0.25 * q, GNPOS.z - 0.25 * q); aplica(G, pose({ ...SENTADO, beZ: 1.3 * q, bdZ: -1.3 * q })); olhos(G, "fechado"); boca(G, "grito"); }
}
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
function solRosto(tipo) { S.solM.map = S.rostos[tipo]; }

// --- apresentador no laboratório
function apresenta(t, s, gesto = "fala", cam0 = 1.9, cam1 = 1.6, lado = 0.15, fov = 38) {
  D.position.set(0, 0, 0); D.rotation.set(0, 0, 0);
  const g = gesto === "aponta" ? { bdX: -1.4, bdZ: -0.9, cdX: -0.3 } : gesto === "quadro" ? { beX: -1.2, beZ: 1.0, ceX: -0.4, py: 0.35 }
    : gesto === "canta" ? { bdX: -1.0, bdZ: -0.9, cdX: -0.5, beX: -1.0, beZ: 0.9, ceX: -0.5, cx: -0.12 } : gesto === "beterraba" ? { bdX: -1.5, bdZ: -0.2, cdX: -1.1, beX: -0.4, ceX: -1.0 }
    : { bdX: -0.7 - Math.sin(t * 5) * 0.2, cdX: -1.4 - Math.sin(t * 5 + 1) * 0.3, bdZ: -0.15, beX: -0.5, ceX: -1.2, beZ: 0.1 };
  aplica(D, pose({ ...parado(t), cx: 0.08, px: Math.sin(t * 1.3) * 0.06 - 0.05, pz: 0.1 + Math.sin(t * 0.9) * 0.05, ...g }));
  fecharMao(D, gesto === "aponta" ? 0.8 : gesto === "beterraba" ? 0.7 : 0.3);
  olhos(D, gesto === "canta" ? (env(t) > 0.5 ? "fechado" : "meio") : Math.floor(t * 1.6) % 6 === 0 ? "fechado" : "meio"); boca3(D, t, 1.15);
  beterD.visible = gesto === "beterraba"; if (beterD.visible) segura(D, "d", beterD, 0.07, 0, 0.02);
  D.updateMatrixWorld(true); const h = D.userData.J.cab.getWorldPosition(V3(0, 0, 0));
  const d = lerp(cam0, cam1, ease(clamp(s / 2.5)));
  const qx = gesto === "quadro" ? -0.6 : 0;
  mira(V3(h.x + lado, h.y - 0.05, h.z + d), V3(h.x + qx, h.y - 0.22, h.z), fov, s, 1.2, Math.sin(t * 0.7) * 0.06);
}

// --- vombate e cubinhos
const VPOS = V3(0.1, 0, 2.6);
function vombate(t, anda = 0, rot = -Math.PI / 2) {
  VB.visible = true; VB.position.copy(VPOS); VB.position.x += anda; VB.rotation.set(0, rot, Math.sin(t * 9) * 0.03 * (anda ? 1 : 0)); VB.position.y = Math.abs(Math.sin(t * 9)) * 0.02 * (anda ? 1 : 0);
}
function cuboCai(c, ini, t, base, dx) {     // cubo sai do bumbum do vombate e cai empilhando
  const s = t - ini; if (s < 0) { c.position.y = -10; return; }
  const k = clamp(s / 0.25); c.position.set(base.x + dx * k, lerp(base.y, 0.043, k * k), base.z); c.rotation.set(0, 0, 0);
}

const reset = () => {
  S.mae.visible = false; S.bola.visible = false; S.caixa.visible = false; S.mascara.visible = false; S.pedacos.forEach((p) => (p.position.y = -10));
  S.pum.forEach((m) => (m.visible = false)); S.suor.forEach((g) => (g.position.y = -10));
  S.trono.rotation.set(0, 0, 0); S.trono.position.set(0, 0, -20); solRosto("dorme");
  S.ceu.material.map = S.ceuN; S.sol.scale.setScalar(1); S.maeLuz.intensity = 0; pos.bloom.strength = 0.6;
  S.gnomo.visible = true; S.gnomo.position.copy(GNPOS); S.gnomo.rotation.set(0, 0.5, 0); aplica(S.gnomo, pose({ ...SENTADO }));
  E.amigo.position.y = -10; VB.visible = false; cubos.forEach((c) => (c.position.y = -10)); cuboAbre.position.y = -10; bolaRola.position.y = -10;
  beterK.visible = false; vermelho.intensity = 0; poca.visible = false; bacs.forEach((b) => (b.position.y = -10)); L.quadro.material.map = QB;
  const u = pos.fin.uniforms; u.sat.value = 1.35; u.quente.value = 0.0; u.vin.value = 0.45; u.sharp.value = 0.6; u.ca.value = 5.0; u.barril.value = 0.14; u.onda.value = 0;
};
const meme = (s, forte = 1) => { const u = pos.fin.uniforms; u.sat.value = 2.0; u.quente.value = 0.1; u.sharp.value = 2.2; u.ca.value = 10 * forte; };

const A1 = 1.7;                                 // fim do plano do cubo caindo
const N1V = T.n1[0] + (T.n1[1] - T.n1[0]) * 0.62; // "...o vombate"
const N2R = T.n2[0] + (T.n2[1] - T.n2[0]) * 0.5;  // "...e cubo não sai rolando"
const N5K = T.n5[0] + 1.3;                       // depois de "Esse é o Kevin."
const N11V = T.n11[0] + (T.n11[1] - T.n11[0]) * 0.62;
const N8B = T.n8[0] + (T.n8[1] - T.n8[0]) * 0.45;

const PL = [
  // --- GANCHO: um cubinho marrom cai devagar no caminho brilhante...
  [0, A1, S, (t, s) => { kSentado(t);
    cuboAbre.scale.setScalar(1.6); const k = clamp(s / 1.3); cuboAbre.position.set(0.5, lerp(1.6, 0.043, ease(k)) + (k >= 1 ? Math.abs(Math.sin((s - 1.3) * 14)) * 0.03 * Math.exp(-(s - 1.3) * 5) : 0), 3.4); cuboAbre.rotation.set(s * 2 * (1 - k), s * 3 * (1 - k), 0);
    mira(V3(0.75, 0.2, 4.1), V3(0.5, lerp(0.5, 0.1, ease(k)), 3.4), 44, s, 0.6); }],
  // ...e o apresentador canta em coral: "Você já cagou... quadradooo?"
  [A1, T.n1[0], L, (t, s) => apresenta(t, s, "canta", 1.7, 0.95, 0.1, 36)],
  // --- "Pois tem um bicho que faz isso todo dia..."
  [T.n1[0], N1V, L, (t, s) => apresenta(t, s, "fala", 1.6, 1.4, -0.15)],
  // --- "...o vombate." (anda pelo caminho)
  [N1V, T.cubos, S, (t, s) => { kSentado(t); vombate(t, 0.6 - s * 0.35, -Math.PI / 2 - 0.4);
    mira(V3(VPOS.x + 0.5, 0.7, VPOS.z + 2.4), V3(VB.position.x, 0.25, VPOS.z), 36, s, 0.6); }],
  // --- plop plop plop: três cubinhos
  [T.cubos, T.boom, S, (t, s) => { kSentado(t); vombate(t, 0, -Math.PI / 2);
    const base = V3(VPOS.x + 0.42, 0.26, VPOS.z); cubos.slice(0, 3).forEach((c, i) => cuboCai(c, T.cubos + i * 0.22, t, base, 0.12 + i * 0.1));
    mira(V3(VPOS.x + 0.9, 0.45, VPOS.z + 1.8), V3(VPOS.x + 0.35, 0.18, VPOS.z), 36, s, 0.5); }],
  // --- ZOOM DE MEME no Kevin: "É o quê?!"
  [T.boom, T.m1[1] + 0.25, S, (t, s) => { kSentado(t, SUSTO); olhos(K, "arregalado"); boca(K, "grito");
    close(K, 0.6, 0.0, -0.02, lerp(40, 22, ease(clamp(s / 0.12))), s, 6 * (1 - seg(s, 0.2, 0.9))); meme(s); }, 1.15],
  // --- "Os cubinhos marcam território..." — cubo em cima da pedra
  [T.m1[1] + 0.25, N2R, S, (t, s) => { kSentado(t); vombate(t, 0, -Math.PI / 2 - 0.9);
    cubos.slice(0, 3).forEach((c, i) => c.position.set(VPOS.x + 0.54 + i * 0.1, 0.043, VPOS.z)); cubos[3].position.set(pedra.position.x, 0.38, pedra.position.z); cubos[3].rotation.set(0, 0.4, 0);
    voa(s, N2R - T.m1[1], [-0.1, 0.65, 3.8], [-0.35, 0.6, 3.5], [-0.7, 0.33, 2.7], [-0.75, 0.36, 2.7], 40); }],
  // --- "...e cubo não sai rolando." — rampa: a bolinha rola embora, o cubo fica
  [N2R, T.n3[0], S, (t, s) => { kSentado(t);
    const top = V3(rampa.position.x, 0.043, rampa.position.z); cubos[4].position.copy(top); cubos[4].rotation.set(0, 0.3, 0);
    const k = Math.max(0, s - 0.4); bolaRola.position.set(top.x + 0.12 + k * k * 1.4, 0.05, rampa.position.z + 0.05); bolaRola.rotation.z = -k * 8;
    mira(V3(rampa.position.x + 0.15, 0.3, rampa.position.z + 0.95), V3(rampa.position.x + 0.15, 0.07, rampa.position.z), 46, s, 0.4); }],
  // --- "Em inglês, essa parte do corpo se chama..." (aponta o quadro)
  [T.n3[0], T.en[0], L, (t, s) => apresenta(t, s, "quadro", 3.9, 3.6, -0.6, 46)],
  // --- "Anus." (sério, em inglês)
  [T.en[0], T.n4[0], L, (t, s) => { apresenta(t, s, "fala", 1.3, 1.25, 0.0, 34); const u = pos.fin.uniforms; u.sat.value = 0.15; u.vin.value = 0.9; }],
  // --- "E em português..." + "ÂNUUUS!" (coral)
  [T.n4[0], T.s2[0], L, (t, s) => apresenta(t, s, "fala", 1.5, 1.3, 0.2)],
  [T.s2[0], T.n5[0], L, (t, s) => { apresenta(t, s, "canta", 1.6, 0.85, 0.05, 36); pos.bloom.strength = 0.8; const u = pos.fin.uniforms; u.onda.value = 0.25; u.tempo.value = t; }],
  // --- "Esse é o Kevin." (título) + "Ontem ele comeu um prato inteiro de beterraba."
  [T.n5[0], N5K, S, (t, s) => { kSentado(t); mascando(K, t); olhos(K, "meio"); close(K, lerp(1.1, 0.8, ease(s / 1.3)), 0.15, 0.0, 40, s, 1.3); }],
  [N5K, T.n6[0], S, (t, s) => { kSentado(t, COME(t)); mascando(K, t); olhos(K, "meio"); beterK.visible = true; segura(K, "d", beterK, 0.06, 0, 0.02);
    voa(s, T.n6[0] - N5K, [2.8, 1.25, 2.9], [2.6, 1.15, 2.6], [1.9, 0.95, 1.5], [1.9, 0.9, 1.5], 46); }],
  // --- "Hoje de manhã..." (o sol abre o olho)
  [T.n6[0], T.trono, S, (t, s) => { kSentado(t); solRosto("olha"); mira(V3(3.6, 21, -30), V3(4, 26, -75), lerp(50, 38, ease(clamp(s / 0.4))), s, 2); }],
  // --- no trono: pum, splash, ele olha pra baixo... luz vermelha
  [T.trono, T.boom2, S, (t, s) => { const olha = seg(t, T.olha, T.olha + 0.35); kevinNoTrono(t, SENTA_VASO(t, olha)); olhos(K, olha > 0.5 ? "arregalado" : "meio"); boca(K, "fechada");
    nuvemPum(bunda(K), t - T.pum0, 0.4, 5, V3(0, 0, -1)); poca.visible = t > T.splash; vermelho.intensity = t > T.splash ? 3 : 0;
    const h = cabeca(K); mira(V3(0.6, 1.9, -18.4), V3(h.x, h.y - 0.25, h.z), 50, s, 1); }],
  // --- "Socorro! Tá vermelho!" (Kevin grita, luz vermelha no rosto)
  [T.boom2, T.dun, S, (t, s) => { kevinNoTrono(t, SUSTO); olhos(K, "arregalado"); boca3(K, t, 1.3); poca.visible = true; vermelho.intensity = 4;
    close(K, 0.65, 0.0, -0.05, lerp(42, 28, ease(clamp(s / 0.15))), s, 5 * (1 - seg(s, 0.3, 1.2))); meme(s); pos.fin.uniforms.quente.value = 0.25; }, 1.1],
  // --- "tun tun tuuun"
  [T.dun, T.s3[0], S, (t, s) => { kevinNoTrono(t, SUSTO); olhos(K, "arregalado"); boca(K, "aberta"); poca.visible = true; vermelho.intensity = 4;
    const z = s < 0.28 ? 0 : s < 0.56 ? 1 : 2; close(K, [0.9, 0.62, 0.4][z], [0.3, -0.25, 0][z], 0.0, 40, s, z === 2 ? 2 : 0.6, 0, [0.1, -0.1, 0][z]);
    const u = pos.fin.uniforms; u.sat.value = 1.2; u.quente.value = 0.1 + z * 0.05; u.vin.value = 0.6 + z * 0.15; }, 0.95],
  // --- "Calma, é só a beterraaaba!" (coral, segurando uma beterraba)
  [T.s3[0], T.n7[0], L, (t, s) => apresenta(t, s, "beterraba", 1.7, 1.05, 0.1, 38)],
  // --- intestino: o cocô (com olhinhos) muda de verde pra marrom com a bile
  [T.n7[0], T.n8[0], E, (t, s) => { const k = seg(t, T.n7[0] + 1.2, T.n7[1] - 0.3); E.chiclete.material.color.copy(corVerde).lerp(corMarrom, k); E.chiclete.material.emissive.setHex(0x101000);
    E.suco.material.color.setHex(0x70d030); const g = E.chiclete.position; mira(g.clone().add(V3(0.2, 0.3, lerp(1.6, 1.0, ease(s / 4)))), g.clone().add(V3(0, 0.03, 0)), 50, s); }],
  // --- "Três quartos dele são água..." — e as bactérias dançando em volta
  [T.n8[0], T.n9[0], E, (t, s) => { E.chiclete.material.color.copy(corMarrom); E.chiclete.material.emissive.setHex(0x100800); E.suco.material.color.setHex(0x30c0ff);
    const g = E.chiclete.position; const q = seg(t, N8B, N8B + 0.6);
    bacs.forEach((b, i) => { const u = b.userData, a = t * u.v + u.f; b.position.set(g.x + Math.cos(a) * u.r * q, g.y + u.h + Math.sin(t * 6 + i) * 0.04, g.z + Math.sin(a) * u.r * q); b.rotation.y = -a; b.visible = q > 0; });
    mira(g.clone().add(V3(-0.3, 0.45, 1.25)), g.clone().add(V3(0, 0.02, 0)), 54, s, 0.8); }],
  // --- "E o cheiro? São elas soltando gás." + PRRRT
  [T.n9[0], T.m2[0], S, (t, s) => { kSentado(t, t > T.pum1 ? pose({ ...SENTA(t), cx: -0.1, px: -0.3 }) : SENTA(t)); olhos(K, t > T.pum1 ? "fechado" : "meio"); boca(K, t > T.pum1 ? "grito" : "fechada"); gnomo(t);
    K.position.y = t > T.pum1 ? Math.max(0, Math.sin((t - T.pum1) * 30)) * 0.04 * (1 - seg(t, T.pum1 + 0.2, T.pum1 + 0.9)) : 0;
    nuvemPum(bunda(K), t - T.pum1, 1.6, 22, V3(0, 0.1, 0.2));
    voa(s, T.m2[0] - T.n9[0], [3.3, 1.3, 4.0], [3.6, 1.5, 4.6], [1.8, 0.7, 1.4], [1.7, 0.75, 1.3], 52, 1 + 4 * (t > T.pum1 ? 1 - seg(t, T.pum1, T.pum1 + 0.7) : 0)); }],
  // --- gnomo: "Eita, que fedô!" e desmaia
  [T.m2[0], T.n10[0], S, (t, s) => { kSentado(t); olhos(K, "meio"); boca(K, "fechada"); gnomo(t); nuvemPum(bunda(K), t - T.pum1, 1.6, 22, V3(0, 0.1, 0.2));
    close(S.gnomo, lerp(0.8, 1.1, ease(s / 1.8)), 0.2, 0.05, 44, s); }],
  // --- "Os médicos até têm uma tabela com sete tipos de cocô." (quadro com a tabela)
  [T.n10[0], T.s4[0], L, (t, s) => { L.quadro.material.map = QT; apresenta(t, s, "quadro", 3.9, 3.3, -0.6, 46); }],
  // --- "Do tipo pedrinha... ao tipo sopinhaaa!" (coral) — tabela grande na tela
  [T.s4[0], T.n11[0], L, (t, s) => { L.quadro.material.map = QT; apresenta(t, s, "canta", 2.2, 1.7, 0.1, 40); }],
  // --- "Moral da história: se você cagar quadrado... ou você é um vombate,"
  [T.n11[0], N11V, L, (t, s) => apresenta(t, s, "fala", 1.6, 1.25, 0.15)],
  // --- "...ou precisa de um médico." — o vombate olhando pra câmera
  [N11V, T.s5[0], S, (t, s) => { kSentado(t); vombate(t, 0, 0.25); cubos.slice(0, 3).forEach((c, i) => c.position.set(VPOS.x + 0.38 + i * 0.1, 0.043, VPOS.z - 0.15));
    mira(V3(VPOS.x + 0.3, 0.6, VPOS.z + 2.1), V3(VPOS.x + 0.15, 0.28, VPOS.z), 38, s, 0.8); }],
  // --- "Vombaaate!" (coral) — sobe até o sol sorrindo
  [T.s5[0], T.fim + 1, S, (t, s) => { kSentado(t); vombate(t, 0, 0.25); solRosto("sorri"); cubos.slice(0, 3).forEach((c, i) => c.position.set(VPOS.x + 0.38 + i * 0.1, 0.043, VPOS.z - 0.15));
    const z = seg(s, 0.6, 2.2); voa(s, T.fim - T.s5[0], [VPOS.x + 0.3, 0.6, VPOS.z + 2.1], [1.5, 10, -20], [VPOS.x + 0.15, 0.28, VPOS.z], [4, 26, -75], lerp(36, 46, z)); const u = pos.fin.uniforms; u.onda.value = 0.3 * z; u.tempo.value = t; }],
];
const INICIO = { [S.cena.uuid]: 0, [E.cena.uuid]: T.n7[0] - 2, [L.cena.uuid]: 0 };

// ---------- sobreposições 2D ----------
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 16; } g.putImageData(img, 0, 0); return c; });
function onoma(txt, x, y, px, esc, cor, t0, t, dur = 0.9, rot = 0) {
  if (t < t0 || t > t0 + dur) return;
  const k = clamp((t - t0) / 0.08); const sc = lerp(1.8, 1, ease(k)) * (1 + Math.sin((t - t0) * 40) * 0.03);
  ov.save(); ov.translate(x, y); ov.rotate(rot); ov.scale(sc, sc); textoPixel(ov, txt, 0, 0, px, esc, cor); ov.restore();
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
    textoPixel(ov, String(i + 1), x0 + 60, y + 30, 16, 5, "#141018");
    desenhaTipo(ov, i, x0 + 170, y + hh / 2, 7);
    textoPixel(ov, NOMES[i], x0 + 700, y + 45, 12, 3.6, "#141018");
  }
  ov.restore();
}
function overlay(t) {
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  // pergunta do gancho na tela
  if (t > 0.3 && t < T.s1[1] + 0.2) { textoPixel(ov, "VOCÊ JÁ", W / 2, 260, 18, 7, "#ffffff"); textoPixel(ov, "CAGOU", W / 2, 400, 22, 9, "#ffd060"); textoPixel(ov, "QUADRADO?", W / 2, 570, 20, 8, "#ff70b0"); }
  onoma("VOMBATE", W / 2, 300, 20, 8, "#d8b0ff", N1V + 0.1, t, T.cubos - N1V);
  onoma("PLOC!", 330, 1150, 14, 6, "#c08a50", T.cubos, t, 0.3, -0.1); onoma("PLOC!", 700, 1050, 14, 6, "#c08a50", T.cubos + 0.22, t, 0.3, 0.1); onoma("PLOC!", 520, 1250, 14, 6, "#c08a50", T.cubos + 0.44, t, 0.35);
  onoma("É O QUÊ?!", W / 2, 1450, 18, 8, "#ffe030", T.m1[0] - 0.05, t, T.m1[1] - T.m1[0] + 0.3, -0.05);
  onoma("NÃO ROLA!", W / 2, 360, 16, 6, "#fff4c0", N2R + 1.0, t, T.n3[0] - N2R - 1.0);
  if (t > T.en[0] && t < T.n4[0]) { textoPixel(ov, "EM INGLÊS:", W / 2, 1380, 12, 4, "#e8e8e8"); textoPixel(ov, "ANUS", W / 2, 1460, 22, 9, "#ffffff"); }
  if (t > T.s2[0] && t < T.s2[1] + 0.2) { const b = 1 + Math.sin(t * 16) * 0.03; ov.save(); ov.translate(W / 2, 1480); ov.scale(b, b); textoPixel(ov, "ÂNUUUS", 0, 0, 24, 8, "#ff70b0"); ov.restore(); }
  onoma("KEVIN", W / 2, 300, 20, 9, "#d8b0ff", T.n5[0] + 0.1, t, 1.6);
  onoma("(emo)", W / 2, 430, 12, 5, "#ff5a9a", T.n5[0] + 0.9, t, 1.0);
  onoma("NHAC", 760, 900, 12, 5, "#ff6090", T.nhac0, t, 0.25); onoma("NHAC", 330, 1000, 12, 5, "#ff6090", T.nhac2, t, 0.25); onoma("NHAC", 720, 1100, 12, 5, "#ff6090", T.nhac4, t, 0.25);
  if (t > T.n6[0] && t < T.trono) textoPixel(ov, "NO DIA SEGUINTE...", W / 2, 260, 13, 5, "#fff4c0");
  onoma("PRRT", 300, 1300, 12, 6, "#8ad030", T.pum0, t, 0.4, -0.1);
  onoma("SPLASH", 720, 1350, 12, 6, "#a0d8ff", T.splash, t, 0.4, 0.1);
  onoma("TÁ VERMELHO!", W / 2, 1500, 16, 6, "#ff3030", T.k1[0] + 0.7, t, T.k1[1] - T.k1[0] - 0.4, -0.04);
  if (t > T.n7[0] + 0.6 && t < T.n7[1]) textoPixel(ov, "BILE", W / 2, 300, 18, 7, "#90e040");
  if (t > T.n8[0] + 0.2 && t < N8B + 0.2) textoPixel(ov, "75% ÁGUA", W / 2, 300, 18, 7, "#80d8ff");
  if (t > N8B + 0.2 && t < T.n8[1]) { textoPixel(ov, "BILHÕES DE", W / 2, 260, 14, 5, "#c0f040"); textoPixel(ov, "BACTÉRIAS", W / 2, 360, 18, 7, "#c0f040"); }
  onoma("PRRRRRRRT!!", W / 2, 520, 18, 7, "#8ad030", T.pum1, t, 1.0, -0.08);
  tabela(t);
  const f = Math.max(clamp(1 - t / 0.3), clamp((t - (T.fim - 0.8)) / 0.8));
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
}

window.__seek = async (t) => {
  const pl = PL.find((p) => t >= p[0] && t < p[1]) || PL[PL.length - 1];
  const C = pl[2]; const u = t - INICIO[C.cena.uuid];
  reset(); pumUsadas = 0;
  if (C === E) quadroEstomago(E, u, cam); else if (C === L) quadroLab(L, t); else quadroSonho(S, t);
  K.userData.meleca(0.02 + 0.12 * Math.pow((t * 0.4) % 1, 1.5));
  pl[3](t, t - pl[0], u);
  if (C === E) { E.lanterna.position.copy(cam.position).add(V3(0.3, 0.4, 0)); E.lanterna.intensity = 2.2; pos.bloom.strength = 0.3; }
  luzRosto.position.copy(cam.position).add(V3(0.2, 0.3, 0)); luzRosto.visible = C === S;
  L.rostoL.position.copy(cam.position).add(V3(0.3, 0.3, 0));
  r.toneMappingExposure = pl[4] ?? (C === E ? 0.75 : 1.0); if (C === L && pos.bloom.strength === 0.6) pos.bloom.strength = 0.45;
  pos.render(C.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
