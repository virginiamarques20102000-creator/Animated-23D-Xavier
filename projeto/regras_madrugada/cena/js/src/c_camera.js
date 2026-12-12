  // ======================= CÂMERA (POV atrás do balcão, câmera na mão, respiração) =======================
  const cabeca = (p) => { p.raiz.updateMatrixWorld(true); return p.pesc.localToWorld(V(0, 0.16, 0.06)); };
  const ALVO = {
    relogio: () => V(0.8, 2.74, 3.4), fora: () => V(0.0, 1.0, 11.0), figura: () => V(0.3, 1.6, 9.0), estrada: () => V(6.2, 1.25, 18.2), porta: () => cabeca(cam),
    frente: () => V(-1.8, 1.45, 4.5), monitor: () => monitor.localToWorld(V(0, 0.21, 0.22)), tras: () => V(-2.5, 1.45, -1.2),
    cam: () => cabeca(cam), mol: () => cabeca(mol), fre: () => cabeca(fre), ze: () => cabeca(ze), poca: () => V(-2.0, 0.6, 2.9),
    r0: () => pontoRegra(0), r1: () => pontoRegra(1), r2: () => pontoRegra(2), r3: () => pontoRegra(3), r4: () => pontoRegra(4), r5: () => pontoRegra(5), r6: () => pontoRegra(6),
  };
  // [instante, alvo, duração do giro]: giros curtos = susto; longos = olhar devagar
  const OLHA = [[0, "relogio", 0.3], [0.85, "fora", 0.55], [1.75, "figura", 0.3], [2.85, "r0", 0.22], [6.35, "fora", 0.9], [7.2, "estrada", 0.7],
    [7.98, "porta", 0.13], [11.85, "r1", 0.28], [13.25, "cam", 0.3], [15.55, "r2", 0.2], [16.3, "frente", 0.22], [18.88, "cam", 0.08], [19.5, "frente", 0.2],
    [21.15, "r3", 0.3], [22.75, "poca", 0.5], [23.25, "mol", 0.8], [30.6, "frente", 0.9], [31.65, "r4", 0.22], [32.95, "monitor", 0.35],
    [36.0, "tras", 0.2], [36.8, "monitor", 0.28], [38.9, "relogio", 0.3], [39.45, "r5", 0.22], [40.55, "fre", 0.14], [48.2, "r6", 0.6],
    [50.9, "monitor", 0.4], [52.28, "tras", 0.16], [52.72, "ze", 0.12], [56.2, "monitor", 0.45], [60, "monitor", 0.4]];
  // trajeto do olho: parado atrás do balcão; se debruça para ler o bilhete e chega perto do monitor
  const LE = [-2.56, 1.33, 1.42], EM_PE = [-2.5, 1.6, 1.08], MON = [-1.98, 1.46, 1.22];
  const CAMK = [[0, -2.5, 1.62, 1.05], [2.6, -2.5, 1.62, 1.08], [3.05, ...LE], [6.3, ...LE], [6.95, ...EM_PE], [11.7, -2.47, 1.6, 1.12], [12.05, ...LE], [13.15, ...LE], [13.55, ...EM_PE],
    [15.5, ...EM_PE], [15.75, ...LE], [16.25, ...LE], [16.5, ...EM_PE], [21.05, ...EM_PE], [21.35, ...LE], [22.7, ...LE], [23.6, ...EM_PE], [31.55, ...EM_PE], [31.8, ...LE], [32.8, ...LE],
    [33.3, ...MON], [35.95, ...MON], [36.15, -2.2, 1.55, 1.1], [36.7, -2.2, 1.55, 1.1], [37.0, ...MON], [38.7, ...MON], [39.05, ...EM_PE], [39.35, ...LE], [40.4, ...LE], [40.7, -2.52, 1.58, 0.98],
    [48.0, -2.5, 1.58, 1.02], [48.6, ...LE], [50.4, -2.56, 1.28, 1.5], [50.95, -2.3, 1.52, 1.12], [52.2, -2.3, 1.52, 1.12], [52.45, -2.35, 1.45, 1.35], [55.9, -2.35, 1.5, 1.3], [56.6, ...MON], [60, ...MON]];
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
  // fôlego: sobe a cada susto; prende a respiração quando as luzes piscam (regra 3: não se mexa)
  const prende = (t) => janela(16.3, 16.5, 20.9, 21.3, t);
  const ofego = (t) => { let o = 0.3; for (const s of SUSTOS) if (t > s) o += 1.0 * Math.exp(-(t - s) / 4.0); o += 0.4 * janela(31.6, 33, 38.5, 40, t) + 0.5 * janela(48, 50, 55.8, 57.5, t); return Math.min(1.6, o) * (1 - 0.8 * prende(t)); };
  const susto = (t) => { let k = 0; for (const s of SUSTOS) if (t > s) k += Math.exp(-(t - s) * 3.4); return k; };
  const leitura = (t) => { const p = trajeto(t); return clamp((1.6 - p.y) / 0.27); };   // 1 = debruçado no bilhete
  function dirCam(t, p) {
    let i = 0; while (i < OLHA.length - 2 && OLHA[i + 1][0] <= t) i++;
    const a = ALVO[OLHA[i][1]]().sub(p).normalize(); if (i === 0) return a;
    const prev = ALVO[OLHA[i - 1][1]]().sub(p).normalize();
    const k = inOutExpo(clamp((t - OLHA[i][0]) / OLHA[i][2])); return prev.clone().lerp(a, k).normalize();
  }
  function poseCamera(t) {
    const p = trajeto(t), of = ofego(t), su = susto(t), le = leitura(t), pr = prende(t);
    const fr = 0.3 + 0.8 * clamp(of - 0.3);
    const resp = Math.sin(t * Math.PI * 2 * fr);
    const eb = bocaDe("EU", t);
    const s = (0.55 + 0.9 * of + 3.0 * su + 0.8 * eb) * (1 - 0.75 * pr);
    p.y += resp * (0.006 + 0.012 * of);
    const off = V(ruido(t, 0.7) * 0.018 + ruido(t + 9, 13) * 0.005 * s, ruido(t + 3, 0.6) * 0.014 + ruido(t + 5, 14) * 0.005 * s, ruido(t + 21, 0.5) * 0.012);
    const dir = dirCam(t, p).applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.45) * 0.045 * (1 - 0.6 * le) + ruido(t + 11, 9) * 0.011 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.4) * 0.035 * (1 - 0.6 * le) + ruido(t + 13, 8.5) * 0.01 * s + resp * 0.007 * of);
    const roll = ruido(t + 7, 0.35) * 0.06 + ruido(t + 17, 7) * 0.018 * s;
    const quemFala = falaAtual(t), zoomFala = quemFala && quemFala !== "EU" ? 1 : 0;
    const perto = janela(32.9, 33.4, 35.9, 36.0, t) + janela(36.75, 37.1, 38.7, 38.9, t) + janela(50.9, 51.4, 52.2, 52.3, t) + smooth(56.2, 56.8, t);
    const fov = 70 - 30 * (1 - smooth(0.65, 1.15, t)) - 7 * su - 6 * zoomFala * (1 - su) - 22 * le - 18 * perto - 3 * eb + 10 * janela(52.25, 52.3, 52.6, 52.75, t) - 28 * janela(7.25, 7.6, 7.85, 8.0, t);
    return { p: p.add(off), dir, fov, roll, of, su };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = 2 * Math.atan(Math.tan(cm.fov * D / 2) * 1.158) / D; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(66, W / H, 0.03, 300);
