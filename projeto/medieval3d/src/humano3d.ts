// Personagens humanos de proporção real: o manequim da Universal Animation Library (Quaternius, CC0, 53 ossos com dedos)
// vestido por código (cor da roupa por osso, misturada pelos pesos da pele), com rosto, cabelo, barba, coroa e capuz
// presos ao osso da cabeça, e animado com os movimentos de captura da biblioteca (andar, parado, conversar sentado,
// golpe no peito, morte, pegar na mesa...). Sombreado toon + contorno preto para casar com o cenário pintado.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { clone as cloneSk } from "three/examples/jsm/utils/SkeletonUtils.js";
import { peca, toon } from "./bonecos3d";

const TOON = (() => { const d = new Uint8Array([105, 105, 105, 255, 185, 185, 185, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
let BASE: { cena: THREE.Group; clips: Map<string, THREE.AnimationClip> } | null = null;
export const carregar = async (url: string) => {
  const g = await new GLTFLoader().loadAsync(url);
  BASE = { cena: g.scene, clips: new Map(g.animations.map((a) => [a.name, a])) };
};
// contorno para malha com esqueleto: casca para trás empurrada pela normal JÁ deformada pelos ossos
const contornoPele = (w: number) => { const m = new THREE.MeshBasicMaterial({ color: "#121118", side: THREE.BackSide });
  m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace("#include <project_vertex>", `transformed += normalize(objectNormal) * ${w.toFixed(4)};\n#include <project_vertex>`); }; return m; };

export type Roupa = { pele: string; tronco: string; manga?: string; calca: string; bota: string; luva?: string; saia?: string;
  cabelo?: string; barba?: string; bigode?: string; chapeu?: "coroa" | "capuz" | "elmo" | null; corChapeu?: string; gola?: string; cinto?: string; olhos?: string; sobr?: string };
const regiao = (nome: string) => /head|neck/.test(nome) ? "pele" : /hand|f_|thumb/.test(nome) ? "mao" : /upper_arm|forearm/.test(nome) ? "manga" : /shoulder|spine|hips/.test(nome) ? "tronco" : /thigh/.test(nome) ? "coxa" : /shin/.test(nome) ? "canela" : /foot|toe/.test(nome) ? "bota" : "tronco";

export type Expr = "neutro" | "sorriso" | "feliz" | "choque" | "preocupado" | "bravo" | "dor" | "mastigando" | "fechado";
export type Seg = { clip: string; t0: number; off?: number; vel?: number; loop?: boolean };

export class Humano {
  raiz = new THREE.Group(); corpo!: THREE.Object3D; mixer!: THREE.AnimationMixer; ossos = new Map<string, THREE.Bone>();
  acoes = new Map<string, THREE.AnimationAction>();
  rosto = new THREE.Group(); palp: THREE.Mesh[] = []; iris: THREE.Mesh[] = []; sobr: THREE.Mesh[] = []; boca!: THREE.Mesh; dentes!: THREE.Mesh; lb!: THREE.Mesh; gota!: THREE.Mesh;
  cab = { c: new THREE.Vector3(), r: new THREE.Vector3() };
  constructor(public R: Roupa) {
    if (!BASE) throw new Error("carregar() antes");
    this.corpo = cloneSk(BASE.cena); this.raiz.add(this.corpo);
    this.corpo.traverse((o: any) => { if (o.isBone) this.ossos.set(o.name, o); });
    const cores: Record<string, THREE.Color> = { pele: new THREE.Color(R.pele), mao: new THREE.Color(R.luva ?? R.pele), manga: new THREE.Color(R.manga ?? R.tronco), tronco: new THREE.Color(R.tronco),
      coxa: new THREE.Color(R.saia ?? R.calca), canela: new THREE.Color(R.calca), bota: new THREE.Color(R.bota) };
    const malhas: THREE.SkinnedMesh[] = []; this.corpo.traverse((o: any) => { if (o.isSkinnedMesh) malhas.push(o); });
    const hmin = new THREE.Vector3(1e9, 1e9, 1e9), hmax = new THREE.Vector3(-1e9, -1e9, -1e9);
    this.corpo.updateMatrixWorld(true);
    const wp = (n: string) => this.osso(n).getWorldPosition(new THREE.Vector3());
    // eixos dos ossos em repouso (para a roupa: tecido arredondado, sem músculos aparecendo)
    const eixo: Record<string, [THREE.Vector3, THREE.Vector3]> = { tronco: [wp("DEF-hips"), wp("DEF-neck")] };
    for (const s of ["L", "R"]) { eixo["upper_arm" + s] = [wp("DEF-upper_arm." + s), wp("DEF-forearm." + s)]; eixo["forearm" + s] = [wp("DEF-forearm." + s), wp("DEF-hand." + s)];
      eixo["thigh" + s] = [wp("DEF-thigh." + s), wp("DEF-shin." + s)]; eixo["shin" + s] = [wp("DEF-shin." + s), wp("DEF-foot." + s)]; }
    const perto = (p: THREE.Vector3, [a, b]: [THREE.Vector3, THREE.Vector3]) => { const ab = b.clone().sub(a), u = THREE.MathUtils.clamp(p.clone().sub(a).dot(ab) / ab.lengthSq(), 0, 1); return a.clone().add(ab.multiplyScalar(u)); };
    for (const m of malhas) {
      const geo = m.geometry.clone(); m.geometry = geo;
      const si = geo.getAttribute("skinIndex"), sw = geo.getAttribute("skinWeight"), pos = geo.getAttribute("position"), nor = geo.getAttribute("normal"), n = pos.count, col = new Float32Array(n * 3);
      const nomes = m.skeleton.bones.map((b) => b.name);
      // raio médio do tronco por altura (2 cm), para alisar peito e barriga como um tecido
      const faixa = new Map<number, [number, number]>();
      const reg: string[] = [], dom: string[] = [];
      for (let i = 0; i < n; i++) { let melhor = 0, mb = ""; for (let k = 0; k < 4; k++) { const wgt = sw.getComponent(i, k); if (wgt > melhor) { melhor = wgt; mb = nomes[si.getComponent(i, k)]; } } dom.push(mb); reg.push(regiao(mb));
        if (reg[i] === "tronco") { const p = new THREE.Vector3().fromBufferAttribute(pos, i), q = perto(p, eixo.tronco), d = p.distanceTo(q), b = Math.round(p.y / 0.02), f = faixa.get(b) ?? [0, 0]; f[0] += d; f[1]++; faixa.set(b, f); } }
      for (let i = 0; i < n; i++) {
        const c = new THREE.Color(0, 0, 0), mb = dom[i], rg = reg[i];
        for (let k = 0; k < 4; k++) { const wgt = sw.getComponent(i, k); if (wgt <= 0) continue; const nm = nomes[si.getComponent(i, k)]; c.add(cores[regiao(nm)].clone().multiplyScalar(wgt)); }
        const p = new THREE.Vector3().fromBufferAttribute(pos, i);
        const chave = rg === "tronco" ? "tronco" : mb.replace("DEF-", "").replace(".", "");
        const ax = eixo[chave];
        if (ax && rg !== "pele" && rg !== "mao" && rg !== "bota") {
          const q = perto(p, ax), rad = p.clone().sub(q); let d = rad.length(); rad.normalize();
          if (rg === "tronco") { const f = faixa.get(Math.round(p.y / 0.02)); if (f) d = 0.3 * d + 0.7 * (f[0] / f[1]); d += 0.024; } else d = 0.6 * d + 0.4 * (rg === "manga" ? 0.05 : 0.075) + 0.01;
          p.copy(q).add(rad.clone().multiplyScalar(d)); pos.setXYZ(i, p.x, p.y, p.z);
          const nn = new THREE.Vector3().fromBufferAttribute(nor, i).lerp(rad, 0.92).normalize(); nor.setXYZ(i, nn.x, nn.y, nn.z);
        }
        if (R.saia === undefined && /thigh/.test(mb) && p.y > 0.78) c.copy(cores.tronco);
        col.set([c.r, c.g, c.b], i * 3);
        if (/head/.test(mb)) { hmin.min(p); hmax.max(p); }
      }
      geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
      m.material = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: TOON });
      const ink = new THREE.SkinnedMesh(geo, contornoPele(0.012)); ink.bind(m.skeleton, m.bindMatrix); ink.frustumCulled = m.frustumCulled = false; m.parent!.add(ink);
      // saia da túnica (ou manto até o chão): tecido preso ao quadril e às coxas, acompanha as pernas
      const hips = wp("DEF-hips"), cint = hips.y + 0.1, fim = R.saia ? 0.06 : 0.5, r0 = (faixa.get(Math.round(cint / 0.02))?.[0] ?? 0.15) / (faixa.get(Math.round(cint / 0.02))?.[1] ?? 1) + 0.03;
      const perf: THREE.Vector2[] = []; const N = 10; for (let k = 0; k <= N; k++) { const v = k / N; perf.push(new THREE.Vector2(r0 + (R.saia ? 0.2 : 0.09) * Math.pow(v, 1.2) + 0.02 * Math.sin(v * Math.PI), cint - (cint - fim) * v)); }
      const sg = new THREE.LatheGeometry(perf.reverse(), 36); sg.translate(hips.x, 0, hips.z + 0.01);
      const sp = sg.getAttribute("position"), ix = new Uint16Array(sp.count * 4), ws = new Float32Array(sp.count * 4);
      const bi = (nm: string) => m.skeleton.bones.findIndex((b) => b.name === nm.replace(/\./g, ""));
      const iH = bi("DEF-hips"), iL = bi("DEF-thigh.L"), iR = bi("DEF-thigh.R"), xL = wp("DEF-thigh.L").x;
      for (let i = 0; i < sp.count; i++) { const v = (cint - sp.getY(i)) / (cint - fim), dx = sp.getX(i) - hips.x, ladoL = THREE.MathUtils.clamp(0.5 + (Math.sign(xL - hips.x) * dx) / (r0 * 1.2), 0, 1), k = 0.75 * THREE.MathUtils.smoothstep(v, 0.05, 0.9);
        ix.set([iH, iL, iR, 0], i * 4); ws.set([1 - k, k * ladoL, k * (1 - ladoL), 0], i * 4); }
      sg.setAttribute("skinIndex", new THREE.Uint16BufferAttribute(ix, 4)); sg.setAttribute("skinWeight", new THREE.Float32BufferAttribute(ws, 4));
      const saia = new THREE.SkinnedMesh(sg, new THREE.MeshToonMaterial({ color: R.saia ?? R.tronco, gradientMap: TOON, side: THREE.DoubleSide })); saia.bind(m.skeleton, m.bindMatrix); saia.frustumCulled = false; m.parent!.add(saia);
      const sink = new THREE.SkinnedMesh(sg, contornoPele(0.01)); sink.bind(m.skeleton, m.bindMatrix); sink.frustumCulled = false; m.parent!.add(sink);
      if (R.cinto) { const cg = new THREE.TorusGeometry(r0 + 0.005, 0.02, 8, 36); cg.rotateX(Math.PI / 2); cg.translate(hips.x, cint - 0.01, hips.z + 0.01);
        const cp = cg.getAttribute("position"); cg.setAttribute("skinIndex", new THREE.Uint16BufferAttribute(new Uint16Array(cp.count * 4).map((_, j) => (j % 4 === 0 ? iH : 0)), 4)); cg.setAttribute("skinWeight", new THREE.Float32BufferAttribute(new Float32Array(cp.count * 4).map((_, j) => (j % 4 === 0 ? 1 : 0)), 4));
        const cm = new THREE.SkinnedMesh(cg, toon(R.cinto)); cm.bind(m.skeleton, m.bindMatrix); cm.frustumCulled = false; m.parent!.add(cm); }
    }
    this.cab.c.copy(hmin).add(hmax).multiplyScalar(0.5); this.cab.r.copy(hmax).sub(hmin).multiplyScalar(0.5);
    this.montarRosto();
    this.mixer = new THREE.AnimationMixer(this.corpo);
    for (const [nome, clip] of BASE.clips) { const a = this.mixer.clipAction(clip); a.play(); a.enabled = true; a.setEffectiveWeight(0); this.acoes.set(nome, a); }
  }
  osso(n: string) { const b = this.ossos.get(n) ?? this.ossos.get(n.replace(/\./g, "")); if (!b) throw new Error("osso " + n); return b; }
  private montarRosto() {
    const R = this.R, { c, r } = this.cab, cabeca = this.osso("DEF-head");
    this.corpo.updateMatrixWorld(true);
    const g = this.rosto; g.position.set(0, 0, 0);
    // a cabeça do manequim é um ovo: as peças ficam na superfície da frente (z = c.z + r.z)
    const frente = (x: number, y: number, fora = 0) => { const nx = x, ny = y, nz = Math.sqrt(Math.max(0.06, 1 - nx * nx - ny * ny)); return new THREE.Vector3(c.x + nx * r.x * 1.0, c.y + ny * r.y, c.z + nz * r.z + fora); };
    const pele = R.pele, olho = R.olhos ?? "#4a3020";
    for (const s of [1, -1]) {
      const p = frente(0.36 * s, 0.12);
      const bran = peca(new THREE.SphereGeometry(0.022, 16, 12), "#fbfaf6", g, 0.004); bran.position.copy(p).add(new THREE.Vector3(0, 0, -0.008)); bran.scale.set(1.2, 0.9, 0.7);
      const ir = new THREE.Mesh(new THREE.SphereGeometry(0.0125, 12, 10), toon(olho)); ir.position.copy(bran.position).add(new THREE.Vector3(0, 0, 0.0135)); ir.scale.set(1, 1, 0.6); g.add(ir); this.iris.push(ir);
      const pu = new THREE.Mesh(new THREE.SphereGeometry(0.005, 8, 6), toon("#0c0a0c")); pu.position.set(0, 0, 0.009); ir.add(pu);
      const pa = peca(new THREE.SphereGeometry(0.024, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), pele, g, 0.003); pa.position.copy(bran.position); pa.scale.set(1.2, 1, 0.85); this.palp.push(pa);
      const sb = peca(new THREE.CapsuleGeometry(0.0075, 0.034, 4, 8), R.sobr ?? R.cabelo ?? "#2a1d16", g, 0.002); sb.position.copy(frente(0.37 * s, 0.33, 0.004)); sb.rotation.z = Math.PI / 2; this.sobr.push(sb);
      const orelha = peca(new THREE.SphereGeometry(0.022, 12, 10), pele, g, 0.004); orelha.position.set(c.x + s * r.x * 0.98, c.y + 0.0, c.z + 0.0); orelha.scale.set(0.45, 1.2, 0.8);
    }
    const nariz = peca(new THREE.SphereGeometry(0.015, 14, 10), pele, g, 0.0025); nariz.position.copy(frente(0, -0.06, 0.008)); nariz.scale.set(0.85, 1.35, 1.0);
    this.boca = new THREE.Mesh(new THREE.SphereGeometry(0.02, 14, 10), toon("#4a1418")); this.boca.position.copy(frente(0, -0.36, -0.004)); this.boca.scale.set(1.3, 0.25, 0.5); g.add(this.boca);
    this.dentes = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.006, 0.004), toon("#f4efe6")); this.dentes.position.copy(this.boca.position).add(new THREE.Vector3(0, 0.005, 0.009)); g.add(this.dentes);
    this.lb = peca(new THREE.CapsuleGeometry(0.0045, 0.03, 4, 8), "#9a5a50", g, 0.0); this.lb.position.copy(frente(0, -0.36, 0.002)); this.lb.rotation.z = Math.PI / 2;
    this.gota = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), toon("#8fd0ff", 0.5)); this.gota.position.copy(frente(-0.55, 0.45, 0.01)); this.gota.scale.set(0.8, 1.3, 0.6); g.add(this.gota);
    if (R.cabelo && R.chapeu !== "capuz" && R.chapeu !== "elmo") { const h = peca(new THREE.SphereGeometry(1, 28, 18, 0, Math.PI * 2, 0, Math.PI * 0.42), R.cabelo, g, 0.006); h.position.set(c.x, c.y + r.y * 0.04, c.z - r.z * 0.12); h.scale.set(r.x * 1.12, r.y * 1.08, r.z * 1.15); h.rotation.x = -0.35; }
    if (R.barba) { const b = peca(new THREE.SphereGeometry(1, 24, 16, 0, Math.PI * 2, Math.PI * 0.6, Math.PI * 0.4), R.barba, g, 0.005); b.position.set(c.x, c.y - r.y * 0.02, c.z + r.z * 0.06); b.scale.set(r.x * 1.05, r.y * 1.08, r.z * 1.04);
      const furo = new THREE.Mesh(new THREE.SphereGeometry(0.026, 12, 8), toon("#4a1418")); furo.position.copy(this.boca.position).add(new THREE.Vector3(0, 0, 0.012)); furo.scale.set(1, 0.35, 0.3); furo.visible = false; g.add(furo);
      this.boca.position.z += 0.016; this.dentes.position.z += 0.016; this.lb.position.z += 0.016; }
    if (R.bigode) for (const s of [1, -1]) { const m = peca(new THREE.CapsuleGeometry(0.009, 0.03, 4, 8), R.bigode, g, 0.003); m.position.copy(frente(0.14 * s, -0.25, 0.012)); m.rotation.z = Math.PI / 2 + 0.35 * s; }
    if (R.chapeu === "coroa") { const cr = new THREE.Group(); cr.position.set(c.x, c.y + r.y * 0.85, c.z - 0.005); g.add(cr);
      peca(new THREE.CylinderGeometry(r.x * 1.02, r.x * 0.98, 0.05, 28, 1, true), new THREE.MeshToonMaterial({ color: "#f0b832", gradientMap: TOON, side: THREE.DoubleSide, emissive: "#5a3a06", emissiveIntensity: 0.35 }), cr, 0.004).scale.z = r.z / r.x;
      for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2, sp = peca(new THREE.ConeGeometry(0.014, 0.055, 6), "#f0b832", cr, 0.003); sp.position.set(Math.sin(a) * r.x, 0.05, Math.cos(a) * r.z); const j = peca(new THREE.SphereGeometry(0.008, 8, 6), ["#c0283a", "#2a6fd0", "#2a9a4a"][i % 3], cr, 0.002); j.position.set(Math.sin(a) * r.x * 1.03, 0, Math.cos(a) * r.z * 1.03); } }
    if (R.chapeu === "capuz") { const cor = R.corChapeu ?? "#4f6b3a";
      const h = peca(new THREE.SphereGeometry(1, 30, 20, Math.PI / 2 + 0.85, Math.PI * 2 - 1.7, 0, Math.PI * 0.74), new THREE.MeshToonMaterial({ color: cor, gradientMap: TOON, side: THREE.DoubleSide }), g, 0.006); h.position.set(c.x, c.y + r.y * 0.02, c.z - r.z * 0.12); h.scale.set(r.x * 1.32, r.y * 1.2, r.z * 1.3); h.rotation.x = -0.28;
      const pt = peca(new THREE.ConeGeometry(0.05, 0.22, 10), cor, g, 0.005); pt.position.set(c.x, c.y + r.y * 0.2, c.z - r.z * 1.35); pt.rotation.x = -2.1; }
    if (R.chapeu === "elmo") { const e = peca(new THREE.SphereGeometry(1, 28, 18, 0, Math.PI * 2, 0, Math.PI * 0.5), "#9aa2ac", g, 0.006); e.position.set(c.x, c.y + r.y * 0.12, c.z); e.scale.set(r.x * 1.18, r.y * 1.1, r.z * 1.18);
      const aba = peca(new THREE.TorusGeometry(1, 0.08, 8, 30), "#7a828c", g, 0.003); aba.position.set(c.x, c.y + r.y * 0.12, c.z); aba.rotation.x = Math.PI / 2; aba.scale.set(r.x * 1.2, r.z * 1.2, 0.2);
      const naso = peca(new THREE.BoxGeometry(0.014, 0.07, 0.014), "#9aa2ac", g, 0.003); naso.position.copy(frente(0, 0.15, 0.02)); }
    cabeca.attach(g);
    // gola/colarinho no pescoço
    if (R.gola) { const pesc = this.osso("DEF-spine.003"); const gl = peca(new THREE.TorusGeometry(0.11, 0.035, 10, 24), R.gola, undefined, 0.005); gl.position.set(c.x, c.y - r.y * 1.25, c.z - 0.01); gl.rotation.x = Math.PI / 2; gl.scale.set(1.1, 0.95, 1); this.corpo.add(gl); this.corpo.updateMatrixWorld(true); pesc.attach(gl); }
  }
  /** x, z do motor 2D; giro = para onde olha (0 = para a câmera) */
  onde(x: number, z: number, giro = 0, y = 0) { this.raiz.position.set(x, y, -z); this.raiz.rotation.set(0, giro, 0); return this; }
  /** toca os movimentos: o segmento atual e, nos 0,3 s depois de cada troca, a mistura com o anterior */
  mover(t: number, segs: Seg[], mistura = 0.3) {
    for (const a of this.acoes.values()) a.setEffectiveWeight(0);
    let i = -1; for (let k = 0; k < segs.length; k++) if (t >= segs[k].t0) i = k; if (i < 0) i = 0;
    const tempo = (s: Seg) => { const a = this.acoes.get(s.clip)!, d = a.getClip().duration, x = (t - s.t0) * (s.vel ?? 1) + (s.off ?? 0); return s.loop === false ? Math.min(Math.max(0, x), d - 0.001) : ((x % d) + d) % d; };
    const usa = (s: Seg, w: number) => { const a = this.acoes.get(s.clip); if (!a) throw new Error("clip " + s.clip); a.time = tempo(s); a.setEffectiveWeight(a.getEffectiveWeight() + w); };
    const k = i > 0 ? Math.min(1, (t - segs[i].t0) / mistura) : 1, kk = k * k * (3 - 2 * k);
    usa(segs[i], kk); if (kk < 1) usa(segs[i - 1], 1 - kk);
    this.mixer.update(0); this.corpo.updateMatrixWorld(true);
  }
  /** gira um osso por cima da animação (em radianos, eixos locais) */
  soma(n: string, x = 0, y = 0, z = 0) { const b = this.osso(n); b.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z))); }
  /** braço até um ponto do mundo (IK de 2 ossos), mantendo o giro da animação; lado "R"/"L" do esqueleto */
  braco(lado: "R" | "L", alvo: THREE.Vector3, polo = new THREE.Vector3(0, -1, -0.6), k = 1) {
    if (k <= 0) return;
    this.raiz.updateMatrixWorld(true);
    const ua = this.osso("DEF-upper_arm." + lado), fa = this.osso("DEF-forearm." + lado), ha = this.osso("DEF-hand." + lado);
    const A = ua.getWorldPosition(new THREE.Vector3()), B = fa.getWorldPosition(new THREE.Vector3()), Cc = ha.getWorldPosition(new THREE.Vector3());
    const l1 = A.distanceTo(B), l2 = B.distanceTo(Cc);
    const T = Cc.clone().lerp(alvo, k), d = T.clone().sub(A); const L = Math.min(d.length(), l1 + l2 - 0.002); const dir = d.normalize();
    const pw = polo.clone().applyQuaternion(this.raiz.quaternion).normalize();
    const n = dir.clone().cross(pw).normalize();
    const a = Math.acos(THREE.MathUtils.clamp((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1));
    const u = dir.clone().applyAxisAngle(n, a), E = A.clone().add(u.clone().multiplyScalar(l1)), f = A.clone().add(dir.clone().multiplyScalar(L)).sub(E).normalize();
    const mira = (b: THREE.Bone, para: THREE.Vector3) => { // gira o osso (eixo +y local) para apontar em `para`, menor rotação
      const qw = b.getWorldQuaternion(new THREE.Quaternion()), eixo = new THREE.Vector3(0, 1, 0).applyQuaternion(qw);
      const q = new THREE.Quaternion().setFromUnitVectors(eixo, para).multiply(qw);
      const qp = b.parent!.getWorldQuaternion(new THREE.Quaternion()).invert(); b.quaternion.copy(qp.multiply(q)); b.updateMatrixWorld(true); };
    mira(ua, u); mira(fa, f);
  }
  cabeca(giro = 0, incl = 0, lado = 0) { this.soma("DEF-head", incl, giro, lado); this.corpo.updateMatrixWorld(true); }
  rostoExpr(e: Expr, t: number, o: { piscar?: number; olhar?: [number, number]; boca?: number; suor?: number } = {}) {
    const pisc = o.piscar ?? 0, fech = e === "fechado" || e === "feliz" || e === "dor";
    this.palp.forEach((p) => { const k = fech ? 1 : Math.max(pisc, e === "bravo" ? 0.45 : e === "preocupado" ? 0.25 : e === "choque" ? -0.2 : 0.18); p.rotation.x = THREE.MathUtils.lerp(-1.6, 0.05, Math.max(0, k)); });
    const [lx, ly] = o.olhar ?? [0, 0]; this.iris.forEach((ir) => { ir.position.x = ir.userData.x0 ?? (ir.userData.x0 = ir.position.x); ir.position.x = ir.userData.x0 + lx * 0.006; ir.position.y = (ir.userData.y0 ?? (ir.userData.y0 = ir.position.y)) + ly * 0.005; });
    const inc = e === "bravo" ? 0.35 : e === "preocupado" || e === "dor" ? -0.45 : e === "choque" ? -0.1 : 0, sobe = e === "choque" ? 0.012 : e === "preocupado" ? 0.005 : e === "bravo" ? -0.004 : 0;
    this.sobr.forEach((s, i) => { const sg = i === 0 ? 1 : -1; s.rotation.z = Math.PI / 2 + inc * sg; s.position.y = (s.userData.y0 ?? (s.userData.y0 = s.position.y)) + sobe; });
    const ab = o.boca ?? (e === "choque" ? 1 : e === "dor" ? 0.7 : e === "mastigando" ? 0.3 + 0.3 * Math.sin(t * 14) : e === "sorriso" || e === "feliz" ? 0.35 : 0.0);
    this.boca.scale.set(e === "sorriso" || e === "feliz" ? 1.6 : e === "choque" ? 1.0 : 1.3, 0.12 + ab * 0.9, 0.5);
    this.dentes.visible = e === "sorriso" || e === "feliz" || e === "dor";
    this.lb.visible = ab < 0.08; this.boca.visible = ab >= 0.08;
    this.lb.rotation.z = Math.PI / 2 + (e === "preocupado" ? 0.0 : 0); this.lb.scale.y = e === "preocupado" ? 0.8 : 1;
    this.gota.visible = (o.suor ?? 0) > 0.05; this.gota.position.y = (this.gota.userData.y0 ?? (this.gota.userData.y0 = this.gota.position.y)) - ((t * 0.05) % 0.03);
  }
  maoMundo(lado: "R" | "L") { this.raiz.updateMatrixWorld(true); const h = this.osso("DEF-hand." + lado); const p = h.getWorldPosition(new THREE.Vector3()); const q = h.getWorldQuaternion(new THREE.Quaternion()); return p.add(new THREE.Vector3(0, 0.08, 0.0).applyQuaternion(q)); }
  bocaMundo(frente = 0.13) { this.raiz.updateMatrixWorld(true); return this.boca.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 0, 1).applyQuaternion(this.osso("DEF-head").getWorldQuaternion(new THREE.Quaternion())).multiplyScalar(frente)).add(new THREE.Vector3(0, -0.02, 0)); }
  pescocoMundo(lado: number) { this.raiz.updateMatrixWorld(true); const p = this.osso("DEF-neck").getWorldPosition(new THREE.Vector3()); return p.add(new THREE.Vector3(lado * 0.05, 0.0, 0.09).applyQuaternion(this.raiz.quaternion)); }
}
