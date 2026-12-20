// "Você já peidou na ceia?" — Ciência Emo de NATAL. O DOUTOR emo de jaleco é o MESMO de sempre (criaEmo), na sala
// emo + medicina (agora com uma arvorezinha preta de Natal). Protagonista nova: TIA NEIDE. Cenário novo: sala de
// jantar de Natal dreamcore anos 90 (ceia.js) + intestino psicodélico com as bactérias dançando.
// Bonecos com animações prontas (anima.js); dança nas partes cantadas; corpo inteiro na tela.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng, padraoLiso, tex, mat, esfera, cyl } from "../../ps1b/src/motor.js";
import { olhos, boca, fecharMao, segura } from "../../ps1b/src/boneco.js";
import { criaPos } from "./pos.js";
import { criaEstomago, quadroEstomago } from "../../chiclete/src/estomago.js";
import { criaSalaEmo, quadroSalaEmo } from "./sonho.js";
import { criaSalaCeia, quadroCeia, criaNeide, criaParente, criaArvore, criaOvo, criaCocoE } from "./ceia.js";
import { criaEmo } from "../../chiclete/src/emo.js";
import { criaBacterias } from "./props.js";
import { carregaAnimacoes, poseSeq, aplicaPose } from "./anima.js";
import { ENV, T } from "../cena/dados.js";
import { expressao } from "./rostofoto.js";
import FALAS from "../falas.json";
// texto limpo (fonte sem serifa grossa com contorno, estilo TikTok da referência) no lugar da fonte de pixel
function textoPixel(g, str, x, y, px, esc, cor = "#fff") {
  const sz = Math.round(px * esc * 0.62); g.save(); g.font = `bold ${sz}px "Liberation Sans", Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "top";
  if (cor === "#000") { g.fillStyle = "rgba(0,0,0,0.5)"; g.fillText(str, x, y); }
  else if (cor === "#111") { g.fillStyle = cor; g.fillText(str, x, y); }
  else { g.lineJoin = "round"; g.lineWidth = Math.max(4, sz * 0.16); g.strokeStyle = "#0c0c0c"; g.strokeText(str, x, y); g.fillStyle = cor; g.fillText(str, x, y); }
  g.restore();
}

padraoLiso(true);
const DUR = T.fim, RW = W / 2, RH = H / 2;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, RW, RH, { bloom: 0.4, raio: 0.5, limiar: 0.78 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.02, 700);
const ov = document.getElementById("ov").getContext("2d");
// lousa do doutor: 99% sem cheiro / 1% enxofre
const lousa = tex(128, 88, (g) => { g.fillStyle = "#1a2a22"; g.fillRect(0, 0, 128, 88); g.fillStyle = "#f0f0e0"; g.font = "bold 11px monospace"; g.textAlign = "center";
  g.fillText("O PEIDO", 64, 14); g.fillStyle = "#a0ff80"; g.fillRect(14, 22, 84, 14); g.fillStyle = "#ffd040"; g.fillRect(98, 22, 16, 14);
  g.fillStyle = "#f0f0e0"; g.font = "9px monospace"; g.fillText("99% SEM CHEIRO", 56, 52); g.fillStyle = "#ffd040"; g.fillText("1% ENXOFRE = FEDÔ", 64, 68); g.fillStyle = "#ff80c0"; g.fillText("(ovo podre)", 64, 82); });
lousa.magFilter = THREE.NearestFilter;
const S = criaSalaCeia(), E = criaEstomago({ dream: true });
const D = criaSalaEmo({ quadro: lousa, natal: true }), DR = D.dr;
const NE = criaNeide(); S.cena.add(NE);
const P1 = criaParente(71, [150, 30, 40]), P2 = criaParente(83, [40, 60, 150]); S.cena.add(P1); S.cena.add(P2);
const AR = criaArvore(); AR.position.set(2.1, 0, -1.5); AR.rotation.y = -0.55; S.cena.add(AR);
const OVO = criaOvo(); OVO.visible = false; S.cena.add(OVO);
// arvorezinha PRETA de Natal na sala do doutor (com bolas rosa)
{ const a = new THREE.Group(); a.position.set(-2.1, 0, -1.6); D.cena.add(a); [[0.32, 0.5, 0.45], [0.24, 0.42, 0.78], [0.15, 0.34, 1.04]].forEach(([rr, h, y]) => { const c = new THREE.Mesh(new THREE.ConeGeometry(rr, h, 8), mat(null, 0x121016)); c.position.y = y; a.add(c); });
  for (let i = 0; i < 8; i++) esfera(0.035, 6, 4, new THREE.MeshBasicMaterial({ color: i % 2 ? 0xff4aa8 : 0xb070ff }), Math.cos(i * 2.4) * (0.3 - i * 0.025), 0.4 + i * 0.09, Math.sin(i * 2.4) * (0.3 - i * 0.025) + 0.05, a); }
// pílula encolhedora (vermelha e branca) e o DOUTOR EM MINIATURA em cima do cocô, dentro do intestino
const pilula = new THREE.Group(); { const a = new THREE.Mesh(new THREE.CapsuleGeometry(0.018, 0.03, 3, 8), mat(null, 0xe02030, { emissive: 0x300000 })); a.rotation.z = Math.PI / 2; a.position.x = -0.012; pilula.add(a);
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.018, 0.03, 3, 8), mat(null, 0xf4f4f0)); b.rotation.z = Math.PI / 2; b.position.x = 0.012; pilula.add(b); } D.cena.add(pilula);
const passa = esfera(0.07, 10, 8, mat(null, 0x4a1438, { emissive: 0x100410 }), 0, -10, 0, D.cena, [1, 0.8, 1]);
const luzRosto = S.rostoL;
await carregaAnimacoes();

const bacs = criaBacterias(E.cena, 18);
const COCO = criaCocoE(); E.cena.add(COCO);
const MINI = criaEmo({ jaleco: true }); MINI.traverse((o) => { if (o.isMesh) o.castShadow = true; }); E.cena.add(MINI);
// o cocô segue o caminho do intestino; o doutorzinho vai em pé em cima dele, SAMBANDO
function cocoMini(t, esc = 1, dancando = true, t0 = 0) {
  const g = E.chiclete.position; COCO.visible = true; COCO.position.copy(g); COCO.scale.setScalar(esc);
  COCO.rotation.set(0, Math.sin(t * 0.7) * 0.35, Math.sin(t * 1.3) * 0.07);
  COCO.userData.pupilas.forEach((p, i) => p.position.set(Math.sin(t * 2 + i) * 0.015, 0.01, 0.045));
  MINI.visible = true; MINI.scale.setScalar(0.19); MINI.position.copy(g).add(V3(0, 0.47 * esc, 0)); MINI.rotation.set(0, COCO.rotation.y * 0.5, 0);
  if (dancando) anima(MINI, [["SambaDance", t0, { desde: 9 }]], t); else anima(MINI, [["No", t0]], t);
  olhos(MINI, dancando ? (env(t) > 0.5 ? "fechado" : "meio") : "arregalado"); boca3(MINI, t, 1.3); fecharMao(MINI, 0.35);
}
const alvoE = (alt = 0.38) => E.chiclete.position.clone().add(V3(0, alt, 0));
E.chiclete.material = E.chiclete.material.clone(); E.chiclete.material.color.setHex(0x6a2a18); E.chiclete.material.emissive.setHex(0x1a0804); E.chiclete.scale.set(1.3, 0.8, 0.9);
const fumTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"); const R = rng(77);
  for (let i = 0; i < 16; i++) { const x = 32 + (R() - 0.5) * 24, y = 32 + (R() - 0.5) * 24, rr = 9 + R() * 14; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(255,255,255,0.45)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const fazPum = (cena, n = 40) => Array.from({ length: n }, () => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: fumTex, color: 0xc4c25a, transparent: true, opacity: 0.6, depthWrite: false })); m.visible = false; cena.add(m); return m; });
// moléculas de H2S (enxofre amarelo + 2 hidrogênios brancos), como as bolinhas da referência
const molM = [mat(null, 0xf0d020, { emissive: 0x403000 }), mat(null, 0xf4f4f4)];
const fazMol = (cena, n) => Array.from({ length: n }, () => { const g = new THREE.Group(); esfera(0.05, 12, 9, molM[0], 0, 0, 0, g);
  for (const s of [-1, 1]) { esfera(0.03, 10, 8, molM[1], s * 0.055, -0.04, 0, g); const b = cyl(0.008, 0.008, 0.05, 5, molM[1], s * 0.03, -0.02, 0, g); b.rotation.z = s * 0.9; }
  g.visible = false; cena.add(g); return g; });
const MOL = { [S.cena.uuid]: fazMol(S.cena, 10), [D.cena.uuid]: fazMol(D.cena, 10) };
function moleculas(cena, centro, t, raio = 0.6, n = 8) { MOL[cena.uuid].forEach((m, i) => { m.visible = i < n; const a = t * (0.5 + i * 0.07) + i * 2.1;
  m.position.set(centro.x + Math.cos(a) * raio * (0.6 + (i % 3) * 0.25), centro.y + Math.sin(t * 0.9 + i) * 0.25 + (i % 4 - 1.5) * 0.15, centro.z + Math.sin(a) * raio * 0.5); m.rotation.set(t + i, t * 0.7 + i, 0); }); }
const FOG0 = { c: S.cena.fog.color.clone(), n: S.cena.fog.near, f: S.cena.fog.far };
function fedor(k) { S.cena.fog.color.copy(FOG0.c).lerp(new THREE.Color(0x77723a), k); S.cena.fog.near = lerp(FOG0.n, 1.2, k); S.cena.fog.far = lerp(FOG0.f, 9, k); }
const PUM = { [S.cena.uuid]: fazPum(S.cena, 70), [E.cena.uuid]: fazPum(E.cena) };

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
// doutor CENTRALIZADO, de frente e de CORPO INTEIRO (dist 2,2–3,6 m)
function apresenta(t, s, d0, d1, lado = 0.1, fov = 40, rolo = 0, desce = 0.3) {
  DR.position.set(0, 0, 0); DR.rotation.set(0, 0, 0); rostoDr(t, D.modo);
  DR.updateMatrixWorld(true); const h = DR.userData.J.cab.getWorldPosition(V3(0, 0, 0)); const d = lerp(d0, d1, ease(clamp(s / 2.5)));
  mira(V3(h.x + lado, h.y - 0.05, h.z + d), V3(h.x, h.y - desce, h.z), fov, s, 1.2, rolo + Math.sin(t * 0.7) * 0.05);
}
const danca = (t, t0, desde = 3) => { D.modo = "canta"; anima(DR, [["SambaDance", t0, { desde }]], t); };

// ---------- tia Neide, parentes, árvore ----------
const NPOS = V3(0.3, 0, -1.1);
let EXN = "neutra";
function neide(t, x, z, rot, seq, extra = {}) { NE.visible = true; NE.position.set(x, 0, z); NE.rotation.set(0, rot, 0); expressao(NE, EXN);
  // micro-expressões: cabeça que balança, inclina e acena junto com as sílabas da narração
  const micro = [Math.sin(t * 1.7) * 0.05 + bate(t) * 0.35, Math.sin(t * 0.9) * 0.14, Math.sin(t * 1.3) * 0.09];
  const c = extra.cabeca ? extra.cabeca.map((v, i) => v + micro[i] * 0.5) : micro;
  anima(NE, seq, t, { ...extra, cabeca: c }); fecharMao(NE, 0.4); }
const nOlhos = (t, tipo) => olhos(NE, pisca(t, 0.8) && tipo !== "fechado" ? "fechado" : tipo);
const sentada = (t, t0 = -5) => [["Sitting", t0, { segure: true }]];
function parentes(t, acordado = 0, seq = null, ex = null) {
  ex = ex ?? (acordado > 0.5 ? "choque" : "sono");
  [[P1, -0.9], [P2, 0.95]].forEach(([p, x], i) => { p.visible = true; p.position.set(x, 0, -1.1); p.rotation.set(0, 0, 0);
    if (seq) anima(p, seq.map(([c, t0, o]) => [c, t0, { ...o, desde: (o?.desde ?? 0) + i * 2.3 }]), t);
    else anima(p, sentada(t), t, { cabeca: [0.9 - acordado * 0.9, Math.sin(t * 0.5 + i) * 0.1, 0], dy: 0.02 });
    expressao(p, ex); olhos(p, ex === "sono" ? "fechado" : pisca(t, i * 1.3) ? "fechado" : "aberto");
    boca(p, ex === "risada" ? (Math.floor(t * 5 + i) % 2 ? "aberta" : "grito") : ex === "nojo" ? "fechada" : ex === "choque" ? "o" : "meia"); });
}
function arvore(t, fala = 0, olho = "aberto", cai = 0, liga = 1) {
  AR.visible = true; AR.userData.fala(fala); AR.userData.olhos(olho === "aberto" && pisca(t, 0.4) ? "fechado" : olho, t); AR.userData.piscaLuz(t, liga);
  AR.userData.corpo.rotation.set(0, 0, 0); AR.rotation.set(0, -0.55, 0); AR.position.set(2.1, 0, -1.5);
  if (cai > 0) { const k = ease(clamp(cai)); AR.rotation.set(0, -0.55, -1.45 * k); AR.position.x = 2.1 + 0.15 * k; }
  else AR.userData.corpo.rotation.z = Math.sin(t * 2.2) * 0.02;
}
// ---------- pum ----------
function nuvemPum(cena, o, idade, forca = 1, n = 12, dir = V3(0, 0.3, -1), semente = 0) {
  if (idade < 0 || idade > 3) return; const lista = PUM[cena.uuid]; if (!lista) return;
  const R = rng(Math.floor(o.x * 100 + o.z * 37) + n + semente); let u = lista.used || 0;
  for (let i = 0; i < n && u < lista.length; i++, u++) {
    const m = lista[u]; const k = clamp(idade / (0.6 + R() * 0.6));
    const dx = V3((R() - 0.5) * 1.4, R() * 0.9 + 0.2, (R() - 0.5) * 1.4).add(dir.clone().multiplyScalar(0.8)).multiplyScalar(forca * ease(k) * 0.9);
    m.visible = true; m.position.copy(o).add(dx); m.position.y += idade * 0.25;
    m.scale.setScalar((0.08 + R() * 0.12) * forca * (0.4 + ease(k) * 1.4) * 2.6); m.material.rotation = i + idade * 0.4;
    m.material.opacity = 0.5 * (1 - clamp((idade - 1.4) / 1.6)) * clamp(idade * 6);
  }
  lista.used = u;
}
const bunda = (bon) => { bon.updateMatrixWorld(true); const p = bon.userData.J.quadril.getWorldPosition(V3(0, 0, 0)); return p.addScaledVector(frente(bon), -0.2); };

const reset = () => {
  for (const k in PUM) { PUM[k].forEach((m) => (m.visible = false)); PUM[k].used = 0; }
  NE.visible = false; P1.visible = false; P2.visible = false; OVO.visible = false; passa.position.y = -10;
  bacs.forEach((b) => (b.position.y = -10)); E.chiclete.visible = false; COCO.visible = false; MINI.visible = false; DR.scale.setScalar(1); pilula.position.y = -10; D.modo = "fala"; S.verde.intensity = 0; S.lustre.intensity = 2.2;
  S.hora.rotation.z = -2.2; S.minuto.rotation.z = -1.0; arvore(0);
  pos.bloom.strength = 0.38; fedor(0); EXN = "neutra"; for (const k in MOL) MOL[k].forEach((m) => (m.visible = false));
  const u = pos.fin.uniforms; u.tom.value = 0.5; u.desbota.value = 0.35; u.sat.value = 0.84; u.quente.value = 0.03; u.vin.value = 0.55; u.sharp.value = 0.12; u.ca.value = 1.2; u.barril.value = 0.04; u.onda.value = 0; u.whip.value = 0; u.glitch.value = 0; u.flash.value = 0; u.psico.value = 0; u.vhs.value = 0; u.niveis.value = 255;
};
const meme = (forte = 1) => { const u = pos.fin.uniforms; u.sat.value = 1.15; u.sharp.value = 0.4; u.ca.value = 5 * forte; u.barril.value = 0.1; u.psico.value = 0.15 * forte; };
const sonho = (k = 1) => { const u = pos.fin.uniforms; u.onda.value = 0.12 * k; };

const em = (k, f) => T[k][0] + (T[k][1] - T[k][0]) * f;
const S1B = em("s1", 0.42), S1C = em("s1", 0.72);
const N1A = em("n1", 0.22), N1B = em("n1", 0.55);           // "Não? Mentira!" | "Todo mundo peida." | "Em média, quinze por dia."
const N2A = em("n2", 0.3), N2B = em("n2", 0.76);            // "Essa é a tia Neide." | "feijão, farofa, arroz com passas" | "três pratos de pavê"
const N3A = T.plimE + 0.15, N3B = em("n3", 0.74);            // açúcar que não digere | desce até o intestino grosso | quem tá esperando?
const S2B = em("s2", 0.55);
const N4A = em("n4", 0.5);
const N5A = em("n5", 0.42);
const N6A = em("n6", 0.45);
const N7A = em("n7", 0.5);
const S3B = em("s3", 0.45), S4B = em("s4", 0.42);
const N8A = em("n8", 0.42), N8B = em("n8", 0.68);
const COMIDAS = [["feijao", "FEIJÃO", "#c08050"], ["farofa", "FAROFA", "#ffe090"], ["arroz", "ARROZ C/ PASSAS", "#ffffff"]];

const PL = [
  // ===== GANCHO: a ceia dreamcore, a tia Neide sentada... PRRRT! =====
  [0, T.s1[0], S, (t, s) => { EXN = t < T.pum0 ? "alivio" : t < T.pum0 + 0.32 ? "choque" : "culpada"; neide(t, NPOS.x, NPOS.z, 0, sentada(t), { cabeca: [0.1, 0, 0] }); nOlhos(t, "aberto"); boca(NE, EXN === "choque" ? "o" : "fechada"); parentes(t); fedor(clamp((t - T.pum0) * 1.2) * 0.45);
    nuvemPum(S.cena, bunda(NE).add(V3(0, 0.1, 0)), t - T.pum0, 0.6, 14, V3(0, 0.6, 0.6)); S.verde.intensity = t > T.pum0 ? 0.25 : 0;
    if (t < T.pum0) mira(V3(0.9, 1.55, 1.9), V3(0.3, 1.05, -0.9), 50, s, 0.5);
    else { const h = cabeca(NE); const k = ease(clamp((t - T.pum0) / 0.14)); mira(h.clone().add(V3(lerp(0.6, 0.08, k), lerp(0.4, 0.02, k), lerp(2.6, 0.75, k))), h.clone().add(V3(0, lerp(-0.4, -0.06, k), 0)), 50, s, 4 * Math.exp(-(t - T.pum0) * 5)); meme(0.4); }
    sonho(0.4); }],
  // o doutor DANÇA e canta em coral: "Você já peidou... na ceiaaa?"
  [T.s1[0], S1B, D, (t, s) => { danca(t, T.s1[0], 3); apresenta(t, s, 3.6, 3.3, 0.15, 40, 0, 0.02); sonho(0.4); }],
  // a tia Neide de CARETA, culpada, com a nuvem verde subindo e os parentes acordando
  [S1B, S1C, S, (t, s) => { EXN = "culpada"; neide(t, NPOS.x, NPOS.z, 0, sentada(t), { cabeca: [0.05, Math.sin(t * 9) * 0.15, 0] }); nOlhos(t, "aberto"); boca(NE, "fechada"); parentes(t, 1, null, "nojo"); fedor(0.55);
    nuvemPum(S.cena, bunda(NE).add(V3(0, 0.1, 0)), 0.9 + s * 0.6, 0.9, 20, V3(0, 0.8, 0.4)); S.verde.intensity = 0.3;
    deFrente(NE, lerp(1.1, 1.3, s), 0.15, 0.0, 44, s, 1.4, -0.12, Math.sin(t * 2) * 0.08); sonho(0.6); }],
  [S1C, T.n1[0], D, (t, s) => { danca(t, T.s1[0], 3); apresenta(t, s, 2.8, 2.5, -0.05, 40, -0.1, 0.0); pos.fin.uniforms.psico.value = 0.4; pos.bloom.strength = 0.6; }],
  // "Não? Mentira!"
  [T.n1[0], N1A, D, (t, s) => { anima(DR, [["No", T.n1[0] - 0.3]], t); apresenta(t, s, 2.4, 2.2, 0.1, 38, 0, 0.35); }],
  // "Todo mundo peida." — a família dormindo na mesa soltando nuvenzinhas
  [N1A, N1B, S, (t, s) => { EXN = "alivio"; neide(t, NPOS.x, NPOS.z, 0, sentada(t)); nOlhos(t, "meio"); boca(NE, "fechada"); parentes(t);
    [P1, P2, NE].forEach((p, i) => nuvemPum(S.cena, bunda(p).add(V3(0, 0.1, 0)), ((s + i * 0.35) % 1.05), 0.35, 4, V3(0, 0.6, 0.5), i));
    voa(s, N1B - N1A, [-1.6, 1.6, 2.4], [1.4, 1.5, 2.3], [0, 0.9, -0.8], [0.2, 0.9, -0.8], 46, 0.6); sonho(0.3); }],
  // "Em média, quinze vezes por dia." — a tia de corpo inteiro, contador ×15
  [N1B, T.boom, S, (t, s) => { EXN = "risada"; neide(t, NPOS.x, NPOS.z, 0, sentada(t), { cabeca: [0.1 + Math.abs(Math.sin(t * 11)) * 0.12, 0, 0] }); nOlhos(t, "aberto"); boca(NE, Math.floor(t * 7) % 2 ? "aberta" : "grito"); parentes(t);
    const k = Math.min(15, Math.floor(s / (T.boom - N1B - 0.2) * 15)); for (let i = 0; i < Math.min(k, 6); i++) nuvemPum(S.cena, bunda(NE).add(V3(0, 0.1, 0)), (s * 1.3 + i * 0.25) % 1.2, 0.25, 2, V3(0, 0.6, 0.4), i);
    deFrente(NE, 2.9, 0.2, 0.35, 44, s, 0.8, -0.3); }],
  // ZOOM DE MEME na árvore de Natal: "É o quê?!"
  [T.boom, T.n2[0], S, (t, s) => { arvore(t, env(t) * 1.2, "arregalado"); const h = AR.localToWorld(V3(0, 1.4, 0.5));
    mira(h.clone().add(V3(-0.3, 0.05, lerp(2.6, 1.4, ease(clamp(s / 0.12))))), h, 44, s, 6 * (1 - seg(s, 0.25, 0.9))); meme(); pos.fin.uniforms.onda.value = 0.8; }, 1.1],
  // ===== "Essa é a tia Neide." — ela levanta e dá TCHAU =====
  [T.n2[0], N2A, S, (t, s) => { EXN = "careta"; neide(t, NPOS.x, -1.25, 0, [["Wave", T.n2[0] - 0.2]]); nOlhos(t, "aberto"); boca(NE, "fechada"); parentes(t);
    deFrente(NE, lerp(3.3, 2.9, ease(s / 1.5)), 0.15, 0.1, 44, s, 1, -0.35); sonho(0.3); }],
  // "Na ceia, ela comeu feijão, farofa, arroz com passas..." — câmera passeia pela mesa
  [N2A, N2B, S, (t, s) => { EXN = "alivio"; neide(t, NPOS.x, NPOS.z, 0, sentada(t)); nOlhos(t, "meio"); boca(NE, Math.floor(t * 5) % 2 ? "aberta" : "fechada"); parentes(t);
    const k = clamp(s / (N2B - N2A)); const x = lerp(-1.25, 0.85, k); mira(V3(x + 0.15, 1.3, 0.55), V3(x, 0.86, -0.35), 44, s, 0.5); sonho(0.3); }],
  // "...e três pratos de pavê." — comendo sem parar
  [N2B, T.n3[0], S, (t, s) => { EXN = "risada"; neide(t, NPOS.x, NPOS.z, 0, sentada(t)); const Jn = NE.userData.J; Jn.ombrod.rotation.set(-1.3 + Math.max(0, Math.sin(t * 9)) * 0.4, 0, -0.3); Jn.cotd.rotation.set(-1.9, 0, 0);
    boca(NE, Math.floor(t * 6) % 2 ? "aberta" : "meia"); nOlhos(t, "aberto"); parentes(t); deFrente(NE, 2.3, -0.2, 0.3, 44, s, 1.2, -0.25); }],
  // ===== "O feijão tem um açúcar que o seu corpo não consegue digerir." =====
  [T.n3[0], N3A, D, (t, s) => { doutorFala(t, T.n3[0]); const J = DR.userData.J;
    if (t > T.glup - 0.6) { const k = ease(clamp((t - (T.glup - 0.6)) / 0.35)); J.ombrod.rotation.set(-1.3 * k, 0, -0.3 * k); J.cotd.rotation.set(-1.9 * k, 0, 0); DR.updateMatrixWorld(true);
      if (t < T.glup) { const m = J.maod.getWorldPosition(V3(0, 0, 0)); pilula.position.copy(m).add(V3(0, -0.02, 0.05)); pilula.rotation.set(0, 0, t * 3); } }
    apresenta(t, s, 2.5, 2.2, 0.1, 38, 0, 0.35);
    if (t > T.glup) olhos(DR, "arregalado"); if (t > T.glup && t < T.encolhe) boca(DR, "o");
    const enc = ease(clamp((t - T.encolhe) / (T.plimE - T.encolhe + 0.05))); DR.scale.setScalar(lerp(1, 0.04, enc)); DR.position.y = 0;
    const u = pos.fin.uniforms; if (t > T.encolhe) { u.onda.value = 0.8; u.psico.value = 0.6; } u.flash.value = Math.max(0, 1 - Math.abs(t - T.plimE) * 8) * 0.7; }],
  // "Ele desce inteirinho até o intestino grosso..." — o feijão escorrega pelo intestino
  [N3A, N3B, E, (t, s) => { cocoMini(t, 1, true, N3A); const a = alvoE(0.36); mira(a.clone().add(V3(lerp(0.9, 0.3, ease(s / 2)), 0.25, lerp(2.4, 1.6, ease(s / 2)))), a, 50, s, 0.8); pos.fin.uniforms.psico.value = 0.25; pos.fin.uniforms.onda.value = 0.3; }],
  // "...e lá embaixo, quem é que tá esperando?" — escuro, olhinhos no fundo
  [N3B, T.s2[0], E, (t, s) => { const g = E.chiclete.position; cocoMini(t, 1, false, N3B - 0.2);
    bacs.forEach((b, i) => { const ud = b.userData; b.position.set(g.x + Math.cos(ud.f) * ud.r * 1.3, g.y + ud.h, g.z - 1.2 + Math.sin(ud.f) * 0.5); b.rotation.y = 0; });
    mira(g.clone().add(V3(0.5, 0.7, 1.6 - s * 0.15)), g.clone().add(V3(0, 0.3, -0.8)), 50, s, 0.6); pos.fin.uniforms.vin.value = 0.9; }, 0.45],
  // ===== "AS BACTÉRIAAAS!" (coral) — festa das bactérias, depois o doutor dançando =====
  [T.s2[0], S2B, E, (t, s) => { const g = E.chiclete.position; cocoMini(t, 1, true, T.s2[0]);
    bacs.forEach((b, i) => { const ud = b.userData, a = t * ud.v * 1.6 + ud.f; b.position.set(g.x + Math.cos(a) * ud.r, g.y + ud.h + Math.abs(Math.sin(t * 9 + i)) * 0.12, g.z + Math.sin(a) * ud.r); b.rotation.set(Math.sin(t * 9 + i) * 0.4, -a, 0); });
    mira(alvoE(0.4).add(V3(Math.sin(s * 2) * 0.6, 0.35, 1.9)), alvoE(0.38), 52, s, 1, Math.sin(s * 4) * 0.12);
    const u = pos.fin.uniforms; u.psico.value = 0.8; u.flash.value = Math.max(0, Math.sin(s * 10)) ** 8 * 0.2; pos.bloom.strength = 0.7; }],
  // close no DOUTORZINHO sambando em cima do cocô, as bactérias fazendo roda
  [S2B, T.n4[0], E, (t, s) => { const g = E.chiclete.position; cocoMini(t, 1, true, T.s2[0]);
    bacs.forEach((b, i) => { const ud = b.userData, a = t * ud.v * 1.6 + ud.f; b.position.set(g.x + Math.cos(a) * (ud.r + 0.1), g.y + ud.h + 0.2 + Math.abs(Math.sin(t * 9 + i)) * 0.12, g.z + Math.sin(a) * (ud.r + 0.1)); b.rotation.set(Math.sin(t * 9 + i) * 0.4, -a, 0); });
    const m = MINI.position.clone().add(V3(0, 0.17, 0)); mira(m.clone().add(V3(0.15 - s * 0.2, 0.06, lerp(0.95, 0.8, s))), m, 46, s, 1.2, -0.08);
    const u = pos.fin.uniforms; u.psico.value = 0.6; u.flash.value = Math.max(0, Math.sin(s * 10)) ** 8 * 0.2; pos.bloom.strength = 0.7; }],
  // ===== "Trilhões delas! Elas comem o que você não digeriu e soltam gás. MUITO gás." =====
  [T.n4[0], N4A, E, (t, s) => { const g = E.chiclete.position; const q = 1 - seg(s, 0, 2.5) * 0.45; cocoMini(t, q, true, T.s2[0]);
    bacs.forEach((b, i) => { const ud = b.userData, a = t * ud.v + ud.f; const rr = ud.r * 0.6; b.position.set(g.x + Math.cos(a) * rr, g.y + ud.h * 0.5, g.z + Math.sin(a) * rr); b.rotation.y = -a; });
    mira(alvoE(0.3).add(V3(0.5, 0.35, 1.7)), alvoE(0.3), 52, s, 0.8); pos.fin.uniforms.psico.value = 0.3; }],
  [N4A, T.n5[0], E, (t, s) => { const g = E.chiclete.position; cocoMini(t, 0.55, true, T.s2[0]);
    bacs.forEach((b, i) => { const ud = b.userData, a = t * ud.v + ud.f; b.position.set(g.x + Math.cos(a) * ud.r, g.y + ud.h, g.z + Math.sin(a) * ud.r); b.rotation.y = -a;
      nuvemPum(E.cena, b.position, (s - i * 0.05 + 1.2) % 1.2, 0.2 + s * 0.08, 2, V3(0, 0.5, 0), i); });
    mira(alvoE(0.25).add(V3(0.3, 0.4, 1.7 + s * 0.2)), alvoE(0.2), 56, s, 0.8 + s * 0.6); pos.fin.uniforms.psico.value = 0.5; pos.fin.uniforms.onda.value = 0.4 + s * 0.2; }],
  // ===== "E a uva-passa?" — o arroz com passas de pertinho =====
  [T.n5[0], N5A, S, (t, s) => { EXN = "desconfiada"; neide(t, NPOS.x, NPOS.z, 0, sentada(t)); parentes(t); const a = S.comida.arroz.getWorldPosition(V3(0, 0, 0));
    mira(a.clone().add(V3(0.1, lerp(0.6, 0.38, ease(s / 1.2)), lerp(0.9, 0.55, ease(s / 1.2)))), a.clone().add(V3(0, 0.05, 0)), 44, s, 0.5); sonho(0.3); }],
  // "Tem sorbitol: combustível de peido premium." — o doutor mostrando a passa
  [N5A, T.n6[0], D, (t, s) => { doutorFala(t, N5A, ["ThumbsUp", "agree"], 1.2); segura(DR, "d", passa, 0.06, 0, 0.02); apresenta(t, s, 2.4, 2.0, 0.1, 38, 0, 0.35); }],
  // ===== "Meia-noite." — o relógio bate DONG =====
  [T.n6[0], N6A, S, (t, s) => { parentes(t); EXN = "sono"; neide(t, NPOS.x, NPOS.z, 0, sentada(t)); const k = seg(s, 0, 0.5); S.hora.rotation.z = lerp(-2.2, 0, k); S.minuto.rotation.z = lerp(-1.0, 0, k);
    const m = S.rel.localToWorld(V3(0, 1.6, 0.2)); mira(m.clone().add(V3(0.15, 0.0, lerp(1.6, 1.2, ease(s)))), m.clone().add(V3(0, -0.1, 0)), 46, s, 1 + Math.max(0, Math.sin(s * 11)) * 1.5); }],
  // "Hora do abraço..." — a tia vem de braços abertos (todo mundo acorda)
  [N6A, T.pum1, S, (t, s) => { parentes(t, 1, [["Standing", N6A - 0.5, { segure: true }]]); const k = clamp(s / 1.2);
    neide(t, lerp(-1.95, -1.0, k), lerp(0.2, 1.0, k), 0.45, [["Walking", N6A - 0.3]]); const J = NE.userData.J; J.ombroe.rotation.set(-1.2, 0, 0.6); J.ombrod.rotation.set(-1.2, 0, -0.6); J.cote.rotation.set(-0.3, 0, 0); J.cotd.rotation.set(-0.3, 0, 0);
    EXN = "risada"; expressao(NE, EXN); nOlhos(t, "aberto"); boca(NE, "aberta"); deFrente(NE, 3.2, 0.2, 0.15, 46, s, 0.6, -0.35); }],
  // close da cara de ESFORÇO... e de ALÍVIO (micro-expressão do segundo do peido)

  // ===== PRRRRRRRRRT!!! — o peidão da meia-noite enche a sala =====
  [T.pum1, T.k1[0], S, (t, s) => { parentes(t, 1, [["Standing", N6A - 0.5, { segure: true }]], s > 0.5 ? "nojo" : "choque"); EXN = s < 0.55 ? "esforco" : "alivio"; neide(t, -1.0, 1.0, 0.3, [["Jump", T.pum1 - 0.2, { segure: true }]]); nOlhos(t, s < 0.55 ? "aberto" : "meio"); boca(NE, s < 0.55 ? "fechada" : "meia"); fedor(clamp(s * 1.5));
    nuvemPum(S.cena, bunda(NE).add(V3(0, 0.1, 0)), s * 0.9, 2.6, 60, V3(0, 0.3, 0.8)); S.verde.intensity = 1.2; S.lustre.intensity = 2.2 * (Math.sin(t * 40) > 0 ? 1 : 0.3);
    arvore(t, 0, "arregalado"); if (s < 0.55) mira(V3(-0.3, 1.6, 4.6), V3(-0.8, 1.0, 0.5), 54, s, 6 * (1 - seg(s, 0.4, 1.4))); else deFrente(NE, 1.0, 0.15, 0.03, 48, s, 2.5, -0.08); meme(0.8); pos.fin.uniforms.onda.value = 1.0; pos.fin.uniforms.quente.value = -0.05; }],
  // "NÃO FUI EU! FOI A ÁRVORE!" — a tia apontando pra árvore
  [T.k1[0], T.m2[0], S, (t, s) => { parentes(t, 1, [["Standing", N6A - 0.5, { segure: true }]], "nojo"); EXN = bate(t) > 0.22 ? "choque" : t < em("k1", 0.5) ? "culpada" : "desconfiada"; neide(t, -1.0, 1.0, 0.45, [["No", T.k1[0] - 0.2]]); fedor(0.9); moleculas(S.cena, cabeca(NE).add(V3(0.2, -0.2, 0.3)), t, 0.7, 6);
    if (t > em("k1", 0.5)) { const J = NE.userData.J; J.ombrod.rotation.set(-1.5, 0, -1.0); J.cotd.rotation.set(0, 0, 0); }
    nOlhos(t, "aberto"); boca3(NE, t, 1.2); nuvemPum(S.cena, V3(0, 1.2, 0), 1.6 + s * 0.2, 2.2, 30, V3(0.3, 0.2, 0.5)); S.verde.intensity = 0.6;
    if (t < em("k1", 0.5)) deFrente(NE, 1.2, -0.2, 0.04, 46, s, 1.8, -0.1, Math.sin(t * 3) * 0.06); else deFrente(NE, 2.7, -0.3, 0.15, 46, s, 1.2, -0.3); meme(0.3); }],
  // a árvore: "EITA, QUE FEDÔ!" ...e desmaia, cai no chão (PLOFT só aqui dentro)
  [T.m2[0], T.n7[0], S, (t, s) => { const cai = seg(t, T.m2[1] + 0.05, T.m2[1] + 0.45); arvore(t, t < T.m2[1] ? env(t) * 1.3 : 0, t < T.m2[1] ? "arregalado" : "fechado", cai, cai < 0.5 ? 1 : 0);
    nuvemPum(S.cena, V3(1.6, 1.0, -1.0), 1.7 + s * 0.2, 1.6, 20, V3(0.3, 0.1, 0)); S.verde.intensity = 0.5; fedor(0.75);
    const h = AR.position.clone().add(V3(cai * 0.8, 1.4 - cai * 1.1, 0)); mira(V3(h.x - 1.2, 1.5 - cai * 0.4, h.z + 3.4), h, 48, s, 0.8 + cai * 3); pos.fin.uniforms.psico.value = 0.3; }],
  // ===== "Calma, gente: quase todo o peido nem tem cheiro..." — o doutor na lousa =====
  [T.n7[0], N7A, D, (t, s) => { doutorFala(t, T.n7[0]); apresenta(t, s, 2.6, 2.3, -0.3, 40, 0, 0.3); }],
  [N7A, T.s3[0], D, (t, s) => { doutorFala(t, N7A, ["agree", "headShake", "Yes"], 1.3); rostoDr(t); const q = D.quadro.position; moleculas(D.cena, q.clone().add(V3(0.2, 0, 1.2)), t, 0.55, 8); mira(V3(q.x + 0.2, q.y, q.z + 2.3), V3(q.x, q.y - 0.05, q.z), 40, s, 0.4); }],
  // ===== "OVO PODREEE!" (coral) — doutor dançando / ovo podre gigante na ceia =====
  [T.s3[0], S3B, D, (t, s) => { danca(t, T.s3[0], 12); apresenta(t, s, 3.8, 3.5, 0.1, 40, 0, 0.1); sonho(0.4); }],
  [S3B, T.n8[0], S, (t, s) => { parentes(t, 1, [["Standing", N6A - 0.5, { segure: true }]], "nojo"); fedor(0.6); moleculas(S.cena, V3(0, 1.4, 0.2), t, 0.8, 10); OVO.visible = true; OVO.position.set(0, 1.35 + Math.sin(t * 2) * 0.08, -0.3); OVO.rotation.set(0, t, Math.sin(t * 3) * 0.2); OVO.userData.anima(t);
    nuvemPum(S.cena, V3(0, 1.4, -0.3), (s * 1.2) % 1.5, 0.9, 12, V3(0, 0.4, 0.3)); mira(V3(0.3, 1.6, 2.9), V3(0, 1.3, -0.3), 46, s, 1.2); sonho(0.6); pos.fin.uniforms.psico.value = 0.4; }],
  // ===== "Moral da história: segurar não adianta, uma hora ele sai." =====
  [T.n8[0], N8A, D, (t, s) => { doutorFala(t, T.n8[0], ["agree", "No", "Yes"], 1.3); apresenta(t, s, 2.5, 2.1, 0.1, 38, 0, 0.35); }],
  // "Então, nesse Natal..." — a tia olha pra câmera, sem graça
  [N8A, N8B, S, (t, s) => { EXN = "culpada"; neide(t, 0.2, 0.9, 0, [["sad_pose", N8A]]); nOlhos(t, "aberto"); boca(NE, "fechada"); parentes(t, 1, [["Standing", N6A - 0.5, { segure: true }]], "desconfiada");
    deFrente(NE, lerp(3.2, 2.8, ease(s / 1.5)), 0.7, 0.15, 44, s, 0.8, -0.3); }],
  // "...peida lá fora, tia Neide." — ela sai pela porta brilhante... e a nuvem volta
  [N8B, T.s4[0], S, (t, s) => { const k = clamp(s / 1.4); const p = S.porta.position; neide(t, lerp(-1.9, p.x, k), lerp(0.5, p.z - 0.2, k), Math.PI - 0.1, [["Walking", N8B]]); NE.visible = k < 1;
    nuvemPum(S.cena, V3(p.x, 1.0, p.z + 0.2), s - 1.45, 1.8, 30, V3(0, 0.2, 1.2)); fedor(clamp((s - 1.45) * 1.5) * 0.6); mira(V3(p.x + 1.4, 1.5, p.z + 4.2), V3(p.x, 1.0, p.z), 46, s, 1 + (s > 1.45 ? 3 * (1 - seg(s, 1.45, 2.2)) : 0)); }],
  // ===== "FELIZ NATAAAL!" (coral) — o doutor sambando / a família toda dançando na ceia =====
  [T.s4[0], S4B, D, (t, s) => { danca(t, T.s4[0], 6); apresenta(t, s, 3.8, 3.5, 0.1, 40, 0, 0.1); pos.fin.uniforms.psico.value = 0.4; }],
  [S4B, T.fim + 1, S, (t, s) => { EXN = "risada"; neide(t, 0.3, 0.95, 0, [["SambaDance", S4B, { desde: 9 }]]); nOlhos(t, "aberto"); boca(NE, "aberta"); parentes(t, 1, [["SambaDance", S4B, { desde: 9.5 }]], "risada");
    arvore(t, 0.3 + Math.sin(t * 8) * 0.3, "aberto"); AR.userData.corpo.rotation.z = Math.sin(t * 6) * 0.08;
    voa(Math.max(0, s - 1.6), T.fim - S4B - 1.6, [0.4, 1.5, 4.6], [0.4, 3.0, 6.0], [0.3, 0.95, -0.2], [0.4, 2.2, -2.4], 50); sonho(0.6); }],
];
const INICIO = { [S.cena.uuid]: 0, [E.cena.uuid]: N3A - 1, [D.cena.uuid]: 0 };

// ---------- sobreposições 2D (cada texto só vive DENTRO do seu plano) ----------
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 14; } g.putImageData(img, 0, 0); return c; });
let PLANO = [0, 0];
function onoma(txt, x, y, px, esc, cor, t0, t, dur = 0.9, rot = 0) {
  if (t < t0 || t > t0 + dur || t0 < PLANO[0] - 0.05 || t >= PLANO[1]) return;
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
function cantado(txt, t, a, b, y, cor) { if (t < a || t > b + 0.2) return; const k = 1 + Math.sin(t * 16) * 0.03; ov.save(); ov.translate(W / 2, y); ov.scale(k, k); textoPixel(ov, txt, 6, 6, 22, 5.6, "#000"); textoPixel(ov, txt, 0, 0, 22, 5.6, cor); ov.restore(); }
const LEG = [];
{ const txt = Object.fromEntries(FALAS.map((f) => [f.id, f.texto.replace(/\[[^\]]*\]/g, "").trim()])); txt.m1 = "É o quê?!"; txt.m2 = "Eita, que fedô!";
  for (const id of ["n1", "n2", "n3", "n4", "n5", "n6", "k1", "m1", "m2", "n7", "n8"]) { if (!T[id] || !txt[id]) continue; const ws = txt[id].split(/\s+/).filter(Boolean);
    const tot = ws.reduce((a, w) => a + w.length + 2, 0); let acc = T[id][0]; const d = T[id][1] - T[id][0];
    for (const w of ws) { const dd = d * (w.length + 2) / tot; LEG.push([acc, acc + dd, w.toLowerCase()]); acc += dd; } } }
function legenda(t) { const L = LEG.find((l) => t >= l[0] && t < l[1] + 0.05); if (!L) return; const k = ease(clamp((t - L[0]) / 0.07));
  ov.save(); ov.translate(W / 2, 1235); ov.scale(0.85 + 0.15 * k, 0.85 + 0.15 * k); ov.font = 'italic bold 66px "Liberation Sans", Arial, sans-serif'; ov.textAlign = "center"; ov.textBaseline = "middle";
  ov.lineJoin = "round"; ov.lineWidth = 12; ov.strokeStyle = "#0b2350"; ov.strokeText(L[2], 0, 0); ov.fillStyle = "#a9dcff"; ov.fillText(L[2], 0, 0); ov.restore(); }
function caixaPov(t) { if (t > T.n2[0]) return; ov.save(); ov.font = '600 50px "Liberation Sans", Arial, sans-serif'; ov.textAlign = "center"; ov.textBaseline = "middle";
  const l1 = "pov: ceia de natal", l2 = "na casa da tia"; const w1 = ov.measureText(l1).width + 44, w2 = ov.measureText(l2).width + 44; ov.fillStyle = "#fff";
  const rr = (x, y, w, h) => { ov.beginPath(); ov.roundRect(x, y, w, h, 14); ov.fill(); }; rr(W / 2 - w1 / 2, 120, w1, 70); rr(W / 2 - w2 / 2, 184, w2, 70);
  ov.fillStyle = "#111"; ov.fillText(l1, W / 2, 157); ov.fillText(l2, W / 2, 221); ov.restore(); }
function overlay(t) {
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = true; caixaPov(t);
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  if (t > T.s1[0] - 0.1 && t < T.s1[1] + 0.15) { const b = 1 + Math.max(0, Math.sin(t * 9.6)) ** 6 * 0.06; ov.save(); ov.translate(W / 2, 0); ov.scale(b, b);
    textoPixel(ov, "VOCÊ JÁ", 0, 300, 18, 7, "#ffffff"); textoPixel(ov, "PEIDOU", 0, 385, 22, 9, "#c8e040");
    textoPixel(ov, "NA CEIA?", 0, 500, 20, 8, "#ff5060"); ov.restore(); }
  onoma("PRRRT!", W / 2, 1350, 18, 7, "#9ae040", T.pum0, t, 0.6, -0.08);
  onoma("MENTIRA!", W / 2, 1450, 20, 8, "#ffffff", T.n1[0] + 0.5, t, N1A - T.n1[0] - 0.5, -0.06);
  onoma("TODO MUNDO PEIDA", W / 2, 330, 13, 5.2, "#9ae040", N1A + 0.1, t, N1B - N1A, 0.04);
  if (t > N1B && t < T.boom) { const n = Math.min(15, Math.floor((t - N1B) / (T.boom - N1B - 0.2) * 15)); textoPixel(ov, "×" + n, W / 2 + 6, 306, 26, 9, "#000"); textoPixel(ov, "×" + n, W / 2, 300, 26, 9, "#9ae040"); textoPixel(ov, "POR DIA", W / 2 + 4, 484, 12, 5, "#000"); textoPixel(ov, "POR DIA", W / 2, 480, 12, 5, "#ffffff"); }
  onoma("É O QUÊ?!", W / 2, 1450, 18, 8, "#ffe030", T.boom, t, T.m1[1] - T.boom + 0.3, -0.05);
  cartao("TIA NEIDE", "rainha da ceia", "#ff7ab8", T.n2[0] + 0.15, t, N2A - T.n2[0]);
  if (t > N2A && t < N2B) { const i = Math.min(2, Math.floor((t - N2A) / ((N2B - N2A) / 3))); const [, nome, cor] = COMIDAS[i]; onoma(nome, W / 2, 360, 16, 6.5, cor, N2A + i * (N2B - N2A) / 3, t, (N2B - N2A) / 3, 0.04 * (i - 1)); }
  onoma("3 PRATOS DE PAVÊ", W / 2, 340, 13, 5.4, "#ffd040", N2B + 0.2, t, T.n3[0] - N2B - 0.2, 0.05);
  onoma("NHAC", 760, 900, 12, 5, "#ff6090", T.nhac1, t, 0.25); onoma("NHAC", 330, 1000, 12, 5, "#ff6090", T.nhac3, t, 0.25); onoma("NHAC", 720, 1100, 12, 5, "#ff6090", T.nhac5, t, 0.25);
  onoma("GLUP!", 700, 1250, 14, 6, "#ffffff", T.glup, t, 0.45, 0.1); onoma("PLIM!", W / 2, 1300, 20, 8, "#ffe060", T.plimE - 0.05, t, 0.3);
  if (t > N3A + 0.1 && t < N3A + 1.6) { textoPixel(ov, "MODO MINIATURA", W / 2 + 4, 1604, 11, 4.4, "#000"); textoPixel(ov, "MODO MINIATURA", W / 2, 1600, 11, 4.4, "#ffe060"); }
  if (t > T.n3[0] + 0.3 && t < T.glup - 0.6) { textoPixel(ov, "AÇÚCAR QUE", W / 2, 260, 13, 5, "#ffffff"); textoPixel(ov, "NÃO DIGERE", W / 2, 360, 16, 6, "#ff80c0"); }
  if (t > N3A + 0.2 && t < N3B) { textoPixel(ov, "INTESTINO", W / 2 + 5, 285, 18, 7, "#000"); textoPixel(ov, "INTESTINO", W / 2, 280, 18, 7, "#ffb0c8"); textoPixel(ov, "GROSSO", W / 2, 420, 14, 5.4, "#ffb0c8"); }
  onoma("???", W / 2, 1400, 24, 9, "#ffffff", N3B + 0.5, t, T.s2[0] - N3B - 0.5);
  cantado("BACTÉRIAAAS", t, T.s2[0], T.s2[1], 1480, "#c0f040");
  onoma("TRILHÕES!", W / 2, 330, 20, 8, "#c0f040", T.n4[0] + 0.1, t, N4A - T.n4[0] - 0.1, -0.05);
  onoma("MUITO GÁS", W / 2, 330, 20, 8, "#9ae040", N4A + 0.5, t, T.n5[0] - N4A - 0.5, 0.05);
  onoma("UVA-PASSA", W / 2, 330, 18, 7, "#c080ff", T.n5[0] + 0.2, t, N5A - T.n5[0] - 0.2, -0.04);
  if (t > N5A + 0.3 && t < T.n6[0]) { textoPixel(ov, "SORBITOL", W / 2, 260, 18, 7, "#c080ff"); textoPixel(ov, "PREMIUM ★", W / 2, 400, 14, 5.5, "#ffd040"); }
  onoma("DONG", 300, 1250, 14, 6, "#ffe0a0", T.dong0, t, 0.4, -0.1); onoma("DONG", 760, 1150, 14, 6, "#ffe0a0", T.dong1, t, 0.4, 0.1); onoma("DONG", 520, 1350, 16, 7, "#ffe0a0", T.dong2, t, 0.5);
  if (t > T.n6[0] && t < N6A) textoPixel(ov, "00:00", W / 2, 280, 22, 8, "#ffffff");
  onoma("ABRAÇO!", W / 2, 360, 18, 7, "#ff7ab8", N6A + 0.2, t, T.pum1 - N6A - 0.2, 0.05);
  onoma("PRRRRRRRRRRT!!!", W / 2, 520, 16, 6.2, "#9ae040", T.pum1, t, 1.4, -0.08);
  onoma("FOI A ÁRVORE!", W / 2, 1480, 16, 6.5, "#ff3040", em("k1", 0.5), t, T.m2[0] - em("k1", 0.5), -0.04);
  onoma("EITA, QUE FEDÔ!", W / 2, 1450, 15, 6, "#ffe030", T.m2[0], t, T.m2[1] - T.m2[0], 0.05);
  onoma("PLOFT", 640, 1250, 14, 6, "#ffffff", T.tombo, t, 0.35, 0.1);
  if (t > T.n7[0] + 0.2 && t < N7A) { textoPixel(ov, "99% SEM", W / 2, 260, 18, 7, "#a0ff80"); textoPixel(ov, "CHEIRO", W / 2, 390, 18, 7, "#a0ff80"); }
  if (t > N7A && t < T.s3[0]) { textoPixel(ov, "1% ENXOFRE", W / 2, 280, 16, 6.5, "#ffd040"); }
  cantado("OVO PODREEE", t, T.s3[0], T.s3[1], 1480, "#c0e060");
  onoma("SEGURAR NÃO ADIANTA", W / 2, 340, 11, 4.4, "#ffffff", T.n8[0] + 1.0, t, N8A - T.n8[0] - 1.0, 0.03);
  onoma("LÁ FORA, TIA!", W / 2, 1480, 16, 6.5, "#ff7ab8", N8B + 0.3, t, T.s4[0] - N8B - 0.3, -0.05);
  if (t > T.s4[0] && t < T.s4[1] + 0.4) cantado("FELIZ NATAAAL", t, T.s4[0], T.s4[1] + 0.2, t < S4B ? 360 : 1640, "#ff5060");
  legenda(t);
  const f = Math.max(clamp(1 - t / 0.12), clamp((t - (T.fim - 0.8)) / 0.8));
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
}

window.__seek = async (t) => {
  const i = PL.findIndex((p) => t >= p[0] && t < p[1]); const pl = PL[i < 0 ? PL.length - 1 : i];
  PLANO = [pl[0], pl[1]];
  const Cn = pl[2]; const u = t - INICIO[Cn.cena.uuid];
  reset(); SHOT = t - pl[0];
  if (Cn === E) quadroEstomago(E, u, cam); else if (Cn === S) quadroCeia(S, t); else if (Cn === D) quadroSalaEmo(D, t);
  pl[3](t, t - pl[0], u);
  if (Cn === E) { E.lanterna.position.copy(cam.position).add(V3(0.3, 0.4, 0)); E.lanterna.intensity = 2.2; }
  luzRosto.position.copy(cam.position).add(V3(0.2, 0.3, 0)); luzRosto.intensity = 0.9; luzRosto.distance = 5; D.rostoL.position.copy(cam.position).add(V3(0.3, 0.3, 0));
  pos.fin.uniforms.psico.value *= 0.35;
  for (const c of T.cortes) if (t >= c - 0.03 && t < c + 0.16) pos.fin.uniforms.glitch.value = 1 - Math.abs(t - c) / 0.16;
  pos.fin.uniforms.tempo.value = t;
  r.toneMappingExposure = pl[4] ?? (Cn === E ? 0.85 : Cn === S ? 1.0 : 1.05);
  pos.render(Cn.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
