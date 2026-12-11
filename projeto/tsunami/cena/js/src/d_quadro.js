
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

  // ---------- Dona Cida ----------
  const CIDA_ANDA = [[0, -1.8, -10.6], [10.0, -1.8, -10.6], [10.85, -2.6, -13.4], [11.95, -2.6, -13.4], [13.55, -0.5, -7.1], [17.0, -0.5, -7.1], [18.55, -2.4, -12.4], [20.3, -2.4, -12.4], [23.0, -2.2, -3.0], [28.0, -3.0, 9.5], [31.5, -4.2, 21.0], [33.7, P_TORRE.x + 0.05, 28.3], [60, P_TORRE.x + 0.05, 28.3]];
  function poseCida(t, camPos) {
    const r = cida.raiz; let p = {};
    const boca = bocaDe("CIDA", t);
    if (t < T_IMPACTO) {
      flamingo.visible = false; balde.visible = t < 20.3; peixeMao.visible = t > 11.5 && t < 20.3;
      const a = andaEntre(CIDA_ANDA, t);
      if (t < 33.75) {
        r.position.set(a.x, areiaY(a.z), a.z);
        if (t > 20.3) {   // corre atrás do protagonista, uns 1,7 s depois dele
          const k = progCorrida(t - 1.7), q = curvaCorrida.getPoint(k), tg = curvaCorrida.getTangent(k), off = lerp(-1.4, 0, smooth(30, 33.5, t));
          const b = smooth(20.3, 24.7, t); const x = lerp(-2.4, q.x + off, b), z = lerp(-12.4, q.z, b);
          r.position.set(x, areiaY(z), z); r.rotation.y = b < 0.98 ? Math.atan2(q.x + off - x + 0.01, q.z - z + 0.01) * (1 - b) + Math.atan2(tg.x, tg.z) * b : Math.atan2(tg.x, tg.z);
          p = correr(t * 9.5, 0.95); p.ombD = [-2.3 + 0.5 * Math.sin(t * 9.5), 0, 0.4]; p.ombE = [-2.3 - 0.5 * Math.sin(t * 9.5), 0, -0.4]; p.cotD = -0.6; p.cotE = -0.6; p.espanto = 1;   // braços para cima, desesperada
        } else if (a.anda) { p = andar(t * 6.5, 0.9); r.rotation.y = a.dir; }
        else {
          // parada: olhando o mar, depois falando com a câmera, catando peixe
          let ry = Math.PI; if (t > 11.6 && t < 17.0) ry = viraPara(r.position, camPos); if (t >= 17.0) ry = Math.PI + 0.3;
          if (t > 19.4) ry = lerp(Math.PI + 0.3, Math.PI, smooth(19.4, 19.8, t));
          r.rotation.y = t > 11.0 && t < 11.6 ? lerp(r.rotation.y, ry, 0.5) : ry;
          p = { ombD: [0.1, 0, 0.5], ombE: [0.1, 0, -0.5], cotD: -1.6, cotE: -1.6 };                       // mãos na cintura
          const cata = janela(10.9, 11.15, 11.45, 11.75, t) + janela(18.6, 18.8, 19.1, 19.35, t);
          if (cata > 0) p = misturaPose(p, { torso: [1.1, 0, 0], cab: [-0.5, 0, 0], quadD: [-0.5, 0, 0], quadE: [-0.5, 0, 0], joeD: 0.9, joeE: 0.9, alt: -0.22, ombD: [-1.2, 0, 0.1], ombE: [-0.6, 0, -0.1], cotD: -0.2, cotE: -0.3 }, cata);
          const fala = janela(13.5, 13.7, 15.2, 15.5, t);
          if (fala > 0) p = misturaPose(p, { ombD: [-1.7 - 0.25 * Math.sin(t * 7), 0, 0.3], cotD: -0.9, ombE: [-0.4 - 0.2 * Math.sin(t * 5), 0, -0.2], cotE: -0.6, torso: [-0.05, 0.1 * Math.sin(t * 3), 0], cab: [-0.1 + 0.08 * Math.sin(t * 6), 0, 0.06 * Math.sin(t * 4)] }, fala);
          const desdem = janela(15.6, 15.9, 16.9, 17.2, t);   // "ah, deixa disso" com a mão
          if (desdem > 0) p = misturaPose(p, { ombD: [-0.9, 0.3, 0.6 + 0.4 * Math.sin(t * 11)], cotD: -1.3, cab: [0.05, -0.3, 0] }, desdem);
          const susto = janela(19.4, 19.6, 20.3, 20.4, t);
          if (susto > 0) p = misturaPose(p, { ombD: [-2.4, 0, 0.4], ombE: [-2.4, 0, -0.4], cotD: -0.4, cotE: -0.4, torso: [-0.2, 0, 0], cab: [-0.35, 0, 0], espanto: 1 }, susto);
          p.alt = (p.alt || 0) + 0.008 * Math.sin(t * 2.2);
        }
      } else {
        // subindo a escada atrás do protagonista
        const k = smooth(33.8, 36.4, t), sobe = k * 2.2; const y0 = areiaY(28.7);
        r.position.set(P_TORRE.x + 0.05, y0 + sobe, escadaZ(sobe + 0.45) - 0.42); r.rotation.y = 0;
        const ph = t * 7;
        p = { torso: [0.15, 0, 0], cab: [-0.9 * janela(34.6, 34.9, 35.9, 36.1, t) - 0.2, 0, 0], ombD: [-2.6 + 0.4 * Math.sin(ph), 0, 0.15], ombE: [-2.6 - 0.4 * Math.sin(ph), 0, -0.15], cotD: -0.5, cotE: -0.5,
          quadD: [-0.9 - 0.4 * Math.sin(ph), 0, 0], quadE: [-0.9 + 0.4 * Math.sin(ph), 0, 0], joeD: 1.2 + 0.4 * Math.sin(ph), joeE: 1.2 - 0.4 * Math.sin(ph), espanto: 1 };
      }
    } else {
      // boiando na boia de flamingo
      balde.visible = false; peixeMao.visible = t > 46.0 && t < 50.5;
      const b = V(-1.3 + 0.03 * (t - 42), NIVEL_ENCHENTE + 0.06 * Math.sin(t * 1.6 + 1), 34.9 + 0.04 * (t - 42));
      flamingo.visible = true; flamingo.position.copy(b); flamingo.rotation.set(0.06 * Math.sin(t * 1.3), viraPara(b, camPos) + 0.6 + 0.1 * Math.sin(t * 0.7), 0.05 * Math.sin(t * 1.7));
      r.position.set(b.x, b.y - 0.95, b.z); r.rotation.y = viraPara(b, camPos);
      p = { ombD: [-0.4, 0, 1.1], ombE: [-0.4, 0, -1.1], cotD: -0.6, cotE: -0.6, quadD: [-0.4, 0, 0.1], quadE: [-0.2, 0, -0.1], joeD: 0.6, joeE: 0.4 };
      const fala = janela(46.5, 46.8, 49.0, 49.4, t);
      if (fala > 0) p = misturaPose(p, { ombD: [-2.5 - 0.2 * Math.sin(t * 8), 0, 0.3], cotD: -0.5, cab: [-0.1, 0, 0.1 * Math.sin(t * 5)], torso: [0, 0.15 * Math.sin(t * 3), 0] }, fala);
      const ri = janela(56.2, 56.5, 60, 61, t);
      if (ri > 0) { const tr = Math.sin(t * 22) * 0.05; p = misturaPose(p, { torso: [-0.25 + tr, 0, 0], cab: [-0.45 + tr * 2, 0, 0.08 * Math.sin(t * 9)], ombD: [-1.45, 0.2, 0.25], cotD: -0.1, ombE: [-0.6, 0, -0.5], cotE: -2.0 }, ri); }
    }
    p.riso = Math.max(janela(12.5, 12.8, 15.0, 15.4, t) * 0.7, janela(46.2, 46.5, 48.4, 48.9, t), janela(56.3, 56.6, 60, 61, t));
    p.boca = boca; p.pisca = pisca(t, 1.3); if (t > 19.3 && t < 40) p.espanto = Math.max(p.espanto || 0, 0.6);
    cida.pose(p); cida.olhar(camPos, 1);
  }
  // ---------- vendedor ----------
  const VEND_ANDA = [[0, 6.5, -6.3], [5.0, 6.5, -6.3], [11.6, -3.4, -6.6], [14.2, -7.6, -7.4], [21.4, -7.6, -7.4]];
  function poseVend(t, camPos, posEU) {
    const r = vend.raiz; let p = {};
    const boca = bocaDe("VENDEDOR", t);
    if (t < T_IMPACTO) {
      barcoIsopor.visible = false; picole.visible = false; isoporV.visible = true;
      if (t < 21.4) {
        const a = andaEntre(VEND_ANDA, t); r.position.set(a.x, areiaY(a.z), a.z);
        if (a.anda) { p = andar(t * 6.2, 0.85); r.rotation.y = a.dir; p.cab = [0, 0.5 * janela(5.6, 6.0, 10.0, 10.6, t), 0]; p.ombE = [-0.2, 0, -0.25]; p.cotE = -1.2;
          if (boca > 0.05 || janela(5.9, 6.0, 10.2, 10.3, t) > 0) { p.ombD = [-2.6 + 0.3 * Math.sin(t * 5), 0, 0.2]; p.cotD = -0.6; } }
        else { r.rotation.y = Math.PI; p = { ombD: [0, 0, 0.12], ombE: [0, 0, -0.25], cotE: -1.0, cotD: -0.3 }; if (t > 20.4) { r.rotation.y = Math.PI; p = misturaPose(p, { torso: [-0.15, 0, 0], ombD: [-2.0, 0, 0.3], cotD: -0.5, espanto: 1 }, smooth(20.4, 20.8, t)); } }
      } else {
        // correndo ao lado do protagonista (fica para trás e desvia para o quiosque)
        const kE = progCorrida(t); const lag = lerp(0.0, 0.11, smooth(26.3, 30.5, t));
        const q = curvaCorrida.getPoint(clamp(kE - 0.02 - lag)); let alvo = V(q.x - 1.8, 0, q.z - 0.4);
        const ini = V(-7.6, 0, -7.4); const ent = smooth(21.4, 25.6, t); alvo = ini.clone().lerp(alvo, ent);
        const sai = smooth(30.8, 34.5, t); alvo.lerp(V(-13, 0, 32), sai);
        const prev = V(r.position.x, 0, r.position.z);
        r.position.set(alvo.x, areiaY(alvo.z), alvo.z);
        const dz = curvaCorrida.getTangent(clamp(kE)); r.rotation.y = Math.atan2(dz.x, dz.z) * (1 - sai) + sai * Math.atan2(-6, 8) + (1 - ent) * 0.6;
        p = correr(t * 9.8, 1); p.ombE = [-0.3, 0, -0.35]; p.cotE = -1.3;
        const fala = janela(26.2, 26.4, 29.4, 29.6, t);
        if (fala > 0) { p = misturaPose(p, { cab: [-0.1, -0.9, 0], ombD: [-1.6 + 0.3 * Math.sin(t * 9), 0, 0.5], cotD: -0.6 }, fala); }
      }
      vend.raiz.visible = true;
    } else {
      isoporV.visible = false; barcoIsopor.visible = t > 47.5;
      const k = clamp((t - 48.3) / 5.6); const b = V(lerp(6.0, -5.5, k), NIVEL_ENCHENTE - 0.18 + 0.05 * Math.sin(t * 1.9), lerp(34.4, 34.8, k));
      barcoIsopor.position.copy(b); barcoIsopor.rotation.set(0.05 * Math.sin(t * 1.4), -Math.PI / 2 + 0.2 * Math.sin(t * 0.5), 0.07 * Math.sin(t * 1.9));
      vend.raiz.visible = t > 47.5; r.position.set(b.x, b.y + 0.12 - 0.5, b.z); r.rotation.y = viraPara(b, camPos);
      p = { quadD: [-1.55, 0, 0.15], quadE: [-1.55, 0, -0.15], joeD: 1.6, joeE: 1.6, ombE: [-0.3, 0, -0.5], cotE: -0.8, torso: [0.05, 0, 0] };
      picole.visible = true;
      const fala = janela(49.0, 49.3, 52.9, 53.2, t);
      p = misturaPose(p, somaPose(p, { ombD: [-2.8 + 0.25 * Math.sin(t * 6), 0, 0.15], cotD: -0.3, cab: [-0.1, 0, 0.1 * Math.sin(t * 4)] }), fala);
    }
    p.riso = janela(49.2, 49.5, 52.5, 53, t) * 0.8; p.espanto = Math.max(p.espanto || 0, boca > 0.1 && t < 40 ? 0.6 : 0);
    p.boca = boca; p.pisca = pisca(t, 2.9); if (t > 20.4 && t < 40) p.espanto = 1;
    vend.pose(p); vend.olhar(t < T_IMPACTO && t > 21 ? posEU : camPos, 1);
  }
  // ---------- figurantes ----------
  function poseFigurantes(t) {
    figurantes.forEach((f, i) => {
      const vis = t < T_IMPACTO; f.p.raiz.visible = vis; if (!vis) return;
      const foge = Math.max(0, t - (20.8 + (i % 4) * 0.5));
      if (foge <= 0) { f.p.pose({ ombD: [0.05 * Math.sin(t + i), 0, 0.12], ombE: [0, 0, -0.12], cotD: -0.2, cotE: -0.2, cab: [0, 0.3 * Math.sin(t * 0.3 + f.sem), 0], pisca: pisca(t, f.sem) }); f.p.raiz.position.set(f.x0, areiaY(f.z0), f.z0); }
      else { const z = f.z0 + foge * f.vel, x = f.x0 + f.lado * (1 - Math.exp(-foge * 0.08)) * 0.3; f.p.raiz.position.set(x, areiaY(z), z); f.p.raiz.rotation.y = 0.15 * Math.sign(f.lado); f.p.pose({ ...correr(t * 9.5 + f.sem, 1), espanto: 1 }); }
    });
  }
  // ---------- mãos do protagonista ----------
  const mBase = new THREE.Matrix4(), qMao = new THREE.Quaternion();
  const baseMao = (f, b) => { const z = f.clone().normalize().negate(); const y = b.clone().sub(z.clone().multiplyScalar(b.dot(z))).normalize(); const x = V(0, 0, 0).crossVectors(y, z); mBase.makeBasis(x, y, z); return qMao.setFromRotationMatrix(mBase).clone(); };
  function pos_mao(lado, pose, p, f, b) { const m = maos[lado][pose]; m.visible = false; m.position.copy(p); m.quaternion.copy(baseMao(f, b)); return m; }
  function atualizaMaos(t, cm) {
    for (const l of ["D", "E"]) for (const k in maos[l]) maos[l][k].visible = false;
    coco.visible = false; siri.visible = false;
    const sw = (a) => Math.sin(a);
    if (t < 19.62) {
      // segurando o coco; gole de canudo em 2.0–3.9
      const gole = janela(1.9, 2.5, 3.4, 4.0, t), lev = janela(15.55, 15.8, 16.1, 16.4, t), cai = smooth(19.35, 19.62, t);
      const c = V(lerp(0.06, 0.015, gole), lerp(-0.29, -0.19, gole) - 0.05 * lev + 0.006 * sw(t * 1.3) + 0.05 * cai, lerp(-0.44, -0.34, gole));
      c.y -= 0.075; c.x += 0.03; coco.visible = true; coco.position.copy(c); coco.quaternion.setFromEuler(new THREE.Euler(0.25 + 0.45 * gole, 0, -0.12)); coco.scale.setScalar(0.62);
      pos_mao("D", "caneca", c.clone().add(V(0.1, -0.012, 0.05)), V(-1, 0.1, -0.35), V(0.2, 0.3, 1));
      if (t > 15.55 && t < 19.35) pos_mao("E", "aberta", V(-0.1, -0.34 + 0.08 * lev, -0.34), V(0.15, 0.2, -1), V(0, 1, 0.1));
    }
    if (t >= 19.62 && t < 23.1) { const k = smooth(19.62, 19.95, t) * (1 - smooth(22.7, 23.1, t)); const tr = 0.008 * sw(t * 31);
      pos_mao("D", "aberta", V(0.1, lerp(-0.42, -0.16, k) + tr, -0.42), V(0.15, 1, 0.1), V(-0.1, 0.1, 1));
      pos_mao("E", "aberta", V(-0.1, lerp(-0.42, -0.17, k) - tr, -0.42), V(-0.15, 1, 0.1), V(0.1, 0.1, 1)); }
    if (cm.onde === "corre") { const ph = cm.passo * Math.PI;
      pos_mao("D", "punho", V(0.11, -0.3 + 0.08 * sw(ph), -0.36 - 0.07 * sw(ph)), V(-0.25, 0.5 + 0.4 * sw(ph), -1), V(0.4, 1, 0.2));
      pos_mao("E", "punho", V(-0.11, -0.3 - 0.08 * sw(ph), -0.36 + 0.07 * sw(ph)), V(0.25, 0.5 - 0.4 * sw(ph), -1), V(-0.4, 1, 0.2)); }
    if (cm.onde === "escada") { const ph = (t - 32.2) * 5.4; const a = Math.max(0, sw(ph)), bb = Math.max(0, -sw(ph));
      pos_mao("D", "punho", V(0.08, -0.22 + 0.24 * a, -0.4), V(0, 1, -0.5), V(0, 0.4, 1));
      pos_mao("E", "punho", V(-0.08, -0.22 + 0.24 * bb, -0.4), V(0, 1, -0.5), V(0, 0.4, 1)); }
    if (t > 34.6 && t < 36.2) { pos_mao("D", "punho", V(0.1, -0.3, -0.36), V(0, -0.4, -1), V(0, 1, -0.3)); pos_mao("E", "punho", V(-0.1, -0.3, -0.36), V(0, -0.4, -1), V(0, 1, -0.3)); }
    if (t >= 36.2 && t < T_IMPACTO) { const k = smooth(36.2, 36.6, t); const tr = 0.005 * sw(t * 40) * smooth(37, 39, t);
      pos_mao("D", "reza", V(0.012, lerp(-0.4, -0.22, k) + tr, -0.25), V(-0.03, 0.55, -0.85), V(1, 0.08, 0.2));
      pos_mao("E", "reza", V(-0.012, lerp(-0.4, -0.22, k) + tr, -0.25), V(0.03, 0.55, -0.85), V(-1, 0.08, 0.2)); }
    if (cm.onde === "fundo") { const k = t - T_IMPACTO;
      pos_mao("D", "aberta", V(0.09 + 0.05 * sw(k * 9), -0.17 + 0.1 * sw(k * 7), -0.42), V(0.3 * sw(k * 5), 0.6, -1), V(0, 1, 0.3));
      pos_mao("E", "aberta", V(-0.09 + 0.05 * sw(k * 8), -0.2 + 0.1 * sw(k * 6 + 1), -0.42), V(-0.3 * sw(k * 6), 0.6, -1), V(0, 1, 0.3)); }
    if (cm.onde === "boia") {
      if (t > 42.3 && t < 46.1) { const k = smooth(42.3, 42.9, t), sac = 0.035 * sw(t * 18) * janela(43.0, 43.2, 45.4, 45.8, t), joga = smooth(45.75, 46.1, t);
        const m = pos_mao("D", "aberta", V(0.05 + sac + 0.2 * joga, lerp(-0.45, -0.1, k) + 0.15 * joga, -0.4 - 0.05 * joga), V(0.2, 1, -0.25), V(0.1, -0.25, 1));
        const ponta = V(-0.03, -0.005, -0.19).applyQuaternion(m.quaternion).add(m.position);
        siri.visible = joga < 0.95; mBase.makeBasis(V(-1, 0, 0), V(0, 0, 1), V(0, 1, 0)); siri.quaternion.setFromRotationMatrix(mBase).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0.25 * sw(t * 23), 0.3 * sw(t * 9), 0.2 * sw(t * 17)))); siri.scale.setScalar(0.62);
        siri.position.copy(ponta).sub(V(0.065, 0.012, 0.11).multiplyScalar(0.62).applyQuaternion(siri.quaternion));
        if (joga > 0) siri.position.add(V(0.8 * joga, 0.5 * joga, -0.6 * joga));
        pos_mao("E", "aberta", V(-0.1, -0.36 + 0.03 * sw(t * 2), -0.36), V(0, -0.3, -1), V(0, 1, -0.2)); }
      else if (t > 53.2 && t < 54.7) { const k = janela(53.2, 53.6, 54.3, 54.7, t);
        pos_mao("D", "aberta", V(0.08 + 0.03 * sw(t * 6), -0.3 - 0.12 * k, -0.3), V(0.1, -0.6, -1), V(0, 1, -0.3));
        pos_mao("E", "aberta", V(-0.08 - 0.03 * sw(t * 6), -0.3 - 0.12 * k, -0.3), V(-0.1, -0.6, -1), V(0, 1, -0.3)); }
      else if (t > 54.85 && t < 56.3) { const k = janela(54.85, 55.2, 55.9, 56.3, t);
        pos_mao("D", "aberta", V(0.07, lerp(-0.4, -0.19, k), lerp(-0.35, -0.55, k)), V(-0.15, 0.35, -1), V(0, 1, 0.3)); }
      else { const ph = t * 1.8;   // remando de leve
        pos_mao("D", "aberta", V(0.11 + 0.03 * sw(ph), -0.33 + 0.03 * sw(ph * 2), -0.36 + 0.06 * Math.cos(ph)), V(0.2, -0.25, -1), V(0, 1, -0.1));
        pos_mao("E", "aberta", V(-0.11 - 0.03 * sw(ph + 1), -0.33 + 0.03 * sw(ph * 2 + 1), -0.36 + 0.06 * Math.cos(ph + 1)), V(-0.2, -0.25, -1), V(0, 1, -0.1)); }
    }
  }
  // coco que cai na areia quando ele vê a onda
  const posCocoCai = () => { camera.updateMatrixWorld(); return camera.localToWorld(V(0.075, -0.28, -0.47)); };
  let cocoQueda = null;

  const FOCO = [[0, 9], [1.8, 9], [2.3, 0.55], [3.7, 0.55], [4.4, 14], [5.8, 4.5], [9.7, 3.5], [10.0, 30], [11.6, 12], [13.5, 4], [15.4, 4], [17.4, 300], [23.2, 200], [26.3, 2.6], [29.0, 2.6], [29.3, 4.5], [30.7, 12], [32.2, 1.5], [34.6, 1.8], [36.1, 80], [38.6, 30], [39.6, 4], [42.0, 4], [42.4, 0.6], [45.8, 0.6], [46.2, 3.5], [49.0, 3.6], [49.2, 4], [53.0, 1.2], [54.8, 2.8], [56.3, 3.6], [60, 3.6]];

  function quadro(t) {
    uTempo.value = t;
    // ---------- mar, onda, ambiente ----------
    const depois = t >= T_IMPACTO;
    const nv = depois ? NIVEL_ENCHENTE : nivelMar(t);
    mar.position.y = nv; matMar.uniforms.uTurvo.value = depois ? 0.55 : 0; matMar.uniforms.uEspuma.value = depois ? 0 : 1;
    matMar.side = depois ? THREE.DoubleSide : THREE.FrontSide;
    uMolhado.value = depois ? 9 : 0.12; uEnchente.value = depois ? 1 : 0;
    // a areia descoberta pelo mar fica molhada
    atualizaPeixes(t); vento(t);
    praia.visible = !depois; destrocos.visible = depois;
    // ---------- câmera ----------
    { const c0 = poseCamera(t); aplicaCamera(c0, camera); poseCida(t, camera.position); poseVend(t, camera.position, camera.position); }
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    const ca = poseCamera(Math.max(0, t - 1 / 120)); aplicaCamera(ca, camAnt);
    const debaixo = cm.onde === "fundo" && t > T_IMPACTO + 0.12;
    atualizaOnda(t);
    { const vis = onda.visible && ondaH(t) > 2; borrifo.visible = vis;
      if (vis) { const Hh = ondaH(t), zf = ondaZ(t), b = ondaBase(t), cu = ondaCurva(t); const mt = new THREE.Matrix4(), q = new THREE.Quaternion();
        camera.updateMatrixWorld(); camera.getWorldQuaternion(q);
        dadosB.forEach((d, i) => { const f = (d.f + t * d.v * 0.25) % 1; const y = b + Hh * (1.0 + 0.05 * cu) + f * Hh * 0.35 * (0.6 + d.s * 0.4); const z = zf + Hh * lerp(0.1, 0.55, cu) - f * 6 - 0.006 * d.x * d.x / 100;
          const pp = V(d.x, y, z); const dc = pp.distanceTo(camera.position); const s = (2 + d.s * 4) * (0.3 + f) * Hh / 20 * smooth(20, 45, dc); mt.compose(pp, q, V(s, s, s)); borrifo.setMatrixAt(i, mt); });
        borrifo.instanceMatrix.needsUpdate = true; } }
    // ---------- destroços boiando ----------
    if (depois) boiando.forEach((b, i) => { const dr = (t - T_IMPACTO) * 0.25; b.o.position.set(b.x + 0.4 * Math.sin(t * 0.3 + b.sem) + dr * 0.3, NIVEL_ENCHENTE - b.afunda + 0.07 * Math.sin(t * 1.5 + b.sem * 2) + 0.04 * Math.sin(t * 2.7 + b.sem), b.z + dr * 0.5);
      b.o.rotation.set(0.08 * Math.sin(t * 1.3 + b.sem) * b.gira + b.inc * 0.3, b.ry + 0.1 * t * (i % 2 ? 1 : -1) * b.gira, 0.08 * Math.sin(t * 1.7 + b.sem) * b.gira); });
    // sunga
    sunga.visible = t > 53.0; if (sunga.visible) { const k = t - 53; sunga.position.set(0.55 + 0.22 * k, NIVEL_ENCHENTE + 0.09 + 0.05 * Math.sin(t * 1.8), 35.7 - 0.16 * k); sunga.rotation.set(0.55 + 0.1 * Math.sin(t * 1.6), 0.2 + 0.15 * Math.sin(t * 0.4), 0.1 * Math.sin(t * 2.1)); sunga.scale.setScalar(1.3); }
    // ---------- pessoas ----------
    poseCida(t, camera.position);
    poseVend(t, camera.position, camera.position);
    poseFigurantes(t);
    atualizaMaos(t, cm);
    // coco caindo
    if (t > 19.62 && t < T_IMPACTO) { if (!cocoQueda) { const c = new THREE.Vector3(); cocoQueda = c; } const k = clamp((t - 19.62) / 0.45); const z0 = P_CADEIRA.z - 2.0; const ini = V(1.32, areiaY(z0) + 1.25, z0 - 0.38), fim = V(1.36, areiaY(z0 - 0.5) + 0.08, z0 - 0.5);
      cocoChao.visible = true; cocoChao.position.copy(ini.clone().lerp(fim, k * k)); cocoChao.position.y = lerp(ini.y, fim.y, k * k) + (k >= 1 ? 0 : 0); cocoChao.rotation.set(k * 2.4, 0, k * 1.1 + 0.4); cocoChao.scale.setScalar(0.85); } else cocoChao.visible = false;
    // ---------- debaixo d'água ----------
    fundoAgua.visible = debaixo; ceuM.visible = !debaixo;
    if (debaixo) {
      scene.fog.color.setRGB(0.04, 0.24, 0.26); scene.fog.density = 0.38; uNevoa.value.setRGB(0.04, 0.24, 0.26); uDens.value = 0.38;
      scene.background = scene.fog.color;
      fundoAgua.position.copy(camera.position); const k = t - T_IMPACTO;
      const mt = new THREE.Matrix4(), q = new THREE.Quaternion();
      dadosBl.forEach((b, i) => { const y = ((b.y + k * b.v + 2) % 4) - 2; const s = b.s * (1 + 0.2 * Math.sin(t * 20 + i)); mt.compose(V(b.x + 0.1 * Math.sin(t * 3 + b.f), y, b.z).applyAxisAngle(V(0, 1, 0), k * 1.5), q, V(s, s, s)); bolhas.setMatrixAt(i, mt); }); bolhas.instanceMatrix.needsUpdate = true;
      camera.getWorldQuaternion(q);
      for (let i = 0; i < 60; i++) { const a = i * 2.4 + k * 0.7, r = 0.5 + (i % 7) * 0.45; mt.compose(V(Math.cos(a) * r, Math.sin(i * 1.7 + k) * 1.5, Math.sin(a) * r), q, V(0.9 + (i % 3), 0.9 + (i % 3), 1)); turvo.setMatrixAt(i, mt); } turvo.instanceMatrix.needsUpdate = true;
      raios.forEach((m, i) => { m.position.set(-3 + i, 3, -2 - (i % 3)); m.rotation.set(0.2, i * 0.4, 0.25 + 0.1 * Math.sin(t + i)); m.material.opacity = 0.12 + 0.06 * Math.sin(t * 2 + i); });
      voando.forEach((v, i) => { const kk = clamp(k / 2.5); v.o.position.copy(v.a.clone().lerp(v.b, kk)).applyAxisAngle(V(0, 1, 0), k * 1.2); v.o.rotation.set(v.w.x * k, v.w.y * k, v.w.z * k); });
    } else {
      scene.fog.color.copy(COR_NEVOA); scene.fog.density = depois ? 0.0008 : 0.0005; uNevoa.value.copy(COR_NEVOA); uDens.value = scene.fog.density; scene.background = null;
    }
    // ---------- luz ----------
    solEm(camera.position.clone().addScaledVector(cm.dir, 14));
    renderer.toneMappingExposure = 1.15;
    // ---------- foco, pós ----------
    uDof.uFoco.value = chave(FOCO, t);
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.0022); }
    final.uniforms.uT.value = t;
    final.uniforms.uAgua.value = debaixo ? 1 : 0;
    final.uniforms.uBranco.value = smooth(39.15, 39.55, t) * (1 - smooth(39.6, 39.9, t)) * 0.92;
    final.uniforms.uMolhado.value = depois && !debaixo ? 0.9 * (1 - smooth(42.4, 45.5, t)) : 0;
    final.uniforms.uPreto.value = smooth(59.55, 59.95, t);
    // ---------- desenha ----------
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far;
    renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
