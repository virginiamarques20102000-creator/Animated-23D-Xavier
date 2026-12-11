
  // ======================= PESSOAS (bonecos articulados) =======================
  const G = {}; for (const n of ["mao_aberta", "mao_caneca", "mao_punho", "mao_reza", "coco", "siri", "peixe",
    "cida_cabeca", "cida_queixo", "cida_tronco", "cida_braco", "cida_antebraco", "cida_coxa", "cida_canela",
    "vend_cabeca", "vend_queixo", "vend_tronco", "vend_braco", "vend_antebraco", "vend_coxa", "vend_canela"]) G[n] = await carregaMalha(n);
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
      const mo = new THREE.MeshPhysicalMaterial({ map: texIris(iris), roughness: 0.1, clearcoat: 1 }), mp = new THREE.MeshStandardMaterial({ color: mat.color.clone().multiply(new THREE.Color(nome === "cida" ? "#c98a63" : "#9a6242")), roughness: 0.6 });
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
  // ciclos de movimento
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

  const cida = new Pessoa("cida", { iris: "#5a3a22" });
  const vend = new Pessoa("vend", { iris: "#2a1a10" });
  // acessórios: balde da Cida, peixe na mão dela, isopor do vendedor (alça no ombro)
  const balde = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.1, 0.22, 16, 1, true), std("#ffd23a", 0.5, 0, { side: THREE.DoubleSide })); b.position.y = -0.13; balde.add(b);
    const f = new THREE.Mesh(new THREE.CircleGeometry(0.1, 16).rotateX(-Math.PI / 2), std("#e0b82a", 0.5)); f.position.y = -0.24; balde.add(f);
    const alca = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.006, 4, 16, Math.PI), std("#888", 0.4, 0.7)); balde.add(alca);
    for (let i = 0; i < 3; i++) { const p = new THREE.Mesh(G.peixe, std("#ffffff", 0.4, 0, { vertexColors: true })); p.scale.setScalar(0.5); p.position.set((i - 1) * 0.04, -0.06, 0); p.rotation.set(-1.2, i, 0.3); balde.add(p); } sombras(balde); }
  cida.bracos[1].mao.add(balde);
  const peixeMao = new THREE.Mesh(G.peixe, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.3 })); peixeMao.scale.setScalar(0.9); peixeMao.rotation.set(0, 0, Math.PI / 2); peixeMao.position.set(0, -0.06, 0.03); cida.bracos[0].mao.add(peixeMao);
  const isoporV = isopor(0.5, 0.36, 0.34, ["PICOLÉ", "MATE • COCO"]); isoporV.position.set(-0.3, -0.25, 0.0); isoporV.rotation.y = Math.PI / 2; vend.torso.add(isoporV);
  { const alca = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.9, 5), std("#1c1c1c", 0.8)); alca.position.set(-0.07, 0.24, 0.03); alca.rotation.z = -0.62; vend.torso.add(alca); }
  const picole = new THREE.Group(); { const p = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.1, 0.022, 3, 0.012), std("#ff5f8a", 0.35)); p.position.y = 0.07; picole.add(p); const pa = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.07, 0.004), std("#e8d0a0", 0.8)); pa.position.y = 0.0; picole.add(pa); }
  vend.bracos[0].mao.add(picole); picole.position.set(0, -0.06, 0.04); picole.rotation.x = Math.PI;

  // figurantes: banhistas ao longe (mesmos bonecos com outras cores)
  const figurantes = []; { const rF = rng(55); const L = [[-18, -6], [16, -8], [-26, 2], [24, -2], [-9, -9], [32, 6], [-34, -4], [6, -10], [-40, 9], [42, 1]];
    L.forEach(([x, z], i) => { const nome = i % 2 ? "vend" : "cida"; const tintas = ["#ffffff", "#d0e0ff", "#ffe0c0", "#e0ffd8", "#ffd0e0", "#f0f0d0"]; const p = new Pessoa(nome, { tinta: tintas[i % tintas.length], escala: 0.92 + rF() * 0.15, iris: "#3a2a1a" });
      p.raiz.position.set(x, areiaY(z), z); p.raiz.rotation.y = Math.PI + (rF() - 0.5) * 1.5; figurantes.push({ p, x0: x, z0: z, sem: rF() * 10, vel: 3.2 + rF() * 1.5, lado: (rF() - 0.5) * 30 }); }); }

  // peixes pulando no fundo exposto
  const NPX = 26, peixes = new THREE.InstancedMesh(G.peixe, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.25, metalness: 0.2 }), NPX); peixes.castShadow = true; scene.add(peixes);
  const dadosPx = (() => { const r = rng(61); return Array.from({ length: NPX }, () => ({ x: -8 + (r() - 0.5) * 22, z: -15 - r() * 22, f: r() * 10, v: 1.6 + r() * 1.4, ry: r() * 6 })); })();
  const mtTmp = new THREE.Matrix4(), qTmp = new THREE.Quaternion();
  function atualizaPeixes(t) {
    const vis = t > 11.4 && t < T_IMPACTO; peixes.visible = vis; if (!vis) return;
    dadosPx.forEach((d, i) => { const ciclo = (t * d.v + d.f) % 1; const pulo = Math.sin(Math.min(1, ciclo / 0.35) * Math.PI) * 0.22 * (ciclo < 0.35);
      const y = areiaY(d.z) + 0.03 + pulo; const rol = ciclo < 0.35 ? Math.sin(ciclo * 40) * 0.8 : 1.45 + 0.2 * Math.sin(t * 20 + i);
      qTmp.setFromEuler(new THREE.Euler(0, d.ry + 0.3 * Math.sin(t * 9 + i), rol)); mtTmp.compose(V(d.x, y, d.z), qTmp, V(1, 1, 1)); peixes.setMatrixAt(i, mtTmp); });
    peixes.instanceMatrix.needsUpdate = true;
  }
  // coqueiros e bandeira balançam
  function vento(t) {
    const forte = 1 + 3 * smooth(30, 39, t);
    coqs.forEach((c, i) => { c.children.forEach((f, j) => { if (f.material === matFolha) f.rotation.z = 0.08 * forte * Math.sin(t * (1.3 + 0.1 * j) + i + j); }); });
    if (M.bandeira) { const p = M.bandeira.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i); p.setZ(i, Math.sin(x * 6 - t * 9 * forte) * 0.08 * x * forte); } p.needsUpdate = true; }
  }

  // ======================= MÃOS DO PROTAGONISTA (presas à câmera) =======================
  const matMao = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, envMapIntensity: 0.7 });
  const maos = { D: {}, E: {} };
  for (const pose of ["aberta", "caneca", "punho", "reza"]) {
    for (const lado of ["D", "E"]) { const m = new THREE.Mesh(lado === "D" ? G["mao_" + pose] : espelho("mao_" + pose), matMao); m.visible = false; m.castShadow = false; m.receiveShadow = true; camera.add(m); maos[lado][pose] = m; }
  }
  const coco = new THREE.Mesh(G.coco, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5 })); coco.visible = false; camera.add(coco);
  const cocoChao = new THREE.Mesh(G.coco, coco.material); cocoChao.visible = false; cocoChao.castShadow = true; scene.add(cocoChao);
  const siri = new THREE.Mesh(G.siri, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.35 })); siri.visible = false; camera.add(siri);
  // sunga vermelha boiando
  const sunga = new THREE.Mesh((() => { const s = new THREE.Shape(); s.moveTo(-0.17, 0.1); s.lineTo(0.17, 0.1); s.quadraticCurveTo(0.12, -0.02, 0.04, -0.12); s.lineTo(-0.04, -0.12); s.quadraticCurveTo(-0.12, -0.02, -0.17, 0.1);
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: true, bevelSize: 0.006, bevelThickness: 0.004, bevelSegments: 2 }); g.rotateX(-Math.PI / 2); return g; })(), std("#d8201e", 0.4));
  sunga.visible = false; scene.add(sunga);

  // ======================= DESTROÇOS DA ENCHENTE =======================
  const destrocos = new THREE.Group(); destrocos.visible = false; scene.add(destrocos);
  const boiando = [];
  { const rD = rng(88);
    const add = (o, x, z, afunda = 0.1, gira = 1) => { o.position.set(x, NIVEL_ENCHENTE, z); destrocos.add(o); boiando.push({ o, x, z, afunda, gira, sem: rD() * 10, ry: rD() * 6, inc: (rD() - 0.5) * gira }); return o; };
    for (let i = 0; i < 8; i++) { const g = guardaSol(CORES_SOL[i % 7]); g.rotation.set(0, 0, 0); const h = new THREE.Group(); const vira = rD() < 0.5; g.rotation.x = vira ? Math.PI : Math.PI / 2; g.position.y = vira ? 2.0 : 0.0; h.add(g); add(h, -14 + rD() * 26, 22 + rD() * 24, 0.2); }
    for (let i = 0; i < 6; i++) add(cadeira(CORES_SOL[i % 7][0]), -12 + rD() * 22, 24 + rD() * 20, 0.25);
    for (let i = 0; i < 7; i++) add(isopor(), -14 + rD() * 26, 22 + rD() * 22, 0.2);
    for (let i = 0; i < 14; i++) { const c = new THREE.Mesh(G.coco, coco.material); c.scale.setScalar(0.9); add(c, -10 + rD() * 18, 25 + rD() * 16, 0.05); }
    for (let i = 0; i < 9; i++) { const p = caixa(1.2 + rD(), 0.08, 0.2, 0, 0, 0, M.madeira, new THREE.Group()); const h = new THREE.Group(); h.add(p); add(h, -12 + rD() * 22, 22 + rD() * 22, 0.02); }
    for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.25, 20, 14), new THREE.MeshStandardMaterial({ map: listra(["#e8352e", "#ffffff", "#1c6fd1", "#ffd23a"], 8, 256), roughness: 0.35 })); add(b, -8 + rD() * 16, 26 + rD() * 14, -0.08); }
    for (let i = 0; i < 10; i++) { const f = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 3.4).rotateX(-Math.PI / 2), matFolha); add(f, -12 + rD() * 22, 22 + rD() * 22, 0.0, 0.1); }
    for (let i = 0; i < 12; i++) { const ch = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.02, 0.26, 2, 0.01), std(["#2a7ad6", "#ffd23a", "#e8352e", "#16a37f"][i % 4], 0.7)); add(ch, -9 + rD() * 16, 26 + rD() * 14, -0.005, 0.2); }
    for (let i = 0; i < 5; i++) { const tw = toalha(CORES_SOL[i % 7].concat(["#ffffff"])); tw.rotation.x = 0; const h = new THREE.Group(); tw.rotation.x = -Math.PI / 2; h.add(tw); add(h, -10 + rD() * 20, 24 + rD() * 18, -0.01, 0.1); }
    destrocos.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); }
  // boia de flamingo da Dona Cida e o isopor grande do vendedor (barco)
  const flamingo = new THREE.Group(); { const rosa = std("#ff6fae", 0.25, 0, { envMapIntensity: 1.2 });
    const anel = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.2, 16, 32), rosa); anel.rotation.x = Math.PI / 2; flamingo.add(anel);
    const pesc = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0, 0.1, 0.5), V(0, 0.6, 0.62), V(0, 0.95, 0.45), V(0, 1.05, 0.62)]), 20, 0.08, 10), rosa); flamingo.add(pesc);
    const cab = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), rosa); cab.position.set(0, 1.08, 0.66); flamingo.add(cab);
    const bico = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.16, 10), std("#222", 0.4)); bico.rotation.x = Math.PI / 2 + 0.5; bico.position.set(0, 1.03, 0.8); flamingo.add(bico);
    for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.025, 8, 6), std("#111", 0.2)); o.position.set(0.1 * s, 1.12, 0.72); flamingo.add(o); }
    sombras(flamingo); scene.add(flamingo); flamingo.visible = false; }
  const barcoIsopor = isopor(1.1, 0.55, 0.75, ["PICOLÉ", "MATE • COCO"]); barcoIsopor.children[1].visible = false; scene.add(barcoIsopor); barcoIsopor.visible = false;

  // ======================= DEBAIXO D'ÁGUA =======================
  const fundoAgua = new THREE.Group(); fundoAgua.visible = false; scene.add(fundoAgua);
  const NBL = 260, bolhas = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshPhysicalMaterial({ color: "#e8fbff", roughness: 0.05, transmission: 0, transparent: true, opacity: 0.55, emissive: "#9fe8f0", emissiveIntensity: 0.25 }), NBL); bolhas.frustumCulled = false; fundoAgua.add(bolhas);
  const dadosBl = (() => { const r = rng(71); return Array.from({ length: NBL }, () => ({ x: (r() - 0.5) * 4, y: (r() - 0.5) * 4, z: -0.4 - r() * 4, s: 0.008 + r() * r() * 0.06, v: 0.8 + r() * 2.5, f: r() * 10 })); })();
  const raios = []; for (let i = 0; i < 7; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 14), new THREE.MeshBasicMaterial({ map: texBrilho, transparent: true, opacity: 0.18, blending: THREE.AdditiveBlending, depthWrite: false, color: "#bff6ff", fog: false })); fundoAgua.add(m); raios.push(m); }
  const turvo = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: texBrilho, transparent: true, opacity: 0.35, depthWrite: false, color: "#d8c8a0", fog: false }), 60); turvo.frustumCulled = false; fundoAgua.add(turvo);
  const voando = []; { const r = rng(91); const objs = [guardaSol(CORES_SOL[2]), cadeira("#e8352e"), isopor(), new THREE.Mesh(G.coco, coco.material), new THREE.Mesh(G.peixe, peixes.material), new THREE.Mesh(G.peixe, peixes.material), new THREE.Mesh(G.coco, coco.material), new THREE.Mesh(G.peixe, peixes.material)];
    objs.forEach((o, i) => { fundoAgua.add(o); voando.push({ o, a: V((r() - 0.5) * 3, (r() - 0.5) * 2.5, -1.5 - r() * 3), b: V((r() - 0.5) * 3, (r() - 0.5) * 2.5, -1 - r() * 3), w: V(r() * 5, r() * 5, r() * 5) }); }); }
