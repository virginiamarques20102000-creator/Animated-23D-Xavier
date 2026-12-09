
  // ======================= CORPO E CÂMERA DO POV =======================
  const dirDe = (yaw, pitch) => V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
  const yawPara = (de, para) => Math.atan2(para.x - de.x, -(para.z - de.z));
  const L = (x, y, z) => V(x, y, z).add(CO);
  // [tempo, yaw°, pitch°, curva]  curva 1 = chicote (giro rápido de câmera na mão)
  const KEYS = [[0, 0, 86, 0], [2.9, 0, 84, 0], [3.4, 10, 80, 0], [5.0, 30, 62, 0], [5.6, 100, 4, 1], [6.25, 96, 6, 0], [6.6, -56, 2, 1], [12.1, -56, 3, 0], [12.45, -38, 22, 1], [13.6, -48, 10, 0],
    [14.0, -56, 4, 0], [15.05, -56, 6, 0], [15.4, 70, 2, 1], [17.44, 74, 16, 0],
    [17.45, 0, 10, 0], [17.9, 0, -24, 0], [19.3, 4, -18, 0], [19.6, -75, 2, 1], [20.2, -70, 4, 0], [20.5, 0, -2, 1], [21.0, 0, -4, 0], [21.2, 0, 6, 0], [24.2, 0, -12, 0], [25.8, -10, -16, 0],
    [26.6, -33, -10, 0], [27.0, -33, -10, 0], [28.6, -33, 24, 0], [31.0, -30, 34, 0], [33.4, -33, 10, 0], [33.6, -33, 6, 0], [35.85, -33, 20, 0], [36.1, -33, -18, 1], [36.8, -33, -10, 0],
    [37.15, -33, -6, 0], [37.5, -12, 74, 1], [39.65, -16, 72, 0], [39.95, 99, -14, 1], [41.4, 99, -12, 0], [41.7, -65, 6, 1], [42.3, -65, 4, 0], [42.6, -60, -54, 1], [45.1, -50, -46, 0], [45.4, 56, 0, 1], [45.95, 56, -4, 0],
    [46.0, 56, -4, 0], [50.4, 207, 2, 0], [51.0, 212, 10, 0], [52.5, 212, 8, 0], [52.9, 212, -40, 1], [53.9, 212, -34, 0], [54.3, 212, 8, 1], [55.35, 212, 6, 0], [55.65, 150, 14, 1], [56.5, 112, 16, 0], [56.9, 64, 12, 1],
    [57.85, 70, 10, 0], [58.35, 70, 84, 1], [60, 72, 88, 0]];
  function angulos(t) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const [t0, y0, p0] = KEYS[i], [t1, y1, p1, c] = KEYS[i + 1]; const u = clamp((t - t0) / (t1 - t0));
    const k = c ? inOutExpo(clamp((t - t0) / Math.min(0.34, t1 - t0))) : u * u * (3 - 2 * u);
    return { yaw: lerp(y0, y1, k) * D, pitch: lerp(p0, p1, k) * D };
  }
  // ---- trajetos ----
  const tun = camara.userData.tunel;
  const caminhoB = new THREE.CatmullRomCurve3([V(0, 0, -2), V(0.5, 0, -12), V(2, 0, -26), V(trilhaX(-45), 0, -45), V(trilhaX(-70), 0, -70), V(trilhaX(-95), 0, -95), V(trilhaX(-112), 0, -112), V(2, 0, -126), V(-2, 0, -133), V(-8.8, 0, -139.3)]);
  const compB = caminhoB.getLength();
  const VB = 28, T_ANDA = 17.6, T_PARA_COL = 20.93;
  const sCol = VB * (T_PARA_COL - T_ANDA) + 8, sBate = sCol - 5.6, T_BATE = T_ANDA + sBate / VB;
  const pB = (s) => { const p = caminhoB.getPointAt(clamp(s / compB)); p.y = altSolo(p.x, p.z); return p; };
  const P_BISC0 = V(-8.8, 0, -139.3), P_BISC1 = V(-15, 0, -148.8), P_FUGA = V(40, 0, -140);
  // parâmetro do rio onde ele fica preso
  let uPreso = 0; { let best = 1e9; for (let i = 0; i <= 400; i++) { const u = i / 400, p = caminhoRio.getPointAt(u); const d = Math.hypot(p.x - P_FUGA.x, p.z - P_FUGA.z); if (d < best) { best = d; uPreso = u; } } }
  const T_ONDA = 45.4, T_PULA = 46.0, T_CHEGA = 50.4;
  const frenteRio = (t) => t < T_ONDA ? lerp(0, uPreso - 0.02, smooth(43.0, T_ONDA, t) * 0) + (t > 43.5 ? uPreso * clamp((t - 43.5) / (T_PULA - 43.5)) : 0) : t < T_PULA ? uPreso * clamp((t - 43.5) / (T_PULA - 43.5)) : lerp(uPreso, 1.02, clamp((t - T_PULA) / (T_CHEGA - T_PULA)));
  const uFolha = (t) => t < T_PULA ? Math.max(0, frenteRio(t) - 0.012) : lerp(uPreso, 1, (() => { const k = clamp((t - T_PULA) / (T_CHEGA - T_PULA)); return k < 0.85 ? k / 0.85 * 0.97 : 0.97 + 0.03 * smooth(0.85, 1, k); })());
  const posFolha = (t) => { const u = clamp(uFolha(t), 0, 1), p = caminhoRio.getPointAt(u); p.y = altSolo(p.x, p.z) + 1.0 + 0.25 * Math.sin(t * 9); return p; };
  const P_CHEGA = V(10, 0, -36), P_FALA = V(8, 0, -30.5), CHEFE_F = V(4, 0, -23.5);
  // posição do corpo (sobre o chão), sem câmera
  function corpoEu(t) {
    if (t < 17.45) {               // câmara
      if (t < 15.2) return { p: L(0, 0.5, 2 + 2.9 * (1 - smooth(5.0, 5.6, t))), interno: true };
      const k = smooth(15.2, 17.4, t);
      const pts = [L(0, 0.5, 2), L(20, 0.8, -2)]; for (let i = 0; i <= 8; i++) { const c = tun.getPointAt(i / 8 * 0.86); pts.push(c.clone().add(CO).add(V(0, -4.1, 0))); }
      const cv = new THREE.CatmullRomCurve3(pts); return { p: cv.getPointAt(k), interno: true, tun: true };
    }
    if (t < T_BATE) { const s = Math.max(0, VB * (t - T_ANDA)); const p = pB(s); if (t < T_ANDA) p.y -= 3.2 * (1 - smooth(17.45, T_ANDA, t)); return { p }; }
    if (t < 24.2) return { p: pB(sBate) };
    if (t < 27.0) { const k = smooth(24.2, 27.0, t); return { p: pB(lerp(sBate, compB, k)) }; }
    const naT = (v) => V(v.x, altToalha(v.x, v.z), v.z);
    if (t < 33.6) return { p: naT(P_BISC0.clone().lerp(P_BISC1, smooth(27.6, 33.4, t))) };
    if (t < 39.9) return { p: naT(P_BISC1.clone().lerp(V(-14, 0, -147.3), smooth(36.0, 36.4, t))) };
    if (t < T_PULA) return { p: naT(V(-14, 0, -147.3).lerp(P_FUGA, smooth(39.9, 41.4, t))) };
    if (t < T_CHEGA) { const p = posFolha(t); p.y += 0.35 * smooth(T_PULA, T_PULA + 0.2, t) + 1.6 * Math.sin(clamp((t - T_PULA) / 0.3) * Math.PI); return { p, folha: true }; }
    const k = smooth(T_CHEGA + 0.15, 51.2, t); const p = P_CHEGA.clone().lerp(P_FALA, k); p.y = altSolo(p.x, p.z) + 1.2 * Math.sin(clamp((t - T_CHEGA) / 0.3) * Math.PI); return { p };
  }
  // tabela da distância percorrida (para o passo das patas) + guinada do corpo
  const DT = 1 / 240, NT = Math.ceil(DUR / DT) + 2, S_TAB = new Float32Array(NT);
  { let ant = corpoEu(0).p, yAnt = angulos(0).yaw, s = 0; for (let i = 1; i < NT; i++) { const t = i * DT, p = corpoEu(t).p, y = angulos(Math.max(0, t - 0.2)).yaw; const d = p.distanceTo(ant); if (d < 3) s += d; s += Math.abs(y - yAnt) * 1.4; S_TAB[i] = s; ant = p; yAnt = y; } }
  const sEu = (t) => { const f = clamp(t / DT, 0, NT - 1.001), i = Math.floor(f); return lerp(S_TAB[i], S_TAB[i + 1], f - i); };
  // colega e chefe
  const posColega = (t) => {
    if (t < 24.0) { const s = Math.min(sCol, VB * Math.max(0, t - T_ANDA) + 8); return pB(s); }
    const s = sCol + 20 * (t - 24.0); if (s < compB - 20) return pB(s);
    const fim = pB(compB - 20); const k = s - (compB - 20); const d = ACUCAR.clone().sub(fim).setY(0).normalize(); const p = fim.addScaledVector(d, k); p.y = altSolo(p.x, p.z); return p;
  };
  const chefeCamara = (t) => { const a = L(-38, 0.6, -14), b = L(-9, 0.6, -4); return a.lerp(b, smooth(6.0, 7.8, t)); };
  function posTenis(t) {
    const alvo = BISC.clone().add(V(-4, 0, -12)); let y, xz;
    if (t < 41.25) { const k = smooth(36.8, 39.6, t); y = lerp(330, 135, k) - 40 * smooth(39.6, 41.25, t) + 8 * Math.sin(t * 2.3); const sobre = P_BISC1.clone().addScaledVector(dirDe(-12 * D, 0), 0.27 * y); xz = sobre.lerp(alvo, smooth(39.5, 41.25, t)); }
    else { const k = clamp((t - 41.25) / 0.25); y = lerp(95, 0, k * k); xz = alvo; if (t > T.pisao) y = 0.9 + 0.4 * Math.exp(-(t - T.pisao) * 9) * Math.sin((t - T.pisao) * 40); }
    if (t > 44.5) y += 300 * smooth(44.5, 47, t) ** 2;
    return V(xz.x, BISC.y + y, xz.z);
  }
  const tremor = (t) => {
    let s = 0;
    s += 1.2 * Math.exp(-Math.max(0, t - T.gota) * 5) * (t > T.gota);
    s += 0.5 * janela(3.4, 3.6, 5.3, 5.7, t);
    s += 1.4 * Math.exp(-Math.max(0, t - T_BATE) * 6) * (t > T_BATE);
    s += 0.45 * janela(33.8, 34.2, 35.9, 36.0, t) + 1.2 * Math.exp(-Math.max(0, t - 36.0) * 6) * (t > 36.0);
    s += 0.25 * janela(39.9, 40.0, 41.3, 41.4, t);
    s += 3.0 * Math.exp(-Math.max(0, t - T.pisao) * 2.2) * (t > T.pisao);
    s += 1.0 * Math.exp(-Math.max(0, t - T.gota_refri) * 4) * (t > T.gota_refri) + 0.35 * janela(42.6, 42.8, 45.3, 45.6, t);
    s += 0.55 * janela(T_PULA, T_PULA + 0.2, T_CHEGA - 0.2, T_CHEGA, t) + 1.0 * Math.exp(-Math.max(0, t - T_CHEGA) * 5) * (t > T_CHEGA);
    s += 0.5 * janela(55.4, 55.6, 57.6, 57.9, t);
    s += 1.4 * Math.exp(-Math.max(0, t - 58.4) * 6) * (t > 58.4);
    return s;
  };
  const FOCO = [[0, 22], [0.35, 4], [1.0, 7], [3.0, 22], [5.6, 34], [6.6, 11], [15.3, 40], [17.45, 26], [17.9, 6], [19.3, 7], [19.6, 70], [20.4, 10], [21.0, 4], [21.3, 7], [24.2, 16], [27.0, 16], [28.6, 13], [31.0, 9], [33.6, 5],
    [36.1, 4], [37.4, 220], [39.6, 140], [39.95, 30], [41.7, 75], [42.6, 6], [45.2, 6], [45.45, 30], [46.0, 22], [50.4, 12], [52.7, 9], [52.95, 3.6], [53.9, 3.6], [54.3, 9], [55.6, 22], [57.9, 22], [58.4, 250]];
  const foco = (t) => { let i = 0; while (i < FOCO.length - 2 && FOCO[i + 1][0] <= t) i++; const [a, fa] = FOCO[i], [b, fb] = FOCO[i + 1]; const k = smooth(a, a + Math.min(0.45, b - a), t); return Math.exp(lerp(Math.log(fa), Math.log(fb), k)); };

  // 1 = de costas (acordando no começo; desmaio no fim)
  const deitado = (t) => Math.max(1 - smooth(5.0, 5.6, t), smooth(58.3, 58.65, t));
  function cam(t) {
    const c = corpoEu(t); let { yaw, pitch } = angulos(t); let roll = 0, fov = 78;
    const yC = angulos(Math.max(0, t - 0.2)).yaw;    // o corpo segue a cabeça com atraso
    let p;
    if (t < 5.6) {                                   // de costas na pétala
      const k = smooth(5.0, 5.6, t);
      p = L(0, 1.4, 2).lerp(c.p.clone().add(V(0, 2.5, 0)).addScaledVector(dirDe(yC, 0), 2.4), k);
      roll = 0.6 * Math.sin(clamp((t - 3.4) / 0.8) * Math.PI) - 0.8 * Math.sin(clamp((t - 4.25) / 0.7) * Math.PI) - 2 * Math.PI * inOutExpo(clamp((t - 5.0) / 0.6));
    } else {
      p = c.p.clone().add(V(0, 2.5, 0)).addScaledVector(dirDe(yC, 0), 2.4);
      if (c.folha) { const u = clamp(uFolha(t), 0.001, 0.999), tg = caminhoRio.getTangentAt(u); const yy = Math.atan2(tg.x, -tg.z); yaw = lerp(yaw, yy + 0.3 * ruido(t, 0.8), janela(T_PULA, T_PULA + 0.3, T_CHEGA - 0.3, T_CHEGA, t)); pitch = lerp(pitch, -0.12 + 0.08 * ruido(t + 3, 1.3), janela(T_PULA, T_PULA + 0.3, T_CHEGA - 0.3, T_CHEGA, t)); const tg2 = caminhoRio.getTangentAt(clamp(u + 0.03, 0, 1)); roll = -Math.atan2(tg2.x, -tg2.z) + Math.atan2(tg.x, -tg.z); roll = clamp(roll * 4, -0.5, 0.5); fov = 88; }
    }
    // passo: balanço da cabeça
    const s = sEu(t); p.y += 0.07 * Math.abs(Math.sin(s * Math.PI / 0.85)); p.addScaledVector(dirDe(yC + Math.PI / 2, 0), 0.05 * Math.sin(s * Math.PI / 1.7));
    // pulos e quedas
    if (t > 58.3) { const k = smooth(58.3, 58.7, t); p.y = lerp(p.y, c.p.y + 1.1, k); p.addScaledVector(dirDe(yC, 0), -1.4 * k); roll += 0.35 * k; }
    if (t > 36.0 && t < 36.8) p.y -= 0.8 * Math.sin(clamp((t - 36.0) / 0.8) * Math.PI);
    if (t > 33.6 && t < 36.0) p.y += 0.6 * smooth(33.6, 35.8, t);
    let dir = dirDe(yaw, pitch);
    const seg = (alvo, k) => { if (k <= 0) return; const d2 = alvo.clone().sub(p).normalize(); dir.lerp(d2, k).normalize(); };
    seg(chefeCamara(t).add(V(0, 3.4, 0)), janela(6.45, 6.75, 12.05, 12.4, t) * 0.85 + janela(13.7, 14.1, 15.0, 15.25, t) * 0.8);
    seg(posColega(t).add(V(0, 2.8 + 1.4 * janela(21.15, 21.5, 23.6, 24.0, t), 0)), janela(20.5, 20.8, 21.0, 21.02, t) * 0.7 + janela(21.15, 21.45, 23.9, 24.2, t) * 0.85);
    seg(posTenis(t).add(V(0, 10, 0)), janela(37.6, 37.9, 39.5, 39.75, t) * 0.75);
    seg(CHEFE_F.clone().setY(altSolo(CHEFE_F.x, CHEFE_F.z) + 4.4), janela(50.8, 51.2, 52.6, 52.85, t) * 0.85 + janela(54.15, 54.4, 55.3, 55.5, t) * 0.85);
    seg(posFolha(t), janela(45.45, 45.7, 45.92, 46.02, t) * 0.6);
    fov += -10 * janela(6.5, 7.2, 14.8, 15.2, t) - 14 * janela(27.0, 29.5, 33.3, 33.7, t) + 6 * janela(37.4, 37.8, 39.6, 39.9, t) + 6 * janela(39.9, 40.2, 41.3, 41.6, t) - 8 * janela(50.8, 51.3, 55.3, 55.6, t) + 8 * janela(55.4, 55.8, 57.8, 58.2, t) + 6 * smooth(58.3, 59.4, t);
    fov += 9 * Math.exp(-Math.max(0, t - T.pisao) * 4) * (t > T.pisao);
    // ---------- TERCEIRA PESSOA: câmera atrás e acima da formiga, mais afastada ----------
    const de3 = deitado(t), cab = c.p.clone().add(V(0, 2.0 - 1.2 * de3, 0)).addScaledVector(dirDe(yC, 0), 1.2 * (1 - de3));
    const yawD = Math.atan2(dir.x, -dir.z), pitD = Math.asin(clamp(dir.y, -1, 1));
    let dist = 21, alto = 5.5; if (c.folha) { dist = 22; alto = 10; }
    const od = dirDe(yawD, clamp(pitD, -0.55, 0.22));
    let p3 = cab.clone().addScaledVector(od, -dist).add(V(0, alto, 0));
    let alvo = cab.clone().addScaledVector(dirDe(yawD, clamp(pitD, -0.7, 0.55)), 9);
    if (c.tun) {                                     // no túnel: câmera vem logo atrás, pelo próprio túnel
      const k = smooth(15.2, 15.6, t); p3.lerp(L(4, 9, 16), k); alvo.lerp(cab, k);   // fica na câmara vendo ele correr pro túnel
    }
    if (de3 > 0) {                                   // de costas (acordando / desmaio): visto de cima, girando devagar
      const a = 0.9 + t * 0.12, cima = cab.clone().add(V(Math.sin(a) * 8, 17, Math.cos(a) * 8));
      const k = de3; p3.lerp(cima, k); alvo.lerp(cab, k); roll *= 1 - k;
    }
    if (t < 5.6) { roll = 0; const k = smooth(5.0, 5.8, t); const cima = cab.clone().add(V(Math.sin(0.9 + t * 0.12) * 8, 17, Math.cos(0.9 + t * 0.12) * 8)); p3 = cima.lerp(p3, k);
    }
    const chao3 = c.interno ? CO.y + 1.0 : (c.folha ? c.p.y + 0.8 : altSolo(p3.x, p3.z) + 1.2);
    if (p3.y < chao3) p3.y = chao3;
    if (c.interno && !c.tun) { const r = Math.hypot(p3.x - CO.x, p3.z - CO.z); if (r > 40) { p3.x = CO.x + (p3.x - CO.x) * 40 / r; p3.z = CO.z + (p3.z - CO.z) * 40 / r; } }
    const dir3 = alvo.clone().sub(p3).normalize();
    const fov3 = 50 + (fov - 78) * 0.45;
    return { p: p3, dir: dir3, fov: fov3, roll: roll * 0.5, corpo: c, yawCorpo: yC, s, foco: p3.distanceTo(cab), cab, deitado: de3 };
  }
  function poseCamera(t) {
    const c = cam(t), sh = tremor(t), mao = 0.03;
    const off = V(ruido(t, 0.7) * mao + ruido(t + 9, 17) * 0.05 * sh, ruido(t + 3, 0.6) * mao + ruido(t + 5, 16) * 0.05 * sh, 0);
    const dir = c.dir.clone().applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.5) * 0.035 + ruido(t + 11, 13) * 0.02 * sh).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.45) * 0.025 + ruido(t + 13, 12) * 0.016 * sh);
    return { ...c, p: c.p.clone().add(off), dir, roll: c.roll + ruido(t + 7, 0.4) * 0.05 + ruido(t + 17, 10) * 0.03 * sh };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = cm.fov; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(78, W / H, 0.08, 9000);
