// Prova do estilo REALISTA: 6 planos (1 s cada) com o humano nos 2 cenários.
import * as THREE from "three";
import { carregaAnimacoes, poseClipe, poseSeq } from "../../anim/anima.js";
import { criaHumano, BRACOS } from "./humano.js";
import { criaBanheiro, criaCozinha, carregaTexturas } from "./cenarios.js";
import { criaPos } from "./pos_realista.js";
import { legenda } from "./legenda.js";

const RW = 540, RH = 960;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
const pos = criaPos(r, RW, RH);
await Promise.all([carregaTexturas(), carregaAnimacoes({ so: ["ual", "gsk", "kk_geral", "kk_sim", "kk_mov"] })]);
const cenas = {};
for (const [n, f] of [["banheiro", criaBanheiro], ["cozinha", criaCozinha]]) {
  const c = new THREE.Scene(); const s = f(); c.add(s.grupo); s.luzes(c); c.fog = new THREE.Fog(0x806850, 6, 18);
  const h = await criaHumano({ arquivo: "humano.glb" }); c.add(h.grupo);
  cenas[n] = { c, s, h };
}
const cam = new THREE.PerspectiveCamera(66, RW / RH, 0.03, 60);
const ov = document.getElementById("ov").getContext("2d");
const DBG = window.__DBG || new URLSearchParams(location.search).get("dbg");
const PLANOS = [
  { cena: "banheiro", txt: "olha", f: (u, S, h) => { h.grupo.position.set(-0.15, 0, -0.35); h.grupo.rotation.y = 0.15; h.pose(poseSeq([["parado", 0]], u + 1)); h.rosto({ arregalado: 1, boca: 0.55, sobrancelha_sobe: 1 }); cam.position.set(0.15, 1.45, 1.4); cam.lookAt(-0.1, 1.05, -0.4); } },
  { cena: "banheiro", txt: "barriga", f: (u, S, h) => { h.grupo.position.set(-0.55, 0, -0.75); h.grupo.rotation.y = 0.5; h.pose(poseClipe("barriga_doendo", u + 0.5), { bracos: BRACOS.barriga }); h.rosto({ triste: 0.8, sobrancelha_preocupada: 1, boca: 0.2, olhosFechados: 0.4 }); cam.position.set(0.5, 1.2, 0.9); cam.lookAt(-0.5, 0.95, -0.8); } },
  { cena: "cozinha", txt: "andando", f: (u, S, h) => { h.grupo.position.set(-0.2 + u * 0.4, 0, -0.5); h.grupo.rotation.y = Math.PI / 2; h.pose(poseClipe("walk", u + 0.3)); h.rosto({ t: u }); cam.position.set(0.3, 1.45, 1.6); cam.lookAt(0.05, 1.0, -0.6); } },
  { cena: "cozinha", txt: "sentou", f: (u, S, h) => { const m = S.s.marcas.cadeira; h.grupo.position.set(m[0], 0, m[2]); h.grupo.rotation.y = 0; h.pose(poseClipe("sentado", 0.5)); h.ancoraQuadril([m[0], 0.47, m[2] - 0.08]); h.rosto({ boca: 0.15, arregalado: 0.5 }); cam.position.set(0.2, 1.25, 2.0); cam.lookAt(0.45, 0.8, 0.3); } },
  { cena: "cozinha", txt: "desmaiou", f: (u, S, h) => { h.grupo.position.set(0.0, 0, -0.45); h.grupo.rotation.y = 0.4; h.pose(poseClipe("desmaiar", 5, { segure: true }), { giro: 3, chao: true }); h.rosto({ olhosFechados: 1, boca: 0.4 }); cam.position.set(1.35, 1.5, 0.15); cam.lookAt(-0.05, 0.15, -0.55); } },
  { cena: "banheiro", txt: "SOCORRO", f: (u, S, h) => { h.grupo.position.set(0, 0, 0); h.grupo.rotation.y = 0; h.pose(poseClipe("parado", 0.3)); h.rosto({ arregalado: 1, grito: 0.8, sobrancelha_sobe: 1 }); const y = h.altura - 0.2; cam.position.set(0.08, y - 0.02, 0.62); cam.lookAt(0, y - 0.04, 0); } },
];
PLANOS.push({ cena: "banheiro", txt: "", f: (u, S, h) => { h.grupo.position.set(0, 0, 0); h.grupo.rotation.y = 0; h.pose(poseClipe("parado", 0.3)); h.rosto({ arregalado: u > 0.5 ? 1 : 0, boca: u > 0.5 ? 0.5 : 0 }); const y = h.altura - 0.13; cam.position.set(0.0, y, 0.38); cam.lookAt(0, y - 0.02, 0); } });
if (DBG) PLANOS.unshift({ cena: "cozinha", txt: DBG, f: (u, S, h) => { h.grupo.position.set(0.3, 0, -0.3); h.grupo.rotation.y = Math.PI / 2; h.pose(poseClipe(DBG, u * 4, { segure: true }), { giro: 3, chao: /desma|deit|cair/.test(DBG) }); cam.position.set(0.3, 1.0, 2.2); cam.lookAt(0.3, 0.8, -0.3); } });
window.__seek = async (t) => {
  const i = Math.min(PLANOS.length - 1, Math.floor(t)), u = t - i, P = PLANOS[i], S = cenas[P.cena];
  P.f(u, S, S.h); pos.render(S.c, cam, t);
  ov.clearRect(0, 0, 1080, 1920); legenda(ov, P.txt);
};
document.getElementById("raiz").dataset.duration = PLANOS.length;
window.__pronto = true;
