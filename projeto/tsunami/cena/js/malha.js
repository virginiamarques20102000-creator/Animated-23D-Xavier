// Carrega malhas .bin geradas por gerar/sdf.py (posição, normal, índice, cor sRGB por vértice)
import * as THREE from "three";
const cache = {};
export async function carregaMalha(nome) {
  if (cache[nome]) return cache[nome];
  const buf = await (await fetch(`assets/malhas/${nome}.bin`)).arrayBuffer();
  const [nv, ni] = new Uint32Array(buf, 0, 2); let o = 8;
  const pos = new Float32Array(buf, o, nv * 3); o += nv * 12;
  const nor = new Float32Array(buf, o, nv * 3); o += nv * 12;
  const idx = new Uint32Array(buf, o, ni); o += ni * 4;
  const c8 = new Uint8Array(buf, o, nv * 4);
  const cor = new Float32Array(nv * 3); const lin = (x) => { x /= 255; return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); };
  for (let i = 0; i < nv; i++) for (let k = 0; k < 3; k++) cor[i * 3 + k] = lin(c8[i * 4 + k]);
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
  g.setAttribute("color", new THREE.BufferAttribute(cor, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeVertexNormals(); g.computeBoundingSphere(); cache[nome] = g; return g;
}
