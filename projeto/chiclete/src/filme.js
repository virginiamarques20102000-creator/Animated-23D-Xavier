// "Engoli um chiclete" — 30 s, low poly estilo PS2 (motor do ps1b), parque ensolarado + dentro do estômago.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng, textoPixel } from "../../ps1b/src/motor.js";
import { criaPos } from "../../ps1b/src/pos.js";
import { pose, mistura, aplica, olhos, boca, fecharMao, segura, andar, parado, SENTADO } from "../../ps1b/src/boneco.js";
import { criaParque } from "./parque.js";
import { criaEstomago, quadroEstomago } from "./estomago.js";
import { ENV } from "../cena/dados.js";

const DUR = 30;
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
  P.sol.position.set(6, 11, 7); P.sol.intensity = 2.8; P.radio.scale.setScalar(1);
  pos.fin.uniforms.sat.value = 1.12; pos.fin.uniforms.quente.value = 0.04; pos.fin.uniforms.vin.value = 0.35;
};

const PL = [
  // --- rádio dando a notícia (voz de rádio)
  [0, 2.0, P, (t, s) => { zeSentado(t); mascando(P.ze, t); olhos(P.ze, "meio"); radioVibra(t); voa(s, 2, [2.6, 2.3, 6.2], [1.7, 1.5, 4.3], [0.2, 0.7, 0], [0.3, 0.8, 0], 52); }],
  [2.0, 3.6, P, (t, s) => { zeSentado(t); mascando(P.ze, t); radioVibra(t); voa(s, 1.6, [1.05, 0.78, 0.55], [0.92, 0.72, 0.42], [0.62, 0.58, -0.02], [0.62, 0.57, -0.02], 44, 0.6); }],
  [3.6, 5.9, P, (t, s) => { zeSentado(t); olhos(P.ze, "meio"); boca(P.ze, "fechada"); radioVibra(t); bolaNaBoca(P.ze, lerp(0.015, 0.15, ease(s / 2.3))); close(P.ze, lerp(1.0, 0.75, ease(s / 2.3)), 0.28, -0.05, 40, s); }],
  [5.9, 6.13, P, (t, s) => { zeSentado(t); olhos(P.ze, "arregalado"); boca(P.ze, "aberta"); bolaNaBoca(P.ze, 0.15 * (1 - s / 0.12)); close(P.ze, 0.5, 0.05, -0.02, 40, s, 3); }],
  [6.13, 8.45, P, (t, s) => { // voz abafada: ele lembra da mãe
    const p = s < 0.6 ? mistura(ENGOLE, LEMBRA, seg(s, 0.2, 0.6)) : LEMBRA; zeSentado(t, p);
    olhos(P.ze, s < 0.5 ? "arregalado" : "meio"); boca(P.ze, s < 0.3 ? "aberta" : "fechada");
    close(P.ze, lerp(0.75, 0.48, ease(s / 2.3)), -0.12, 0.02, 38, s);
    pos.fin.uniforms.sat.value = lerp(1.1, 0.5, seg(s, 0.8, 2.3)); pos.fin.uniforms.vin.value = lerp(0.35, 0.9, seg(s, 0.8, 2.3)); }, 0.95],
  // --- lembrança da mãe (sépia), ela canta "sete aaaanos"
  [8.45, 10.4, P, (t, s) => { zeSentado(t, LEMBRA); olhos(P.ze, "arregalado"); P.mae.visible = true; aplica(P.mae, APONTA(t)); fecharMao(P.mae, 0.9, "d"); boca3(P.mae, t); olhos(P.mae, "arregalado");
    voa(s, 1.95, [-0.55, 1.5, -0.75], [-0.45, 1.45, -0.55], [0.2, 1.4, 1.55], [0.2, 1.45, 1.55], 46); }, 1.0],
  [10.4, 12.3, P, (t, s) => { zeSentado(t, LEMBRA); P.mae.visible = true; aplica(P.mae, APONTA(t)); fecharMao(P.mae, 0.9, "d"); boca3(P.mae, t, 1.3); olhos(P.mae, "arregalado");
    close(P.mae, lerp(1.0, 0.7, ease(s / 1.9)), 0.15, 0.02, 42, s, 1, 0.14); }, 1.0],
  // --- "Calma. Isso é mentira."
  [12.3, 14.2, P, (t, s) => { zeSentado(t, mistura(LEMBRA, SENTA, seg(s, 0.6, 1.2))); olhos(P.ze, s < 1.1 ? "arregalado" : "aberto"); mascando(P.ze, t);
    voa(s, 1.9, [0.35, 1.25, 2.0], [0.25, 1.2, 1.7], [-0.1, 1.2, 0], [-0.1, 1.25, 0], 46); }],
  // --- dentro do estômago
  [14.2, 16.0, E, (t, s, u) => { const g = E.chiclete.position; voa(s, 1.8, [g.x, g.y + 0.5, g.z + 4.5], [g.x, g.y + 0.25, g.z + 1.5], [g.x, g.y, g.z - 1], [g.x, g.y, g.z], 62); }],
  [16.0, 17.9, E, (t, s, u) => { const g = E.chiclete.position; mira(g.clone().add(V3(lerp(0.6, 0.45, s / 1.9), 0.25, lerp(0.95, 0.75, s / 1.9))), g.clone().add(V3(0, 0.02, 0)), 48, s); }],
  [17.9, 19.8, E, (t, s, u) => { const g = E.chiclete.position; mira(g.clone().add(V3(-0.95, 0.4, 0.4)), g.clone().add(V3(0, -0.05, -0.7)), 56, s, 0.8); }],
  // --- "E em poucos dias..." (tempo passando)
  [19.8, 20.85, P, (t, s) => { zeSentado(t); olhos(P.ze, "meio"); mascando(P.ze, t);
    const a = s * 7; P.sol.position.set(Math.cos(a) * 10, 9 + Math.sin(a * 0.5) * 3, Math.sin(a) * 10); P.sol.intensity = 2.0 + Math.sin(a * 2) * 0.8;
    voa(s, 1.05, [3.2, 2.6, 7.2], [3.0, 2.5, 6.8], [1.4, 0.9, 0], [1.4, 0.9, 0], 54); }],
  // --- "ele sai no banheeeiro!" (correndo para o banheiro químico)
  [20.85, 22.35, P, (t, s) => {
    const k = clamp(s / 1.35); const p = DE.clone().lerp(PORTA, k); P.ze.position.copy(p); P.ze.visible = s < 1.38;
    P.ze.rotation.set(0, Math.atan2(PORTA.x - DE.x, PORTA.z - DE.z), 0);
    aplica(P.ze, pose({ ...andar(s * 2.8, 1.4), cx: 0.3, px: -0.1, beX: -0.4, bdX: 0.6, cdX: -1.2 })); olhos(P.ze, "arregalado"); boca(P.ze, "grito");
    P.portaPiv.rotation.y = -1.6 * seg(s, 0.95, 1.2) * (1 - seg(s, 1.38, 1.5));
    voa(s, 1.5, [0.7, 1.4, 3.6], [3.2, 1.4, 4.4], [0.3, 0.9, 0.6], [3.7, 1.0, 1.0], 50); }],
  [22.35, 23.92, P, (t, s) => { P.ze.visible = false; const k = 0.035 * (1 - seg(s, 1.2, 1.55)); P.wc.rotation.set(Math.sin(t * 47) * k * 0.5, -0.4, Math.sin(t * 61) * k); P.wc.position.y = Math.abs(Math.sin(t * 33)) * k * 0.6;
    voa(s, 1.57, [2.7, 0.35, 3.3], [3.0, 0.42, 2.85], [4.1, 1.5, 0.5], [4.1, 1.45, 0.5], 50, 1 + 2 * (1 - seg(s, 1.2, 1.5))); }],
  // --- "Ou seja: pode mascar tranquilo."
  [23.92, 26.15, P, (t, s) => { P.portaPiv.rotation.y = -1.5 * seg(s, 0.05, 0.4);
    const sai = seg(s, 0.3, 1.2); P.ze.visible = true; P.ze.position.copy(V3(4.0, 0, 0.7).lerp(V3(3.45, 0, 1.75), sai)); P.ze.rotation.set(0, 0.35 - 0.4 * sai, 0);
    aplica(P.ze, s < 1.2 ? andar(s * 1.5, 0.8) : ALIVIO(t)); olhos(P.ze, s < 1.4 ? "fechado" : "meio"); if (s > 1.4) mascando(P.ze, t); else boca(P.ze, "fechada");
    voa(s, 2.2, [3.0, 1.35, 3.7], [3.15, 1.4, 3.35], [3.8, 1.2, 1.0], [3.5, 1.3, 1.6], 46); }],
  // --- "Só não engole a caixa inteeeeira!"
  [26.15, 27.7, P, (t, s) => { P.portaPiv.rotation.y = -1.5; P.ze.visible = true; P.ze.position.set(3.45, 0, 1.75); P.ze.rotation.set(0, -0.05, 0);
    aplica(P.ze, DESPEJA(t)); fecharMao(P.ze, 0.6, "d"); olhos(P.ze, "arregalado"); boca(P.ze, "grito");
    P.caixa.visible = true; segura(P.ze, "d", P.caixa, 0.05, 2.2, 0.02);
    const h = cabeca(P.ze); const { n, up } = eixos(P.ze); const bocaP = h.clone().addScaledVector(up, -0.06).addScaledVector(n, 0.1);
    P.pedacos.forEach((p, i) => { const f = ((s * 1.6 + i / 9) % 1); p.position.copy(P.caixa.position.clone().lerp(bocaP, f)); p.rotation.set(i + s * 9, i * 2, s * 5); });
    voa(s, 1.55, [3.6, 1.55, 3.0], [3.55, 1.6, 2.8], [3.45, 1.5, 1.75], [3.45, 1.55, 1.75], 50); }],
  [27.7, 30, P, (t, s) => { P.portaPiv.rotation.y = -1.5; P.ze.visible = true; P.ze.position.set(3.45, 0, 1.75); P.ze.rotation.set(0, -0.05, 0);
    aplica(P.ze, ALIVIO(t)); olhos(P.ze, s < 1.6 ? "arregalado" : "fechado"); boca(P.ze, "fechada");
    bolaNaBoca(P.ze, s < 1.62 ? lerp(0.02, 0.42, Math.pow(clamp(s / 1.62), 1.6)) : 0);
    close(P.ze, 1.15, 0.05, 0.0, 46, s, 1 + seg(s, 1.0, 1.6) * 2); }],
];
const INICIO = { [P.cena.uuid]: 0, [E.cena.uuid]: 14.2 };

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
function overlay(t) {
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  // balão "7 ANOS?!" na lembrança
  if (t > 10.6 && t < 12.3) { const k = Math.min(1, (t - 10.6) / 0.15); const b = 1 + Math.sin(t * 18) * 0.02; nuvem(ov, W / 2, 330, 640, 250, k * b); if (k >= 1) { textoPixel(ov, "7 ANOS", W / 2, 230, 20, 7, "#d02020"); textoPixel(ov, "NA BARRIGA!", W / 2, 370, 14, 4, "#141414"); } }
  // carimbo MITO
  if (t > 13.42 && t < 14.2) {
    const k = clamp((t - 13.42) / 0.12); const sc = lerp(2.4, 1, ease(k));
    ov.save(); ov.translate(W / 2, 760); ov.rotate(-0.18); ov.scale(sc, sc); ov.globalAlpha = 0.92;
    ov.strokeStyle = "#d01818"; ov.lineWidth = 22; ov.strokeRect(-300, -110, 600, 220);
    ov.restore(); ov.globalAlpha = 1;
    if (k >= 1) { ov.save(); ov.translate(W / 2, 760); ov.rotate(-0.18); textoPixel(ov, "MITO!", 0, -95, 22, 11, "#e01c1c"); ov.restore(); }
  }
  // "2 DIAS DEPOIS"
  if (t > 19.9 && t < 20.85) textoPixel(ov, "2 DIAS DEPOIS...", W / 2, 260, 14, 6, "#fff4c0");
  // POW rosa no fim
  if (t >= 29.32) {
    const k = clamp((t - 29.32) / 0.1); ov.fillStyle = `rgba(255,110,176,${k})`; ov.fillRect(0, 0, W, H);
    const R = rng(55); ov.fillStyle = "#ff3d96"; for (let i = 0; i < 40; i++) { const x = R() * W, y = R() * H, s2 = 30 + R() * 120; ov.fillRect(x, y, s2, s2 * 0.6); }
    if (t > 29.4) textoPixel(ov, "POW!", W / 2, 820, 24, 12, "#ffffff");
  }
  // fade
  const f = Math.max(clamp(1 - t / 0.35), clamp((t - 29.7) / 0.3));
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
}

window.__seek = async (t) => {
  const pl = PL.find((p) => t >= p[0] && t < p[1]) || PL[PL.length - 1];
  const S = pl[2]; const u = t - INICIO[S.cena.uuid];
  reset();
  if (S === E) { quadroEstomago(E, u, cam); }
  pl[3](t, t - pl[0], u);
  if (S === E) E.lanterna.position.copy(cam.position).add(V3(0.3, 0.4, 0));
  r.toneMappingExposure = pl[4] ?? (S === E ? 1.25 : 1.0);
  if (t >= 8.45 && t < 12.3) { pos.fin.uniforms.sat.value = 0.3; pos.fin.uniforms.quente.value = 0.11; pos.fin.uniforms.vin.value = 0.8; }
  pos.render(S.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
