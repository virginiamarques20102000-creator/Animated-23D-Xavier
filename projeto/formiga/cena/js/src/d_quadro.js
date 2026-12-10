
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
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.22, 0.5, 0.92); composer.addPass(bloom);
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
  const falando = (quem, t) => T.falas.some((f) => f.quem === quem && t > f.ini && t < f.ini + f.dur);
  // decalque de sombra do tênis (escurece o chão em volta da formiga)
  const sombraTenis = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: texBrilho, color: "#000000", transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }));
  sombraTenis.material.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <map_fragment>", "float aM = texture2D(map, vMapUv).a; diffuseColor = vec4(0.,0.,0., aM * opacity);"); };
  externo.add(sombraTenis);
  const tmp = V(0, 0, 0), mB = new THREE.Matrix4(), qB = new THREE.Quaternion();
  const HIP_CAM = [V(-0.55, -1.05, 0.7), V(0.55, -1.05, 0.7), V(-0.65, -1.15, 1.4), V(0.65, -1.15, 1.4), V(-0.6, -1.25, 2.1), V(0.6, -1.25, 2.1)];
  const PE_EU = [V(-1.6, 0, -5.7), V(1.6, 0, -5.7), V(-3.3, 0, -1.8), V(3.3, 0, -1.8), V(-2.7, 0, 2.4), V(2.7, 0, 2.4)];
  const LEU = [[0.55, 1.9, 1.9, 1.45], [0.55, 1.9, 1.9, 1.45], [0.5, 1.7, 1.7, 1.3], [0.5, 1.7, 1.7, 1.3], [0.55, 1.8, 1.9, 1.4], [0.55, 1.8, 1.9, 1.4]];

  function pernasEu(t, cm) {
    const c = cm.corpo, S = 1.7, s = cm.s;
    mB.compose(c.p, qB.setFromEuler(new THREE.Euler(0, cm.yawCorpo, 0)), V(1, 1, 1));
    const camM = camera.matrixWorld;
    // peso do modo "patas para o ar / perto da cara" (referencial da câmera)
    const wCam = Math.max(1 - smooth(5.15, 5.6, t), janela(52.7, 52.95, 54.0, 54.3, t), smooth(58.35, 58.7, t));
    const grudado = janela(42.4, 42.55, 45.7, 45.95, t), naFolha = c.folha ? 1 : 0;
    eu.pernas.forEach((p, i) => {
      const lado = p.lado, par = p.par, Ls = LEU[i];
      // --- andando ---
      const Hw = p.anc.clone().applyMatrix4(mB);
      let sg = s; if (naFolha) sg = 0;
      const cc = sg / S + p.grupo * 0.5 + par * 0.04, f = cc - Math.floor(cc);
      let dz, lev = 0; if (f < 0.5) dz = lerp(-S / 2, S / 2, f / 0.5); else { const k = (f - 0.5) / 0.5; dz = lerp(S / 2, -S / 2, k); lev = Math.sin(k * Math.PI) * 0.6; }
      const pe = PE_EU[i].clone(); pe.z += dz; if (naFolha) pe.x *= 1.25;
      // tremedeira de emoção / esforço
      pe.x += 0.12 * ruido(t * 3 + i, 9) * (janela(27.2, 27.6, 33.4, 33.6, t) + 2 * janela(39.9, 40, 41.3, 41.4, t));
      let Fw = pe.applyMatrix4(mB); Fw.y = altSolo(Fw.x, Fw.z) + lev + 0.05; if (naFolha) Fw.y = c.p.y + 0.05;
      // empurrando o biscoito: patas da frente na parede do biscoito
      if (par === 0) {
        const wB = janela(33.7, 34.0, 35.95, 36.05, t);
        if (wB > 0) {
          const dc = c.p.clone().sub(BISC).setY(0).normalize(), a = lado * 0.07; const dd = V(dc.x * Math.cos(a) - dc.z * Math.sin(a), 0, dc.x * Math.sin(a) + dc.z * Math.cos(a));
          const alvo = BISC.clone().addScaledVector(dd, R_BISC + 0.15).add(V(0, 3.2 + 0.25 * Math.sin(t * 23 + i), 0)); Fw.lerp(alvo, wB);
        }
        // apresentando a migalha / patinhas pra cima de nervoso
        const wN = janela(39.6, 39.75, 39.85, 39.95, t) + janela(45.45, 45.6, 45.8, 45.95, t);
        if (wN > 0) Fw.lerp(camera.localToWorld(V(0.9 * lado, -0.3, -2.2)), clamp(wN));
      }
      // grudado no refrigerante: as patas sobem e voltam presas por fios
      let levRef = 0;
      if (grudado > 0) { const fase = (t * 1.6 + i * 0.37) % 1; levRef = Math.sin(Math.min(1, fase / 0.7) * Math.PI) * (fase < 0.7 ? 1 : 0); Fw.y += levRef * 1.6 * grudado * (i < 4 ? 1 : 0.4); }
      // --- referencial da câmera (de costas, esfregando os olhos, desmaio, mostrando a migalha) ---
      let Hc = camM.clone ? HIP_CAM[i].clone().applyMatrix4(camM) : Hw;
      let Fc;
      if (t < 6) {
        const bate = 0.5 * Math.sin(t * (9 + i) + i * 1.7) + 0.3 * ruido(t + i * 3, 4);
        Fc = V([0.55, 0.95, 1.05][par] * lado + 0.3 * bate, -0.45 + [0.55, 0.0, -0.45][par] + 0.35 * bate, -2.1 - 0.35 * par + 0.25 * bate);
        const esf = janela(1.3, 1.5, 2.9, 3.1, t);            // esfregando os olhos
        if (par === 0 && esf > 0) Fc.lerp(V(0.32 * lado + 0.12 * Math.sin(t * 14 + lado), 0.05 + 0.1 * Math.cos(t * 14), -0.55), esf);
      } else if (t < 57) {                                    // mostrando a migalha para a chefe
        Fc = par === 0 ? V(0.42 * lado, -0.62, -1.5) : par === 1 ? V(2.0 * lado, -1.9, -1.2) : V(1.8 * lado, -2.1, 0.4);
      } else {                                                 // desmaio: patinhas pro alto, tremendo
        const tr = 0.15 * Math.sin(t * 31 + i * 2) * Math.exp(-Math.max(0, t - 58.9) * 1.5);
        Fc = V([0.55, 0.95, 1.05][par] * lado + tr, -0.4 + [0.55, 0.0, -0.45][par] + tr, -2.2 - 0.35 * par);
      }
      Fc.applyMatrix4(camM);
      const H = Hw.lerp(Hc, wCam), F = Fw.lerp(Fc, wCam);
      const C = H.clone().add(V(0, -0.22, 0)).addScaledVector(V(lado, 0, 0).applyQuaternion(wCam > 0.5 ? camera.quaternion : qB), 0.32);
      const fora = F.clone().sub(C); const foraH = fora.clone().setY(0);
      const fd = foraH.lengthSq() > 1e-6 ? foraH.normalize() : fora.normalize();
      const Ts = F.clone().addScaledVector(fd, -Ls[3] * 0.78).add(V(0, Ls[3] * 0.55, 0)).lerp(F.clone().addScaledVector(C.clone().sub(F).normalize(), Ls[3] * 0.9), wCam);
      const polo = fd.clone().add(V(0, 1.4, 0)).lerp(V(lado, 0, 0).applyQuaternion(camera.quaternion).add(V(0, 0, 0)), wCam);
      const { K, T: Tt } = ik2(C, Ts, Ls[1], Ls[2], polo);
      liga(p.ms[0], H, C, 2.2); liga(p.ms[1], C, K, 1.45); liga(p.ms[2], K, Tt, 1.5); liga(p.ms[3], Tt, F, 1.5);
      // fios de refrigerante
      if (false) { const fio = fiosRefri[i]; fio.visible = grudado > 0.2 && levRef > 0.05 && F.y - (c.p.y + 0.6) < 2.5 && F.y > c.p.y + 0.6; if (fio.visible) { const base = F.clone(); base.y = c.p.y + 0.6; const topo = F.clone(); const L2 = topo.distanceTo(base); fio.position.copy(base); fio.quaternion.setFromUnitVectors(UP, topo.clone().sub(base).normalize()); const r = 0.08 * (1 - levRef * 0.6); fio.scale.set(r, L2, r); } }
    });
    // antenas do POV (referencial da câmera)
    const fareja = janela(17.8, 18.0, 19.35, 19.5, t), murcha = janela(23.6, 23.9, 26.0, 26.6, t), alerta = Math.max(janela(27.0, 27.4, 33.4, 33.8, t), janela(37.3, 37.6, 39.7, 39.9, t), janela(55.4, 55.6, 57.6, 57.9, t));
    const panico = Math.max(janela(39.8, 39.9, 41.4, 41.6, t), janela(42.4, 42.6, 45.4, 45.6, t)), mole = smooth(58.3, 58.8, t) + (1 - smooth(1.0, 2.0, t)) * 0.7;
    const bate = Math.exp(-Math.max(0, t - T_BATE) * 5) * (t > T_BATE);
    for (const a of euAnt) {
      const sd = a.s, onda = 0.6 + 2.5 * fareja + 2 * panico;
      const base = V(0.36 * sd, 0.5, -0.05);
      let d1 = V(0.38 * sd, 0.78 - 0.35 * murcha + 0.15 * alerta - 0.3 * mole - 0.4 * bate, -0.5 + 0.3 * bate);
      d1.x += 0.08 * onda * ruido(t + sd * 3, 1.6); d1.y += 0.08 * onda * ruido(t + 5 + sd, 1.9);
      let d2 = V(0.12 * sd, -0.25 - 0.75 * fareja - 0.5 * murcha + 0.4 * alerta - 0.4 * mole, -1);
      d2.x += 0.15 * onda * ruido(t + 9 + sd * 7, 2.3); d2.y += 0.25 * fareja * Math.sin(t * 17 + sd) + 0.15 * onda * ruido(t + 2 + sd * 4, 2.1);
      const B0 = base.applyMatrix4(camM), Cc = camera.localToWorld(V(0.36 * sd, 0.5, -0.05).addScaledVector(d1.normalize(), 1.75));
      const dirW = d2.normalize().transformDirection(camM);
      liga(a.e, B0, Cc, 0.75); liga(a.f, Cc, Cc.clone().addScaledVector(dirW, 1.95), 0.6);
    }
    // mandíbulas do POV: abrem com a fala; fecham na migalha
    const bocaEu = bocaDe("EU", t), segura = janela(36.05, 36.2, 58.3, 58.5, t);
    for (const m of euMand) {
      m.m.position.set(0.2 * m.s, -0.86 + 0.12 * segura, -0.45);
      m.m.quaternion.setFromUnitVectors(UP, V(-0.1 * m.s, 0.2, -1).normalize());
      m.m.rotateZ(-m.s * (0.08 + bocaEu * 0.45 * (1 - segura) + 0.12 * Math.max(0, Math.sin(t * 5)) * janela(33.6, 33.8, 35.9, 36, t)) * 1);
      m.m.scale.set(m.s * 0.5, 0.5, 0.5);
    }
    migalha.visible = segura > 0.01;
    migalha.position.set(0, -0.6 - 0.08 * janela(52.8, 53.0, 54.0, 54.2, t) - 0.3 * (1 - segura), -0.98 + 0.1 * janela(52.8, 53, 54, 54.2, t));
    migalha.rotation.set(t * 0.2, 0.7, 0.3);
  }

  // ---------- EU em terceira pessoa: corpo inteiro posado como os outros personagens ----------
  function poseEu(t, cm) {
    const c = cm.corpo, de = cm.deitado;
    const fareja = janela(17.8, 18.0, 19.35, 19.5, t), murcha = janela(23.6, 23.9, 26.0, 26.6, t), alerta = Math.max(janela(27.0, 27.4, 33.4, 33.8, t), janela(37.3, 37.6, 39.7, 39.9, t), janela(55.4, 55.6, 57.6, 57.9, t));
    const panico = Math.max(janela(39.8, 39.9, 41.4, 41.6, t), janela(42.4, 42.6, 45.4, 45.6, t)), mole = smooth(58.3, 58.8, t) + (1 - smooth(1.0, 2.0, t)) * 0.7;
    const segura = janela(36.05, 36.2, 58.3, 58.5, t), grudado = janela(42.4, 42.55, 45.7, 45.95, t);
    const empurra = janela(33.7, 34.0, 35.95, 36.05, t), mostra = janela(52.7, 52.95, 54.0, 54.3, t), sobe = janela(45.45, 45.6, 45.8, 45.95, t);
    const g = {};
    if (de > 0) {                       // de costas: as seis patinhas se debatendo no ar
      for (let i = 0; i < 6; i++) { const par = i >> 1, lado = i & 1 ? 1 : -1;
        const bate = (t < 10 ? 0.6 * Math.sin(t * (9 + i) + i * 1.7) * (0.3 + 0.7 * janela(0.4, 0.8, 5.0, 5.3, t)) : 0.25 * Math.sin(t * 31 + i * 2) * Math.exp(-Math.max(0, t - 58.9) * 1.5));
        g[i] = { peso: de, v: V(lado * (1.8 + 0.5 * par) + 0.3 * bate, -3.4 - 0.4 * Math.abs(bate), [-3.2, -0.5, 2.0][par] + 0.6 * bate) }; }
    }
    if (empurra > 0) for (const i of [0, 1]) g[i] = { peso: empurra, v: V((i ? 1 : -1) * (0.9 + 0.1 * Math.sin(t * 23 + i)), 3.3, -5.0) };
    if (mostra > 0) for (const i of [0, 1]) g[i] = { peso: mostra, v: V((i ? 1 : -1) * 1.3, 2.9 + 0.2 * Math.sin(t * 6), -4.4) };
    if (sobe > 0) for (const i of [0, 1]) g[i] = { peso: sobe, v: V((i ? 1 : -1) * 1.2, 3.0, -5.2) };
    if (grudado > 0) for (let i = 0; i < 6; i++) { if (g[i]) continue; const par = i >> 1, lado = i & 1 ? 1 : -1, fase = (t * 1.6 + i * 0.37) % 1, lev = Math.sin(Math.min(1, fase / 0.7) * Math.PI) * (fase < 0.7 ? 1 : 0);
      g[i] = { peso: grudado * lev, v: V(lado * [3.0, 3.7, 3.4][par], 1.4, [-3.9, -0.5, 3.0][par]) }; }
    const rol = Math.PI * de;
    const pos = c.p.clone(); pos.y += 2.6 * de;
    const s = c.folha ? 0 : cm.s;
    const chao = c.interno || c.folha ? () => c.p.y : altSolo;
    eu.pose({ pos, yaw: cm.yawCorpo, s, t, roll: rol, pitch: 0, empina: 0.5 * empurra + 0.55 * mostra + 0.35 * sobe + 0.25 * alerta * (1 - de) + 0.15 * grudado * Math.abs(Math.sin(t * 7)),
      gesto: g, boca: bocaDe("EU", t) * (1 - segura), chao,
      antena: { onda: 0.6 + 2.5 * fareja + 2 * panico, sobe: 0.4 - 0.6 * murcha + 0.4 * alerta - 0.5 * mole - 0.6 * fareja, cai: 0.5 * murcha + 0.7 * mole + 0.5 * fareja, abre: 0.5 } });
    migalha.visible = segura > 0.01;
    migalha.position.set(0, 1.0 - 0.3 * (1 - segura), -4.05); migalha.rotation.set(t * 0.2, 0.7, 0.3);
  }

  function andarNPC(f, { pos, yaw, s, t, empina = 0, gesto = null, boca = 0, antena = null, pitch = 0, chao = altSolo }) {
    f.pose({ pos, yaw, s, t, empina, gesto, boca, antena, pitch, chao });
  }

  let quadroAnt = -1;
  function quadro(t) {
    t = clamp(t, 0, DUR);
    const interno = t < 17.45;
    camara.visible = interno; externo.visible = !interno; ceu.visible = !interno;
    // ---------- câmera ----------
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    const ca = poseCamera(Math.max(0, t - 1 / 120)); aplicaCamera(ca, camAnt);
    // ---------- luz ----------
    if (interno) {
      scene.environmentIntensity = 0.06; sol.intensity = 0; hemi.intensity = 0.1; hemi.color.set("#ffd2a0"); hemi.groundColor.set("#3a2414");
      luzVaga.intensity = 110 * (0.85 + 0.15 * Math.sin(t * 2.2)); luzTunel.intensity = 220 + 900 * smooth(15.5, 17.3, t); luzRaio.intensity = 1100;
      camara.userData.vgLuz.scale.setScalar(1 + 0.05 * Math.sin(t * 2.2)); camara.userData.cogLuzes.forEach((l, i) => (l.intensity = 45 * (0.85 + 0.15 * Math.sin(t * 1.7 + i)))); camara.userData.poeira.rotation.y = t * 0.02;
      renderer.toneMappingExposure = 1.0 + 1.6 * smooth(16.4, 17.4, t);
    } else {
      scene.environmentIntensity = 1.0; sol.intensity = 3.4; hemi.intensity = 0.5; hemi.color.set("#cfe6ff"); hemi.groundColor.set("#6b8a3a");
      luzVaga.intensity = luzTunel.intensity = luzRaio.intensity = 0; camara.userData.cogLuzes.forEach((l) => (l.intensity = 0));
      renderer.toneMappingExposure = 1.0 + 1.2 * (1 - smooth(17.45, 18.1, t)) - 0.15 * janela(37.2, 38.0, 41.3, 41.6, t);
    }
    const raioSombra = t > 36.8 && t < 42.5 ? 170 : 80;
    solEm(cm.p.clone().addScaledVector(cm.dir.clone().setY(0).normalize(), raioSombra * 0.4), raioSombra);
    ceuMat.uniforms.uT.value = t; uVento.value = t;
    // ---------- câmara: gota, chefe, dorminhocas ----------
    {
      const g0 = V(0.4, 24.6, 2), cair = clamp((t - 0.25) / 0.17);
      gota.visible = t < T.gota; const cresce = 0.6 + 0.8 * smooth(0, 0.25, t);
      gota.scale.set(cresce, cresce * (1.15 + 0.4 * cair), cresce); gota.position.copy(g0).add(V(0, -cresce - 1660 * 0.5 * Math.max(0, t - 0.25) ** 2 * 0.001 * 1000 / 1000, 0)); gota.position.y = lerp(g0.y - cresce, 1.6, cair * cair);
    }
    chefe.visivel = interno ? t > 5.9 : t > 50.0; pranch.visible = chefe.raiz.visible;
    dorminhocas.forEach((f) => (f.visivel = interno));
    if (interno) {
      const p = chefeCamara(t), eup = L(0, 0.5, 2);
      const anda = smooth(6.0, 7.8, t); const yaw = anda < 1 ? yawPara(L(-38, 0, -14), L(-9, 0, -4)) * (1 - smooth(7.3, 7.9, t)) + yawPara(p, eup) * smooth(7.3, 7.9, t) : yawPara(p, eup);
      const grita = janela(14.8, 14.95, 15.8, 16.2, t), fala = falando("CHEFE", t) ? 1 : 0;
      const g = {}; g[1] = { peso: grita, v: V(2.2, 3.4, -4.6) }; g[0] = { peso: 1, v: V(-0.9, 2.2, -4.1) };
      andarNPC(chefe, { pos: p, yaw: yaw + grita * 0.6, s: (p.distanceTo(L(-38, 0.6, -14))) + Math.abs(yaw) * 0.6, t, empina: 0.35 + 0.25 * fala + 0.4 * grita, gesto: g, boca: bocaDe("CHEFE", t), antena: { abre: 0.4, sobe: 0.5 + 0.3 * grita, onda: 0.6 + fala }, chao: () => CO.y + 0.55 });
      dorminhocas[0].pose({ pos: L(26, 0.2, 18), yaw: 2.4, s: 0, t: t * 0.3, pitch: 0, roll: 0.5, antena: { onda: 0.2, sobe: -0.1, cai: 0.4 }, chao: () => CO.y + 0.2 });
      dorminhocas[1].pose({ pos: L(-24, 0.2, 20), yaw: -0.6, s: 0, t: t * 0.3 + 4, roll: -0.4, antena: { onda: 0.2, sobe: -0.1, cai: 0.4 }, chao: () => CO.y + 0.2 });
    } else if (t > 50.0) {
      const p = CHEFE_F.clone(); p.y = altSolo(p.x, p.z); const yaw = yawPara(p, P_FALA);
      const espia = janela(50.9, 51.2, 52.4, 52.8, t) + janela(52.9, 53.2, 54.0, 54.4, t) * 1.2;
      const g = {}; g[0] = { peso: 1, v: V(-0.9, 2.2, -4.1) };
      andarNPC(chefe, { pos: p, yaw, s: 0, t, empina: 0.3 - 0.25 * espia, pitch: 0.18 * espia, gesto: g, boca: bocaDe("CHEFE", t), antena: { abre: 0.4, sobe: 0.3, onda: 0.4 } });
    }
    if (chefe.raiz.visible) { // prancheta na pata da frente
      chefe.raiz.updateMatrixWorld(true); pranch.position.copy(V(-0.75, 2.4, -4.3).applyMatrix4(chefe.raiz.matrixWorld)); pranch.quaternion.copy(chefe.raiz.getWorldQuaternion(new THREE.Quaternion())); pranch.rotateX(1.05); pranch.rotateY(0.35);
    }
    // ---------- trilha: colega e fila ----------
    const naTrilha = !interno && t < 34;
    colega.visivel = naTrilha; fila.forEach((f) => (f.visivel = naTrilha));
    if (naTrilha) {
      const p = posColega(t); const ahead = posColega(t + 0.05); let yaw = ahead.distanceToSquared(p) > 1e-6 ? yawPara(p, ahead) : yawPara(pB(sCol - 1), pB(sCol));
      const vira = janela(21.12, 21.5, 23.7, 24.1, t); yaw += Math.PI * 0.88 * vira;
      const reclama = janela(21.15, 21.4, 23.5, 23.8, t);
      const g = {}; g[0] = { peso: reclama, v: V(-1.0 + 0.6 * Math.sin(t * 6), 3.2, -4.4) }; g[1] = { peso: reclama, v: V(1.6, 3.6 + 0.5 * Math.sin(t * 7), -4.0) };
      let sc = Math.min(sCol, VB * Math.max(0, t - T_ANDA) + 8) + 3 * vira + (t > 24 ? 20 * (t - 24) : 0);
      // susto quando é atropelado
      const susto = Math.exp(-Math.max(0, t - T_BATE) * 7) * (t > T_BATE);
      andarNPC(colega, { pos: p.clone().addScaledVector(dirDe(yaw - Math.PI * 0.88 * vira, 0), 0.6 * susto + 4.5 * vira), yaw, s: sc, t, empina: 0.7 * reclama + 0.4 * susto, gesto: g, boca: bocaDe("COLEGA", t), antena: { abre: 0.5, sobe: 0.4 + 0.4 * reclama, onda: 0.5 + reclama } });
      // fila (duas faixas à direita da trilha)
      const comp = compB + 60;
      const pontoFila = (s, lat) => { let p, tg; if (s < compB - 20) { p = pB(s); tg = caminhoB.getTangentAt(clamp(s / compB)); } else { const fim = pB(compB - 20); const d = ACUCAR.clone().sub(fim).setY(0).normalize(); p = fim.addScaledVector(d, s - (compB - 20)); tg = d; } const ld = V(-tg.z, 0, tg.x).normalize(); p.addScaledVector(ld, lat); p.y = altSolo(p.x, p.z); return { p, tg }; };
      fila.forEach((f, i) => {
        const vai = i % 2 === 0, v = 21 + (i % 3) * 2; let s = ((i * 37.7 + (vai ? v : -v) * t) % comp + comp) % comp; s = Math.max(4, s);
        const { p, tg } = pontoFila(s, vai ? 6.5 : 12.5); const yaw = Math.atan2(tg.x, -tg.z) + (vai ? 0 : Math.PI);
        andarNPC(f, { pos: p, yaw, s: s * (vai ? 1 : -1) + 100, t: t + i, antena: { onda: 0.8 } });
      });
    }
    // ---------- piquenique: biscoito, tênis, refrigerante ----------
    if (!interno) {
      const pisou = t > T.pisao; biscoito.visible = !pisou; esmagado.visible = pisou;
      if (pisou) { const k = clamp((t - T.pisao) / 0.8); pedacos.forEach((m) => { const u = m.userData; const kk = expoOut(k); m.position.set(u.fim.x * (0.4 + 0.6 * kk), u.fim.y + u.sobe * 4 * k * (1 - k) * (1 - k), u.fim.z * (0.4 + 0.6 * kk)); m.rotation.set(u.rot.x * k, u.rot.y * k, u.rot.z * k); }); }
      tenis.visible = t > 36.8 && t < 50;
      if (tenis.visible) {
        const pt = posTenis(t), y = pt.y - BISC.y, xz = pt;
        tenis.position.copy(pt); tenis.rotation.set(0.25 * (1 - smooth(41.0, 41.45, t)), 0.6, 0.12 * (1 - smooth(41.0, 41.45, t)));
        tenis.castShadow = y < 60;
        const ss = smooth(36.8, 41.4, t) * (1 - smooth(41.5, 41.7, t)) * (1 - smooth(44.6, 46, t));
        sombraTenis.visible = ss > 0; sombraTenis.material.opacity = 0.62 * ss; sombraTenis.position.set(xz.x + 20, BISC.y + 0.25, xz.z + 30); sombraTenis.scale.set(320 - 160 * smooth(37, 41.3, t), 1, 380 - 160 * smooth(37, 41.3, t));
      } else sombraTenis.visible = false;
      // gota de refrigerante e poça
      const tg = T.gota_refri; const yP = altToalha(P_FUGA.x, P_FUGA.z);
      gotaRefri.visible = t > tg - 0.45 && t < tg; if (gotaRefri.visible) { const k = (t - (tg - 0.45)) / 0.45; gotaRefri.position.set(P_FUGA.x + 2.5, lerp(260, yP + 3, k * k), P_FUGA.z - 3); gotaRefri.scale.set(3.4, 4.6 + 2 * k, 3.4); }
      poca.visible = t > tg && t < 47; if (poca.visible) { const k = expoOut(clamp((t - tg) / 0.35)); poca.position.set(P_FUGA.x + 1.5, yP + 0.35, P_FUGA.z - 1.5); poca.scale.set(11 * k + 0.1, 1, 9.5 * k + 0.1); }
      bolhas.visible = t > tg && t < 46.5;
      if (bolhas.visible) { const m4 = new THREE.Matrix4(), r = rng(5); for (let i = 0; i < 80; i++) { const a = r() * 6.28, v = 6 + r() * 30, vy = 10 + r() * 40, dt = t - tg; let p;
        if (i < 40) { const k = Math.min(dt, 0.7); p = V(P_FUGA.x + 2 + Math.cos(a) * v * k, yP + 1 + vy * k - 110 * k * k, P_FUGA.z - 2 + Math.sin(a) * v * k); if (p.y < yP + 0.4) p.y = -1e4; const z0 = 0.2 + r() * 0.35; m4.compose(p, qB.identity(), V(z0, z0 * 1.3, z0)); }
        else { const per = 0.6 + r(), fase = ((dt + r() * per) % per) / per; p = V(P_FUGA.x + (r() - 0.5) * 18, yP + 0.6 + fase * 0.4, P_FUGA.z + (r() - 0.5) * 16); const sz = 0.15 + 0.25 * r(); m4.compose(p, qB.identity(), V(sz, sz, sz)); }
        bolhas.setMatrixAt(i, m4); } bolhas.instanceMatrix.needsUpdate = true; }
      rio.visible = t > 43.5; rio.geometry.setDrawRange(0, Math.max(0, Math.min(300, Math.floor(Math.max(frenteRio(t), t > T_PULA - 0.3 ? uFolha(t) + 0.3 : 0) * 300))) * 48); texOnda.offset.set(t * 0.4, t * 0.9);
      const pf = posFolha(t), uf = clamp(uFolha(t), 0.001, 0.999), tgf = caminhoRio.getTangentAt(uf);
      folhaBarco.position.copy(pf); folhaBarco.rotation.set(0.05 * Math.sin(t * 5), Math.atan2(-tgf.x, -tgf.z) + 0.25 * Math.sin(t * 1.7), 0.06 * Math.sin(t * 4.3));
      if (t > T_CHEGA) { folhaBarco.position.copy(posFolha(T_CHEGA)); }
      // borboleta passeando
      { const k = t * 0.25 + 1.3; borboleta.position.set(60 * Math.sin(k * 1.3) - 30, 70 + 25 * Math.sin(k * 2.1) + 6 * Math.sin(t * 9), -60 + 90 * Math.cos(k)); borboleta.rotation.y = -k * 1.3; const ab = 0.9 * Math.sin(t * 22); asaE.rotation.y = ab; asaD.rotation.y = -ab; }
    }
    // ---------- formigueiro: festa ----------
    const naFesta = !interno && t > 49.5;
    povo.forEach((f) => (f.visivel = naFesta));
    if (naFesta) {
      const festa = smooth(55.3, 55.6, t) * (1 - smooth(58.6, 59.4, t));
      povo.forEach((f, i) => {
        let a = f.ang; const p = V(Math.cos(a) * f.dist, 0, Math.sin(a) * f.dist);
        if (p.distanceTo(P_FALA) < 9 || p.distanceTo(CHEFE_F) < 7) p.add(V(9, 0, 9)); p.y = altSolo(p.x, p.z);
        const yaw = yawPara(p, P_FALA) + 0.3 * Math.sin(f.fase);
        const pula = festa * Math.max(0, Math.sin(t * 9 + f.fase)) * 1.2;
        const g = {}; g[0] = { peso: festa, v: V(-1.2, 4.2 + 0.8 * Math.sin(t * 12 + f.fase), -3.4) }; g[1] = { peso: festa, v: V(1.2, 4.2 + 0.8 * Math.sin(t * 12 + f.fase + 2), -3.4) };
        andarNPC(f, { pos: p.clone().add(V(0, pula, 0)), yaw, s: festa * t * 3, t: t + f.fase, empina: festa * 0.9, gesto: g, boca: festa * (0.5 + 0.5 * Math.sin(t * 11 + f.fase)), antena: { onda: 0.6 + 2 * festa, sobe: 0.4 + festa * 0.5 } });
      });
    }
    // ---------- eu ----------
    pernasEu(t, cm);
    // ---------- foco, pós ----------
    uDof.uFoco.value = foco(t);
    uDof.uK.value = 0.007;
    const s0 = camera.position.clone().project(camAnt); final.uniforms.uBlur.value.set(-s0.x * 0.5, -s0.y * 0.5).clampLength(0, 0.05);
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.015); }
    final.uniforms.uT.value = t;
    final.uniforms.uMolhado.value = 0;
    final.uniforms.uLaranja.value = 0;
    final.uniforms.uBranco.value = janela(16.9, 17.42, 17.46, 17.9, t) * 0.95;
    final.uniforms.uDesmaio.value = smooth(58.6, 59.5, t);
    final.uniforms.uPreto.value = smooth(59.45, 59.75, t);
    // ---------- desenha ----------
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far;
    renderer.setRenderTarget(rtDof); renderer.render(cenaDof, camOrto); renderer.setRenderTarget(null);
    composer.render();
    quadroAnt = t;
  }
  return { quadro };
}
