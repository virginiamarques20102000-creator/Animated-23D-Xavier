// "O Holerite" — 40 s para TikTok, cortado em cima da narração (voz entra em 1.5 s). Sem legenda, sem HUD.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng } from "./motor.js";
import { criaPos } from "./pos.js";
import { criaVestiario, quadroVestiario } from "./h_vestiario.js";
import { criaVazio, quadroVazio } from "./h_vazio.js";
import { criaRua, quadroRua } from "./h_rua.js";
import { holeriteTex } from "./h_comum.js";

const DUR = 40;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true;
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0;
const pos = criaPos(r, W, H, { bloom: 0.5, raio: 0.6, limiar: 0.8 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.02, 500);
const ov = document.getElementById("ov").getContext("2d");

const V = criaVestiario(), Z = criaVazio(), RU = criaRua();
const fillV = new THREE.PointLight(0xffb070, 0, 2.5, 1.2); V.cena.add(fillV);
const texNormal = V.pap.userData.frente.material.map, texDestaque = holeriteTex(0);

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const _h = new THREE.Vector3(), _q = new THREE.Quaternion();
const cabeca = (bon) => { bon.updateMatrixWorld(true); return bon.userData.J.cab.getWorldPosition(_h).clone(); };
const treme = (t, a = 1) => V3(Math.sin(t * 1.7) * 0.004 + Math.sin(t * 4.3) * 0.002, Math.sin(t * 2.1) * 0.003 + Math.sin(t * 5.1) * 0.0015, 0).multiplyScalar(a);
function mira(p, alvo, fov, t, a = 1) { cam.fov = fov; cam.updateProjectionMatrix(); cam.position.copy(p).add(treme(t, a)); cam.lookAt(alvo); }
function close(bon, dist, lado, cima, fov, t, a = 1, olhaY = 0) {
  const h = cabeca(bon); bon.userData.J.cab.getWorldQuaternion(_q);
  const n = V3(0, 0, 1).applyQuaternion(_q).normalize(), up = V3(0, 1, 0).applyQuaternion(_q).normalize();
  const sd = new THREE.Vector3().crossVectors(up, n).normalize();
  const s = bon.scale.x;
  const p = h.clone().addScaledVector(n, dist * s).addScaledVector(sd, lado * s).addScaledVector(up, cima * s);
  mira(p, h.clone().addScaledVector(up, olhaY * s), fov, t, a);
}
// interpola câmera dentro do plano
function voa(s, d, a0, a1, l0, l1, fov, a = 1) { const k = ease(s / d); mira(V3(...a0).lerp(V3(...a1), k), V3(...l0).lerp(V3(...l1), k), fov, s, a); }

const PL = [
  // ---------------- vestiário
  [0, 1.5, V, (t, s) => { quadroVestiario(V, t); voa(s, 1.5, [1.9, 1.5, 2.3], [1.6, 1.4, 1.9], [0, 0.9, -0.3], [0, 0.9, -0.2], 60); }],
  [1.5, 3.5, V, (t, s) => { quadroVestiario(V, t); voa(s, 2, [0.95, 1.4, 0.95], [0.8, 1.35, 0.8], [0, 0.95, 0.25], [0, 0.95, 0.25], 46); }],
  [3.5, 6.8, V, (t, s) => { quadroVestiario(V, t); V.pap.userData.frente.material.map = texDestaque; V.luz.intensity *= 0.3; V.bulboMat.emissiveIntensity *= 0.4;
    const pp = V.pap.position, h = cabeca(V.bon); const k = ease(s / 3.3);
    const de = h.clone().lerp(pp, lerp(0.05, 0.3, k)).add(V3(0.04, 0.05, 0)); mira(de, pp.clone().add(V3(lerp(-0.02, -0.03, k), lerp(0.0, 0.07, k), 0)), lerp(50, 34, k), s, 0.5); }, 0.7],
  [6.8, 9.5, V, (t, s) => { quadroVestiario(V, t); close(V.bon, lerp(0.75, 0.55, ease(s / 2.7)), 0.12, -0.02, 38, s); fillV.position.copy(cam.position).add(V3(0.15, 0.25, 0)); fillV.intensity = 1.4; }],
  // ---------------- vazio
  [9.5, 10.6, Z, (t, s, u) => { quadroVazio(Z, u); voa(s, 1.1, [2.8, 3.6, 4.4], [2.4, 3.1, 3.8], [0.4, 0.4, 0], [0.4, 0.5, 0], 55); }],
  [10.6, 12.6, Z, (t, s, u) => { quadroVazio(Z, u); voa(s, 2, [1.9, 0.75, 1.8], [1.6, 0.7, 1.45], [0.4, 0.85, -0.4], [0.35, 0.9, -0.5], 50, 1 + 2 * seg(s, 1.3, 1.5)); }],
  [12.6, 14.2, Z, (t, s, u) => { quadroVazio(Z, u); close(Z.zeh, lerp(0.7, 0.55, ease(s / 1.6)), -0.2, 0, 40, s); }],
  [14.2, 16.4, Z, (t, s, u) => { quadroVazio(Z, u); voa(s, 2.2, [-0.5, 0.9, 2.1], [-0.2, 0.85, 1.7], [1.3, 0.85, -0.5], [1.3, 0.8, -0.5], 52, 1 + 2 * seg(s, 0.9, 1.1)); }],
  [16.4, 18.2, Z, (t, s, u) => { quadroVazio(Z, u); voa(s, 1.8, [1.9, 1.3, -1.5], [1.6, 1.1, -1.2], [0.6, 0.8, 1.0], [0.7, 0.75, 0.9], 56); }],
  [18.2, 19.3, Z, (t, s, u) => { quadroVazio(Z, u); voa(s, 1.1, [1.25, 0.6, -0.55], [1.15, 0.55, -0.4], [0.72, 0.65, 0.85], [0.72, 0.6, 0.85], 46, 1.5); }],
  [19.3, 20.3, Z, (t, s, u) => { quadroVazio(Z, u); close(Z.zeh, 0.55, 0.15, -0.02, 40, s); }],
  [20.3, 21.8, Z, (t, s, u) => { quadroVazio(Z, u); voa(s, 1.5, [0.9, 0.45, 3.4], [0.8, 0.45, 3.0], [-0.2, 1.7, -1.5], [-0.3, 2.2, -1.5], 64); }],
  [21.8, 23.4, Z, (t, s, u) => { quadroVazio(Z, u); const h = cabeca(Z.sombra); voa(s, 1.6, [0.5, 0.9, 1.1], [0.45, 0.8, 0.9], [h.x, h.y - 0.3, h.z], [h.x, h.y, h.z], 55); }],
  [23.4, 25.5, Z, (t, s, u) => { quadroVazio(Z, u); voa(s, 2.1, [3.6, 2.2, 3.0], [3.2, 2.0, 2.6], [-0.1, 1.5, -0.8], [-0.1, 1.3, -0.6], 60, 1 + 2 * seg(s, 0.5, 0.8)); }],
  [25.5, 26.6, Z, (t, s, u) => { quadroVazio(Z, u); voa(s, 1.1, [-1.2, 1.0, 2.6], [-1.0, 1.0, 2.3], [0.6, 1.1, -1.4], [0.6, 1.1, -1.2], 58); }],
  [26.6, 28.0, Z, (t, s, u) => { quadroVazio(Z, u); voa(s, 1.4, [1.5, 0.5, 1.7], [1.3, 0.45, 1.35], [0.75, 0.55, -0.2], [0.75, 0.5, -0.3], 50, 1 + 3 * seg(s, 0.5, 0.8)); }],
  // ---------------- rua na chuva
  [28.0, 29.9, RU, (t, s, u) => { quadroRua(RU, u); voa(s, 1.9, [1.0, 0.9, -1.3], [0.8, 0.85, -0.6], [0.35, 0.75, 1.5], [0.35, 0.7, 1.5], 55); }],
  [29.9, 31.6, RU, (t, s, u) => { quadroRua(RU, u); const c = RU.moedas.position.clone(); voa(s, 1.7, [c.x + 0.08, c.y + 0.22, c.z - 0.14], [c.x + 0.05, c.y + 0.15, c.z - 0.09], [c.x, c.y, c.z], [c.x, c.y, c.z], 40, 0.4); }],
  [31.6, 32.8, RU, (t, s, u) => { quadroRua(RU, u, seg(s, 0.2, 0.6)); close(RU.bon, lerp(0.7, 0.55, ease(s / 1.2)), 0.12, 0, 40, s); }],
  [32.8, 35.0, RU, (t, s, u) => { quadroRua(RU, u, 1); voa(s, 2.2, [0.75, 1.0, 2.2], [0.65, 1.0, 1.9], [-0.6, 1.5, -3.2], [-0.6, 1.7, -3.2], 46); }],
  [35.0, 37.6, RU, (t, s, u) => { quadroRua(RU, u, 1); close(RU.sombra, lerp(1.1, 0.6, ease(s / 2.6)), 0, 0, 38, s, 0.6); }],
  [37.6, 40, RU, (t, s, u) => { quadroRua(RU, u, 1); const p = RU.pap.position; voa(s, 2.4, [p.x + 0.18, 0.62, p.z - 0.3], [p.x + 0.1, 0.42, p.z - 0.2], [p.x, 0, p.z], [p.x, 0, p.z], 46, 0.4); }],
];
const INICIO = { [V.cena.uuid]: 0, [Z.cena.uuid]: 9.5, [RU.cena.uuid]: 28.0 };

const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 16; } g.putImageData(img, 0, 0); return c; });

window.__seek = async (t) => {
  const pl = PL.find((p) => t >= p[0] && t < p[1]) || PL[PL.length - 1];
  const S = pl[2]; const u = t - INICIO[S.cena.uuid];
  V.pap.userData.frente.material.map = texNormal; fillV.intensity = 0;
  pl[3](t, t - pl[0], u);
  r.toneMappingExposure = pl[4] ?? (S === V ? 1.35 : S === Z ? 1.15 : 1.6);
  // relâmpago na rua quando ele vê a sombra
  if (S === RU) { const f = Math.max(0, 1 - Math.abs(t - 33.05) / 0.08) + Math.max(0, 1 - Math.abs(t - 33.3) / 0.06) * 0.6; RU.raio.intensity = f * 6; }
  pos.render(S.cena, cam);
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  const f = Math.max(clamp(1 - t / 0.4), clamp((t - 39.3) / 0.6));
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
