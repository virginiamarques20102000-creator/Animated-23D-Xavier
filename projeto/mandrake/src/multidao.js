// MULTIDÃO que faz papel de mar: corpos do Juninho "assados" em poses, InstancedMesh perto (completo) e longe (simples).
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), PI = Math.PI;
const h = (i, k) => { const x = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };
export const CORES = [0xff3d94, 0x35d86a, 0x3d8bff, 0xffc21f, 0xf4f4f4, 0xa24dff, 0xff6a2a, 0x18c8d0].map((c) => new THREE.Color(c));
// triângulos coloridos (sem índice) de uma malha rígida
function pinta(m, cor, ref) { m.updateWorldMatrix(true, false); const g = (m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone()); g.applyMatrix4(ref.clone().multiply(m.matrixWorld)); for (const k of Object.keys(g.attributes)) if (k !== "position") g.deleteAttribute(k); const n = g.attributes.position.count, c = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.set([cor.r, cor.g, cor.b], i * 3); g.setAttribute("color", new THREE.BufferAttribute(c, 3)); g.computeVertexNormals(); return g; }
export function assa(P, pose, ymin = 0.62) {   // -> { camisa, resto } no referencial do grupo
  P.pose(pose); P.grupo.updateMatrixWorld(true); const inv = P.grupo.matrixWorld.clone().invert(), A = { camisa: [[], []], resto: [[], []] }; const pele = new THREE.Color(0x9a8a72), short = new THREE.Color(0x1c2030);
  for (const m of P.h.malhas) { if (/olho/.test(m.material.name)) continue; const roupa = /roupa/.test(m.material.name), ix = m.geometry.index, pos = m.geometry.attributes.position, n = ix ? ix.count : pos.count, bp = m.geometry.attributes.position; const v = []; m.skeleton.update();
    for (let i = 0; i < pos.count; i++) { const p = V3().fromBufferAttribute(bp, i); m.applyBoneTransform(i, p); p.applyMatrix4(m.matrixWorld).applyMatrix4(inv); v.push(p); }
    for (let i = 0; i < n; i += 3) { const t = [0, 1, 2].map((k) => { const j = ix ? ix.getX(i + k) : i + k; return v[j]; }), y = (t[0].y + t[1].y + t[2].y) / 3; if (y < ymin) continue; const jj = [0, 1, 2].map((k) => (ix ? ix.getX(i + k) : i + k)), yb = jj.reduce((s, j) => s + bp.getY(j), 0) / 3; const al = roupa && yb > 0.98 ? A.camisa : A.resto, c = roupa ? short : pele; for (const p of t) { al[0].push(p.x, p.y, p.z); al[1].push(...(al === A.camisa ? [1, 1, 1] : [c.r, c.g, c.b])); } } }
  const faz = ([p, c]) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); g.computeVertexNormals(); return g; };
  const co = P.cab, y = co.g.position.y; return { camisa: faz(A.camisa), resto: faz(A.resto), yCab: y, zCab: co.g.position.z };
}
export function assaCabeca(cab) { cab.g.updateMatrixWorld(true); const ref = cab.g.matrixWorld.clone().invert(), a = [], b = [], c = [], tem = (o, p) => { while (o) { if (o === p) return true; o = o.parent; } return false; };
  cab.g.traverse((m) => { if (!m.isMesh || !m.visible) return; if (tem(m, cab.cab)) c.push(pinta(m, new THREE.Color(1, 1, 1), ref)); else if (tem(m, cab.oc) && m.material.map) { const g = m.geometry.toNonIndexed(); g.applyMatrix4(ref.clone().multiply(m.matrixWorld)); g.computeVertexNormals(); b.push(g); } else if (cab.olhos.some((o) => tem(m, o))) return; else a.push(pinta(m, m.material.map ? new THREE.Color(0x8fa69a) : m.material.color, ref)); });
  return { base: mergeGeometries(a), lente: mergeGeometries(b), cabelo: mergeGeometries(c), matLente: cab.oc.children[0].material }; }
// lugares: [{x,z}], perto = nº de completos (os primeiros)
export function criaMultidao(cena, poses, cab, lugares, nPerto, o = {}) {
  const N = lugares.length, nl = N - nPerto, np = poses.length, mt = () => new THREE.MeshPhongMaterial({ vertexColors: true, side: THREE.DoubleSide, specular: 0x181818, shininess: 12, flatShading: true });
  const matP = mt(), matC = mt(), matL = mt(), inst = (g, m, n, som) => { const q = new THREE.InstancedMesh(g, m, Math.max(1, n)); q.count = n; q.frustumCulled = false; q.castShadow = !!som; q.receiveShadow = !!som; cena.add(q); return q; };
  const G = poses.map((p) => ({ cam: inst(p.camisa, matP, 0, 1), res: inst(p.resto, matP, 0, 1), ids: [] })); for (let i = 0; i < nPerto; i++) G[Math.floor(h(i, 9) * np)].ids.push(i); G.forEach((g, k) => { for (const n of ["cam", "res"]) { g[n].dispose(); cena.remove(g[n]); } g.cam = inst(poses[k].camisa, matP, g.ids.length, 1); g.res = inst(poses[k].resto, matP, g.ids.length, 1); });
  const CB = inst(cab.base, matC, nPerto, 1), CL = inst(cab.lente, cab.matLente.clone(), nPerto), CH = inst(cab.cabelo, matC, nPerto, 1);
  // longe: tronco + braços em caixa, cabeça ovo, faixa de lente
  const cx = (w, H, d, x, y, z, c, rz = 0) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, H, d)); m.position.set(x, y, z); m.rotation.z = rz; m.updateMatrixWorld(); return pinta(m, new THREE.Color(c), new THREE.Matrix4()); };
  const lb = inst(mergeGeometries([cx(0.36, 0.6, 0.2, 0, 1.18, 0, 0xffffff), cx(0.11, 0.3, 0.12, -0.23, 1.3, 0, 0xffffff, -0.25), cx(0.11, 0.3, 0.12, 0.23, 1.3, 0, 0xffffff, 0.25)]), matL, nl);
  const ov = new THREE.Mesh(new THREE.IcosahedronGeometry(0.13, 0)); ov.scale.set(0.9, 1.25, 1.05); ov.position.y = 0.1; ov.updateMatrixWorld(); const mo = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.17, 4)); mo.position.y = 0.3; mo.updateMatrixWorld();
  const lc = inst(mergeGeometries([pinta(ov, new THREE.Color(0x8fa69a), new THREE.Matrix4()), cx(0.2, 0.065, 0.03, 0, 0.15, 0.13, 0xff4a8c), cx(0.09, 0.03, 0.03, 0, 0.03, 0.14, 0x903a40), cx(0.05, 0.1, 0.12, -0.13, 0.1, 0, 0x8fa69a), pinta(mo, new THREE.Color(0xf6e27a), new THREE.Matrix4())]), matL, nl);
  const cor = (m, n, f) => { for (let i = 0; i < n; i++) m.setColorAt(i, f(i)); if (n) m.instanceColor.needsUpdate = true; };
  const camisa = (i) => CORES[Math.floor(h(i, 4) * CORES.length)], tom = (i) => new THREE.Color().setScalar(0.72 + 0.5 * h(i, 5)), cabelo = (i) => new THREE.Color([0xf6e27a, 0xf6e27a, 0x241a16, 0xff5aa8, 0x3ad0ff][Math.floor(h(i, 6) * 5)]);
  G.forEach((g) => { cor(g.cam, g.ids.length, (k) => camisa(g.ids[k])); cor(g.res, g.ids.length, (k) => tom(g.ids[k])); }); cor(CB, nPerto, tom); cor(CH, nPerto, cabelo); cor(lb, nl, (i) => camisa(i + nPerto)); cor(lc, nl, (i) => tom(i + nPerto));
  const D = new THREE.Object3D(), E = new THREE.Object3D(); D.rotation.order = E.rotation.order = "YXZ"; const todos = [...G.flatMap((g) => [g.cam, g.res]), CB, CL, CH, lb, lc];
  return { mats: { matP, matC, matL, lente: CL.material }, todos, ver(v) { todos.forEach((m) => (m.visible = v)); },
    // f(x,z,i) -> { y, yaw, tomba, inc, esc, cy (giro da cabeça), cx }
    quadro(f) { const poe = (i, corpo, k, cabs, kc, yC, zC) => { const L = lugares[i], q = f(L.x, L.z, i), s = (0.92 + 0.16 * h(i, 7)) * (q.esc ?? 1); D.position.set(q.x ?? L.x, q.y, q.z ?? L.z); D.rotation.set(q.inc ?? 0, q.yaw, q.tomba ?? 0); D.scale.setScalar(s); D.updateMatrix(); corpo.forEach((m) => m.setMatrixAt(k, D.matrix)); E.position.set(0, yC, zC); E.rotation.set(q.cx ?? 0, q.cy ?? 0, q.cz ?? 0); E.scale.setScalar(1); E.updateMatrix(); E.matrix.premultiply(D.matrix); cabs.forEach((m) => m.setMatrixAt(kc, E.matrix)); };
      G.forEach((g, p) => g.ids.forEach((i, k) => poe(i, [g.cam, g.res], k, [CB, CL, CH], i, poses[p].yCab, poses[p].zCab))); for (let j = 0; j < nl; j++) poe(j + nPerto, [lb], j, [lc], j, 1.5, 0); todos.forEach((m) => (m.instanceMatrix.needsUpdate = true)); } };
}
export { h };
