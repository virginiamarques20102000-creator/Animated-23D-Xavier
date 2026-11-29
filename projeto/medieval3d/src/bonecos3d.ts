// Bonecos 3D "de desenho": sombreado em 3 tons (toon), contorno preto (casca invertida), cabeça grande,
// rosto com expressões, braços com cinemática inversa (a mão vai até um ponto do mundo) e figurinos medievais.
import * as THREE from "three";

const TOON = (() => { const d = new Uint8Array([95, 95, 95, 255, 175, 175, 175, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const MATS = new Map<string, THREE.Material>();
export const toon = (cor: string, emiss = 0) => { const k = cor + "|" + emiss; let m = MATS.get(k); if (!m) { m = new THREE.MeshToonMaterial({ color: cor, gradientMap: TOON, emissive: emiss ? cor : "#000000", emissiveIntensity: emiss }); MATS.set(k, m); } return m; };
const INKS = new Map<number, THREE.Material>();
export const tintaMat = (w: number) => { let m = INKS.get(w); if (!m) { m = new THREE.ShaderMaterial({ side: THREE.BackSide,
  vertexShader: `void main(){ vec3 p = position + normalize(normal) * ${w.toFixed(4)}; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`,
  fragmentShader: `void main(){ gl_FragColor = vec4(0.071, 0.067, 0.094, 1.0); }` }); INKS.set(w, m); } return m; };
/** malha com material toon e contorno (casca para trás, inflada pela normal) */
export const peca = (geo: THREE.BufferGeometry, cor: string | THREE.Material, pai?: THREE.Object3D, tinta = 0.012) => {
  const m = new THREE.Mesh(geo, typeof cor === "string" ? toon(cor) : cor);
  if (tinta) m.add(new THREE.Mesh(geo, tintaMat(tinta)));
  pai?.add(m); return m;
};
const cap = (r: number, len: number) => { const g = new THREE.CapsuleGeometry(r, len, 6, 14); g.translate(0, -len / 2 - r * 0.3, 0); return g; };
const esf = (r: number, s = 20) => new THREE.SphereGeometry(r, s, Math.round(s * 0.75));

export type Figurino = { pele?: string; tunica: string; tunica2?: string; calca: string; bota: string; chapeu?: "coroa" | "capuz" | "elmo" | null; barba?: string; manto?: string; cinto?: string; arminho?: boolean; lanca?: boolean; corChapeu?: string };
export type Expr = "neutro" | "sorriso" | "feliz" | "boca" | "choque" | "preocupado" | "bravo" | "tonto" | "mastigando";
export type Pose = {
  giro?: number; incl?: number; queda?: number; agacha?: number;
  cabGiro?: number; cabIncl?: number; cabLado?: number;
  maoD?: THREE.Vector3 | null; maoE?: THREE.Vector3 | null;   // alvos no MUNDO (three) para a mão direita da tela (+x) e a esquerda
  bracoD?: [number, number, number]; bracoE?: [number, number, number]; // sem alvo: [frente, abre, cotovelo] (rad)
  expr?: Expr; piscar?: number; olhar?: [number, number]; boca?: number; suor?: number; respira?: number; tremor?: number;
  passo?: number;
};

export class Boneco {
  raiz = new THREE.Group(); quadril = new THREE.Group(); tronco = new THREE.Group(); cabeca = new THREE.Group();
  ombro: Record<"D" | "E", THREE.Group> = { D: new THREE.Group(), E: new THREE.Group() };
  cotovelo: Record<"D" | "E", THREE.Group> = { D: new THREE.Group(), E: new THREE.Group() };
  mao: Record<"D" | "E", THREE.Group> = { D: new THREE.Group(), E: new THREE.Group() };
  perna: Record<"D" | "E", THREE.Group> = { D: new THREE.Group(), E: new THREE.Group() };
  joelho: Record<"D" | "E", THREE.Group> = { D: new THREE.Group(), E: new THREE.Group() };
  olhos: THREE.Mesh[] = []; pupilas: THREE.Mesh[] = []; sobr: THREE.Mesh[] = [];
  bocaReta: THREE.Mesh; bocaAberta: THREE.Mesh; bocaSorriso: THREE.Mesh; gota: THREE.Mesh; sombra: THREE.Mesh;
  L1 = 0.27; L2 = 0.27; R = 0.235;
  constructor(public F: Figurino) {
    const pele = F.pele ?? "#f4e4d2", R = this.R;
    this.raiz.add(this.quadril); this.quadril.position.y = 0.8;
    // pernas
    for (const [k, s] of [["D", 1], ["E", -1]] as const) {
      const p = this.perna[k]; p.position.set(0.1 * s, 0, 0); this.quadril.add(p);
      peca(cap(0.075, 0.28), F.calca, p); this.joelho[k].position.y = -0.4; p.add(this.joelho[k]);
      peca(cap(0.07, 0.26), F.calca, this.joelho[k]);
      const b = peca(esf(0.085), F.bota, this.joelho[k]); b.scale.set(0.95, 0.7, 1.4); b.position.set(0, -0.37, 0.04);
    }
    // tronco (feijão torneado)
    this.quadril.add(this.tronco); this.tronco.position.y = -0.04;
    const perf: THREE.Vector2[] = []; for (let i = 0; i <= 16; i++) { const u = i / 16, y = u * 0.66; const r = 0.27 * (1 - 0.18 * u) * Math.sin(Math.PI * (0.06 + 0.9 * u)) ** 0.25 * (u > 0.85 ? Math.sqrt((1 - u) / 0.15) : 1); perf.push(new THREE.Vector2(Math.max(0.001, r), y)); }
    const corpo = peca(new THREE.LatheGeometry(perf, 28), F.tunica, this.tronco, 0.013); corpo.scale.set(1, 1, 0.82);
    if (F.cinto) { const c = peca(new THREE.TorusGeometry(0.25, 0.025, 8, 28), F.cinto, this.tronco, 0.008); c.rotation.x = Math.PI / 2; c.position.y = 0.18; c.scale.set(1, 0.82, 1); }
    if (F.tunica2) { const f = peca(new THREE.BoxGeometry(0.1, 0.5, 0.05), F.tunica2, this.tronco, 0.008); f.position.set(0, 0.32, 0.2); }
    if (F.arminho) { const gola = peca(new THREE.TorusGeometry(0.17, 0.06, 10, 24), "#f6f2ea", this.tronco, 0.01); gola.rotation.x = Math.PI / 2; gola.position.y = 0.6;
      for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2, d = peca(esf(0.012, 8), "#161218", gola, 0); d.position.set(Math.cos(a) * 0.17, Math.sin(a) * 0.17, -0.055); } }
    if (F.manto) { // manto longo até o chão (cobre as pernas)
      const m = peca(new THREE.CylinderGeometry(0.26, 0.42, 0.95, 28, 1, true), new THREE.MeshToonMaterial({ color: F.manto, gradientMap: TOON, side: THREE.DoubleSide }), this.quadril, 0.013);
      m.position.y = -0.36; m.scale.z = 0.85;
      const b = peca(new THREE.TorusGeometry(0.42, 0.04, 8, 30), "#f6f2ea", m, 0.008); b.rotation.x = Math.PI / 2; b.position.y = -0.47;
    }
    // braços
    for (const [k, s] of [["D", 1], ["E", -1]] as const) {
      const o = this.ombro[k]; o.position.set(0.25 * s, 0.53, 0); this.tronco.add(o);
      peca(cap(0.058, this.L1 - 0.06), F.tunica, o); this.cotovelo[k].position.y = -this.L1; o.add(this.cotovelo[k]);
      peca(cap(0.052, this.L2 - 0.06), F.tunica, this.cotovelo[k]);
      this.mao[k].position.y = -this.L2; this.cotovelo[k].add(this.mao[k]); peca(esf(0.062), pele, this.mao[k]);
    }
    // cabeça
    this.tronco.add(this.cabeca); this.cabeca.position.y = 0.66 + R * 0.92;
    peca(esf(R, 32), pele, this.cabeca, 0.014);
    const naCabeca = (m: THREE.Object3D, x: number, y: number, fora = 0) => { const d = new THREE.Vector3(x, y, Math.sqrt(Math.max(0.05, 1 - x * x - y * y))).normalize(); m.position.copy(d.multiplyScalar(R + fora)); m.lookAt(m.position.clone().multiplyScalar(2)); this.cabeca.add(m); return m; };
    for (const s of [1, -1]) {
      const o = peca(esf(0.056, 18), new THREE.MeshToonMaterial({ color: "#ffffff", gradientMap: TOON }), undefined, 0.009); o.scale.set(1, 1.12, 0.45); naCabeca(o, 0.33 * s, 0.1, -0.012); this.olhos.push(o);
      const p = new THREE.Mesh(esf(0.03, 14), toon("#121118")); p.position.z = 0.045; p.scale.set(1, 1, 0.6); o.add(p); this.pupilas.push(p);
      const b = new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.022, 0.02), toon(F.barba ?? "#2a1d16")); naCabeca(b, 0.33 * s, 0.38, 0.004); this.sobr.push(b);
    }
    const nariz = peca(esf(0.032, 12), pele, undefined, 0.006); naCabeca(nariz, 0, -0.06, 0.008);
    this.bocaReta = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.014, 0.01), toon("#2a1418")); naCabeca(this.bocaReta, 0, -0.36, 0.006);
    this.bocaAberta = new THREE.Mesh(esf(0.045, 16), toon("#5a1a20")); this.bocaAberta.scale.set(1, 1, 0.3); naCabeca(this.bocaAberta, 0, -0.38, 0.0);
    this.bocaSorriso = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.009, 6, 16, Math.PI), toon("#2a1418")); naCabeca(this.bocaSorriso, 0, -0.33, 0.004); this.bocaSorriso.rotateZ(Math.PI);
    this.gota = new THREE.Mesh(esf(0.022, 10), toon("#8fd0ff", 0.4)); this.gota.scale.set(0.8, 1.3, 0.6); naCabeca(this.gota, -0.62, 0.42, 0.02);
    if (F.barba) {
      const bb = peca(esf(0.17, 22), F.barba, this.cabeca, 0.012); bb.scale.set(1.05, 0.95, 0.6); bb.position.set(0, -0.17, 0.11);
      for (const s of [1, -1]) { const m = peca(esf(0.05, 12), F.barba, undefined, 0.006); m.scale.set(1.3, 0.5, 0.5); naCabeca(m, 0.13 * s, -0.26, 0.01); m.rotateZ(-0.3 * s); }
      this.bocaReta.position.multiplyScalar(1.12); this.bocaAberta.position.multiplyScalar(1.12); this.bocaSorriso.position.multiplyScalar(1.12);
    }
    if (F.chapeu === "coroa") {
      const c = new THREE.Group(); c.position.y = R * 0.78; this.cabeca.add(c);
      peca(new THREE.CylinderGeometry(0.16, 0.15, 0.08, 24, 1, true), new THREE.MeshToonMaterial({ color: "#f0b832", gradientMap: TOON, side: THREE.DoubleSide, emissive: "#6a4a08", emissiveIntensity: 0.3 }), c, 0.01);
      for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2, sp = peca(new THREE.ConeGeometry(0.03, 0.09, 8), "#f0b832", c, 0.007); sp.position.set(Math.sin(a) * 0.155, 0.08, Math.cos(a) * 0.155);
        const j = peca(esf(0.018, 8), ["#c0283a", "#2a6fd0", "#2a9a4a"][i % 3], c, 0.004); j.position.set(Math.sin(a) * 0.165, 0.0, Math.cos(a) * 0.165); }
    } else if (F.chapeu === "capuz") {
      const cor = F.corChapeu ?? "#4f6b3a";
      const h = peca(new THREE.SphereGeometry(R * 1.07, 28, 20, 0, Math.PI * 2, 0, Math.PI * 0.55), cor, this.cabeca, 0.013); h.rotation.x = -0.35; h.position.set(0, 0.01, -0.02);
      const ponta = peca(new THREE.ConeGeometry(0.08, 0.3, 12), cor, this.cabeca, 0.01); ponta.position.set(0, 0.12, -0.27); ponta.rotation.x = -2.0;
      const gola = peca(new THREE.TorusGeometry(0.19, 0.06, 10, 24), cor, this.tronco, 0.01); gola.rotation.x = Math.PI / 2; gola.position.y = 0.62;
    } else if (F.chapeu === "elmo") {
      const e = peca(new THREE.SphereGeometry(R * 1.08, 28, 18, 0, Math.PI * 2, 0, Math.PI * 0.5), "#9aa2ac", this.cabeca, 0.013); e.position.y = 0.02;
      const aba = peca(new THREE.TorusGeometry(R * 1.06, 0.018, 8, 30), "#7a828c", this.cabeca, 0.006); aba.rotation.x = Math.PI / 2; aba.position.y = 0.03;
      const naso = peca(new THREE.BoxGeometry(0.03, 0.14, 0.03), "#9aa2ac", this.cabeca, 0.006); naso.position.set(0, 0.0, R * 1.03);
    }
    if (F.lanca) { const l = peca(new THREE.CylinderGeometry(0.018, 0.018, 2.3, 8), "#6a4426", this.mao.D, 0.006); l.position.y = 0.2; const pt = peca(new THREE.ConeGeometry(0.05, 0.22, 4), "#c8ced6", l, 0.006); pt.position.y = 1.25; }
    // sombra no chão (o chão é 2D: a sombra é uma mancha desenhada pelo three por cima dele)
    const sc = document.createElement("canvas"); sc.width = sc.height = 64; const sg = sc.getContext("2d")!; const gr = sg.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(20,10,24,0.55)"); gr.addColorStop(1, "rgba(20,10,24,0)"); sg.fillStyle = gr; sg.fillRect(0, 0, 64, 64);
    this.sombra = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.7), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false }));
    this.sombra.rotation.x = -Math.PI / 2; this.sombra.position.y = 0.004; this.sombra.renderOrder = -1; this.raiz.add(this.sombra);
  }
  /** coloca no mundo: x, z do motor 2D (z cresce para longe) */
  onde(x: number, z: number, y = 0) { this.raiz.position.set(x, y, -z); return this; }
  // braço: mão até um ponto do mundo (IK de 2 ossos, cotovelo para baixo e para fora)
  private ik(k: "D" | "E", alvoMundo: THREE.Vector3) {
    const o = this.ombro[k], s = k === "D" ? 1 : -1;
    this.tronco.updateMatrixWorld(true);
    const S = new THREE.Vector3(); o.getWorldPosition(S);
    const T = alvoMundo.clone(), d = T.clone().sub(S); let L = d.length(); const Lmax = this.L1 + this.L2 - 0.005;
    if (L > Lmax) { d.setLength(Lmax); L = Lmax; }
    const dir = d.clone().normalize();
    const polo = new THREE.Vector3(0.5 * s, -1, -0.4).applyQuaternion(this.tronco.getWorldQuaternion(new THREE.Quaternion())).normalize();
    const n = dir.clone().cross(polo).normalize(); if (n.lengthSq() < 1e-6) n.set(1, 0, 0);
    const a = Math.acos(Math.min(1, Math.max(-1, (this.L1 ** 2 + L * L - this.L2 ** 2) / (2 * this.L1 * L))));
    const u = dir.clone().applyAxisAngle(n, -a);
    const E = S.clone().add(u.clone().multiplyScalar(this.L1)), f = S.clone().add(d).sub(E).normalize();
    // de mundo para o espaço do pai do ombro
    const qPai = this.tronco.getWorldQuaternion(new THREE.Quaternion()).invert();
    const uL = u.clone().applyQuaternion(qPai), q1 = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), uL);
    o.quaternion.copy(q1);
    const fL = f.clone().applyQuaternion(qPai).applyQuaternion(q1.clone().invert());
    this.cotovelo[k].quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), fL);
  }
  pose(P: Pose, t = 0) {
    const r = this.raiz, resp = P.respira ?? 1;
    r.rotation.set(0, P.giro ?? 0, 0);
    this.quadril.rotation.set(0, 0, 0); this.quadril.position.set((P.tremor ?? 0) * Math.sin(t * 47) * 0.012, 0.8 - (P.agacha ?? 0) * 0.15, 0);
    if (P.queda) { r.rotation.z = P.queda * 1.5; r.position.y = Math.sin(P.queda * Math.PI / 2) * 0.12; } else r.position.y = 0;
    this.tronco.rotation.set(P.incl ?? 0, 0, 0); this.tronco.scale.set(1, 1 + 0.012 * resp * Math.sin(t * 2.2), 1);
    this.cabeca.rotation.set(P.cabIncl ?? 0, (P.cabGiro ?? 0) + 0.03 * Math.sin(t * 0.9), (P.cabLado ?? 0) + 0.02 * Math.sin(t * 1.3));
    const ps = P.passo ?? 0;
    for (const [k, s] of [["D", 1], ["E", -1]] as const) { this.perna[k].rotation.set(Math.sin(ps) * 0.45 * s - (P.agacha ?? 0) * 0.5, 0, 0.03 * s); this.joelho[k].rotation.set(Math.max(0, -Math.sin(ps) * s) * 0.7 + (P.agacha ?? 0) * 0.9, 0, 0); }
    for (const [k, s] of [["D", 1], ["E", -1]] as const) {
      const alvo = k === "D" ? P.maoD : P.maoE;
      if (alvo) this.ik(k, alvo);
      else { const b = (k === "D" ? P.bracoD : P.bracoE) ?? [0.1, 0.12, 0.25]; this.ombro[k].rotation.set(-b[0] + 0.04 * Math.sin(t * 1.7 + s), 0, b[1] * s, "ZXY"); this.cotovelo[k].rotation.set(-b[2], 0, 0); }
    }
    // rosto
    const e = P.expr ?? "neutro", pisc = P.piscar ?? 0;
    const oy = e === "feliz" ? 0.25 : e === "tonto" ? 0.12 : e === "choque" ? 1.3 : e === "bravo" ? 0.75 : 1;
    const fechado = e === "feliz" || e === "tonto"; this.olhos.forEach((o) => { o.scale.set(e === "choque" ? 1.2 : 1, fechado ? 0.16 : 1.12 * oy * (1 - 0.9 * pisc), 0.45); ((o as THREE.Mesh).material as THREE.MeshToonMaterial).color.set(fechado || pisc > 0.6 ? "#2a1a1e" : "#ffffff"); });
    const [lx, ly] = P.olhar ?? [0, 0];
    this.pupilas.forEach((p) => { p.position.set(lx * 0.018, ly * 0.018, 0.045); p.scale.setScalar(e === "choque" ? 0.75 : 1); p.scale.z = 0.6; p.visible = e !== "feliz" && e !== "tonto"; });
    const inc = e === "bravo" ? 0.35 : e === "preocupado" || e === "tonto" ? -0.4 : e === "choque" ? -0.15 : e === "sorriso" || e === "feliz" ? -0.05 : 0.08;
    this.sobr.forEach((b, i) => { const s = i === 0 ? 1 : -1; b.rotation.z = inc * s; b.position.y = this.sobr0(i) + (e === "choque" ? 0.025 : e === "bravo" ? -0.01 : 0); });
    const ab = P.boca ?? (e === "choque" ? 1 : e === "boca" ? 0.8 : e === "mastigando" ? 0.25 + 0.25 * Math.sin(t * 15) : 0);
    this.bocaAberta.visible = ab > 0.05; this.bocaAberta.scale.set(e === "choque" ? 0.8 : 1, 0.25 + ab * 0.85, 0.3);
    this.bocaSorriso.visible = !this.bocaAberta.visible && (e === "sorriso" || e === "feliz");
    this.bocaReta.visible = !this.bocaAberta.visible && !this.bocaSorriso.visible;
    this.bocaReta.rotation.z = e === "preocupado" ? 0.25 : 0;
    this.gota.visible = (P.suor ?? 0) > 0.05; this.gota.position.y = this.gota0 - ((t * 0.12) % 0.06);
  }
  private _s0: number[] = []; private gota0 = 0;
  sobr0(i: number) { if (this._s0.length === 0) { this._s0 = this.sobr.map((b) => b.position.y); this.gota0 = this.gota.position.y; } return this._s0[i]; }
}
