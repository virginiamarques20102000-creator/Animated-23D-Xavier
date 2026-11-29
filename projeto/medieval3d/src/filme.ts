// "The Poison Taster" — teste de 30 s (16:9): bonecos 3D (three.js, toon + contorno) sobre cenário 2D pintado (motor do
// vídeo do Hitler). Ordem de cada quadro: céu/chão/camadas 2D → bonecos e objetos 3D → fogo, brilhos e títulos → acabamento.
import * as THREE from "three";
import { Cam, VW, VH, P, drawLayer, drawGround, skyGrad, fire, glow, caption, bigText, stamp, post, tint, clamp, lerp, smooth, easeIn, hash, puff } from "../../src/videos/hitler/engine";
import { dinT, soco } from "../../src/videos/dinamica";
import { lugar } from "./lugares";
import { Boneco, Pose } from "./bonecos3d";
import * as O from "./objetos3d";
import PAL from "../som/palavras.json";

export const OFF = 0.6, DUR = 30;
const cont: Record<string, number> = {}, TW: Record<string, number> = {};
for (const p of PAL as { w: string; s: number }[]) { const k = p.w.toLowerCase().replace(/[^a-z]/g, ""); const n = cont[k] ?? 0; cont[k] = n + 1; TW[k + n] = p.s + OFF; }
const w = (k: string, n = 0) => { const v = TW[k + n]; if (v === undefined) throw new Error("palavra " + k + n); return v; };

// ---------------- 3D ----------------
const cena = new THREE.Scene();
const cam3 = new THREE.PerspectiveCamera(30, VW / VH, 0.1, 2000);
cena.add(new THREE.HemisphereLight("#fff2e2", "#4a3a4a", 1.7));
const sol = new THREE.DirectionalLight("#ffd8a8", 2.3); sol.position.set(-4, 6, 3); cena.add(sol);
const contra = new THREE.DirectionalLight("#9ab4ff", 0.9); contra.position.set(4, 3, -6); cena.add(contra);
const salao = new THREE.Group(), mar = new THREE.Group(); cena.add(salao, mar);
const W3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, -z);

const REI = new Boneco({ tunica: "#9a2230", calca: "#4a2a30", bota: "#3a2220", chapeu: "coroa", barba: "#6a4026", manto: "#8a1a28", cinto: "#e0b23e", arminho: true, tunica2: "#f6f2ea" });
const PROV = new Boneco({ tunica: "#8a6440", calca: "#4a3e30", bota: "#2e2218", chapeu: "capuz", corChapeu: "#4f6b3a", cinto: "#c9b48a" });
const REI_P = [0.5, 9.65], PROV_P = [-1.42, 8.75];
REI.onde(REI_P[0], REI_P[1]); PROV.onde(PROV_P[0], PROV_P[1]); salao.add(REI.raiz, PROV.raiz);
PROV.raiz.rotation.order = REI.raiz.rotation.order = "ZYX";
const mesa = O.mesa(); mesa.position.copy(W3(0.5, 0, 9.0)); salao.add(mesa);
const TOPO = 0.786;
const travessa = O.travessa(); travessa.position.copy(W3(-0.7, TOPO, 8.78)); salao.add(travessa);
const pao = O.pao(); pao.position.copy(W3(-0.12, TOPO, 8.9)); salao.add(pao);
const sal = O.saleiro(); sal.position.copy(W3(0.15, TOPO, 8.7)); salao.add(sal);
const tacaRei = O.taca(); tacaRei.position.copy(W3(0.98, TOPO, 8.92)); salao.add(tacaRei);
const tacaProv = O.taca(); tacaProv.position.copy(W3(-1.0, TOPO, 8.68)); tacaProv.scale.setScalar(0.85); salao.add(tacaProv);
const uv = O.uvas(); uv.position.copy(W3(1.65, TOPO, 8.9)); salao.add(uv);
const velas = [-0.45, 1.45].map((x) => { const v = O.vela(); v.position.copy(W3(x, TOPO, 9.2)); salao.add(v); return v; });
const coxaProv = O.coxa(); salao.add(coxaProv);
const coxaRei = O.coxa(); salao.add(coxaRei);
const chifre = O.chifre(); salao.add(chifre);
const sacoM = O.saco(); salao.add(sacoM);
const narval = O.narval(); mar.add(narval);
const vinhoVerde = new THREE.MeshToonMaterial({ color: "#5ad04a", emissive: "#3ab02a", emissiveIntensity: 0.9 });
const vinhoTinto = (tacaRei as any).vinho.material;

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
/** ponto na frente da boca do boneco (para comer) */
const boca = (b: Boneco, frente = 0.22, baixo = 0.09) => { b.raiz.updateMatrixWorld(true); const h = mundo(b.cabeca); const f = new THREE.Vector3(0, 0, 1).applyQuaternion(b.cabeca.getWorldQuaternion(new THREE.Quaternion())); return h.add(f.multiplyScalar(frente)).add(new THREE.Vector3(0, -baixo, 0)); };
const lado = (b: Boneco, s: number, alt: number, frente = 0.12) => { b.raiz.updateMatrixWorld(true); const q = b.tronco.getWorldQuaternion(new THREE.Quaternion()); const p = mundo(b.tronco); return p.add(new THREE.Vector3(s * 0.16, alt, frente).applyQuaternion(q)); };
const naMao = (obj: THREE.Object3D, b: Boneco, k: "D" | "E", rot?: THREE.Euler) => { b.raiz.updateMatrixWorld(true); obj.position.copy(mundo(b.mao[k])); if (rot) obj.rotation.copy(rot); obj.visible = true; };
const piscar = (t: number, s: number) => { const per = 2.6 + 1.4 * hash(s), k = ((t + hash(s + 3) * per) % per); return k < 0.12 ? 1 - Math.abs(k - 0.06) / 0.06 : 0; };

// ---------------- planos ----------------
type Plano = { t0: number; t1: number; L: "castelo" | "salao" | "mar"; cam: (u: number, lt: number) => Cam; arma?: (t: number, lt: number) => void; fundo?: (g: CanvasRenderingContext2D, c: Cam, t: number, lt: number) => void; frente?: (g: CanvasRenderingContext2D, c: Cam, t: number, lt: number) => void };
const C = (x: number, y: number, z: number, fov = 40, shift = 0) => [x, y, z, fov, shift];

const tochas = (g: CanvasRenderingContext2D, c: Cam, t: number) => { for (const x of [-6.7, -2.4, 2.4, 6.7]) fire(g, c, t, x, 4.62, 12.95, 0.32, x + 9); };
const tapete = (g: CanvasRenderingContext2D, c: Cam) => { const q = [[-0.35, 2], [1.35, 2], [1.35, 10.25], [-0.35, 10.25]].map(([x, z]) => P(c, x, 0.003, z)); g.fillStyle = "#7a1622"; g.beginPath(); q.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fill(); g.strokeStyle = "#d9a83a"; g.lineWidth = 3; g.stroke(); };
const luzSalao = (g: CanvasRenderingContext2D, c: Cam, t: number) => {
  for (const v of velas) { const [sx, sy, s] = naTela(c, mundo((v as any).chama)); glow(g, sx, sy, 0.5 * s * (1 + 0.08 * Math.sin(t * 13 + sx)), "rgba(255,190,100,0.9)", 0.5); }
  glow(g, VW * 0.12, VH * 0.15, VW * 0.6, "rgba(255,170,90,0.5)", 0.35, "soft-light");
};
// pose base de cada um no salão
const baseRei = (t: number): Pose => ({ expr: "neutro", piscar: piscar(t, 3), cabGiro: -0.15, bracoD: [0.25, 0.15, 0.5], bracoE: [0.25, 0.15, 0.5] });
const baseProv = (t: number): Pose => ({ giro: 0.65, expr: "preocupado", piscar: piscar(t, 8), cabGiro: -0.35, olhar: [0.3, 0], suor: 1, bracoD: [0.1, 0.12, 0.3], bracoE: [0.1, 0.12, 0.3] });
const esconde = () => { for (const o of [coxaProv, coxaRei, chifre, sacoM]) o.visible = false; (travessa as any).coxas[0].visible = true; (tacaRei as any).vinho.material = vinhoTinto; PROV.raiz.visible = REI.raiz.visible = true; };

const SH: Plano[] = [
  // "In a medieval castle,"
  { t0: 0, t1: w("one") - 0.07, L: "castelo", cam: dinT(0, C(0, 16, -70, 52, -40), [[w("castle"), C(0, 9, -26, 46, -10)]]),
    frente: (g, c, t, lt) => caption(g, "ENGLAND · 14TH CENTURY", lt - 0.3, 3) },
  // "one man had the most dangerous job at the royal table:"
  { t0: w("one") - 0.07, t1: w("the", 2) - 0.07, L: "salao", cam: dinT(w("one") - 0.07, C(0.1, 2.1, -2.2, 46), [[w("dangerous"), C(-1.2, 1.55, 4.4, 34)], [w("royal"), C(-0.3, 1.8, 2.3, 40)]]),
    arma: (t) => { REI.pose({ ...baseRei(t), cabGiro: 0 }, t); PROV.pose(baseProv(t), t); }, fundo: (g, c, t) => { tapete(g, c); tochas(g, c, t); }, frente: luzSalao },
  // "the poison taster."
  { t0: w("the", 2) - 0.07, t1: w("before") - 0.07, L: "salao", cam: dinT(w("the", 2) - 0.07, C(-1.32, 1.58, 5.3, 30), [[w("taster"), C(-1.38, 1.62, 5.85, 26)]]),
    arma: (t) => { REI.pose(baseRei(t), t); PROV.pose({ ...baseProv(t), cabGiro: -0.15, olhar: [0, 0], expr: "preocupado", tremor: 0.5 }, t); }, fundo: (g, c, t) => { tapete(g, c); tochas(g, c, t); },
    frente: (g, c, t, lt) => { luzSalao(g, c, t); bigText(g, "THE POISON TASTER", lt - (w("poison") - (w("the", 2) - 0.07)), 2.0, VH * 0.2, 104); } },
  // "Before the king touched a single bite, he ate first."
  { t0: w("before") - 0.07, t1: w("if") - 0.07, L: "salao", cam: dinT(w("before") - 0.07, C(-0.45, 1.72, 2.5, 40), [[w("king"), C(-0.3, 1.66, 3.3, 37)], [w("he", 0), C(-1.2, 1.55, 5.1, 30)]]),
    arma: (t) => {
      const kr = smooth((t - w("king")) / 0.4) * (1 - smooth((t - w("single") - 0.2) / 0.4));
      REI.pose({ ...baseRei(t), cabGiro: lerp(0, -0.5, smooth((t - w("single")) / 0.3)), expr: t > w("single") ? "bravo" : "neutro", maoD: kr > 0.02 ? W3(lerp(0.85, 0.1, kr), lerp(1.0, TOPO + 0.12, kr), lerp(9.3, 8.95, kr)) : null }, t);
      const pega = smooth((t - w("touched")) / 0.45), comer = smooth((t - w("bite") - 0.1) / 0.4), tem = t > w("single") + 0.15;
      const alvo = W3(-0.83, TOPO + 0.1, 8.91), P0 = baseProv(t);
      PROV.pose(P0, t);
      const repouso = lado(PROV, 1, 0.25, 0.25), mt = boca(PROV);
      const mao = t < w("touched") ? null : !tem ? repouso.lerp(alvo, pega) : alvo.clone().lerp(mt, comer);
      PROV.pose({ ...P0, cabGiro: lerp(-0.35, -0.1, comer), expr: t > w("ate") ? "mastigando" : "preocupado", maoD: mao }, t);
      (travessa as any).coxas[0].visible = !tem;
      if (tem) naMao(coxaProv, PROV, "D", new THREE.Euler(0, 0.4, 1.9 - comer * 0.6));
    }, fundo: (g, c, t) => { tapete(g, c); tochas(g, c, t); }, frente: luzSalao },
  // "If he lived, the king feasted."
  { t0: w("if") - 0.07, t1: w("if", 1) - 0.07, L: "salao", cam: dinT(w("if") - 0.07, C(-0.25, 1.7, 3.2, 38), [[w("king", 1), C(0.5, 1.64, 6.4, 30)], [w("feasted"), C(0.5, 1.64, 6.8, 27)]]),
    arma: (t) => {
      PROV.pose({ ...baseProv(t), expr: "sorriso", suor: 0, cabGiro: -0.2, maoD: lado(PROV, 1, 0.42, 0.3) }, t); naMao(coxaProv, PROV, "D", new THREE.Euler(0, 0.4, 1.4));
      (travessa as any).coxas[0].visible = false;
      const c = smooth((t - w("king", 1) + 0.2) / 0.35), osc = t > w("feasted") ? 0.15 * Math.sin(t * 9) : 0;
      REI.pose({ ...baseRei(t), cabGiro: 0, expr: t > w("feasted") ? "feliz" : "sorriso", boca: t > w("feasted") ? 0.3 + 0.25 * Math.sin(t * 15) : 0, maoD: lado(REI, 1, 0.3, 0.25).lerp(boca(REI, 0.24, 0.1), c * (0.85 + osc)) }, t);
      naMao(coxaRei, REI, "D", new THREE.Euler(0, -0.3, 2.4));
    }, fundo: (g, c, t) => { tapete(g, c); tochas(g, c, t); }, frente: luzSalao },
  // "If he collapsed, the king had just escaped death."
  { t0: w("if", 1) - 0.07, t1: w("some") - 0.07, L: "salao", cam: soco(dinT(w("if", 1) - 0.07, C(-1.2, 1.5, 4.5, 34), [[w("collapsed") + 0.35, C(-0.9, 1.3, 2.8, 42)], [w("king", 2), C(0.5, 1.64, 6.4, 30)], [w("escaped"), C(0.5, 1.66, 6.9, 26)]]), [[w("collapsed") + 0.85 - (w("if", 1) - 0.07), 0.1]]),
    arma: (t) => {
      const g0 = w("collapsed") - 0.05, aperta = smooth((t - g0) / 0.25), cai = clamp((t - g0 - 0.45) / 0.42);
      const q = easeIn(cai) + (cai >= 1 ? Math.sin((t - g0 - 0.87) * 22) * 0.04 * Math.exp(-(t - g0 - 0.87) * 6) : 0);
      PROV.pose({ ...baseProv(t), giro: 0.35, expr: t > g0 + 0.2 ? "tonto" : "choque", boca: 0.7, tremor: aperta * (1 - cai), queda: q,
        maoD: aperta > 0.01 && cai < 0.3 ? lado(PROV, 1, 0.5, 0.3).lerp(lado(PROV, 0.25, 0.62, 0.16), aperta) : null, maoE: aperta > 0.01 && cai < 0.3 ? lado(PROV, -1, 0.5, 0.3).lerp(lado(PROV, -0.25, 0.62, 0.16), aperta) : null,
        bracoD: cai >= 0.3 ? [0.3, 1.2, 0.4] : undefined, bracoE: cai >= 0.3 ? [0.3, 1.2, 0.4] : undefined }, t);
      if (t < g0 + 0.3) naMao(coxaProv, PROV, "D", new THREE.Euler(0, 0.4, 1.4));
      else { const u = clamp((t - g0 - 0.3) / 0.45); coxaProv.visible = true; coxaProv.position.copy(W3(-1.05, lerp(1.05, 0.06, u * u), 8.6)); coxaProv.rotation.set(0, 0, 1.4 + u * 5); }
      (travessa as any).coxas[0].visible = false;
      const ch = smooth((t - w("king", 2) + 0.15) / 0.15);
      REI.pose({ ...baseRei(t), cabGiro: -0.35 * ch, expr: ch > 0.5 ? "choque" : "neutro", incl: -0.12 * ch, maoD: ch > 0.02 ? lado(REI, 1, 0.3, 0.25).lerp(lado(REI, 0.55, 0.82, 0.12), ch) : null, maoE: ch > 0.02 ? lado(REI, -1, 0.3, 0.25).lerp(lado(REI, -0.55, 0.82, 0.12), ch) : null }, t);
    }, fundo: (g, c, t) => { tapete(g, c); tochas(g, c, t); }, frente: luzSalao },
  // "Some kings even dipped a unicorn horn into their wine, believing it could detect poison."
  { t0: w("some") - 0.07, t1: w("it", 1) - 0.07, L: "salao", cam: soco(dinT(w("some") - 0.07, C(0.62, 1.62, 4.9, 36), [[w("unicorn"), C(0.8, 1.48, 5.8, 30)], [w("believing"), C(0.68, 1.58, 5.6, 32)], [w("poison", 1), C(0.92, 1.2, 6.8, 24)]]), [[w("poison", 1) - (w("some") - 0.07), 0.08]]),
    arma: (t) => {
      PROV.raiz.visible = false;
      const rim = mundo(tacaRei).add(new THREE.Vector3(0, 0.23, 0)), mergulho = smooth((t - w("wine") + 0.25) / 0.35) * 0.1;
      const desce = smooth((t - w("dipped") + 0.1) / 0.6);
      REI.raiz.updateMatrixWorld(true); const S = mundo(REI.ombro.D);
      const alto = S.clone().add(new THREE.Vector3(0.12, 0.25, 0.25)), baixo = rim.clone().add(S.clone().sub(rim).normalize().multiplyScalar(0.6));
      REI.pose({ ...baseRei(t), cabGiro: 0.35, cabIncl: 0.12, expr: t > w("detect") ? "bravo" : "neutro", olhar: [0.6, -0.5], maoD: alto.lerp(baixo, desce) }, t);
      const base = mundo(REI.mao.D), ponta = rim.clone().add(new THREE.Vector3(0, -mergulho, 0)), dir = ponta.clone().sub(base);
      const L = t > w("dipped") - 0.1 ? dir.length() : 0.62;
      chifre.visible = true; chifre.position.copy(base);
      chifre.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), t > w("dipped") - 0.1 ? dir.clone().normalize() : new THREE.Vector3(0.2, 1, 0.1).normalize().negate().multiplyScalar(-1));
      chifre.scale.set(1, L / 0.62, 1);
      (tacaRei as any).vinho.material = t > w("poison", 1) - 0.05 ? vinhoVerde : vinhoTinto;
    }, fundo: (g, c, t) => { tapete(g, c); tochas(g, c, t); },
    frente: (g, c, t) => { luzSalao(g, c, t);
      const [sx, sy, s] = naTela(c, mundo(tacaRei).add(new THREE.Vector3(0, 0.24, 0)));
      if (t > w("detect") - 0.2) for (let k = 0; k < 7; k++) { const a = t * 3 + k * 0.9, r = (0.1 + 0.04 * Math.sin(t * 5 + k)) * s; glow(g, sx + Math.cos(a) * r, sy + Math.sin(a) * r * 0.5 - 0.04 * s, 0.03 * s, "rgba(255,250,200,1)", 0.9); }
      const v = smooth((t - w("poison", 1) + 0.05) / 0.3);
      if (v > 0) { glow(g, sx, sy, 0.5 * s, "rgba(110,255,100,0.9)", 0.7 * v); for (let k = 0; k < 9; k++) { const ph = (t * 0.9 + hash(k)) % 1; g.globalAlpha = v * (1 - ph); g.fillStyle = "#9af08a"; g.strokeStyle = "#121118"; g.lineWidth = 2; g.beginPath(); g.arc(sx + (hash(k * 3) - 0.5) * 0.1 * s, sy - ph * 0.3 * s, 0.014 * s, 0, 7); g.fill(); g.stroke(); g.globalAlpha = 1; } } } },
  // "It was a narwhal tusk."
  { t0: w("it", 1) - 0.07, t1: w("the", 6) - 0.07, L: "mar", cam: dinT(w("it", 1) - 0.07, C(-1.5, 1.6, -7, 46), [[w("narwhal"), C(0.5, 2.1, -5, 42)], [w("tusk"), C(2.2, 2.4, -2.2, 36)]]),
    arma: (t) => {
      const u = clamp((t - w("narwhal") + 0.35) / 1.25), x = lerp(-4, 3.8, u), y = 3.6 * u * (1 - u) * 4 * 0.55 - 0.4;
      narval.position.copy(W3(x, y, 7)); narval.rotation.set(0, 0.25, Math.atan2(3.6 * 0.55 * 4 * (1 - 2 * u), 7.8) * 0.9); narval.visible = true;
    },
    fundo: (g, c, t) => { for (let k = 0; k < 10; k++) { const z = 3 + k * k * 2.2; g.strokeStyle = `rgba(210,235,255,${0.32 - k * 0.02})`; g.lineWidth = Math.max(1, 6 - k * 0.5); g.beginPath(); for (let x = -30; x <= 30; x += 0.5) { const [sx, sy] = P(c, x, 0.05 * Math.sin(x * 1.3 + t * 2.4 + k), z); x === -30 ? g.moveTo(sx, sy) : g.lineTo(sx, sy); } g.stroke(); } },
    frente: (g, c, t, lt) => {
      for (const [t0, x] of [[w("narwhal") - 0.3, -2.6], [w("narwhal") + 0.95, 3.1]]) { const a = t - t0; if (a > 0 && a < 1.2) for (let k = 0; k < 10; k++) { const ang = -Math.PI / 2 + (hash(k + x) - 0.5) * 2.2, d = a * (2 + hash(k * 7) * 2); const [sx, sy, s] = P(c, x + Math.cos(ang) * d * 0.5, Math.max(0, -Math.sin(ang) * d - 4.9 * a * a * 0.6), 7); puff(g, sx, sy, 0.22 * s * (1 - a / 1.2), [235, 245, 255], 0.85 * (1 - a / 1.2)); } }
      stamp(g, "NARWHAL TUSK", t - w("tusk"), VW * 0.7, VH * 0.24, -0.1, 96, "#e8f0ff"); void lt; } },
  // "The pay was good."
  { t0: w("the", 6) - 0.07, t1: w("surviving") - 0.07, L: "salao", cam: dinT(w("the", 6) - 0.07, C(-0.45, 1.75, 2.3, 42), [[w("good"), C(-1.25, 1.55, 4.9, 31)]]),
    arma: (t) => {
      const lanc = w("pay") - 0.05, u = clamp((t - lanc) / 0.45);
      REI.pose({ ...baseRei(t), cabGiro: -0.45, expr: "sorriso", maoE: lado(REI, -1, 0.35, 0.3).lerp(lado(REI, -0.9, 0.85, 0.35), smooth((t - lanc + 0.3) / 0.3) * (1 - smooth((t - lanc - 0.25) / 0.4))) }, t);
      const pegou = u >= 1;
      PROV.pose({ ...baseProv(t), giro: 0.5, expr: t > w("good") ? "feliz" : "preocupado", suor: t > w("good") ? 0 : 1, maoD: lado(PROV, 1, 0.3, 0.32).lerp(lado(PROV, 0.7, 0.55, 0.4), smooth((t - lanc) / 0.3)) }, t);
      if (u > 0 && !pegou) { const a = mundo(REI.mao.E), b = mundo(PROV.mao.D); sacoM.visible = true; sacoM.position.copy(a.lerp(b, u)).add(new THREE.Vector3(0, Math.sin(Math.PI * u) * 0.55, 0)); sacoM.rotation.z = u * 7; }
      else if (pegou) { naMao(sacoM, PROV, "D", new THREE.Euler(0, 0, 0)); }
      (travessa as any).coxas[0].visible = false;
    }, fundo: (g, c, t) => { tapete(g, c); tochas(g, c, t); }, frente: luzSalao },
  // "Surviving long enough to spend it was the hard part."
  { t0: w("surviving") - 0.07, t1: DUR, L: "salao", cam: dinT(w("surviving") - 0.07, C(-1.3, 1.58, 5.3, 30), [[w("spend"), C(-1.36, 1.6, 5.75, 27)], [w("hard"), C(-1.4, 1.62, 6.15, 23)], [w("part") + 0.6, C(-1.4, 1.63, 6.3, 22)]]),
    arma: (t) => {
      REI.pose({ ...baseRei(t), cabGiro: -0.4, expr: "sorriso" }, t);
      PROV.pose({ ...baseProv(t), giro: 0.45, cabGiro: lerp(-0.1, 0.25, smooth((t - w("spend")) / 0.4)), cabIncl: 0.12 * smooth((t - w("spend")) / 0.4), olhar: t > w("spend") ? [0.5, -0.6] : [0, 0], expr: t > w("hard") ? "choque" : "preocupado", tremor: t > w("hard") ? 0.6 : 0, maoD: lado(PROV, 1, 0.3, 0.3) }, t);
      naMao(sacoM, PROV, "D"); (travessa as any).coxas[0].visible = false;
    }, fundo: (g, c, t) => { tapete(g, c); tochas(g, c, t); },
    frente: (g, c, t) => { luzSalao(g, c, t); const f = smooth((t - 26.6) / 0.8); if (f > 0) { g.fillStyle = `rgba(8,4,10,${0.82 * f})`; g.fillRect(0, 0, VW, VH); bigText(g, "THE POISON TASTER", t - 26.9, 3.2, VH * 0.44, 118, "#f4ead6", "Medieval Stories"); } } },
];

// ---------------- quadro ----------------
export const quadro = (g: CanvasRenderingContext2D, t: number) => {
  const sh = SH.find((s) => t >= s.t0 && t < s.t1) ?? SH[SH.length - 1], lt = t - sh.t0, u = clamp(lt / (sh.t1 - sh.t0));
  const c = sh.cam(u, lt), L = lugar(sh.L);
  c.x += Math.sin(t * 0.7) * 0.012; c.y += Math.sin(t * 0.9 + 1) * 0.008;
  if (L.sky) skyGrad(g, c, L.sky[0], L.sky[1]); else { g.fillStyle = "#1a1412"; g.fillRect(0, 0, VW, VH); }
  drawGround(g, c, L.ground);
  for (const l of L.layers) if (l.z > 5) drawLayer(g, c, l);
  sh.fundo?.(g, c, t, lt);
  salao.visible = sh.L === "salao"; mar.visible = sh.L === "mar";
  if (sh.L !== "castelo") {
    esconde(); sh.arma?.(t, lt);
    sol.color.set(sh.L === "mar" ? "#fff4e8" : "#ffd8a8");
    g.drawImage(render3(c), 0, 0);
  }
  for (const l of L.layers) if (l.z <= 5) drawLayer(g, c, l);
  sh.frente?.(g, c, t, lt);
  if (sh.L === "salao") tint(g, "#ffb070", 0.08, "soft-light");
  post(g, t, 0.5);
  if (t < 0.25) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.25})`; g.fillRect(0, 0, VW, VH); }
};
export const PLANOS = SH.map((s) => [s.t0, s.t1]);
