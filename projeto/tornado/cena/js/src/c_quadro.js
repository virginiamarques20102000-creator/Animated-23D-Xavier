
  // ---------- pernas dele (aparecem quando senta no vaso) ----------
  const pernas = new THREE.Group(); scene.add(pernas);
  { const jeans = new THREE.MeshPhysicalMaterial({ color: "#3b4f6e", roughness: 0.9, sheen: 0.5, sheenColor: new THREE.Color("#8aa0c0") });
    const tenis = std("#e8e6e0", 0.6);
    for (const s of [-1, 1]) {
      const cx = new THREE.Mesh(new THREE.CapsuleGeometry(0.085, 0.42, 6, 18), jeans); cx.rotation.x = Math.PI / 2 - 0.12; cx.position.set(0.12 * s, 0.5, 7.72); pernas.add(cx);
      const ca = new THREE.Mesh(new THREE.CapsuleGeometry(0.065, 0.38, 6, 16), jeans); ca.position.set(0.13 * s, 0.25, 7.47); ca.rotation.x = 0.12; pernas.add(ca);
      const te = new THREE.Mesh(new RoundedBoxGeometry(0.11, 0.09, 0.28, 3, 0.035), tenis); te.position.set(0.13 * s, 0.05, 7.4); pernas.add(te); }
    sombras(pernas); }

  // ---------- pós: bloom leve, tone mapping (AgX), depois borrão de movimento, aberração, vinheta e grão ----------
  const rtPrinc = new THREE.WebGLRenderTarget(W * PR, H * PR, { type: THREE.HalfFloatType, samples: 4 });
  const composer = new EffectComposer(renderer, rtPrinc); composer.setPixelRatio(PR); composer.setSize(W, H);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.16, 0.45, 0.95); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0 }, uVin: { value: 1.0 }, uRes: { value: new THREE.Vector2(W * PR, H * PR) } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur, uRes; uniform float uT,uAb,uVin; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=vUv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        c = mix(c, c*c*(3.-2.*c), 0.35);   // um pouco de contraste
        vec2 q=vUv-.5; q.x*=0.6; c*=mix(1., smoothstep(.78,.2,length(q)), .32*uVin);
        float g=h(floor(vUv*uRes)+fract(uT*7.)*91.)-.5; c+=g*0.028;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);
  const ePreto = document.getElementById("preto");

  // helpers das mãos
  const tmpX = V(0, 0, 0), tmpY = V(0, 0, 0), tmpZ = V(0, 0, 0);
  function segura(b, ombro, C, dedos, cima, pose, off) {
    tmpZ.copy(dedos).normalize().negate(); tmpY.copy(cima).addScaledVector(tmpZ, -cima.dot(tmpZ)).normalize(); tmpX.crossVectors(tmpY, tmpZ).normalize();
    const punho = C.clone().addScaledVector(tmpX, -off.x).addScaledVector(tmpY, -off.y).addScaledVector(tmpZ, -off.z);
    b.set(ombro, punho, cima, pose, 0, tmpZ.clone());
  }
  // set com antebraço explícito
  for (const b of [bE, bD]) { const s0 = b.set.bind(b); b.set = function (ombro, punho, cima, pose = "aberta", gira = 0, zaFix = null) {
    if (!zaFix) return s0(ombro, punho, cima, pose, gira);
    const om = punho.clone().addScaledVector(zaFix, 0.5); s0(om, punho, cima, pose, gira);
    // a manga vai do punho até o ombro de verdade
    const za = ombro.clone().sub(punho).normalize(); const fim = punho.clone().addScaledVector(zaFix, 0.09); const L = ombro.distanceTo(fim);
    const mg = this.g.children[0]; mg.position.copy(fim); mg.quaternion.setFromUnitVectors(V(0, 1, 0), ombro.clone().sub(fim).normalize()); mg.scale.set(1, L, 1);
  }; }

  // ---------- quadro ----------
  const corNevoaT = new THREE.Color("#7f877f"), corNevoaC = new THREE.Color("#b9c8d6");
  function quadro(t) {
    t = clamp(t, 0, DUR);
    const F = forca(t), calma = smooth(52.8, 56.0, t), tp = posTornado(t), esc = smooth(22, 42, t) * (1 - calma);
    ceuMat.uniforms.uT.value = t; ceuMat.uniforms.uCalma.value = calma; ceuMat.uniforms.uTor.value.copy(tp); ceuMat.uniforms.uEsc.value = esc;
    // luz geral
    const dentroCasa = (t > 34.6 && t < 41.6);
    scene.environment = calma > 0.55 ? envCalmo : envTempestade;
    scene.environmentIntensity = (calma > 0.55 ? lerp(0.5, 1.0, calma) : lerp(0.95, 0.6, esc)) * (dentroCasa ? 0.32 : 1);
    hemi.intensity = lerp(0.55, 0.35, calma) * (1 - 0.35 * esc) * (dentroCasa ? 0.4 : 1);
    sol.intensity = lerp(1.1 * (1 - 0.5 * esc), 2.3, calma); sol.color.set("#e9eee2").lerp(new THREE.Color("#fff1dc"), calma);
    sol.position.set(lerp(-40, 50, calma), 90, lerp(30, 40, calma));
    scene.fog.density = lerp(0.0065 + 0.004 * esc, 0.0016, calma); scene.fog.color.copy(corNevoaT).multiplyScalar(1 - 0.3 * esc).lerp(corNevoaC, calma);
    renderer.toneMappingExposure = lerp(1.2 + 0.25 * esc, 0.85, calma);
    // tornado
    const aT = 1 - smooth(53, 57, t);
    torMat.uniforms.uC.value.copy(tp); torMat.uniforms.uT.value = t; torMat.uniforms.uA.value = aT; torMat.uniforms.uLuz.value = 1 - 0.3 * esc;
    torMat.uniforms.uNevoa.value.copy(scene.fog.color); torMat.uniforms.uDens.value = scene.fog.density;
    torProxy.position.copy(tp).setY(0); torComp.position.copy(torProxy.position); torComp.visible = aT > 0.005;
    // vento: árvores, grama
    uVento.value = F; uTv.value = t;
    arvores.forEach((a) => { a.g.rotation.z = (0.02 + 0.09 * F) * Math.sin(t * (1.5 + 2.5 * F) + a.f) + 0.07 * F; a.g.rotation.x = 0.03 * F * Math.sin(t * 2.3 + a.f); a.copa.rotation.y = 0.15 * F * Math.sin(t * 3.1 + a.f); });
    // calcinhas no varal, depois voando
    calcinhas.forEach((c, i) => { const k = t - (11.6 + i * 0.12), p = c.m.geometry.attributes.position, amp = 0.03 + 0.08 * F;
      for (let j = 0; j < p.count; j++) { const x = c.base[j * 3], y = c.base[j * 3 + 1]; const solto = k < 0 ? (0.265 - y) / 0.53 : 1; p.setZ(j, Math.sin(x * 9 + t * 13 + c.f + y * 6) * amp * solto + Math.sin(y * 7 + t * 9) * amp * 0.5 * solto); }
      p.needsUpdate = true; c.m.geometry.computeVertexNormals();
      if (k < 0) { c.m.position.set(c.x0, 1.735, -5.5); c.m.rotation.set(0.35 * Math.sin(t * 4 + c.f) * (0.3 + F), 0, 0.08 * Math.sin(t * 3 + c.f)); }
      else { c.m.position.set(c.x0 - 3 * k - 0.3 * k * k + Math.sin(k * 3 + c.f) * 1.2, 1.73 + 2.2 * k + 0.2 * k * k, -5.5 - 1.5 * k + Math.cos(k * 2.5 + c.f) * 1.2); c.m.rotation.set(k * 4 + c.f, k * 3, k * 5); }
      c.m.visible = k < 6; prendedores[i].visible = k < 0; });
    // vaca voando (15–19) e o bezerro caindo no banheiro (55,4)
    { const vis1 = t > 14.6 && t < 19.4, vis2 = t > 55.3;
      vaca.visible = vis1 || vis2;
      if (vis1) { vaca.scale.setScalar(1.0); vaca.position.copy(trajVaca(t)); vaca.rotation.set(t * 1.3, t * 0.9, t * 2.1); vq.pernas.forEach((g, i) => g.rotation.z = 0.7 * Math.sin(t * 14 + i * 1.7)); vq.rabo.rotation.z = -0.4 + 0.8 * Math.sin(t * 12); }
      if (vis2) { const k = clamp((t - 55.4) / 0.6); vaca.position.copy(posVacaCai(t)); const pousou = t > 56.0;
        const ach = pousou ? Math.exp(-(t - 56) * 8) : 0; vaca.scale.set(0.5 * (1 + 0.1 * ach), 0.5 * (1 - 0.16 * ach), 0.5 * (1 + 0.1 * ach));
        vaca.rotation.set(0, -Math.PI / 2 + 0.35 + 0.2 * (1 - k), 0.3 * (1 - k) + (pousou ? 0.04 * Math.sin(t * 1.5) - 0.06 * smooth(56.3, 56.5, t) * (1 - smooth(57.1, 57.4, t)) : 0));
        vq.pernas.forEach((g, i) => g.rotation.z = pousou ? 0 : 0.7 * Math.sin(t * 16 + i)); vq.rabo.rotation.z = -0.3 + 0.3 * Math.sin(t * 3); } }
    // Dona Neide: na janela, depois voando na cadeira de balanço
    { if (t < 30) { neide.visible = t > 7.5; poseNeide(false); neide.position.set(11.9, 0.38, -1.6); neide.rotation.set(0, -Math.PI / 2, 0); cadeira.visible = false;
        const b0 = nq.bracos[0], b1 = nq.bracos[1]; b1.omb.rotation.set(-2.2 + 0.35 * Math.sin(t * 8), 0, -0.25); b1.cot.rotation.x = -0.7; b0.omb.rotation.set(-0.25, 0, 0.12); b0.cot.rotation.x = -0.4;
        nq.cab.rotation.set(0.04 * Math.sin(t * 2), 0.12 * Math.sin(t * 1.4), 0); }
      else if (t > 45.6 && t < 51.2) { neide.visible = cadeira.visible = true; poseNeide(true); const p = trajNeide(t); cadeira.position.copy(p); cadeira.rotation.set(0.25 * Math.sin(t * 3), Math.PI / 2 + 0.3 * Math.sin(t * 1.3), 0.3 * Math.sin(t * 2.2));
        neide.position.copy(p).add(V(0, 0.47, 0)); neide.rotation.copy(cadeira.rotation);
        nq.bracos.forEach((b, i) => { b.omb.rotation.set(-0.9 + 0.3 * Math.sin(t * 14 + i), 0, 0.3 * b.s); b.cot.rotation.x = -1.0 + 0.3 * Math.sin(t * 11 + i); }); nq.cab.rotation.set(0.1 * Math.sin(t * 6), 0.2 * Math.sin(t * 3), 0); }
      else { neide.visible = cadeira.visible = false; } }
    // destroços
    destrocos.forEach((d, i) => { const a = d.a + t * d.w * (0.6 + F);
      let c, r = d.r, h = d.h;
      if (d.perto) { c = t > 41.4 ? V(0, 0, 7) : V(-4, 0, -12); r = 5 + (d.r % 10); h = t > 41.4 ? 5 + (d.h % 12) : 2 + (d.h % 8); }
      else c = tp;
      d.m.visible = d.perto ? (t > 19 && t < 53.2) : t < 54;
      d.m.position.set(c.x + Math.cos(a) * r, h + Math.sin(t * 1.3 + i) * 1.5, c.z + Math.sin(a) * r); d.m.rotation.set(t * d.sp.x, t * d.sp.y, t * d.sp.z); });
    { const k = clamp((t - 23.2) / 1.6); lixeira.visible = k > 0 && k < 1; lixeira.position.set(lerp(18, -14, k), 1.4 + 3 * Math.sin(k * Math.PI), lerp(-6, -4, k)); lixeira.rotation.set(k * 9, k * 4, k * 7);
      const k2 = clamp((t - 27.6) / 2.2); cadPlast.visible = k2 > 0 && k2 < 1; cadPlast.position.set(lerp(-20, 22, k2), 5 + 4 * Math.sin(k2 * Math.PI), lerp(-14, -10, k2)); cadPlast.rotation.set(k2 * 6, k2 * 8, k2 * 3); }
    { const k = clamp((t - 41.6) / 2.4); teto.visible = k < 1; teto.position.set(-3 * k * k, 14 * k * k + 0.05 * smooth(41.0, 41.6, t) * Math.sin(t * 40), -8 * k * k); teto.rotation.set(-1.2 * k, 0.8 * k, 0.6 * k); }
    portaB.rotation.y = -1.5 * (1 - smooth(36.45, 36.75, t));
    const dentro = t > 34.6 && t < 41.8;
    const pisca = t > 37 && t < 41.6 ? (Math.sin(t * 29) + Math.sin(t * 11.3) > -1.1 ? 1 : 0.15) : 1;
    lampadaB.intensity = t > 34 && t < 41.7 ? 5 * pisca : 0; lampVis.material.emissiveIntensity = 3 * pisca; luzCorr.intensity = t > 33.5 && t < 41.7 ? 2.5 : 0;
    pernas.visible = t > 36.7 && t < 59.9;
    // câmera
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    aplicaCamera(poseCamera(Math.max(0, t - 1 / 60)), camAnt);
    const pAnt = camAnt.position.clone().add(camAnt.getWorldDirection(V(0, 0, 0)).multiplyScalar(10)).project(camera);
    final.uniforms.uBlur.value.set(clamp(-pAnt.x * 0.5, -0.1, 0.1), clamp(-pAnt.y * 0.5, -0.1, 0.1));
    final.uniforms.uT.value = t; final.uniforms.uAb.value = 0.002 + 0.006 * clamp(tremor(t) * 0.5); final.uniforms.uVin.value = dentro ? 1.2 : 1.0;
    // chuva e poeira
    const cp = camera.position;
    { const k = smooth(6, 14, t) * (1 - smooth(52.5, 54.5, t)) * (0.45 + 0.55 * F), coberto = t > 34.6 && t < 41.6 && cp.z > 0.3;
      const n = coberto ? 0 : Math.floor(NC * k); chuvaGeo.setDrawRange(0, n * 2); chuva.visible = n > 0;
      const vx = 2 + 9 * F, vy = 11, S = 22, Hh = 14;
      for (let i = 0; i < n; i++) { const x = ((chuvaBase[i * 3] * S + t * vx - cp.x) % S + S) % S - S / 2 + cp.x, z = ((chuvaBase[i * 3 + 2] * S + t * vx * 0.3 - cp.z) % S + S) % S - S / 2 + cp.z;
        const y = ((chuvaBase[i * 3 + 1] * Hh - t * vy - cp.y) % Hh + Hh) % Hh - Hh * 0.35 + cp.y; const o = i * 6;
        chuvaPos[o] = x; chuvaPos[o + 1] = y; chuvaPos[o + 2] = z; chuvaPos[o + 3] = x - vx * 0.04; chuvaPos[o + 4] = y + vy * 0.04; chuvaPos[o + 5] = z - vx * 0.012; }
      chuvaGeo.attributes.position.needsUpdate = true; }
    { const vel = 2 + 10 * F; for (let i = 0; i < NP; i++) { const S = 16; let x = pBase[i * 3] * S + t * vel, y = pBase[i * 3 + 1] * 8 + Math.sin(t * 2 + i) * 0.4, z = pBase[i * 3 + 2] * S + t * vel * 0.3;
      pPos[i * 3] = ((x - cp.x + S * 20) % S) - S / 2 + cp.x; pPos[i * 3 + 1] = ((y - cp.y + 80) % 8) - 4 + cp.y; pPos[i * 3 + 2] = ((z - cp.z + S * 20) % S) - S / 2 + cp.z; }
      pGeo.attributes.position.needsUpdate = true; particulas.material.opacity = 0.6 * F * (dentro && t < 41.6 ? 0.2 : 1); }
    // mãos
    bE.g.visible = bD.g.visible = caneca.visible = celular.visible = canecaMundo.visible = false;
    const OD = V(0.3, -0.62, 0.12), OE = V(-0.3, -0.62, 0.12);
    if (t < 5.25) { const gole = smooth(1.0, 1.5, t) * (1 - smooth(2.4, 2.9, t)); const C = V(lerp(0.1, 0.03, gole), lerp(-0.2, -0.07, gole), lerp(-0.36, -0.25, gole));
      const treme = 0.25 * Math.sin(t * 7) * smooth(4.5, 4.8, t);
      caneca.visible = true; caneca.position.copy(C); caneca.rotation.set(-0.5 * gole, 0.4, treme * 0.6);
      segura(bD, OD, C, V(-0.35, 0, -1).applyAxisAngle(V(0, 0, 1), treme * 0.6), V(1, 0.1 - 0.5 * gole, 0.2), "caneca", V(0, -0.056, -0.098)); }
    if (t >= 5.25 && t < 7) { canecaMundo.visible = t < 5.62; const k = clamp((t - 5.25) / 0.37); canecaMundo.position.set(0.62, lerp(1.3, 0.22, k * k), -1.6 - 0.2 * k); canecaMundo.rotation.set(k * 5, 0, k * 3); }
    cacos.forEach((m) => { const k = t - 5.62; m.visible = k > 0 && t < 33.9; if (!m.visible) return; const kk = Math.min(k, 0.45); m.position.set(0.62 + m.userData.v.x * kk, Math.max(0.17, 0.17 + m.userData.v.y * kk - 4.9 * kk * kk), -1.8 + m.userData.v.z * kk); m.rotation.set(kk * 9, kk * 7, 0); });
    if (t >= 4.6 && t < 8.6) { const ab = smooth(5.6, 6.0, t) * (1 - smooth(8.1, 8.5, t)); if (ab > 0.01) { const tr = 0.01 * Math.sin(t * 31);
      bE.set(OE, V(-0.17, lerp(-0.6, -0.2, ab) + tr, lerp(-0.3, -0.4, ab)), V(0.2, 0, 1), "aberta", 0, V(0.25, -1, 0.4).normalize());
      bD.set(OD, V(0.17, lerp(-0.6, -0.2, ab) - tr, lerp(-0.3, -0.4, ab)), V(-0.2, 0, 1), "aberta", 0, V(-0.25, -1, 0.4).normalize()); } }
    if (t >= 11.7 && t < 14.6) { const ap = smooth(12.0, 12.4, t) * (1 - smooth(14.2, 14.6, t)); bD.set(OD, V(0.15, lerp(-0.6, -0.12, ap), lerp(-0.3, -0.45, ap)), V(0, 0.4, 1), "aberta", 0, V(0.1, -0.6, 1).normalize()); }
    if (t >= 19.2 && t < 33.9) { const sob = smooth(19.25, 19.7, t) * (1 - smooth(33.4, 33.85, t)); const C = V(-0.065, lerp(-0.62, -0.13, sob), lerp(-0.3, -0.34, sob));
      celular.visible = true; celular.position.copy(C); celular.rotation.set(0.22, 0.12, 0.05 + 0.04 * Math.sin(t * 9) * F);
      const qx = V(1, 0, 0).applyEuler(celular.rotation), qz = V(0, 0, 1).applyEuler(celular.rotation);
      segura(bE, OE, C.clone().addScaledVector(qx, -0.01), qx.clone().add(V(0, 0.25, 0)), qz.clone().negate(), "celular", V(0, -0.02, -0.07));
      const reza = smooth(27.6, 28.0, t) * (1 - smooth(29.6, 30.0, t)); if (reza > 0.01) bD.set(OD, V(0.07, lerp(-0.62, -0.24, reza), lerp(-0.3, -0.33, reza)), V(1, 0, 0.25), "reza", 0, V(0.15, -1, 0.15).normalize()); }
    if (t >= 34.15 && t < 36.1) { const s = Math.sin((t - 34.15) * 3.3 * Math.PI); bD.set(OD, V(0.2, -0.42 + 0.08 * s, -0.28 - 0.12 * s), V(0.3, 1, 0.3), "punho"); bE.set(OE, V(-0.2, -0.42 - 0.08 * s, -0.28 + 0.12 * s), V(-0.3, 1, 0.3), "punho"); }
    if (t >= 36.3 && t < 36.85) { const em = smooth(36.35, 36.7, t); bD.set(OD, V(lerp(0.3, 0.12, em), -0.22, lerp(-0.3, -0.5, em)), V(0, 0.1, 1), "aberta", 0, V(0.2, -0.7, 0.7).normalize()); }
    if (t >= 37.0 && t < 55.4) { const tr = 0.006 * Math.sin(t * 27) * (t < 53 ? 1 : 0.3); const up = smooth(41.8, 42.2, t) * (1 - smooth(44.6, 45.2, t));
      bD.set(OD, V(0.15, -0.5 + tr + 0.28 * up, -0.34), V(0, 1, 0.3 + 0.7 * up), "aberta", 0, V(0.15, 0.3 - 0.9 * up, 1).normalize()); bE.set(OE, V(-0.15, -0.5 - tr + 0.28 * up, -0.34), V(0, 1, 0.3 + 0.7 * up), "aberta", 0, V(-0.15, 0.3 - 0.9 * up, 1).normalize()); }
    if (t >= 55.4) { const sus = smooth(55.95, 56.15, t), tr = 0.008 * Math.sin(t * 33);
      bD.set(OD, V(0.16, lerp(-0.5, -0.16, sus) + tr, lerp(-0.34, -0.42, sus)), V(-0.2, 0.3, 1), "aberta", 0, V(-0.2, -1, 0.35).normalize()); bE.set(OE, V(-0.16, lerp(-0.5, -0.16, sus) - tr, lerp(-0.34, -0.42, sus)), V(0.2, 0.3, 1), "aberta", 0, V(0.2, -1, 0.35).normalize()); }
    ePreto.style.opacity = t >= T.preto ? 1 : 0;
    // tornado em baixa resolução -> textura usada pelo proxy na cena
    renderer.setRenderTarget(rtTor); renderer.setClearColor(0x000000, 0); renderer.clear();
    if (torComp.visible) renderer.render(torCena, camera);
    renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
