// "Engoli um chiclete" v2 (memes, puns) —, low poly estilo PS2 (motor do ps1b), parque ensolarado + dentro do estômago.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng, textoPixel } from "../../ps1b/src/motor.js";
import { criaPos } from "../../ps1b/src/pos.js";
import { pose, mistura, aplica, olhos, boca, fecharMao, segura, andar, parado, SENTADO } from "../../ps1b/src/boneco.js";
import { criaParque } from "./parque.js";
import { criaEstomago, quadroEstomago } from "./estomago.js";
import { ENV, T } from "../cena/dados.js";

const DUR = T.fim;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, W, H, { bloom: 0.35, raio: 0.5, limiar: 0.85 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.02, 600);
const ov = document.getElementById("ov").getContext("2d");
const P = criaParque(), E = criaEstomago();

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const _h = new THREE.Vector3(), _q = new THREE.Quaternion();
const env = (t) => ENV[clamp(Math.floor(t * 30), 0, ENV.length - 1)] || 0;
const cabeca = (bon) => { bon.updateMatrixWorld(true); return bon.userData.J.cab.getWorldPosition(_h).clone(); };
const eixos = (bon) => { bon.userData.J.cab.getWorldQuaternion(_q); return { n: V3(0, 0, 1).applyQuaternion(_q).normalize(), up: V3(0, 1, 0).applyQuaternion(_q).normalize() }; };
const treme = (t, a = 1) => V3(Math.sin(t * 1.7) * 0.006 + Math.sin(t * 4.3) * 0.003, Math.sin(t * 2.1) * 0.005 + Math.sin(t * 5.1) * 0.002, 0).multiplyScalar(a);
function mira(p, alvo, fov, t, a = 1) { cam.fov = fov; cam.updateProjectionMatrix(); cam.position.copy(p).add(treme(t, a)); cam.lookAt(alvo); }
function close(bon, dist, lado, cima, fov, t, a = 1, olhaY = 0) {
  const h = cabeca(bon); const { n, up } = eixos(bon);
  const sd = new THREE.Vector3().crossVectors(up, n).normalize();
  mira(h.clone().addScaledVector(n, dist).addScaledVector(sd, lado).addScaledVector(up, cima), h.clone().addScaledVector(up, olhaY), fov, t, a);
}
function voa(s, d, a0, a1, l0, l1, fov, a = 1) { const k = ease(s / d); mira(V3(...a0).lerp(V3(...a1), k), V3(...l0).lerp(V3(...l1), k), fov, s, a); }
function boca3(bon, t, f = 1) { const v = env(t) * f; boca(bon, v > 0.55 ? "grito" : v > 0.18 ? "aberta" : "fechada"); }
function mascando(bon, t) { boca(bon, Math.floor(t * 7) % 2 ? "aberta" : "fechada"); }
function bolaNaBoca(bon, raio) {
  const h = cabeca(bon); const { n, up } = eixos(bon);
  P.bola.visible = raio > 0.004; P.bola.scale.setScalar(raio);
  P.bola.position.copy(h).addScaledVector(up, -0.06).addScaledVector(n, 0.11 + raio * 0.9);
}

// poses
const SENTA = pose({ ...SENTADO, cx: 0.06, px: 0.04, beX: -0.35, beZ: 0.14, ceX: -0.75, bdX: -0.35, bdZ: -0.14, cdX: -0.75 });
const ENGOLE = pose({ ...SENTA, px: -0.25, cx: -0.08, bdX: -1.2, bdZ: -0.35, cdX: -1.9 }); // mão no pescoço
const LEMBRA = pose({ ...SENTA, px: -0.22, py: 0.25, cx: -0.02 });
const APONTA = (t) => pose({ ...parado(t), bdX: -1.45 + Math.sin(t * 9) * 0.12, bdZ: -0.12, cdX: -0.15, beX: -0.2, beZ: 0.5, ceX: -1.7, px: 0.05 + Math.sin(t * 9) * 0.03 });
const ALIVIO = (t) => pose({ ...parado(t), cx: -0.05, px: -0.1, beX: -0.1, beZ: 0.25, bdX: -0.1, bdZ: -0.25 });
const DESPEJA = (t) => pose({ ...parado(t), px: -0.55, cx: -0.12, bdX: -2.7, bdZ: 0.15, cdX: -0.6, beX: -0.2, beZ: 0.2 });

function zeSentado(t, p = SENTA) {
  P.ze.position.set(-0.1, 0, -0.05); P.ze.rotation.set(0, 0, 0); P.ze.visible = true;
  aplica(P.ze, p); fecharMao(P.ze, 0.3);
}
function radioVibra(t) { const v = t < 6.0 ? env(t) : 0; P.radio.scale.set(1 + v * 0.03, 1 + v * 0.05, 1 + v * 0.03); }

// trajeto da corrida até o banheiro
const DE = V3(-0.1, 0, 0.45), PORTA = V3(3.82, 0, 1.25);
const reset = () => {
  P.mae.visible = false; P.bola.visible = false; P.caixa.visible = false; P.pedacos.forEach((p) => (p.position.y = -10));
  P.portaPiv.rotation.y = 0; P.wc.rotation.set(0, -0.4, 0); P.wc.position.set(4.2, 0, 0.4);
  P.sol.position.set(6, 11, 7); P.sol.intensity = 2.8; P.radio.scale.setScalar(1); P.banco.position.set(0, 0, 0);
  P.pum.forEach((m) => (m.visible = false)); P.suor.forEach((g) => (g.position.y = -10)); P.mascara.visible = false;
  P.ped.position.set(-6, 0, 1.7); P.ped.rotation.set(0, Math.PI / 2, 0); P.ped.visible = true;
  const u = pos.fin.uniforms; u.sat.value = 1.12; u.quente.value = 0.04; u.vin.value = 0.35; u.sharp.value = 0.55; u.ca.value = 3.5;
};
// nuvem de pum: n bolotas saindo de 'o' (idade em s, força = tamanho)
let pumUsadas = 0;
function nuvemPum(o, idade, forca = 1, n = 12, dir = V3(0, 0.3, -1)) {
  if (idade < 0 || idade > 3) return;
  const R = rng(Math.floor(o.x * 100 + o.z * 37) + n);
  for (let i = 0; i < n && pumUsadas < P.pum.length; i++) {
    const m = P.pum[pumUsadas++]; const k = clamp(idade / (0.6 + R() * 0.6));
    const dx = V3((R() - 0.5) * 1.4, R() * 0.9 + 0.2, (R() - 0.5) * 1.4).add(dir.clone().multiplyScalar(0.8)).multiplyScalar(forca * ease(k) * 0.9);
    m.visible = true; m.position.copy(o).add(dx); m.position.y += idade * 0.25;
    m.scale.setScalar((0.08 + R() * 0.12) * forca * (0.4 + ease(k) * 1.4)); m.rotation.set(i, i * 2, idade);
    m.material.opacity = 0.65 * (1 - clamp((idade - 1.2) / 1.6));
  }
}
const bunda = (bon) => { bon.updateMatrixWorld(true); const p = bon.userData.J.quadril.getWorldPosition(V3(0, 0, 0)); const { n } = eixos(bon); return p.addScaledVector(n, -0.2); };
function suando(t, bon) {
  const h = cabeca(bon);
  P.suor.forEach((g, i) => { const f = (t * 1.3 + i / 6) % 1; const lado = i % 2 ? 1 : -1; g.position.set(h.x + lado * (0.09 + (i % 3) * 0.015), h.y + 0.08 - f * 0.25, h.z + 0.04); });
}
const NARIZ = (t) => pose({ ...parado(t), bdX: -2.05, bdZ: 0.35, cdX: -2.3, px: 0.15, cx: -0.12, beX: 0.2, beZ: 0.45 });
function pedestre(t) {
  // anda pela calçada até perto do banco, para, tampa o nariz, desmaia no pumzão
  const tA = T.grilos, tB = T.m2[0], tC = T.pum2 + 0.25;
  const k = clamp((t - tA) / (tB - tA - 0.15)); P.ped.position.set(lerp(-6, -1.1, k), 0, 1.7);
  if (t < tB - 0.1) { aplica(P.ped, andar((t - tA) * 1.6, 1)); olhos(P.ped, "aberto"); boca(P.ped, "fechada"); }
  else if (t < tC) { P.ped.rotation.y = Math.PI * 0.85; aplica(P.ped, NARIZ(t)); olhos(P.ped, "arregalado"); boca3(P.ped, t, 1.2); }
  else { const q = seg(t, tC, tC + 0.5); P.ped.rotation.set(-1.5 * q, Math.PI * 0.85, 0); P.ped.position.y = 0.12 * q; aplica(P.ped, pose({ beZ: 1.2 * q, bdZ: -1.2 * q })); olhos(P.ped, q > 0.5 ? "fechado" : "arregalado"); boca(P.ped, "grito"); }
}
const SENTA_VASO = pose({ ...SENTADO, cx: 0.25, px: 0.1, beX: -0.6, ceX: -1.2, bdX: -0.6, cdX: -1.2, beZ: 0.2, bdZ: -0.2 });

const F = T.f3, Fm = (F[0] + F[1]) / 2;
const PL = [
  // --- rádio dando a notícia
  [0, 2.0, P, (t, s) => { zeSentado(t); mascando(P.ze, t); olhos(P.ze, "meio"); radioVibra(t); voa(s, 2, [2.6, 2.3, 6.2], [1.7, 1.5, 4.3], [0.2, 0.7, 0], [0.3, 0.8, 0], 52); }],
  [2.0, 3.6, P, (t, s) => { zeSentado(t); mascando(P.ze, t); radioVibra(t); voa(s, 1.6, [1.05, 0.78, 0.55], [0.92, 0.72, 0.42], [0.62, 0.58, -0.02], [0.62, 0.57, -0.02], 44, 0.6); }],
  [3.6, T.gulp - 0.03, P, (t, s) => { zeSentado(t); olhos(P.ze, "meio"); boca(P.ze, "fechada"); radioVibra(t); bolaNaBoca(P.ze, lerp(0.015, 0.15, ease(s / 2.3))); close(P.ze, lerp(1.0, 0.75, ease(s / 2.3)), 0.28, -0.05, 40, s); }],
  [T.gulp - 0.03, T.boom, P, (t, s) => { zeSentado(t, ENGOLE); olhos(P.ze, "arregalado"); boca(P.ze, "aberta"); bolaNaBoca(P.ze, 0.15 * clamp(1 - s / 0.1)); close(P.ze, 0.6, 0.05, -0.02, 40, s, 3); }],
  // --- ZOOM DE MEME + "É o quê?!"
  [T.boom, T.m1[1] + 0.3, P, (t, s) => { zeSentado(t, ENGOLE); olhos(P.ze, "arregalado"); boca(P.ze, "grito");
    close(P.ze, 0.6, 0.0, -0.02, lerp(40, 21, ease(s / 0.12)), s, 6 * (1 - seg(s, 0.2, 0.9)));
    const u = pos.fin.uniforms; u.sat.value = 1.8; u.quente.value = 0.1; u.sharp.value = 2.2; u.ca.value = 8; }, 1.15],
  [T.m1[1] + 0.3, T.f2[1] + 0.1, P, (t, s) => { const d = T.f2[1] + 0.1 - (T.m1[1] + 0.3);
    zeSentado(t, mistura(ENGOLE, LEMBRA, seg(s, 0.1, 0.5))); olhos(P.ze, s < 0.4 ? "arregalado" : "meio"); boca(P.ze, "fechada");
    close(P.ze, lerp(0.75, 0.48, ease(s / d)), -0.12, 0.02, 38, s);
    pos.fin.uniforms.sat.value = lerp(1.1, 0.5, seg(s, 0.5, d)); pos.fin.uniforms.vin.value = lerp(0.35, 0.9, seg(s, 0.5, d)); }, 0.95],
  // --- lembrança da mãe (sépia), cantando com vibrato de ópera
  [T.f2[1] + 0.1, Fm, P, (t, s) => { zeSentado(t, LEMBRA); P.mae.visible = true; aplica(P.mae, APONTA(t)); fecharMao(P.mae, 0.9, "d"); boca3(P.mae, t); olhos(P.mae, "arregalado");
    voa(s, Fm - T.f2[1], [-0.55, 1.5, -0.75], [-0.45, 1.45, -0.55], [0.2, 1.4, 1.55], [0.2, 1.45, 1.55], 46); }, 1.0],
  [Fm, T.dun, P, (t, s) => { zeSentado(t, LEMBRA); P.mae.visible = true; aplica(P.mae, pose({ ...APONTA(t), beX: -2.6, bdX: -2.6, beZ: 0.3, bdZ: -0.3, cdX: -0.2, ceX: -0.2 })); boca3(P.mae, t, 1.3); olhos(P.mae, env(t) > 0.5 ? "fechado" : "arregalado");
    close(P.mae, lerp(1.0, 0.7, ease((t - Fm) / (T.dun - Fm))), 0.15, 0.02, 42, s, 1, 0.14); }, 1.0],
  // --- "dun dun duuun": 3 zooms dramáticos na cara dele
  [T.dun, T.scratch, P, (t, s) => { zeSentado(t, LEMBRA); olhos(P.ze, "arregalado"); boca(P.ze, "aberta");
    const z = s < 0.28 ? 0 : s < 0.56 ? 1 : 2; close(P.ze, [0.9, 0.62, 0.4][z], [0.3, -0.25, 0][z], 0.02, 40, s, z === 2 ? 2 : 0.6);
    const u = pos.fin.uniforms; u.sat.value = 0.9; u.quente.value = 0.1 + z * 0.03; u.vin.value = 0.6 + z * 0.15; }, 0.9],
  // --- arranhão do disco: "Calma. Isso é mentira."
  [T.scratch, T.f4[1] + 0.1, P, (t, s) => { zeSentado(t, mistura(LEMBRA, SENTA, seg(s, 0.6, 1.1))); olhos(P.ze, s < 1.0 ? "arregalado" : "aberto"); if (s > 1) mascando(P.ze, t); else boca(P.ze, "fechada");
    voa(s, 2, [0.35, 1.25, 2.0], [0.25, 1.2, 1.7], [-0.1, 1.2, 0], [-0.1, 1.25, 0], 46); if (s < 0.38) pos.fin.uniforms.sat.value = 0; }],
  // --- dentro do estômago (chiclete com olhinhos)
  [T.f4[1] + 0.1, T.f5[0] + 1.6, E, (t, s, u) => { const g = E.chiclete.position; voa(s, 1.75, [g.x, g.y + 0.5, g.z + 4.5], [g.x, g.y + 0.25, g.z + 1.4], [g.x, g.y, g.z - 1], [g.x, g.y, g.z], 62); }],
  [T.f5[0] + 1.6, T.f5[0] + 3.3, E, (t, s, u) => { const g = E.chiclete.position; mira(g.clone().add(V3(0.12, 0.22, lerp(0.95, 0.75, s / 1.7))), g.clone().add(V3(0, 0.06, 0)), 46, s); }],
  [T.f5[0] + 3.3, T.f6[0], E, (t, s, u) => { const g = E.chiclete.position; mira(g.clone().add(V3(-0.95, 0.4, 0.4)), g.clone().add(V3(0, -0.05, -0.7)), 56, s, 0.8); }],
  // --- "E em poucos dias..." (tempo passando) + grilos, o pedestre chegando
  [T.f6[0], T.pum1, P, (t, s) => { zeSentado(t); olhos(P.ze, "meio"); mascando(P.ze, t); pedestre(t);
    const a = Math.max(0, T.grilos - t) * 7; P.sol.position.set(Math.cos(a) * 10, 9 + Math.sin(a * 0.5) * 3, Math.sin(a) * 10 + 4);
    voa(s, T.pum1 - T.f6[0], [3.2, 2.6, 7.2], [3.0, 2.5, 6.8], [0.4, 0.9, 0], [0.2, 0.9, 0.5], 54); }],
  // --- prrrt! (pum pequeno): cara dele
  [T.pum1, T.m2[0], P, (t, s) => { zeSentado(t); P.banco.position.y = Math.max(0, Math.sin(s * 40)) * 0.015 * (1 - seg(s, 0.1, 0.4)); P.ze.position.y = P.banco.position.y;
    olhos(P.ze, s < 0.15 ? "aberto" : "arregalado"); boca(P.ze, "fechada"); pedestre(t); nuvemPum(bunda(P.ze), s, 0.5, 6, V3(0, 0, -1));
    close(P.ze, 0.7, 0.2, 0.0, 42, s, 1 + 3 * (1 - seg(s, 0.05, 0.35))); }],
  // --- "Eita, que fedô!" (pedestre tampando o nariz)
  [T.m2[0], T.pum2, P, (t, s) => { zeSentado(t); olhos(P.ze, "meio"); boca(P.ze, "fechada"); pedestre(t); nuvemPum(bunda(P.ze), t - T.pum1, 0.6, 6, V3(0, 0, -1));
    close(P.ped, lerp(1.1, 0.85, ease(s / 1.7)), 0.3, 0.05, 44, s); }],
  // --- PUMZÃO: nuvem verde gigante, o pedestre desmaia
  [T.pum2, T.corre, P, (t, s) => { zeSentado(t, pose({ ...SENTA, cx: -0.1, px: -0.3 })); olhos(P.ze, "fechado"); boca(P.ze, "grito"); pedestre(t);
    const pulo = Math.max(0, Math.sin(s * 30)) * 0.04 * (1 - seg(s, 0.2, 0.9)); P.banco.position.y = pulo; P.ze.position.y = pulo;
    nuvemPum(bunda(P.ze), s, 1.8, 26, V3(0, 0.1, 0.2));
    voa(s, 1.1, [1.2, 1.6, 4.6], [1.4, 1.9, 5.3], [-0.5, 0.8, 0.8], [-0.5, 1.0, 0.8], 50, 1 + 5 * (1 - seg(s, 0.0, 0.7))); }],
  // --- correndo pro banheiro soltando pum (cantando "ele... sai no banheiro" com iodelei)
  [T.corre, T.porta + 0.15, P, (t, s) => { pedestre(t);
    const k = clamp(s / 1.35); const p = DE.clone().lerp(PORTA, k); P.ze.position.copy(p); P.ze.visible = s < 1.38;
    P.ze.rotation.set(0, Math.atan2(PORTA.x - DE.x, PORTA.z - DE.z), 0);
    aplica(P.ze, pose({ ...andar(s * 2.8, 1.4), cx: 0.3, px: -0.1, beX: -0.4, bdX: 0.6, cdX: -1.2 })); olhos(P.ze, "arregalado"); boca(P.ze, "grito");
    P.portaPiv.rotation.y = -1.6 * seg(s, 0.95, 1.2) * (1 - seg(s, 1.36, 1.42));
    for (const tp of [0.2, 0.5, 0.85]) { const q = clamp((s - tp) / 1.35); nuvemPum(DE.clone().lerp(PORTA, q).add(V3(0, 0.8, 0)), s - tp, 0.5, 4, V3(0, 0, 0)); }
    voa(s, T.porta + 0.15 - T.corre, [0.7, 1.4, 3.6], [3.2, 1.4, 4.4], [0.3, 0.9, 0.6], [3.7, 1.0, 1.0], 50); }],
  // --- dentro do banheiro: força, suor, careta
  [T.porta + 0.15, T.treme, P, (t, s) => { P.ze.visible = true; P.ze.position.set(40, 0.0, -0.22); P.ze.rotation.set(0, 0, 0);
    const forca = Math.sin(s * 22) * 0.012; aplica(P.ze, pose({ ...SENTA_VASO, cx: SENTA_VASO.cx + forca })); fecharMao(P.ze, 0.9);
    olhos(P.ze, Math.floor(s * 2.5) % 2 ? "fechado" : "arregalado"); boca(P.ze, Math.floor(s * 2.5) % 2 ? "grito" : "fechada"); suando(t, P.ze);
    const h = cabeca(P.ze); mira(V3(40.12, 1.55, 0.9), V3(h.x, h.y - 0.12, h.z), 62, s, 1.5); }, 1.1],
  // --- banheiro tremendo por fora, fumaça verde saindo, descarga e "plim"
  [T.treme, T.f8[0], P, (t, s) => { P.ze.visible = false; const k = 0.04 * (1 - seg(t, T.descarga, T.descarga + 0.4));
    P.wc.rotation.set(Math.sin(t * 47) * k * 0.5, -0.4, Math.sin(t * 61) * k); P.wc.position.y = Math.abs(Math.sin(t * 33)) * k * 0.6;
    for (let i = 0; i < 4; i++) nuvemPum(V3(4.2, 2.35, 0.4), s - i * 0.33, 0.8, 5, V3(0, 1, 0));
    voa(s, T.f8[0] - T.treme, [2.6, 0.4, 3.4], [3.0, 0.5, 2.9], [4.1, 1.6, 0.5], [4.1, 1.5, 0.5], 52, 1 + 2 * k / 0.04); }],
  // --- "Ou seja: pode mascar tranquilo." (sai aliviado)
  [T.f8[0], T.f9[0], P, (t, s) => { P.portaPiv.rotation.y = -1.5 * seg(s, 0.05, 0.4);
    const sai = seg(s, 0.3, 1.2); P.ze.visible = true; P.ze.position.copy(V3(4.0, 0, 0.7).lerp(V3(3.45, 0, 1.75), sai)); P.ze.rotation.set(0, 0.35 - 0.4 * sai, 0);
    aplica(P.ze, s < 1.2 ? andar(s * 1.5, 0.8) : ALIVIO(t)); olhos(P.ze, s < 1.4 ? "fechado" : "meio"); if (s > 1.4) mascando(P.ze, t); else boca(P.ze, "fechada");
    nuvemPum(V3(4.15, 1.3, 0.75), s + 0.2, 0.7, 12, V3(0.3, 0.6, -0.2));
    voa(s, T.f9[0] - T.f8[0], [3.0, 1.35, 3.7], [3.15, 1.4, 3.35], [3.8, 1.2, 1.0], [3.5, 1.3, 1.6], 46); }],
  // --- "Só não engole a caixa inteeeira!" (coral)
  [T.f9[0], T.enche, P, (t, s) => { P.portaPiv.rotation.y = -1.5; P.ze.visible = true; P.ze.position.set(3.45, 0, 1.75); P.ze.rotation.set(0, -0.05, 0);
    aplica(P.ze, DESPEJA(t)); fecharMao(P.ze, 0.6, "d"); olhos(P.ze, "arregalado"); boca(P.ze, "grito");
    P.caixa.visible = true; segura(P.ze, "d", P.caixa, 0.05, 2.2, 0.02);
    const h = cabeca(P.ze); const { n, up } = eixos(P.ze); const bocaP = h.clone().addScaledVector(up, -0.06).addScaledVector(n, 0.1);
    P.pedacos.forEach((p, i) => { const f = ((s * 1.6 + i / 9) % 1); p.position.copy(P.caixa.position.clone().lerp(bocaP, f)); p.rotation.set(i + s * 9, i * 2, s * 5); });
    voa(s, T.enche - T.f9[0], [3.6, 1.55, 3.0], [3.55, 1.6, 2.8], [3.45, 1.5, 1.75], [3.45, 1.55, 1.75], 50); }],
  [T.enche, T.pow, P, (t, s) => { P.portaPiv.rotation.y = -1.5; P.ze.visible = true; P.ze.position.set(3.45, 0, 1.75); P.ze.rotation.set(0, -0.05, 0);
    aplica(P.ze, ALIVIO(t)); olhos(P.ze, "arregalado"); boca(P.ze, "fechada");
    bolaNaBoca(P.ze, lerp(0.02, 0.42, Math.pow(clamp(s / (T.pow - T.enche)), 1.6)));
    close(P.ze, 1.15, 0.05, 0.0, 46, s, 1 + seg(s, 1.0, 1.6) * 2); }],
  // --- depois do POW: cara coberta de chiclete + trombone triste
  [T.pow, T.fim + 1, P, (t, s) => { P.portaPiv.rotation.y = -1.5; P.ze.visible = true; P.ze.position.set(3.45, 0, 1.75); P.ze.rotation.set(0, -0.05, 0);
    aplica(P.ze, pose({ ...parado(t), beZ: 1.0 + Math.sin(t * 3) * 0.1, bdZ: -1.0, ceX: -0.6, cdX: -0.6, px: 0.25 * seg(s, 0.6, 2.2) })); olhos(P.ze, "arregalado");
    const h = cabeca(P.ze); const { n, up } = eixos(P.ze); P.mascara.visible = true; P.mascara.position.copy(h).addScaledVector(n, 0.02); P.mascara.quaternion.setFromUnitVectors(V3(0, 1, 0), n);
    P.mascara.scale.set(1.15, 1, 1.35);
    close(P.ze, lerp(0.9, 1.3, ease(s / 2.5)), 0.1, 0.05, 44, s, 1); }],
];
const INICIO = { [P.cena.uuid]: 0, [E.cena.uuid]: T.f4[1] + 0.1 };

// ---------- sobreposições 2D (balão de pensamento pixelado, carimbo, texto) ----------
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 12; } g.putImageData(img, 0, 0); return c; });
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
  onoma("É O QUÊ?!", W / 2, 1450, 18, 8, "#ffe030", T.m1[0] - 0.05, t, T.m1[1] - T.m1[0] + 0.35, -0.05);
  // balão "7 ANOS?!" na lembrança
  if (t > Fm && t < T.dun) { const k = Math.min(1, (t - Fm) / 0.15); const b = 1 + Math.sin(t * 18) * 0.02; nuvem(ov, W / 2, 330, 640, 250, k * b); if (k >= 1) { textoPixel(ov, "7 ANOS", W / 2, 230, 20, 7, "#d02020"); textoPixel(ov, "NA BARRIGA!", W / 2, 370, 14, 4, "#141414"); } }
  // carimbo MITO
  const tm = T.f4[0] + 0.85;
  if (t > tm && t < T.f4[1] + 0.1) {
    const k = clamp((t - tm) / 0.12); const sc = lerp(2.4, 1, ease(k));
    ov.save(); ov.translate(W / 2, 760); ov.rotate(-0.18); ov.scale(sc, sc); ov.globalAlpha = 0.92;
    ov.strokeStyle = "#d01818"; ov.lineWidth = 22; ov.strokeRect(-300, -110, 600, 220);
    ov.restore(); ov.globalAlpha = 1;
    if (k >= 1) { ov.save(); ov.translate(W / 2, 760); ov.rotate(-0.18); textoPixel(ov, "MITO!", 0, -95, 22, 11, "#e01c1c"); ov.restore(); }
  }
  if (t > T.f6[0] && t < T.grilos + 0.4) textoPixel(ov, "2 DIAS DEPOIS...", W / 2, 260, 14, 6, "#fff4c0");
  onoma("cri cri cri", W / 2, 1500, 12, 5, "#e8f0d0", T.grilos, t, 0.6);
  onoma("PRRT!", 700, 1250, 16, 8, "#9ad040", T.pum1, t, 0.55, 0.12);
  onoma("PRRRRRRRRT!!", W / 2, 520, 18, 7, "#8ad030", T.pum2, t, 1.0, -0.08);
  onoma("BRRRUM", W / 2, 420, 16, 7, "#8ad030", T.treme + 0.05, t, 0.6, 0.1);
  onoma("PRRT", 300, 700, 14, 6, "#8ad030", T.treme + 0.7, t, 0.5, -0.15);
  onoma("PLIM!", W / 2, 360, 18, 8, "#fff8a0", T.plim, t, 0.6);
  // POW rosa
  if (t >= T.pow && t < T.pow + 0.55) {
    const k = clamp((t - T.pow) / 0.1) * (1 - clamp((t - T.pow - 0.35) / 0.2)); ov.fillStyle = `rgba(255,110,176,${k})`; ov.fillRect(0, 0, W, H);
    const R = rng(55); ov.fillStyle = `rgba(255,61,150,${k})`; for (let i = 0; i < 40; i++) { const x = R() * W, y = R() * H, s2 = 30 + R() * 120; ov.fillRect(x, y, s2, s2 * 0.6); }
    if (t > T.pow + 0.05 && k > 0.5) textoPixel(ov, "POW!", W / 2, 820, 24, 12, "#ffffff");
  }
  // fade
  const f = Math.max(clamp(1 - t / 0.35), clamp((t - (T.fim - 0.5)) / 0.5));
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
}

window.__seek = async (t) => {
  const pl = PL.find((p) => t >= p[0] && t < p[1]) || PL[PL.length - 1];
  const S = pl[2]; const u = t - INICIO[S.cena.uuid];
  reset(); pumUsadas = 0;
  if (S === E) { quadroEstomago(E, u, cam); }
  pl[3](t, t - pl[0], u);
  if (S === E) E.lanterna.position.copy(cam.position).add(V3(0.3, 0.4, 0));
  r.toneMappingExposure = pl[4] ?? (S === E ? 1.25 : 1.0);
  if (t >= T.f2[1] + 0.1 && t < T.dun) { pos.fin.uniforms.sat.value = 0.3; pos.fin.uniforms.quente.value = 0.11; pos.fin.uniforms.vin.value = 0.8; }
  pos.render(S.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
