// "E SE O KEVIN VOMITASSE NO OCEANO ATLÂNTICO?" — Ciência Emo (série E SE...?).
// Formato: abertura no espaço (Kevin GIGANTE sentado na Lua-sofá vomitando no Atlântico, pergunta CANTADA no 0,0 s) →
// tour explicativo por lugares (1 consequência por lugar) → volta ao espaço no meio e no fim (loop).
// Identidade própria (não é cópia da referência): etiqueta de lugar = PLACA VERDE DE RODOVIA suspensa que cai balançando;
// legenda = CAIXA DE DIÁLOGO de RPG de PS1 (borda pixelada, retrato pixel de quem fala, palavra por palavra, números em verde-vômito).
// Roteiro: projeto/equipe/roteiro/roteiro_vomito.md · cenários: projeto/equipe/cenario/atlantico.js · tempos: cena/dados.js (mix.py).
import * as THREE from "three";
import { W, H, lerp, ease, clamp, rng, textoPixel, padraoLiso, tex, mat, box, cyl, esfera } from "../../ps1b/src/motor.js";
import { fecharMao, segura } from "../../ps1b/src/boneco.js";
import { criaPos } from "./pos.js";
import { criaLua, quadroLua, criaEstacao, quadroEstacao, criaJangada, quadroJangada, criaSargacos, quadroSargacos, criaNoronha, quadroNoronha,
  criaPlataforma, quadroPlataforma, criaLajeSP, quadroLajeSP, corAtl } from "../../equipe/cenario/atlantico.js";
import { expressao, transicao, falar, EXPRESSOES } from "../../equipe/rosto/rostolowpoly.js";
import { carregaAnimacoes, poseSeq, aplicaPose } from "../../equipe/anim/anima.js";
import { criaKevin, criaFlip, criaPescador, criaRosilene, criaAstronauta, criaBalde } from "./elenco.js";
import { T, QUEM, LIPS, PAL } from "../cena/dados.js";

padraoLiso(true);
const DUR = T.fim, RW = W / 2, RH = H / 2;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping;
const pos = criaPos(r, RW, RH, { bloom: 0.4, raio: 0.5, limiar: 0.78 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.02, 900);
const ov = document.getElementById("ov").getContext("2d");
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- caretas novas do Kevin (exageradas) ----------
const tr = (t, f, a) => a * Math.sin(t * f);
EXPRESSOES.estufado = (t) => ({ ab: [1.75, 1.75], olhoEsc: [1.45, 1.45], pup: 0.55, infla: 1.7, boch: 1.7 + tr(t, 21, 0.1), abre: 0, bico: 0.45, larg: 0.8, verde: 1.1, lagrima: 0.9, suor: 0.8,
  sAlt: [1.0, 1.0], rugaTesta: 0.8, esc: 1.05 + tr(t, 17, 0.015), escX: 1.14, rz: tr(t, 23, 0.04) });
EXPRESSOES.golfando = (t) => ({ ab: [0.12, 0.55], py: 2.0, inf: [0.6, 0.3], esprem: 0.7, franze: 1.2, rugaTesta: 1.2, sAlt: [-0.6, -0.3], sAng: [-0.5, -0.5], abre: 1.45, larg: 1.25,
  dentes: 1, dentesInf: 0.8, lingua: 1.1, verde: 1.3, suor: 1, lagrima: 1, rx: -0.25, esc: 1.06, escX: 1.08, rz: tr(t, 31, 0.05) });
EXPRESSOES.ressaca = (t) => ({ ab: [0.32, 0.5], inf: [0.65, 0.55], px: 0.3, py: -0.2, sAlt: [-0.2, 0.3], abre: 0.12, sorriso: -0.5, torto: 0.5, verde: 0.7, ranho: 1, suor: 0.4, rx: 0.08 + tr(t, 1.2, 0.04) });
EXPRESSOES.enjoado = (t) => ({ ab: [0.55, 0.45], inf: [0.4, 0.5], py: -0.4, abre: 0.05, bico: 0.2, sorriso: -0.7, verde: 1.3, boch: 0.5 + 0.3 * Math.max(0, Math.sin(t * 2.2)), suor: 0.7, ranho: 0.8, rugaTesta: 0.6 });
EXPRESSOES.delirio = (t) => ({ ab: [1.3, 1.3], olhoEsc: [1.3, 1.3], espiral: 1, abre: 0.8, sorriso: 1, lingua: 1, linguaLado: 0.8, blush: 1, rz: tr(t, 3, 0.15) });

// ---------- cenários ----------
const L = criaLua(), E = criaEstacao(), J = criaJangada(), S = criaSargacos(), N = criaNoronha(), PF = criaPlataforma(), LJ = criaLajeSP();
const KV = criaKevin(); L.cena.add(KV); const KS = 1.4;   // Kevin GRANDÃO em cima da Lua
const KE = criaKevin(); E.cena.add(KE);            // o mesmo Kevin, pendurado na estação
const AST = criaAstronauta(); E.cena.add(AST); const BALDE = criaBalde(); E.cena.add(BALDE);
const FLIP = criaFlip(); E.cena.add(FLIP);
const PESC = criaPescador(); J.jang.add(PESC);
const ROS = criaRosilene(); LJ.cena.add(ROS);
// escova de dentes (s3)
const ESCOVA = new THREE.Group(); L.cena.add(ESCOVA); box(0.018, 0.2, 0.018, mat(null, 0x30c0ff), 0, 0, 0, ESCOVA); box(0.024, 0.05, 0.03, mat(null, 0xffffff), 0, 0.11, 0.012, ESCOVA);
await carregaAnimacoes({ so: ["robo", "ual", "gsk", "kk_geral", "kk_sim", "kk_mov", "kk_mov2", "kk_esp", "kk_ferr", "kq_bracos"] });   // SÓ fontes CC0 (sem Mixamo)

// ---------- MANCHA ORGÂNICA na Terra (troca a capa esférica em anéis por uma mancha irregular pintada na textura) ----------
function manchaOrganica(terra) {
  const U = terra.userData, rr = U.r; U.mancha.visible = false;
  const cv = document.createElement("canvas"); cv.width = 512; cv.height = 256; const g = cv.getContext("2d");
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearFilter;
  const capa = new THREE.Mesh(new THREE.SphereGeometry(rr * 1.008, 48, 24), new THREE.MeshLambertMaterial({ map: t, transparent: true, emissive: 0x1a2a04, depthWrite: false }));
  terra.add(capa); capa.renderOrder = 2;
  // mesma projeção da textura da Terra (SphereGeometry: u = lon, v = lat)
  const C = (lon, lat) => [(lon + 180) / 360 * 512, (90 - lat) / 180 * 256];
  const R = rng(4242); const BL = Array.from({ length: 70 }, () => { const a = R() * 6.28, d = Math.sqrt(R()); return { a, d, s: 0.35 + R() * 0.65, w: 0.6 + R() * 0.8 }; });
  let ult = -1;
  U.setMancha = (k) => {
    k = Math.round(k * 60) / 60; if (k === ult) return; ult = k; g.clearRect(0, 0, 512, 256); capa.visible = k > 0.001; if (!capa.visible) return;
    const [cx, cy] = C(-30, 8); const raio = 10 + k * 62;
    for (const b of BL) { const dd = b.d * raio * (0.6 + 0.4 * Math.sin(b.a * 3 + 1)); const x = cx + Math.cos(b.a) * dd * 1.3, y = cy + Math.sin(b.a) * dd * 0.75;
      const rb = (4 + b.s * 14) * Math.min(1, k * 2.5);
      // só no mar (aproximação: entre as costas da América do Sul e da África)
      g.fillStyle = b.s > 0.8 ? "rgba(230,214,40,0.95)" : "rgba(120,220,20,0.95)"; g.beginPath(); g.ellipse(x, y, rb * b.w * 1.2, rb * 0.7, b.a, 0, 7); g.fill(); }
    g.globalCompositeOperation = "destination-out";
    // recorta os continentes (América do Sul/Norte, África/Europa) pra mancha ficar só na água
    const cont = [[[-80, 10], [-75, 11], [-62, 10], [-50, 0], [-35, -6], [-39, -15], [-48, -25], [-58, -35], [-65, -42], [-70, -54], [-74, -45], [-72, -30], [-70, -18], [-76, -12], [-81, -5]],
      [[-17, 21], [-10, 30], [-5, 35], [10, 37], [32, 31], [35, 28], [43, 12], [51, 12], [40, -5], [40, -15], [35, -25], [20, -35], [17, -28], [12, -15], [9, -2], [5, 5], [-8, 5], [-15, 10]],
      [[-165, 65], [-140, 70], [-95, 72], [-80, 62], [-62, 50], [-70, 43], [-80, 30], [-82, 25], [-97, 18], [-83, 9], [-80, 10], [-105, 22], [-118, 33], [-125, 45], [-135, 57], [-160, 58]],
      [[-10, 36], [-9, 43], [-2, 48], [-5, 58], [5, 62], [15, 70], [30, 70], [40, 65], [40, 45], [28, 41], [20, 40], [12, 44], [5, 43]]];
    g.fillStyle = "#000"; cont.forEach((pol) => { g.beginPath(); pol.forEach(([lo, la]) => g.lineTo(...C(lo, la))); g.fill(); });
    g.globalCompositeOperation = "source-over"; t.needsUpdate = true;
  };
  U.setMancha(0);
}
manchaOrganica(L.terra); manchaOrganica(E.terra);

// ---------- câmera ----------
const _h = new THREE.Vector3();
const cabeca = (bon) => { bon.updateMatrixWorld(true); const RL = bon.userData.RL; return (RL ? RL.cabeca : bon.userData.J.cab).getWorldPosition(_h).clone(); };
const naCab = (bon, x, y, z) => { bon.updateMatrixWorld(true); return bon.userData.RL.cabeca.localToWorld(V3(x, y, z)); };
const bocaMundo = (bon) => { bon.updateMatrixWorld(true); return bon.userData.RL.cabeca.localToWorld(V3(0, -0.62, 0.95)); };
let SHOT = 0;
const treme = (t, a = 1) => V3(Math.sin(t * 0.9) * 0.01 + Math.sin(t * 2.3) * 0.003, Math.sin(t * 1.1) * 0.008 + Math.sin(t * 2.9) * 0.002, 0).multiplyScalar(a);
function mira(p, alvo, fov, t, a = 1, rolo = 0) {
  const soco = 1 - 0.12 * Math.exp(-SHOT * 9);
  cam.fov = fov * soco; cam.updateProjectionMatrix(); cam.position.copy(p).add(treme(t, a)); cam.up.set(Math.sin(rolo), Math.cos(rolo), 0); cam.lookAt(alvo);
}
const CAM = (c, t, a = 1, rolo = 0) => mira(c[0], c[1], c[2], t, a, rolo);
function voaC(c0, c1, k, t, a = 1, rolo = 0) { k = ease(clamp(k)); mira(c0[0].clone().lerp(c1[0], k), c0[1].clone().lerp(c1[1], k), lerp(c0[2], c1[2], k), t, a, rolo); }
function orbita(centro, raio, ang, alt, fov, t, alvo = centro) { mira(centro.clone().add(V3(Math.sin(ang) * raio, alt, Math.cos(ang) * raio)), alvo, fov, t, 0.4); }
function limpa(bon) { const S = bon.userData.RL.S; S.pup = Math.max(0.25, S.pup); S.ab = S.ab.map((v) => Math.max(0, v)); if (S.olhoEsc) S.olhoEsc = S.olhoEsc.map((v) => Math.max(0.3, v)); S.abre = Math.max(0, S.abre); S.larg = Math.max(0.3, S.larg); bon.userData.RL.sujo = true; }

// ---------- LIP SYNC (Rhubarb Lip Sync 1.14, MIT) ----------
const BOCAS = { A: ["M", 0], B: ["I", 0.6], C: ["E", 0.9], D: ["A", 1], E: ["O", 0.9], F: ["U", 0.8], G: ["E", 0.3], H: ["A", 0.55], X: ["M", 0] };
function falaAtiva(voz, t) { for (const k in LIPS) if ((QUEM[k] === voz || k === voz) && t >= T[k][0] - 0.05 && t <= T[k][1] + 0.25) return k; return null; }
function bocaEm(k, t) {
  const Lc = LIPS[k]; let i = 0; while (i + 1 < Lc.length && Lc[i + 1][0] <= t) i++;
  if (t < Lc[0][0]) return BOCAS.X; const cur = BOCAS[Lc[i][1]] || BOCAS.X, ant = i > 0 ? BOCAS[Lc[i - 1][1]] || BOCAS.X : BOCAS.X;
  const q = clamp((t - Lc[i][0]) / 0.04); return [q < 0.5 ? ant[0] : cur[0], lerp(ant[1], cur[1], q)];
}
function lip(bon, t, voz) { const k = falaAtiva(voz, t); if (!k) return false; const [v, a] = bocaEm(k, t); falar(bon, a, v); return true; }
function abertura(id, t) { const k = falaAtiva(id, t); return k ? bocaEm(k, t)[1] : 0; }
// expressão: quem está FALANDO não treme (tempo da expressão anda devagar)
function cara(bon, nome, t, voz = null, k = 1) { const f = voz && falaAtiva(voz, t); expressao(bon, nome, f ? t * 0.25 : t, k); if (f) lip(bon, t, voz); limpa(bon); }
function caraT(bon, a, b, q, t, voz = null) { const f = voz && falaAtiva(voz, t); transicao(bon, a, b, f ? t * 0.25 : t, q); if (f) lip(bon, t, voz); limpa(bon); }
function anima(bon, seq, t, extra = {}) { aplicaPose(bon, poseSeq(seq, t), extra); }
const em = (k, f) => T[k][0] + (T[k][1] - T[k][0]) * f;

// ---------- Kevin na Lua-sofá ----------
function kevinSentado(t, curva = 0, cab = [0, 0, 0]) {
  KV.visible = true; KV.position.copy(L.P.sentado.pos); KV.rotation.set(0, L.P.sentado.rot, 0);
  anima(KV, [["sentado", 0]], t, { cabeca: cab });
  const Jk = KV.userData.J; KV.scale.setScalar(KS);
  KV.updateMatrixWorld(true); const hq = Jk.quadril.getWorldPosition(V3()); KV.position.add(L.P.sentado.pos.clone().add(V3(0, 0.05, -0.1)).sub(hq));   // quadril no assento da Lua-sofá
  Jk.coluna.rotation.x += curva; fecharMao(KV, 0.5);
  return Jk;
}
// debruçado vomitando: tronco em ondas (ânsia), mãos agarrando a borda da cratera
function kevinVomita(t, k = 1, anseia = 1) {
  const onda = Math.max(0, Math.sin(t * 7)) * 0.12 * anseia;
  const Jk = kevinSentado(t, (0.55 + onda) * k, [0.35 * k, 0, tr(t, 5, 0.05)]);
  Jk.ombroe.rotation.set(-0.7 * k, 0, 0.5 * k); Jk.ombrod.rotation.set(-0.7 * k, 0, -0.5 * k); Jk.cote.rotation.set(-0.6 * k, 0, 0); Jk.cotd.rotation.set(-0.6 * k, 0, 0);
  if (Jk.joelhoe) { Jk.joelhoe.rotation.x += Math.max(0, Math.sin(t * 7 + 1)) * 0.3 * anseia; Jk.joelhod.rotation.x += Math.max(0, Math.sin(t * 7 + 2.5)) * 0.3 * anseia; }   // pernas chutando o ar
  return Jk;
}
function luaQ(t, op) { quadroLua(L, t, op); }

// ---------- pescador ----------
function pesc(t, seq, extra = {}) { PESC.visible = true; PESC.position.copy(J.P.pescador.pos); PESC.rotation.set(0, J.P.pescador.rot, 0); anima(PESC, seq, t, extra); fecharMao(PESC, 0.6); }
const narizP = () => { PESC.updateMatrixWorld(true); return PESC.userData.RL.cabeca.localToWorld(V3(0, -0.2, 0.9)); };

// ---------- pós / reset ----------
function reset() {
  KV.visible = false; KE.visible = false; AST.visible = false; BALDE.visible = false; FLIP.visible = false; ESCOVA.visible = false; ROS.visible = false;
  PESC.userData.chapeu.position.set(0, 0.72, -0.02); PESC.userData.chapeu.rotation.set(0, 0, 0);
  [KV, KE].forEach((k) => { const m = k.userData.cabeloMats[0]; m.color.setHex(0x121014); });
}
function limpo() {   // [Thiago] tela limpa: VHS/aberração bem leves
  const u = pos.fin.uniforms;
  u.ca.value = Math.min(u.ca.value, 1.2); u.vhs.value = Math.min(u.vhs.value, 0.12); u.psico.value *= 0.2; u.onda.value *= 0.35;
  if (u.barril.value < 0.3) u.barril.value = Math.min(u.barril.value, 0.08); u.sat.value = Math.min(u.sat.value, 1.5); u.vin.value = Math.min(u.vin.value, 0.35);
}

// ---------- tempos dos planos ----------
const A1 = 0.38, A2 = em("s1", 0.5);                     // close extremo da bochecha → crash zoom pra trás → órbita da Terra
const N1A = em("n1", 0.5);
const N2A = em("n2", 0.35);                               // close na narina → plano médio
const N3A = em("n3", 0.55);
const N4A = em("n4", 0.45);                               // piscina (plongée) → macro na gota
const N6A = em("n6", 0.5);
const N8A = em("n8", 0.55);
const N10A = em("n10", 0.6);
const N11A = em("n11", 0.5);
const S3A = em("s3", 0.6);

// PL: [início, fim, cena, função(t, s), exposição?, modo de cor]
const PL = [
  // ===== 0,0 s: CLOSE EXTREMO no rosto estufado do Kevin (já começa no meio da ânsia) =====
  [0, A1, L, (t, s) => { luaQ(t, { vomito: 0, mancha: 0 }); kevinVomita(t, 0.6, 1.5); cara(KV, "estufado", t, null, 1.4);
    mira(naCab(KV, 0.6, -0.1, 4.6), naCab(KV, 0, -0.2, 0), 44, s, 0.8); }, 0.9, "espaco"],
  // crash zoom pra trás: BLÉÉ — o jato verde sai da boca e despenca até o Atlântico da Terra-bacia
  [A1, A2, L, (t, s) => { const Jk = kevinVomita(t, 1, 1.2); cara(KV, "golfando", t, null, 1.4);
    const de = bocaMundo(KV); luaQ(t, { vomito: clamp(s / 0.5), mancha: clamp((s - 0.4) / 2.5) * 0.5, de });
    const k = ease(clamp(s / 0.45)); const h = cabeca(KV);
    mira(h.clone().add(V3(lerp(0.4, 4.2, k), lerp(0.0, 0.8, k), lerp(0.9, 5.6, k))), h.clone().lerp(L.P.terra, lerp(0.05, 0.55, k)), lerp(44, 52, k), s, 0.6 + 2 * Math.exp(-s * 5)); void Jk; }, 0.9, "espaco"],
  // órbita: câmera gira em volta da Terra, o vômito caindo no Atlântico e a mancha se espalhando
  [A2, T.s1[1] + 0.06, L, (t, s) => { kevinVomita(t, 1, 0.8); cara(KV, "golfando", t, null, 1.3);
    const de = bocaMundo(KV); luaQ(t, { vomito: 1, mancha: 0.5 + clamp(s / 1.5) * 0.3, de });
    const tp = L.P.terra; orbita(tp, lerp(4.2, 3.1, ease(clamp(s / 1.4))), lerp(-0.9, 0.5, s / 1.4), lerp(1.8, 1.0, s / 1.4), 50, s, tp.clone().add(V3(0, 0.45, -0.3))); }, 0.9, "espaco"],
  // n1: perfil — Kevin limpa a boca na manga, cara de ressaca; o pastel de rodoviária flutua
  [T.s1[1] + 0.06, N1A, L, (t, s) => { luaQ(t, { vomito: 0, mancha: 0.8 }); const Jk = kevinSentado(t, -0.1, [0.05, 0.1, 0]);
    const q = clamp(s / 0.8); Jk.ombrod.rotation.set(-1.35 + Math.sin(t * 6) * 0.15 * (1 - q), 0.6, -0.5); Jk.cotd.rotation.set(-1.9, 0, 0); cara(KV, "ressaca", t, null, 1.3);
    const h = cabeca(KV); mira(h.clone().add(V3(2.6, -0.5, 0.9)), h.clone().add(V3(0, -0.7, 0.3)), 46, s, 0.5); }, 0.95, "espaco"],
  [N1A, T.k1[0], L, (t, s) => { luaQ(t, { vomito: 0, mancha: 0.8 }); kevinSentado(t, 0.1, [0.15, -0.2, 0]); caraT(KV, "ressaca", "enjoado", clamp(s / 0.8), t);
    const h = cabeca(KV); mira(h.clone().add(V3(-0.9, 0.2, 1.5)), L.P.pastel.clone().lerp(h, 0.5), 44, s, 0.5); }, 0.95, "espaco"],
  // k1 "BLÉÉ!": POV da Terra olhando pra cima — o jato vem na direção da câmera; tranco do corpo inteiro
  [T.k1[0], T.m1[0], L, (t, s) => { const Jk = kevinVomita(t, 1.15, 2); Jk.coluna.rotation.x += 0.15 * Math.max(0, Math.sin(s * 9)); cara(KV, "golfando", t, null, 1.5);
    const de = bocaMundo(KV); luaQ(t, { vomito: clamp(s / 0.25), mancha: 0.85, de });
    const p = L.terra.userData.pontoAtl(); mira(p.clone().add(V3(0.15, 0.35, 0.5)), de, 58, s, 1 + 3 * Math.exp(-s * 6), 0.15); }, 0.9, "espaco"],
  // ===== JANGADA · CEARÁ — m1 "É o quê?!": crash zoom no rosto do pescador, onda verde chegando, chapéu voa =====
  [T.m1[0], T.n2[0], J, (t, s) => { quadroJangada(J, t, { onda: lerp(0.35, 0.55, s), balanco: 0.5 });
    pesc(t, [["susto", T.m1[0]]]); cara(PESC, "choque", t, "m1", 1.5);
    const ch = PESC.userData.chapeu; ch.position.y = 0.72 + s * 2.2; ch.rotation.z = s * 6;
    const h = cabeca(PESC); const k = ease(clamp(s / 0.15)); mira(h.clone().add(V3(lerp(1.8, 0.55, k), 0.05, lerp(2.4, 0.75, k))), h, 40, s, 1.5); }, 1.0, "jangada"],
  // n2: a onda passa, nuvem de cheiro amarela entra no nariz: close extremo na narina → plano médio, olho revirando
  [T.n2[0], N2A, J, (t, s) => { pesc(t, [["farejar", T.n2[0]]]); const nz = narizP(); quadroJangada(J, t, { onda: 0.7, cheiro: clamp(s / 0.6), nariz: nz });
    cara(PESC, "cheirando", t, null, 1.5); const h = cabeca(PESC); mira(h.clone().add(V3(0.5, -0.06, 0.7)), h.clone().add(V3(0, -0.06, 0)), 38, s, 0.5); }, 1.0, "jangada"],
  [N2A, T.x1[0], J, (t, s) => { pesc(t, [["parado", 0]]); const Jp = PESC.userData.J; Jp.coluna.rotation.x -= 0.35 * ease(clamp(s / 1.2));
    const nz = narizP(); quadroJangada(J, t, { onda: 0.85, cheiro: 1, nariz: nz }); caraT(PESC, "cheirando", "nojo", clamp(s / 0.6), t); const RLs = PESC.userData.RL.S; RLs.py = 2.0; RLs.ab = [0.5, 0.45]; limpa(PESC);
    const h = cabeca(PESC); mira(naCab(PESC, 2.5, -2.5, 6.5), h.clone().add(V3(0, -0.35, 0)), 42, s, 0.6); }, 1.0, "jangada"],
  // x1 "Quem pediu macarronada?!": plongée de cima da vela; ele cai sentado, prato de macarrão aparece na mão (delírio)
  [T.x1[0], T.n3[0], J, (t, s) => { pesc(t, [["sentado_chao", 0]]); PESC.position.y -= 0.05; const Jp = PESC.userData.J; Jp.ombrod.rotation.set(-2.2, 0, -0.2); Jp.cotd.rotation.set(-0.3, 0, 0);
    PESC.updateMatrixWorld(true); const mao = Jp.maod ? Jp.maod.getWorldPosition(V3()) : cabeca(PESC).add(V3(0.3, 0.3, 0));
    quadroJangada(J, t, { onda: 1, cheiro: 0.3, macarrao: ease(clamp(s / 0.3)), maoMacarrao: mao.add(V3(0, 0.12, 0)), balanco: 1 }); cara(PESC, "delirio", t, "x1", 1.2);
    const h = cabeca(PESC); mira(h.clone().add(V3(0.6, 2.6, 1.2)), h.clone().add(V3(0, -0.4, 0)), 50, s, 0.8, 0.3); }, 1.0, "jangada"],
  // ===== MAR DOS SARGAÇOS — n3: travelling meio dentro meio fora d'água; enguias de terno vindo namorar =====
  [T.n3[0], N3A, S, (t, s) => { quadroSargacos(S, t, { gosma: 0 }); voaC(S.CAMS.superficie, S.CAMS.baixo, s / 1.2, s, 0.3); }, 0.95, "sargacos"],
  [N3A, T.x2[0], S, (t, s) => { quadroSargacos(S, t, { gosma: clamp(s / 1.2) * 0.8, buqueParado: true }); voaC(S.CAMS.baixo, S.CAMS.enguia, s / 1.5, s, 0.4); }, 0.95, "sargacos"],
  // x2 "...e acham isso?!": close da enguia, o buquê cai, gosma verde boiando
  [T.x2[0], T.n4[0], S, (t, s) => { quadroSargacos(S, t, { gosma: 1, buqueParado: true, buqueCai: s > 0.3 ? 1 : 0, fala: abertura("x2", t) }); CAM(S.CAMS.enguia, s, 1.2); }, 0.95, "sargacos"],
  // ===== FERNANDO DE NORONHA — n4: plongée da piscina natural → macro na gota; bolhas de bicarbonato cercam =====
  [T.n4[0], N4A, N, (t, s) => { quadroNoronha(N, t, { golfinhos: 0, gota: ease(clamp((s - 0.8) / 0.4)), neutraliza: 0 }); const c = N.CAMS.plongee; mira(c[0].clone().add(V3(0, -s * 0.5, 0)), c[1], c[2], s, 0.3); }, 0.8, "noronha"],
  [N4A, T.s2[0], N, (t, s) => { quadroNoronha(N, t, { golfinhos: 0, gota: 1, neutraliza: clamp((s - 0.6) / 1.2) }); voaC(N.CAMS.plongee, N.CAMS.gota, s / 0.6, s, 0.4); }, 0.8, "noronha"],
  // s2 "O mar é antiácido!" (coral): golfinhos-rotadores girando; câmera gira junto
  [T.s2[0], T.n5[0], N, (t, s) => { quadroNoronha(N, t, { golfinhos: 1, gota: 0 }); mira(V3(2.5, 1.2, -6.5), V3(0, 1.3, -16), 55, s, 0.4, Math.sin(s * 2.2) * 0.35); }, 0.8, "noronha"],
  // n5: tartaruga de óculos boiando, linha d'água; no fim, joinha
  [T.n5[0], T.n6[0], N, (t, s) => { quadroNoronha(N, t, { golfinhos: 0.5, joinha: ease(clamp((s - 1.6) / 0.3)) }); voaC([V3(4.2, 0.35, 6.5), V3(1.5, 0.0, 1.6), 42], [V3(3.0, 0.6, 4.6), V3(1.5, 0.0, 1.6), 40], s / 2.5, s, 0.3); }, 0.8, "noronha"],
  // ===== ESTAÇÃO ESPACIAL — n6: Kevin pendurado de ponta-cabeça no corrimão, astronauta segurando o balde; contador =====
  [T.n6[0], N6A, E, (t, s) => { quadroEstacao(E, t, { mancha: 0.85, contador: "600", rotulo: "QUINTILHÕES DE VÔMITOS" }); kevinPendurado(t, "enjoado"); astronauta(t);
    const c = E.CAMS.geral; mira(c[0].clone().lerp(E.CAMS.kevin[0], ease(clamp(s / 1.4)) * 0.6), c[1].clone().lerp(E.CAMS.kevin[1], 0.5), 46, s, 0.4, Math.PI * 0.08); }, 0.95, "espaco"],
  [N6A, T.n7[0], E, (t, s) => { quadroEstacao(E, t, { mancha: 0.85, contador: "600", rotulo: "QUINTILHÕES DE VÔMITOS" }); kevinPendurado(t, "enjoado"); astronauta(t); CAM(E.CAMS.placa, s, 0.4); }, 0.95, "espaco"],
  // n7: time-lapse — o contador dispara, o cabelo do Kevin fica branco, ele empalidece (a Terra continua azul)
  [T.n7[0], T.x4[0] - 0.5, E, (t, s) => { const q = clamp(s / (T.n7[1] - T.n7[0])); const anos = Math.floor(lerp(0, 20, q ** 2));
    quadroEstacao(E, t * (1 + q * 30), { mancha: 0.85, contador: anos + " TRI", rotulo: "ANOS VOMITANDO" }); kevinPendurado(t, "sono", q); astronauta(t);
    mira(naCab(KE, 1.5, -1.0, lerp(9, 7, q)), cabeca(KE).lerp(KE.position, 0.25), 44, s, 0.2); }, 0.95, "espaco"],
  // toque + x4 (TELEFONE): close no celular de flip tocando na mão do Kevin velhinho
  [T.x4[0] - 0.5, T.k2[0], E, (t, s) => { quadroEstacao(E, t, { mancha: 0.85, contador: "20 TRI", rotulo: "ANOS VOMITANDO" }); kevinPendurado(t, "choque", 1, true); astronauta(t);
    FLIP.updateMatrixWorld(true); const p = FLIP.getWorldPosition(V3()); const h = cabeca(KE); mira(naCab(KE, 2.0, -0.5, 6.5), p.clone().lerp(h, 0.5), 44, s, 0.6 + (s < 0.5 ? 1.5 * Math.sin(s * 60) * 0.3 : 0)); }, 0.95, "espaco"],
  // k2 "Tô sem fome.": crash zoom — Kevin jovem de novo, cara verde
  [T.k2[0], T.n8[0], E, (t, s) => { quadroEstacao(E, t, { mancha: 0.85, contador: "0", rotulo: "DIAS SEM VOMITAR" }); kevinPendurado(t, "enjoado", 0, true, "KEVIN"); astronauta(t);
    const k = ease(clamp(s / 0.15)); mira(naCab(KE, 0.4, 0, lerp(10, 5.2, k)), naCab(KE, 0, -0.1, 0), 42, s, 0.8, Math.PI); }, 0.95, "espaco"],
  // ===== BACIA DE CAMPOS — n8: drone circulando a plataforma ao entardecer, CO2 afundando =====
  [T.n8[0], N8A, PF, (t, s) => { quadroPlataforma(PF, t, { co2: 1 }); const c = PF.CAMS.drone; const a = s * 0.12; const p0 = c[0].clone().sub(c[1]); p0.applyAxisAngle(V3(0, 1, 0), a); mira(c[1].clone().add(p0), c[1], c[2], s, 0.3); }, 0.9, "campos"],
  [N8A, T.n9[0], PF, (t, s) => { quadroPlataforma(PF, t, { co2: 1 }); voaC(PF.CAMS.mar, [PF.CAMS.mar[0].clone().add(V3(0, -0.4, -1.5)), PF.CAMS.mar[1].clone().add(V3(0, -3, 0)), 50], s / 2.5, s, 0.3); }, 0.9, "campos"],
  // n9: fundo — corais perdendo a cor, concha afinando; câmera descendo devagar
  [T.n9[0], T.n10[0], PF, (t, s) => { quadroPlataforma(PF, t, { submerso: true, dissolve: clamp(s / 2.2) }); voaC(PF.CAMS.fundo, PF.CAMS.concha, s / 2.6, s, 0.2); }, 1.0, "campos"],
  // ===== LAJE · SÃO PAULO — n10: contra-plongée da laje, nuvem cinza-esverdeada vindo do mar =====
  [T.n10[0], N10A, LJ, (t, s) => { quadroLajeSP(LJ, t, { chuva: 0, evapora: 0 }); rosilene(t, [["parado", 0]], "desconfiado"); voaC(LJ.CAMS.contra, LJ.CAMS.horizonte, s / 2, s, 0.3); }, 0.95, "laje"],
  [N10A, T.x5[0], LJ, (t, s) => { quadroLajeSP(LJ, t, { chuva: 0, evapora: 0, vento: 1.8 }); rosilene(t, [["parado", 0]], "desconfiado"); CAM(LJ.CAMS.geral, s, 0.3); }, 0.95, "laje"],
  // x5 "Vai chover vômito?!": crash zoom + tremor; ela agarra a roupa do varal, bobes voando
  [T.x5[0], T.n11[0], LJ, (t, s) => { quadroLajeSP(LJ, t, { chuva: 0, evapora: 0, vento: 2.5 }); rosilene(t, [["susto", T.x5[0]]], "choque", "x5");
    const Jr = ROS.userData.J; Jr.ombrod.rotation.set(-2.6, 0, -0.3); Jr.ombroe.rotation.set(-2.5, 0, 0.3); ROS.userData.bobes.forEach((b, i) => { if (i % 3 === 0) b.position.y = 0.78 + s * (1.5 + i * 0.2); });
    const h = cabeca(ROS); const k = ease(clamp(s / 0.15)); mira(h.clone().add(V3(lerp(1.4, 0.5, k), 0.05, lerp(2.2, 0.8, k))), h, 40, s, 2.5); }, 0.95, "laje"],
  // n11: diagrama da evaporação (só gotinhas limpas sobem, a gosma verde fica) → chuva limpa na laje, ela sorri
  [T.n11[0], N11A, LJ, (t, s) => { quadroLajeSP(LJ, t, { chuva: 0, evapora: 1 }); voaC(LJ.CAMS.evapora0, LJ.CAMS.evapora1, s / 1.4, s, 0.2); }, 0.95, "laje"],
  [N11A, T.s3[0], LJ, (t, s) => { quadroLajeSP(LJ, t, { chuva: clamp(s / 0.4), evapora: 0 }); rosilene(t, [["parado", 0]], "riso"); const Jr = ROS.userData.J; Jr.ombrod.rotation.set(-1.2, 0, -0.4);
    CAM(LJ.CAMS.rosilene, s, 0.3); }, 0.95, "laje"],
  // ===== s3 "Lava a boca, Kevin!" (coral): Kevin na Lua escovando os dentes, espuma flutuando =====
  [T.s3[0], S3A, L, (t, s) => { const Jk = kevinSentado(t, 0, [0, 0, 0]); escovando(t, Jk); cara(KV, "riso", t, null, 1.1); const S0 = KV.userData.RL.S; S0.abre = 0.5; S0.dentes = 1; limpa(KV);
    luaQ(t, { espuma: 1, mancha: 0.8, de: bocaMundo(KV) }); mira(naCab(KV, 1.2, -0.8, 7.5), naCab(KV, 0.2, -0.6, 0), 44, s, 0.4); }, 0.95, "espaco"],
  [S3A, T.n12[0], LJ, (t, s) => { quadroLajeSP(LJ, t, { chuva: 1, evapora: 0 }); rosilene(t, [["dancinha", S3A]], "riso"); CAM(LJ.CAMS.geral, s, 0.3); }, 0.95, "laje"],
  // n12: dolly lento até o rosto; ele para de escovar e a bochecha começa a estufar de novo (emenda no 1º quadro: loop)
  [T.n12[0], DUR + 1, L, (t, s) => { const q = clamp(s / (DUR - T.n12[0])); const Jk = kevinSentado(t, 0.25 * q, [0.1 * q, 0, 0]); escovando(t, Jk, 1 - q);
    caraT(KV, "neutro", "estufado", clamp((q - 0.35) / 0.6), t); const S0 = KV.userData.RL.S; S0.px = 0; S0.py = 0; limpa(KV);
    luaQ(t, { espuma: 1 - q, mancha: 0.8, de: bocaMundo(KV) }); const h = cabeca(KV);
    void h; mira(naCab(KV, lerp(1.0, 0.6, q), lerp(-0.4, -0.1, q), lerp(10, 4.6, ease(q))), naCab(KV, 0, -0.2, 0), 44, s, 0.5); }, 0.9, "espaco"],
];

function kevinPendurado(t, expr, velho = 0, flip = false, voz = null) {
  KE.visible = true; const P = E.P.pendurado; KE.position.copy(P.pos); KE.rotation.set(0, 0.4, Math.PI);
  anima(KE, [["parado", 0]], t, { cabeca: [0.1, Math.sin(t * 0.8) * 0.2, 0] }); const Jk = KE.userData.J;
  Jk.ombroe.rotation.set(-0.3 + Math.sin(t * 1.1) * 0.25, 0, 0.6 + Math.sin(t * 0.9) * 0.2); Jk.ombrod.rotation.set(-0.3 + Math.sin(t * 1.3) * 0.25, 0, -0.6 - Math.sin(t * 0.8) * 0.2);   // braços soltos balançando
  KE.rotation.x = Math.sin(t * 0.7) * 0.12;
  const m = KE.userData.cabeloMats[0]; m.color.setHex(0x121014).lerp(new THREE.Color(0xf0f0f0), velho);
  if (flip) { Jk.ombrod.rotation.set(-2.4, 0, -0.5); Jk.cotd.rotation.set(-1.6, 0, 0); FLIP.visible = true; FLIP.scale.setScalar(2.2); segura(KE, "d", FLIP, 0.02, 0, 0); FLIP.userData.tampa.rotation.x = -2.6; FLIP.userData.tela.color.setHex(Math.floor(t * 6) % 2 ? 0x80e0ff : 0xffffff); }
  cara(KE, expr, t, voz, 1.3); const S0 = KE.userData.RL.S; S0.palido = velho * 1.2; S0.verde = Math.max(S0.verde, velho ? 0 : 0.8); S0.rugaTesta = Math.max(S0.rugaTesta, velho); limpa(KE);
}
function astronauta(t) {
  AST.visible = true; const h = cabeca(KE); AST.position.set(h.x + 0.95, h.y - 1.3, h.z + 0.1); AST.rotation.set(0.1, -1.4, 0.15 + Math.sin(t * 0.6) * 0.05);
  anima(AST, [["parado", 0]], t); const Ja = AST.userData.J; Ja.ombroe.rotation.set(-1.4, 0, 0.1); Ja.cote.rotation.set(-0.1, 0, 0); cara(AST, "nojo", t, null, 1.2);
  AST.updateMatrixWorld(true); BALDE.visible = true; BALDE.position.copy(h).add(V3(0.05, -0.4 + Math.sin(t * 0.9) * 0.03, 0));
}
function rosilene(t, seq, expr, voz = null) { ROS.visible = true; ROS.position.copy(LJ.P.rosilene.pos); ROS.rotation.set(0, LJ.P.rosilene.rot, 0); anima(ROS, seq, t); fecharMao(ROS, 0.6); cara(ROS, expr, t, voz, 1.3); }
function escovando(t, Jk, k = 1) {
  Jk.ombrod.rotation.set(-1.25, 0, -0.25); Jk.cotd.rotation.set(-2.0 + Math.sin(t * 22) * 0.18 * k, 0, 0);
  ESCOVA.visible = true; segura(KV, "d", ESCOVA, 0.02, 0, 0); ESCOVA.rotation.z += Math.PI / 2;
}

// =============================== SOBREPOSIÇÕES 2D ===============================
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1);
  for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 10; } g.putImageData(img, 0, 0); return c; });

// ---------- PLACA VERDE DE RODOVIA (etiqueta do lugar): cai do pórtico balançando a cada lugar novo ----------
const LUGARES = [[0.3, "ÓRBITA DA LUA", "ESPAÇO · 384.400 KM"], [T.m1[0], "JANGADA", "CEARÁ"], [T.n3[0], "MAR DOS SARGAÇOS", "ATLÂNTICO NORTE"], [T.n4[0], "FERNANDO DE NORONHA", "PERNAMBUCO"],
  [T.n6[0], "ESTAÇÃO ESPACIAL", "ÓRBITA · 400 KM"], [T.n8[0], "BACIA DE CAMPOS", "RIO DE JANEIRO"], [T.n10[0], "LAJE", "SÃO PAULO"], [T.s3[0], "ÓRBITA DA LUA", "ESPAÇO"], [S3A, "LAJE", "SÃO PAULO"], [T.n12[0], "ÓRBITA DA LUA", "ESPAÇO"]];
function placa(t) {
  let i = -1; for (let k = 0; k < LUGARES.length; k++) if (t >= LUGARES[k][0]) i = k; if (i < 0) return;
  const [t0, nome, sub] = LUGARES[i]; const s = t - t0;
  const desce = ease(clamp(s / 0.18)); const ang = Math.sin(s * 11) * 0.13 * Math.exp(-s * 3.2) * (s > 0.12 ? 1 : 0);
  const w = 820, h = 200, cx = W / 2, topo = lerp(-260, 130, desce);
  ov.save(); ov.translate(cx, topo - 130); ov.rotate(ang);
  // correntes/hastes do pórtico
  ov.fillStyle = "#6a7078"; ov.fillRect(-w / 2 + 70, -200, 16, 140); ov.fillRect(w / 2 - 86, -200, 16, 140);
  ov.translate(0, 130);
  ov.fillStyle = "rgba(0,0,0,0.45)"; ov.fillRect(-w / 2 + 12, 12, w, h);
  ov.fillStyle = "#0f7a3c"; ov.fillRect(-w / 2, 0, w, h);
  ov.fillStyle = "#ffffff"; const b = 8; ov.fillRect(-w / 2 + 12, 12, w - 24, b); ov.fillRect(-w / 2 + 12, h - 12 - b, w - 24, b); ov.fillRect(-w / 2 + 12, 12, b, h - 24); ov.fillRect(w / 2 - 12 - b, 12, b, h - 24);
  // seta pra cima (sinalização) à esquerda
  ov.fillStyle = "#ffffff"; ov.beginPath(); ov.moveTo(-w / 2 + 70, 52); ov.lineTo(-w / 2 + 104, 96); ov.lineTo(-w / 2 + 82, 96); ov.lineTo(-w / 2 + 82, 150); ov.lineTo(-w / 2 + 58, 150); ov.lineTo(-w / 2 + 58, 96); ov.lineTo(-w / 2 + 36, 96); ov.closePath(); ov.fill();
  const esc = nome.length > 16 ? 3.9 : 4.6;
  textoPixel(ov, nome, 40, 40, 13, esc, "#ffffff"); textoPixel(ov, sub, 40, 122, 10, 3.0, "#ffe48a");
  ov.restore();
}

// ---------- CAIXA DE DIÁLOGO de RPG de PS1 (legenda única) ----------
const QUEMFALA = { PT: "DR. EMO", KEVIN: "KEVIN" };
const NOMEDE = (k) => ({ m1: "PESCADOR", x1: "PESCADOR", x2: "ENGUIA", x4: "MÃE DO KEVIN", x5: "DONA ROSILENE" }[k] || QUEMFALA[QUEM[k]] || "???");
const RETRATO = (k) => ({ m1: "pescador", x1: "pescador", x2: "enguia", x4: "mae", x5: "rosilene" }[k] || (QUEM[k] === "KEVIN" ? "kevin" : "doutor"));
const NUM = /^(\d|dez$|mil$|quilômetros|um$|meio|seiscentos|quintilhões|vinte|trilhões|anos|ph$|8,2|8,1|segundo$)/i;
const FALAS = Object.keys(PAL).sort((a, b) => T[a][0] - T[b][0]);
// retratos pixel 16x16 desenhados por código
function retrato(g, tipo, boca, t) {
  const px = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(x, y, w, h); };
  const fundo = { doutor: "#3a1a5a", kevin: "#1a3a2a", pescador: "#1a5a7a", enguia: "#0a2a4a", mae: "#5a2a3a", rosilene: "#6a4a1a" }[tipo]; px(0, 0, 16, 16, fundo);
  if (tipo === "enguia") { px(2, 6, 12, 6, "#5a7a3a"); px(3, 7, 10, 4, "#7a9a4a"); px(9, 6, 3, 3, "#fff"); px(10, 7, 1, 1, "#000"); px(4, 12, 5, 2, "#222"); px(11, 10, 3, boca > 0.2 ? 2 : 1, "#300"); px(1, 3, 4, 3, "#c03050"); px(2, 2, 2, 1, "#40a040"); return; }
  if (tipo === "mae") { px(5, 2, 6, 12, "#2a2a34"); px(6, 3, 4, 5, "#80e0ff"); px(6, 9, 4, 4, "#555"); if (Math.floor(t * 8) % 2) { px(1, 4, 2, 1, "#ff0"); px(13, 4, 2, 1, "#ff0"); px(1, 10, 2, 1, "#ff0"); px(13, 10, 2, 1, "#ff0"); } return; }
  const pele = { doutor: "#e6dce2", kevin: "#e2c09e", pescador: "#b07046", rosilene: "#c89670" }[tipo];
  px(4, 4, 8, 10, pele); px(3, 6, 1, 4, pele); px(12, 6, 1, 4, pele);
  px(5, 8, 2, 2, "#fff"); px(9, 8, 2, 2, "#fff"); px(6, 9, 1, 1, "#111"); px(10, 9, 1, 1, "#111");
  const ab = clamp(boca); px(6, 12, 4, 1 + Math.round(ab * 2), ab > 0.15 ? "#5a1010" : "#7a3030");
  if (tipo === "doutor") { px(3, 2, 10, 4, "#141018"); px(8, 5, 5, 4, "#141018"); px(6, 2, 1, 3, "#8a30d0"); px(4, 7, 3, 1, "#3a1050"); }
  if (tipo === "kevin") { px(3, 2, 10, 4, "#121014"); px(4, 5, 5, 3, "#121014"); px(9, 2, 1, 4, "#8db82a"); px(10, 11, 1, 1, "#d03030"); px(5, 6, 0, 0, ""); px(11, 6, 1, 1, "#d03030"); px(7, 11, 1, 2, "#8db82a"); }
  if (tipo === "pescador") { px(1, 3, 14, 2, "#e0c070"); px(4, 1, 8, 2, "#e0c070"); px(4, 3, 8, 1, "#a02020"); px(5, 11, 6, 1, "#3a2a20"); }
  if (tipo === "rosilene") { px(3, 2, 10, 3, "#3c2418"); [[3, 1, "#ff70a0"], [6, 1, "#70c0ff"], [9, 1, "#ffe060"], [12, 2, "#90e070"]].forEach(([x, y, c]) => px(x, y, 2, 2, c)); px(6, 12, 4, 1, "#c83c50"); }
}
const RC = document.createElement("canvas"); RC.width = 16; RC.height = 16; const RG = RC.getContext("2d");
function borda(x, y, w, h) {   // borda pixelada dupla (branco + cinza) com cantos cortados
  ov.fillStyle = "#000"; ov.fillRect(x - 4, y - 4, w + 8, 4); ov.fillRect(x - 4, y + h, w + 8, 4); ov.fillRect(x - 4, y, 4, h); ov.fillRect(x + w, y, 4, h);
  ov.fillStyle = "#e8e8f0"; ov.fillRect(x, y, w, 6); ov.fillRect(x, y + h - 6, w, 6); ov.fillRect(x, y, 6, h); ov.fillRect(x + w - 6, y, 6, h);
  ov.fillStyle = "#8a8aa0"; ov.fillRect(x + 10, y + 10, w - 20, 4); ov.fillRect(x + 10, y + h - 14, w - 20, 4); ov.fillRect(x + 10, y + 10, 4, h - 20); ov.fillRect(x + w - 14, y + 10, 4, h - 20);
  ov.fillStyle = "#000"; for (const [cx, cy] of [[x, y], [x + w - 6, y], [x, y + h - 6], [x + w - 6, y + h - 6]]) ov.fillRect(cx, cy, 6, 6);
}
function dialogo(t) {
  let k = null; for (const f of FALAS) if (t >= T[f][0] - 0.02) k = f; if (!k) return;
  const prox = FALAS[FALAS.indexOf(k) + 1]; if (t > T[k][1] + 0.9 && (!prox || t < T[prox][0] - 0.02)) return;
  const entra = ease(clamp((t - T[k][0] + 0.02) / 0.1)), canto = QUEM[k] && k[0] === "s";
  const x = 40, y = 1390, w = W - 80, h = 330;
  ov.save(); ov.translate(0, (1 - entra) * 24);
  // fundo azul RPG em degradê
  const gr = ov.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, "rgba(28,40,130,0.94)"); gr.addColorStop(1, "rgba(8,12,50,0.94)"); ov.fillStyle = gr; ov.fillRect(x, y, w, h); borda(x, y, w, h);
  // retrato com moldura
  const ab = abertura(k, t) || (canto ? 0.6 + 0.4 * Math.sin(t * 12) : 0); RG.clearRect(0, 0, 16, 16); retrato(RG, RETRATO(k), ab, t);
  ov.imageSmoothingEnabled = false; borda(x + 26, y + 34, 220, 220); ov.drawImage(RC, x + 36, y + 44, 200, 200);
  // aba com o nome
  const nome = NOMEDE(k); const nw = nome.length * 30 + 60; ov.fillStyle = "#0a0f3a"; ov.fillRect(x + 20, y - 62, nw, 66); borda(x + 20, y - 62, nw, 66); textoPixel(ov, nome, x + 20 + nw / 2, y - 50, 10, 3.6, "#e0c830");
  // texto palavra por palavra (karaokê), números em verde-vômito, quebra em linhas; mostra a "página" atual (3 linhas)
  const pal = PAL[k]; const X0 = x + 280, LW = w - 330, ESC = 4.4, PX = 12, CW = PX * 0.64 * ESC, LH = 80;
  const linhas = [[]]; let lx = 0;
  pal.forEach(([tw, wd], i) => { const ww = (wd.length + 1) * CW; if (lx + ww - CW > LW && linhas[linhas.length - 1].length) { linhas.push([]); lx = 0; } linhas[linhas.length - 1].push(i); lx += ww; });
  let atual = 0; pal.forEach(([tw], i) => { if (t >= tw) atual = i; });
  const linhaAt = linhas.findIndex((l) => l.includes(atual)); const pg = Math.floor(Math.max(0, linhaAt) / 3);
  linhas.slice(pg * 3, pg * 3 + 3).forEach((l, li) => { let cx = X0; l.forEach((i) => { const [tw, wd] = pal[i]; const ww = (wd.length + 1) * CW;
    if (t >= tw) { const pop = 1 + 0.25 * (1 - ease(clamp((t - tw) / 0.1))); const n = NUM.test(wd.replace(/[^\wÀ-ú,]/g, "").replace(/,$/, ""));
      const cor = canto ? "#ffe48a" : n ? "#a8f03a" : "#ffffff"; const yy = y + 50 + li * LH;
      if (pop > 1.01) { ov.save(); ov.translate(cx, yy + 20); ov.scale(pop, pop); textoPixel(ov, wd, 0, -20, PX, ESC, cor, "left"); ov.restore(); } else textoPixel(ov, wd, cx, yy, PX, ESC, cor, "left");
      if (n) { ov.fillStyle = "#a8f03a"; ov.fillRect(cx, yy + 64, wd.length * CW * 0.95, 5); } }
    cx += ww; }); });
  if (canto) { textoPixel(ov, "♪", x + w - 60, y + h - 80, 12, 4, "#ffe48a"); }
  else if (t > T[k][1] && Math.floor(t * 4) % 2) { ov.fillStyle = "#ffffff"; ov.beginPath(); ov.moveTo(x + w - 70, y + h - 60); ov.lineTo(x + w - 40, y + h - 60); ov.lineTo(x + w - 55, y + h - 40); ov.fill(); }
  ov.restore();
}
// número grande (no máximo 1 por vez): pH do suco gástrico e pH do mar
function numeroGrande(t) {
  const N2 = [[em("n4", 0.05), em("n4", 0.45), "pH 1,5", "#e0c830"], [em("n8", 0.55), T.n8[1] + 0.2, "pH 8,2 → 8,1", "#a8f03a"]];
  for (const [a, b, txt, cor] of N2) if (t >= a && t < b) { const k = ease(clamp((t - a) / 0.12)); ov.save(); ov.translate(W / 2, 520); ov.scale(lerp(1.7, 1, k), lerp(1.7, 1, k));
    textoPixel(ov, txt, 8, 8, 18, 7, "#000"); textoPixel(ov, txt, 0, 0, 18, 7, cor); ov.restore(); }
}
function overlay(t) {
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  placa(t); numeroGrande(t); dialogo(t);
}

window.__seek = async (t) => {
  const i = PL.findIndex((p) => t >= p[0] && t < p[1]); const pl = PL[i < 0 ? PL.length - 1 : i];
  const Cn = pl[2];
  reset(); SHOT = t - pl[0];
  corAtl(pos, pl[5] || "espaco");
  pl[3](t, t - pl[0]);
  for (const c of T.cortes) if (t >= c && t < c + 0.14) pos.fin.uniforms.whip.value = Math.max(pos.fin.uniforms.whip.value, 1 - (t - c) / 0.14);
  pos.fin.uniforms.tempo.value = t;
  if (Cn.rostoL) Cn.rostoL.position.copy(cam.position).add(V3(0.2, 0.3, 0));
  limpo();
  r.toneMappingExposure = pl[4] ?? 1.0;
  pos.render(Cn.cena, cam);
  overlay(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
