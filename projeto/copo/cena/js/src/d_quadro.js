
  // ======================= PÓS: profundidade de campo macro, bloom, tone mapping, lente =======================
  const RW = Math.round(W * PR), RH = Math.round(H * PR);
  const rtCena = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, samples: 2 });
  rtCena.depthTexture = new THREE.DepthTexture(RW, RH); rtCena.depthTexture.type = THREE.FloatType;
  const rtDof = new THREE.WebGLRenderTarget(Math.round(RW / 2), Math.round(RH / 2), { type: THREE.HalfFloatType });
  const COC_GLSL = `uniform sampler2D tProf; uniform float uNear, uFar, uFoco, uK, uKPerto, uCocMax;
    float distDe(vec2 uv){ float d = texture2D(tProf, uv).x; return (uNear*uFar)/(uFar - d*(uFar-uNear)); }
    float cocDe(float z){ float c = 1. - uFoco/z; c = c>0. ? c*uK : -c*uK*uKPerto; return min(c, uCocMax); }`;
  const uDof = { tCor: { value: rtCena.texture }, tProf: { value: rtCena.depthTexture }, uNear: { value: 0.08 }, uFar: { value: 9000 }, uFoco: { value: 20 }, uK: { value: 0.016 }, uKPerto: { value: 0.06 }, uCocMax: { value: 0.012 }, uAsp: { value: W / H }, uRes: { value: new THREE.Vector2(RW / 2, RH / 2) } };
  const quadDof = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: uDof, depthTest: false, depthWrite: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: `uniform sampler2D tCor; uniform float uAsp; uniform vec2 uRes; ${COC_GLSL} varying vec2 vUv;
      void main(){ float zc = distDe(vUv); float cc = cocDe(zc);            // coc em fração da largura
        vec3 s = texture2D(tCor, vUv).rgb; float w = 1.; float px = 1./uRes.x;
        for(int i=1;i<56;i++){ float fi=float(i); float r = sqrt(fi/55.)*uCocMax; float a = fi*2.39996;
          vec2 o = vec2(cos(a), sin(a)*uAsp)*r; vec2 u = vUv + o;
          float zs = distDe(u); float cs = cocDe(zs); if(zs > zc) cs = min(cs, cc*1.2+0.0006);
          float wi = clamp((cs - r)/(px*2.) + 1., 0., 1.);
          vec3 c = texture2D(tCor, u).rgb; c = min(c, vec3(40.)); s += c*wi; w += wi; }
        gl_FragColor = vec4(s/w, cc); }` }));
  const cenaDof = new THREE.Scene(); cenaDof.add(quadDof); const camOrto = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const composer = new EffectComposer(renderer); composer.setPixelRatio(PR); composer.setSize(W, H);
  const combina = new ShaderPass(new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, tCor: { value: rtCena.texture }, tProf: { value: rtCena.depthTexture }, tDof: { value: rtDof.texture }, uNear: uDof.uNear, uFar: uDof.uFar, uFoco: uDof.uFoco, uK: uDof.uK, uKPerto: uDof.uKPerto, uCocMax: uDof.uCocMax, uRes: { value: new THREE.Vector2(RW, RH) } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tCor, tDof; uniform vec2 uRes; ${COC_GLSL} varying vec2 vUv;
      void main(){ vec3 a = texture2D(tCor, vUv).rgb; vec4 b = texture2D(tDof, vUv); float c = max(cocDe(distDe(vUv)), b.a);
        float k = smoothstep(0.7/uRes.x, 2.6/uRes.x, c); gl_FragColor = vec4(mix(a, b.rgb, k), 1.); }` }));
  composer.addPass(combina);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.12, 0.45, 0.95); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0.004 }, uVin: { value: 1.0 }, uRes: { value: new THREE.Vector2(RW, RH) }, uMolhado: { value: 0 }, uLaranja: { value: 0 }, uBranco: { value: 0 }, uPreto: { value: 0 }, uDesmaio: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur, uRes; uniform float uT,uAb,uVin,uMolhado,uLaranja,uBranco,uPreto,uDesmaio; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec2 uv = vUv;
        // lente molhada: gota escorrendo distorce a imagem
        if(uMolhado>0.){ vec2 q = uv-vec2(.5,.62); q.x*=0.56; float r=length(q); float bolha = smoothstep(.42,.05,r);
          uv += normalize(q+1e-4)*(-0.06*bolha + 0.012*sin(r*60.-uT*8.))*uMolhado; }
        vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=uv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        if(uMolhado>0.){ vec3 bl=vec3(0.); for(int i=0;i<8;i++){ float a=float(i)*.785; bl+=texture2D(tDiffuse, uv+vec2(cos(a),sin(a)*0.56)*0.012).rgb; } c=mix(c, bl/8., uMolhado*0.7); }
        c = mix(c, c*vec3(1.25,0.75,0.35)+vec3(0.12,0.05,0.), uLaranja);
        float l = dot(c, vec3(0.299,0.587,0.114)); c = mix(vec3(l), c, 1.14);   // cores vivas
        c = mix(c, c*c*(3.-2.*c), 0.18);
        vec2 q=vUv-.5; q.x*=0.6; c*=mix(1., smoothstep(.8,.18,length(q)), .3*uVin);
        c *= 1. - uDesmaio*smoothstep(0.12, 0.5, length(q)*(1.6 - uDesmaio));
        float g=h(floor(vUv*uRes)+fract(uT*7.)*91.)-.5; c+=g*0.02;
        c = mix(c, vec3(1.,0.98,0.94), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================
  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const HIP_CAM = [V(-0.55, -1.05, 0.7), V(0.55, -1.05, 0.7), V(-0.65, -1.15, 1.4), V(0.65, -1.15, 1.4), V(-0.6, -1.25, 2.1), V(0.6, -1.25, 2.1)];
  const PE_EU = [V(-1.6, 0, -5.7), V(1.6, 0, -5.7), V(-3.3, 0, -1.8), V(3.3, 0, -1.8), V(-2.7, 0, 2.4), V(2.7, 0, 2.4)];
  const LEU = [[0.55, 1.9, 1.9, 1.45], [0.55, 1.9, 1.9, 1.45], [0.5, 1.7, 1.7, 1.3], [0.5, 1.7, 1.7, 1.3], [0.55, 1.8, 1.9, 1.4], [0.55, 1.8, 1.9, 1.4]];
  const mB = new THREE.Matrix4();
  function pernasEu(t, cm) {
    const c = cm.corpo, S = 1.7, s = c.s;
    mB.compose(c.p, c.q, V(1, 1, 1));
    const camM = camera.matrixWorld;
    eu.pernas.forEach((p, i) => {
      const lado = p.lado, par = p.par, Ls = LEU[i];
      const Hw = p.anc.clone().applyMatrix4(mB);
      const cc = s / S + p.grupo * 0.5 + par * 0.04, f = cc - Math.floor(cc);
      let dz, lev = 0; if (f < 0.5) dz = lerp(-S / 2, S / 2, f / 0.5); else { const k = (f - 0.5) / 0.5; dz = lerp(S / 2, -S / 2, k); lev = Math.sin(k * Math.PI) * 0.6; }
      const pe = PE_EU[i].clone(); pe.z += dz; pe.y = lev + 0.05;
      if (c.onde === "borda") pe.y -= Math.max(0, Math.abs(pe.x) - 1.2) * 0.9;
      if (c.onde === "mesa2") { const tre = Math.exp(-(t - T_POUSA) * 0.4); pe.x *= 1 + 0.12 * tre * Math.sin(t * 7 + i); pe.x *= 1 + 0.35 * smooth(57.6, 58.6, t); }
      const Fw = pe.applyMatrix4(mB);
      // referencial da câmera: debatendo / nadando / gritando
      const fase = t * (c.nado ? 9 : 13) + i * 1.1;
      const bate = 0.45 * Math.sin(fase) + 0.3 * ruido(t + i * 3, 4);
      let Fc = V([0.6, 1.0, 1.1][par] * lado + 0.3 * bate, -0.5 + [0.55, 0.0, -0.45][par] + 0.35 * bate, -2.1 - 0.35 * par + 0.25 * bate);
      if (c.nado) Fc = V([0.75, 1.15, 1.25][par] * lado + 0.25 * Math.sin(fase), -0.95 - 0.2 * par + 0.3 * Math.sin(fase + 1.4), -1.7 - 0.4 * par + 0.55 * Math.cos(fase));
      let w = c.agita;
      if (par === 0 && c.ergue > 0) { const Fe = V(0.8 * lado, 0.1 + 0.18 * Math.sin(t * 12 + lado), -1.9); Fc.lerp(Fe, c.ergue / Math.max(c.ergue, c.agita, 1e-3)); w = Math.max(w, c.ergue); }
      if (c.onde === "boca" && par === 0) { const reza = janela(45.6, 45.8, 46.8, 47.0, t); if (reza > 0) { Fc.lerp(V(0.18 * lado, -0.35 + 0.05 * Math.sin(t * 9), -1.5), reza / Math.max(reza, w, 1e-3)); w = Math.max(w, reza); } }
      Fc.applyMatrix4(camM);
      const Hc = HIP_CAM[i].clone().applyMatrix4(camM);
      const H = Hw.lerp(Hc, w), F = Fw.lerp(Fc, w);
      const latW = V(lado, 0, 0).applyQuaternion(w > 0.5 ? camera.quaternion : c.q);
      const upW = V(0, 1, 0).applyQuaternion(c.q);
      const C = H.clone().addScaledVector(upW, -0.22).addScaledVector(latW, 0.32);
      const fora = F.clone().sub(C); const foraH = fora.clone().addScaledVector(upW, -fora.dot(upW));
      const fd = foraH.lengthSq() > 1e-6 ? foraH.normalize() : fora.normalize();
      const Ts = F.clone().addScaledVector(fd, -Ls[3] * 0.78).addScaledVector(upW, Ls[3] * 0.55).lerp(F.clone().addScaledVector(C.clone().sub(F).normalize(), Ls[3] * 0.9), w);
      const polo = fd.clone().addScaledVector(upW, 1.4).lerp(V(lado, 0, 0).applyQuaternion(camera.quaternion), w);
      const { K, T: Tt } = ik2(C, Ts, Ls[1], Ls[2], polo);
      liga(p.ms[0], H, C, 2.2); liga(p.ms[1], C, K, 1.45); liga(p.ms[2], K, Tt, 1.5); liga(p.ms[3], Tt, F, 1.5);
    });
    // antenas (referencial da câmera)
    const panico = clamp(c.agita), murcha = smooth(48.7, 49.5, t) * (1 - 0.6 * janela(50.3, 50.8, 55.0, 55.4, t)) + smooth(57.6, 58.6, t), alerta = c.ergue + janela(21.4, 21.7, 23.9, 24.4, t);
    const relax = janela(15.0, 15.4, 19.8, 20.1, t);
    for (const a of eu.antenas) {
      const sd = a.s, onda = 0.6 + 2.2 * panico + 0.6 * relax;
      const base = V(0.36 * sd, 0.5, -0.05);
      let d1 = V(0.38 * sd + 0.15 * relax * sd, 0.78 - 0.4 * murcha + 0.2 * alerta - 0.15 * relax, -0.5);
      d1.x += 0.08 * onda * ruido(t + sd * 3, 1.6); d1.y += 0.08 * onda * ruido(t + 5 + sd, 1.9);
      let d2 = V(0.12 * sd, -0.25 - 0.6 * murcha + 0.45 * alerta, -1);
      d2.x += 0.15 * onda * ruido(t + 9 + sd * 7, 2.3); d2.y += 0.15 * onda * ruido(t + 2 + sd * 4, 2.1);
      const B0 = base.applyMatrix4(camM), Cc = camera.localToWorld(V(0.36 * sd, 0.5, -0.05).addScaledVector(d1.normalize(), 1.75));
      const dirW = d2.normalize().transformDirection(camM);
      liga(a.e, B0, Cc, 0.75); liga(a.f, Cc, Cc.clone().addScaledVector(dirW, 1.95), 0.6);
    }
    const bocaEu = bocaDe("EU", t);
    for (const m of euMand) {
      m.m.position.set(0.2 * m.s, -0.86, -0.45);
      m.m.quaternion.setFromUnitVectors(UP, V(-0.1 * m.s, 0.2, -1).normalize());
      m.m.rotateZ(-m.s * (0.08 + bocaEu * 0.45 + 0.15 * clamp(c.agita) * Math.max(0, Math.sin(t * 17))));
      m.m.scale.set(m.s * 0.5, 0.5, 0.5);
    }
  }

  const FOCO = [[0, 120], [2.6, 70], [5.2, 45], [5.6, 16], [7.45, 18], [7.8, 30], [8.35, 25], [9.0, 14], [10.1, 20], [13.5, 15], [14.6, 26], [15.6, 90], [18.6, 60], [20.0, 45], [21.3, 120], [24.4, 160], [26.7, 115],
    [31.0, 70], [33.5, 25], [34.9, 45], [37.6, 18], [39.5, 12], [42.9, 20], [44.6, 16], [46.9, 14], [47.2, 60], [48.65, 40], [50.4, 190], [55.4, 60], [57.6, 190], [58.8, 300]];
  const foco = (t) => { let i = 0; while (i < FOCO.length - 2 && FOCO[i + 1][0] <= t) i++; const [a, fa] = FOCO[i], [b, fb] = FOCO[i + 1]; const k = smooth(a, a + Math.min(0.45, b - a), t); return Math.exp(lerp(Math.log(fa), Math.log(fb), k)); };
  const piscadas = [3.2, 11.0, 18.4, 23.2, 28.6, 44.0, 50.6, 53.4, 57.0];
  const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), qI = new THREE.Quaternion();
  const MAO_DESC = new THREE.Matrix4().compose(V(230, -300, 430), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -0.3, 0)), V(1, 1, 1));
  const pA = V(0, 0, 0), qA = new THREE.Quaternion(), sA = V(0, 0, 0), pB = V(0, 0, 0), qB2 = new THREE.Quaternion(), sB = V(0, 0, 0);
  const ligaBraco = (m, A, B, r) => { const d = B.clone().sub(A); const L2 = d.length(); m.position.copy(A); m.quaternion.setFromUnitVectors(UP, d.divideScalar(L2 || 1)); m.scale.set(r, L2, r); };

  function quadro(t) {
    t = clamp(t, 0, DUR);
    // ---------- copo e líquido ----------
    const cp = copoPose(t), L = nivel(t, cp);
    copo.position.copy(cp.p); copo.rotation.set(cp.th, 0, 0); copo.updateMatrixWorld(true);
    uInvCopo.value.copy(copo.matrixWorld).invert();
    planoLiq.constant = L;
    tampa.position.set(cp.p.x, L, cp.p.z); texOnda.offset.set(t * 0.03, t * 0.05); texOnda.repeat.set(3, 3);
    for (let i = 0; i < N_BOLHA; i++) { const b = dadosBolha[i]; let y;
      if (b.parede) y = b.y0 + 0.5 * Math.sin(t + i); else { const h = ALT - FUNDO - 4; y = FUNDO + 2 + ((b.y0 - FUNDO + b.v * t + b.f * h) % h); }
      const sc = b.s * (b.parede ? 1 : 0.6 + 0.6 * (y - FUNDO) / (NIVEL0 - FUNDO));
      m4.compose(V(b.x + (b.parede ? 0 : 0.6 * Math.sin(t * 3 + i)), y, b.z), qI, V(sc, sc, sc)); bolhas.setMatrixAt(i, m4); }
    bolhas.instanceMatrix.needsUpdate = true;
    gelos.forEach((g, i) => { const gp = geloPose(i, t, cp, L); g.position.copy(gp.p); g.quaternion.copy(gp.q); });
    // respingos: queda no guaraná (9.0) e tosse (47.2)
    { let vis = false; for (let i = 0; i < N_RESP; i++) { const d = dadosResp[i]; let p = null, sc = d.s;
        if (i < 45) { const dt = t - 9.0; if (dt > 0 && dt < 0.9) { p = V(Math.cos(d.a) * d.v * dt, d.vy * dt - 160 * dt * dt, Math.sin(d.a) * d.v * dt).add(flutua(0, -24, cp, L)); if (p.y < L - 0.5) p = null; } }
        else { const dt = t - T_TOSSE; if (dt > 0 && dt < 1.3) { const hp = cabecaPose(T_TOSSE), o = cabMundo(V(0, -1, -16), hp); const dir = V(Math.cos(d.a) * 0.45, 0.25 + 0.5 * d.d, -1).normalize(); p = o.addScaledVector(dir, (60 + 160 * d.v / 36) * dt).add(V(0, -260 * dt * dt, 0)); if (p.y < 0.4) p = null; sc *= 1.6; } }
        if (p) { vis = true; m4.compose(p, qI, V(sc, sc * 1.25, sc)); } else m4.compose(V(0, -1e4, 0), qI, V(0.001, 0.001, 0.001));
        resp.setMatrixAt(i, m4); } resp.instanceMatrix.needsUpdate = true; resp.visible = vis; }
    // ---------- Tio ----------
    const hp = cabecaPose(t); cabeca.position.copy(hp.p); cabeca.quaternion.copy(hp.q); uJaw.value = jawDe(t);
    cabeca.updateMatrixWorld(true);
    // ---------- câmera ----------
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    const ca = poseCamera(Math.max(0, t - 1 / 120)); aplicaCamera(ca, camAnt);
    // olhos do Tio seguem a formiga
    const alvoOlho = cabeca.worldToLocal(camera.position.clone());
    const pisca = piscadas.reduce((a, p) => Math.max(a, janela(p, p + 0.06, p + 0.1, p + 0.18, t)), 0);
    const espanto = janela(21.4, 21.7, 23.6, 24.2, t) * 0.6 + janela(51.4, 51.7, 55.0, 55.6, t) + janela(47.0, 47.1, 49.6, 49.9, t) * -0.6;
    olhosT.forEach((o) => { const d = alvoOlho.clone().sub(o.g.position).normalize(); const dl = V(0, 0, -1).lerp(d, 0.85).normalize(); o.o.quaternion.setFromUnitVectors(V(0, 0, -1), dl);
      o.palp.rotation.x = lerp(0.42 + 0.3 * espanto, -0.42, pisca); });
    pelos.sob.forEach((g, i) => { g.position.y = 5 * espanto + (i === 1 ? 2.5 * janela(21.4, 21.7, 23.6, 24.2, t) : 0); });
    // mão: descansando na mesa ou segurando o copo
    { const pega = smooth(19.5, 20.35, t) * (1 - smooth(44.6, 45.6, t));
      MAO_DESC.decompose(pA, qA, sA); copo.matrixWorld.decompose(pB, qB2, sB);
      const sobe = V(0, 70 * Math.sin(pega * Math.PI), 0);
      mao.matrixAutoUpdate = false; mao.matrix.compose(pA.clone().lerp(pB, pega).add(sobe), qA.clone().slerp(qB2, pega), V(1, 1, 1)); mao.matrixWorldNeedsUpdate = true; mao.updateMatrixWorld(true);
      const Fm = V(8, 25, 228).applyMatrix4(mao.matrix), S = V(HM.x + 170, HM.y - 215, HM.z + 140);
      const E = S.clone().lerp(Fm, 0.5).add(V(95, -110, 30));
      ligaBraco(braco1, S, E, 46); ligaBraco(braco2, E, Fm, 33); cotovelo.position.copy(E); cotovelo.scale.setScalar(36); ombro.position.copy(S); ombro.scale.setScalar(52); }
    // ---------- luz ----------
    const c = cm.corpo;
    const naBoca = c.onde === "boca" || (c.onde === "engolido" && t > 38.6) ? 1 : 0;
    luzBoca.position.copy(cabMundo(V(0, 2, 12), hp)); luzBoca.intensity = 140 * naBoca;
    renderer.toneMappingExposure = 1.0 + 0.25 * naBoca;
    solEm(camera.position.clone().addScaledVector(cm.dir, 60), 280);
    // ---------- eu ----------
    pernasEu(t, cm);
    // ---------- foco, pós ----------
    uDof.uFoco.value = foco(t);
    uDof.uK.value = 0.007;
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.015); }
    final.uniforms.uT.value = t;
    const lc = camera.position.clone().applyMatrix4(uInvCopo.value), dentro = Math.hypot(lc.x, lc.z) < R_INT && lc.y > FUNDO && lc.y < ALT;
    const sub = dentro && camera.position.y < L ? 1 : 0;
    final.uniforms.uMolhado.value = 0;
    final.uniforms.uLaranja.value = 0.42 * sub;
    final.uniforms.uBranco.value = 0;
    final.uniforms.uDesmaio.value = 0.6 * smooth(58.4, 59.6, t);
    final.uniforms.uPreto.value = smooth(59.35, 59.8, t);
    // ---------- desenha ----------
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far;
    renderer.setRenderTarget(rtDof); renderer.render(cenaDof, camOrto); renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
