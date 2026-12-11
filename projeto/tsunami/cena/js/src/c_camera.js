
  // ======================= CÂMERA (POV) =======================
  const dirDe = (yaw, pitch) => V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
  // [tempo, yaw°, pitch°, curva]  yaw 0 = olhando o mar (-z), 90 = direita (+x), 180 = terra. curva 1 = chicote
  const KEYS = [[0, -10, -5, 0], [1.4, -6, -7, 0], [2.3, -2, -14, 0], [3.7, -4, -9, 0], [4.9, 6, -4, 0], [5.6, 34, -6, 1], [9.4, 22, -4, 0], [9.95, -4, -6, 1],
    [11.0, -2, -11, 0], [11.5, -22, -14, 1], [12.2, -12, -9, 0], [15.3, -10, -7, 0], [15.6, -10, 2, 0], [16.4, -6, -5, 0], [17.4, -2, 1, 0], [18.6, 0, 3, 0],
    [19.35, -2, 9, 1], [20.4, -26, 9, 0], [21.7, 18, 8, 0], [22.9, 4, 5, 0], [23.25, 178, -6, 1], [24.3, 184, -4, 0], [24.6, 352, 4, 1], [25.7, 356, 6, 0],
    [26.05, 190, -4, 1], [26.4, 250, -6, 1], [28.7, 245, -5, 0], [29.2, 300, -2, 1], [30.5, 296, -3, 0], [30.85, 186, 10, 1], [31.9, 182, 18, 0], [32.3, 180, 52, 1],
    [33.4, 180, 44, 0], [34.3, 180, 10, 0], [34.7, 362, -62, 1], [35.9, 358, -58, 0], [36.25, 360, 22, 1], [37.2, 352, 32, 0], [38.1, 372, 42, 0], [38.9, 360, 66, 0], [39.55, 362, 80, 0],
    [42.0, 366, -4, 0], [42.4, 372, -14, 0], [45.8, 368, -12, 0], [46.3, 318, -3, 1], [48.7, 312, -2, 0], [49.1, 392, -4, 1], [52.9, 340, -5, 0], [53.25, 352, -58, 1], [54.5, 350, -50, 0],
    [54.85, 378, -12, 1], [56.1, 384, -10, 0], [56.45, 322, -3, 1], [60, 318, -2, 0]];
  function angulos(t) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const [t0, y0, p0] = KEYS[i], [t1, y1, p1, c] = KEYS[i + 1]; const u = clamp((t - t0) / (t1 - t0));
    const k = c ? inOutExpo(clamp((t - t0) / Math.min(0.34, t1 - t0))) : u * u * (3 - 2 * u);
    return { yaw: lerp(y0, y1, k) * D, pitch: lerp(p0, p1, k) * D };
  }
  // caminho da corrida até o posto
  const P_ESCADA = V(P_TORRE.x, 0, 28.7);
  const curvaCorrida = new THREE.CatmullRomCurve3([V(1.2, 0, -5.0), V(1.0, 0, 3.5), V(-1.0, 0, 12.5), V(-3.3, 0, 21.5), V(P_ESCADA.x, 0, P_ESCADA.z)]);
  const T_CORRE = [23.0, 32.0];
  const progCorrida = (t) => { const k = clamp((t - T_CORRE[0]) / (T_CORRE[1] - T_CORRE[0])); return 0.55 * k + 0.45 * k * k * (3 - 2 * k); };
  const EYE = 1.62, Y_PLAT = areiaY(P_TORRE.z) + ALT_PLAT;
  // onde a câmera boia depois da onda
  const posBoia = (t) => V(0.8 + 0.035 * (t - 42), NIVEL_ENCHENTE + 0.3, 36.6 + 0.04 * (t - 42));
  function cam(t) {
    let p, onde = "sentado", passo = 0;
    if (t < 15.55) { p = V(P_CADEIRA.x, P_CADEIRA.y + 0.86, P_CADEIRA.z + 0.05); p.y += 0.006 * Math.sin(t * 1.4); }
    else if (t < T_CORRE[0]) {
      onde = "pe"; const lev = smooth(15.55, 16.25, t); const anda = smooth(16.3, 18.3, t) - 0.18 * smooth(19.5, 20.3, t);
      const z = lerp(P_CADEIRA.z + 0.05, P_CADEIRA.z - 0.3, lev) - 1.8 * anda; p = V(P_CADEIRA.x, lerp(P_CADEIRA.y + 0.86, areiaY(z) + EYE, lev), z);
      passo = (t > 16.3 && t < 18.3) ? (t - 16.3) * 2.0 : 0;
    } else if (t < 32.15) {
      onde = "corre"; const k = progCorrida(t); const q = curvaCorrida.getPoint(k); p = V(q.x, areiaY(q.z) + EYE - 0.06, q.z);
      passo = (t - T_CORRE[0]) * 3.3;
    } else if (t < 34.6) {
      onde = "escada"; const k = smooth(32.2, 34.3, t); const sobe = k + 0.04 * Math.sin(k * Math.PI * 7);
      p = V(P_TORRE.x + 0.02 * Math.sin(t * 6), lerp(areiaY(P_ESCADA.z) + EYE, Y_PLAT + EYE - 0.25, clamp(sobe)), lerp(P_ESCADA.z, escadaZ(ALT_PLAT) - 0.3, k));
      const pisa = smooth(34.15, 34.6, t); p.z = lerp(p.z, 30.25, pisa); p.y = lerp(p.y, Y_PLAT + EYE, pisa);
    } else if (t < T_IMPACTO) { onde = "torre"; p = V(P_TORRE.x + 0.1 * smooth(36, 38, t), Y_PLAT + EYE, 30.25); p.y -= 0.12 * smooth(38.6, 39.4, t); }
    else if (t < 42.05) {
      onde = "fundo"; const k = (t - T_IMPACTO) / (42.05 - T_IMPACTO);
      const a = V(P_TORRE.x, Y_PLAT + EYE, 30.25), b = V(-3.0, 1.0, 33.4), c = V(-0.5, 1.5, 35.6), d = posBoia(42.05).add(V(0, -0.3, 0));
      const cur = new THREE.CatmullRomCurve3([a, b, c, d]); p = cur.getPoint(clamp(k * k * (3 - 2 * k) * 0.9 + k * 0.1));
    } else { onde = "boia"; p = posBoia(t); p.y += (0.12 * Math.sin(t * 1.7) + 0.05 * Math.sin(t * 3.1 + 1)) * (1 - 0.6 * janela(42.3, 42.8, 45.6, 46.1, t)); }
    let { yaw, pitch } = angulos(t);
    let dir = dirDe(yaw, pitch);
    const seg = (alvo, k) => { if (k <= 0) return; const d2 = alvo.clone().sub(p).normalize(); dir.lerp(d2, k).normalize(); };
    const cab = (pp) => { pp.raiz.updateMatrixWorld(true); return pp.pesc.localToWorld(V(0, 0.15, 0.05)); };
    const wV = janela(5.75, 6.2, 9.5, 9.9, t) * 0.9 + janela(26.35, 26.8, 28.6, 29.0, t) * 0.85 + janela(49.2, 49.7, 52.6, 53.1, t) * 0.85, wC = janela(12.2, 12.7, 16.9, 17.6, t) * 0.75 + janela(46.4, 46.8, 48.5, 48.9, t) * 0.85 + janela(56.5, 57.0, 60.5, 61, t) * 0.85;
    seg(cab(vend), janela(5.75, 6.2, 9.5, 9.9, t) * 0.9 + janela(26.35, 26.8, 28.6, 29.0, t) * 0.85 + janela(29.25, 29.7, 30.4, 30.8, t) * 0.8 + janela(49.2, 49.7, 52.6, 53.1, t) * 0.85);
    seg(cab(cida), janela(12.2, 12.7, 16.9, 17.6, t) * 0.75 + janela(34.75, 35.1, 35.8, 36.1, t) * 0.8 + janela(46.4, 46.8, 48.5, 48.9, t) * 0.85 + janela(56.5, 57.0, 60.5, 61, t) * 0.85);
    seg(sunga.position.clone(), janela(54.9, 55.3, 56.0, 56.3, t) * 0.8);
    // corrida: a direção do caminho manda no yaw quando olha para frente
    let fov = 66 - 16 * Math.min(1, wV + wC) - 10 * janela(19.3, 19.8, 22.6, 23.1, t) + 4 * janela(36.1, 36.6, 39.0, 39.6, t) + 6 * (onde === "fundo");
    let roll = 0;
    if (onde === "fundo") { const k = t - T_IMPACTO; dir = dirDe(yaw + k * 3.8 + Math.sin(k * 5) * 0.8, Math.sin(k * 2.7) * 1.1 - 0.2); roll = k * 2.6 + Math.sin(k * 4) * 0.6; }
    return { p, dir, fov, onde, passo, roll };
  }
  const tremor = (t) => {
    let s = 0;
    s += 0.5 * janela(19.3, 19.5, 22.8, 23.0, t) + 0.8 * janela(23.0, 23.3, 32.0, 32.2, t);
    s += 0.35 * janela(32.2, 32.4, 34.4, 34.6, t);
    s += smooth(36.0, 39.5, t) * (t < T_IMPACTO) * 1.6;
    s += 2.5 * Math.exp(-Math.max(0, t - T_IMPACTO) * 2) * (t > T_IMPACTO);
    s += 0.15 * (t > 42) ;
    return s;
  };
  function poseCamera(t) {
    const c = cam(t), eb = bocaDe("EU", t) * ((t > 19.9 && t < 40) || t > 42 ? 1 : 0.25), s = tremor(t) + 0.9 * eb, mao = 0.022;
    let bx = 0, by = 0;
    if (c.passo > 0) { const ph = c.passo * Math.PI; const corre = c.onde === "corre" ? 1 : 0.4; by = -Math.abs(Math.sin(ph)) * 0.06 * corre; bx = Math.sin(ph) * 0.035 * corre; }
    const off = V(bx + ruido(t, 0.7) * mao + ruido(t + 9, 14) * 0.02 * s, by + ruido(t + 3, 0.6) * mao + ruido(t + 5, 15) * 0.02 * s, 0);
    const dir = c.dir.clone().applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.45) * 0.035 + ruido(t + 11, 11) * 0.016 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.4) * 0.025 + ruido(t + 13, 10) * 0.014 * s);
    return { p: c.p.clone().add(off), dir, fov: c.fov - 7 * eb, roll: c.roll + ruido(t + 7, 0.35) * 0.05 + ruido(t + 17, 9) * 0.03 * s + bx * 0.9, onde: c.onde, passo: c.passo };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = 2 * Math.atan(Math.tan(cm.fov * D / 2) * 1.158) / D; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(66, W / H, 0.05, 6000);
