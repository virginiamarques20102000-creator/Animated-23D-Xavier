
  // ======================= FORMIGAS (rig procedural) =======================
  const G = {};
  for (const n of ["corpo", "coxa", "femur", "tibia", "tarso", "escapo", "funiculo", "mandibula"]) G[n] = await carregaMalha(n);
  const quitina = (cor, rug = 0.34) => new THREE.MeshPhysicalMaterial({ vertexColors: true, color: cor, roughness: rug, clearcoat: 0.9, clearcoatRoughness: 0.18 });
  const olhoMat = new THREE.MeshPhysicalMaterial({ color: "#0c0b0e", roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.04, envMapIntensity: 1.6 });
  const geoOlho = new THREE.SphereGeometry(1, 32, 24);
  const _q = new THREE.Quaternion(), _v = V(0, 0, 0), _w = V(0, 0, 0), UP = V(0, 1, 0);
  // coloca uma peça unitária (eixo +y) entre A e B; k = espessura relativa
  function liga(m, A, B, k = 1, roll = null) {
    _v.subVectors(B, A); const L = _v.length(); m.position.copy(A); m.quaternion.setFromUnitVectors(UP, _v.divideScalar(L || 1));
    m.scale.set(L * k, L, L * k);
  }
  // IK de dois ossos: joelho entre H e T, dobrado para o lado do "polo"
  function ik2(H, Tg, L1, L2, polo) {
    const d = V(0, 0, 0).subVectors(Tg, H); let dist = d.length(); d.divideScalar(dist || 1);
    dist = clamp(dist, Math.abs(L1 - L2) + 0.01, (L1 + L2) * 0.999);
    const a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist), h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
    const per = polo.clone().addScaledVector(d, -polo.dot(d)).normalize();
    return { K: H.clone().addScaledVector(d, a).addScaledVector(per, h), T: H.clone().addScaledVector(d, dist) };
  }
  // pernas: [lado, par]; ancoragem no tórax, pé em repouso (referencial do corpo)
  const PERNAS = [];
  for (const par of [0, 1, 2]) for (const lado of [-1, 1]) PERNAS.push({ lado, par,
    anc: V(0.4 * lado, [1.38, 1.32, 1.3][par], [-1.25, -0.55, 0.05][par]),
    pe: V([3.0, 3.7, 3.4][par] * lado, 0, [-3.9, -0.5, 3.0][par]),
    L: [[0.55, 1.45, 1.5, 1.2], [0.5, 1.5, 1.5, 1.2], [0.55, 1.7, 1.8, 1.4]][par],
    grupo: (par + (lado > 0 ? 1 : 0)) % 2 });

  class Formiga {
    constructor(cor, { corpo = true, olhos = true, escala = 1, corPernas = null } = {}) {
      this.esc = escala; this.raiz = new THREE.Group(); this.raiz.scale.setScalar(escala); scene.add(this.raiz);
      this.mundo = new THREE.Group(); scene.add(this.mundo);           // pernas ficam em coordenadas do mundo
      const mc = quitina(cor), mp = quitina(corPernas || cor, 0.4);
      if (corpo) { this.corpo = new THREE.Mesh(G.corpo, mc); this.raiz.add(this.corpo); }
      if (olhos) for (const s of [-1, 1]) { const o = new THREE.Mesh(geoOlho, olhoMat); o.scale.set(0.27, 0.34, 0.33); o.position.set(0.72 * s, 1.88, -2.68); o.rotation.y = -0.5 * s; this.raiz.add(o); }
      this.pernas = PERNAS.map((p) => { const ms = ["coxa", "femur", "tibia", "tarso"].map((n) => { const m = new THREE.Mesh(G[n], mp); m.castShadow = true; this.mundo.add(m); return m; }); return { ...p, ms }; });
      this.antenas = [-1, 1].map((s) => { const e = new THREE.Mesh(G.escapo, mp), f = new THREE.Mesh(G.funiculo, mp); e.castShadow = f.castShadow = true; this.mundo.add(e, f); return { s, e, f }; });
      this.mands = [-1, 1].map((s) => { const m = new THREE.Mesh(G.mandibula, mp); m.castShadow = true; this.raiz.add(m); return { s, m }; });
      sombras(this.raiz);
      this.mat = new THREE.Matrix4();
    }
    set visivel(v) { this.raiz.visible = v; this.mundo.visible = v; }
    // st: { pos, yaw, pitch, roll, s (distância andada), alt, empina (0..1), gesto:{i:Vector3 no corpo}, antena:{abre, sobe, onda, t}, boca, t, cab (inclina cabeça) }
    pose(st) {
      const e = this.esc, t = st.t || 0;
      const empina = st.empina || 0;
      this.raiz.position.copy(st.pos); this.raiz.rotation.set(0, 0, 0); this.raiz.rotation.order = "YXZ";
      this.raiz.rotation.y = st.yaw || 0; this.raiz.rotation.x = (st.pitch || 0) + empina * 0.55; this.raiz.rotation.z = st.roll || 0;
      this.raiz.position.y += (st.alt || 0) * e + empina * 0.9 * e + Math.abs(Math.sin((st.s || 0) * 1.9)) * 0.06 * e;
      this.raiz.updateMatrixWorld(true); this.mat.copy(this.raiz.matrixWorld);
      const B = this.mat, S = 1.7, s = (st.s || 0) / e;
      const nivel = new THREE.Matrix4().compose(st.pos, _q.setFromEuler(new THREE.Euler(0, st.yaw || 0, 0)), V(e, e, e));
      for (const p of this.pernas) {
        const A = p.anc.clone().applyMatrix4(B), C = p.anc.clone().add(V(0.32 * p.lado, -0.22, 0)).applyMatrix4(B);
        let F;
        const g = st.gesto && st.gesto[p.par * 2 + (p.lado > 0 ? 1 : 0)];
        if (g && g.peso > 0) F = g.v.clone().applyMatrix4(B);
        if (!g || g.peso < 1) {
          const c = s / S + p.grupo * 0.5 + p.par * 0.04, f = c - Math.floor(c);
          let dz, lev = 0; if (f < 0.5) dz = lerp(-S / 2, S / 2, f / 0.5); else { const k = (f - 0.5) / 0.5; dz = lerp(S / 2, -S / 2, k); lev = Math.sin(k * Math.PI) * 0.55; }
          const pe = p.pe.clone(); pe.z += dz; if (empina > 0 && p.par === 2) pe.z += 0.6 * empina;
          const Fw = pe.applyMatrix4(nivel); Fw.y = (st.chao ? st.chao(Fw.x, Fw.z) : st.pos.y) + lev * e + 0.05 * e;
          F = F ? F.lerp(Fw, 1 - g.peso) : Fw;
        }
        const [Lc, Lf, Lt, Lta] = p.L.map((x) => x * e);
        // tarso: parte do pé e aponta para fora/baixo
        const fora = F.clone().sub(C); fora.y = 0; fora.normalize();
        const Ts = F.clone().addScaledVector(fora, -Lta * 0.78).add(V(0, Lta * 0.55, 0));
        const polo = fora.clone().add(V(0, 0.75, 0));
        const { K, T: Tt } = ik2(C, Ts, Lf, Lt, polo);
        liga(p.ms[0], A, C, 2.2); liga(p.ms[1], C, K, 1.0); liga(p.ms[2], K, Tt, 1.0); liga(p.ms[3], Tt, F, 1.0);
      }
      // antenas: escapo sai da testa, funículo dobra para a frente ("cotovelo")
      const an = st.antena || {};
      for (const a of this.antenas) {
        const base = V(0.3 * a.s, 2.05, -3.05).applyMatrix4(B);
        const onda = an.onda ?? 1, ab = an.abre ?? 0.5, so = an.sobe ?? 0.4;
        const yaw = (st.yaw || 0) + a.s * (-0.45 - ab * 0.5) + onda * 0.25 * ruido(t + a.s * 3.1, 1.3);
        const pit = (st.pitch || 0) + empina * 0.55 + so + onda * 0.2 * ruido(t + 7 + a.s, 1.1);
        const d1 = V(Math.sin(yaw) * Math.cos(pit), Math.sin(pit), -Math.cos(yaw) * Math.cos(pit));
        const cot = base.clone().addScaledVector(d1, 1.7 * e);
        const pit2 = pit - 0.9 - (an.cai || 0) + onda * 0.3 * ruido(t + 11 + a.s * 5, 1.7), yaw2 = yaw + a.s * 0.5;
        const d2 = V(Math.sin(yaw2) * Math.cos(pit2), Math.sin(pit2), -Math.cos(yaw2) * Math.cos(pit2));
        liga(a.e, base, cot, 1.0); liga(a.f, cot, cot.clone().addScaledVector(d2, 1.9 * e), 1.0);
      }
      // mandíbulas abrem com a fala
      const boca = st.boca || 0;
      for (const m of this.mands) { m.m.position.set(0.26 * m.s, 1.28, -3.2); m.m.rotation.set(-Math.PI / 2 - 0.25, 0, 0, "XYZ"); m.m.rotateZ(-m.s * (0.12 + boca * 0.55)); m.m.scale.set(m.s * 0.95, 0.95, 0.95); }
    }
  }

  // óculos e prancheta da chefe
  function oculos() {
    const g = new THREE.Group(); const ouro = std("#d9a93a", 0.25, 1);
    for (const s of [-1, 1]) { const ar = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.035, 8, 32), ouro); ar.position.set(0.42 * s, 1.95, -3.15); ar.rotation.y = 0.35 * s; g.add(ar);
      const le = new THREE.Mesh(new THREE.CircleGeometry(0.33, 24), new THREE.MeshPhysicalMaterial({ color: "#ffffff", transparent: true, opacity: 0.18, roughness: 0, clearcoat: 1 })); le.position.copy(ar.position); le.rotation.copy(ar.rotation); g.add(le);
      const has = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.1, 6), ouro); has.rotation.x = Math.PI / 2; has.position.set(0.72 * s, 1.95, -2.62); g.add(has); }
    const ponte = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.03, 6, 12, Math.PI), ouro); ponte.position.set(0, 1.98, -3.22); g.add(ponte);
    return g;
  }
  function prancheta() {
    const g = new THREE.Group();
    const placa = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.08, 2.8), std("#a5703d", 0.6)); g.add(placa);
    const papel = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 2.4), new THREE.MeshStandardMaterial({ roughness: 0.9, map: canvasTex(128, 160, (c, w, h) => { c.fillStyle = "#fbf8f0"; c.fillRect(0, 0, w, h); c.strokeStyle = "#5a6a8a"; c.lineWidth = 3; for (let y = 34; y < h - 10; y += 16) { c.beginPath(); c.moveTo(12, y); c.lineTo(w - 12 - (y % 3) * 14, y); c.stroke(); } c.fillStyle = "#d22"; c.font = "bold 22px sans-serif"; c.fillText("META: 50x", 10, 24); }) }));
    papel.rotation.x = -Math.PI / 2; papel.position.y = 0.05; papel.position.z = 0.15; g.add(papel);
    const clipe = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.18, 0.35), std("#c9ccd0", 0.25, 1)); clipe.position.set(0, 0.1, -1.25); g.add(clipe);
    sombras(g); return g;
  }

  // personagens
  const chefe = new Formiga("#9a1f1a"); chefe.raiz.add(oculos());
  const pranch = prancheta(); scene.add(pranch);
  const colega = new Formiga("#1d1f2a");
  const graoColega = new THREE.Mesh(new THREE.CapsuleGeometry(0.75, 2.6, 6, 16), new THREE.MeshPhysicalMaterial({ color: "#ff4fa0", roughness: 0.25, clearcoat: 0.8 }));
  graoColega.rotation.x = Math.PI / 2 - 0.2; graoColega.position.set(0, 3.2, 0.8); colega.raiz.add(graoColega); graoColega.castShadow = true;
  // fila na trilha (vão e voltam carregando cristais de açúcar e granulado)
  const CORES_F = ["#3a1c12", "#1d1f2a", "#7a2a14", "#a2471c", "#2b1810", "#5a1810"];
  const fila = []; { const r = rng(17); for (let i = 0; i < 14; i++) { const f = new Formiga(CORES_F[i % CORES_F.length], { escala: 0.92 + r() * 0.16 }); f.carga = null;
    if (i % 2) { const c = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1.3, 1.3), new THREE.MeshPhysicalMaterial({ color: "#ffffff", roughness: 0.1, clearcoat: 1, transparent: true, opacity: 0.9 })); c.position.set(0, 1.2, -4.0); c.rotation.set(0.5, 0.6, 0.2); f.raiz.add(c); }
    fila.push(f); } }
  // multidão no formigueiro
  const povo = []; { const r = rng(23); for (let i = 0; i < 22; i++) { const f = new Formiga(CORES_F[(i * 5) % CORES_F.length], { escala: 0.9 + r() * 0.2 }); f.fase = r() * 6; f.ang = (i / 22) * Math.PI * 2 + r() * 0.2; f.dist = 13 + r() * 18; povo.push(f); } }
  // formigas dormindo na câmara (fundo)
  const dorminhocas = [0, 1].map((i) => new Formiga(CORES_F[i + 2]));

  // ---------- EU: patas, antenas e mandíbulas em primeira pessoa ----------
  const corEu = "#d4561a";
  const eu = new Formiga(corEu, { corpo: false, olhos: false });
  eu.mands.forEach((m) => eu.raiz.remove(m.m));
  const euAnt = eu.antenas; const euMand = [-1, 1].map((s) => { const m = new THREE.Mesh(G.mandibula, new THREE.MeshPhysicalMaterial({ vertexColors: true, color: "#4a200c", roughness: 0.6, clearcoat: 0.2, clearcoatRoughness: 0.3 })); camera.add(m); return { s, m }; });
  // migalha que ele leva no fim (bem pequenininha)
  const migalha = (() => { const g = new THREE.IcosahedronGeometry(1, 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); v.multiplyScalar(1 + 0.25 * n1(v.x * 4 + 2) * n1(v.y * 4)); p.setXYZ(i, v.x, v.y * 0.7, v.z); } g.computeVertexNormals(); const m = new THREE.Mesh(g, M.biscoito); m.scale.setScalar(0.13); camera.add(m); return m; })();
  // fios de refrigerante grudando nas patas
  const fiosRefri = [0, 1, 2, 3].map(() => { const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 8, 1), refriMat); m.geometry.translate(0, 0.5, 0); m.visible = false; scene.add(m); return m; });
