// Humano realista (GLB do gera_humano2.py) com pose escrita à mão: tronco por ângulos, mãos por IK (encostam onde
// a gente manda), boca/rosto por shape keys. Aproveita o esqueleto/pose do humano.js da equipe realista.
import * as THREE from "three";
import { criaHumano } from "../../equipe/realista/src/humano.js";
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
const eu = (x, y = 0, z = 0) => Q().setFromEuler(new THREE.Euler(x, y, z, "YXZ"));
export async function criaPessoa(arquivo, op = {}) {
  const h = await criaHumano({ arquivo, lambert: false, mao: op.mao ?? 0.25 });
  for (const m of h.malhas) {
    const a = m.material, cab = /cabelo|crespo/.test(a.name), fio = /eyebrow|eyelash/.test(a.name), pele = /^pele/.test(a.name);
    const n = new THREE.MeshPhongMaterial({ map: a.map, color: 0xffffff, name: a.name, side: cab || fio || /roupa/.test(a.name) ? THREE.DoubleSide : THREE.FrontSide,
      specular: cab ? 0x3a3a48 : /olho/.test(a.name) ? 0x3a3a3a : pele ? (op.pele ?? 0x1c1610) : 0x080808, shininess: cab ? 26 : /olho/.test(a.name) ? 160 : pele ? (op.brilho ?? 14) : 8 });
    if (cab) n.alphaTest = 0.42; if (fio) { n.transparent = true; n.alphaTest = 0.08; n.depthWrite = false; }
    if (n.map) { n.map.magFilter = pele || /olho/.test(a.name) ? THREE.LinearFilter : THREE.NearestFilter; n.map.anisotropy = 1; n.map.needsUpdate = true; }
    m.material = n; m.castShadow = !/olho|teeth|tongue|eyebrow|eyelash/.test(a.name); m.receiveShadow = !/olho|eyelash/.test(a.name);
  }
  const O = h.ossos, G = h.grupo; G.updateMatrixWorld(true);
  const bocaLocal = O.head.worldToLocal(V3(...op.boca)); const wp = (n) => O[n].getWorldPosition(V3());
  // base (dedos, palma) de cada mão no osso, na pose de descanso
  const base = {};
  for (const l of ["l", "r"]) { const p = wp("hand_" + l), d = wp("middle_01_" + l).sub(p).normalize(), lado = wp("index_01_" + l).sub(wp("pinky_01_" + l)).normalize();
    let pal = V3().crossVectors(d, lado); if (l === "r") pal.negate(); pal.normalize();
    const inv = O["hand_" + l].getWorldQuaternion(Q()).invert(); base[l] = { d: d.applyQuaternion(inv), n: pal.applyQuaternion(inv) }; }
  const qBase = (d, n) => { const x = d.clone().normalize(), y = n.clone().addScaledVector(x, -n.dot(x)).normalize(), z = V3().crossVectors(x, y); return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); };
  const setMundo = (n, q) => { const b = O[n]; b.quaternion.copy(b.parent.getWorldQuaternion(Q()).invert().multiply(q)); b.updateMatrixWorld(true); };
  const aponta = (n, filho, dir) => { const b = O[n]; const at = wp(filho).sub(wp(n)).normalize(); setMundo(n, Q().setFromUnitVectors(at, dir).multiply(b.getWorldQuaternion(Q()))); };
  const qCab0 = O.head.getWorldQuaternion(Q()).invert();
  const P = {
    h, grupo: G, ossos: O, wp,
    // o: quadril/peito/cabeca = [x (pra frente), y (vira), z (tomba)] em rad; pernas opcionais = direções
    pose(o) {
      const s = 0.22;
      h.pose({ q: { hips: eu(...(o.quadril ?? [0])), spine: eu(...(o.peito ?? [0])), head: eu(...(o.cabeca ?? [0])) }, d: {
        ua_e: V3(...(o.ua_e ?? [s, -1, 0.05])).normalize(), fa_e: V3(...(o.fa_e ?? [s * 0.5, -1, 0.25])).normalize(), ua_d: V3(...(o.ua_d ?? [-s, -1, 0.05])).normalize(), fa_d: V3(...(o.fa_d ?? [-s * 0.5, -1, 0.25])).normalize(),
        th_e: V3(...(o.th_e ?? [0.09, -1, 0.06])).normalize(), sh_e: V3(...(o.sh_e ?? [0.05, -1, -0.08])).normalize(), th_d: V3(...(o.th_d ?? [-0.09, -1, 0.06])).normalize(), sh_d: V3(...(o.sh_d ?? [-0.05, -1, -0.08])).normalize() }, dy: 0, pe: 0 }, { giro: 9 });
    },
    boca() { return O.head.localToWorld(bocaLocal.clone()); },
    frente() { return V3(0, 0, 1).applyQuaternion(O.head.getWorldQuaternion(Q()).multiply(qCab0)); },   // pra onde o rosto olha
    bocaEm(p) { const d = p.clone().sub(P.boca()); if (G.parent) d.applyQuaternion(G.parent.getWorldQuaternion(Q()).invert()); G.position.add(d); G.updateMatrixWorld(true); },
    // IK de 2 ossos: pulso em `alvo` (mundo), cotovelo puxado pra `polo`; dedos/palma = direções de mundo
    mao(l, alvo, polo, dedos, palma, k = 1) {
      const A = "upperarm_" + l, B = "lowerarm_" + l, H = "hand_" + l; const s = wp(A), L1 = s.distanceTo(wp(B)), L2 = wp(B).distanceTo(wp(H));
      const t = wp(H).lerp(alvo, k); const d = t.clone().sub(s); const D = Math.min(d.length(), (L1 + L2) * 0.995); d.normalize();
      const a = (L1 * L1 - L2 * L2 + D * D) / (2 * D), hh = Math.sqrt(Math.max(0, L1 * L1 - a * a)); const pv = polo.clone().addScaledVector(d, -polo.dot(d)).normalize();
      const cot = s.clone().addScaledVector(d, a).addScaledVector(pv, hh); aponta(A, B, cot.clone().sub(s).normalize()); aponta(B, H, s.clone().addScaledVector(d, D).sub(cot).normalize());
      if (dedos) { const qa = O[H].getWorldQuaternion(Q()), q = qBase(dedos, palma).multiply(qBase(base[l].d, base[l].n).invert()); setMundo(H, qa.slerp(q, k)); }
    },
    // pinça de verdade: polegar e indicador fechados em volta de um ponto (nariz), os outros 3 dobrados
    pinca(l, ponto, polo, dedos, palma, k = 1) {
      const gira = (n, a) => { const b = O[n + "_" + l]; if (b) b.quaternion.multiply(Q().setFromAxisAngle(V3(1, 0, 0), a)); };
      h.mao(0.62, l); for (const [n, a] of [["index_01", -0.05], ["index_02", 0.0], ["index_03", -0.35]]) gira(n, a * k);
      let alvo = ponto.clone(); for (let i = 0; i < 3; i++) { P.mao(l, alvo, polo, dedos, palma, 1); const m = P.ponta("index_03_" + l).lerp(P.ponta("thumb_03_" + l), 0.5); alvo.add(ponto.clone().sub(m)); }
      P.mao(l, alvo, polo, dedos, palma, 1); return alvo;
    },
    ponta(n) { return O[n].localToWorld(O[n].position.clone().multiplyScalar(0.8)); },
    dentes(v) { for (const m of h.malhas) if (/teeth|tongue/.test(m.material.name)) m.visible = v; },
    dedos: (k, l) => h.mao(k, l),
    rosto(o) { for (const m of h.malhas) { const d = m.morphTargetDictionary; if (!d) continue; for (const k in d) m.morphTargetInfluences[d[k]] = o[k] ?? 0; } },
  };
  return P;
}
// letra do Rhubarb -> forma da boca
const FORMA = { X: [0.0, 0, 0], A: [0, 0, 0.1], B: [0.16, 0.25, 0], C: [0.42, 0.25, 0], D: [0.75, 0.3, 0], E: [0.45, 0, 0.3], F: [0.3, 0, 0.5], G: [0.12, 0.2, 0], H: [0.45, 0.1, 0] };
export function fala(LIPS, id, t, ganho = 1) {   // -> { boca, boca_larga, bico } já suavizado
  const l = LIPS[id]; const em = (x) => { if (x < l[0][0]) return FORMA.X; let r = "X"; for (const [a, c] of l) if (a <= x) r = c; return FORMA[r]; };
  const s = [0, 0, 0]; const n = 5; for (let i = 0; i < n; i++) { const f = em(t + 0.03 + (i - 2) * 0.022); for (let k = 0; k < 3; k++) s[k] += f[k] / n; }
  return { boca: s[0] * ganho, boca_larga: s[1], bico: s[2] * 0.35 };
}
export function pisca(t, sem = 0) { const per = 2.9, f = ((t + sem) % per + per) % per, u = (f - 1.4) / 0.17; return u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0; }
