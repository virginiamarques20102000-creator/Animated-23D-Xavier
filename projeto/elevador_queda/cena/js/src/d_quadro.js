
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
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0.0008 }, uRes: { value: new THREE.Vector2(RW, RH) }, uMolhado: { value: 0 }, uAgua: { value: 0 }, uBranco: { value: 0 }, uPreto: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur, uRes; uniform float uT,uAb,uMolhado,uAgua,uBranco,uPreto; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec2 uv = vUv;
        // lente olho-de-peixe (barril) como na referência; a câmera renderiza mais aberta para compensar o zoom do centro
        { vec2 q = (uv - .5) * vec2(0.5625, 1.) * 2.; float r2 = dot(q, q); q *= (1. + 0.12*r2) / (1. + 0.12*1.3164); uv = q / vec2(0.5625, 1.) * .5 + .5; }
        // lente molhada: gotas grandes escorrendo
        if(uMolhado>0.){ for(int i=0;i<9;i++){ float fi=float(i); vec2 c=vec2(fract(sin(fi*12.7)*437.5), fract(sin(fi*7.3)*91.1)*1.2 - uT*0.05*(1.+fract(fi*0.37))); c.y=fract(c.y);
            vec2 q=(uv-c)*vec2(1.,1.78); float r=length(q); float rr=0.03+0.03*fract(fi*0.61); float g=smoothstep(rr, rr*0.4, r);
            uv += q*(-1.6)*g*uMolhado; } }
        if(uAgua>0.){ uv += vec2(sin(uv.y*22.+uT*3.), cos(uv.x*18.+uT*2.6))*0.004*uAgua; }
        vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=uv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        { vec2 px = 1./uRes; vec3 m = texture2D(tDiffuse, uv).rgb;   // nitidez (unsharp) para o quadro não parecer embaçado
          vec3 v = (texture2D(tDiffuse, uv+vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv-vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv+vec2(0.,px.y)).rgb + texture2D(tDiffuse, uv-vec2(0.,px.y)).rgb)*0.25;
          c += (m - v) * 0.85; c = max(c, 0.); }
        c = mix(c, c*vec3(0.45,0.95,1.0)+vec3(0.0,0.06,0.07), uAgua);
        // gradação da referência: quente, um pouco dessaturada, contraste baixo, pretos levantados (marrom), vinheta, grão
        float l = dot(c, vec3(0.299,0.587,0.114)); c = mix(vec3(l), c, 0.9);
        c = c*vec3(1.05, 0.985, 0.88) + vec3(0.035, 0.022, 0.012)*(1.-l);
        c = mix(c, smoothstep(0.0, 1.0, c), 0.12);
        vec2 q=vUv-.5; q.x*=0.6; c*=mix(1., smoothstep(.82,.2,length(q)), .38 + .3*uAgua);
        
        c = mix(c, vec3(0.97,1.,1.), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================

  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const chave = (L, t) => { let i = 0; while (i < L.length - 2 && L[i + 1][0] <= t) i++; const [t0, a] = L[i], [t1, b] = L[i + 1]; const u = clamp((t - t0) / (t1 - t0)); return lerp(a, b, u * u * (3 - 2 * u)); };
  const viraPara = (de, para) => Math.atan2(para.x - de.x, para.z - de.z);   // rotation.y para o boneco (que olha +z) encarar um ponto
  const andaEntre = (pts, t) => { let i = 0; while (i < pts.length - 2 && pts[i + 1][0] <= t) i++; const [t0, x0, z0] = pts[i], [t1, x1, z1] = pts[i + 1]; const k = clamp((t - t0) / (t1 - t0)); return { x: lerp(x0, x1, k), z: lerp(z0, z1, k), anda: t > t0 && t < t1 && (x0 !== x1 || z0 !== z1), dir: Math.atan2(x1 - x0, z1 - z0) }; };

  // ---------- poses de todo mundo ----------
  const SEM = { cida: 1.3, vend: 2.9, juve: 4.1, mrb: 5.7, bomb: 7.3 };
  const LEVANTA = { cida: 43.6, vend: 47.0, juve: 41.3, mrb: 45.5 };
  function posePessoas(t, camPos) {
    const fala = falaAtual(t), alvoFala = fala && fala !== "EU" ? cabeca(ELENCO[fala]) : camPos;
    for (const [nome, P] of Object.entries({ cida, vend, juve, mrb, bomb })) {
      const sem = SEM[nome], L = LUGAR[nome], quem = Object.keys(ELENCO).find((k) => ELENCO[k] === P);
      const boca = bocaDe(quem, t), falandoAgora = boca > 0.02 || (fala === quem);
      let p = ociosa(t, sem);
      // tranco: cambaleia
      const tr = tranco(t); if (tr > 0.01) p = somaPose(p, { torso: [0.2 * tr * Math.sin(t * 17 + sem), 0, 0.25 * tr * Math.sin(t * 13 + sem)], alt: -0.05 * tr, joeD: 0.3 * tr, joeE: 0.3 * tr, quadD: [-0.15 * tr, 0, 0], quadE: [-0.15 * tr, 0, 0] });
      // susto geral depois do primeiro tranco
      const medo = janela(7.5, 7.8, 13, 15, t) + janela(30.2, 30.4, 33.7, 34, t);
      // falas e gestos
      if (falandoAgora && quem !== "EU") p = misturaPose(p, falando(t, sem, nome === "vend" ? 1 : 1), smooth(0, 0.25, boca + 0.2));
      if (nome === "mrb") {
        p = misturaPose(p, flexiona(t), janela(0.2, 0.7, 3.9, 4.6, t) + janela(47.6, 48.2, 50.8, 51.4, t));
        const pula = janela(20.6, 20.9, 23.0, 23.4, t); if (pula > 0) { const ph = Math.max(0, Math.sin(t * 9)); p = misturaPose(p, { alt: -0.18 + 0.32 * ph, quadD: [-0.9 * (1 - ph), 0, 0.15], quadE: [-0.9 * (1 - ph), 0, -0.15], joeD: 1.4 * (1 - ph), joeE: 1.4 * (1 - ph), ombD: [-2.8 * ph, 0, 0.3], ombE: [-2.8 * ph, 0, -0.3], cotD: -0.2, cotE: -0.2, torso: [0.3 * (1 - ph), 0, 0] }, pula); }
      }
      if (nome === "juve") {
        const aponta = janela(15.4, 15.8, 17.6, 18.0, t) + janela(52.6, 53.0, 54.4, 54.8, t);
        if (aponta > 0) p = misturaPose(p, { ombD: [-2.85, 0.1, 0.15], cotD: -0.15, cab: [-0.45, 0, 0] }, aponta);
        const pare = janela(42.0, 42.3, 44.0, 44.4, t); if (pare > 0) p = misturaPose(p, { ombD: [-1.5, 0, 0.5], ombE: [-1.5, 0, -0.5], cotD: -1.4, cotE: -1.4, cab: [0, 0.3 * Math.sin(t * 9), 0] }, pare);
        const faceMao = janela(55.3, 55.6, 56.5, 56.9, t); if (faceMao > 0) p = misturaPose(p, { ombD: [-2.2, 0.4, 0.6], cotD: -2.4, cab: [0.35, 0, 0] }, faceMao);
        const nao = janela(23.4, 23.7, 26.5, 27, t); if (nao > 0) p = misturaPose(p, { ombD: [-1.4, 0, 0.3], cotD: -1.9 + 0.25 * Math.sin(t * 14), cab: [0, 0.35 * Math.sin(t * 7), 0] }, nao);
      }
      if (nome === "vend") { const grita = janela(27.9, 28.1, 31.0, 31.4, t) + janela(63.0, 63.4, 66, 67, t); if (grita > 0) p = misturaPose(p, { ombD: [-2.7 + 0.25 * Math.sin(t * 6), 0, 0.2], cotD: -0.3, cab: [-0.2, 0, 0.08 * Math.sin(t * 5)] }, grita); }
      if (nome === "cida") { const aperta = janela(43.9, 44.3, 45.1, 45.5, t); if (aperta > 0) { p = misturaPose(p, { ombD: [-1.45, -0.6, 0.15], cotD: -0.15, torso: [0.15, -0.5, 0], cab: [0.1, -0.4, 0] }, aperta); } }
      if (medo > 0 && !falandoAgora) p = misturaPose(p, panico(t, sem), clamp(medo) * 0.8);
      // queda livre: todo mundo flutua; freio: todo mundo no chão
      const q = naQueda(t); if (q > 0) p = misturaPose(p, flutua(t, sem), q);
      if (nome !== "bomb") { const c = noChao(t, LEVANTA[nome]); if (c > 0) { let s = sentado(t, sem); if (falandoAgora) s = somaPose(s, { ombD: [-1.8, 0, -0.2], cotD: -0.9 + 0.3 * Math.sin(t * 7), cab: [-0.1, 0, 0.05 * Math.sin(t * 5)] }); p = misturaPose(p, s, c); } }
      // expressão
      p.boca = boca; p.pisca = pisca(t, sem);
      p.espanto = Math.max(p.espanto || 0, 0.9 * medo, q, nome === "mrb" && t > 47.6 && t < 51 ? 0.8 : 0, quem === "JUVENAL" ? 0 : 0.5 * tr);
      if (quem === "JUVENAL") p.espanto = Math.min(p.espanto, 0.35);
      p.riso = (nome === "vend" && t > 27.9 && t < 31.4 ? 0.7 : 0) + (nome === "juve" && t > 34.3 && t < 39.6 ? 0.8 : 0) + (nome === "mrb" && t < 4.5 ? 0.7 : 0) + (nome === "cida" && t > 61 ? 0.6 : 0) + (nome === "bomb" ? 0.15 : 0);
      if (nome === "bomb") { p = somaPose(p, { ombD: [-0.3, 0, 0.2], cotD: -0.6 }); }
      P.pose(p);
      // posição e rotação: de frente para a porta; vira para quem fala (ou para a câmera quando é ele que fala)
      const r = P.raiz; r.position.set(L.x + 0.01 * Math.sin(t * 0.7 + sem), L.y, L.z);
      { const abre = smooth(T_PORTA - 0.3, T_PORTA + 0.8, t); if (nome === "juve") r.position.add(V(0.2, 0, 0.22).multiplyScalar(abre)); if (nome === "mrb") r.position.add(V(-0.12, 0, 0.18).multiplyScalar(abre)); }
      if (nome === "bomb") { r.visible = t > T_PORTA - 0.2; r.position.z = lerp(L.z - 0.6, L.z, smooth(T_PORTA, T_PORTA + 1.2, t)); r.rotation.y = viraPara(r.position, camPos); }
      else {
        const alvo = falandoAgora ? camPos : alvoFala; const ry = viraPara(r.position, alvo);
        const peso = falandoAgora ? 0.95 : fala ? 0.6 : 0.15; let base = Math.PI; if (t > T_PORTA + 0.5) base = viraPara(r.position, cabeca(bomb));
        let d = ry - base; d = Math.atan2(Math.sin(d), Math.cos(d)); r.rotation.y = base + d * peso;
      }
      P.olhar(falandoAgora ? camPos : alvoFala, 1);
    }
    // suor do maromba
    suor.forEach((g, i) => { const k = ((t * 0.5 + i * 0.27) % 1); g.visible = t > 44; g.position.set((i % 2 ? 1 : -1) * (0.04 + 0.02 * i), 0.22 - 0.12 * k, 0.07); });
    // objetos voam na queda livre
    const q = naQueda(t); picole.rotation.z = 2.5 * q * Math.sin(t * 4); balde.rotation.z = 1.2 * q * Math.sin(t * 3); caixaFer.position.y = 0.12 * q;
  }

  function quadro(t) {
    uTempo.value = t;
    { const c0 = poseCamera(t); aplicaCamera(c0, camera); posePessoas(t, camera.position); }
    const cm = poseCamera(t); aplicaCamera(cm, camera); aplicaCamera(poseCamera(Math.max(0, t - 1 / 120)), camAnt);
    posePessoas(t, camera.position);
    // painel
    desenhaVisor(andarDe(t), t > 1.6 && t < T_FREIO);
    const sinoOn = t > 44.4 && t < 46.5 && Math.floor(t * 6) % 2 === 0; sino.material.emissiveIntensity = sinoOn ? 2.5 : 0;
    // porta: abre no fim (o bombeiro força com o pé de cabra); fresta de faíscas no freio
    const ab = smooth(T_PORTA, T_PORTA + 0.9, t); folhas.forEach((f, i) => { f.position.x = (i ? 1 : -1) * (PORTA_W / 4 + ab * (PORTA_W / 2 - 0.04)); });
    saguao.visible = ab > 0; fora.visible = !saguao.visible;
    // luzes: pisca no tranco, apaga na queda, emergência vermelha depois do freio, dia do saguão no fim
    const pisc = (a, b) => (t > a && t < b) ? (n1(t * 31) > 0.1 ? 1 : 0.15) : 1;
    let li = pisc(7.45, 8.9) * pisc(29.9, T_FREIO + 0.6);
    if (t > T_FREIO + 0.6) li = 0.06 + 0.05 * (n1(t * 9) > 0.6);
    if (t > T_PORTA) li = lerp(li, 0.5, smooth(T_PORTA, T_PORTA + 1, t));
    luzTeto.intensity = 26 * li; luzPreenche.intensity = 2.2 * Math.max(li, 0.2); matLuz.emissiveIntensity = 2.2 * li;
    luzEmerg.intensity = t > T_FREIO + 0.5 ? (2.6 + 0.8 * Math.sin(t * 2.2)) * (1 - 0.6 * smooth(T_PORTA, T_PORTA + 1, t)) : 0;
    hemi.intensity = lerp(0.55 * Math.max(li, 0.35), 0.9, smooth(T_PORTA, T_PORTA + 1, t));
    luzSaguao.intensity = 3.2 * ab;
    // faíscas do freio
    const fs = janela(T_FREIO - 0.05, T_FREIO, T_FREIO + 0.9, T_FREIO + 1.6, t); faiscas.visible = fs > 0; luzFaisca.intensity = fs * (3 + 3 * n1(t * 40));
    if (fs > 0) { const mt = new THREE.Matrix4(), qq = new THREE.Quaternion(); camera.getWorldQuaternion(qq);
      dadosF.forEach((d, i) => { const k = ((t - T_FREIO) * 2.2 + d.f) % 1; const pp = V(d.x * 0.9, 0.05 + k * d.v * 0.25 - k * k * 0.6, -CD / 2 + 0.02 + k * 0.55 * (0.6 + d.a * 0.3)); const s = fs * (1 - k); mt.compose(pp, qq, V(s, s * (1.5 + d.v * 0.3), s)); faiscas.setMatrixAt(i, mt); });
      faiscas.instanceMatrix.needsUpdate = true; }
    renderer.toneMappingExposure = 1.1;
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.0022); }
    final.uniforms.uT.value = t;
    final.uniforms.uBranco.value = 0.5 * janela(T_FREIO - 0.02, T_FREIO + 0.02, T_FREIO + 0.08, T_FREIO + 0.25, t);
    final.uniforms.uPreto.value = smooth(DUR - 0.45, DUR - 0.05, t);
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far; renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
