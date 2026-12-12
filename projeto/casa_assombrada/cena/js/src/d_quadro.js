
  // ======================= PÓS: profundidade de campo, bloom, tone mapping, lente =======================
  const RW = Math.round(W * PR), RH = Math.round(H * PR);
  const rtCena = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, samples: 2 });
  rtCena.depthTexture = new THREE.DepthTexture(RW, RH); rtCena.depthTexture.type = THREE.FloatType;
  const rtDof = new THREE.WebGLRenderTarget(Math.round(RW / 2), Math.round(RH / 2), { type: THREE.HalfFloatType });
  const COC_GLSL = `uniform sampler2D tProf; uniform float uNear, uFar, uFoco, uK, uKPerto, uCocMax;
    float distDe(vec2 uv){ float d = texture2D(tProf, uv).x; return (uNear*uFar)/(uFar - d*(uFar-uNear)); }
    float cocDe(float z){ float c = 1. - uFoco/z; c = c>0. ? c*uK : -c*uK*uKPerto; return min(c, uCocMax); }`;
  const uDof = { tCor: { value: rtCena.texture }, tProf: { value: rtCena.depthTexture }, uNear: { value: 0.05 }, uFar: { value: 6000 }, uFoco: { value: 10 }, uK: { value: 0.0 }, uKPerto: { value: 0.25 }, uCocMax: { value: 0.0035 }, uAsp: { value: W / H }, uRes: { value: new THREE.Vector2(RW / 2, RH / 2) } };
  const quadDof = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: uDof, depthTest: false, depthWrite: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: `uniform sampler2D tCor; uniform float uAsp; uniform vec2 uRes; ${COC_GLSL} varying vec2 vUv;
      void main(){ float zc = distDe(vUv); float cc = cocDe(zc);
        vec3 s = texture2D(tCor, vUv).rgb; float w = 1.; float px = 1./uRes.x;
        for(int i=1;i<40;i++){ float fi=float(i); float r = sqrt(fi/39.)*uCocMax; float a = fi*2.39996;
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
      float invZ(vec2 uv){ return 1./distDe(uv); }
      void main(){ vec3 a = texture2D(tCor, vUv).rgb; vec4 b = texture2D(tDof, vUv); float c = max(cocDe(distDe(vUv)), b.a);
        float k = smoothstep(0.7/uRes.x, 2.6/uRes.x, c); vec3 col = mix(a, b.rgb, k);
        // contorno de tinta: laplaciano de 1/z (zero em qualquer plano; acende em silhuetas e quinas)
        float d0 = texture2D(tProf, vUv).x;
        if (d0 < 0.99999) {
          vec2 px = vec2(uRes.x/380.) / uRes; float z0 = invZ(vUv); float e = 0.;
          for (int i = 0; i < 4; i++) { vec2 o = (i==0? vec2(1.,0.) : i==1? vec2(0.,1.) : i==2? vec2(0.7,0.7) : vec2(0.7,-0.7)) * px;
            float zp = invZ(vUv + o), zm = invZ(vUv - o);
            float sil = max(abs(zp - z0), abs(zm - z0)) / z0;                  // degrau (silhueta)
            float qui = abs(zp + zm - 2.*z0) / z0;                              // dobra (quina)
            e = max(e, max(smoothstep(0.035, 0.09, sil), smoothstep(0.006, 0.018, qui))); }
          float dist = 1./z0; e *= 1. - smoothstep(220., 900., dist);            // longe, o traço some na névoa
          e *= 1. - k*0.3;
          col = mix(col, col*0.12 + vec3(0.06, 0.038, 0.026), e);
        }
        gl_FragColor = vec4(col, 1.); }` }));
  composer.addPass(combina);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.03, 0.3, 0.97); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0.0008 }, uRes: { value: new THREE.Vector2(RW, RH) }, uBranco: { value: 0 }, uPreto: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur, uRes; uniform float uT,uAb,uBranco,uPreto; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec2 uv = vUv;
        // lente olho-de-peixe (barril) como na referência; a câmera renderiza mais aberta para compensar o zoom do centro
        { vec2 q = (uv - .5) * vec2(0.5625, 1.) * 2.; float r2 = dot(q, q); q *= (1. + 0.12*r2) / (1. + 0.12*1.3164); uv = q / vec2(0.5625, 1.) * .5 + .5; }
        vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=uv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        { vec2 px = 1./uRes; vec3 m = texture2D(tDiffuse, uv).rgb;   // nitidez (unsharp) para o quadro não parecer embaçado
          vec3 v = (texture2D(tDiffuse, uv+vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv-vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv+vec2(0.,px.y)).rgb + texture2D(tDiffuse, uv-vec2(0.,px.y)).rgb)*0.25;
          c += (m - v) * 0.85; c = max(c, 0.); }
        // gradação de terror: fria, dessaturada, pretos azulados, vinheta forte; o susto dá um tranco de aberração cromática
        float l = dot(c, vec3(0.299,0.587,0.114)); c = mix(vec3(l), c, 0.72);
        c = c*vec3(0.9, 0.98, 1.08) + vec3(0.006, 0.012, 0.024)*(1.-l);
        c = mix(c, smoothstep(0.0, 1.0, c), 0.18);
        vec2 q=vUv-.5; q.x*=0.62; c*=mix(1., smoothstep(.78,.12,length(q)), .62);
        c = mix(c, vec3(0.97,1.,1.), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================
  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const viraPara = (de, para) => Math.atan2(para.x - de.x, para.z - de.z);   // rotation.y para o boneco (que olha +z) encarar um ponto
  const angMix = (a, b, k) => { let d = b - a; d = Math.atan2(Math.sin(d), Math.cos(d)); return a + d * k; };
  const SEM = { cida: 1.3, vend: 2.9, juve: 4.1, mrb: 5.7 };
  // roteiro de movimentos (captura CMU) de cada fantasma
  const MOV = {
    cida: [[16.0, 24.8, "fantasma", 16.0, 29.0], [24.8, 30.4, "risada", 9.0, 13.0], [30.4, 35.8, "parado", 0.5, 9.5], [35.8, 37.4, "risada", 2.0, 5.0], [37.4, 39.6, "aponta", 1.1, 3.0], [39.6, 44, "parado", 0.5, 9.5], [88.6, 95, "tchau", 0.1, 2.3]],
    juve: [[44.3, 50.1, "bronca", 3.2, 5.8], [50.1, 53.9, "bronca", 0.3, 3.0], [53.9, 56.4, "risada", 0.6, 3.6], [56.4, 59.4, "aponta", 1.1, 3.0], [59.4, 62, "parado", 0.5, 9.5]],
    mrb: [[62.8, 69.0, "exercicio", 8.6, 13.3], [69.0, 71.8, "dar_ombros", 0.1, 2.3], [71.8, 73.6, "aponta", 1.1, 3.0]],
    vend: [[77.3, 79.4, "fantasma", 17.0, 19.6], [79.4, 82.3, "risada", 9.0, 13.0], [82.3, 85.0, "dar_ombros", 0.1, 2.3], [85.0, 88, "tchau", 0.1, 2.3]],
  };
  function posePessoas(t, camPos, camDir) {
    const fala = falaAtual(t);
    // ---- Dona Cida ----
    { const P = cida, sem = SEM.cida; let base, a = 0, alvoRot = camPos, flut = 0.22;
      let grito = 0, cabBaixa = 0;
      if (t < 10) { base = V(-1.6, 3.42 - 0.2, -0.75); a = 0.75 * janela(1.75, 2.75, 3.15, 3.5, t);
        if (t > 8.17 && t < 8.28) { base = V(0.12, -0.12, -0.15); a = 1; flut = 0.05; grito = 1; } }
      else if (t < 20.5) { base = V(-1.85, 0, -5.3); a = 0.45 * janela(17.3, 18.8, 19.0, 19.35, t); cabBaixa = 0.5; flut = 0.05; }
      else if (t < 60) { base = V(0.15, 0, lerp(-2.45, -2.95, smooth(24, 28, t))); a = smooth(20.48, 20.56, t) * (1 - smooth(41.2, 42.2, t)); if (t < 21) a *= 0.55 + 0.45 * (n1(t * 40) > -0.2 ? 1 : 0); }
      else if (t < T_FIM) { base = V(7.45, 3.42 - 0.38, -5.0); a = smooth(88.4, 90.2, t); }
      else { base = camPos.clone().addScaledVector(camDir, 0.6 - 0.25 * smooth(T_FIM, T_FIM + 0.3, t)).add(V(0, -1.6, 0)); a = 1; flut = 0; grito = 1; }
      P.alfa(a, t > T_FIM ? base.y - 1 : base.y + 0.15);
      if (a > 0) { let p = flutuando(t, sem); const boca = bocaDe("CIDA", t);
        p.boca = boca; p.pisca = pisca(t, sem); p.riso = 0.5 * janela(27.5, 28.2, 29.6, 30.4, t) + 0.6 * janela(32, 32.6, 34.6, 35.4, t) + 0.6 * smooth(89, 90, t); p.espanto = 0.35 * janela(20.5, 20.7, 22, 23, t) + grito; p.grito = grito + 0.7 * janela(20.5, 20.58, 20.9, 21.3, t);
        P.pose(p); tocaRoteiro(P, MOV.cida, t); P.encara(camPos, grito ? 1 : 0.6); if (cabBaixa) P.pesc.rotateX(cabBaixa); P.acompanhaFala(t, sem); P.tique(t, sem, grito ? 0.3 : 1);
        const r = P.raiz; r.position.copy(base); r.position.y += flut + 0.04 * Math.sin(t * 1.2 + sem); r.position.x += 0.05 * Math.sin(t * 0.4);
        r.rotation.y = viraPara(r.position, alvoRot); P.olhar(camPos, t, sem); } }
    // ---- Juvenal (cozinha, atrás da mesa) ----
    { const P = juve, sem = SEM.juve, base = V(0.7, 0, -12.25); const a = (0.5 * smooth(43.3, 44.38, t) + 0.5 * smooth(44.38, 44.46, t)) * (1 - smooth(60.8, 61.6, t));
      P.alfa(a, 0.15);
      if (a > 0) { let p = flutuando(t, sem); p.boca = bocaDe("JUVENAL", t); p.pisca = pisca(t, sem); p.bravo = 0.95 * janela(44.4, 44.8, 49.6, 50.4, t) + 0.55 * janela(50.1, 50.6, 53.4, 54, t); p.riso = 0.4 * janela(54, 54.6, 56, 56.6, t); p.grito = janela(44.4, 44.46, 44.7, 45.0, t); p.espanto = p.grito;
        P.pose(p); tocaRoteiro(P, MOV.juve, t); P.encara(janela(56.3, 56.8, 59.2, 59.8, t) > 0.5 ? V(3.1, 1, -8.9) : camPos, 0.55); if (t < 44.42) P.pesc.rotateX(0.8); P.acompanhaFala(t, sem); P.tique(t, sem);
        const r = P.raiz; r.position.copy(base); r.position.y += 0.2 + 0.04 * Math.sin(t * 1.1 + sem); r.position.z += 2.6 * janela(44.4, 44.56, 45.2, 46.9, t);   // avança através da mesa
        r.rotation.y = angMix(viraPara(r.position, camPos), viraPara(r.position, V(3.1, 0, -8.9)), janela(56.3, 56.8, 59.2, 59.8, t)); P.olhar(janela(56.3, 56.8, 59.2, 59.8, t) > 0.5 ? V(3.1, 1, -8.9) : camPos, t, sem); } }
    // ---- Maromba (porão) ----
    { const P = mrb, sem = SEM.mrb; const flash = t > 63.02 && t < 63.12; const a = flash ? 1 : smooth(63.2, 64.6, t) * (1 - smooth(76.6, 77.2, t));
      P.alfa(a, CHAO_PORAO + 0.12);
      if (a > 0) { let p = flutuando(t, sem); p.boca = bocaDe("MAROMBA", t); p.pisca = pisca(t, sem); p.riso = 0.7 * janela(63, 63.5, 68.6, 69.2, t) + 0.5 * janela(71.6, 72.2, 74, 74.6, t); p.espanto = 0.3 * janela(69, 69.3, 71, 71.6, t) + (flash ? 1 : 0); if (flash) p.grito = 1;
        const lev = smooth(74.6, 75.4, t); if (lev > 0) p = misturaPose(p, levantando(t), lev);
        P.pose(p); tocaRoteiro(P, MOV.mrb, t); P.encara(camPos, flash ? 1 : 0.5 * (1 - lev)); P.acompanhaFala(t, sem); P.tique(t, sem, 1 - lev);
        const r = P.raiz; const anda = smooth(73.8, 75.2, t); r.position.set(lerp(5.5, 7.05, anda), CHAO_PORAO + 0.06 + 0.02 * Math.sin(t * 1.4), lerp(-11.5, -11.15, anda)); if (flash) r.position.set(6.25, CHAO_PORAO + 0.02, -10.0);
        r.rotation.y = angMix(viraPara(r.position, camPos), Math.PI / 2, lev); P.olhar(camPos, t, sem);
        suor.forEach((g, i) => { const k = ((t * 0.5 + i * 0.27) % 1); g.position.set((i % 2 ? 1 : -1) * (0.04 + 0.02 * i), 0.22 - 0.12 * k, 0.07); }); } }
    // ---- Vendedor (surge do lado de fora da janela do porão) ----
    { const P = vend, sem = SEM.vend; const a = smooth(77.33, 77.38, t) * (1 - smooth(86.6, 87.6, t));
      P.alfa(a, CHAO_FORA + 0.15);
      if (a > 0) { let p = flutuando(t, sem); p.boca = bocaDe("VENDEDOR", t); p.pisca = pisca(t, sem); p.espanto = janela(77.3, 77.4, 78.6, 79.2, t); p.grito = p.espanto; p.riso = 0.8 * janela(79.2, 79.8, 82, 82.6, t) + 0.4 * smooth(85, 86, t);
        P.pose(p); tocaRoteiro(P, MOV.vend, t); P.encara(camPos, 0.75); P.acompanhaFala(t, sem); P.tique(t, sem, 1 - p.espanto);
        const r = P.raiz; const bote = janela(77.3, 77.45, 78.4, 79.4, t); r.position.set(9.85 - 0.62 * bote, CHAO_FORA + 0.08 + 0.03 * Math.sin(t * 1.3), -11.05);
        r.rotation.y = viraPara(r.position, camPos); P.olhar(camPos, t, sem); } }
    for (const P of [cida, juve, mrb, vend]) P.u.uPulso.value = 0.8 * susto(t);
  }

  const panelaPos = V(-2.43, 0.885, -9.42);
  function quadro(t) {
    uTempo.value = t;
    { const c0 = poseCamera(t); aplicaCamera(c0, camera); posePessoas(t, camera.position, c0.dir); }
    const cm = poseCamera(t); aplicaCamera(cm, camera); aplicaCamera(poseCamera(Math.max(0, t - 1 / 120)), camAnt);
    posePessoas(t, camera.position, cm.dir);
    // ---- lanterna (na mão direita, um pouco atrasada em relação ao olhar) ----
    { const cl = poseCamera(Math.max(0, t - 0.08)); const dir = cl.dir.clone().lerp(cm.dir, 0.4).normalize();
      const dirX = new THREE.Vector3().crossVectors(dir, V(0, 1, 0)).normalize();
      const pos = camera.position.clone().addScaledVector(dirX, 0.2).add(V(0, -0.16, 0)).addScaledVector(dir, 0.1);
      const k = lanternaK(t) * (0.92 + 0.08 * n1(t * 2.3)) * (1 - 0.6 * janela(9.3, 9.7, 11.8, 12.4, t) - 0.65 * janela(74.9, 75.4, 77.1, 77.3, t));
      hemi.intensity = (t < 7.2 || t > 77.3) ? 0.55 : 0.3;
      lanterna.position.copy(pos); lanterna.target.position.copy(pos).addScaledVector(dir.clone().add(V(0, -0.04, 0)), 5); lanterna.target.updateMatrixWorld(); lanterna.intensity = 55 * k;
      luzRebote.position.copy(pos).addScaledVector(dir, 1.3); luzRebote.intensity = 0.7 * k;
      const u = poeira.material.uniforms; u.uCam.value.copy(camera.position); u.uLuz.value.copy(pos); u.uDir.value.copy(dir); u.uK.value = k; }
    // ---- porta da frente: range e abre sozinha; bate com força ----
    { let ang = 1.45 * inOutExpo(clamp((t - T_ABRE) / 1.3)) - 0.06 * Math.sin(clamp((t - T_ABRE) / 1.3) * 18) * janela(T_ABRE, T_ABRE + 0.2, T_ABRE + 1, T_ABRE + 1.3, t);
      if (t > T_BATE) { const k = (t - T_BATE) / 0.13; ang = k < 1 ? 1.45 * (1 - k * k) : 0.05 * Math.exp(-(t - T_BATE - 0.13) * 9) * Math.abs(Math.sin((t - T_BATE) * 40)); }
      portaFrente.rotation.y = ang; }
    // ---- objetos que se mexem sozinhos ----
    lustre.rotation.z = 0.035 * Math.sin(t * 1.7) + (t > T_BATE ? 0.14 * Math.exp(-(t - T_BATE) * 0.5) * Math.sin((t - T_BATE) * 2.4) : 0); lustre.rotation.x = 0.02 * Math.sin(t * 1.3 + 1);
    pendulo.rotation.z = t > 16.1 ? 0.22 * Math.sin((t - 16.1) * 3.6) * smooth(16.1, 17.5, t) : 0;
    molduras[1].rotation.z = 0.12 + (t > T_BATE ? 0.22 * smooth(T_BATE, T_BATE + 0.2, t) + 0.05 * Math.exp(-(t - T_BATE) * 3) * Math.sin((t - T_BATE) * 25) : 0);
    balanco.rotation.x = 0.28 * Math.sin(t * 1.35) + 0.05 * Math.sin(t * 2.9);
    { const p = cortina.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = cortinaBase[i * 3], y = cortinaBase[i * 3 + 1], h = (0.65 - y) / 1.3; p.setZ(i, h * (0.08 + 0.06 * Math.sin(t * 1.7 + x * 5 + y * 3) + 0.05 * ruido(t + x, 0.8))); } p.needsUpdate = true; cortina.geometry.computeVertexNormals(); }
    // celular tocando lá em cima da escada
    { const on = t > 12.1 && t < 15.2; telaCel.material.color.set(on ? "#a8dcff" : "#05080c"); luzCel.intensity = on ? 1.6 + 0.4 * Math.sin(t * 9) : 0; celular.position.x = -2.45 + (on && Math.floor(t * 4) % 2 === 0 ? 0.003 * Math.sin(t * 160) : 0); }
    // panela cai do fogão e a tampa roda no chão
    { const k = clamp((t - T_PANELA) / 0.38); const pr = panelaPos.clone();
      if (t > T_PANELA) { const kq = Math.min(1, k); pr.x += 0.5 * kq; pr.z += 0.2 * kq; pr.y = lerp(0.885, 0.11, kq * kq); if (k >= 1) { const b = t - T_PANELA - 0.38; pr.y = 0.11 + 0.1 * Math.abs(Math.sin(b * 11)) * Math.exp(-b * 6); pr.x += 0.12 * (1 - Math.exp(-b * 4)); } }
      panela.position.copy(pr); panela.rotation.set(0, 0.3, t > T_PANELA ? 1.45 * smooth(T_PANELA, T_PANELA + 0.4, t) : 0);
      const tp = panelaPos.clone().add(V(0, 0.15, 0)); if (t > T_PANELA) { const kt = clamp((t - T_PANELA) / 0.3); tp.x += 0.85 * kt; tp.z += 0.35 * kt; tp.y = lerp(1.03, 0.008, kt * kt); }
      tampa.position.copy(tp); const bt = Math.max(0, t - T_PANELA - 0.3), wob = 0.5 * Math.exp(-bt * 1.6); tampa.rotation.set(t > T_PANELA + 0.3 ? wob * Math.sin(bt * (8 + bt * 14)) : (t > T_PANELA ? 1.2 * clamp((t - T_PANELA) / 0.3) : 0), bt * 3, t > T_PANELA + 0.3 ? wob * Math.cos(bt * (8 + bt * 14)) : 0); }
    portaPorao.rotation.y = -1.25 * smooth(T_PORAO, T_PORAO + 1.8, t) - 0.04 * Math.sin((t - T_PORAO) * 6) * janela(T_PORAO, T_PORAO + 0.3, T_PORAO + 1.4, T_PORAO + 1.8, t);
    // lâmpada pelada do porão acende falhando quando o maromba aparece
    { const on = t > 63.3 && t < 77 ? (n1(t * 17) > (t < 64.2 ? 0.2 : -0.75) ? 1 : 0.1) : 0; lampada.userData.bulbo.material.emissiveIntensity = 2.5 * on; luzBulbo.intensity = 4.5 * on; lampada.rotation.z = 0.12 * Math.sin(t * 1.9); lampada.rotation.x = 0.08 * Math.sin(t * 1.4); }
    renderer.toneMappingExposure = 1.15;
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.0022); }
    final.uniforms.uT.value = t; final.uniforms.uAb.value = 0.0008 + 0.004 * susto(t);
    final.uniforms.uBranco.value = 0;
    final.uniforms.uPreto.value = Math.max(1 - smooth(0.0, 0.5, t) * 0.75 - 0.25 * smooth(0.45, 0.6, t), t > T_FIM + 0.4 ? 1 : 0);
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far; renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
