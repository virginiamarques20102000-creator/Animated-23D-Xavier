
  // ======================= CÂMERA (POV de quem está no fundo da cabine, à direita) =======================
  const cabeca = (p) => { p.raiz.updateMatrixWorld(true); return p.pesc.localToWorld(V(0, 0.15, 0.05)); };
  const ALVO = {
    porta: () => V(0, 1.2, -CD / 2), visor: () => V(PORTA_W / 2 + 0.14, 1.47, -CD / 2), sino: () => V(PORTA_W / 2 + 0.14, 1.0, -CD / 2), teto: () => V(0.1, CH, -0.1), grade: () => V(0.45, CH, -0.5),
    cida: () => cabeca(cida), vend: () => cabeca(vend), juve: () => cabeca(juve), mrb: () => cabeca(mrb), bomb: () => cabeca(bomb), fresta: () => V(0, 0.4, -CD / 2), chao: () => V(-0.1, 0, -0.2),
  };
  // [instante, alvo]: a câmera chicoteia para o alvo novo em ~0,3 s (pans grandes, câmera na mão)
  const OLHA = [[0, "porta"], [0.6, "mrb"], [4.5, "mrb"], [5.8, "visor"], [7.5, "teto"], [7.9, "cida"], [10.5, "visor"], [11.9, "teto"], [13.4, "juve"], [15.6, "teto"], [16.9, "juve"],
    [20.25, "mrb"], [23.25, "juve"], [27.9, "vend"], [30.35, "teto"], [31.2, "visor"], [32.4, "cida"], [33.1, "mrb"], [33.8, "fresta"], [34.4, "juve"], [39.4, "porta"], [40.6, "fresta"], [41.8, "juve"],
    [43.9, "sino"], [45.3, "juve"], [47.7, "mrb"], [49.6, "teto"], [50.9, "juve"], [52.8, "grade"], [54.4, "juve"], [56.4, "porta"], [57.3, "bomb"], [60.9, "bomb"], [62.6, "cida"], [63.6, "vend"], [65.5, "vend"]];
  const P_CAM = V(0.5, 1.64, 0.5);
  function posCam(t) {
    const p = P_CAM.clone();
    p.y -= 0.1 * Math.exp(-Math.max(0, t - T_TRANCO1) * 3) * (t > T_TRANCO1) * Math.min(1, (t - T_TRANCO1) * 12);
    p.y += 0.1 * naQueda(t);
    const chao = noChao(t, 39.2); p.y = lerp(p.y, 0.86, chao); p.x = lerp(p.x, 0.45, chao); p.z = lerp(p.z, 0.45, chao);
    const porta = janela(39.3, 40.1, 41.9, 42.7, t); p.lerp(V(0.12, 1.5, -0.42), porta);
    if (t > 42.7) p.lerp(V(0.42, 1.62, 0.38), smooth(42.0, 42.8, t));
    if (t > T_PORTA) p.z += 0.12 * smooth(T_PORTA, T_PORTA + 1, t);
    return p;
  }
  function dirCam(t, p) {
    let i = 0; while (i < OLHA.length - 2 && OLHA[i + 1][0] <= t) i++;
    const a = ALVO[OLHA[i][1]]().sub(p).normalize(); if (i === 0 && t < OLHA[1][0]) { const b = ALVO[OLHA[1][1]]().sub(p).normalize(); return a.lerp(b, inOutExpo(clamp(t / OLHA[1][0]))).normalize(); }
    const b = ALVO[OLHA[i + 1]?.[1] || OLHA[i][1]]().sub(p).normalize();
    const prev = i > 0 ? ALVO[OLHA[i - 1][1]]().sub(p).normalize() : a;
    const k = inOutExpo(clamp((t - OLHA[i][0]) / 0.32)); return prev.clone().lerp(a, k).normalize();
  }
  const tremor = (t) => 0.35 + 2.2 * tranco(t) + 1.4 * naQueda(t) + 0.6 * janela(7.45, 7.6, 12, 14, t) + 0.5 * janela(T_FREIO, T_FREIO + 0.1, 36, 38, t) + 0.8 * janela(39.4, 39.8, 41.8, 42.2, t);
  function poseCamera(t) {
    const p = posCam(t), eb = bocaDe("EU", t) * (0.4 + 0.6 * ((t > 10 && t < 14) || (t > 31 && t < 34.3) || t > 60.9 || (t > 39.4 && t < 42.1) ? 1 : 0)), s = tremor(t) + 1.2 * eb;
    const off = V(ruido(t, 0.7) * 0.02 + ruido(t + 9, 14) * 0.012 * s, ruido(t + 3, 0.6) * 0.02 + ruido(t + 5, 15) * 0.012 * s, ruido(t + 21, 0.5) * 0.015);
    const dir = dirCam(t, p).applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.45) * 0.05 + ruido(t + 11, 11) * 0.02 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.4) * 0.035 + ruido(t + 13, 10) * 0.018 * s);
    const roll = ruido(t + 7, 0.35) * 0.06 + ruido(t + 17, 9) * 0.035 * s + 0.25 * naQueda(t) * Math.sin(t * 3);
    const fov = 70 - 9 * eb - 6 * janela(57.0, 57.4, 60.6, 61, t);
    return { p: p.add(off), dir, fov, roll };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = 2 * Math.atan(Math.tan(cm.fov * D / 2) * 1.158) / D; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(66, W / H, 0.03, 200);
