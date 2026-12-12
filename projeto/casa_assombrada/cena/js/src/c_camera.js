  // ======================= CÂMERA (POV na mão, lanterna, respiração ofegante) =======================
  const cabeca = (p) => { p.raiz.updateMatrixWorld(true); return p.pesc.localToWorld(V(0, 0.15, 0.05)); };
  const ALVO = {
    casa: () => V(0.5, 3.4, 0), janelaCima: () => V(-1.6, 4.5, 0), arvore: () => V(-5.6, 1.4, 5.3), porta: () => V(0, 1.25, 0), lustre: () => V(0, 2.5, -3.5), retratos: () => V(2.9, 1.7, -3.4),
    portaDentro: () => V(0, 1.35, 0), macaneta: () => V(0.42, 1.0, 0), escada: () => V(-2.35, 2.4, -5.6), relogio: () => V(2.6, 1.6, -6.4), cozinhaPorta: () => V(0, 1.3, -7),
    panela: () => V(-2.0, 0.25, -9.2), marmita: () => V(0.5, 0.85, -11.5), portaPorao: () => V(3.1, 1.15, -8.9), degraus: () => V(5.6, -1.9, -8.9), escuroPorao: () => V(6.0, -1.6, -12.2),
    janela: () => V(8.0, -0.2, -11.0), ceu: () => V(9.5, 6.5, -11.4), longe: () => V(18, 1.0, 3.0), janelaCida: () => V(7.9, 4.35, -5.0),
    cida: () => cabeca(cida), juve: () => cabeca(juve), mrb: () => cabeca(mrb), vend: () => cabeca(vend),
  };
  // [instante, alvo, duração do giro]: giros curtos = chicote de susto; longos = procurando no escuro
  const OLHA = [[0, "casa", 0.5], [1.5, "janelaCima", 0.55], [3.5, "arvore", 0.5], [4.5, "porta", 0.5], [6.9, "lustre", 0.6], [7.55, "retratos", 0.4],
    [8.04, "portaDentro", 0.2], [9.3, "macaneta", 0.3], [12.2, "escada", 0.45], [13.9, "retratos", 0.6], [15.1, "lustre", 0.6], [16.15, "relogio", 0.45], [17.5, "escada", 0.75], [19.0, "retratos", 0.8],
    [20.56, "cida", 0.2], [37.0, "cozinhaPorta", 0.4], [38.5, "cida", 0.35], [40.0, "cozinhaPorta", 0.5], [42.45, "panela", 0.17], [43.5, "marmita", 0.6], [44.45, "juve", 0.18],
    [56.1, "portaPorao", 0.3], [57.9, "juve", 0.35], [59.0, "portaPorao", 0.4], [60.3, "degraus", 0.5], [62.4, "escuroPorao", 0.45], [63.45, "mrb", 0.25],
    [72.3, "janela", 0.35], [73.7, "mrb", 0.3], [74.7, "janela", 0.45], [77.37, "vend", 0.1], [77.95, "ceu", 0.22], [78.55, "vend", 0.3],
    [83.9, "longe", 0.45], [89.3, "janelaCida", 0.55], [95, "janelaCida", 0.5]];
  // trajeto do olho (x, y, z no mundo)
  const CAMK = [[0, 0.3, 1.26, 9.6], [1.0, 0.3, 1.26, 9.2], [4.6, 0.15, 1.26, 3.4], [5.4, 0.05, 1.5, 2.55], [6.4, 0.0, 1.62, 1.3], [7.0, 0.0, 1.62, 0.9], [7.9, 0.0, 1.62, -1.4], [8.3, 0.0, 1.57, -1.15],
    [9.6, 0.05, 1.6, -0.55], [12.0, 0.05, 1.6, -0.5], [13.0, 0.0, 1.62, -1.3], [16.0, 0.0, 1.62, -3.3], [20.4, 0.0, 1.6, -3.55], [21.5, 0.12, 1.52, -4.55], [24.0, 0.1, 1.6, -4.4], [40.0, 0.0, 1.62, -4.6],
    [42.2, 0.1, 1.62, -7.6], [42.7, 0.18, 1.55, -7.95], [44.3, 0.2, 1.6, -8.4], [44.9, 0.05, 1.52, -8.0], [47.6, 0.2, 1.6, -9.85], [58.6, 0.3, 1.6, -9.95],
    [59.6, 2.35, 1.62, -8.95], [60.4, 3.35, 1.62, -8.9], [63.2, 6.3, -1.4, -8.9], [63.8, 6.6, -1.4, -9.2], [74.2, 6.7, -1.4, -9.6], [75.2, 7.3, -1.36, -10.8], [76.3, 7.55, -0.3, -11.0],
    [77.25, 8.6, -0.15, -11.0], [77.45, 8.68, -0.12, -11.0], [78.0, 8.35, -0.32, -11.15], [79.6, 8.62, -0.1, -11.0], [81.5, 9.15, 1.18, -10.8], [83.8, 9.35, 1.25, -10.55], [86.0, 11.2, 1.26, -7.6],
    [88.6, 11.5, 1.26, -4.9], [89.6, 11.35, 1.26, -4.7], [95, 11.2, 1.26, -4.55]];
  // interpolação cúbica monótona (não passa do ponto nas paradas)
  const CAM_T = CAMK.map((k) => k[0]);
  const tang = [1, 2, 3].map((c) => { const y = CAMK.map((k) => k[c]), n = y.length, d = [], m = new Array(n).fill(0);
    for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (CAM_T[i + 1] - CAM_T[i]));
    for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
    m[0] = d[0]; m[n - 1] = d[n - 2];
    for (let i = 0; i < n - 1; i++) { if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; } const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b; if (s > 9) { const k = 3 / Math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; } }
    return m; });
  function trajeto(t) {
    t = clamp(t, 0, CAM_T[CAM_T.length - 1]); let i = 0; while (i < CAM_T.length - 2 && CAM_T[i + 1] <= t) i++;
    const h = CAM_T[i + 1] - CAM_T[i], u = (t - CAM_T[i]) / h, u2 = u * u, u3 = u2 * u;
    const f = (c) => { const y0 = CAMK[i][c + 1], y1 = CAMK[i + 1][c + 1], m0 = tang[c][i], m1 = tang[c][i + 1]; return (2 * u3 - 3 * u2 + 1) * y0 + (u3 - 2 * u2 + u) * h * m0 + (-2 * u3 + 3 * u2) * y1 + (u3 - u2) * h * m1; };
    return V(f(0), f(1), f(2));
  }
  // fôlego: sobe depois de cada susto e na corrida final
  const ofego = (t) => { let o = 0.25; for (const s of SUSTOS) if (t > s) o += 1.1 * Math.exp(-(t - s) / 4.5); o += 0.5 * janela(60.3, 61, 63, 64, t) + 1.0 * smooth(83.8, 85, t) * (1 - 0.3 * smooth(90, 94, t)); return Math.min(1.6, o); };
  const susto = (t) => { let k = 0; for (const s of SUSTOS) if (t > s) k += Math.exp(-(t - s) * 3.2); return k; };
  function dirCam(t, p) {
    let i = 0; while (i < OLHA.length - 2 && OLHA[i + 1][0] <= t) i++;
    const a = ALVO[OLHA[i][1]]().sub(p).normalize(); if (i === 0) return a;
    const prev = ALVO[OLHA[i - 1][1]]().sub(p).normalize();
    const k = inOutExpo(clamp((t - OLHA[i][0]) / OLHA[i][2])); return prev.clone().lerp(a, k).normalize();
  }
  function poseCamera(t) {
    const p = trajeto(t), v = trajeto(t + 0.05).sub(trajeto(t - 0.05)).setY(0).length() / 0.1;   // velocidade no chão
    const of = ofego(t), su = susto(t), anda = clamp(v / 1.1);
    const fr = 0.28 + 0.75 * clamp(of - 0.25);                     // respirações por segundo
    const resp = Math.sin(t * Math.PI * 2 * fr), passo = Math.sin(t * Math.PI * 2 * (1.6 + 1.0 * clamp(v / 3 - 0.3)));
    const eb = bocaDe("EU", t);
    const s = 0.5 + 0.9 * of + 3.0 * su + 1.0 * eb;
    p.y += resp * (0.006 + 0.012 * of) + Math.abs(passo) * 0.035 * anda - 0.017 * anda;
    p.x += Math.sin(t * Math.PI * (1.6 + clamp(v / 3 - 0.3))) * 0.02 * anda;
    const off = V(ruido(t, 0.7) * 0.02 + ruido(t + 9, 13) * 0.006 * s, ruido(t + 3, 0.6) * 0.018 + ruido(t + 5, 14) * 0.006 * s, ruido(t + 21, 0.5) * 0.015);
    const dir = dirCam(t, p).applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.45) * 0.055 + ruido(t + 11, 9) * 0.012 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.4) * 0.04 + ruido(t + 13, 8.5) * 0.011 * s + resp * 0.008 * of);
    const roll = ruido(t + 7, 0.35) * 0.07 + ruido(t + 17, 7) * 0.02 * s + passo * 0.018 * anda + 0.5 * janela(77.6, 77.8, 78.6, 79.4, t) * Math.sin(t * 2.3);
    const quemFala = falaAtual(t), zoomFala = quemFala && quemFala !== "EU" ? 1 : 0;
    const fov = 70 - 7 * su - 5 * zoomFala * (1 - su) - 3 * eb;
    return { p: p.add(off), dir, fov, roll, of, su };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = 2 * Math.atan(Math.tan(cm.fov * D / 2) * 1.158) / D; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(66, W / H, 0.03, 300);
  // lanterna: liga com um clique no começo, falha nos sustos e quando a Dona Cida aparece
  const lanternaK = (t) => { if (t < 0.45) return 0; let k = 1; const falha = (a, b, fq) => { if (t > a && t < b) k *= n1(t * fq) > -0.1 ? 1 : 0.08; };
    falha(8.0, 8.5, 37); falha(20.3, 21.0, 41); falha(30.6, 31.3, 23); falha(42.7, 43.0, 33); falha(62.6, 63.5, 29); falha(77.38, 77.9, 45); falha(63.0, 63.14, 200); falha(T_FIM, T_FIM + 0.4, 38); return k; };
