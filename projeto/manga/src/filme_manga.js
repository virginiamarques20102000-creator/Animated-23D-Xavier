// "MANGA COM LEITE MATA?" — Ciência Emo. O DOUTOR emo de jaleco é o MESMO de sempre (criaEmo), na sala dele com a
// paleta nova verde-manga + laranja. Protagonista novo: SEU JURANDIR MANGUEIRA (67 anos, regata, bigodão amarelo de
// manga) e DONA COTINHA, a vó do chinelo. Cenários novos da equipe: quintal de vó ao entardecer, cozinha de vó, estômago.
// Roteiro: projeto/equipe/roteiro/roteiro_manga.md (tabela de planos). Tempos reais: cena/dados.js (mix.py).
// ESTA VERSÃO: planos da PRÉVIA (0 → carimbo MITO, ~30 s). O resto (s2 … s4) entra depois da aprovação.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng, textoPixel, padraoLiso, tex, mat, box, cyl, esfera } from "../../ps1b/src/motor.js";
import { olhos, boca, fecharMao, segura } from "../../ps1b/src/boneco.js";
import { criaPos } from "./pos.js";
import { criaSalaEmo, quadroSalaEmo } from "./sala.js";
import { criaQuintal, quadroQuintal, criaCozinhaVo, quadroCozinhaVo, criaCopoAmericano, corManga, criaBarriga, quadroBarriga } from "../../equipe/cenario/quintal.js";
import { criaDoutorLowPoly } from "../../equipe/corpo/doutor.js";
import { expressao, transicao, falar, olhar, nuvemNoNariz } from "../../equipe/rosto/rostolowpoly.js";
import { carregaAnimacoes, poseSeq, aplicaPose } from "../../equipe/anim/anima.js";
import { criaJurandir, criaVo, criaChinelo } from "./elenco.js";
import { ENV, T, QUEM, LIPS } from "../cena/dados.js";

padraoLiso(true);
const DUR = T.fim, RW = W / 2, RH = H / 2;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, RW, RH, { bloom: 0.4, raio: 0.5, limiar: 0.78 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.02, 700);
const ov = document.getElementById("ov").getContext("2d");

// lousa do doutor: MANGA + LEITE = <3 (o carimbo MITO é sobreposição 2D, na hora do "TUM!")
const lousa = tex(128, 88, (g) => { g.fillStyle = "#1a2a10"; g.fillRect(0, 0, 128, 88); g.textAlign = "center"; g.font = "bold 10px monospace";
  g.fillStyle = "#ffb030"; g.fillText("MANGA", 30, 30); g.fillStyle = "#f0f0e0"; g.fillText("+", 64, 30); g.fillStyle = "#f6f1e2"; g.fillText("LEITE", 98, 30);
  g.fillStyle = "#f0f0e0"; g.fillText("=", 64, 50); g.fillStyle = "#ff5070"; g.beginPath(); g.moveTo(64, 78); g.bezierCurveTo(48, 66, 52, 56, 64, 62); g.bezierCurveTo(76, 56, 80, 66, 64, 78); g.fill(); });
lousa.magFilter = THREE.NearestFilter;

const Q = criaQuintal({ estranho: 1 }), K = criaCozinhaVo({ estranho: 1 });
const D = criaSalaEmo({ quadro: lousa, manga: true }), DR = D.dr;
const JU = criaJurandir(); Q.cena.add(JU);
const VO = criaVo(); Q.cena.add(VO);
const VOk = criaVo(); K.cena.add(VOk);                 // a mesma vó, na cozinha (telefone)
const CHI = criaChinelo(); Q.cena.add(CHI);
const COPO = Q.copo; Q.cena.attach(COPO); const COPO0 = COPO.position.clone(); const COPOr = COPO.rotation.clone();
const G0s = Q.galinha.scale.x; const MEGA = Q.megafone; const MEGA0 = MEGA.position.clone(), MEGAr = MEGA.rotation.clone();
const FONE = K.telefone.userData.fone; K.cena.attach(FONE); const FONE0 = FONE.position.clone(), FONEr = FONE.rotation.clone();
// manga na mão do Jurandir (a da mesa fica)
const MANGAm = Q.MANGAS[0].m.clone(); Q.cena.add(MANGAm); MANGAm.scale.multiplyScalar(1.0);
await carregaAnimacoes({ so: ["robo", "ual", "gsk", "kk_geral", "kk_sim", "kk_mov", "kk_mov2", "kk_esp", "kk_ferr", "kq_bracos"] });   // SÓ fontes CC0 (sem Mixamo)

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const _h = new THREE.Vector3();
const env = (t) => ENV[clamp(Math.floor(t * 30), 0, ENV.length - 1)] || 0;
const bate = (t) => Math.max(0, env(t) - env(t - 2 / 30));
const cabeca = (bon) => { bon.updateMatrixWorld(true); const RL = bon.userData.RL; return (RL ? RL.cabeca : bon.userData.J.cab).getWorldPosition(_h).clone(); };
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
// rosto low poly: expressão do roteiro + boca pela voz (quando é ele que fala)
// careta exagerada (k > 1) pode extrapolar valores pra fora do possível (pupila negativa quebra o desenho): limita aqui
function limpa(bon) { const S = bon.userData.RL.S; S.pup = Math.max(0.25, S.pup); S.ab = S.ab.map((v) => Math.max(0, v)); if (S.olhoEsc) S.olhoEsc = S.olhoEsc.map((v) => Math.max(0.3, v)); S.abre = Math.max(0, S.abre); S.larg = Math.max(0.3, S.larg); bon.userData.RL.sujo = true; }
// ---------- LIP SYNC (Rhubarb Lip Sync 1.14, MIT — bocas A–H/X por fala, em cena/dados.js LIPS) ----------
// A=M/P/B lábios juntos, B=dentes quase fechados (E/I), C=E aberto, D=A bem aberto, E=O, F=U/bico, G=F/V, H=L, X=repouso
const BOCAS = { A: ["M", 0], B: ["I", 0.6], C: ["E", 0.9], D: ["A", 1], E: ["O", 0.9], F: ["U", 0.8], G: ["E", 0.3], H: ["A", 0.55], X: ["M", 0] };
function falaAtiva(voz, t) { for (const k in LIPS) if ((QUEM[k] === voz || k === voz) && t >= T[k][0] - 0.05 && t <= T[k][1] + 0.25) return k; return null; }
function bocaEm(k, t) {   // forma da boca no instante t, com transição de 40 ms
  const L = LIPS[k]; let i = 0; while (i + 1 < L.length && L[i + 1][0] <= t) i++;
  if (t < L[0][0]) return BOCAS.X; const cur = BOCAS[L[i][1]] || BOCAS.X, ant = i > 0 ? BOCAS[L[i - 1][1]] || BOCAS.X : BOCAS.X;
  const q = clamp((t - L[i][0]) / 0.04); return [q < 0.5 ? ant[0] : cur[0], lerp(ant[1], cur[1], q)];
}
const VOZDE = (bon) => (bon === JU ? "VALDO" : bon === VO || bon === VOk ? "NEIDE" : "PT");
function lip(bon, t, voz = VOZDE(bon)) { const k = falaAtiva(voz, t); if (!k) return false; const [v, a] = bocaEm(k, t); falar(bon, a, v); return true; }
function abertura(id, t) { const k = falaAtiva(id, t); return k ? bocaEm(k, t)[1] : 0; }   // bichos/objetos: só abre e fecha
const envS = (t) => (env(t - 0.1) + env(t - 0.05) + env(t) + env(t + 0.05) + env(t + 0.1)) / 5;   // volume suave (aceno, sem tremer)
// expressão: quem está FALANDO não treme (o tempo da expressão anda devagar → nada de tremidinha de 40 Hz)
function cara(bon, nome, t, fala = false, k = 1) { expressao(bon, nome, fala ? t * 0.25 : t, k); if (fala) lip(bon, t); limpa(bon); }

// ---------- doutor (o MESMO de sempre) ----------
const FALA = ["falando", "sim", "falando", "joinha", "falando", "nao"];
function doutorFala(t, t0, lista = FALA, troca = 1.4) {
  const seq = [[lista[0], t0, { desde: 0.2 }]]; for (let k = 1; t0 + k * troca <= t + 0.01; k++) seq.push([lista[k % lista.length], t0 + k * troca, { desde: 0.2 }]);
  anima(DR, seq, t, { cabeca: [envS(t) * 0.12 - 0.03, Math.sin(t * 0.8) * 0.06, Math.sin(t * 0.6) * 0.04] });
}
function rostoDr(t, tipo = "fala") {
  olhos(DR, tipo === "canta" ? "meio" : pisca(t) ? "fechado" : (t % 5) < 2.5 ? "meio" : "aberto");
  if (!(DR.userData.RL && lip(DR, t, "PT"))) boca3(DR, t, 1.25); fecharMao(DR, 0.35);
}
function apresenta(t, s, d0, d1, lado = 0.1, fov = 40, rolo = 0, desce = 0.3) {   // doutor CENTRALIZADO e de CORPO INTEIRO
  DR.position.set(0, 0, 0); DR.rotation.set(0, 0, 0); rostoDr(t, D.modo);
  DR.updateMatrixWorld(true); const h = DR.userData.J.cab.getWorldPosition(V3(0, 0, 0)); const d = lerp(d0, d1, ease(clamp(s / 2.5)));
  mira(V3(h.x + lado, h.y - 0.05, h.z + d), V3(h.x, h.y - desce, h.z), fov, s, 1.2, rolo + Math.sin(t * 0.7) * 0.05);
}
const danca = (t, t0, clipe = "dancinha") => { D.modo = "canta"; anima(DR, [[clipe, t0]], t); };

// ---------- Jurandir / vó no quintal ----------
function ju(t, seq, x, z, rot, extra = {}) { JU.visible = true; JU.position.set(x, 0, z); JU.rotation.set(0, rot, 0); anima(JU, seq, t, extra); fecharMao(JU, 0.6); }
function vo(t, seq, x, z, rot, extra = {}, B = VO) { B.visible = true; B.position.set(x, 0, z); B.rotation.set(0, rot, 0); anima(B, seq, t, extra); fecharMao(B, 0.7); }
const P = Q.P;
const NAMESA = V3(-1.05, 0, 0.62);                         // Jurandir em pé ao lado da mesinha xadrez, de frente pra câmera
function copoNaMao(bon, lado = "d", inclina = 0) { segura(bon, lado, COPO, 0.045, inclina, -0.06); }
function mangaNaMao(bon, lado = "e") { segura(bon, lado, MANGAm, 0.06, 0, -0.04); }
function bracoBeber(bon, k) { const J = bon.userData.J; J.ombrod.rotation.set(-1.25 * k, 0, -0.35 * k); J.cotd.rotation.set(-1.9 * k, 0, 0); }
function chineloErguido(bon, t) { const J = bon.userData.J; J.ombrod.rotation.set(-2.6, 0, -0.25 + Math.sin(t * 9) * 0.08); J.cotd.rotation.set(-0.5, 0, 0); segura(bon, "d", CHI, 0.03, 0, -0.02); CHI.rotation.set(0.3, 0, Math.sin(t * 9) * 0.2); }

// leite espirrando (gotas) quando o chinelo bate no copo
const GOTAS = Array.from({ length: 22 }, (_, i) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.012 + (i % 4) * 0.004, 0), mat(null, 0xf6f1e2, { emissive: 0x403c34 })); m.userData.v = V3(Math.sin(i * 2.4) * 0.9, 1.2 + (i % 5) * 0.35, Math.cos(i * 1.7) * 0.9); Q.cena.add(m); return m; });
function respingo(u, origem) { GOTAS.forEach((g) => { g.visible = u > 0 && u < 1.2; if (!g.visible) return; const v = g.userData.v; g.position.copy(origem).addScaledVector(v, u).add(V3(0, -4.9 * u * u * 0.6, 0)); }); }
const CACH0 = Q.cachorro.position.clone(), CACHr = Q.cachorro.rotation.clone();
// trajetória do chinelo voando (da mão da vó até o copo), girando
const MAOVO = V3(P.porta.x - 0.2, 1.45, P.porta.z + 0.7);
function chineloVoando(k, alvo, t) { CHI.visible = true; CHI.scale.setScalar(1.8); CHI.position.copy(MAOVO).lerp(alvo, k); CHI.position.y += Math.sin(Math.PI * k) * 0.6; CHI.rotation.set(t * 9, t * 4, t * 6); }

const reset = () => { reset2(); Q.ROUPAS.forEach((m) => (m.visible = true));
  JU.visible = false; VO.visible = false; VOk.visible = false; MANGAm.visible = false; CHI.visible = false; CHI.scale.setScalar(1); GOTAS.forEach((g) => (g.visible = false));
  COPO.visible = true; COPO.position.copy(COPO0); COPO.rotation.copy(COPOr); COPO.userData.nivel(0.8); COPO.userData.mostraCara(false);
  Q.galinha.scale.setScalar(G0s); MEGA.position.copy(MEGA0); MEGA.rotation.copy(MEGAr); MEGA.scale.setScalar(1); FONE.position.copy(FONE0); FONE.rotation.copy(FONEr);
  Q.cachorro.position.copy(CACH0); Q.cachorro.rotation.copy(CACHr);
  DR.scale.setScalar(1); D.modo = "fala";
  corManga(pos, "quintal"); pos.fin.uniforms.vhs.value = 0.35;
};
const meme = (forte = 1) => { const u = pos.fin.uniforms; u.sat.value = 1.9; u.sharp.value = 1.4; u.ca.value = 8 * forte; u.barril.value = 0.18; u.psico.value = 0.5 * forte; };
function limpo(Cn) {   // [Thiago] tela limpa: aberração/VHS bem leves, nada de psicodelia; fundo menos carregado
  const u = pos.fin.uniforms; const cctv = u.sat.value < 0.2;
  u.ca.value = Math.min(u.ca.value, 1.2); u.vhs.value = Math.min(u.vhs.value, cctv ? 0.45 : 0.1); u.psico.value *= 0.2; u.onda.value *= 0.35;
  if (u.barril.value < 0.3) u.barril.value = Math.min(u.barril.value, 0.08); u.sat.value = Math.min(u.sat.value, 1.5); u.vin.value = Math.min(u.vin.value, 0.35);
  if (Cn === Q) { Q.poeira.visible = false; Q.FOLHAS.forEach((f) => (f.f.visible = false)); }
  if (Cn === D) { D.letreiro.visible = false; D.quadro.visible = false; D.luzinhas && (Array.isArray(D.luzinhas) ? D.luzinhas.forEach((l) => (l.visible = false)) : (D.luzinhas.visible = false)); }
  if (Cn === K && K.poeira) K.poeira.visible = false;
}
const sonho = (k = 1) => { const u = pos.fin.uniforms; u.onda.value = 0.3 * k; u.psico.value = Math.max(u.psico.value, 0.12 * k); };
const pb = (k = 1) => { const u = pos.fin.uniforms; u.sat.value = lerp(u.sat.value, 0, k); u.luzCor.value.set(1, 1, 1); u.sombraCor.value.set(0.1, 0.1, 0.1); };

const em = (k, f) => T[k][0] + (T[k][1] - T[k][0]) * f;
const P0 = 0.32;                                   // "Dun!": crash zoom acompanhando o chinelo
const S1B = em("s1", 0.4), S1C = em("s1", 0.62), S1D = S1C + 0.4;   // doutor | POV do copo | FLASH-FORWARD 0,4 s | doutor
const N1A = em("n1", 0.4);
const MIC = T.microfonia;
const PLA = T.plaft - 0.12, PLB = T.plaft + 0.5;  // inserto: o chinelo bate no copo, o leite espirra (câmera lenta)
const N2A = em("n2", 0.45);                        // drone chega no Jurandir (cartão)
const N3A = em("n3", 0.3);                         // whip pan do galinheiro pro quintal aberto
const N4A = em("n4", 0.55);                        // câmera lenta no Jurandir | vó de joelhos + caramelo
const K2A = em("k2", 0.5);                         // abre um olho | os dois + pulo de alegria
const N5A = em("n5", 0.3);                         // "Tá vivo." | "Nenhum estudo mostrou..."
const RJ0 = Math.atan2(NAMESA.x - P.porta.x, NAMESA.z - P.porta.z);   // Jurandir de COSTAS pra porta (a vó aparece atrás dele)
// copo encostado na boca (k=0 um pouco à frente, k=1 virando)
function copoNaBoca(bon, k = 1) { const h = cabeca(bon); const n = frente(bon); const sd = V3(n.z, 0, -n.x);
  COPO.position.copy(h).addScaledVector(n, 0.15 + 0.06 * (1 - k)).addScaledVector(sd, -0.02).add(V3(0, -0.2, 0)); COPO.rotation.set(0, 0, 0); COPO.rotateOnWorldAxis(sd.clone().normalize(), -(0.3 + 1.2 * k)); }
let INCL = -1;   // sinal da inclinação do tronco pra trás (corpo novo)
function varal(v) { Q.ROUPAS.forEach((m) => (m.visible = v)); }
const pulinho = (t, f = 1) => Math.abs(Math.sin(t * 9)) * 0.07 * f;

// PL: [início, fim, cena, função(t, s), exposição?]

// ---------- 2ª metade: maionese vilã, bactérias, ovo cru, barriga ----------
const S2A = em("s2", 0.45), N21A = em("n21", 0.42), S5A = em("s5", 0.55), N25A = T.n25[0] + 0.45, S4A = em("s4", 0.55);
const MPOS = V3(COPO0.x - 0.3, COPO0.y, COPO0.z + 0.05);                  // travessa em cima da mesinha, do lado do copo
const VOV = V3(MPOS.x + 1.3, 0, MPOS.z + 1.1), RVOV = Math.atan2(MPOS.x - VOV.x, MPOS.z - VOV.z) + 0.5;
const MAIO = new THREE.Group(); Q.cena.add(MAIO);
cyl(0.2, 0.15, 0.06, 10, mat(null, 0x3a7ad8), 0, 0.03, 0, MAIO); cyl(0.205, 0.205, 0.012, 10, mat(null, 0xf2f2f2), 0, 0.062, 0, MAIO);
const VIL = new THREE.Group(); MAIO.add(VIL);
const BLOB = new THREE.Mesh(new THREE.IcosahedronGeometry(0.16, 1), mat(null, 0xf0d878)); BLOB.scale.set(1, 0.55, 1); BLOB.position.y = 0.08; BLOB.castShadow = true; VIL.add(BLOB);
const CARA = new THREE.Group(); CARA.position.set(0, 0.11, 0.12); VIL.add(CARA);
for (const x of [-0.05, 0.05]) { esfera(0.028, 6, 4, mat(null, 0xffffff), x, 0.03, 0, CARA); esfera(0.013, 5, 3, mat(null, 0x101010), x, 0.03, 0.022, CARA); box(0.05, 0.01, 0.01, mat(null, 0x3a2a10), x, 0.065, 0.02, CARA).rotation.z = x > 0 ? 0.5 : -0.5; }
const BOCAV = new THREE.Group(); BOCAV.position.set(0, -0.025, 0.012); CARA.add(BOCAV); box(0.08, 0.03, 0.01, mat(null, 0x3a0a0a), 0, 0, 0, BOCAV);
for (let i = 0; i < 5; i++) box(0.012, 0.012, 0.012, mat(null, 0xffffff), -0.032 + i * 0.016, 0.012, 0.004, BOCAV);
const RB = rng(501); const BAC = Array.from({ length: 64 }, (_, i) => { const R = RB; const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.02, 0), mat(null, [0x5ad030, 0x8ae040, 0x3aa828][i % 3], { emissive: 0x1a4010 }));
  const a = R() * 6.28, r = Math.sqrt(R()) * 0.14; m.position.set(Math.cos(a) * r, 0.08 + 0.088 * Math.sqrt(Math.max(0, 1 - (r / 0.16) ** 2)) + 0.016, Math.sin(a) * r); VIL.add(m); return m; });
const OVOP = V3(MPOS.x + 0.18, COPO0.y, MPOS.z + 0.16);
const OVO = new THREE.Group(); Q.cena.add(OVO); OVO.position.copy(OVOP);
{ const c = new THREE.Mesh(new THREE.IcosahedronGeometry(0.05, 1), mat(null, 0xf6ead2)); c.scale.set(1, 1.3, 1); c.position.y = 0.065; OVO.add(c);
  for (const x of [-0.018, 0.018]) { box(0.012, 0.012, 0.01, mat(null, 0x101010), x, 0.08, 0.046, OVO); box(0.024, 0.006, 0.006, mat(null, 0x101010), x, 0.096, 0.046, OVO).rotation.z = x > 0 ? 0.6 : -0.6; } }
const RACHA = new THREE.Group(); OVO.add(RACHA); for (let i = 0; i < 4; i++) box(0.024, 0.004, 0.004, mat(null, 0x2a1a0a), -0.03 + i * 0.02, 0.11 + (i % 2 ? 0.008 : -0.004), 0.03, RACHA).rotation.z = i % 2 ? 0.6 : -0.6;
const G = criaBarriga(); const MINI = criaDoutorLowPoly({ jaleco: true }); MINI.scale.multiplyScalar(0.3); G.cena.add(MINI); MINI.traverse((o) => { if (o.isMesh) o.castShadow = true; });
function reset2() { MAIO.visible = false; MAIO.position.copy(MPOS); MAIO.rotation.set(0, 0.3, 0); VIL.position.y = 0; VIL.scale.setScalar(1); CARA.visible = false; BOCAV.scale.y = 1; BAC.forEach((b) => (b.visible = false));
  OVO.visible = false; MINI.visible = false; DR.scale.setScalar(DRs); if (VO.userData.RL?.nuvem) VO.userData.RL.nuvem.visible = false; }
const DRs = DR.scale.x;
const PL = [
  // ===== PLANO 0: começa NO MEIO da ação: o leite encostando no bigode e o CHINELO DA VÓ GIRANDO NO AR vindo pro copo =====
  [0, T.s1[0], Q, (t, s) => { quadroQuintal(Q, t * 0.4, {});
    ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, RJ0, { cabeca: [0.25, 0, 0] }); const J = JU.userData.J; J.coluna.rotation.x += 0.22;   // pescoço de tartaruga indo pro copo
    if (t > P0) { J.ombroe.rotation.z += 0.35; J.ombrod.rotation.z -= 0.35; }                                                    // ombros até a orelha
    bracoBeber(JU, 1); copoNaMao(JU, "d", 0.35); copoNaBoca(JU, 0.5); MANGAm.visible = true; mangaNaMao(JU, "e");
    if (t < P0) cara(JU, "alivio", t, false, 1.2); else cara(JU, "choque", t, false, 1.5);
    vo(t, [["parado", 0]], P.porta.x, P.porta.z + 0.6, 0); const JV = VO.userData.J; JV.ombrod.rotation.set(-1.7, 0, -0.2); JV.cotd.rotation.set(-0.2, 0, 0); JV.coluna.rotation.x += 0.25; cara(VO, "bravo", t, false, 1.5);
    const alvo = COPO.getWorldPosition(V3()); chineloVoando(0.3 + 0.5 * (t / T.s1[0]), alvo, t * 0.5);
    if (t < P0) { const h = cabeca(JU); const n = frente(JU); const sd = V3(n.z, 0, -n.x); mira(h.clone().addScaledVector(n, 0.55).addScaledVector(sd, 0.32).add(V3(0, -0.1, 0)), h.clone().addScaledVector(n, 0.08).add(V3(0, -0.12, 0)), 44, s, 0.5); }
    else { const k = ease(clamp((t - P0) / 0.12)); const c = CHI.position.clone(); const d = alvo.clone().sub(c).normalize(); const sd = V3(d.z, 0, -d.x).normalize();
      mira(c.clone().addScaledVector(d, lerp(2.2, 1.5, k)).addScaledVector(sd, 0.3).add(V3(0, 0.1, 0)), c.clone().lerp(cabeca(VO), 0.1), 46, s, 5 * Math.exp(-(t - P0) * 4)); meme(0.4); } }],
  // ===== s1 (CORAL): o doutor DANÇA bate-cabeça emo: "Manga com leite..." =====
  [T.s1[0], S1B, D, (t, s) => { quadroSalaEmo(D, t); danca(t, T.s1[0]); apresenta(t, s, 2.4, 2.0, 0.12, 40, 0, 0.12); }],
  // POV de DENTRO DO COPO: a boca amarela chegando (olho de peixe)
  [S1B, S1C, Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, RJ0, { cabeca: [0.2 + Math.sin(t * 9.6) * 0.1, 0, 0] }); bracoBeber(JU, 1); copoNaMao(JU, "d", 0.6); copoNaBoca(JU, 1); COPO.visible = false;
    cara(JU, "careta_meme", t, false, 1.3); const h = cabeca(JU); mira(h.clone().addScaledVector(frente(JU), lerp(0.42, 0.3, s / (S1C - S1B))).add(V3(0, -0.07, 0)), h.clone().add(V3(0, -0.05, 0)), 64, s, 1.2); pos.fin.uniforms.barril.value = 0.5; sonho(0.5); }],
  // FLASH-FORWARD (0,4 s, P&B): o Jurandir caído no chão do lado da mesa... (é o susto falso)
  [S1C, S1D, Q, (t, s) => { quadroQuintal(Q, S1C, {}); ju(t, [["desmaiar", 0, { desde: 9, segure: true }]], NAMESA.x + 0.2, NAMESA.z + 0.3, -1.2); cara(JU, "sono", 0, false, 1);
    COPO.position.set(NAMESA.x + 0.55, 0.03, NAMESA.z + 0.55); COPO.rotation.set(Math.PI / 2, 0, 0.5); COPO.userData.nivel(0);
    mira(V3(NAMESA.x + 1.4, 1.9, NAMESA.z + 2.0), V3(NAMESA.x + 0.1, 0.2, NAMESA.z + 0.2), 50, s, 3); pb(1); pos.fin.uniforms.flash.value = Math.max(0, 1 - s * 8) * 0.8; pos.fin.uniforms.vhs.value = 1.3; }],
  // "...MATAAA?" — o doutor dançando de novo, câmera girando
  [S1D, T.n1[0], D, (t, s) => { quadroSalaEmo(D, t); danca(t, T.s1[0]); apresenta(t, s, 2.9, 2.6, -0.05, 40, -0.1, 0.0); pos.fin.uniforms.psico.value = 0.4; pos.bloom.strength = 0.6; }],
  // ===== n1: "Não mente." (aponta pra câmera, desconfiado) / "Sua vó também jurava." =====
  [T.n1[0], N1A, D, (t, s) => { quadroSalaEmo(D, t); anima(DR, [["apontar", T.n1[0] - 0.2]], t); apresenta(t, s, 2.2, 1.9, 0.1, 38, 0, 0.35); }],
  [N1A, MIC, D, (t, s) => { quadroSalaEmo(D, t); doutorFala(t, N1A, ["sim", "falando"]); apresenta(t, s, 2.5, 2.3, -0.1, 38, 0, 0.35); }],
  // ===== v1 MEGAFONE: a vó pega o megafone e GRITA pulando na ponta dos pés a cada palavra (folhas voando) =====
  [MIC, PLA, Q, (t, s) => { quadroQuintal(Q, t, { vento: 1.6, corneta: 1 }); varal(false); vo(t, [["parado", 0]], P.porta.x, P.porta.z + 0.6, 0); const grita = t > T.v1[0];
    VO.position.y = grita ? Math.max(0, envS(t) - 0.3) * 0.06 : 0;
    const J = VO.userData.J; J.ombroe.rotation.set(-1.45, 0, 0.35); J.cote.rotation.set(-0.9, 0, 0); segura(VO, "e", MEGA, 0.04, 0, 0); MEGA.lookAt(cabeca(VO).add(V3(1.7, 0.1, 0.25))); MEGA.scale.setScalar(0.75);
    J.ombrod.rotation.set(-2.7, 0, -0.3 + Math.sin(t * 6) * 0.15); J.cotd.rotation.set(-0.6, 0, 0);    // o outro braço sacudindo pro alto
    cara(VO, grita ? "bravo" : "desconfiado", t, grita, 1.5);
    const h = cabeca(VO); const u = t - T.v1[0];
    if (!grita) mira(h.clone().add(V3(0.75, -0.1, 1.35)), h.clone().add(V3(0.22, 0.0, 0)), 46, s, 1);
    else mira(h.clone().add(V3(0.75, -0.1, lerp(1.35, 1.15, ease(clamp(u / 1.2))))), h.clone().add(V3(0.22, 0.02, 0)), 44, s, 1.0); }],
  // inserto: PLAFT! o chinelo bate no copo e o leite espirra em câmera lenta
  [PLA, PLB, Q, (t, s) => { quadroQuintal(Q, t, { vento: 2 }); ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, RJ0); bracoBeber(JU, 0.9); copoNaMao(JU, "d", 0.2); cara(JU, "choque", t, false, 1.6);
    const alvo = COPO.getWorldPosition(V3()); const n0 = frente(JU), sd0 = V3(n0.z, 0, -n0.x);
    if (t > T.plaft) { const w = (t - T.plaft) * 0.5; COPO.position.copy(alvo).addScaledVector(sd0, -0.9 * w).add(V3(0, 1.6 * w - 2.2 * w * w, 0)); COPO.rotation.set(w * 9, 0, w * 6); } const k = clamp((t - PLA) / 0.12); chineloVoando(lerp(0.85, 1.0, k), alvo, t * 0.4);
    const u = (t - T.plaft) * 0.35; respingo(u, alvo.clone().add(V3(0, 0.1, 0)));
    const n = frente(JU), sd = V3(n.z, 0, -n.x); mira(alvo.clone().addScaledVector(n, 1.15).addScaledVector(sd, -0.25).add(V3(0, 0.15, 0)), alvo.clone().addScaledVector(sd, -0.15).add(V3(0, 0.12, 0)), 42, s, t > T.plaft ? 1.2 * Math.exp(-(t - T.plaft) * 6) : 0.2);
    pos.fin.uniforms.flash.value = Math.max(0, 1 - Math.abs(t - T.plaft) * 14) * 0.25; }],
  [PLB, T.m1[0], Q, (t, s) => { quadroQuintal(Q, t, { vento: 1.6, corneta: 1 }); varal(false); vo(t, [["parado", 0]], P.porta.x, P.porta.z + 0.6, 0); VO.position.y = Math.max(0, envS(t) - 0.3) * 0.06;
    const J = VO.userData.J; J.ombroe.rotation.set(-1.45, 0, 0.35); J.cote.rotation.set(-0.9, 0, 0); segura(VO, "e", MEGA, 0.04, 0, 0); MEGA.lookAt(cabeca(VO).add(V3(1.7, 0.1, 0.25))); MEGA.scale.setScalar(0.75);
    J.ombrod.rotation.set(-2.7, 0, -0.3 + Math.sin(t * 6) * 0.15); J.cotd.rotation.set(-0.6, 0, 0); cara(VO, "bravo", t, true, 1.6);
    const h = cabeca(VO); mira(h.clone().add(V3(0.7, -0.12, 1.2)), h.clone().add(V3(0.22, 0.02, 0)), 46, s, 1.0); }],
  // ===== m1: o VIRA-LATA CARAMELO pula de susto com as 4 patas no ar: "É o quê?!" =====
  [T.m1[0], T.tututu, Q, (t, s) => { quadroQuintal(Q, t, { vento: 1.5 }); const C = Q.cachorro.userData; C.acorda(1); C.fala(abertura("m1", t)); C.olhos("arregalado", t);
    const pu = clamp(s / 0.55); Q.cachorro.position.y = Math.sin(Math.PI * pu) * 0.45; Q.cachorro.rotation.z = Math.sin(Math.PI * pu) * 0.25; C.rabo.rotation.set(0, 0, 0);
    const c = CACH0.clone().add(V3(0, 0.3, 0)); mira(c.clone().add(V3(0.3, 0.25, lerp(4.4, 3.5, ease(clamp(s / 0.12))))), c.clone().add(V3(0, 0.1 + Q.cachorro.position.y * 0.6, 0)), 44, s, 6 * (1 - seg(s, 0.25, 0.9))); meme(); pos.fin.uniforms.onda.value = 0.6; }, 1.05],
  // ===== v2 TELEFONE: a vó liga pro padre (cozinha, telefone de disco) — vista pela CÂMERA DE CELULAR =====
  [T.tututu, T.n2[0], K, (t, s) => { quadroCozinhaVo(K, t, { disca: clamp((t - T.tututu) / 0.5) }); corManga(pos, "cozinha");
    const p = K.P.voTelefone; vo(t, [["parado", 0]], p.pos.x, p.pos.z, -0.6, { cabeca: [0, Math.sin(t * 2) * 0.3, 0] }, VOk); VOk.position.y = 0;
    const J = VOk.userData.J; J.ombrod.rotation.set(-0.4, 0, -1.9); J.cotd.rotation.set(-2.3, 0, 0); segura(VOk, "d", FONE, 0.03, 0, 0); FONE.lookAt(cabeca(VOk));
    J.ombroe.rotation.set(-0.9, 0, 0.6 + Math.sin(t * 14) * 0.3); J.cote.rotation.set(-1.4, 0, 0);    // abanando com a mão (mão no peito no fim)
    cara(VOk, t > T.v2[0] ? "chorando" : "culpado", t, t > T.v2[0], 1.4); olhar(VOk, 0, 0.9);
    const z = 1 + 0.25 * Math.floor(clamp(s / 1.2) * 3) / 3;   // zoom digital em degraus
    deFrente(VOk, lerp(1.9, 1.4, ease(clamp(s / 2))), 0.15, 0.0, 44 / z, t, 1.8, -0.15); pos.fin.uniforms.niveis.value = 14; }],
  // ===== n2: DRONE do pé de manga até o Jurandir → frente; cartão; joinha com o braço todo esticado, barriga balançando =====
  [T.n2[0], N2A, Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["joinha", T.n2[0] + 0.3]], NAMESA.x, NAMESA.z, 0.15); JU.position.y = 0; cara(JU, "piscadinha", t, false, 1.5); MANGAm.visible = true; mangaNaMao(JU, "e");
    const h = cabeca(JU); voa(s, N2A - T.n2[0], [-3.0, 4.6, 0.6], [h.x + 0.4, h.y - 0.2, h.z + 3.2], [h.x, h.y - 0.6, h.z], [h.x, h.y - 0.75, h.z], 50, 0.6); }],
  [N2A, T.m2[0], Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["joinha", T.n2[0] + 0.3]], NAMESA.x, NAMESA.z, 0.15); JU.position.y = 0; cara(JU, "piscadinha", t, false, 1.5); MANGAm.visible = true; mangaNaMao(JU, "e");
    deFrente(JU, lerp(3.2, 2.9, ease(s / 1.5)), 0.2, -0.25, 42, t, 0.8, -0.7); }],
  // ===== m2: a GALINHA: "Six seven!" — asas alternadas (gesto do 67), câmera na altura dela =====
  [T.m2[0], T.n3[0], Q, (t, s) => { quadroQuintal(Q, t, { galinha: false, g67: 1 }); const G = Q.galinha; G.position.set(P.galinha67.x, 0, P.galinha67.z); G.rotation.set(0, 0, 0); { const q = clamp(s / 0.22); G.scale.setScalar(G0s * (q < 1 ? Math.sin(q * Math.PI * 0.5) * (1 + 0.35 * Math.sin(q * Math.PI)) : 1)); } G.userData.fala?.(abertura("m2", t));
    
    const [a, b, f] = Q.CAMS.galinha; mira(a.clone().lerp(b, 0.15 + 0.2 * ease(clamp((s - 0.1) / 0.2))), b.clone().add(V3(0, 0.08, 0)), f * lerp(1.3, 1, ease(clamp(s / 0.25))), s, 1.5); pos.fin.uniforms.flash.value = Math.max(0, 1 - s * 8) * 0.35; }],
  // ===== n3: WHIP PAN do galinheiro pro quintal aberto: Jurandir (mãos tremendo) e a vó de braços cruzados na porta, OS DOIS INTEIROS =====
  [T.n3[0], N3A, Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, 0.3); copoNaMao(JU, "d"); cara(JU, "culpado", t, false, 1.4);
    vo(t, [["bracos_cruzados", 0]], P.porta.x - 0.45, P.porta.z + 1.0, -0.3); cara(VO, "bravo", t, false, 1.4);
    const k = ease(clamp(s / (N3A - T.n3[0]))); mira(V3(-0.3, 1.3, 4.8), V3(4.8, 0.7, 3.8).lerp(V3(-0.4, 0.8, -1.8), k), 50, s, 0.8, 0); pos.fin.uniforms.whip.value = Math.sin(Math.PI * k) * 0.8; }],
  [N3A, T.k1[0], Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, 0.3); copoNaMao(JU, "d"); cara(JU, "culpado", t, false, 1.4);
    olhar(JU, Math.floor(s * 1.6) % 2 ? 0.9 : -0.6, Math.floor(s * 1.6) % 2 ? 0.1 : -0.5);
    vo(t, [["bracos_cruzados", 0]], P.porta.x - 0.45, P.porta.z + 1.0, -0.3); cara(VO, "bravo", t, false, 1.4);
    mira(V3(-0.3 + s * 0.06, 1.3, 4.8 - s * 0.12), V3(-0.4, 0.8, -1.8), 50, s, 0.6); }],
  // ===== k1: "Hoje eu misturo. Pela ciência!" — sobe na cadeira de fio, ergue o copo como taça (contra-plongée épico) =====
  [T.k1[0], T.n4[0], Q, (t, s) => { quadroQuintal(Q, t, {}); const p = P.emPeNaCadeira; ju(t, [["comemorar", T.k1[0] + 0.4]], p.x, p.z, P.assentoRot, {}); JU.position.y = p.y;
    copoNaMao(JU, "d"); cara(JU, "bravo", t, true, 1.0); olhar(JU, 0, 0.6);
    const h = cabeca(JU); mira(h.clone().add(V3(0.6, -1.7, 2.6)), h.clone().add(V3(0, -0.2, 0)), 56, s, 0.8); pos.bloom.strength = 1.0; }],
  // ===== n4: "Neste verão..." DOLLY ZOOM na cara do Jurandir virando o copo, câmera lenta =====
  [T.n4[0], N4A, Q, (t, s) => { quadroQuintal(Q, t * 0.3, {}); const k = ease(clamp(s / (N4A - T.n4[0])));
    ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, 0.15, { cabeca: [0.4 * k, 0, 0] }); JU.userData.J.coluna.rotation.x += INCL * 0.15 * k;     // inclina pra trás virando o copo
    bracoBeber(JU, 1); copoNaMao(JU, "d", lerp(0.4, 1.6, k)); copoNaBoca(JU, k); COPO.userData.nivel(lerp(0.8, 0.1, k)); cara(JU, "fazendo_forca", t, false, 1.2);
    const fov = lerp(30, 60, k);   // DOLLY ZOOM: abre o fov e aproxima a câmera na mesma proporção
    const h = cabeca(JU); const n = frente(JU); mira(h.clone().addScaledVector(n, 1.4 * Math.tan(THREE.MathUtils.degToRad(15)) / Math.tan(THREE.MathUtils.degToRad(fov / 2))), h, fov, s, 0.3); sonho(0.4); }],
  // a vó CAI DE JOELHOS em câmera lenta, braços pro céu; o caramelo esconde a cara
  [N4A, T.silencio[0], Q, (t, s) => { quadroQuintal(Q, t * 0.3, {}); vo(t, [["agachado", N4A]], P.porta.x, P.porta.z + 0.8, 0); const J = VO.userData.J;
    J.ombroe.rotation.set(-2.9, 0, 0.4); J.ombrod.rotation.set(-2.9, 0, -0.4); J.cote.rotation.set(0, 0, 0); J.cotd.rotation.set(0, 0, 0); cara(VO, "chorando", t, false, 1.6);
    const C = Q.cachorro.userData; C.acorda(0.2); C.olhos("fechado", t);
    const h = cabeca(VO); mira(h.clone().add(V3(-0.5, 0.1, 1.9)), h.clone().add(V3(0, -0.15, 0)), 48, s, 0.5); }],
  // ===== silêncio: CÂMERA DE SEGURANÇA (P&B, de cima): Jurandir duro feito estátua, copo vazio. Nada acontece. =====
  [T.silencio[0], T.k2[0], Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, 0.15); copoNaMao(JU, "d"); COPO.userData.nivel(0); cara(JU, "dor_de_barriga", t, false, 1.2);
    vo(t, [["agachado", 0]], P.porta.x, P.porta.z + 0.8, 0); cara(VO, "choque", t);
    mira(V3(0.9, 3.2, 3.8), V3(-0.9, 0.7, 0.3), 52, 0, 0); pb(1); pos.fin.uniforms.niveis.value = 12; pos.fin.uniforms.vhs.value = 1.0; }],
  // ===== k2: "Eu... tô vivo?" — abre um olho, depois o outro, apalpa a barriga e PULA DE ALEGRIA =====
  [T.k2[0], T.n5[0], Q, (t, s) => { quadroQuintal(Q, t, {}); const pula = t > K2A + 0.25;
    ju(t, pula ? [["pulo", K2A + 0.25]] : [["parado", 0]], NAMESA.x, NAMESA.z, 0.15); if (!pula) { copoNaMao(JU, "d"); COPO.userData.nivel(0); const J = JU.userData.J; J.ombroe.rotation.set(-0.5, 0, 0.3); J.cote.rotation.set(-1.3, 0, 0); }
    if (t < K2A) cara(JU, "desconfiado", t, true, 1.4); else { transicao(JU, "choque", "riso", t * 0.25, clamp((t - K2A) / 0.4)); lip(JU, t); limpa(JU); }
    deFrente(JU, lerp(1.3, 2.4, ease(clamp((t - K2A) / 0.3))), 0.08, -0.1, 40, t, 0.5, lerp(-0.05, -0.55, ease(clamp((t - K2A) / 0.3)))); }],
  // ===== n5: "Tá vivo." / "Nenhum estudo mostrou que a mistura faz mal." — lousa + carimbo MITO =====
  [T.n5[0], N5A, D, (t, s) => { quadroSalaEmo(D, t); doutorFala(t, T.n5[0], ["joinha", "falando"]); apresenta(t, s, 2.4, 2.2, 0.1, 38, 0, 0.35); }],
  [N5A, T.s2[0], D, (t, s) => { quadroSalaEmo(D, t); doutorFala(t, N5A, ["falando", "apontar"]); rostoDr(t); const q = D.quadro.position;
    const k = ease(clamp((t - T.carimbo + 0.1) / 0.15)); mira(V3(lerp(-0.3, -0.6, k), 1.3, lerp(3.0, 2.3, k)), V3(lerp(-0.35, -0.7, k), 1.2, -1.5), 42, s, 0.4 + 3 * Math.max(0, 1 - Math.abs(t - T.carimbo) * 5)); }],
  // ======================= 2ª METADE: A VIRADA DA MAIONESE =======================
  // s2 "É mito, vovó!" — doutor dançando | Jurandir dançando em volta da vó de braços cruzados (giro)
  [T.s2[0], S2A, D, (t, s) => { quadroSalaEmo(D, t); danca(t, T.s2[0]); apresenta(t, s, 2.6, 2.2, 0.1, 40, 0, 0.12); }],
  [S2A, T.n21[0], Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["dancinha", S2A - 0.5]], NAMESA.x, NAMESA.z, 0.4 + s * 0.8); cara(JU, "riso", t, false, 1.3);
    vo(t, [["bracos_cruzados", 0]], NAMESA.x + 1.1, NAMESA.z - 0.2, -0.2); cara(VO, "bravo", t, false, 1.5);
    const c = V3(NAMESA.x + 0.55, 0.85, NAMESA.z - 0.1), a = 0.25 + s * 0.9; mira(c.clone().add(V3(Math.sin(a) * 3.4, 0.35, Math.cos(a) * 3.4)), c, 48, s, 0.6); }],
  // n21: a vó emburrada vira a cabeça devagar → whip pan pra travessa de maionese suando no sol
  [T.n21[0], N21A, Q, (t, s) => { quadroQuintal(Q, t, {}); vo(t, [["bracos_cruzados", 0]], NAMESA.x + 1.1, NAMESA.z - 0.2, 0, { cabeca: [0, lerp(0.9, 0, ease(clamp(s / (N21A - T.n21[0])))), 0] }); cara(VO, "bravo", t, false, 1.6);
    const h = cabeca(VO); mira(h.clone().add(V3(0.1, -0.05, 1.05)), h.clone().add(V3(0, -0.05, 0)), 40, s, 0.5); }],
  [N21A, T.s5[0], Q, (t, s) => { quadroQuintal(Q, t, {}); MAIO.visible = true; const k = ease(clamp(s / (T.s5[0] - N21A)));
    mira(MPOS.clone().add(V3(lerp(1.5, 0.42, k), lerp(0.7, 0.22, k), lerp(1.5, 0.55, k))), MPOS.clone().add(V3(0, 0.08, 0)), 44, s, 0.4); pos.bloom.strength = 0.5; pos.fin.uniforms.whip.value = Math.max(0, 1 - s / 0.14); }],
  // s5 "Maionese no calor!" — a maionese ganha olhos e dentes e sobe como vilã (contra-plongée) | doutor dançando
  [T.s5[0], S5A, Q, (t, s) => { quadroQuintal(Q, t, {}); MAIO.visible = true; const k = ease(clamp(s / 0.5)); VIL.position.y = 0.25 * k; VIL.scale.setScalar(1 + 0.7 * k); CARA.visible = true;
    BOCAV.scale.y = 0.4 + abertura("s5", t) * 1.6; mira(MPOS.clone().add(V3(0.3, 0.0, 1.05)), MPOS.clone().add(V3(0, 0.3 * k + 0.1, 0)), 50, s, 0.6); pos.bloom.strength = 0.4; }, 0.8],
  [S5A, T.v4[0], D, (t, s) => { quadroSalaEmo(D, t); danca(t, T.s5[0]); apresenta(t, s, 2.4, 2.1, -0.1, 40, 0.05, 0.12); }],
  // v4 "Eu sabia!" — a vó pula apontando o chinelo pra maionese (crash zoom)
  [T.v4[0], T.n22[0], Q, (t, s) => { quadroQuintal(Q, t, {}); MAIO.visible = true; vo(t, [["parado", 0]], VOV.x, VOV.z, RVOV); VO.position.y = Math.sin(Math.PI * clamp(s / 0.45)) * 0.22; chineloErguido(VO, t);
    cara(VO, "bravo", t, true, 1.6); deFrente(VO, lerp(2.4, 1.4, ease(clamp(s / 0.12))), 0.2, -0.15, 46, t, 1, -0.2); }],
  // n22: macro na maionese — bactérias verdes dobrando (1 → 2 → 4 → 8 ...)
  [T.n22[0], T.n23[0], Q, (t, s) => { quadroQuintal(Q, t, {}); MAIO.visible = true; const n = Math.min(BAC.length, 2 ** Math.max(0, Math.min(6, Math.floor((s - 0.6) / 0.38))));
    BAC.forEach((b, i) => { b.visible = i < n; if (b.visible) { const born = 0.6 + Math.floor(Math.log2(i + 1)) * 0.38; b.scale.setScalar(clamp((s - born) / 0.12) * (1 + 0.15 * Math.sin(t * 4 + i))); } });
    mira(MPOS.clone().add(V3(0.15, lerp(0.55, 0.5, s / 3), lerp(0.62, 0.52, s / 3))), MPOS.clone().add(V3(0, 0.12, 0)), 30, s, 0.3); pos.bloom.strength = 0.3; }, 0.75],
  // n23: Jurandir correndo com a travessa pra dentro de casa (geladeira)
  [T.n23[0], T.n24[0], Q, (t, s) => { quadroQuintal(Q, t, {}); MAIO.visible = true; const k = clamp(s / (T.n24[0] - T.n23[0])); const x = lerp(NAMESA.x, P.porta.x, k), z = lerp(NAMESA.z, P.porta.z + 0.8, k);
    ju(t, [["correr", T.n23[0]]], x, z, Math.atan2(P.porta.x - NAMESA.x, P.porta.z + 0.8 - NAMESA.z)); segura(JU, "d", MAIO, 0.12, 0, -0.1); cara(JU, "choque", t, false, 1.4);
    mira(V3(x + 2.6, 1.25, z + 2.2), V3(x, 0.85, z), 48, s, 0.6); }],
  // n24: ovo cru de olhinho mau rachando ao lado da maionese caseira (plongée)
  [T.n24[0], T.n25[0], Q, (t, s) => { quadroQuintal(Q, t, {}); MAIO.visible = true; OVO.visible = true; RACHA.visible = s > 0.9; OVO.rotation.z = s > 0.9 ? Math.sin((s - 0.9) * 20) * 0.08 * Math.exp(-(s - 0.9) * 3) : 0;
    mira(OVOP.clone().add(V3(0.15, 0.5, 0.55)), OVOP.clone().add(V3(0, 0.07, 0)), 30, s, 0.3); pos.bloom.strength = 0.3; }, 0.75],
  // n25: GLUP — o doutor encolhe → dentro da barriga: doutorzinho de boa na manga-boia
  [T.n25[0], N25A, D, (t, s) => { quadroSalaEmo(D, t); doutorFala(t, T.n25[0], ["falando"]); const k = ease(clamp((s - 0.15) / 0.3)); apresenta(t, s, 1.6, 1.6, 0, 38, 0, 0.1); DR.scale.setScalar(lerp(1, 0.08, k)); }],
  [N25A, T.n26[0], G, (t, s) => { quadroBarriga(G, t, { boia: true, agita: 0.6 }); corManga(pos, "barriga"); MINI.visible = true; MINI.position.copy(G.boia.position).add(V3(0, 0.04, 0)); MINI.rotation.set(0, 0.25, 0);
    anima(MINI, [["sentado_chao", 0]], t); cara(MINI, "riso", t, true, 1.2); const [a, b, f] = G.CAMS.boia; mira(a.clone().lerp(b, 0.15 + 0.1 * clamp(s / 3)), b.clone().add(V3(0, 0.05, 0)), f, s, 0.4); }],
  // n26: "Boletim do intestino: abram as janelas." — Jurandir empina, a vó desconfiada ao lado
  [T.n26[0], T.pum, Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, 0.5); JU.userData.J.coluna.rotation.x += 0.55; cara(JU, "fazendo_forca", t, false, 1.6);
    vo(t, [["parado", 0]], NAMESA.x + 0.75, NAMESA.z + 0.35, -0.9); cara(VO, "desconfiado", t, false, 1.4);
    mira(V3(NAMESA.x + 0.4, 1.1, NAMESA.z + 4.3), V3(NAMESA.x + 0.4, 0.8, NAMESA.z), 46, s, 0.5); }],
  // PRRT: a nuvem verde entra na narina da vó (close extremo)
  [T.pum, T.v3[0], Q, (t, s) => { quadroQuintal(Q, t, {}); vo(t, [["parado", 0]], NAMESA.x + 0.75, NAMESA.z + 0.35, -0.9); cara(VO, "cheirando", t, false, 1.7);
    ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, 0.5); JU.userData.J.coluna.rotation.x += 0.55; nuvemNoNariz(Q.cena, VO, t, 0.55 * clamp(s / 0.3)); deFrente(VO, 0.85, 0.28, -0.05, 40, t, 0.4, -0.05); }],
  // v3 "Credo! Foi a manga!" — vó verde, olho lacrimejando, apontando a manga (crash zoom)
  [T.v3[0], T.n27[0], Q, (t, s) => { quadroQuintal(Q, t, {}); vo(t, [["apontar", T.v3[0] - 0.2]], NAMESA.x + 0.75, NAMESA.z + 0.35, -0.3); cara(VO, "nojo", t, true, 1.3);
    nuvemNoNariz(Q.cena, VO, t, 0.55 * (1 - clamp(s / 0.6))); deFrente(VO, lerp(2.2, 1.3, ease(clamp(s / 0.12))), 0.15, -0.1, 44, t, 0.8, -0.15); }],
  // n27: moral — Jurandir serve vitamina de manga pra vó, que aceita desconfiada
  [T.n27[0], T.s4[0], Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["parado", 0]], NAMESA.x, NAMESA.z, 0.9); copoNaMao(JU, "d", 0); const J = JU.userData.J; J.ombrod.rotation.set(-1.2, 0, -0.1); J.cotd.rotation.set(-0.3, 0, 0); cara(JU, "riso", t, false, 1.2);
    vo(t, [["pensando", T.n27[0]]], NAMESA.x + 1.05, NAMESA.z + 0.1, -1.0); cara(VO, s > 2 ? "riso" : "desconfiado", t, false, 1.3);
    const k = ease(clamp(s / 3)); mira(V3(NAMESA.x + 0.5, 1.1, NAMESA.z + lerp(4.3, 3.8, k)), V3(NAMESA.x + 0.5, 0.85, NAMESA.z), 46, s, 0.5); }],
  // s4 refrão "Manga com leite, Jurandir!" — todos dançando sob a mangueira (drone subindo) → doutor dançando (emenda no começo)
  [T.s4[0], S4A, Q, (t, s) => { quadroQuintal(Q, t, {}); ju(t, [["dancinha", T.s4[0]]], NAMESA.x, NAMESA.z, 0.3); cara(JU, "riso", t, false, 1.4);
    vo(t, [["samba", T.s4[0]]], NAMESA.x + 1.0, NAMESA.z + 0.1, -0.3); cara(VO, "riso", t, false, 1.3);
    const k = ease(clamp(s / (S4A - T.s4[0]))); mira(V3(NAMESA.x + 0.5, lerp(1.2, 3.6, k), NAMESA.z + lerp(4.0, 5.0, k)), V3(NAMESA.x + 0.5, 0.8, NAMESA.z), 50, s, 0.5); }],
  [S4A, T.fim + 1, D, (t, s) => { quadroSalaEmo(D, t); danca(t, T.s4[0]); apresenta(t, s, 2.4, 2.0, 0.12, 40, 0, 0.12); }],
];
const INICIO = {};

// ---------- sobreposições 2D (cada texto só vive DENTRO do seu plano) ----------
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 7; } g.putImageData(img, 0, 0); return c; });
let PLANO = [0, 0];
function sombraTxt(txt, x, y, px, esc, cor, d = 6) { textoPixel(ov, txt, x + d, y + d, px, esc, "#000"); textoPixel(ov, txt, x, y, px, esc, cor); }
function onoma(txt, x, y, px, esc, cor, t0, t, dur = 0.9, rot = 0) {
  if (t < t0 || t > t0 + dur || t0 < PLANO[0] - 0.05 || t >= PLANO[1]) return;
  const k = clamp((t - t0) / 0.08); const sc = lerp(1.8, 1, ease(k)) * (1 + Math.sin((t - t0) * 40) * 0.03);
  ov.save(); ov.translate(x, y); ov.rotate(rot); ov.scale(sc, sc); sombraTxt(txt, 0, 0, px, esc, cor); ov.restore();
}
function cartao(nome, sub, cor, t0, t, dur, y = 1440) {
  if (t < t0 || t > t0 + dur) return; const k = ease(clamp((t - t0) / 0.18)) * (1 - ease(clamp((t - t0 - dur + 0.15) / 0.15)));
  ov.save(); ov.translate(lerp(-W, 0, k), y); ov.rotate(-0.05);
  ov.fillStyle = "#111"; ov.fillRect(40, -20, 980, 250); ov.fillStyle = cor; ov.fillRect(60, -40, 980, 220);
  textoPixel(ov, nome, 540, -14, 14, 5.0, "#111"); if (sub) textoPixel(ov, sub, 540, 110, 12, 4.2, "#111"); ov.restore();
}
function palavraPorPalavra(pal, t, a, b, y, cores, esc = 6.4) {   // letreiro do canto: cada palavra entra no seu tempo
  if (t < a || t > b + 0.2) return; const n = pal.length; const b0 = 1 + Math.max(0, Math.sin(t * 9.6)) ** 6 * 0.06;
  pal.forEach((p, i) => { const ti = a + (b - a) * (i / n) * 0.85, tf = i + 1 < n ? a + (b - a) * ((i + 1) / n) * 0.85 : b + 0.2; if (t < ti || t >= tf) return; const k = ease(clamp((t - ti) / 0.08));
    ov.save(); ov.translate(W / 2, y); ov.scale(b0 * lerp(1.6, 1, k), b0 * lerp(1.6, 1, k)); sombraTxt(p, 0, 0, 18, esc, cores[i % cores.length]); ov.restore(); });
}
function celular(t) {   // moldura de vídeo de celular gravando (sem números na tela)
  ov.strokeStyle = "#ffffff"; ov.lineWidth = 8; const m = 70, l = 120;
  for (const [x, y, sx, sy] of [[m, m + 140, 1, 1], [W - m, m + 140, -1, 1], [m, H - m - 140, 1, -1], [W - m, H - m - 140, -1, -1]]) { ov.beginPath(); ov.moveTo(x, y + sy * l); ov.lineTo(x, y); ov.lineTo(x + sx * l, y); ov.stroke(); }
  if (Math.floor(t * 2) % 2) { ov.fillStyle = "#ff2020"; ov.beginPath(); ov.arc(150, 300, 20, 0, 7); ov.fill(); }
  textoPixel(ov, "REC", 190, 286, 10, 3.6, "#ffffff", "left");
}
function cctv(t) {
  ov.fillStyle = "rgba(0,0,0,0.25)"; for (let y = 0; y < H; y += 8) ov.fillRect(0, y, W, 3);
  
  if (Math.floor(t * 2) % 2) { ov.fillStyle = "#ff2020"; ov.beginPath(); ov.arc(W - 220, 266, 18, 0, 7); ov.fill(); } textoPixel(ov, "REC", W - 190, 250, 10, 3.6, "#ffffff", "left");
}
function letterbox(k) { const h = 260 * k; ov.fillStyle = "#000"; ov.fillRect(0, 0, W, h); ov.fillRect(0, H - h, W, h); }
function carimboMito(t, t0) {
  if (t < t0 - 0.05) return; const k = clamp((t - t0 + 0.05) / 0.1); const sc = lerp(3, 1, ease(k));
  ov.save(); ov.translate(W / 2, 1180); ov.rotate(-0.18); ov.scale(sc, sc); ov.globalAlpha = 0.92;
  ov.strokeStyle = "#e01818"; ov.lineWidth = 22; ov.strokeRect(-330, -130, 660, 260); textoPixel(ov, "MITO", 0, -100, 30, 7.6, "#e01818"); ov.restore(); ov.globalAlpha = 1;
}
// barra de vida estilo jogo PS1: "JURANDIR HP" — ??? → 50% (n1) → 10% (plaft) → 100% (level up no "Tô vivo?")
function barraHP(t) {
  const jan = [[T.hp50 - 0.3, T.hp50 + 1.4], [T.hp10 - 0.25, T.hp10 + 1.5], [T.levelup - 0.3, Math.min(T.levelup + 1.5, T.n5[0])]].find(([a, b]) => t >= a && t < b);
  if (!jan) return; const kin = ease(clamp((t - jan[0]) / 0.15)) * (1 - ease(clamp((t - jan[1] + 0.15) / 0.15)));
  ov.save(); ov.translate(0, lerp(-260, 0, kin));
  let v = 1, txt = "???", cor = "#ff3030";
  if (t >= T.hp50) { v = lerp(1, 0.5, clamp((t - T.hp50) / 0.25)); txt = Math.round(v * 100) + "%"; }
  if (t >= T.hp10) { v = lerp(0.5, 0.1, clamp((t - T.hp10) / 0.25)); txt = Math.round(v * 100) + "%"; }
  if (t >= T.levelup) { v = lerp(0.1, 1, clamp((t - T.levelup) / 0.35)); txt = Math.round(v * 100) + "%"; cor = "#50e040"; }
  const pisca = t < T.levelup && (t < T.hp50 || v < 0.2) && Math.floor(t * 6) % 2;
  const x = 140, y = 170, w = 640, h = 56;
  ov.fillStyle = "#000"; ov.fillRect(x - 8, y - 8, w + 16, h + 16); ov.fillStyle = "#3a1010"; ov.fillRect(x, y, w, h);
  ov.fillStyle = pisca ? "#ffffff" : cor; ov.fillRect(x, y, w * (t < T.hp50 ? 1 : v), h); ov.fillStyle = "rgba(255,255,255,0.35)"; ov.fillRect(x, y + 4, w * (t < T.hp50 ? 1 : v), 8);
  textoPixel(ov, "JURANDIR HP", x + 4, y + 74, 11, 4.2, "#000", "left"); textoPixel(ov, "JURANDIR HP", x, y + 70, 11, 4.2, "#ffffff", "left");
  textoPixel(ov, txt, x + w + 24, y + 2, 10, 3.8, "#000", "left"); textoPixel(ov, txt, x + w + 20, y - 2, 10, 3.8, cor, "left");
  ov.restore();
}
function overlay(t) {
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  // gancho: MANGA + LEITE = ?
  if (t < T.s1[0]) { const k = t < P0 ? 1 : 1 + Math.max(0, 1 - (t - P0) * 6) * 0.3; ov.save(); ov.translate(W / 2, 300); ov.scale(k, k); sombraTxt("MANGA + LEITE", 0, 0, 16, 6.2, "#ffc838"); sombraTxt("= ?", 0, 150, 22, 9, "#ffffff"); ov.restore(); }
  palavraPorPalavra(["MANGA", "COM LEITE...", "MATAAA?"], t, T.s1[0], T.s1[1], 330, ["#ffc838", "#ffffff", "#ff4040"], 8);
  onoma("NÃO MENTE.", W / 2, 1460, 18, 7.2, "#ffffff", T.n1[0] + 0.05, t, N1A - T.n1[0], -0.05);
  onoma("SUA VÓ TAMBÉM JURAVA", W / 2, 1460, 13, 5.0, "#ffc838", N1A + 0.1, t, MIC - N1A - 0.1, 0.03);
  if (t > T.v1[0] + 1.0 && t < T.m1[0] && !(t >= PLA && t < PLB)) { const tr = 0; sombraTxt("MATA!", W / 2 - tr, 400, 26, 9.5, "#ff3030", 8); }
  onoma("É O QUÊ?!", W / 2, 1450, 18, 8, "#ffc838", T.m1[0], t, T.tututu - T.m1[0] + 0.2, -0.05);
  if (t > T.tututu && t < T.n2[0]) { celular(t); onoma("LIGANDO PRO PADRE...", W / 2, 1520, 12, 4.4, "#ffffff", T.tututu + 0.1, t, T.v2[0] + 0.35 - T.tututu - 0.1, 0.02);
    if (t > T.v2[0] + 0.4) { const k = ease(clamp((t - T.v2[0] - 0.4) / 0.12)); ov.save(); ov.translate(W / 2, 1380); ov.scale(lerp(1.6, 1, k), lerp(1.6, 1, k)); sombraTxt("ELE SOBREVIVE?", 0, 0, 16, 6.4, "#ffc838");
      ov.font = "120px sans-serif"; ov.textAlign = "center"; ov.fillText("👀", 0, 260); ov.restore(); } }
  
  onoma("PLAFT!", W / 2, 1380, 22, 9, "#ffffff", T.plaft, t, PLB - T.plaft, -0.08);
  cartao("SEU JURANDIR MANGUEIRA", "67 ANOS", "#ffc838", N2A + 0.05, t, T.m2[0] - N2A - 0.05);
  if (t > T.m2[0] && t < T.n3[0]) { const b = Math.floor(t * 8) % 2; sombraTxt("6", W / 2 - 200, 320 + (b ? -30 : 30), 40, 14, "#ffc838", 10); sombraTxt("7", W / 2 + 200, 320 + (b ? 30 : -30), 40, 14, "#ff9a1a", 10); }
  onoma("NUNCA MISTUROU", W / 2, 1480, 14, 5.6, "#ffffff", N3A + 0.2, t, T.k1[0] - N3A - 0.2, -0.04);
  onoma("+1000 DE AURA", W / 2, 330, 16, 6.4, "#ffc838", T.k1[0] + 0.5, t, T.n4[0] - T.k1[0] - 0.5, 0.04);
  if (t > T.n4[0] && t < T.silencio[0]) { letterbox(ease(clamp((t - T.n4[0]) / 0.3))); if (t < N4A + 0.6) textoPixel(ov, "NESTE VERÃO...", W / 2, 1720, 12, 4.4, "#f6f1e2"); }
  if (t > T.silencio[0] && t < T.k2[0]) cctv(t);
  onoma("TÔ VIVO?", W / 2, 1460, 22, 8.6, "#ffffff", K2A, t, T.n5[0] - K2A + 0.05, -0.05);
  onoma("TÁ VIVO.", W / 2, 1450, 18, 6.6, "#8ae040", T.n5[0] + 0.05, t, N5A - T.n5[0], 0.03);
  if (t > N5A + 0.1 && t < T.carimbo - 0.05) { sombraTxt("NENHUM ESTUDO", W / 2, 1400, 13, 5.6, "#ffffff"); sombraTxt("MOSTROU QUE", W / 2, 1510, 13, 5.6, "#ffffff"); sombraTxt("FAZ MAL", W / 2, 1630, 18, 8, "#ffc838"); }
  if (T.carimbo && t >= T.carimbo - 0.05 && t < T.s2[0] + 0.1) carimboMito(t, T.carimbo);
  palavraPorPalavra(["É MITO,", "VOVÓ!"], t, T.s2[0], T.s2[1], 330, ["#ffc838", "#8ae040"], 8);
  onoma("O PERIGO DA CEIA É...", W / 2, 1450, 13, 5.4, "#ffffff", T.n21[1] - 1.3, t, 1.4, -0.03);
  palavraPorPalavra(["MAIONESE", "NO CALOR!"], t, T.s5[0], T.s5[1], 330, ["#fff1a8", "#ff4040"], 8);
  onoma("EU SABIA!", W / 2, 1450, 22, 8.6, "#ffc838", T.v4[0], t, T.n22[0] - T.v4[0], -0.05);
  if (t > T.n22[0] + 0.5 && t < T.n23[0]) { sombraTxt("BACTÉRIA", W / 2, 1400, 16, 6.6, "#8ae040"); sombraTxt("x2 A CADA 20 MIN", W / 2, 1530, 13, 5.2, "#ffffff"); }
  onoma("MÁX. 2 H FORA", W / 2, 1450, 16, 6.6, "#ffffff", T.n23[0] + 0.2, t, em("n23", 0.55) - T.n23[0] - 0.2, -0.03);
  onoma("CALORZÃO: 1 H", W / 2, 1450, 16, 6.6, "#ff9a1a", em("n23", 0.55), t, T.n24[0] - em("n23", 0.55), 0.03);
  onoma("OVO CRU", W / 2, 1450, 18, 7.4, "#ffffff", T.n24[0] + 0.2, t, em("n24", 0.5) - T.n24[0] - 0.2, -0.03);
  onoma("SALMONELA!", W / 2, 1450, 18, 7.4, "#ff4040", em("n24", 0.5), t, T.n25[0] - em("n24", 0.5), 0.03);
  onoma("GLUP!", W / 2, 1450, 22, 8.6, "#ffffff", T.n25[0] + 0.05, t, N25A - T.n25[0], -0.05);
  onoma("PIRIRI?", W / 2, 1450, 18, 7.4, "#ffc838", em("n25", 0.45), t, em("n25", 0.72) - em("n25", 0.45), -0.03);
  onoma("PODE SER LACTOSE", W / 2, 1450, 14, 5.8, "#ffffff", em("n25", 0.72), t, T.n26[0] - em("n25", 0.72), 0.03);
  cartao("BOLETIM DO INTESTINO", "ABRAM AS JANELAS", "#8ae040", T.n26[0] + 0.1, t, T.pum - T.n26[0] - 0.1);
  onoma("PRRT!", W / 2, 1450, 24, 9.4, "#8ae040", T.pum, t, T.v3[0] - T.pum, -0.06);
  onoma("CREDO!", W / 2, 1450, 22, 8.6, "#8ae040", T.v3[0], t, T.n27[0] - T.v3[0], 0.05);
  onoma("MANGA + LEITE: PODE", W / 2, 1450, 13, 5.4, "#8ae040", T.n27[0] + 0.3, t, em("n27", 0.55) - T.n27[0] - 0.3, -0.03);
  onoma("MAIONESE NO SOL: NÃO", W / 2, 1450, 13, 5.4, "#ff4040", em("n27", 0.55), t, T.s4[0] - em("n27", 0.55), 0.03);
  palavraPorPalavra(["MANGA", "COM LEITE,", "JURANDIR!"], t, T.s4[0], T.s4[1], 330, ["#ffc838", "#ffffff", "#8ae040"], 8);
  barraHP(t);
  const f = 0;   // começa direto na pergunta e termina emendando no começo (loop)
  if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
}

window.__seek = async (t) => {
  const i = PL.findIndex((p) => t >= p[0] && t < p[1]); const pl = PL[i < 0 ? PL.length - 1 : i];
  PLANO = [pl[0], pl[1]];
  const Cn = pl[2];
  reset(); SHOT = t - pl[0];
  if (Cn === D) corManga(pos, "quintal");
  pl[3](t, t - pl[0]);
  for (const c of T.cortes) if (t >= c && t < c + 0.14) pos.fin.uniforms.whip.value = Math.max(pos.fin.uniforms.whip.value, 1 - (t - c) / 0.14);
  pos.fin.uniforms.tempo.value = t;
  Q.rostoL.position.copy(cam.position).add(V3(0.2, 0.3, 0)); K.rostoL.position.copy(cam.position).add(V3(0.2, 0.3, 0)); D.rostoL.position.copy(cam.position).add(V3(0.3, 0.3, 0));
  limpo(Cn);
  r.toneMappingExposure = pl[4] ?? 1.0;
  pos.render(Cn.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
