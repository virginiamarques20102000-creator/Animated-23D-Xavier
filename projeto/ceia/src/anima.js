// anima.js v2 — animações PRONTAS (GLB de licença livre) + gestos FEITOS À MÃO, aplicados nos NOSSOS bonecos
// low poly (projeto/ps1b/src/boneco.js) sem mudar a aparência deles. Substitui projeto/xixi/src/anima.js:
// mesma API (carregaAnimacoes, poseSeq, poseClipe, aplicaPose, misturaPoses) e os nomes antigos continuam valendo.
//
// FONTES (arquivos em cena/anim/; licenças em equipe/anim/LICENCAS.md):
//   antigos  RobotExpressive.glb (CC0) — nomes antigos dos clipes Mixamo (removidos) viram apelidos CC0
//   ual:  UAL_Standard.glb        Quaternius, Universal Animation Library (CC0)        46 clipes
//   gsk:  GSK_Humanoid.glb        GameShipKit/Jaehyun Cho, Free 3D Game Animations (CC0) 40 clipes
//   kk:   KayKit_*.glb            Kay Lousberg, KayKit Character Animations 1.1 (CC0)  ~90 clipes
//   kq:   KQ_*.glb                KinemIQ (UAL retarget, CC0)                          1 clipe
//   mao:  gestos procedurais feitos aqui (tremer de frio, rir, farejar, vomitar, barriga, apontar, susto...)
// Cada clipe novo é chamado "prefixo:Nome" (ex.: "kk:Cheering", "gsk:strut-loop") e também por APELIDO em português
// (ex.: "comemorar", "malandro", "desmaiar"). Veja APELIDOS no fim do arquivo.
//
// Como funciona (retarget por DIREÇÃO): o esqueleto baixado toca o clipe no tempo pedido; de cada osso dos braços e
// pernas pegamos a direção (do osso até o próximo) e giramos o membro do nosso boneco pra apontar igual. Quadril,
// coluna e cabeça copiam a rotação relativa à pose de descanso. Funciona com qualquer esqueleto humano.
//
// Uso:  await carregaAnimacoes();                       // tudo (≈ 13 MB de GLB)
//       await carregaAnimacoes({ so: ["robo", "kk_sim"] }); // só algumas fontes (mais rápido)
//       aplicaPose(bon, poseSeq([["malandro", 0], ["comemorar", 2.0, { segure: true }]], t));
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const MAPA = {
  robo: { hips: "Hips", spine: "Torso", head: "Head", ua_e: "UpperArm.L", fa_e: "LowerArm.L", ha_e: "Palm2.L", ua_d: "UpperArm.R", fa_d: "LowerArm.R", ha_d: "Palm2.R",
    th_e: "UpperLeg.L", sh_e: "LowerLeg.L", ft_e: "Foot.L", th_d: "UpperLeg.R", sh_d: "LowerLeg.R", ft_d: "Foot.R" },
  mixamo: { hips: "mixamorig:Hips", spine: "mixamorig:Spine2", head: "mixamorig:Head", ua_e: "mixamorig:LeftArm", fa_e: "mixamorig:LeftForeArm", ha_e: "mixamorig:LeftHand",
    ua_d: "mixamorig:RightArm", fa_d: "mixamorig:RightForeArm", ha_d: "mixamorig:RightHand", th_e: "mixamorig:LeftUpLeg", sh_e: "mixamorig:LeftLeg", ft_e: "mixamorig:LeftFoot",
    th_d: "mixamorig:RightUpLeg", sh_d: "mixamorig:RightLeg", ft_d: "mixamorig:RightFoot" },
  // Quaternius UAL (Rigify, ossos DEF-)
  rigify: { hips: "DEF-hips", spine: "DEF-spine.003", head: "DEF-head", ua_e: "DEF-upper_arm.L", fa_e: "DEF-forearm.L", ha_e: "DEF-hand.L", ua_d: "DEF-upper_arm.R", fa_d: "DEF-forearm.R", ha_d: "DEF-hand.R",
    th_e: "DEF-thigh.L", sh_e: "DEF-shin.L", ft_e: "DEF-foot.L", th_d: "DEF-thigh.R", sh_d: "DEF-shin.R", ft_d: "DEF-foot.R" },
  // GameShipKit (nomes "humanoid" do Godot/VRM)
  humanoid: { hips: "Hips", spine: "Chest", head: "Head", ua_e: "LeftUpperArm", fa_e: "LeftLowerArm", ha_e: "LeftHand", ua_d: "RightUpperArm", fa_d: "RightLowerArm", ha_d: "RightHand",
    th_e: "LeftUpperLeg", sh_e: "LeftLowerLeg", ft_e: "LeftFoot", th_d: "RightUpperLeg", sh_d: "RightLowerLeg", ft_d: "RightFoot" },
  // KayKit Rig_Medium
  kaykit: { hips: "hips", spine: "chest", head: "head", ua_e: "upperarm.l", fa_e: "lowerarm.l", ha_e: "wrist.l", ua_d: "upperarm.r", fa_d: "lowerarm.r", ha_d: "wrist.r",
    th_e: "upperleg.l", sh_e: "lowerleg.l", ft_e: "foot.l", th_d: "upperleg.r", sh_d: "lowerleg.r", ft_d: "foot.r" },
  // KinemIQ (esqueleto estilo Unreal)
  unreal: { hips: "pelvis", spine: "spine_03", head: "Head", ua_e: "upperarm_l", fa_e: "lowerarm_l", ha_e: "hand_l", ua_d: "upperarm_r", fa_d: "lowerarm_r", ha_d: "hand_r",
    th_e: "thigh_l", sh_e: "calf_l", ft_e: "foot_l", th_d: "thigh_r", sh_d: "calf_r", ft_d: "foot_r" },
};
const KK = { bracos: 0.8, ik: true };   // ik: pernas por IK (o pé vai pro mesmo lugar, proporcional), pq a canela do chibi é curtinha
// id: [arquivo, mapa, prefixo, ajustes] — prefixo "" = nome do clipe sem prefixo (fontes antigas, compatibilidade)
const ARQ = {
  robo: ["anim/RobotExpressive.glb", "robo", ""],   // Xbot/Michelle (Mixamo) removidos: licença não deixa redistribuir
  ual: ["anim/UAL_Standard.glb", "rigify", "ual"], gsk: ["anim/GSK_Humanoid.glb", "humanoid", "gsk"],
  // KayKit é chibi (corpo largo, perna curta): braço pendurado fica ~60° aberto (KK fecha 0,8 rad quando está pra baixo)
  // e a canela curta dobra muito (KK refaz as pernas por IK)
  kk_geral: ["anim/KayKit_General.glb", "kaykit", "kk", KK], kk_sim: ["anim/KayKit_Simulation.glb", "kaykit", "kk", KK],
  kk_mov: ["anim/KayKit_MovementBasic.glb", "kaykit", "kk", KK], kk_mov2: ["anim/KayKit_MovementAdvanced.glb", "kaykit", "kk", KK],
  kk_esp: ["anim/KayKit_Special.glb", "kaykit", "kk", KK], kk_ferr: ["anim/KayKit_Tools.glb", "kaykit", "kk", KK],
  kq_bracos: ["anim/KQ_Bracos_Cruzados.glb", "unreal", "kq"],
};
const FONTES = {};          // nome do clipe -> fonte
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion();
const VIRA = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI);

export async function carregaAnimacoes(opc = {}) {
  const ld = new GLTFLoader();
  const ids = opc.so || Object.keys(ARQ);
  await Promise.all(ids.map(async (nome) => {
    const [arq, tipo, pre, aj = {}] = ARQ[nome];
    let g; try { g = await ld.loadAsync(arq); } catch (e) { if (opc.estrito) throw e; console.warn("anima: sem " + arq); return; }
    const root = g.scene; root.updateMatrixWorld(true);
    const ossos = {}; for (const soOsso of [true, false]) root.traverse((o) => { if (soOsso && !o.isBone) return; for (const n of [o.name, o.name.replace(/_\d+$/, "")]) if (!ossos[n]) ossos[n] = o; });   // GLB só de animação (sem skin) não tem Bone: usa os nós
    const m = {}; for (const [k, n] of Object.entries(MAPA[tipo])) { m[k] = ossos[n] || ossos[THREE.PropertyBinding.sanitizeNodeName(n)]; if (!m[k]) throw new Error(nome + ": osso " + n); }
    root.updateMatrixWorld(true);
    const rest = {}; for (const k of ["hips", "spine", "head"]) rest[k] = m[k].getWorldQuaternion(new THREE.Quaternion());
    const hipY = m.hips.getWorldPosition(new THREE.Vector3()).y, pe = m.ft_e.getWorldPosition(new THREE.Vector3()).y;
    const vira = m.ua_e.getWorldPosition(new THREE.Vector3()).x < 0;   // esqueleto de costas? (esquerda tem que ficar em +x)
    const mixer = new THREE.AnimationMixer(root); const acoes = {};
    // fontes novas usam "pés no chão" (altura do quadril sai das pernas); as antigas mantêm a conta de antes
    const f = { nome, root, m, rest, alt: hipY - pe, hipY, pe, vira, mixer, acoes, pes: !!pre, bracos: aj.bracos || 0,
      perna: aj.ik ? (m.th_e.getWorldPosition(new THREE.Vector3()).distanceTo(m.sh_e.getWorldPosition(new THREE.Vector3())) + m.sh_e.getWorldPosition(new THREE.Vector3()).distanceTo(m.ft_e.getWorldPosition(new THREE.Vector3()))) : 0 };
    for (const c of g.animations) {
      if (/^(T-Pose|A_TPose)$/.test(c.name)) continue;
      const a = mixer.clipAction(c); const nomes = pre ? [pre + ":" + c.name] : [c.name];
      for (const n of nomes) { acoes[n] = { a, dur: c.duration }; if (!FONTES[n]) FONTES[n] = f; }
    }
  }));
  return listaClipes();
}
export const listaClipes = () => [...Object.keys(FONTES), ...Object.keys(MAO), ...Object.keys(APELIDOS)];
export const duracao = (clipe) => { clipe = APELIDOS[clipe] ?? clipe; if (MAO[clipe]) return MAO[clipe].dur; const f = FONTES[clipe]; return f ? f.acoes[clipe].dur : 0; };

// pose (no referencial do personagem) do clipe no tempo t (em loop, a não ser que segure=true: para no fim)
function amostra(clipe, t, segure = false) {
  clipe = APELIDOS[clipe] ?? clipe;
  if (MAO[clipe]) return MAO[clipe].f(t, segure);
  const f = FONTES[clipe]; if (!f) throw new Error("clipe? " + clipe);
  const { a, dur } = f.acoes[clipe];
  for (const k in f.acoes) f.acoes[k].a.stop();
  a.reset(); a.play(); a.setEffectiveWeight(1);
  f.mixer.setTime(segure ? Math.min(t, dur - 0.001) : ((t % dur) + dur) % dur);
  f.root.updateMatrixWorld(true);
  const P = { q: {}, d: {} };
  for (const k of ["hips", "spine", "head"]) { f.m[k].getWorldQuaternion(_q); P.q[k] = _q.clone().multiply(_q2.copy(f.rest[k]).invert()); }
  const dir = (a, b) => f.m[b].getWorldPosition(_w).sub(f.m[a].getWorldPosition(_v)).normalize().clone();
  P.d.ua_e = dir("ua_e", "fa_e"); P.d.fa_e = dir("fa_e", "ha_e"); P.d.ua_d = dir("ua_d", "fa_d"); P.d.fa_d = dir("fa_d", "ha_d");
  P.d.th_e = dir("th_e", "sh_e"); P.d.sh_e = dir("sh_e", "ft_e"); P.d.th_d = dir("th_d", "sh_d"); P.d.sh_d = dir("sh_d", "ft_d");
  P.dy = (f.m.hips.getWorldPosition(_v).y - f.hipY) / f.alt;            // sobe/desce (pulo, sentar), em "alturas de perna"
  if (f.pes) {
    P.pe = Math.max(0, (Math.min(f.m.ft_e.getWorldPosition(_v).y, f.m.ft_d.getWorldPosition(_w).y) - f.pe) / f.alt);   // pé fora do chão (pulo)
    P.hs = (f.m.hips.getWorldPosition(_v).y - f.pe) / f.alt;               // altura do quadril (deitado, sentado no chão)
  }
  if (f.bracos) fechaBracos(P, f.bracos);
  if (f.perna) for (const l of ["e", "d"]) ikPerna(P, l, f.m["ft_" + l].getWorldPosition(new THREE.Vector3()).sub(f.m["th_" + l].getWorldPosition(_v)).divideScalar(f.perna));
  if (f.vira) {   // gira 180° (e troca esquerda/direita não precisa: a esquerda dele continua a esquerda dele)
    for (const k in P.q) P.q[k] = VIRA.clone().multiply(P.q[k]).multiply(VIRA.clone().invert());
    for (const k in P.d) P.d[k].applyQuaternion(VIRA);
  }
  return P;
}
// refaz a perna do NOSSO boneco por IK: T = do quadril até o pé, em "comprimentos de perna" da fonte
const L1 = 0.45, L2 = 0.445;
function ikPerna(P, l, T) {
  const d = Math.max(0.15, Math.min(L1 + L2 - 0.002, T.length() * (L1 + L2))); const t = T.clone().normalize();
  let n = P.d["th_" + l].clone().addScaledVector(t, -P.d["th_" + l].dot(t)); if (n.lengthSq() < 1e-4) n.set(0, 0, 1).addScaledVector(t, -t.z); n.normalize();   // joelho pro lado que a fonte dobra
  const c = Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))), sn = Math.sqrt(1 - c * c);
  const coxa = t.clone().multiplyScalar(c).addScaledVector(n, sn);
  P.d["th_" + l] = coxa; P.d["sh_" + l] = t.clone().multiplyScalar(d).addScaledVector(coxa, -L1).normalize();
}
// gira os braços pra perto do corpo (só quando estão pra baixo), no plano da frente do peito
function fechaBracos(P, ang) {
  const qs = P.q.spine, qi = qs.clone().invert();
  for (const [l, sx] of [["e", 1], ["d", -1]]) {
    const u = P.d["ua_" + l].clone().applyQuaternion(qi); const w = Math.max(0, Math.min(1, (-u.y + 0.3) / 0.6));
    const r = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), -sx * ang * w);
    for (const k of ["ua_", "fa_"]) P.d[k + l] = P.d[k + l].clone().applyQuaternion(qi).applyQuaternion(r).applyQuaternion(qs);
  }
}
function mistura(A, B, k) {
  if (k <= 0) return A; if (k >= 1) return B;
  const P = { q: {}, d: {}, dy: A.dy + (B.dy - A.dy) * k };
  if (A.pe != null && B.pe != null) { P.pe = A.pe + (B.pe - A.pe) * k; P.hs = A.hs == null || B.hs == null ? (A.hs ?? B.hs) : A.hs + (B.hs - A.hs) * k; }
  for (const n in A.q) P.q[n] = A.q[n].clone().slerp(B.q[n], k);
  for (const n in A.d) P.d[n] = A.d[n].clone().lerp(B.d[n], k).normalize();
  return P;
}
// sequência de clipes: [[clipe, inicio, {segure, vel, desde}], ...] — troca suave em 0,25 s
export function poseSeq(seq, t, transicao = 0.25) {
  let i = 0; for (let j = 0; j < seq.length; j++) if (t >= seq[j][1]) i = j;
  const s = (k) => { const [c, t0, o = {}] = seq[k]; return amostra(c, (t - t0) * (o.vel ?? 1) + (o.desde ?? 0), o.segure); };
  const atual = s(i); if (i === 0) return atual;
  const k = (t - seq[i][1]) / transicao; if (k >= 1) return atual;
  return mistura(s(i - 1), atual, k * k * (3 - 2 * k));
}
export const poseClipe = (clipe, t, o = {}) => amostra(clipe, t * (o.vel ?? 1) + (o.desde ?? 0), o.segure);
export const misturaPoses = mistura;

// aplica a pose no nosso boneco (boneco.js). extra: ajustes por cima (cabeça falando, olhar pra câmera...)
const BAIXO = new THREE.Vector3(0, -1, 0);
function travaGiro(P, max) {     // tira o giro do corpo em volta do eixo vertical (dança que dá a volta fica de frente)
  const f = V0.set(0, 0, 1).applyQuaternion(P.q.hips); const yaw = Math.atan2(f.x, f.z); const lim = Math.max(-max, Math.min(max, yaw));
  const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), lim - yaw);
  const R = { q: {}, d: {}, dy: P.dy, pe: P.pe, hs: P.hs }; for (const k in P.q) R.q[k] = q.clone().multiply(P.q[k]); for (const k in P.d) R.d[k] = P.d[k].clone().applyQuaternion(q); return R;
}
const V0 = new THREE.Vector3();
export function aplicaPose(bon, P, extra = {}) {
  const J = bon.userData.J; P = travaGiro(P, extra.giro ?? 0.35);
  const qh = P.q.hips, qs = P.q.spine, qhd = P.q.head;
  J.quadril.quaternion.copy(qh);
  J.coluna.quaternion.copy(qh.clone().invert().multiply(qs));
  J.pescoco.quaternion.copy(qs.clone().invert().multiply(qhd));
  { const ang = 2 * Math.acos(Math.min(1, Math.abs(J.pescoco.quaternion.w))); if (ang > 0.45) J.pescoco.quaternion.slerp(new THREE.Quaternion(), 1 - 0.45 / ang); }   // cabeça nunca entorta demais
  if (extra.cabeca) J.pescoco.quaternion.multiply(_q.setFromEuler(new THREE.Euler(...extra.cabeca)));
  if (P.pe != null) {   // pés no chão: altura do quadril = quanto as NOSSAS pernas alcançam (coxa 0,45 + canela 0,445 + sola)
    const alc = (l) => 0.45 * -P.d["th_" + l].y + 0.445 * -P.d["sh_" + l].y;
    const h = 0.055 + Math.max(alc("e"), alc("d")) + P.pe * 0.9;
    J.quadril.position.y = Math.max(h, P.hs != null ? 0.12 + P.hs * 0.83 : 0) + (extra.dy ?? 0);
  } else J.quadril.position.y = 0.95 + P.dy * 0.9 + (extra.dy ?? 0);
  const membro = (osso, pai, d) => { _v.copy(d).applyQuaternion(_q2.copy(pai).invert()); osso.quaternion.setFromUnitVectors(BAIXO, _v); return pai.clone().multiply(osso.quaternion); };
  for (const l of ["e", "d"]) {
    const qo = membro(J["ombro" + l], qs, P.d["ua_" + l]); membro(J["cot" + l], qo, P.d["fa_" + l]);
    J["pulso" + l].rotation.set(0, 0, 0);
    const qc = membro(J["coxa" + l], qh, P.d["th_" + l]); membro(J["joelho" + l], qc, P.d["sh_" + l]);
  }
}

// ======================= GESTOS FEITOS À MÃO (procedurais, sem arquivo) =======================
// Referencial do boneco: frente = +z, esquerda dele = +x, cima = +y. Direções dos braços são dadas no referencial
// do PEITO (giram junto quando ele se curva) e as das pernas no do PERSONAGEM (o chão não gira).
const Q = (x = 0, y = 0, z = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, "YXZ"));
const V = (x, y, z) => new THREE.Vector3(x, y, z).normalize();
const ruido = (t, hz, s = 0) => { const i = Math.floor(t * hz), fr = t * hz - i; const h = (n) => { const x = Math.sin((n + s * 37.1) * 127.1) * 43758.5; return (x - Math.floor(x)) * 2 - 1; }; return h(i) + (h(i + 1) - h(i)) * fr * fr * (3 - 2 * fr); };
const sm = (a, b, t) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
// monta a pose: c = { quadril:[x,y,z], peito:[x,y,z] (relativo ao quadril), cabeca:[x,y,z] (relativo ao peito), dy,
//   bracos: { ua_e, fa_e, ua_d, fa_d } (no peito), pernas: { th_e, sh_e, th_d, sh_d } (no personagem) }
const PERNA_RETA = { th_e: V(0.04, -1, 0), sh_e: V(0.02, -1, -0.02), th_d: V(-0.04, -1, 0), sh_d: V(-0.02, -1, -0.02) };
function monta(c) {
  const qh = Q(...(c.quadril || [0, 0, 0])); const qs = qh.clone().multiply(Q(...(c.peito || [0, 0, 0]))); const qhd = qs.clone().multiply(Q(...(c.cabeca || [0, 0, 0])));
  const P = { q: { hips: qh, spine: qs, head: qhd }, d: {}, dy: c.dy ?? 0, pe: Math.max(0, c.dy ?? 0) };
  const br = { ua_e: V(0.25, -1, 0), fa_e: V(0.1, -1, 0.15), ua_d: V(-0.25, -1, 0), fa_d: V(-0.1, -1, 0.15), ...(c.bracos || {}) };
  for (const k in br) P.d[k] = br[k].clone().normalize().applyQuaternion(qs);
  const pe = { ...PERNA_RETA, ...(c.pernas || {}) };
  for (const k in pe) P.d[k] = pe[k].clone().normalize();
  return P;
}
// joga por cima de uma pose baixada (ex.: pernas do "correr" + braços desesperados)
function sobre(P, c) {
  const R = { q: { ...P.q }, d: { ...P.d }, dy: P.dy, pe: P.pe, hs: P.hs };
  if (c.peito) { R.q.spine = P.q.spine.clone().multiply(Q(...c.peito)); R.q.head = R.q.spine.clone().multiply(P.q.spine.clone().invert().multiply(P.q.head)); }
  if (c.cabeca) R.q.head = R.q.spine.clone().multiply(Q(...c.cabeca));
  for (const k in c.bracos || {}) R.d[k] = c.bracos[k].clone().normalize().applyQuaternion(R.q.spine);
  if (c.dy != null) R.dy += c.dy;
  return R;
}
// mão na barriga (cotovelo pra fora, antebraço pra frente e pra dentro)
const MAO_BARRIGA = { ua_e: V(0.2, -0.85, 0.5), fa_e: V(-0.6, -0.3, 0.75), ua_d: V(-0.2, -0.85, 0.5), fa_d: V(0.6, -0.3, 0.75) };
const ABRACA = { ua_e: V(0.15, -0.85, 0.5), fa_e: V(-0.9, 0.15, 0.4), ua_d: V(-0.15, -0.88, 0.45), fa_d: V(0.9, 0.22, 0.35) };

const MAO = {
  // tremendo de frio: se abraça, joelhos juntos, corpo encolhido, treme rápido (bom com "BRRRR", dente batendo)
  "mao:tremer_frio": { dur: 2, f: (t) => { const a = 0.05, s = (k) => ruido(t, 22, k) * a;
    return monta({ quadril: [0.05 + s(1), s(2), s(3)], peito: [0.25 + s(4), s(5) * 2, s(6)], cabeca: [0.25 + s(7) * 1.5, s(8) * 2, 0], dy: -0.04 + s(9) * 0.3,
      bracos: { ua_e: ABRACA.ua_e.clone().add(new THREE.Vector3(s(10), s(11), 0)), fa_e: ABRACA.fa_e, ua_d: ABRACA.ua_d.clone().add(new THREE.Vector3(s(12), s(13), 0)), fa_d: ABRACA.fa_d },
      pernas: { th_e: V(-0.06, -1, 0.06), sh_e: V(0.05, -1, -0.08), th_d: V(0.06, -1, 0.06), sh_d: V(-0.05, -1, -0.08) } }); } },
  // rindo de se acabar: mão na barriga, corpo vai pra trás e pra frente em soquinhos ("KKKKK")
  "mao:rir": { dur: 1.6, f: (t) => { const k = Math.abs(Math.sin(t * Math.PI * 5)) * 0.18, sw = Math.sin(t * Math.PI * 1.25);
    return monta({ quadril: [0.05, 0, sw * 0.08], peito: [-0.15 + sw * 0.45 + k, 0, sw * 0.05], cabeca: [-0.35 + sw * 0.2 - k, 0, 0], dy: -0.03 - k * 0.1, bracos: MAO_BARRIGA,
      pernas: { th_e: V(0.12, -1, 0.12), sh_e: V(0.05, -1, -0.1), th_d: V(-0.12, -1, 0.12), sh_d: V(-0.05, -1, -0.1) } }); } },
  // farejando: inclina pra frente, nariz pra cima, fungadas rápidas e vira a cabeça procurando o cheiro (pum!)
  "mao:farejar": { dur: 2.4, f: (t) => { const fung = Math.max(0, Math.sin(t * Math.PI * 7)) ** 3 * 0.12, proc = Math.sin(t * Math.PI * 0.8) * 0.45;
    return monta({ quadril: [0.15, proc * 0.3, 0], peito: [0.35, proc * 0.4, 0], cabeca: [-0.55 - fung, proc * 0.6, proc * 0.15], dy: -0.02,
      bracos: { ua_e: V(0.25, -1, -0.35), fa_e: V(-0.3, -0.6, -0.4), ua_d: V(-0.25, -1, -0.35), fa_d: V(0.3, -0.6, -0.4) },   // mãos pra trás
      pernas: { th_e: V(0.06, -1, 0.15), sh_e: V(0.02, -1, -0.1), th_d: V(-0.06, -1, 0.1), sh_d: V(-0.02, -1, -0.12) } }); } },
  // vomitando: curva o corpo, uma mão no joelho, outra na barriga, ânsia em ondas (bom com "BLEARGH")
  "mao:vomitar": { dur: 1.8, f: (t) => { const ans = Math.max(0, Math.sin(t * Math.PI * 2 / 0.9)) ** 2;
    return monta({ quadril: [0.5 + ans * 0.15, 0, 0], peito: [0.35 + ans * 0.3, 0, 0], cabeca: [-0.35 - ans * 0.25, 0, 0], dy: -0.08 - ans * 0.03,
      bracos: { ua_e: V(0.25, -1, 0.75), fa_e: V(0.1, -1, 0.4), ua_d: MAO_BARRIGA.ua_d, fa_d: MAO_BARRIGA.fa_d },
      pernas: { th_e: V(0.1, -1, 0.3), sh_e: V(0.03, -1, -0.15), th_d: V(-0.1, -1, 0.2), sh_d: V(-0.03, -1, -0.2) } }); } },
  // dor de barriga: as duas mãos na barriga, encolhido, joelhos dobrados, balança de um lado pro outro
  "mao:barriga_doendo": { dur: 2, f: (t) => { const sw = Math.sin(t * Math.PI), tr = ruido(t, 10, 3) * 0.03;
    return monta({ quadril: [0.2, 0, sw * 0.08], peito: [0.45 + tr, sw * 0.1, 0], cabeca: [0.05, 0, -sw * 0.1], dy: -0.1, bracos: MAO_BARRIGA,
      pernas: { th_e: V(0.05 + sw * 0.05, -1, 0.35), sh_e: V(0.02, -1, -0.3), th_d: V(-0.05 + sw * 0.05, -1, 0.35), sh_d: V(-0.02, -1, -0.3) } }); } },
  // apontando pra câmera (mão direita), outra mão na cintura; o braço dá um "tchan" no começo
  "mao:apontar": { dur: 1.5, f: (t, seg) => { const k = sm(0, 0.25, t), bob = Math.sin(t * Math.PI * 2.5) * 0.04 * k;
    const ua = V(-0.25, -1, 0).lerp(V(-0.02, 0.12 + bob, 1), k), fa = V(-0.1, -1, 0.15).lerp(V(0.06, 0.14 + bob, 1), k);
    return monta({ quadril: [0, 0, 0], peito: [-0.05 * k, -0.08 * k, 0], cabeca: [0.05, 0.08 * k, 0.08 * k],
      bracos: { ua_e: V(0.85, -0.6, -0.15), fa_e: V(-0.55, -0.5, 0.2), ua_d: ua, fa_d: fa },
      pernas: { th_e: V(0.12, -1, 0), sh_e: V(0.05, -1, 0), th_d: V(-0.04, -1, 0.05), sh_d: V(-0.02, -1, -0.02) } }); } },
  // SUSTO: pulo pra cima com braços abertos e joelho dobrado, cai e fica travado em guarda tremendo
  "mao:susto": { dur: 1.5, f: (t) => { const sub = Math.sin(Math.min(1, t / 0.4) * Math.PI) * (t < 0.4 ? 1 : 0), k = sm(0, 0.08, t), tr = ruido(t, 18, 5) * 0.03 * sm(0.4, 0.6, t);
    return monta({ quadril: [-0.1 * k, 0, tr], peito: [-0.2 * k + tr, 0, 0], cabeca: [-0.15 * k, 0, 0], dy: sub * 0.35 - 0.06 * sm(0.35, 0.5, t),
      bracos: { ua_e: V(0.25, -1, 0).lerp(V(0.9, 0.55, 0.15), k), fa_e: V(0.1, -1, 0.15).lerp(V(0.3, 1, 0.2), k), ua_d: V(-0.25, -1, 0).lerp(V(-0.9, 0.55, 0.15), k), fa_d: V(-0.1, -1, 0.15).lerp(V(-0.3, 1, 0.2), k) },
      pernas: { th_e: V(0.2, -1, 0.3 * k), sh_e: V(0.1, -1, -0.5 * k), th_d: V(-0.2, -1, 0.1 * k), sh_d: V(-0.1, -1, -0.6 * k) } }); } },
  // correndo DESESPERADO: pernas do sprint + braços pro alto se debatendo
  "mao:correr_desesperado": { dur: 0.67, f: (t) => { const P = FONTES["ual:Sprint_Loop"] ? amostra("ual:Sprint_Loop", t) : amostra("Running", t); const s = Math.sin(t * Math.PI * 2 / 0.335);
    return sobre(P, { cabeca: [-0.25, 0, s * 0.15], bracos: { ua_e: V(0.7, 0.8 + s * 0.4, 0.2), fa_e: V(0.2 - s * 0.6, 1, 0.3), ua_d: V(-0.7, 0.8 - s * 0.4, 0.2), fa_d: V(-0.2 - s * 0.6, 1, 0.3) } }); } },
  // fazendo força sentado (no vaso!): pose sentada + punhos fechados na frente, tremendo
  "mao:fazer_forca": { dur: 2, f: (t) => { const P = FONTES["kk:Sit_Chair_Idle"] ? amostra("kk:Sit_Chair_Idle", 0.5) : amostra("Sitting", 0.5, true); const tr = ruido(t, 20, 7) * 0.05, aperta = 0.5 + 0.5 * Math.sin(t * Math.PI);
    return sobre(P, { peito: [0.25 * aperta + tr, 0, tr], cabeca: [0.15 + tr * 2, 0, 0], bracos: { ua_e: V(0.35, -0.7, 0.6), fa_e: V(-0.2, 0.15, 1), ua_d: V(-0.35, -0.7, 0.6), fa_d: V(0.2, 0.15, 1) } }); } },
  // passinho: pisadinha de lado com braço balançando (dancinha meme rápida)
  "mao:passinho": { dur: 1, f: (t) => { const s = Math.sin(t * Math.PI * 2), c = Math.cos(t * Math.PI * 2), b = Math.abs(Math.sin(t * Math.PI * 2));
    return monta({ quadril: [0, s * 0.15, s * 0.1], peito: [0.05, -s * 0.2, -s * 0.08], cabeca: [0, s * 0.15, s * 0.12], dy: -0.05 - b * 0.04,
      bracos: { ua_e: V(0.5, -0.6, 0.4 + s * 0.4), fa_e: V(0.1, 0.6 + s * 0.3, 1), ua_d: V(-0.5, -0.6, 0.4 - s * 0.4), fa_d: V(-0.1, 0.6 - s * 0.3, 1) },
      pernas: { th_e: V(0.25 + Math.max(0, s) * 0.35, -1, Math.max(0, s) * 0.3), sh_e: V(0.05, -1, -Math.max(0, s) * 0.6), th_d: V(-0.25 - Math.max(0, -s) * 0.35, -1, Math.max(0, -s) * 0.3), sh_d: V(-0.05, -1, -Math.max(0, -s) * 0.6) } }); } },
  // esfregando as mãos geladas / ansioso (as mãos se juntam na frente do peito)
  "mao:esfregar_maos": { dur: 1, f: (t) => { const s = Math.sin(t * Math.PI * 8) * 0.25;
    return monta({ peito: [0.15, 0, 0], cabeca: [0.2, 0, 0], dy: -0.02, bracos: { ua_e: V(0.25, -1, 0.35), fa_e: V(-0.75, 0.35 + s, 0.75), ua_d: V(-0.25, -1, 0.35), fa_d: V(0.75, 0.35 - s, 0.75) } }); } },
};

// apelidos em português → clipe (use direto em poseSeq: ["comemorar", t0])
export const APELIDOS = {
  // nomes antigos (clipes Mixamo removidos) → equivalentes CC0, para os filmes antigos continuarem funcionando
  agree: "Yes", headShake: "No", idle: "ual:Idle_Loop", run: "ual:Jog_Fwd_Loop", sad_pose: "gsk:tired-loop", sneak_pose: "kk:Sneaking", walk: "ual:Walk_Loop", SambaDance: "ual:Dance_Loop",
  // dancinhas / meme
  dancinha: "ual:Dance_Loop", dancinha2: "gsk:dance-loop", danca_robo: "Dance", samba: "ual:Dance_Loop", provocar: "kk:Skeletons_Taunt", provocar_longo: "kk:Skeletons_Taunt_Longer",
  passinho: "mao:passinho", comemorar: "kk:Cheering", comemorar2: "gsk:cheer-loop", joinha: "ThumbsUp", tchau: "kk:Waving", reverencia: "gsk:bow-loop",
  // andar / correr
  malandro: "gsk:strut-loop", andar_chique: "ual:Walk_Formal_Loop", marchar: "gsk:march-loop", cansado: "gsk:tired-loop", zumbi: "gsk:zombie-loop",
  sorrateiro: "kk:Sneaking", sorrateiro2: "gsk:sneak-loop", engatinhar: "kk:Crawling", andar_de_re: "kk:Walking_Backwards",
  correr: "ual:Sprint_Loop", correr_desesperado: "mao:correr_desesperado", nadar: "ual:Swim_Fwd_Loop", boiar: "ual:Swim_Idle_Loop", dirigir: "ual:Driving_Loop",
  // susto / cair / desmaiar
  susto: "mao:susto", tomar_tapa: "ual:Hit_Head", tomar_soco: "ual:Hit_Chest", levar_hit: "kk:Hit_A", pular_de_lado: "kk:Dodge_Left", esquivar: "gsk:dodge-loop",
  tonto: "gsk:dizzy-loop", cair_pra_tras: "gsk:knockdown", desmaiar: "kk:Death_A", desmaiar_lento: "kk:Death_B", morrer: "ual:Death01", caindo: "gsk:fall-loop",
  escorregar: "gsk:slide-loop", rolar: "ual:Roll", levantar_do_chao: "kk:Lie_StandUp", deitar: "kk:Lie_Down", deitado: "kk:Lie_Idle", levantar_da_cama: "kk:Lie_StandUp",
  ressuscitar: "kk:Skeletons_Death_Resurrect", brotar_do_chao: "kk:Spawn_Ground",
  // corpo / nojo / frio
  tremer_frio: "mao:tremer_frio", rir: "mao:rir", farejar: "mao:farejar", vomitar: "mao:vomitar", barriga_doendo: "mao:barriga_doendo", apontar: "mao:apontar",
  esfregar_maos: "mao:esfregar_maos", fazer_forca: "mao:fazer_forca",
  // sentar
  sentar: "kk:Sit_Chair_Down", sentado: "kk:Sit_Chair_Idle", levantar: "kk:Sit_Chair_StandUp", sentar_chao: "kk:Sit_Floor_Down", sentado_chao: "kk:Sit_Floor_Idle", sentado_falando: "ual:Sitting_Talking_Loop",
  // conversa / atitude
  falando: "ual:Idle_Talking_Loop", bracos_cruzados: "kq:Idle_arms_folded_waiting", parado: "ual:Idle_Loop", sim: "Yes", nao: "No", pensando: "kk:Idle_B",
  // ações
  pegar_do_chao: "kk:PickUp", pegar_da_mesa: "ual:PickUp_Table", jogar: "kk:Throw", usar_item: "kk:Use_Item", mexer: "ual:Interact", empurrar: "ual:Push_Loop", consertar: "ual:Fixing_Kneeling",
  pulo: "kk:Jump_Full_Short", pulo_longo: "kk:Jump_Full_Long", agachado: "ual:Crouch_Idle_Loop", flexao: "kk:Push_Ups", abdominal: "kk:Sit_Ups", soco: "ual:Punch_Cross", chute: "gsk:kick-loop",
  cavar: "kk:Digging", martelar: "kk:Hammering", serrar: "kk:Sawing", pescar: "kk:Fishing_Idle", peixe_puxando: "kk:Fishing_Struggling", magia: "gsk:cast-loop",
};

// depuração: o esqueleto/boneco ORIGINAL do arquivo, já posado no último quadro amostrado (pra comparar lado a lado)
export function _fonte(clipe) { clipe = APELIDOS[clipe] ?? clipe; const f = FONTES[clipe]; return f ? { root: f.root, alt: f.alt, vira: f.vira, hipY: f.hipY } : null; }
