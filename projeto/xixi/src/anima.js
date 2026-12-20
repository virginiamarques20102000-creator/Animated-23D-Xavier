// Animações PRONTAS (baixadas dos exemplos do three.js) aplicadas nos NOSSOS bonecos sem mudar a aparência deles:
//  - RobotExpressive.glb (CC0, Tomás Laulhé/Quaternius): Dance, Death, Idle, Jump, No, Punch, Running, Sitting,
//    Standing, ThumbsUp, Walking, WalkJump, Wave, Yes
//  - Xbot.glb (Mixamo): agree, headShake, idle, run, sad_pose, sneak_pose, walk
//  - Michelle.glb (Mixamo): SambaDance
// Como funciona (retarget por DIREÇÃO): o esqueleto baixado toca o clipe no tempo pedido; de cada osso dos braços e
// pernas pegamos a direção (do osso até o próximo) e giramos o membro do nosso boneco pra apontar igual. Quadril,
// coluna e cabeça copiam a rotação relativa à pose de descanso. Funciona com qualquer esqueleto humano.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const MAPA = {
  robo: { hips: "Hips", spine: "Torso", head: "Head", ua_e: "UpperArm.L", fa_e: "LowerArm.L", ha_e: "Palm2.L", ua_d: "UpperArm.R", fa_d: "LowerArm.R", ha_d: "Palm2.R",
    th_e: "UpperLeg.L", sh_e: "LowerLeg.L", ft_e: "Foot.L", th_d: "UpperLeg.R", sh_d: "LowerLeg.R", ft_d: "Foot.R" },
  mixamo: { hips: "mixamorig:Hips", spine: "mixamorig:Spine2", head: "mixamorig:Head", ua_e: "mixamorig:LeftArm", fa_e: "mixamorig:LeftForeArm", ha_e: "mixamorig:LeftHand",
    ua_d: "mixamorig:RightArm", fa_d: "mixamorig:RightForeArm", ha_d: "mixamorig:RightHand", th_e: "mixamorig:LeftUpLeg", sh_e: "mixamorig:LeftLeg", ft_e: "mixamorig:LeftFoot",
    th_d: "mixamorig:RightUpLeg", sh_d: "mixamorig:RightLeg", ft_d: "mixamorig:RightFoot" },
};
const ARQ = { robo: "anim/RobotExpressive.glb", xbot: "anim/Xbot.glb", samba: "anim/Michelle.glb" };
const TIPO = { robo: "robo", xbot: "mixamo", samba: "mixamo" };
const FONTES = {};          // nome do clipe -> fonte
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion();
const VIRA = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI);

export async function carregaAnimacoes() {
  const ld = new GLTFLoader();
  for (const [nome, arq] of Object.entries(ARQ)) {
    const g = await ld.loadAsync(arq); const root = g.scene; root.updateMatrixWorld(true);
    const ossos = {}; root.traverse((o) => { if (!o.isBone) return; for (const n of [o.name, o.name.replace(/_\d+$/, "")]) if (!ossos[n]) ossos[n] = o; });
    const m = {}; for (const [k, n] of Object.entries(MAPA[TIPO[nome]])) { m[k] = ossos[n] || ossos[THREE.PropertyBinding.sanitizeNodeName(n)]; if (!m[k]) throw new Error(nome + ": osso " + n); }
    let skel = null; root.traverse((o) => { if (o.isSkinnedMesh && !skel) skel = o.skeleton; });
    root.updateMatrixWorld(true);
    const rest = {}; for (const k of ["hips", "spine", "head"]) rest[k] = m[k].getWorldQuaternion(new THREE.Quaternion());
    const hipY = m.hips.getWorldPosition(new THREE.Vector3()).y, pe = m.ft_e.getWorldPosition(new THREE.Vector3()).y;
    const vira = m.ua_e.getWorldPosition(new THREE.Vector3()).x < 0;   // esqueleto de costas? (esquerda tem que ficar em +x)
    const mixer = new THREE.AnimationMixer(root); const acoes = {};
    for (const c of g.animations) { const a = mixer.clipAction(c); acoes[c.name] = { a, dur: c.duration }; }
    const f = { nome, root, m, rest, alt: hipY - pe, hipY, vira, mixer, acoes };
    for (const c of g.animations) if (!FONTES[c.name]) FONTES[c.name] = f;
  }
  return Object.keys(FONTES);
}

// pose (no referencial do personagem) do clipe no tempo t (em loop, a não ser que segure=true: para no fim)
function amostra(clipe, t, segure = false) {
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
  if (f.vira) {   // gira 180° (e troca esquerda/direita não precisa: a esquerda dele continua a esquerda dele)
    for (const k in P.q) P.q[k] = VIRA.clone().multiply(P.q[k]).multiply(VIRA.clone().invert());
    for (const k in P.d) P.d[k].applyQuaternion(VIRA);
  }
  return P;
}
function mistura(A, B, k) {
  if (k <= 0) return A; if (k >= 1) return B;
  const P = { q: {}, d: {}, dy: A.dy + (B.dy - A.dy) * k };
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
  const R = { q: {}, d: {}, dy: P.dy }; for (const k in P.q) R.q[k] = q.clone().multiply(P.q[k]); for (const k in P.d) R.d[k] = P.d[k].clone().applyQuaternion(q); return R;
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
  J.quadril.position.y = 0.95 + P.dy * 0.9 + (extra.dy ?? 0);
  const membro = (osso, pai, d) => { _v.copy(d).applyQuaternion(_q2.copy(pai).invert()); osso.quaternion.setFromUnitVectors(BAIXO, _v); return pai.clone().multiply(osso.quaternion); };
  for (const l of ["e", "d"]) {
    const qo = membro(J["ombro" + l], qs, P.d["ua_" + l]); membro(J["cot" + l], qo, P.d["fa_" + l]);
    J["pulso" + l].rotation.set(0, 0, 0);
    const qc = membro(J["coxa" + l], qh, P.d["th_" + l]); membro(J["joelho" + l], qc, P.d["sh_" + l]);
  }
}
export function _info() {
  const out = {};
  for (const f of new Set(Object.values(FONTES))) {
    const ua = f.m.fa_e; const cad = []; let o = ua; while (o) { cad.push(o.name + (o.isBone ? "*" : "")); o = o.parent; }
    const clip = Object.values(f.acoes)[0].a.getClip();
    out[f.nome] = { hipY: f.hipY, alt: f.alt, vira: f.vira, cadeia: cad.join("<"), tracks: clip.tracks.slice(0, 40).map((t) => t.name).join(" ") };
  }
  return out;
}
