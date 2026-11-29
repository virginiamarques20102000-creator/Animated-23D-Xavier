// Objetos 3D no mesmo visual dos bonecos (toon + contorno): mesa do banquete, comida, taças, velas, chifre, moedas, narval.
import * as THREE from "three";
import { peca, toon } from "./bonecos3d";

const esf = (r: number, s = 18) => new THREE.SphereGeometry(r, s, Math.round(s * 0.75));
export const coxa = () => { const g = new THREE.Group(); g.scale.setScalar(0.75);
  const osso = peca(new THREE.CapsuleGeometry(0.018, 0.1, 4, 8), "#f4ecdc", g, 0.006); osso.rotation.z = Math.PI / 2; osso.position.x = -0.06;
  for (const s of [1, -1]) { const n = peca(esf(0.022, 10), "#f4ecdc", g, 0.005); n.position.set(-0.13, 0.015 * s, 0); }
  const carne = peca(esf(0.07, 16), "#b8642e", g, 0.008); carne.scale.set(1.35, 1, 1); carne.position.x = 0.04;
  return g; };
export const taca = (vinho = "#5a0a20") => { const g = new THREE.Group();
  const perf = [[0.001, 0], [0.06, 0], [0.06, 0.012], [0.014, 0.03], [0.012, 0.11], [0.03, 0.125], [0.065, 0.17], [0.075, 0.24], [0.07, 0.24], [0.06, 0.175], [0.001, 0.15]].map(([x, y]) => new THREE.Vector2(x, y));
  peca(new THREE.LatheGeometry(perf, 24), new THREE.MeshToonMaterial({ color: "#e8b032", side: THREE.DoubleSide, emissive: "#5a3a08", emissiveIntensity: 0.35 }), g, 0.007);
  const v = new THREE.Mesh(new THREE.CircleGeometry(0.068, 20), toon(vinho)); v.rotation.x = -Math.PI / 2; v.position.y = 0.225; g.add(v); (g as any).vinho = v;
  return g; };
export const pao = () => { const g = new THREE.Group(); const p = peca(esf(0.11, 18), "#d08a3e", g, 0.008); p.scale.set(1.25, 0.6, 0.85); p.position.y = 0.05;
  for (const x of [-0.05, 0, 0.05]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.01, 0.1), toon("#f4d8a0")); c.position.set(x, 0.115, 0); c.rotation.y = 0.5; g.add(c); } return g; };
export const saleiro = () => { const g = new THREE.Group(); peca(new THREE.CylinderGeometry(0.035, 0.045, 0.09, 14), "#b9c0c6", g, 0.006).position.y = 0.045; const s = new THREE.Mesh(new THREE.CircleGeometry(0.033, 14), toon("#ffffff")); s.rotation.x = -Math.PI / 2; s.position.y = 0.092; g.add(s); return g; };
export const uvas = () => { const g = new THREE.Group(); for (let i = 0; i < 11; i++) { const a = i * 2.4, r = 0.03 + (i % 3) * 0.02; peca(esf(0.028, 10), i % 2 ? "#6a2a7a" : "#8a3a9a", g, 0.005).position.set(Math.cos(a) * r, 0.03 + (i % 4) * 0.022, Math.sin(a) * r); } return g; };
export const vela = () => { const g = new THREE.Group(); peca(new THREE.CylinderGeometry(0.06, 0.07, 0.03, 14), "#e8b032", g, 0.005).position.y = 0.015;
  peca(new THREE.CylinderGeometry(0.025, 0.025, 0.22, 12), "#f6efdc", g, 0.006).position.y = 0.14;
  const ch = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.06, 10), new THREE.MeshBasicMaterial({ color: "#ffd25a" })); ch.position.y = 0.285; g.add(ch); (g as any).chama = ch; return g; };
export const travessa = () => { const g = new THREE.Group(); peca(new THREE.CylinderGeometry(0.24, 0.2, 0.03, 28), "#c8ccd2", g, 0.007).position.y = 0.015;
  const fr = peca(esf(0.13, 18), "#c06a30", g, 0.009); fr.scale.set(1.3, 0.75, 1); fr.position.y = 0.09;
  const cx: THREE.Group[] = []; for (let i = 0; i < 3; i++) { const c = coxa(); c.position.set(-0.13 + i * 0.13, 0.06, 0.13); c.rotation.set(0, 0.5 - i * 0.5, 0.3); g.add(c); cx.push(c); }
  (g as any).coxas = cx; return g; };
export const chifre = () => { const g = new THREE.Group();
  const c = document.createElement("canvas"); c.width = 64; c.height = 256; const x = c.getContext("2d")!; x.fillStyle = "#fbf6ea"; x.fillRect(0, 0, 64, 256); x.strokeStyle = "#b8a888"; x.lineWidth = 7; for (let y = -64; y < 320; y += 22) { x.beginPath(); x.moveTo(0, y); x.lineTo(64, y + 40); x.stroke(); }
  const tex = new THREE.CanvasTexture(c); tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  const m = new THREE.MeshToonMaterial({ map: tex, color: "#ffffff" });
  const cone = peca(new THREE.ConeGeometry(0.028, 0.62, 16), m, g, 0.006); cone.rotation.x = Math.PI; cone.position.y = -0.31; // a ponta para baixo, a base na mão
  return g; };
export const saco = () => { const g = new THREE.Group(); const b = peca(esf(0.1, 18), "#a8844a", g, 0.009); b.scale.set(1, 1.1, 0.9); b.position.y = -0.1;
  peca(new THREE.CylinderGeometry(0.035, 0.05, 0.05, 12), "#6a4a22", g, 0.006).position.y = 0.0;
  const m = peca(new THREE.CylinderGeometry(0.035, 0.035, 0.008, 16), "#ffd24a", g, 0.004); m.rotation.x = Math.PI / 2; m.position.set(0, -0.1, 0.095); return g; };
export const mesa = (larg = 3.2, prof = 0.9) => { const g = new THREE.Group();
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) peca(new THREE.BoxGeometry(0.09, 0.74, 0.09), "#4a2e1c", g, 0.008).position.set(x * (larg / 2 - 0.15), 0.37, z * (prof / 2 - 0.12));
  const toalha = peca(new THREE.BoxGeometry(larg + 0.1, 0.3, prof + 0.1), "#f2ebe0", g, 0.012); toalha.position.y = 0.63;
  const faixa = peca(new THREE.BoxGeometry(larg + 0.12, 0.05, prof + 0.12), "#a8203a", g, 0.006); faixa.position.y = 0.52;
  const centro = peca(new THREE.BoxGeometry(larg * 0.9, 0.006, 0.28), "#a8203a", g, 0); centro.position.y = 0.783;
  return g; };
export const narval = () => { const g = new THREE.Group();
  const corpo = peca(esf(0.5, 28), "#9aa6b4", g, 0.02); corpo.scale.set(2.2, 0.85, 0.85);
  const barriga = peca(esf(0.48, 24), "#e8eef2", g, 0); barriga.scale.set(2.0, 0.6, 0.8); barriga.position.set(0.05, -0.18, 0.05);
  for (let i = 0; i < 30; i++) { const a = i * 2.39, sx = ((i * 37) % 100) / 100 - 0.5; const m = new THREE.Mesh(esf(0.05, 8), toon("#5a6676")); const d = new THREE.Vector3(sx * 1.6, 0.25 + 0.15 * Math.sin(a), 0.32 * Math.cos(a)); m.position.copy(d); m.scale.set(1.2, 0.5, 1); corpo.add(m); }
  for (const s of [1, -1]) { const o = peca(esf(0.05, 12), "#121118", g, 0); o.position.set(0.72, 0.08, 0.3 * s); }
  const rabo = peca(new THREE.ConeGeometry(0.28, 0.6, 3), "#8a96a4", g, 0.015); rabo.rotation.z = Math.PI / 2; rabo.scale.set(1, 1, 0.25); rabo.position.x = -1.35;
  const nad = peca(esf(0.18, 12), "#8a96a4", g, 0.01); nad.scale.set(1.4, 0.4, 0.8); nad.position.set(0.25, -0.35, 0.35);
  const ch = chifre(); ch.scale.set(3.2, 4.2, 3.2); ch.rotation.z = Math.PI / 2 + 0.1; ch.position.set(1.0, 0.05, 0); g.add(ch);
  return g; };
