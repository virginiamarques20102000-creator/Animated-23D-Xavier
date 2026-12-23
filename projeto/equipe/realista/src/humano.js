// humano.js — HUMANO REALISTA (estilo PS2 / San Andreas / The Sims 2) animado com os MESMOS clipes do anima.js.
//
// O GLB vem de ferramentas/gera_humano.py (MakeHuman/MPFB2, CC0): esqueleto game_engine (pelvis, spine_01..03,
// neck_01, head, upperarm_l, lowerarm_l, hand_l, thigh_l, calf_l, foot_l, ... + dedos), pele de foto, roupa pintada,
// shape keys de rosto.
//
// Uso:
//   import { criaHumano } from "./humano.js";
//   import { carregaAnimacoes, poseSeq } from "../../anim/anima.js";
//   await carregaAnimacoes();
//   const h = await criaHumano({ arquivo: "humano.glb" });  cena.add(h.grupo);
//   h.pose(poseSeq([["walk", 0], ["susto", 2]], t));           // qualquer clipe/apelido do anima.js
//   h.rosto({ boca: env, arregalado: 1, piscar: true, t });     // lip sync / expressões
//   h.mao(0.6);                                                  // fecha os dedos (0 aberta .. 1 punho)
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { clone } from "three/examples/jsm/utils/SkeletonUtils.js";

const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _v = new THREE.Vector3(), _m = new THREE.Matrix4();
const CADEIA = [   // [osso, filho que dá a direção, chave da pose]
  ["upperarm_l", "lowerarm_l", "ua_e"], ["lowerarm_l", "hand_l", "fa_e"], ["upperarm_r", "lowerarm_r", "ua_d"], ["lowerarm_r", "hand_r", "fa_d"],
  ["thigh_l", "calf_l", "th_e"], ["calf_l", "foot_l", "sh_e"], ["thigh_r", "calf_r", "th_d"], ["calf_r", "foot_r", "sh_d"],
];
const DEDOS = ["index", "middle", "ring", "pinky"];
// braços de ADULTO pros gestos feitos à mão do anima.js (lá foram ajustados pro boneco de braço curto)
export const BRACOS = {
  barriga: { ua_e: [0.3, -0.95, 0.3], fa_e: [-0.8, 0.35, 0.5], ua_d: [-0.3, -0.95, 0.3], fa_d: [0.8, 0.35, 0.5] },
  cabeca: { ua_e: [0.9, 0.5, 0.25], fa_e: [-0.6, 0.5, 0.1], ua_d: [-0.9, 0.5, 0.25], fa_d: [0.6, 0.5, 0.1] },   // mãos na cabeça (desespero)
  rosto: { ua_e: [0.35, -0.6, 0.7], fa_e: [-0.35, 0.9, 0.2], ua_d: [-0.35, -0.6, 0.7], fa_d: [0.35, 0.9, 0.2] },  // mãos no rosto (choque)
};
const cacheGLB = new Map();

export async function criaHumano(op = {}) {
  const arq = op.arquivo || "humano.glb";
  if (!cacheGLB.has(arq)) cacheGLB.set(arq, new GLTFLoader().loadAsync(arq));
  const g = await cacheGLB.get(arq);
  const raiz = clone(g.scene);
  const grupo = new THREE.Group(); grupo.add(raiz); grupo.name = op.nome || "humano";
  const ossos = {}, malhas = [];
  raiz.traverse((o) => {
    if (o.isBone) ossos[o.name] = o;
    if (o.isMesh) {
      o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; malhas.push(o);
      const m = o.material; if (m.map) { m.map.magFilter = THREE.LinearFilter; m.map.anisotropy = 4; }
      m.roughness = Math.max(0.55, m.roughness ?? 0.8); m.metalness = 0;
      if (op.lambert !== false) { const l = new THREE.MeshLambertMaterial({ map: m.map, color: m.color }); l.name = m.name; o.material = l; }
      if (/olho|boca_dentro/.test(m.name)) { o.receiveShadow = false; o.castShadow = false; }   // pálpebra não escurece o olho
    }
  });
  // pose de descanso (do jeito que veio do GLB), no referencial do grupo
  grupo.updateMatrixWorld(true);
  const rest = {};
  for (const [n, b] of Object.entries(ossos)) rest[n] = { local: b.quaternion.clone(), pos: b.position.clone(), model: b.getWorldQuaternion(new THREE.Quaternion()) };
  const dirLocal = {};
  for (const [a, f] of CADEIA) dirLocal[a] = ossos[f].position.clone().normalize();
  const wp = (n) => ossos[n].getWorldPosition(new THREE.Vector3());
  const Lcoxa = wp("thigh_l").distanceTo(wp("calf_l")), Lcanela = wp("calf_l").distanceTo(wp("foot_l"));
  const tornozelo = wp("foot_l").y, quadril0 = wp("pelvis").y;
  const esc = quadril0 / 0.95;                    // nosso boneco do anima.js tem quadril a 0,95 m
  // pelvis.position está no referencial do pai (Root): guardamos pra converter alturas
  const paiPelvis = ossos.pelvis.parent;

  const H = {
    grupo, ossos, malhas, altura: wp("head").y + 0.12, quadril: quadril0,
    // aplica uma pose do anima.js (P = poseSeq/poseClipe/misturaPoses)
    pose(P, extra = {}) {
      P = travaGiro(P, extra.giro ?? 0.35);
      if (extra.bracos) {   // troca direções dos braços (no referencial do PEITO), ex.: BRACOS.barriga
        P = { ...P, d: { ...P.d } };
        for (const k in extra.bracos) P.d[k] = new THREE.Vector3(...extra.bracos[k]).normalize().applyQuaternion(P.q.spine);
      }
      grupo.updateMatrixWorld(true);
      const G = grupo.getWorldQuaternion(new THREE.Quaternion());
      const setMundo = (n, qMundo) => {        // define a rotação de mundo do osso n
        const b = ossos[n]; b.parent.getWorldQuaternion(_q2);
        b.quaternion.copy(_q2.invert().multiply(qMundo)); b.updateMatrixWorld(true);
      };
      const modelo = (n, qRel) => G.clone().multiply(qRel).multiply(rest[n].model);
      const qh = P.q.hips, qs = P.q.spine, qhd = P.q.head.clone();
      if (extra.cabeca) qhd.multiply(_q.setFromEuler(new THREE.Euler(...extra.cabeca)));
      // altura do quadril (mesma regra do anima.js, na escala do humano)
      let y;
      if (P.pe != null) {
        const alc = (l) => Lcoxa * -P.d["th_" + l].y + Lcanela * -P.d["sh_" + l].y;
        y = tornozelo + Math.max(alc("e"), alc("d")) + P.pe * (Lcoxa + Lcanela);
        if (P.hs != null) y = Math.max(y, (0.12 + P.hs * 0.83) * esc);
      } else y = (0.95 + P.dy * 0.9) * esc;
      y += (extra.dy ?? 0);
      const alvo = new THREE.Vector3(0, y, 0); grupo.localToWorld(alvo);
      const base = new THREE.Vector3(); grupo.getWorldPosition(base);
      const p0 = rest.pelvis.pos.clone(); paiPelvis.localToWorld(p0);   // só a altura muda
      ossos.pelvis.position.copy(rest.pelvis.pos);
      paiPelvis.updateMatrixWorld(true);
      const pw = ossos.pelvis.getWorldPosition(new THREE.Vector3()); pw.y = alvo.y;
      ossos.pelvis.position.copy(paiPelvis.worldToLocal(pw));
      setMundo("pelvis", modelo("pelvis", qh));
      setMundo("spine_01", modelo("spine_01", qh.clone().slerp(qs, 0.34)));
      setMundo("spine_02", modelo("spine_02", qh.clone().slerp(qs, 0.67)));
      setMundo("spine_03", modelo("spine_03", qs));
      { const lim = qs.clone().slerp(qhd, 0.5); setMundo("neck_01", modelo("neck_01", lim)); }
      setMundo("head", modelo("head", qhd));
      for (const n of ["clavicle_l", "clavicle_r"]) { ossos[n].quaternion.copy(rest[n].local); ossos[n].updateMatrixWorld(true); }
      for (const [a, , k] of CADEIA) {
        const b = ossos[a]; b.quaternion.copy(rest[a].local); b.updateMatrixWorld(true);
        const qcur = b.getWorldQuaternion(new THREE.Quaternion());
        const atual = dirLocal[a].clone().applyQuaternion(qcur);
        const quer = P.d[k].clone().applyQuaternion(G).normalize();
        setMundo(a, _q.setFromUnitVectors(atual, quer).multiply(qcur).clone());
      }
      for (const n of ["hand_l", "hand_r", "foot_l", "foot_r"]) { ossos[n].quaternion.copy(rest[n].local); }
      grupo.updateMatrixWorld(true);
      if (extra.chao) {   // deitado/caído: encosta o ponto mais baixo do corpo no chão (y do grupo)
        let min = Infinity;
        for (const [n, r] of [["head", 0.1], ["pelvis", 0.11], ["spine_03", 0.12], ["foot_l", 0.05], ["foot_r", 0.05], ["hand_l", 0.03], ["hand_r", 0.03], ["calf_l", 0.06], ["calf_r", 0.06]])
          min = Math.min(min, ossos[n].getWorldPosition(_v).y - r);
        const chao = grupo.parent ? grupo.parent.localToWorld(grupo.position.clone().setY(0)).y : 0;
        const d = min - chao; const pw = ossos.pelvis.getWorldPosition(new THREE.Vector3()); pw.y -= d;
        ossos.pelvis.position.copy(ossos.pelvis.parent.worldToLocal(pw)); grupo.updateMatrixWorld(true);
      }
    },
    // põe o quadril num ponto do mundo (ex.: assento da cadeira). Chamar DEPOIS de pose().
    ancoraQuadril(p, dy = 0.1) {
      const q = ossos.pelvis.getWorldPosition(new THREE.Vector3());
      const alvo = new THREE.Vector3(...(p.isVector3 ? p.toArray() : p)); alvo.y += dy;
      const d = alvo.sub(q); if (grupo.parent) { const inv = grupo.parent.getWorldQuaternion(new THREE.Quaternion()).invert(); d.applyQuaternion(inv); }
      grupo.position.add(d); grupo.updateMatrixWorld(true);
    },
    // dedos: 0 = abertos, 1 = punho
    mao(k = 0.35, lado = "ambas") {
      for (const l of lado === "ambas" ? ["l", "r"] : [lado]) {
        for (const d of DEDOS) for (let i = 1; i <= 3; i++) {
          const b = ossos[`${d}_0${i}_${l}`]; if (!b) continue;
          b.quaternion.copy(rest[b.name].local).multiply(_q.setFromAxisAngle(_v.set(1, 0, 0), k * (i === 1 ? 1.1 : 1.3)));
        }
        for (let i = 2; i <= 3; i++) { const b = ossos[`thumb_0${i}_${l}`]; if (b) b.quaternion.copy(rest[b.name].local).multiply(_q.setFromAxisAngle(_v.set(1, 0, 0), k * 0.6)); }
      }
    },
    // rosto: valores 0..1. boca = abertura (envelope da fala). piscar:true + t = pisca sozinho
    rosto(o = {}) {
      const pisca = o.piscar && o.t != null ? piscada(o.t + (op.semente ?? 0) * 1.7) : 0;
      const v = {
        boca: (o.boca ?? 0) * (o.bocaMax ?? 1), sorriso: o.sorriso ?? 0, triste: o.triste ?? 0, bico: o.bico ?? 0, boca_larga: o.boca_larga ?? 0,
        boca_aberta_largo: o.grito ?? 0, arregalado: o.arregalado ?? 0, sobrancelha_sobe: o.sobrancelha_sobe ?? 0,
        sobrancelha_brava: o.sobrancelha_brava ?? 0, sobrancelha_preocupada: o.sobrancelha_preocupada ?? 0,
        piscaE: Math.max(pisca, o.piscaE ?? 0, o.olhosFechados ?? 0), piscaD: Math.max(pisca, o.piscaD ?? 0, o.olhosFechados ?? 0),
      };
      for (const m of malhas) {
        const d = m.morphTargetDictionary; if (!d) continue;
        for (const k in v) if (d[k] != null) m.morphTargetInfluences[d[k]] = v[k];
      }
    },
  };
  H.mao(op.mao ?? 0.3);
  return H;
}

// pisca a cada ~3 s (0..1)
function piscada(t) {
  const per = 3.3, f = ((t % per) + per) % per, k = (Math.sin(Math.floor(t / per) * 91.7) + 1) * 0.6;
  const u = f - k; return u > 0 && u < 0.16 ? Math.sin((u / 0.16) * Math.PI) : 0;
}
const V0 = new THREE.Vector3();
function travaGiro(P, max) {
  const f = V0.set(0, 0, 1).applyQuaternion(P.q.hips); const yaw = Math.atan2(f.x, f.z); const lim = Math.max(-max, Math.min(max, yaw));
  const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), lim - yaw);
  const R = { q: {}, d: {}, dy: P.dy, pe: P.pe, hs: P.hs };
  for (const k in P.q) R.q[k] = q.clone().multiply(P.q[k]);
  for (const k in P.d) R.d[k] = P.d[k].clone().applyQuaternion(q);
  return R;
}
