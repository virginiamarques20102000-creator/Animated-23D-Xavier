  // ======================= PESSOAS (bonecos articulados) =======================
  const NOMES = ["cida", "vend", "juve", "mrb", "bomb"];
  const G = {}; for (const p of NOMES) for (const n of ["cabeca", "queixo", "tronco", "braco", "antebraco", "coxa", "canela"]) G[p + "_" + n] = await carregaMalha(p + "_" + n);
  function espelhaX(g) { const h = g.clone(); h.scale(-1, 1, 1); const ix = h.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; } h.index.needsUpdate = true; h.computeVertexNormals(); return h; }
  const GE = {}; const espelho = (n) => GE[n] || (GE[n] = espelhaX(G[n]));
  const texIris = (cor) => canvasTex(128, 128, (g, w) => { g.fillStyle = "#f7f3ea"; g.fillRect(0, 0, w, w); g.fillStyle = "#120c08"; g.beginPath(); g.arc(w / 2, w / 2, 30, 0, 7); g.fill(); g.fillStyle = "#ffffff"; g.beginPath(); g.arc(w / 2 + 10, w / 2 - 10, 7, 0, 7); g.fill(); });   // olho de desenho: branco grande, pupila preta
  const HING = V(0.0, 0.122, 0.005);
  class Pessoa {
    constructor(nome, { iris = "#4a3420", escala = 1, tinta = null, pai = scene } = {}) {
      const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, envMapIntensity: 0.8 }); if (tinta) mat.color.set(tinta);
      this.mat = mat; this.raiz = new THREE.Group(); this.raiz.scale.setScalar(escala); pai.add(this.raiz);
      const mm = (geo, p) => { const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; p.add(m); return m; };
      this.quadril = new THREE.Group(); this.quadril.position.y = 0.9; this.raiz.add(this.quadril);
      this.torso = new THREE.Group(); this.quadril.add(this.torso); mm(G[nome + "_tronco"], this.torso);
      this.pesc = new THREE.Group(); this.pesc.position.set(0, 0.53, 0); this.torso.add(this.pesc);
      mm(G[nome + "_cabeca"], this.pesc);
      this.queixo = new THREE.Group(); this.queixo.position.copy(HING); this.pesc.add(this.queixo); const q = mm(G[nome + "_queixo"], this.queixo); q.position.copy(HING).negate();
      this.olhos = [];
      const mo = new THREE.MeshPhysicalMaterial({ map: texIris(iris), roughness: 0.1, clearcoat: 1 }), mp = new THREE.MeshStandardMaterial({ color: mat.color.clone().multiply(new THREE.Color({ cida: "#c98a63", vend: "#9a6242", juve: "#d9a582", mrb: "#c08458", bomb: "#a86a46" }[nome])), roughness: 0.6 });
      for (const s of [-1, 1]) {
        const g = new THREE.Group(); g.position.set(0.034 * s, 0.166, 0.083); this.pesc.add(g);
        const o = new THREE.Mesh(new THREE.SphereGeometry(0.0185, 20, 14).rotateY(-Math.PI / 2), mo); const oo = new THREE.Group(); oo.add(o); g.add(oo);
        const pal = new THREE.Mesh(new THREE.SphereGeometry(0.0195, 18, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), mp); const pg = new THREE.Group(); pg.add(pal); g.add(pg);
        this.olhos.push({ g, oo, pg });
      }
      // sobrancelhas grossas de desenho (sobem no susto, mexem quando fala)
      this.sobr = [];
      const ms = new THREE.MeshStandardMaterial({ color: "#2a1a10", roughness: 0.9 });
      for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(0.036 * s, 0.193, 0.092); this.pesc.add(g);
        const b = new THREE.Mesh(new RoundedBoxGeometry(0.036, 0.009, 0.01, 2, 0.004), ms); b.rotation.x = -0.25; g.add(b); this.sobr.push({ g, s }); }
      this.bracos = []; this.pernas = [];
      for (const s of [1, -1]) {   // 1 = direito (x negativo do boneco é a esquerda dele; o rosto olha +z, então a direita dele é -x)
        const omb = new THREE.Group(); omb.position.set(-0.18 * s, 0.46, 0); this.torso.add(omb);
        mm(G[nome + "_braco"], omb);
        const cot = new THREE.Group(); cot.position.y = -0.28; omb.add(cot);
        mm(s > 0 ? G[nome + "_antebraco"] : espelho(nome + "_antebraco"), cot);
        const mao = new THREE.Group(); mao.position.set(0, -0.33, 0.02); cot.add(mao);
        this.bracos.push({ omb, cot, mao, s });
        const qd = new THREE.Group(); qd.position.set(-0.09 * s, -0.04, 0); this.quadril.add(qd);
        mm(G[nome + "_coxa"], qd);
        const joe = new THREE.Group(); joe.position.y = -0.42; qd.add(joe); mm(G[nome + "_canela"], joe);
        this.pernas.push({ qd, joe, s });
      }
      this.nome = nome;
    }
    // pose: ângulos em radianos. Convenção: braço/perna para frente = x negativo; joelho dobra = x positivo; cotovelo dobra = x negativo
    pose(p) {
      const z = (o, a) => o.rotation.set(a?.[0] || 0, a?.[1] || 0, a?.[2] || 0);
      this.quadril.position.y = 0.9 + (p.alt || 0);
      z(this.quadril, p.quadril); z(this.torso, p.torso); z(this.pesc, p.cab);
      const bo = p.boca || 0; this.queixo.rotation.x = 0.58 * Math.pow(bo, 0.8);
      const esp = p.espanto || 0, ri = p.riso || 0;
      const [bd, be] = this.bracos, [pd, pe] = this.pernas;
      z(bd.omb, p.ombD); z(be.omb, p.ombE); bd.cot.rotation.set(p.cotD || 0, 0, 0); be.cot.rotation.set(p.cotE || 0, 0, 0);
      z(pd.qd, p.quadD); z(pe.qd, p.quadE); pd.joe.rotation.x = p.joeD || 0; pe.joe.rotation.x = p.joeE || 0;
      const pis = p.pisca || 0;
      this.olhos.forEach((o) => { o.pg.rotation.x = lerp(-0.4 - 0.5 * esp + 0.18 * ri, 1.45, pis); o.g.scale.setScalar(1 + 0.28 * esp - 0.1 * ri); });
      this.sobr.forEach((b) => { b.g.position.y = 0.193 + 0.014 * esp + 0.007 * bo + 0.004 * ri; b.g.rotation.z = b.s * (0.32 * esp - 0.18 * ri + 0.1 * bo); });
      if (bo > 0) { this.pesc.rotation.x += -0.12 * bo; this.pesc.rotation.z += 0.05 * bo * Math.sin(bo * 9); }   // cabeça acompanha a fala
    }
    olhar(alvoMundo, peso = 1) {
      this.raiz.updateMatrixWorld(true);
      this.olhos.forEach((o) => { const l = o.g.worldToLocal(alvoMundo.clone()).normalize(); const d = V(0, 0, 1).lerp(l, 0.9 * peso).normalize(); o.oo.quaternion.setFromUnitVectors(V(0, 0, 1), d); });
    }
  }
  const pisca = (t, sem) => { const f = (t * 0.31 + sem * 0.17) % 1; const k = (t + sem) % 3.7; return k < 0.14 ? Math.sin(k / 0.14 * Math.PI) : 0; };
  function andar(fase, amp = 1) {
    const s = Math.sin(fase), c = Math.cos(fase);
    return { alt: -0.02 * Math.abs(c) * amp, torso: [0.05, 0.08 * s * amp, 0], cab: [0, -0.06 * s * amp, 0],
      quadD: [-0.42 * s * amp, 0, 0], quadE: [0.42 * s * amp, 0, 0], joeD: (0.15 + 0.6 * Math.max(0, -Math.cos(fase - 0.6))) * amp, joeE: (0.15 + 0.6 * Math.max(0, Math.cos(fase - 0.6))) * amp,
      ombD: [0.35 * s * amp, 0, 0.08], ombE: [-0.35 * s * amp, 0, -0.08], cotD: -0.25 - 0.15 * amp, cotE: -0.25 - 0.15 * amp };
  }
  function correr(fase, amp = 1) {
    const s = Math.sin(fase), c = Math.cos(fase);
    return { alt: -0.06 + 0.07 * Math.abs(c) * amp, torso: [0.32, 0.14 * s, 0], cab: [-0.25, -0.12 * s, 0],
      quadD: [-0.95 * s * amp - 0.15, 0, 0], quadE: [0.95 * s * amp - 0.15, 0, 0], joeD: 0.35 + 1.2 * Math.max(0, -Math.cos(fase - 0.9)), joeE: 0.35 + 1.2 * Math.max(0, Math.cos(fase - 0.9)),
      ombD: [0.9 * s * amp, 0, 0.18], ombE: [-0.9 * s * amp, 0, -0.18], cotD: -1.45, cotE: -1.45 };
  }
  const misturaPose = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[key], y = b[key]; if (Array.isArray(x) || Array.isArray(y)) { const xa = x || [0, 0, 0], ya = y || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => lerp(xa[i] || 0, ya[i] || 0, k)); } else o[key] = lerp(x || 0, y || 0, k); } return o; };
  const somaPose = (a, b) => { const o = { ...a }; for (const key in b) { const y = b[key]; if (Array.isArray(y)) { const x = o[key] || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => (x[i] || 0) + (y[i] || 0)); } else o[key] = (o[key] || 0) + y; } return o; };

  // ---------- elenco ----------
  const cida = new Pessoa("cida", { iris: "#5a3a22" });
  const vend = new Pessoa("vend", { iris: "#2a1a10" });
  const juve = new Pessoa("juve", { iris: "#3a2a1a", escala: 0.96 });
  const mrb = new Pessoa("mrb", { iris: "#2a1a10", escala: 1.06 });
  const bomb = new Pessoa("bomb", { iris: "#2a1a10", escala: 1.03 });
  const ELENCO = { CIDA: cida, VENDEDOR: vend, JUVENAL: juve, MAROMBA: mrb, BOMBEIRO: bomb };
  // lugar de cada um na cabine (todos de frente para a porta, -z)
  const LUGAR = { cida: V(-0.34, 0, 0.04), vend: V(-0.5, 0, 0.42), juve: V(0.3, 0, -0.42), mrb: V(-0.42, 0, -0.42), bomb: V(-0.12, 0, -CD / 2 - 0.5) };
  // acessórios
  const balde = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.09, 0.2, 18, 1, true), std("#ffd23a", 0.5, 0, { side: THREE.DoubleSide })); b.position.y = -0.12; balde.add(b);
    const fu = new THREE.Mesh(new THREE.CircleGeometry(0.09, 16).rotateX(-Math.PI / 2), std("#e0b82a", 0.5)); fu.position.y = -0.22; balde.add(fu);
    const p = new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.006, 4, 16, Math.PI), std("#888", 0.4, 0.7)); balde.add(p);
    const pa = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.2, 0.01), std("#e8352e", 0.5)); pa.position.set(0.03, -0.02, 0); pa.rotation.z = 0.3; balde.add(pa); sombras(balde); }
  cida.bracos[1].mao.add(balde);
  function isopor(w, h, d, texto) { const g = new THREE.Group();
    const corpo = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, 0.03), new THREE.MeshStandardMaterial({ color: "#f2f1ec", roughness: 0.95, map: canvasTex(512, 256, (c, W2, H2) => { c.fillStyle = "#f4f3ee"; c.fillRect(0, 0, W2, H2); c.fillStyle = "#d8262a"; c.font = "bold 92px sans-serif"; c.textAlign = "center"; c.fillText(texto[0], W2 / 2, 120); c.fillStyle = "#1c5fc4"; c.font = "bold 50px sans-serif"; c.fillText(texto[1], W2 / 2, 200); }) }));
    g.add(corpo); const tampa = new THREE.Mesh(new RoundedBoxGeometry(w + 0.02, 0.05, d + 0.02, 2, 0.02), std("#2a7ad6", 0.6)); tampa.position.y = h / 2; g.add(tampa); return sombras(g); }
  const isoporV = isopor(0.46, 0.32, 0.3, ["PICOLÉ", "MATE • COCO"]); isoporV.position.set(-0.3, -0.25, 0.0); isoporV.rotation.y = Math.PI / 2; vend.torso.add(isoporV);
  { const alca = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.9, 5), std("#1c1c1c", 0.8)); alca.position.set(-0.07, 0.24, 0.03); alca.rotation.z = -0.62; vend.torso.add(alca); }
  const picole = new THREE.Group(); { const p = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.1, 0.022, 3, 0.012), std("#ff5f8a", 0.35)); p.position.y = 0.07; picole.add(p); const pa = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.07, 0.004), std("#e8d0a0", 0.8)); picole.add(pa); }
  vend.bracos[0].mao.add(picole); picole.position.set(0, -0.06, 0.04); picole.rotation.x = Math.PI;
  const caixaFer = new THREE.Group(); { caixa(0.36, 0.16, 0.18, 0, -0.16, 0, std("#c8201e", 0.45, 0.2), caixaFer); caixa(0.37, 0.02, 0.19, 0, -0.08, 0, std("#8a1412", 0.5), caixaFer);
    const al = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.008, 6, 14, Math.PI), std("#222", 0.5, 0.6)); al.position.y = -0.07; caixaFer.add(al); }
  juve.bracos[1].mao.add(caixaFer); caixaFer.rotation.y = Math.PI / 2;
  const coqueteleira = new THREE.Group(); { const c = cil(0.04, 0.036, 0.17, std("#1a1a1a", 0.4)); coqueteleira.add(c); const t = cil(0.043, 0.043, 0.04, std("#b8f03a", 0.4)); t.position.y = 0.1; coqueteleira.add(t); coqueteleira.position.set(0, -0.08, 0.03); }
  mrb.bracos[1].mao.add(coqueteleira);
  const peDeCabra = new THREE.Group(); { const b = cil(0.012, 0.012, 0.75, std("#2a2a2a", 0.4, 0.8), 8); b.position.y = -0.05; peDeCabra.add(b); const g = cil(0.012, 0.012, 0.1, std("#2a2a2a", 0.4, 0.8), 8); g.rotation.z = 1.2; g.position.set(0.04, -0.43, 0); peDeCabra.add(g); }
  bomb.bracos[0].mao.add(peDeCabra); peDeCabra.rotation.x = 0.6;
  // gotas de suor do maromba
  const suor = []; for (let i = 0; i < 4; i++) { const g = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), new THREE.MeshPhysicalMaterial({ color: "#d8f2ff", roughness: 0.05, transmission: 0, clearcoat: 1 })); g.scale.y = 1.5; mrb.pesc.add(g); suor.push(g); }

  // ---------- poses ----------
  const ociosa = (t, sem) => ({ ombD: [0.05 * Math.sin(t * 0.9 + sem), 0, 0.12], ombE: [0.04 * Math.sin(t * 0.8 + sem + 1), 0, -0.12], cotD: -0.25, cotE: -0.25,
    cab: [0.04 * Math.sin(t * 0.5 + sem), 0.12 * Math.sin(t * 0.31 + sem), 0], torso: [0, 0.03 * Math.sin(t * 0.4 + sem), 0], alt: 0.004 * Math.sin(t * 1.9 + sem) });
  const falando = (t, sem, lado = 1) => { const a = lado > 0 ? ["ombD", "cotD"] : ["ombE", "cotE"]; return { [a[0]]: [-0.95 - 0.35 * Math.sin(t * 5.3 + sem), 0.2 * Math.sin(t * 3 + sem), 0.35 * lado], [a[1]]: -1.2 + 0.4 * Math.sin(t * 8.1 + sem),
    cab: [-0.06 + 0.07 * Math.sin(t * 6.2 + sem), 0.12 * Math.sin(t * 2.3 + sem), 0.06 * Math.sin(t * 3.7 + sem)], torso: [-0.04, 0.08 * Math.sin(t * 2 + sem), 0] }; };
  const panico = (t, sem) => ({ ombD: [-2.6 + 0.35 * Math.sin(t * 13 + sem), 0, 0.45], ombE: [-2.6 - 0.35 * Math.sin(t * 13 + sem), 0, -0.45], cotD: -0.5, cotE: -0.5, torso: [-0.12, 0.1 * Math.sin(t * 7), 0], cab: [-0.25, 0.25 * Math.sin(t * 9 + sem), 0], espanto: 1 });
  const flutua = (t, sem) => ({ alt: 0.13 + 0.03 * Math.sin(t * 6 + sem), ombD: [-2.0 + 0.4 * Math.sin(t * 9 + sem), 0, 1.3], ombE: [-2.0 - 0.4 * Math.sin(t * 9 + sem), 0, -1.3], cotD: -0.3, cotE: -0.3,
    quadD: [-0.7, 0, 0.2], quadE: [-0.4, 0, -0.2], joeD: 1.1, joeE: 0.8, torso: [-0.15, 0, 0.1 * Math.sin(t * 3 + sem)], cab: [-0.3, 0, 0.15 * Math.sin(t * 5 + sem)], espanto: 1 });
  const sentado = (t, sem) => ({ alt: -0.66, quadD: [-1.5, 0, 0.18], quadE: [-1.45, 0, -0.2], joeD: 0.35, joeE: 0.6, torso: [-0.28, 0, 0], ombD: [0.55, 0, 0.4], ombE: [0.55, 0, -0.4], cotD: 0, cotE: 0, cab: [0.15, 0.1 * Math.sin(t * 0.7 + sem), 0] });
  const flexiona = (t) => ({ ombD: [-1.45, 0, 0.75], ombE: [-1.45, 0, -0.75], cotD: -2.25 - 0.15 * Math.sin(t * 4), cotE: -2.25 - 0.15 * Math.sin(t * 4 + 1), torso: [0.05, 0.12 * Math.sin(t * 1.3), 0], cab: [-0.1, 0, 0] });
  const tranco = (t) => Math.exp(-Math.max(0, t - T_TRANCO1) * 4) * (t > T_TRANCO1) + Math.exp(-Math.max(0, t - T_FREIO) * 3) * (t > T_FREIO) * 1.6;
  const naQueda = (t) => janela(T_QUEDA, T_QUEDA + 0.35, T_FREIO - 0.05, T_FREIO + 0.05, t);
  const noChao = (t, levanta) => smooth(T_FREIO, T_FREIO + 0.35, t) * (1 - smooth(levanta, levanta + 0.8, t));
  // quem fala agora (para todos olharem)
  const falaAtual = (t) => { let q = null; for (const f of T.falas) if (t >= f.ini - 0.15 && t < f.ini + f.dur) q = f.quem; return q; };
