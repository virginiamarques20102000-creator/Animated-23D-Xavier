// "The Poison Taster" v2 — personagens de proporção real com movimento de captura (Universal Animation Library, CC0)
// sobre o cenário 2D pintado. Mesmo roteiro, mesma voz (Kokoro, George) e mesmos tempos de palavra do teste 1.
import * as THREE from "three";
import { Cam, VW, VH, P, drawLayer, drawGround, skyGrad, fire, glow, caption, bigText, stamp, post, tint, clamp, lerp, smooth, hash, puff } from "../../src/videos/hitler/engine";
import { dinT, soco } from "../../src/videos/dinamica";
import { lugar } from "./lugares";
import { carregar, Humano, Seg } from "./humano3d";
import * as O from "./objetos3d";
import PAL from "../som/palavras.json";

export const OFF = 0.6, DUR = 30;
const cont: Record<string, number> = {}, TW: Record<string, number> = {};
for (const p of PAL as { w: string; s: number }[]) { const k = p.w.toLowerCase().replace(/[^a-z]/g, ""); const n = cont[k] ?? 0; cont[k] = n + 1; TW[k + n] = p.s + OFF; }
const w = (k: string, n = 0) => { const v = TW[k + n]; if (v === undefined) throw new Error("palavra " + k + n); return v; };

const cena = new THREE.Scene();
const cam3 = new THREE.PerspectiveCamera(30, VW / VH, 0.1, 2000);
cena.add(new THREE.HemisphereLight("#fff2e2", "#4a3a4a", 1.6));
const sol = new THREE.DirectionalLight("#ffd8a8", 2.4); sol.position.set(-4, 6, 3); cena.add(sol);
const contra = new THREE.DirectionalLight("#9ab4ff", 1.0); contra.position.set(4, 3, -6); cena.add(contra);
const salao = new THREE.Group(), mar = new THREE.Group(), fora = new THREE.Group(); cena.add(salao, mar, fora);
const W3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, -z);
const TOPO = 0.786;

let REI: Humano, PROV: Humano, G1: Humano, G2: Humano;
const travessa = O.travessa(), pao = O.pao(), sal = O.saleiro(), tacaRei = O.taca(), tacaProv = O.taca(), uv = O.uvas(), mesa = O.mesa();
const velas = [-0.45, 1.45].map(() => O.vela());
const coxaProv = O.coxa(), coxaRei = O.coxa(), chifre = O.chifre(), sacoM = O.saco(), narval = O.narval();
const vinhoVerde = new THREE.MeshToonMaterial({ color: "#5ad04a", emissive: "#3ab02a", emissiveIntensity: 0.9 });
const vinhoTinto = (tacaRei as any).vinho.material;
const TACA0 = W3(0.98, TOPO, 8.92), TACA_CHIFRE = W3(0.86, TOPO, 9.3);

export const montar = async () => {
  await carregar("assets/AnimationLibrary_Godot_Standard.gltf");
  REI = new Humano({ pele: "#eac3a4", tronco: "#9a2230", manga: "#9a2230", calca: "#7a1a28", saia: "#8a1a28", bota: "#3a2220", cabelo: "#5a3a22", barba: "#6a4026", chapeu: "coroa", gola: "#f6f2ea", cinto: "#e0b23e" }).onde(0.5, 9.95);
  PROV = new Humano({ pele: "#e8c0a0", tronco: "#8a6440", calca: "#4a3e30", bota: "#2e2218", chapeu: "capuz", corChapeu: "#4f6b3a", cabelo: "#3a2a1e", cinto: "#c9b48a", gola: "#4f6b3a" }).onde(-1.42, 8.75, 0.6);
  const guarda = { pele: "#d9ae8c", tronco: "#7a828c", manga: "#6a7280", calca: "#3a3a44", bota: "#2a2420", chapeu: "elmo" as const, bigode: "#3a2a1e", cinto: "#4a3020", saia: undefined };
  G1 = new Humano({ ...guarda, tronco: "#8a2a2a" }); G2 = new Humano({ ...guarda, tronco: "#2a4a8a", bigode: undefined });
  salao.add(REI.raiz, PROV.raiz); fora.add(G1.raiz, G2.raiz);
  for (const g of [G1, G2]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 2.4, 8), new THREE.MeshToonMaterial({ color: "#6a4426" })); l.position.y = 1.2; const p = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.25, 4), new THREE.MeshToonMaterial({ color: "#c8ced6" })); p.position.y = 2.5; const lan = new THREE.Group(); lan.add(l, p); g.raiz.add(lan); (g as any).lanca = lan; }
  mesa.position.copy(W3(0.5, 0, 9.0)); salao.add(mesa);
  travessa.position.copy(W3(-0.7, TOPO, 8.78)); pao.position.copy(W3(-0.12, TOPO, 8.9)); sal.position.copy(W3(0.15, TOPO, 8.7));
  tacaProv.position.copy(W3(-1.0, TOPO, 8.68)); tacaProv.scale.setScalar(0.85); uv.position.copy(W3(1.65, TOPO, 8.9));
  velas.forEach((v, i) => v.position.copy(W3([-0.45, 1.45][i], TOPO, 9.2)));
  salao.add(travessa, pao, sal, tacaRei, tacaProv, uv, ...velas, coxaProv, coxaRei, chifre, sacoM); mar.add(narval);
};

let R3: THREE.WebGLRenderer | null = null;
const render3 = (c: Cam) => {
  if (!R3) { R3 = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); R3.setPixelRatio(1); R3.setSize(VW, VH, false); R3.outputColorSpace = THREE.SRGBColorSpace; R3.setClearColor(0x000000, 0); }
  cam3.position.set(c.x, c.y, -c.z); cam3.rotation.set(0, 0, 0);
  cam3.fov = (2 * Math.atan(Math.tan((c.fov * Math.PI) / 360) * (VH / VW)) * 180) / Math.PI;
  cam3.setViewOffset(VW, VH, 0, -(c.shift ?? 0), VW, VH); cam3.updateProjectionMatrix();
  R3.render(cena, cam3); return R3.domElement;
};
const naTela = (c: Cam, v: THREE.Vector3) => P(c, v.x, v.y, -v.z);
const mundo = (o: THREE.Object3D) => { o.updateWorldMatrix(true, false); return o.getWorldPosition(new THREE.Vector3()); };
const piscar = (t: number, s: number) => { const per = 2.6 + 1.4 * hash(s), k = ((t + hash(s + 3) * per) % per); return k < 0.12 ? 1 - Math.abs(k - 0.06) / 0.06 : 0; };
/** objeto preso à mão (posição e giro do osso da mão) */
const naMao = (obj: THREE.Object3D, h: Humano, lado: "R" | "L", giro = new THREE.Euler()) => {
  h.raiz.updateMatrixWorld(true); const b = h.osso("DEF-hand." + lado); obj.position.copy(h.maoMundo(lado));
  obj.quaternion.copy(b.getWorldQuaternion(new THREE.Quaternion())).multiply(new THREE.Quaternion().setFromEuler(giro)); obj.visible = true; };
const peito = (h: Humano, dx: number, dy: number, dz: number) => { h.raiz.updateMatrixWorld(true); return mundo(h.osso("DEF-spine.003")).add(new THREE.Vector3(dx, dy, dz).applyQuaternion(h.raiz.quaternion)); };

type Plano = { t0: number; t1: number; L: "castelo" | "salao" | "mar"; cam: (u: number, lt: number) => Cam; arma?: (t: number) => void; fundo?: (g: CanvasRenderingContext2D, c: Cam, t: number) => void; frente?: (g: CanvasRenderingContext2D, c: Cam, t: number, lt: number) => void };
const C = (x: number, y: number, z: number, fov = 40, shift = 0) => [x, y, z, fov, shift];
const tochas = (g: CanvasRenderingContext2D, c: Cam, t: number) => { for (const x of [-6.7, -2.4, 2.4, 6.7]) fire(g, c, t, x, 4.62, 12.95, 0.32, x + 9); };
const tapete = (g: CanvasRenderingContext2D, c: Cam) => { const q = [[-0.35, 2], [1.35, 2], [1.35, 10.25], [-0.35, 10.25]].map(([x, z]) => P(c, x, 0.003, z)); g.fillStyle = "#7a1622"; g.beginPath(); q.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fill(); g.strokeStyle = "#d9a83a"; g.lineWidth = 3; g.stroke(); };
const fundoSalao = (g: CanvasRenderingContext2D, c: Cam, t: number) => { tapete(g, c); tochas(g, c, t); };
const luzSalao = (g: CanvasRenderingContext2D, c: Cam, t: number) => {
  for (const v of velas) { const [sx, sy, s] = naTela(c, mundo((v as any).chama)); glow(g, sx, sy, 0.5 * s * (1 + 0.08 * Math.sin(t * 13 + sx)), "rgba(255,190,100,0.9)", 0.5); }
  glow(g, VW * 0.12, VH * 0.15, VW * 0.6, "rgba(255,170,90,0.5)", 0.35, "soft-light");
};
// estados de base
const rei = (t: number, segs: Seg[] = [{ clip: "Sitting_Idle_Loop", t0: 0 }], expr: any = "neutro", o: any = {}) => { REI.mover(t, segs); REI.rostoExpr(expr, t, { piscar: piscar(t, 3), ...o }); };
const prov = (t: number, segs: Seg[] = [{ clip: "Idle_Loop", t0: 0, off: 0.7 }], expr: any = "preocupado", o: any = {}) => { PROV.mover(t, segs); PROV.rostoExpr(expr, t, { piscar: piscar(t, 8), suor: 1, ...o }); };
const limpa = () => { for (const o of [coxaProv, coxaRei, chifre, sacoM]) o.visible = false; (travessa as any).coxas[0].visible = true; (tacaRei as any).vinho.material = vinhoTinto; tacaRei.position.copy(TACA0); REI.raiz.visible = PROV.raiz.visible = true; PROV.onde(-1.42, 8.75, 0.6); };

const SH: Plano[] = [
  // "In a medieval castle,"
  { t0: 0, t1: w("one") - 0.07, L: "castelo", cam: dinT(0, C(0, 14, -70, 52, -30), [[w("castle"), C(0.4, 2.0, -23, 46, -40)]]),
    arma: (t) => { for (const [g, x0, z, of] of [[G1, -2.6, -18.2, 0], [G2, -3.8, -17.4, 0.4]] as [Humano, number, number, number][]) { g.onde(x0 + t * 1.05, z, Math.PI / 2); g.mover(t, [{ clip: "Walk_Formal_Loop", t0: 0, off: of }]); g.rostoExpr("neutro", t); const l = (g as any).lanca as THREE.Group; l.position.copy(new THREE.Vector3(0.28, 0, 0.1)); } },
    frente: (g, c, t, lt) => caption(g, "ENGLAND · 14TH CENTURY", lt - 0.3, 3) },
  // "one man had the most dangerous job at the royal table:"
  { t0: w("one") - 0.07, t1: w("the", 2) - 0.07, L: "salao", cam: dinT(w("one") - 0.07, C(0.1, 2.0, -2.2, 46), [[w("dangerous"), C(-1.25, 1.66, 4.4, 34)], [w("royal"), C(-0.3, 1.66, 2.3, 40)]]),
    arma: (t) => { rei(t, [{ clip: "Sitting_Idle_Loop", t0: 0 }], "neutro"); prov(t); PROV.cabeca(0.35, 0.05); }, fundo: fundoSalao, frente: luzSalao },
  // "the poison taster."
  { t0: w("the", 2) - 0.07, t1: w("before") - 0.07, L: "salao", cam: dinT(w("the", 2) - 0.07, C(-1.35, 1.68, 5.5, 30), [[w("taster"), C(-1.42, 1.7, 6.05, 26)]]),
    arma: (t) => { rei(t); prov(t, undefined, "preocupado", { olhar: [-0.4, 0] }); PROV.cabeca(-0.25, 0.05); },
    fundo: fundoSalao, frente: (g, c, t, lt) => { luzSalao(g, c, t); bigText(g, "THE POISON TASTER", lt - (w("poison") - (w("the", 2) - 0.07)), 2.0, VH * 0.2, 104); } },
  // "Before the king touched a single bite, he ate first."
  { t0: w("before") - 0.07, t1: w("if") - 0.07, L: "salao", cam: dinT(w("before") - 0.07, C(-0.45, 1.62, 2.6, 40), [[w("king"), C(-0.15, 1.5, 3.6, 36)], [w("he"), C(-1.2, 1.64, 5.3, 30)]]),
    arma: (t) => {
      rei(t, [{ clip: "Sitting_Talking_Loop", t0: 0 }], t > w("single") ? "bravo" : "neutro"); REI.cabeca(t > w("single") ? -0.4 : 0, 0);
      const pega = smooth((t - w("touched")) / 0.45), comer = smooth((t - w("bite") - 0.1) / 0.4), tem = t > w("single") + 0.15;
      prov(t, undefined, t > w("ate") ? "mastigando" : "preocupado"); PROV.cabeca(lerp(0.3, 0, comer), 0.1 * (1 - comer));
      const alvo = W3(-0.83, TOPO + 0.09, 8.91);
      if (t > w("touched")) PROV.braco("L", tem ? alvo.clone().lerp(PROV.bocaMundo(0.14).add(new THREE.Vector3(0.05, -0.06, 0)), comer) : alvo, new THREE.Vector3(0, -1, -0.5), tem ? 1 : pega);
      (travessa as any).coxas[0].visible = !tem;
      if (tem) naMao(coxaProv, PROV, "L", new THREE.Euler(0, 0, Math.PI / 2));
    }, fundo: fundoSalao, frente: luzSalao },
  // "If he lived, the king feasted."
  { t0: w("if") - 0.07, t1: w("if", 1) - 0.07, L: "salao", cam: dinT(w("if") - 0.07, C(-0.25, 1.6, 3.2, 38), [[w("king", 1), C(0.5, 1.36, 6.9, 28)], [w("feasted"), C(0.5, 1.37, 7.3, 25)]]),
    arma: (t) => {
      prov(t, undefined, "sorriso", { suor: 0 }); PROV.cabeca(0.3, 0); PROV.braco("L", peito(PROV, 0.12, -0.12, 0.25)); naMao(coxaProv, PROV, "L", new THREE.Euler(0, 0, Math.PI / 2)); (travessa as any).coxas[0].visible = false;
      const k = smooth((t - w("king", 1) + 0.25) / 0.35), osc = t > w("feasted") ? 0.12 * Math.sin(t * 9) : 0;
      rei(t, undefined, t > w("feasted") ? "feliz" : "sorriso", { boca: t > w("feasted") ? 0.3 + 0.25 * Math.sin(t * 15) : undefined });
      REI.braco("R", peito(REI, -0.15, -0.2, 0.3).lerp(REI.bocaMundo(0.15).add(new THREE.Vector3(-0.05, -0.07, 0)), k * (0.9 + osc)), new THREE.Vector3(-0.3, -1, -0.5)); naMao(coxaRei, REI, "R", new THREE.Euler(0, 0, -Math.PI / 2));
    }, fundo: fundoSalao, frente: luzSalao },
  // "If he collapsed, the king had just escaped death."
  { t0: w("if", 1) - 0.07, t1: w("some") - 0.07, L: "salao", cam: soco(dinT(w("if", 1) - 0.07, C(-1.2, 1.55, 4.5, 34), [[w("collapsed") + 0.35, C(-0.9, 1.25, 2.4, 42)], [w("king", 2), C(0.5, 1.36, 6.9, 28)], [w("escaped"), C(0.5, 1.38, 7.4, 25)]]), [[w("collapsed") + 1.0 - (w("if", 1) - 0.07), 0.1]]),
    arma: (t) => {
      const g0 = w("collapsed") - 0.05;
      prov(t, [{ clip: "Idle_Loop", t0: 0, off: 0.7 }, { clip: "Hit_Chest", t0: g0, loop: false, vel: 0.6 }, { clip: "Death01", t0: g0 + 0.5, loop: false }], t > g0 + 0.25 ? "dor" : "choque", { boca: 0.8 });
      if (t < g0 + 0.5) { const k = smooth((t - g0) / 0.2); PROV.braco("L", PROV.pescocoMundo(0.04), new THREE.Vector3(0, -1, -0.5), k); PROV.braco("R", PROV.pescocoMundo(-0.04), new THREE.Vector3(0, -1, -0.5), k); }
      if (t < g0 + 0.2) naMao(coxaProv, PROV, "L", new THREE.Euler(0, 0, Math.PI / 2));
      else { const u = clamp((t - g0 - 0.2) / 0.45); coxaProv.visible = true; coxaProv.position.copy(W3(-1.1, lerp(1.1, 0.06, u * u), 8.55)); coxaProv.rotation.set(0, 0, 1.4 + u * 5); }
      (travessa as any).coxas[0].visible = false;
      const ch = smooth((t - w("king", 2) + 0.15) / 0.18);
      rei(t, undefined, ch > 0.5 ? "choque" : "neutro"); REI.cabeca(-0.35 * ch, -0.15 * ch);
      if (ch > 0.01) { REI.braco("R", REI.bocaMundo(-0.02).add(new THREE.Vector3(-0.16, 0.06, 0)), new THREE.Vector3(-0.6, -1, -0.3), ch * 0.9); REI.braco("L", REI.bocaMundo(-0.02).add(new THREE.Vector3(0.16, 0.06, 0)), new THREE.Vector3(0.6, -1, -0.3), ch * 0.9); }
    }, fundo: fundoSalao, frente: luzSalao },
  // "Some kings even dipped a unicorn horn into their wine, believing it could detect poison."
  { t0: w("some") - 0.07, t1: w("it", 1) - 0.07, L: "salao", cam: soco(dinT(w("some") - 0.07, C(0.6, 1.4, 5.0, 34), [[w("unicorn"), C(0.78, 1.18, 6.6, 28)], [w("believing"), C(0.62, 1.32, 6.2, 31)], [w("poison", 1), C(0.86, 1.04, 7.45, 22)]]), [[w("poison", 1) - (w("some") - 0.07), 0.08]]),
    arma: (t) => {
      PROV.raiz.visible = false; tacaRei.position.copy(TACA_CHIFRE);
      rei(t, undefined, t > w("detect") ? "bravo" : "neutro", { olhar: [0.5, -0.6] }); REI.cabeca(0.3, 0.25);
      const rim = mundo(tacaRei).add(new THREE.Vector3(0, 0.23, 0)), mergulho = smooth((t - w("wine") + 0.25) / 0.35) * 0.1, desce = smooth((t - w("dipped") + 0.1) / 0.6);
      const S = mundo(REI.osso("DEF-upper_arm.L")), cima = S.clone().add(new THREE.Vector3(0.18, 0.15, 0.3)), baixo = rim.clone().add(S.clone().sub(rim).normalize().multiplyScalar(0.62));
      REI.braco("L", cima.lerp(baixo, desce), new THREE.Vector3(0.2, -1, -0.4));
      const base = REI.maoMundo("L"), ponta = rim.clone().add(new THREE.Vector3(0, -mergulho, 0)), dir = ponta.clone().sub(base);
      chifre.visible = true; chifre.position.copy(base);
      const d = desce > 0.05 ? dir.clone().normalize() : new THREE.Vector3(0, -1, 0.2).normalize();
      chifre.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), d); chifre.scale.set(1, desce > 0.05 ? dir.length() / 0.62 : 1, 1);
      (tacaRei as any).vinho.material = t > w("poison", 1) - 0.05 ? vinhoVerde : vinhoTinto;
    }, fundo: fundoSalao,
    frente: (g, c, t) => { luzSalao(g, c, t);
      const [sx, sy, s] = naTela(c, mundo(tacaRei).add(new THREE.Vector3(0, 0.24, 0)));
      if (t > w("detect") - 0.2) for (let k = 0; k < 7; k++) { const a = t * 3 + k * 0.9, r = (0.1 + 0.04 * Math.sin(t * 5 + k)) * s; glow(g, sx + Math.cos(a) * r, sy + Math.sin(a) * r * 0.5 - 0.04 * s, 0.03 * s, "rgba(255,250,200,1)", 0.9); }
      const v = smooth((t - w("poison", 1) + 0.05) / 0.3);
      if (v > 0) { glow(g, sx, sy, 0.5 * s, "rgba(110,255,100,0.9)", 0.7 * v); for (let k = 0; k < 9; k++) { const ph = (t * 0.9 + hash(k)) % 1; g.globalAlpha = v * (1 - ph); g.fillStyle = "#9af08a"; g.strokeStyle = "#121118"; g.lineWidth = 2; g.beginPath(); g.arc(sx + (hash(k * 3) - 0.5) * 0.1 * s, sy - ph * 0.3 * s, 0.014 * s, 0, 7); g.fill(); g.stroke(); g.globalAlpha = 1; } } } },
  // "It was a narwhal tusk."
  { t0: w("it", 1) - 0.07, t1: w("the", 6) - 0.07, L: "mar", cam: dinT(w("it", 1) - 0.07, C(-1.5, 1.6, -7, 46), [[w("narwhal"), C(0.5, 2.1, -5, 42)], [w("tusk"), C(2.2, 2.4, -2.2, 36)]]),
    arma: (t) => { const u = clamp((t - w("narwhal") + 0.35) / 1.25), x = lerp(-4, 3.8, u), y = 2.2 * 4 * u * (1 - u) - 0.4;
      narval.position.copy(W3(x, y, 7)); narval.rotation.set(0, 0.25, Math.atan2(2.2 * 4 * (1 - 2 * u), 7.8) * 0.9); },
    fundo: (g, c, t) => { for (let k = 0; k < 10; k++) { const z = 3 + k * k * 2.2; g.strokeStyle = `rgba(210,235,255,${0.32 - k * 0.02})`; g.lineWidth = Math.max(1, 6 - k * 0.5); g.beginPath(); for (let x = -30; x <= 30; x += 0.5) { const [sx, sy] = P(c, x, 0.05 * Math.sin(x * 1.3 + t * 2.4 + k), z); x === -30 ? g.moveTo(sx, sy) : g.lineTo(sx, sy); } g.stroke(); } },
    frente: (g, c, t) => {
      for (const [t0, x] of [[w("narwhal") - 0.3, -2.6], [w("narwhal") + 0.95, 3.1]]) { const a = t - t0; if (a > 0 && a < 1.2) for (let k = 0; k < 10; k++) { const ang = -Math.PI / 2 + (hash(k + x) - 0.5) * 2.2, d = a * (2 + hash(k * 7) * 2); const [sx, sy, s] = P(c, x + Math.cos(ang) * d * 0.5, Math.max(0, -Math.sin(ang) * d - 4.9 * a * a * 0.6), 7); puff(g, sx, sy, 0.22 * s * (1 - a / 1.2), [235, 245, 255], 0.85 * (1 - a / 1.2)); } }
      stamp(g, "NARWHAL TUSK", t - w("tusk"), VW * 0.7, VH * 0.24, -0.1, 96, "#e8f0ff"); } },
  // "The pay was good."
  { t0: w("the", 6) - 0.07, t1: w("surviving") - 0.07, L: "salao", cam: dinT(w("the", 6) - 0.07, C(-0.45, 1.62, 2.3, 42), [[w("good"), C(-1.25, 1.64, 5.0, 31)]]),
    arma: (t) => {
      const lanc = w("pay") - 0.05, u = clamp((t - lanc) / 0.45);
      rei(t, [{ clip: "Sitting_Idle_Loop", t0: 0 }], "sorriso"); REI.cabeca(-0.45, 0);
      const ergue = smooth((t - lanc + 0.3) / 0.3) * (1 - smooth((t - lanc - 0.2) / 0.4));
      REI.braco("R", peito(REI, -0.3, 0.25, 0.35), new THREE.Vector3(0, -1, -0.4), ergue);
      prov(t, undefined, t > w("good") ? "feliz" : "preocupado", { suor: t > w("good") ? 0 : 1 }); PROV.cabeca(0.3, 0);
      PROV.braco("L", peito(PROV, 0.2, -0.05, 0.4), new THREE.Vector3(0, -1, -0.4), smooth((t - lanc) / 0.3));
      if (u > 0 && u < 1) { const a = REI.maoMundo("R"), b = PROV.maoMundo("L"); sacoM.visible = true; sacoM.position.copy(a.lerp(b, u)).add(new THREE.Vector3(0, Math.sin(Math.PI * u) * 0.55, 0)); sacoM.rotation.set(0, 0, u * 7); }
      else if (u >= 1) naMao(sacoM, PROV, "L");
      (travessa as any).coxas[0].visible = false;
    }, fundo: fundoSalao, frente: luzSalao },
  // "Surviving long enough to spend it was the hard part."
  { t0: w("surviving") - 0.07, t1: DUR, L: "salao", cam: dinT(w("surviving") - 0.07, C(-1.3, 1.68, 5.5, 30), [[w("spend"), C(-1.36, 1.69, 5.95, 27)], [w("hard"), C(-1.4, 1.7, 6.35, 23)], [w("part") + 0.6, C(-1.4, 1.7, 6.5, 22)]]),
    arma: (t) => {
      rei(t, undefined, "sorriso"); (travessa as any).coxas[0].visible = false;
      const olha = smooth((t - w("spend")) / 0.4);
      prov(t, undefined, t > w("hard") ? "choque" : "preocupado", { olhar: [0.5 * olha, -0.7 * olha] }); PROV.cabeca(0.25 * olha, 0.25 * olha);
      if (t > w("hard")) PROV.soma("DEF-spine.003", 0, 0, Math.sin(t * 40) * 0.01);
      PROV.braco("L", peito(PROV, 0.14, -0.15, 0.25)); naMao(sacoM, PROV, "L");
    }, fundo: fundoSalao,
    frente: (g, c, t) => { luzSalao(g, c, t); const f = smooth((t - 26.6) / 0.8); if (f > 0) { g.fillStyle = `rgba(8,4,10,${0.82 * f})`; g.fillRect(0, 0, VW, VH); bigText(g, "THE POISON TASTER", t - 26.9, 3.2, VH * 0.44, 118, "#f4ead6", "Medieval Stories"); } } },
];

export const quadro = (g: CanvasRenderingContext2D, t: number) => {
  const sh = SH.find((s) => t >= s.t0 && t < s.t1) ?? SH[SH.length - 1], lt = t - sh.t0, u = clamp(lt / (sh.t1 - sh.t0));
  const c = sh.cam(u, lt), L = lugar(sh.L);
  c.x += Math.sin(t * 0.7) * 0.012; c.y += Math.sin(t * 0.9 + 1) * 0.008;
  if (L.sky) skyGrad(g, c, L.sky[0], L.sky[1]); else { g.fillStyle = "#1a1412"; g.fillRect(0, 0, VW, VH); }
  drawGround(g, c, L.ground);
  for (const l of L.layers) if (l.z > 5) drawLayer(g, c, l);
  sh.fundo?.(g, c, t);
  salao.visible = sh.L === "salao"; mar.visible = sh.L === "mar"; fora.visible = sh.L === "castelo";
  limpa(); sh.arma?.(t);
  sol.color.set(sh.L === "salao" ? "#ffd8a8" : "#fff4e8");
  g.drawImage(render3(c), 0, 0);
  for (const l of L.layers) if (l.z <= 5) drawLayer(g, c, l);
  sh.frente?.(g, c, t, lt);
  if (sh.L === "salao") tint(g, "#ffb070", 0.08, "soft-light");
  post(g, t, 0.5);
  if (t < 0.25) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.25})`; g.fillRect(0, 0, VW, VH); }
};
