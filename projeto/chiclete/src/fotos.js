// Fotos do canal "Ciência Emo": Dr. Kevin (jaleco branco, rosto e cabelo emo) no consultório branco.
//   cena_fotos/index.html#perfil (1080x1080)  ou  #capa (1920x1080)
import * as THREE from "three";
import { mat, tex, noise, textoPixel } from "../../ps1b/src/motor.js";
import { criaPos } from "./pos_dream.js";
import { pose, aplica, olhos, boca, fecharMao, parado } from "../../ps1b/src/boneco.js";
import { criaEmo } from "./emo.js";

const modo = location.hash.slice(1) || "perfil";
const [W, H] = modo === "capa" ? [1920, 1080] : [1080, 1080];
const cv = document.getElementById("gl"), ovc = document.getElementById("ov");
for (const c of [cv, ovc]) { c.width = W; c.height = H; c.style.width = W + "px"; c.style.height = H + "px"; }
document.getElementById("raiz").style.cssText = `position:relative;width:${W}px;height:${H}px`;
const r = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, W, H, { bloom: 0.12, raio: 0.4, limiar: 0.9 });
const u = pos.fin.uniforms; u.sat.value = 1.1; u.ca.value = 2.0; u.barril.value = 0.04; u.vin.value = 0.3; u.sharp.value = 0.5;
const cam = new THREE.PerspectiveCamera(30, W / H, 0.02, 100);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

// ---- consultório branco ----
const cena = new THREE.Scene(); cena.background = new THREE.Color(0xeceef2);
cena.add(new THREE.HemisphereLight(0xffffff, 0xb8bcc8, 1.6));
const sol = new THREE.DirectionalLight(0xffffff, 1.6); sol.position.set(2, 4, 3); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); cena.add(sol);
const rosto = new THREE.PointLight(0xf4f0ff, 0.5, 4, 1.5); cena.add(rosto);
const parede = mat(tex(32, 32, (g) => noise(g, 32, 32, [238, 240, 244], 4, 701, 2)), 0xffffff);
const piso = mat(tex(64, 64, (g) => { noise(g, 64, 64, [214, 218, 226], 6, 702, 2); g.fillStyle = "rgba(120,125,140,0.35)"; for (let i = 0; i < 64; i += 16) { g.fillRect(i, 0, 1, 64); g.fillRect(0, i, 64, 1); } }), 0xffffff);
piso.map.wrapS = piso.map.wrapT = THREE.RepeatWrapping; piso.map.repeat.set(6, 6);
const chao = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), piso); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
const fundo = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), parede); fundo.position.set(0, 2.5, -2.2); fundo.receiveShadow = true; cena.add(fundo);
const lado = new THREE.Mesh(new THREE.PlaneGeometry(8, 5), parede); lado.position.set(-3, 2.5, 0); lado.rotation.y = Math.PI / 2; cena.add(lado);
const rodape = new THREE.Mesh(new THREE.BoxGeometry(12, 0.1, 0.03), mat(null, 0xc8ccd6)); rodape.position.set(0, 0.05, -2.18); cena.add(rodape);
// quadro na parede: diploma (moldura preta)
const diploma = [];
function quadro(w, h, desenho, x, y, z, lista) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w + 0.06, h + 0.06, 0.03), mat(null, 0x16141a)); m.position.set(x, y, z); cena.add(m);
  const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat(tex(128, Math.round(128 * h / w), desenho), 0xffffff)); p.position.set(x, y, z + 0.017); cena.add(p); if (lista) lista.push(m, p);
}
quadro(0.55, 0.42, (g) => { g.fillStyle = "#f6f2e6"; g.fillRect(0, 0, 128, 98); g.strokeStyle = "#7a20c0"; g.lineWidth = 3; g.strokeRect(6, 6, 116, 86);
  g.fillStyle = "#1a1420"; g.font = "bold 11px monospace"; g.textAlign = "center"; g.fillText("DIPLOMA", 64, 30); g.font = "9px monospace"; g.fillText("Dr. Kevin", 64, 50); g.fillText("Ciência Emo", 64, 64);
  g.fillStyle = "#c01830"; g.beginPath(); g.arc(98, 80, 7, 0, 7); g.fill(); }, -0.5, 1.95, -2.18, diploma);
// pôster emo: coração partido rosa no preto
quadro(0.5, 0.7, (g) => { g.fillStyle = "#121016"; g.fillRect(0, 0, 128, 179); g.fillStyle = "#ff3d8e";
  g.beginPath(); g.moveTo(64, 120); g.bezierCurveTo(10, 80, 20, 40, 64, 62); g.bezierCurveTo(108, 40, 118, 80, 64, 120); g.fill();
  g.strokeStyle = "#121016"; g.lineWidth = 4; g.beginPath(); g.moveTo(64, 60); g.lineTo(56, 78); g.lineTo(70, 92); g.lineTo(60, 120); g.stroke();
  g.fillStyle = "#e8e4ee"; g.font = "bold 14px monospace"; g.textAlign = "center"; g.fillText("XOXO", 64, 160); }, 0.95, 1.85, -2.18);
// prateleira com caveira e livros
const prat = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.03, 0.2), mat(null, 0x1a181e)); prat.position.set(1.0, 1.25, -2.08); cena.add(prat);
const cav = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), mat(null, 0xf0ece4)); cav.position.set(0.8, 1.34, -2.05); cena.add(cav);
for (const sx of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.018, 5, 4), mat(null, 0x101010)); o.position.set(0.8 + sx * 0.025, 1.35, -1.99); cena.add(o); }
[[0x7a20c0, 1.05], [0x101014, 1.1], [0xc01830, 1.15], [0x101014, 1.2]].forEach(([c, x]) => { const l = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.2, 0.15), mat(null, c)); l.position.set(x, 1.37, -2.08); cena.add(l); });

// ---- Dr. Kevin ----
const K = criaEmo({ jaleco: true }); cena.add(K);
K.traverse((o) => { if (o.isMesh) o.castShadow = true; });
const ov = ovc.getContext("2d");

window.__seek = async () => {
  K.position.set(0.6, 0, 0); diploma.forEach((m) => (m.visible = modo !== "capa")); K.rotation.set(0, modo === "capa" ? -0.25 : -0.15, 0);
  aplica(K, pose({ ...parado(1), cx: 0.1, px: -0.18, pz: 0.16, bdX: -0.35, bdZ: -0.12, cdX: -1.3, beX: -0.1, beZ: 0.12, ceX: -0.2 }));
  fecharMao(K, 0.5); olhos(K, "meio"); boca(K, "fechada");
  K.updateMatrixWorld(true); const h = K.userData.J.cab.getWorldPosition(V3(0, 0, 0));
  if (modo === "perfil") { cam.fov = 30; cam.position.set(h.x - 0.1, h.y - 0.02, h.z + 1.6); cam.lookAt(h.x + 0.04, h.y - 0.05, h.z); }
  else { cam.fov = 34; cam.position.set(h.x - 0.85, h.y - 0.15, h.z + 2.1); cam.lookAt(h.x - 0.85, h.y - 0.08, h.z - 1); }
  cam.aspect = W / H; cam.updateProjectionMatrix();
  rosto.position.copy(cam.position).add(V3(0.3, 0.3, 0));
  r.toneMappingExposure = 0.95;
  pos.render(cena, cam);
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  if (modo === "capa") {
    textoPixel(ov, "CIÊNCIA", 600, 210, 24, 9, "#2a1240");
    textoPixel(ov, "EMO", 600, 470, 30, 12, "#e0307a");
    textoPixel(ov, "mitos da ciência explicados", 600, 860, 12, 4.2, "#2a1240");
    textoPixel(ov, "por um doutor que não dorme", 600, 930, 12, 4.2, "#2a1240");
  }
};
window.__pronto = true;
document.getElementById("raiz").dataset.duration = 1;
