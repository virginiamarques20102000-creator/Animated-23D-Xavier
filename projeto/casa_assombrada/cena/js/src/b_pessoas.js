  // ======================= FANTASMAS (bonecos articulados + captura de movimento CMU) =======================
  const NOMES = ["cida", "vend", "juve", "mrb"];
  const G = {}; for (const p of NOMES) for (const n of ["cabeca", "queixo", "tronco", "braco", "antebraco", "coxa", "canela"]) G[p + "_" + n] = await carregaMalha(p + "_" + n);
  function espelhaX(g) { const h = g.clone(); h.scale(-1, 1, 1); const ix = h.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; } h.index.needsUpdate = true; h.computeVertexNormals(); return h; }
  const GE = {}; const espelho = (n) => GE[n] || (GE[n] = espelhaX(G[n]));
  const texIris = canvasTex(128, 128, (g, w) => { g.fillStyle = "#010102"; g.fillRect(0, 0, w, w); const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, 5); gr.addColorStop(0, "#ffffff"); gr.addColorStop(0.45, "#dff6ff"); gr.addColorStop(1, "rgba(120,200,220,0)"); g.fillStyle = gr; g.beginPath(); g.arc(w / 2, w / 2, 5, 0, 7); g.fill(); });
  const HING = V(0.0, 0.122, 0.005);
  const Q = () => new THREE.Quaternion(), YUP = V(0, 1, 0);
  const COR_FANT = new THREE.Color("#9fd2c6");   // verde-cinza doentio
  // material de fantasma: cor da pele desbotada e puxada para o ciano, borda brilhante (fresnel), some dos joelhos para baixo, ondas leves
  function fantasmagoriza(mat, u, cabeca = false) {
    mat.transparent = true; mat.depthWrite = true; mat.userData.chave = cabeca ? "cab" : "corpo";
    mat.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, u);
      sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vFW;").replace("#include <project_vertex>", "#include <project_vertex>\nvFW = (modelMatrix * vec4(transformed, 1.)).xyz;");
      if (cabeca) sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform float uDef, uT; varying vec3 vLoc;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvLoc = position;").replace("#include <begin_vertex>", `#include <begin_vertex>
        { float face = smoothstep(0.0, 0.07, transformed.z), lado = smoothstep(-0.03, 0.05, transformed.x);
          transformed.y -= uDef * 0.045 * lado * face * smoothstep(0.24, 0.07, transformed.y) * smoothstep(0.0, 0.06, transformed.y);
          transformed.x *= 1. - uDef * 0.22 * face * smoothstep(0.17, 0.12, transformed.y) * smoothstep(0.05, 0.11, transformed.y);
          transformed.z -= uDef * 0.012 * face * smoothstep(0.03, 0.0, abs(transformed.y - 0.135)) * step(0.02, abs(transformed.x));
          transformed += objectNormal * uDef * 0.0045 * sin(transformed.y * 95. + transformed.x * 70. + uT * 1.3) * face; }`);
      const escuro = cabeca ? `{ vec3 q = vLoc; float face = smoothstep(0.03, 0.08, q.z);
            float ojo = min(length((q.xy - vec2(0.034, 0.157)) * vec2(1., 1.25)), length((q.xy - vec2(-0.034, 0.166)) * vec2(1., 1.25)));
            float boc = smoothstep(0.022, 0.0, abs(q.y - 0.098)) * smoothstep(0.05, 0.03, abs(q.x));
            float rach = smoothstep(0.9, 1.0, sin(q.x * 160. + sin(q.y * 80.) * 4.)) * smoothstep(0.16, 0.06, q.y) * step(0.004, abs(q.x));
            float bochecha = smoothstep(0.03, 0.0, abs(q.y - 0.125)) * smoothstep(0.03, 0.05, abs(q.x));
            esc = face * clamp(0.92 * smoothstep(0.052, 0.02, ojo) + 0.55 * boc + 0.6 * rach + 0.45 * bochecha, 0., 0.95) * uDef; }` : "";
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vFW; uniform float uChao, uAlfa, uT, uPulso, uDef; uniform vec3 uCor;" + (cabeca ? " varying vec3 vLoc;" : ""))
        .replace("#include <color_fragment>", `#include <color_fragment>
          float esc = 0.; ${escuro} diffuseColor.rgb *= 1. - esc;
          { float l = dot(diffuseColor.rgb, vec3(.3,.59,.11)); diffuseColor.rgb = mix(vec3(l), diffuseColor.rgb, 0.22) * mix(vec3(1.), uCor, 0.5) * 0.82; }`)
        .replace("#include <opaque_fragment>", `{ vec3 Vw = normalize(vViewPosition); float fr = pow(1. - abs(dot(normalize(normal), Vw)), 2.2);
            float onda = 0.5 + 0.5*sin(vFW.y*26. - uT*4.5);
            outgoingLight = outgoingLight * (1. - 0.7*esc) + uCor * (0.035 + 0.6*fr + 0.04*onda) * (1. + 1.6*uPulso) * (1. - 0.85*esc);
            float a = uAlfa * (0.62 + 0.38*fr) * smoothstep(uChao, uChao + 0.55, vFW.y) * (0.9 + 0.1*onda);
            diffuseColor.a = a; }
          #include <opaque_fragment>`);
    };
  }
  class Pessoa {
    constructor(nome, { escala = 1, fantasma = true, pai = scene } = {}) {
      this.u = { uChao: { value: 0 }, uAlfa: { value: 1 }, uT: uTempo, uPulso: { value: 0 }, uCor: { value: COR_FANT.clone() }, uDef: { value: 1 } };
      const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, envMapIntensity: 0.8 }); if (fantasma) fantasmagoriza(mat, this.u);
      this.mat = mat; this.extras = []; this.raiz = new THREE.Group(); this.raiz.scale.setScalar(escala); pai.add(this.raiz);
      const mm = (geo, p) => { const m = new THREE.Mesh(geo, mat); m.castShadow = false; m.receiveShadow = true; p.add(m); return m; };
      this.quadril = new THREE.Group(); this.quadril.position.y = 0.9; this.raiz.add(this.quadril);
      this.torso = new THREE.Group(); this.quadril.add(this.torso); mm(G[nome + "_tronco"], this.torso);
      this.pesc = new THREE.Group(); this.pesc.position.set(0, 0.53, 0); this.torso.add(this.pesc);
      { const mc = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, envMapIntensity: 0.8 }); if (fantasma) fantasmagoriza(mc, this.u, true); const c = new THREE.Mesh(G[nome + "_cabeca"], mc); c.receiveShadow = true; this.pesc.add(c); this.matCab = mc; }
      this.queixo = new THREE.Group(); this.queixo.position.copy(HING); this.pesc.add(this.queixo); const q = mm(G[nome + "_queixo"], this.queixo); q.position.copy(HING).negate();
      const ext = (m) => { m.transparent = true; this.extras.push(m); return m; };
      // olhos: brancos que brilham no escuro, pupila preta que procura
      this.olhos = [];
      const mo = ext(new THREE.MeshStandardMaterial({ map: texIris, emissive: "#e8fbff", emissiveIntensity: 3.0, emissiveMap: texIris, roughness: 0.6 }));
      const mPreto = ext(new THREE.MeshBasicMaterial({ color: "#000000" }));
      const mp = ext(new THREE.MeshBasicMaterial({ color: "#06080a" }));   // pálpebras escuras: o olho vira um buraco
      for (const s of [-1, 1]) {
        const g = new THREE.Group(); g.position.set(0.034 * s, 0.166 - (s > 0 ? 0.009 : 0), 0.083); g.userData.esc = s > 0 ? 1.22 : 0.88; this.pesc.add(g);
        const fundo = new THREE.Mesh(new THREE.SphereGeometry(0.028, 18, 12), mPreto); fundo.scale.set(1.15, 1.05, 0.5); fundo.position.set(0.034 * s, g.position.y - 0.002, 0.08); this.pesc.add(fundo);
        for (let k = 0; k < 2; k++) { const lg = new THREE.Mesh(new RoundedBoxGeometry(0.0045, 0.05 + 0.03 * k, 0.003, 1, 0.0015), mPreto); lg.position.set(0.034 * s + (k - 0.5) * 0.009 * s, g.position.y - 0.04 - 0.012 * k, 0.088 - 0.006 * k); lg.rotation.x = -0.35; this.pesc.add(lg); }
        const o = new THREE.Mesh(new THREE.SphereGeometry(0.0185, 20, 14).rotateY(-Math.PI / 2), mo); const oo = new THREE.Group(); oo.add(o); g.add(oo);
        const pal = new THREE.Mesh(new THREE.SphereGeometry(0.0195, 18, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), mp); const pg = new THREE.Group(); pg.add(pal); g.add(pg);
        const pi = new THREE.Mesh(new THREE.SphereGeometry(0.0196, 18, 8, 0, Math.PI * 2, Math.PI * 0.62, Math.PI * 0.38), mp); const pig = new THREE.Group(); pig.add(pi); g.add(pig);   // pálpebra de baixo (aperta no riso)
        this.olhos.push({ g, oo, pg, pig });
      }
      // sobrancelhas grossas (sobem no susto, descem e juntam na bronca)
      this.sobr = [];
      const ms = ext(new THREE.MeshStandardMaterial({ color: "#2a3038", roughness: 0.9 }));
      for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(0.036 * s, 0.193, 0.092); this.pesc.add(g);
        const b = new THREE.Mesh(new RoundedBoxGeometry(0.036, 0.009, 0.01, 2, 0.004), ms); b.rotation.x = -0.25; g.add(b); this.sobr.push({ g, s }); }
      // dentes: arcada de cima presa na cabeça, de baixo no queixo (aparecem quando a boca abre ou no sorriso)
      const md = ext(new THREE.MeshStandardMaterial({ color: "#cfc4a0", roughness: 0.35, emissive: "#3a4038", emissiveIntensity: 0.5 }));
      const arcada = (y, pai, h, cima) => { const g = new THREE.Group(); for (let i = 0; i < 9; i++) { const a = (i - 4) * 0.19; const hh = h * (1.5 + 0.6 * ((i * 7) % 3) / 2); const d = new THREE.Mesh(new THREE.ConeGeometry(0.0031, hh, 5), md); d.position.set(Math.sin(a) * 0.022, y + (cima ? -0.3 : 0.3) * hh, 0.057 + Math.cos(a) * 0.022); d.rotation.set(cima ? Math.PI : 0, a, 0.15 * Math.sin(i * 2.7)); g.add(d); } pai.add(g); return g; };
      arcada(0.1013, this.pesc, 0.0064, true); const inf = arcada(0.0937, this.queixo, 0.0056, false); inf.position.copy(HING).negate();
      { const cav = new THREE.Mesh(new THREE.SphereGeometry(0.03, 14, 10), mPreto); cav.scale.set(1.0, 0.75, 0.62); cav.position.set(0, 0.093, 0.047); this.pesc.add(cav); }
      const lingua = new THREE.Mesh(new THREE.SphereGeometry(0.014, 12, 8), ext(new THREE.MeshStandardMaterial({ color: "#3a1418", roughness: 0.4 }))); lingua.scale.set(1.2, 0.45, 1.3); lingua.position.set(0, 0.09, 0.06); inf.add(lingua);
      this.bracos = []; this.pernas = [];
      for (const s of [1, -1]) {   // 1 = direito (o rosto olha +z, então a direita dele é -x)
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
      this.luz = new THREE.PointLight("#7fdcff", 0, 3.2, 1.7); this.luz.position.set(0, 1.3, 0.25); this.raiz.add(this.luz);
      this.nome = nome;
    }
    // pose procedural (base). Braço para frente = x negativo; joelho dobra = x positivo; cotovelo dobra = x negativo
    pose(p) {
      const z = (o, a) => o.rotation.set(a?.[0] || 0, a?.[1] || 0, a?.[2] || 0);
      this.quadril.position.set(0, 0.9 + (p.alt || 0), 0);
      z(this.quadril, p.quadril); z(this.torso, p.torso); z(this.pesc, p.cab);
      const bo = p.boca || 0, esp = p.espanto || 0, ri = p.riso || 0, br = p.bravo || 0;
      this.queixo.rotation.x = 0.68 * Math.pow(bo, 0.8) + 0.09 * ri + 1.0 * (p.grito || 0);
      const [bd, be] = this.bracos, [pd, pe] = this.pernas;
      z(bd.omb, p.ombD); z(be.omb, p.ombE); bd.cot.rotation.set(p.cotD || 0, 0, 0); be.cot.rotation.set(p.cotE || 0, 0, 0);
      z(pd.qd, p.quadD); z(pe.qd, p.quadE); pd.joe.rotation.x = p.joeD || 0; pe.joe.rotation.x = p.joeE || 0;
      const pis = p.pisca || 0;
      this.olhos.forEach((o) => { o.pg.rotation.x = lerp(-0.4 - 0.5 * esp + 0.18 * ri + 0.22 * br, 1.45, pis); o.pig.rotation.x = -0.25 * ri - 0.1 * br; o.g.scale.setScalar(o.g.userData.esc * (1 + 0.3 * esp - 0.08 * ri)); });
      this.sobr.forEach((b) => { b.g.position.y = 0.193 + 0.015 * esp + 0.006 * bo + 0.004 * ri - 0.008 * br; b.g.position.x = b.s * (0.036 - 0.005 * br); b.g.rotation.z = b.s * (0.34 * esp - 0.18 * ri + 0.08 * bo - 0.42 * br); });
      this._bo = bo;
    }
    // depois da captura: cabeça acompanha a fala
    acompanhaFala(t, sem) { const bo = this._bo || 0; if (bo > 0) { this.pesc.rotateX(-0.1 * bo); this.pesc.rotateZ(0.05 * bo * Math.sin(t * 7 + sem)); } }
    // vira a cabeça para o alvo por cima da captura (para encarar a câmera)
    encara(alvo, w) {
      this.raiz.updateMatrixWorld(true); const pq = this.torso.getWorldQuaternion(Q()).invert();
      const d = alvo.clone().sub(this.pesc.getWorldPosition(V(0, 0, 0))).normalize().applyQuaternion(pq);
      d.y = clamp(d.y, -0.6, 0.6); if (d.z < 0.2) d.z = 0.2; d.normalize();
      this.pesc.quaternion.slerp(Q().setFromUnitVectors(V(0, 0, 1), d), w);
    }
    tique(t, sem, k = 1) {
      const h = (c) => { const s = Math.sin(c * 127.1 + sem * 31.7) * 43758.5453; return s - Math.floor(s); };
      const x = (t + sem) * 2.1, c = Math.floor(x), f = x - c;
      if (h(c) > 0.6 && f < 0.16) { this.pesc.rotateZ((h(c + 7) - 0.5) * 1.1 * k); this.pesc.rotateX((h(c + 3) - 0.5) * 0.5 * k); this.pesc.rotateY((h(c + 5) - 0.5) * 0.5 * k); this.raiz.position.x += (h(c + 9) - 0.5) * 0.06 * k; }
    }
    olhar(alvoMundo, t, sem, peso = 1) {
      this.raiz.updateMatrixWorld(true);
      const sac = V(ruido(t + sem, 0.9) * 0.08, ruido(t + sem + 5, 0.8) * 0.05, 0);   // olhadinhas rápidas
      this.olhos.forEach((o) => { const l = o.g.worldToLocal(alvoMundo.clone()).normalize(); const d = V(0, 0, 1).lerp(l, 0.92 * peso).add(sac).normalize(); o.oo.quaternion.setFromUnitVectors(V(0, 0, 1), d); });
    }
    alfa(a, chao) { this.u.uAlfa.value = a; this.u.uChao.value = chao; this.raiz.visible = a > 0.005; this.extras.forEach((m) => { m.opacity = a; }); this.luz.intensity = 1.6 * a; }
  }
  const pisca = (t, sem) => { const k = (t + sem) % 3.3; return k < 0.14 ? Math.sin(k / 0.14 * Math.PI) : 0; };
  const misturaPose = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[key], y = b[key]; if (Array.isArray(x) || Array.isArray(y)) { const xa = x || [0, 0, 0], ya = y || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => lerp(xa[i] || 0, ya[i] || 0, k)); } else o[key] = lerp(x || 0, y || 0, k); } return o; };
  const somaPose = (a, b) => { const o = { ...a }; for (const key in b) { const y = b[key]; if (Array.isArray(y)) { const x = o[key] || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => (x[i] || 0) + (y[i] || 0)); } else o[key] = (o[key] || 0) + y; } return o; };

  // ---------- captura de movimento: carrega e redireciona para o boneco ----------
  const MOC = {}; for (const n of ["conversa", "parado", "tchau", "bronca", "aponta", "exercicio", "achou", "risada", "surpreso", "fantasma", "dar_ombros"]) MOC[n] = await (await fetch(`assets/mocap/${n}.json`)).json();
    const qDe = (a) => new THREE.Quaternion(a[0], a[1], a[2], a[3]);
  const guinadaCache = {};
  function guinada(c, i0, i1) {   // direção média para onde a pessoa da captura olha nesse trecho (para tirar o giro do corpo)
    const k = `${c}|${i0}|${i1}`; if (guinadaCache[k] !== undefined) return guinadaCache[k];
    const M = MOC[c]; let s = 0, co = 0; for (let i = i0; i <= i1; i++) { const f = V(0, 0, 1).applyQuaternion(qDe(M.q_q[i])); s += f.x; co += f.z; }
    return (guinadaCache[k] = Math.atan2(s, co)); }
  function amostraMoc(c, tl, i0, i1) {
    const M = MOC[c], n = M.p.length, f = clamp(tl * 30, 0, n - 1.001), i = Math.floor(f), k = f - i, j = Math.min(n - 1, i + 1);
    const qs = (nome) => qDe(M[nome][i]).slerp(qDe(M[nome][j]), k);
    const vs = (nome) => V(...M[nome][i]).lerp(V(...M[nome][j]), k).normalize();
    const qy = Q().setFromAxisAngle(YUP, -guinada(c, i0, i1));
    const r = { y: lerp(M.p[i][1], M.p[j][1], k) / M.y_rep, qq: qy.clone().multiply(qs("q_q")), qt: qy.clone().multiply(qs("q_t")), qc: qy.clone().multiply(qs("q_c")) };
    for (const nm of ["bE", "bD", "aE", "aD", "cE", "cD", "kE", "kD"]) r[nm] = vs(nm).applyQuaternion(qy);
    return r;
  }
  const _m4 = new THREE.Matrix4();
  function quatMembro(U, F, perna) {   // U = direção do segmento de cima, F = de baixo (no referencial do pai)
    const Y = U.clone().negate(); let perp = F.clone().addScaledVector(U, -F.dot(U));
    perp.addScaledVector(V(0, 0, perna ? -1 : 1), 0.06); perp.addScaledVector(U, -perp.dot(U));
    if (perp.lengthSq() < 1e-6) perp = V(1, 0, 0).cross(U);
    perp.normalize(); const Z = perna ? perp.negate() : perp; const X = new THREE.Vector3().crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y).normalize();
    _m4.makeBasis(X, Y, Z); return { q: Q().setFromRotationMatrix(_m4), ang: Math.acos(clamp(U.dot(F), -1, 1)) };
  }
  // aplica a captura sobre a pose atual com peso w (0..1)
  function aplicaMoc(P, c, tl, w, i0, i1) {
    if (w <= 0.001) return; const s = amostraMoc(c, tl, i0, i1);
    const iq = s.qq.clone().invert(), it = s.qt.clone().invert();
    P.quadril.quaternion.slerp(s.qq, w); P.torso.quaternion.slerp(iq.clone().multiply(s.qt), w); P.pesc.quaternion.slerp(it.clone().multiply(s.qc), w);
    P.quadril.position.y = lerp(P.quadril.position.y, 0.9 * s.y + (P.quadril.position.y - 0.9), w);
    const membro = (alvo, pivo, U, F, perna, base) => { const r = quatMembro(U.applyQuaternion(base), F.applyQuaternion(base), perna); alvo.quaternion.slerp(r.q, w); pivo.rotation.x = lerp(pivo.rotation.x, perna ? r.ang : -r.ang, w); };
    membro(P.bracos[0].omb, P.bracos[0].cot, s.bD, s.aD, false, it); membro(P.bracos[1].omb, P.bracos[1].cot, s.bE, s.aE, false, it);
    membro(P.pernas[0].qd, P.pernas[0].joe, s.cD, s.kD, true, iq); membro(P.pernas[1].qd, P.pernas[1].joe, s.cE, s.kE, true, iq);
  }
  // roteiro de movimentos de cada fantasma: [ini, fim, clipe, trecho_ini, trecho_fim] (vai e volta dentro do trecho; mistura de 0,4 s nas emendas)
  function tocaRoteiro(P, lista, t) {
    let acum = 0;
    for (const [a, b, c, s0, s1] of lista) {
      const w = janela(a - 0.4, a, b, b + 0.4, t); if (w <= 0) continue;
      const L = s1 - s0, u = (t - a) % (2 * L), tl = s0 + (u < L ? u : 2 * L - u);
      const i0 = Math.floor(s0 * 30), i1 = Math.min(MOC[c].p.length - 1, Math.floor(s1 * 30));
      acum += w; aplicaMoc(P, c, Math.max(0, tl), acum === w ? w : w / acum, i0, i1);
    }
  }

  // ---------- elenco ----------
  const cida = new Pessoa("cida");
  const juve = new Pessoa("juve", { escala: 0.96 });
  const mrb = new Pessoa("mrb", { escala: 1.06 });
  const vend = new Pessoa("vend");
  const ELENCO = { CIDA: cida, VENDEDOR: vend, JUVENAL: juve, MAROMBA: mrb };
  // acessórios (também meio transparentes)
  const extraDe = (P, obj) => { obj.traverse((m) => { if (m.isMesh) { m.material = m.material.clone(); m.material.transparent = true; m.castShadow = false; P.extras.push(m.material); } }); return obj; };
  function isopor(w, h, d, texto) { const g = new THREE.Group();
    const corpo = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, 0.03), new THREE.MeshStandardMaterial({ color: "#d8f4ff", roughness: 0.95, map: canvasTex(512, 256, (c, W2, H2) => { c.fillStyle = "#f4f3ee"; c.fillRect(0, 0, W2, H2); c.fillStyle = "#d8262a"; c.font = "bold 92px sans-serif"; c.textAlign = "center"; c.fillText(texto[0], W2 / 2, 120); c.fillStyle = "#1c5fc4"; c.font = "bold 50px sans-serif"; c.fillText(texto[1], W2 / 2, 200); }) }));
    g.add(corpo); const tampa2 = new THREE.Mesh(new RoundedBoxGeometry(w + 0.02, 0.05, d + 0.02, 2, 0.02), std("#5aaaf0", 0.6)); tampa2.position.y = h / 2; g.add(tampa2); return g; }
  const isoporV = extraDe(vend, isopor(0.46, 0.32, 0.3, ["PICOLÉ", "MATE • COCO"])); isoporV.position.set(-0.3, -0.25, 0.0); isoporV.rotation.y = Math.PI / 2; vend.torso.add(isoporV);
  { const alca = extraDe(vend, new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.9, 5), std("#1c1c1c", 0.8))); alca.position.set(-0.07, 0.24, 0.03); alca.rotation.z = -0.62; vend.torso.add(alca); }
  const picole = extraDe(vend, new THREE.Group()); { const p = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.1, 0.022, 3, 0.012), std("#ff6f9a", 0.35, 0, { emissive: "#ff4f7a", emissiveIntensity: 0.3 })); p.position.y = 0.07; picole.add(p); const pa = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.07, 0.004), std("#e8d0a0", 0.8)); picole.add(pa); extraDe(vend, picole); }
  vend.bracos[0].mao.add(picole); picole.position.set(0, -0.06, 0.04); picole.rotation.x = Math.PI;
  const colher = extraDe(juve, new THREE.Group()); { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.16, 6), std("#c8c8c4", 0.25, 0.9)); c.position.y = -0.04; colher.add(c); const p = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 6), std("#c8c8c4", 0.25, 0.9)); p.scale.set(1, 0.3, 1.4); p.position.y = -0.12; colher.add(p); extraDe(juve, colher); }
  juve.bracos[1].mao.add(colher);
  // gotas de suor do maromba (fantasma suado, piada)
  const suor = []; for (let i = 0; i < 4; i++) { const g = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), new THREE.MeshStandardMaterial({ color: "#d8f2ff", roughness: 0.05, transparent: true, emissive: "#6fd0ff", emissiveIntensity: 0.5 })); mrb.extras.push(g.material); g.scale.y = 1.5; mrb.pesc.add(g); g.visible = false; suor.push(g); }

  // ---------- poses base ----------
  const flutuando = (t, sem) => ({ alt: 0.03 * Math.sin(t * 1.3 + sem), ombD: [0.06 * Math.sin(t * 0.9 + sem), 0, 0.18 + 0.05 * Math.sin(t * 0.7 + sem)], ombE: [0.06 * Math.sin(t * 0.8 + sem + 1), 0, -0.18 - 0.05 * Math.sin(t * 0.6 + sem)], cotD: -0.3, cotE: -0.3,
    quadD: [-0.15, 0, 0.04], quadE: [-0.05, 0, -0.04], joeD: 0.35 + 0.1 * Math.sin(t * 1.1 + sem), joeE: 0.25 + 0.1 * Math.sin(t * 1.3 + sem),
    cab: [0.05 * Math.sin(t * 0.5 + sem), 0.1 * Math.sin(t * 0.31 + sem), 0.06 * Math.sin(t * 0.43 + sem)], torso: [0.02, 0.03 * Math.sin(t * 0.4 + sem), 0.03 * Math.sin(t * 0.37 + sem)] });
  const levantando = (t) => ({ ombD: [-2.9, 0, 0.25], ombE: [-2.9, 0, -0.25], cotD: -0.5 - 0.1 * Math.sin(t * 9), cotE: -0.5 - 0.1 * Math.sin(t * 9), torso: [-0.12, 0, 0], cab: [-0.4, 0, 0], alt: -0.08, quadD: [-0.5, 0, 0.1], quadE: [-0.5, 0, -0.1], joeD: 0.8, joeE: 0.8 });
  const falaAtual = (t) => { let q = null; for (const f of T.falas) if (t >= f.ini - 0.15 && t < f.ini + f.dur) q = f.quem; return q; };
