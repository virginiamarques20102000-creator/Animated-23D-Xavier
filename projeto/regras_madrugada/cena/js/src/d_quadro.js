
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
        c = c*vec3(0.93, 1.02, 0.97) + vec3(0.004, 0.012, 0.012)*(1.-l);
        c = mix(c, smoothstep(0.0, 1.0, c), 0.18);
        vec2 q=vUv-.5; q.x*=0.62; c*=mix(1., smoothstep(.78,.12,length(q)), .62);
        c = mix(c, vec3(0.97,1.,1.), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================
  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const viraPara = (de, para) => Math.atan2(para.x - de.x, para.z - de.z);
  const SEM = { cam: 1.3, mol: 2.9, fre: 4.1, ze: 5.7, nov: 7.3 };
  const parado = (t, sem, k = 1) => ({ ombD: [0.03 * Math.sin(t * 0.7 + sem), 0, 0.1], ombE: [0.03 * Math.sin(t * 0.6 + sem), 0, -0.1], cotD: -0.12, cotE: -0.12, torso: [0.02 + 0.015 * Math.sin(t * 1.1 + sem) * k, 0, 0], cab: [0.04, 0, 0] });
  // luzes de dentro: ligadas, piscam na regra 3, apagam no fim (até o Zé ir embora)
  function luzDentro(t) {
    if (t >= T_PISCA && t < T_PISCA_FIM) { for (const [a, b] of PISCA) if (t >= a && t < b) return n1(t * 60) > -0.6 ? 1 : 0.3; return 0.0; }
    if (t >= T_ESCURO - 0.5 && t < T_ESCURO) return n1(t * 40) > 0.1 ? 1 : 0.15;
    if (t >= T_BOTE && t < T_ZE) return n1(t * 70) > -0.3 ? 0.9 : 0.05;   // as luzes estouram no bote
    if (t >= T_ESCURO && t < T_LUZ_VOLTA) return 0;
    if (t >= T_LUZ_VOLTA && t < T_LUZ_VOLTA + 0.35) return n1(t * 50) > -0.2 ? 1 : 0.2;
    return 1 - 0.06 * (n1(t * 9) > 0.85 ? 1 : 0);
  }
  const cenaPisca = (t) => { for (const [a, b, c] of PISCA) if (t >= a - 0.25 && t < b + 0.25) return c; return -1; };
  const relogioHora = (t) => { if (t < T_3H) return [2, 59]; if (t >= T_LUZ_VOLTA) return [5, 0]; if (t >= T_333) return [3, 33]; return [3, Math.floor(lerp(0, 32.99, (t - T_3H) / (T_333 - T_3H)))]; };
  const dd = (n) => String(n).padStart(2, "0");
  function cctvCam(t) { if (t >= 31.55) return 4; return [1, 2, 3][Math.floor(t / 2.6) % 3]; }
  const monitorLig = (t) => (t >= 38.85 && t < 50.85) || t >= 58.15 ? 0.04 : 1;
  const monitorGlitch = (t) => Math.max(janela(31.4, 31.5, 31.65, 31.8, t), janela(36.9, 37.0, 37.1, 37.25, t), janela(38.6, 38.7, 38.8, 38.9, t), janela(50.8, 50.9, 51.0, 51.15, t), janela(57.9, 58.0, 58.1, 58.15, t), 0.25 * janela(52.2, 52.3, 52.7, 52.8, t));
  // coloca e posa uma pessoa (a = visível 0..1)
  function poe(P, a, pos, rotY, chao = -99) { P.alfa(a, chao); if (a <= 0) return false; P.raiz.position.copy(pos); P.raiz.rotation.set(0, rotY, 0); return true; }
  function posePessoas(t, camPos, camDir) {
    const cp = V(camPos.x, 0, camPos.z);
    // ---- caminhoneiro ----
    { const P = cam, sem = SEM.cam; let a = 0, pos = V(0, 0, 0), ry = 0, p = parado(t, sem), olho = camPos, enc = 0.7, mov = null; const ps = cenaPisca(t);
      if (t < 3.0) { a = 1; pos = V(0.3, 0, 9.0); ry = viraPara(pos, cp); mov = "parado"; }
      else if (t >= T_BATE - 0.05 && t < T_PISCA) { a = 1; pos = V(0.85, 0, 3.95); ry = Math.PI - 0.05;
        const bate = t < 9.2 ? Math.abs(Math.sin((t - T_BATE) * Math.PI * 4.2)) : 0;
        p = { ...p, ombD: [-1.75 + 0.18 * bate, 0, 0.15], cotD: -0.55 - 0.25 * bate, ombE: [-0.1, 0, -0.12], cab: [0.08, 0, 0.32 * smooth(12.6, 13.4, t)] };
        p.riso = 1; p.boca = bocaDe("CAMINHONEIRO", t) + bocaDe("MAE", t) * 1.25; p.grito = 0.55 * janela(13.5, 13.7, 15.5, 15.9, t); }
      else if (ps >= 0 && ps <= 4) { a = 1; const L = [[0.85, 3.95], [0.7, 3.0], [-0.6, 2.85], [-1.9, 2.7], [-2.45, 2.55]][ps]; pos = V(L[0], 0, L[1]); ry = viraPara(pos, cp);
        p.riso = 1; p.espanto = ps >= 3 ? 1 : 0.3; p.grito = ps === 4 ? 1 : 0; if (ps === 4) p = { ...p, torso: [0.95, 0, 0], quadril: [0.15, 0, 0], ombD: [-1.3, 0, 0.3], ombE: [-1.3, 0, -0.3], cotD: -0.3, cotE: -0.3, cab: [-0.8, 0, 0.25] }; }
      else if (t >= T_ESCURO + 0.3 && t < T_ZE + 0.7) { a = t < T_ZE ? 1 : 1 - smooth(T_ZE, T_ZE + 0.7, t); const av = smooth(T_BOTE, T_BOTE + 0.4, t) - 0.9 * smooth(T_ZE, T_ZE + 0.6, t); pos = V(-3.0, 0, -0.25 + 1.1 * av); ry = viraPara(pos, cp); p.grito = smooth(T_BOTE, T_BOTE + 0.15, t); p.espanto = 1; mov = "fantasma"; }
      if (poe(P, a, pos, ry)) { P.pose(p); if (mov) tocaRoteiro(P, [[-10, 100, mov, mov === "fantasma" ? 17.0 : 0.5, mov === "fantasma" ? 19.6 : 9.5]], t); P.encara(olho, enc); P.acompanhaFala(t, sem); P.tique(t, sem, 0.8); P.olhar(olho, t, sem); } }
    // ---- mulher do banheiro ----
    { const P = mol, sem = SEM.mol; let a = 0, pos = V(0, 0, 0), ry = 0, p = parado(t, sem, 0.4), mov = null;
      if (t >= T_MULHER && t < 30.95) { a = 1 - smooth(30.3, 30.95, t); pos = V(-2.0 + 1.2 * smooth(29.6, 30.9, t), 0, 2.85); ry = viraPara(pos, cp) + 0.6 * smooth(29.6, 30.4, t);
        p.cab = [0.25 - 0.15 * smooth(28.2, 28.8, t), 0, 0.38 + 0.25 * smooth(28.2, 28.8, t)]; p.boca = bocaDe("MULHER", t) * 0.7;
        p.ombD = [-0.15, 0, 0.06]; p.ombE = [0.05, 0, -0.06]; }
      else if (t >= 32.6 && t < 35.97) { a = 1; pos = V(-2.5, 0, 0.3 + 0.35 * smooth(33.5, 35.9, t)); ry = 0; p.cab = [0.35, 0, 0.5]; p.torso = [0.25 * smooth(34, 35.9, t), 0, 0]; p.ombD = [-0.4 * smooth(34.5, 35.9, t), 0, 0.1]; p.cotD = -0.3; }
      else if (t >= T_ESCURO + 0.3 && t < T_ZE + 0.7) { a = t < T_ZE ? 1 : 1 - smooth(T_ZE, T_ZE + 0.7, t); const av = smooth(T_BOTE, T_BOTE + 0.4, t) - 0.9 * smooth(T_ZE, T_ZE + 0.6, t); pos = V(-2.4, 0, -0.4 + 0.75 * av); ry = viraPara(pos, cp); p.grito = smooth(T_BOTE, T_BOTE + 0.15, t); p.espanto = 1; p.cab = [0.1, 0, 0.3]; mov = "fantasma"; }
      if (poe(P, a, pos, ry)) { P.pose(p); if (mov) tocaRoteiro(P, [[-10, 100, mov, 17.0, 19.6]], t); if (t < 31) P.encara(camPos, 0.35); P.acompanhaFala(t, sem); P.tique(t, sem, 1.2); P.olhar(camPos, t, sem);
        mol.cabelo.rotation.x = 0.03 * Math.sin(t * 0.9) - 0.05 * p.torso[0]; } }
    // ---- frentista antigo (Anderson) ----
    { const P = fre, sem = SEM.fre; let a = 0, pos = V(0, 0, 0), ry = 0, p = parado(t, sem), mov = null;
      if (t >= T_SINO - 0.05 && t < T_ESCURO) { a = 1; pos = V(-2.45, 0, 2.62); ry = viraPara(pos, cp);
        const toca = janela(T_SINO - 0.05, T_SINO, T_SINO + 0.3, T_SINO + 0.6, t);
        p = { ...p, ombD: [-0.75 - 0.25 * toca, 0.25 * toca, 0.2], cotD: -0.55 + 0.1 * toca, ombE: [-0.7, 0, -0.15], cotE: -0.6, torso: [0.18, 0, 0], cab: [-0.1, 0, 0.1 * Math.sin(t * 0.4)] };
        p.boca = bocaDe("FRENTISTA", t); p.riso = 0.5 + 0.5 * smooth(45.2, 45.6, t); p.bravo = 0.3; }
      else if (t >= T_ESCURO + 0.3 && t < T_ZE + 0.7) { a = t < T_ZE ? 1 : 1 - smooth(T_ZE, T_ZE + 0.7, t); const av = smooth(T_BOTE, T_BOTE + 0.4, t) - 0.9 * smooth(T_ZE, T_ZE + 0.6, t); pos = V(-1.85, 0, -0.25 + 1.1 * av); ry = viraPara(pos, cp); p.grito = smooth(T_BOTE, T_BOTE + 0.15, t); p.espanto = 1; mov = "fantasma"; }
      if (poe(P, a, pos, ry)) { P.pose(p); if (mov) tocaRoteiro(P, [[-10, 100, mov, 17.0, 19.6]], t); P.encara(camPos, 0.75); P.acompanhaFala(t, sem); P.tique(t, sem, 0.7); P.olhar(camPos, t, sem); } }
    // ---- Zé Pilintra (protetor) ----
    { const P = ze, sem = SEM.ze; let a = 0, pos = V(0, 0, 0), ry = 0, p = parado(t, sem, 0.5), olho = camPos, enc = 0;
      const charuto = (k) => ({ ombD: [-1.2 * k, 0.3 * k, 0.15], cotD: -1.9 * k - 0.1 });
      if (t >= 6.3 && t < 7.98) { a = 1; pos = V(6.2, 0, 18.2); ry = viraPara(pos, cp); p = { ...p, ombE: [0.05, 0, -0.05], cotE: -0.2, ...charuto(0.2) }; enc = 0.6; }
      else if (cenaPisca(t) === 5) { a = 1; pos = V(-2.2, 0, 2.75); ry = 0.1; p = { ...p, ...charuto(0.15), cab: [0.0, -0.25, 0] }; olho = V(0.7, 1.6, 6); }
      else if (t >= T_ZE && t < T_LUZ_VOLTA) { a = 1; pos = V(-2.4, 0, 0.32); ry = Math.PI;
        const vira = janela(53.3, 53.7, 55.3, 55.6, t); p = { ...p, ...charuto(0.6 * (1 - vira) + 0.15), cab: [0, 0, 0], torso: [0, -0.5 * vira, 0], ombE: [-0.2, 0, -0.2] }; p.boca = bocaDe("ZE", t); p.riso = 0.35 * vira; enc = 0.95 * vira; }
      else if (t >= T_LUZ_VOLTA + 0.4) { a = 1; pos = V(camPos.x + 0.25, 0, camPos.z - 0.75); ry = 0.15;   // na câmera 4, atrás do novato
        const tira = janela(56.9, 57.2, 57.7, 58.0, t); p = { ...p, ombD: [-1.25, 0, 0.35], cotD: -0.45, ombE: [-2.3 * tira - 0.1, 0, -0.35 * tira], cotE: -1.7 * tira - 0.1, cab: [0.05 - 0.25 * tira, 0, 0] }; p.riso = 0.6; olho = camCCTV.position; enc = 0.7; }
      if (poe(P, a, pos, ry)) { P.pose(p); P.encara(olho, enc); P.acompanhaFala(t, sem); P.olhar(olho, t, sem, 0.8);
        P.u.uPulso.value = 0; } }
    // ---- o novato (só na câmera de segurança): acompanha a câmera; no monitor, levanta a cabeça e encara a câmera sozinho ----
    { const P = nov, sem = SEM.nov; const pos = V(camPos.x, 0, camPos.z - 0.04), yaw = Math.atan2(camDir.x, camDir.z);
      poe(P, 1, pos, yaw); const p = parado(t, sem, 0.3); const olhaCima = janela(37.1, 37.6, 38.6, 38.85, t);
      p.cab = [0.55 * clamp(-camDir.y * 1.5) - 0.2, 0, 0]; p.ombD = [-0.5, 0, 0.1]; p.cotD = -0.4; p.ombE = [-0.5, 0, -0.1]; p.cotE = -0.4; p.riso = olhaCima;
      P.pose(p); P.encara(camCCTV.position, olhaCima); P.olhar(camCCTV.position, t, sem, olhaCima); }
  }

  function quadro(t) {
    uTempo.value = t;
    { const c0 = poseCamera(t); aplicaCamera(c0, camera); posePessoas(t, camera.position, c0.dir); }
    const cm = poseCamera(t); aplicaCamera(cm, camera); aplicaCamera(poseCamera(Math.max(0, t - 1 / 120)), camAnt);
    posePessoas(t, camera.position, cm.dir);
    // ---- luzes ----
    const kd = luzDentro(t);
    luzesDentro.forEach((l) => { l.intensity = l.userData.i0 * kd; }); mTubo.emissiveIntensity = 2.2 * kd;
    geladeiras.forEach((g, i) => { g.material.emissiveIntensity = 0.7 * kd * (i === 2 ? (n1(t * 7) > -0.3 ? 1 : 0.15) : 1); });
    hemi.intensity = 0.05 + 0.1 * kd; luzPorta.intensity = 18 * kd;
    paineis.forEach((p, i) => { const off = T_APAGA[i]; let k = t < off ? 1 : 0; if (i === 5 && t > 1.75 && t < off) k = n1(t * 38) > 0 ? 1 : 0.1; p.material.emissiveIntensity = 2.5 * k; });
    const kf = (i) => (t < T_APAGA[i] ? 1 : 0);
    luzesFora[0].intensity = 60 * Math.max(kf(0), kf(1), kf(2)); luzesFora[1].intensity = 60 * (t < 1.75 ? 1 : t < T_APAGA[5] ? (n1(t * 38) > 0 ? 1 : 0.1) : 0);
    luzesFora[2].intensity = 40 * kf(4); luzesFora[3].intensity = 40 * kf(3);
    scene.userData.placaPosto.material.emissiveIntensity = t < T_APAGA[5] + 0.1 ? 0.9 : 0;
    // ---- relógio ----
    { const [h, m] = relogioHora(t); const pisc = t >= T_3H - 0.05 && t < T_3H + 0.3 ? (Math.floor(t * 12) % 2) : 1; desenhaRelogio(`${dd(h)}${Math.floor(t * 2) % 2 ? ":" : " "}${dd(m)}`, 0.6 + 0.4 * pisc); }
    // ---- bilhete: a regra 7 se escreve sozinha ----
    desenhaBilhete(smooth(T_REGRA7 + 0.4, T_REGRA7 + 1.9, t));
    // ---- poça e pegadas ----
    poca.material.opacity = 0.75 * smooth(T_MULHER, T_MULHER + 3, t);
    pegadas.forEach((m, i) => { m.material.opacity = 0.7 * smooth(32.5 + i * 0.12, 32.8 + i * 0.12, t); });
    // ---- campainha ----
    sino.userData.bt.position.y = 0.052 - 0.008 * janela(T_SINO - 0.03, T_SINO, T_SINO + 0.05, T_SINO + 0.12, t);
    porta.position.z = 3.53 + 0.004 * (t > T_BATE && t < 9.2 ? Math.sin((t - T_BATE) * 80) * Math.abs(Math.sin((t - T_BATE) * Math.PI * 4.2)) : 0);
    // ---- Zé: brasa, fumaça e o clarão quente quando aparece ----
    { const vis = ze.raiz.visible; brasa.material.color.setRGB(1, 0.35 + 0.15 * n1(t * 3), 0.08).multiplyScalar(1.4 + 0.6 * n1(t * 2.1));
      ze.raiz.updateMatrixWorld(true); const tip = brasa.getWorldPosition(V(0, 0, 0));
      fumaca.forEach((s, i) => { const age = ((t * 0.55 + i / fumaca.length) % 1); s.position.set(tip.x + 0.12 * age * Math.sin(i * 2.3 + t * 0.7), tip.y + 0.75 * age, tip.z + 0.1 * age * Math.cos(i * 1.7)); s.scale.setScalar(0.04 + 0.4 * age); s.material.opacity = vis ? 0.16 * Math.sin(Math.PI * age) : 0; });
      const k = t >= T_ZE && t < T_LUZ_VOLTA ? 1.2 + 4 * Math.exp(-(t - T_ZE) * 5) : 0; luzZe.intensity = k; luzZe.position.set(-2.3, 1.95, 0.75); }
    // ---- câmera de segurança e monitor ----
    { const c = cctvCam(t), [pp, aa] = POSES_CCTV[c]; camCCTV.position.copy(pp); camCCTV.lookAt(aa); camCCTV.updateMatrixWorld();
      const [h, m] = relogioHora(t); const sec = Math.floor((t * 7.3) % 60); desenhaOverlay(c, `${dd(h)}:${dd(m)}:${dd(sec)}`);
      uTela.uLig.value = monitorLig(t); uTela.uGlitch.value = monitorGlitch(t); luzMonitor.intensity = 0.6 * monitorLig(t) * (kd < 0.5 ? 1.6 : 0.6); }
    renderer.toneMappingExposure = 1.1;
    luzIR.position.copy(camCCTV.position); luzIR.intensity = 7 * (1 - kd); uTela.uGanho.value = 1 + 1.5 * (1 - kd);
    renderer.shadowMap.autoUpdate = true; renderer.setRenderTarget(rtCCTV); renderer.render(scene, camCCTV); luzIR.intensity = 0;
    renderer.shadowMap.autoUpdate = false;
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.0022); }
    final.uniforms.uT.value = t; final.uniforms.uAb.value = 0.0008 + 0.004 * susto(t);
    final.uniforms.uBranco.value = 0.35 * Math.exp(-Math.max(0, t - T_ZE) * 9) * (t >= T_ZE ? 1 : 0);
    final.uniforms.uPreto.value = Math.max(1 - smooth(0.0, 0.25, t), smooth(T_FIM - 0.3, T_FIM - 0.02, t));
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera); renderer.shadowMap.autoUpdate = true;
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far; renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
