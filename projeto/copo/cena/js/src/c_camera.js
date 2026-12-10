
  // ======================= COPO, TIO, CORPO DA FORMIGA E CÂMERA =======================
  const dirDe = (yaw, pitch) => V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
  const _m = new THREE.Matrix4();
  const qDe = (up, fwd) => { const u = up.clone().normalize(), z = fwd.clone().negate(); z.addScaledVector(u, -z.dot(u)).normalize(); const x = V(0, 0, 0).crossVectors(u, z).normalize(); return new THREE.Quaternion().setFromRotationMatrix(_m.makeBasis(x, u, z)); };
  const slerp = (a, b, k) => a.clone().slerp(b, clamp(k));
  const rotX = (v, a) => V(v.x, v.y * Math.cos(a) - v.z * Math.sin(a), v.y * Math.sin(a) + v.z * Math.cos(a));
  const curva = (pts, k) => new THREE.CatmullRomCurve3(pts).getPointAt(clamp(k));

  // ---------- copo: posição e inclinação ----------
  const G1 = V(0, 190, 175), RL = V(0, ALT, R_EXT - 1), MC = HM.clone().add(V(0, -1, -13));
  const posBeber = (th) => MC.clone().sub(rotX(RL, th));
  function copoPose(t) {
    let p = V(0, 0, 0), th = 0;
    if (t >= 20.4) { const k = smooth(20.4, 21.6, t); p = V(0, 0, 0).lerp(G1, k); p.y += 25 * Math.sin(k * Math.PI); }
    if (t >= 21.6 && t < 30) { p = G1.clone().add(V(3 * ruido(t, 0.4), 2.5 * ruido(t + 4, 0.5), 2 * ruido(t + 8, 0.45))); th = 0.03 * ruido(t + 2, 0.5); }
    if (t >= 30) {
      const th1 = t < 34.5 ? 0.95 * smooth(30, 34.5, t) : t < 37.6 ? lerp(0.95, 1.2, smooth(34.5, 37.6, t)) : lerp(1.2, 1.32, smooth(37.6, 39.4, t));
      const k = smooth(30, 33.2, t); th = th1; p = G1.clone().lerp(posBeber(th1), k);
      if (t > 39.8) { const k2 = smooth(39.8, 41.8, t); th = lerp(th1, 0, k2); p = posBeber(th1).lerp(G1, k2); }
      if (t > 41.8) { const k3 = smooth(41.8, 44.4, t); th = 0; p = G1.clone().lerp(G_MESA2, k3); p.y += 20 * Math.sin(k3 * Math.PI); }
    }
    return { p, th };
  }
  function nivel(t, cp) {
    const bebeu = smooth(37.8, 40.2, t), loc = lerp(NIVEL0, 44, bebeu);
    const k = smooth(0.05, 1.15, cp.th);
    return lerp(cp.p.y + loc * Math.cos(cp.th), MC.y + 1.2, t < 41 ? k : 0);
  }
  // ponto flutuando na superfície: (x,z) no referencial do copo
  function flutua(x, z, cp, L) { const c = Math.cos(cp.th), s = Math.sin(cp.th); const yl = (L - cp.p.y + z * s) / c; return cp.p.clone().add(rotX(V(x, yl, z), cp.th)); }
  // cubos de gelo: posições no plano do copo ao longo do tempo
  const GELO = [
    (t) => { const sl = smooth(30.5, 37.4, t), volta = smooth(40, 42.5, t); return { x: lerp(lerp(-6, -1, sl), -4, volta), z: lerp(lerp(6, R_INT - 12.2, sl), 4, volta) + 1.2 * Math.sin(t * 0.7) }; },
    (t) => { const sl = smooth(30.2, 37.0, t), volta = smooth(40, 42.5, t); return { x: lerp(16, 14, sl) + 1.5 * Math.sin(t * 0.5), z: lerp(lerp(2, 19, sl), -6, volta) }; },
    (t) => { const sl = smooth(30.4, 37.2, t), volta = smooth(40, 42.5, t); return { x: lerp(-20, -15, sl) + 1.2 * Math.sin(t * 0.6 + 2), z: lerp(lerp(-12, 18, sl), 10, volta) }; },
  ];
  function geloPose(i, t, cp, L) {
    const g = GELO[i](t), p = flutua(g.x, g.z, cp, L); p.y = L + 3.5 + 0.6 * Math.sin(t * 2.1 + i * 2) + (t > 9.0 && t < 10.5 ? 1.5 * Math.exp(-(t - 9.0) * 3) * Math.sin((t - 9.0) * 14) : 0);
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.06 * Math.sin(t * 1.7 + i), 0.5 + i * 1.3 + 0.15 * Math.sin(t * 0.3 + i), 0.06 * Math.sin(t * 1.3 + i * 3)));
    return { p, q };
  }

  // ---------- cabeça do Tio ----------
  function cabecaPose(t) {
    let rx = -0.12, ry = 0;
    rx += -0.06 * janela(21.3, 21.7, 26.8, 27.4, t);                              // olha o copo
    ry += 0.42 * janela(24.2, 24.6, 26.4, 26.9, t);                               // vira pra Tia
    rx += 0.16 * janela(30.5, 33.0, 39.6, 41.0, t);                               // inclina pra trás pra beber
    const tos = bocaDe("TIO", t) * janela(46.95, 47.05, 49.6, 49.8, t);
    rx += -0.22 * tos;                                                            // tosse: joga a cabeça pra frente
    rx += -0.48 * smooth(49.6, 50.8, t);                                          // olha a formiga na mesa
    ry += -0.1 * smooth(49.6, 50.8, t);
    const p = HM.clone().add(V(0, 0, -14 * tos)).add(V(2 * ruido(t, 0.3), 2 * ruido(t + 3, 0.35), 0));
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rx + 0.02 * ruido(t + 9, 0.4), ry + 0.03 * ruido(t + 5, 0.3), 0.02 * ruido(t + 1, 0.25), "YXZ"));
    return { p, q };
  }
  function jawDe(t) {
    const fala = bocaDe("TIO", t), tos = janela(46.95, 47.05, 49.6, 49.8, t);
    return 0.02 + 0.17 * fala * (1 - tos) + 0.13 * janela(30.5, 33, 39.4, 40.0, t) + 0.36 * fala * tos + 0.08 * janela(51.4, 51.6, 55.0, 55.4, t);
  }
  const cabMundo = (pl, hp) => pl.clone().applyQuaternion(hp.q).add(hp.p);

  // ---------- corpo da formiga (referencial: y = normal da superfície, -z = frente) ----------
  const UPm = V(0, 1, 0);
  const qMesa = qDe(UPm, V(0, 0, 1)), qParede = qDe(V(0, 0, -1), V(0, 1, 0));
  const P_A0 = V(16, 0, -176), P_A1 = V(0, 0, -R_EXT - 3.2);
  const T_BOCA = 39.5, T_TOSSE = 47.2, T_POUSA = 48.65;
  function giro(k, voltas, eixo) { return new THREE.Quaternion().setFromAxisAngle(eixo.clone().normalize(), voltas * Math.PI * 2 * k); }
  function corpoEu(t) {
    const cp = copoPose(t), L = nivel(t, cp);
    let p, q, s = 0, agita = 0, nado = 0, ergue = 0, onde = "mesa";
    if (t < 5.2) {
      const k = clamp((t - 0.45) / (5.2 - 0.45)), kk = k < 0.08 ? k * k / 0.16 : k - 0.04;
      const c = (u) => V(lerp(P_A0.x, P_A1.x, u) + 6 * Math.sin(u * 5), 0, lerp(P_A0.z, P_A1.z, u));
      p = c(clamp(kk / 0.96)); const f = c(clamp(kk / 0.96 + 0.02)).sub(c(clamp(kk / 0.96))); if (f.lengthSq() < 1e-8) f.set(0, 0, 1);
      q = qDe(UPm, f); s = P_A0.distanceTo(P_A1) * kk / 0.96;
    } else if (t < 7.45) {
      const kt = smooth(5.2, 5.6, t), h = t < 5.6 ? lerp(0, 3, kt) : lerp(3, ALT - 2.5, (t - 5.6) / (7.45 - 5.6));
      p = V(0.6 * Math.sin(t * 4), h, lerp(-R_EXT - 3.2, -R_EXT, kt)); q = slerp(qMesa, qParede, kt); s = 180 + h + 3.2 * kt; onde = "parede";
    } else if (t < 8.35) {
      const k = smooth(7.45, 7.8, t); p = V(0, ALT, -R_EXT).lerp(V(0, ALT, -(R_EXT + R_INT) / 2), k); q = slerp(qParede, qMesa, k);
      q.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, 0.12 * Math.sin(t * 13) * smooth(7.8, 8.0, t)))); s = 300 + 4 * k; onde = "borda";
    } else if (t < 9.0) {
      const k = (t - 8.35) / 0.65; p = V(2 * k, ALT + 5 * Math.sin(k * Math.PI) * (1 - k) - (ALT - L) * k * k, lerp(-(R_EXT + R_INT) / 2, -24, k));
      q = qMesa.clone().multiply(giro(k, 1.15, V(1, 0, 0.3))); agita = 1; onde = "caindo";
    } else if (t < 10.1) {
      const k = (t - 9.0) / 1.1; p = V(2 - 1.5 * k, L - 9 * Math.sin(Math.min(1, k * 1.25) * Math.PI * 0.75) * (1 - smooth(0.6, 1, k)) + 0.25 * smooth(0.6, 1, k), -24 + 2 * k);
      q = qMesa.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0.5 * Math.sin(k * 7), 0.8 * k, 0.4 * Math.sin(k * 5)))); agita = 1; nado = 1; onde = "fundo";
    } else if (t < 13.5) {
      const g = geloPose(0, t, cp, L), alvo = g.p.clone().add(V(0, 0, -12.5)).setY(L + 0.25), ini = V(0.5, L + 0.25, -22);
      const k = smooth(10.1, 13.5, t); p = ini.lerp(alvo, k); p.x += 2.2 * Math.sin(t * 2.3) * (1 - k); p.y = L + 0.25 + 0.35 * Math.sin(t * 9);
      q = qDe(V(0.08 * Math.sin(t * 7), 1, 0.08 * Math.cos(t * 6)), V(0.3 * Math.sin(t * 1.7), 0, 1)); agita = 1; nado = 1; onde = "nadando";
    } else if (t < 37.6) {
      const g = geloPose(0, t, cp, L), up = V(0, 1, 0).applyQuaternion(g.q), topo = g.p.clone().addScaledVector(up, 10);
      if (t < 14.6) { const k = smooth(13.5, 14.6, t); const borda = g.p.clone().add(V(0, 0, -12.5)).setY(L + 0.25); p = borda.lerp(topo.clone().add(V(0, 0, -2)), k); p.y += 3 * Math.sin(k * Math.PI);
        q = slerp(qDe(UPm, V(0, 0.6, 1)), qDe(up, V(0, 0, 1)), k); agita = 1 - k; nado = 1 - smooth(13.5, 13.9, t); s = 400 + 10 * k; onde = "subindo";
      } else { p = topo.clone().add(V(0, 0, -2 + 3 * smooth(30.5, 36.5, t))); const fw = V(0.12 * Math.sin(t * 0.4), 0, 1); q = qDe(up, fw); s = 410 + 2 * smooth(14.6, 15.2, t); onde = "gelo";
        ergue = janela(27.0, 27.3, 29.8, 30.2, t); agita = 0.6 * janela(31.4, 31.7, 36.0, 37.0, t); }
    } else if (t < T_BOCA) {
      const k = (t - 37.6) / (T_BOCA - 37.6), hp = cabecaPose(t);
      const g = geloPose(0, 37.6, copoPose(37.6), nivel(37.6, copoPose(37.6))), up0 = V(0, 1, 0).applyQuaternion(g.q);
      const a = g.p.clone().addScaledVector(up0, 10).add(V(0, 0, 1)), lingua = cabMundo(jawPontoA(V(0, -6.4, 27), uJawAt(t)), hp);
      p = curva([a, MC.clone().add(V(0, 5, -2)), cabMundo(V(0, -1.5, 6), hp), lingua], smooth(0, 1, k));
      q = qMesa.clone().multiply(giro(smooth(0, 1, k), 1.0, V(1, 0.2, 0))); agita = 1; onde = "engolido";
    } else if (t < T_TOSSE) {
      const hp = cabecaPose(t), j = uJawAt(t);
      const pl = jawPontoA(V(0, -6.4, 27 + 1.5 * Math.sin(t * 0.8)), j); p = cabMundo(pl, hp);
      const up = rotX(V(0, 1, 0), -j).applyQuaternion(hp.q), fw = rotX(V(0, 0, 1), -j).applyQuaternion(hp.q);
      q = qDe(up, fw); s = 500 + smooth(39.5, 40.2, t) * 3; onde = "boca"; agita = 0.25 * janela(40.4, 40.6, 46.8, 47.1, t);
    } else if (t < T_POUSA) {
      const k = (t - T_TOSSE) / (T_POUSA - T_TOSSE), hp = cabecaPose(T_TOSSE), a = cabMundo(V(0, 0, -16), hp);
      p = a.clone().lerp(P_POUSO, k); p.y = lerp(a.y, 0.3, k) + 150 * Math.sin(k * Math.PI) * (1 - 0.3 * k);
      q = qDe(UPm, V(0, 0, -1)).multiply(giro(k, 2.3, V(1, 0.3, 0.5))); agita = 1; onde = "voando";
    } else {
      const k = t - T_POUSA, bate = Math.abs(Math.sin(k * 9)) * 5 * Math.exp(-k * 5);
      p = P_POUSO.clone().add(V(-3 * smooth(0, 0.6, k), bate, 4 * smooth(0, 0.6, k)));
      const tont = Math.exp(-k * 0.25) * (1 - smooth(55, 57, t)) + 0.6 * smooth(57.4, 58.6, t);
      q = qDe(V(0.12 * tont * Math.sin(t * 2.2), 1, 0.08 * tont * Math.cos(t * 1.7)), V(0.25 * Math.sin(t * 0.9) * tont, 0, 1));
      const deita = smooth(57.6, 58.6, t); p.y -= 1.2 * deita; s = 600; agita = 0.2 * Math.exp(-k * 2) + 0.0; onde = "mesa2";
    }
    let extra = 0;
    if (onde === "gelo" || onde === "boca" || onde === "mesa2") { const y = angulos(t).yaw; extra = y - clamp(y, -40 * D, 40 * D); q = q.clone().multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -extra)); s += Math.abs(extra) * 2.2; }
    return { p, q, s, agita, nado, ergue, onde, cp, L, extra };
  }
  // mandíbula: ponto com o ângulo dado
  function jawPontoA(pl, j) { const wJ = smooth(1.2, -3.2, pl.y) * smooth(122, 92, pl.z); const a = -j * wJ, c = Math.cos(a), s = Math.sin(a); const q = pl.clone().sub(HINGE); return V(q.x, q.y * c - q.z * s, q.y * s + q.z * c).add(HINGE); }
  const uJawAt = (t) => jawDe(t);

  // ---------- olhar (relativo ao corpo): [t, yaw°, pitch°, chicote] ----------
  const KEYS = [[0, -75, 10, 0], [1.1, -70, 12, 0], [1.45, 55, 14, 1], [2.3, 60, 16, 0], [2.65, 0, 42, 1], [4.7, 0, 46, 0], [5.2, 0, 30, 0],
    [5.6, -42, -12, 0], [6.5, -46, -10, 0], [6.8, 40, -12, 1], [7.25, 36, -8, 0], [7.45, 0, -10, 0], [7.8, 0, -48, 0], [8.35, 0, -42, 0],
    [9.0, 0, -20, 0], [9.2, 0, 62, 0], [10.1, 0, 20, 0], [10.6, 0, -2, 0], [11.15, -65, 2, 1], [11.75, 55, 4, 1], [12.35, 0, -4, 1], [13.5, 0, -6, 0], [14.6, 0, -6, 0],
    [15.2, 0, 4, 0], [15.6, -70, 6, 1], [16.8, -64, 10, 0], [17.15, 75, 8, 1], [18.2, 68, 12, 0], [18.6, 0, 50, 1], [19.7, 0, 46, 0], [20.05, 20, 8, 1], [21.5, 0, 16, 0],
    [24.3, 0, 18, 0], [24.55, -80, 12, 1], [26.4, -76, 14, 0], [26.75, 0, 20, 1], [30.0, 0, 26, 0], [33.3, 0, 10, 0], [33.6, 0, -40, 1], [34.6, 0, -35, 0], [34.9, 0, 14, 1], [37.6, 0, 10, 0],
    [39.5, 0, 4, 0], [41.2, 10, 34, 0], [42.6, 0, 30, 0], [42.95, 170, 8, 1], [44.2, 180, 4, 0], [44.6, 135, 18, 1], [45.4, 150, 14, 0], [45.75, 180, 62, 1], [46.9, 180, 60, 0],
    [48.65, 0, -10, 0], [49.4, 25, -6, 0], [50.5, 0, 48, 0], [55.2, 0, 46, 0], [55.6, -55, 6, 1], [57.2, -40, 10, 0], [57.6, 0, 40, 1], [58.8, 0, 70, 0], [60, 0, 74, 0]];
  function angulos(t) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const [t0, y0, p0] = KEYS[i], [t1, y1, p1, c] = KEYS[i + 1]; const u = clamp((t - t0) / (t1 - t0));
    const k = c ? inOutExpo(clamp((t - t0) / Math.min(0.34, t1 - t0))) : u * u * (3 - 2 * u);
    return { yaw: lerp(y0, y1, k) * D, pitch: lerp(p0, p1, k) * D };
  }
  const olhoTio = (t) => { const hp = cabecaPose(t); return cabMundo(V(0, 70, -10), hp); };
  const tremor = (t) => {
    let s = 0; const pulso = (a, f = 5, k = 1) => (t > a ? k * Math.exp(-(t - a) * f) : 0);
    s += pulso(9.0, 4, 1.4) + pulso(20.45, 3, 0.8) + pulso(37.6, 2.5, 1.2) + pulso(T_TOSSE, 3, 2.2) + pulso(47.95, 4, 1.4) + pulso(48.8, 4, 1.2) + pulso(T_POUSA, 4, 1.6);
    s += 0.5 * janela(5.6, 5.8, 7.2, 7.45, t) + 0.6 * janela(10.1, 10.3, 13.3, 13.5, t) + 0.5 * janela(31.4, 31.8, 37.4, 37.6, t) + 0.35 * janela(27.0, 27.2, 29.8, 30.0, t);
    return s;
  };
  function cam(t) {
    const c = corpoEu(t), up = V(0, 1, 0).applyQuaternion(c.q), fw = V(0, 0, -1).applyQuaternion(c.q);
    let { yaw, pitch } = angulos(t); yaw -= c.extra; pitch += 0.5 * c.ergue;
    const p = c.p.clone().addScaledVector(up, 2.5).addScaledVector(fw, 2.0);
    p.addScaledVector(up, 0.07 * Math.abs(Math.sin(c.s * Math.PI / 0.85)));
    let dir = dirDe(yaw, pitch).applyQuaternion(c.q);
    const seg = (alvo, k) => { if (k <= 0) return; const d2 = alvo.clone().sub(p).normalize(); dir.lerp(d2, clamp(k)).normalize(); };
    const cpN = c.cp;
    seg(cpN.p.clone().add(V(0, ALT * 0.8, 0)), janela(2.6, 3.0, 4.8, 5.2, t) * 0.5);
    seg(olhoTio(t), janela(21.2, 21.7, 24.3, 24.55, t) * 0.85 + janela(26.7, 27.0, 30.4, 31.0, t) * 0.9 + janela(50.3, 50.9, 55.2, 55.6, t) * 0.9 + janela(57.4, 57.8, 58.4, 58.9, t) * 0.6);
    seg(MC.clone().add(V(0, 4, 0)), janela(31.0, 31.5, 33.3, 33.6, t) * 0.8 + janela(34.9, 35.3, 37.5, 37.9, t) * 0.85);
    let upCam = up.clone(); if (c.onde === "caindo" || c.onde === "voando" || c.onde === "engolido") upCam = up.clone().lerp(V(0, 1, 0), 0.25).normalize();
    let roll = 0;
    if (c.onde === "mesa2") roll += 0.12 * Math.sin(t * 1.3) * Math.exp(-(t - T_POUSA) * 0.3);
    const fov = 80 + 4 * (c.onde === "boca" ? 1 : 0) + 6 * janela(47.2, 47.4, 48.5, 48.8, t);
    return { p, dir, up: upCam, fov, roll, corpo: c };
  }
  function poseCamera(t) {
    const c = cam(t), sh = tremor(t), mao = 0.035;
    const off = V(ruido(t, 0.7) * mao + ruido(t + 9, 17) * 0.06 * sh, ruido(t + 3, 0.6) * mao + ruido(t + 5, 16) * 0.06 * sh, ruido(t + 6, 0.5) * mao);
    const ax = V(0, 0, 0).crossVectors(c.dir, c.up).normalize();
    const dir = c.dir.clone().applyAxisAngle(c.up, ruido(t + 2, 0.5) * 0.035 + ruido(t + 11, 13) * 0.025 * sh).applyAxisAngle(ax, ruido(t + 4, 0.45) * 0.025 + ruido(t + 13, 12) * 0.02 * sh);
    return { ...c, p: c.p.clone().add(off), dir, roll: c.roll + ruido(t + 7, 0.4) * 0.04 + ruido(t + 17, 10) * 0.035 * sh };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.copy(cm.up); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = cm.fov; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(80, W / H, 0.08, 9000);
