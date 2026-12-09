  // ---------- câmera: posição + direção por ângulos (guinadas grandes de até 150°) ----------
  const dirDe = (yaw, pitch) => V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
  const D = Math.PI / 180;
  // [tempo, yaw°, pitch°, curva]  curva: 0 = suave, 1 = chicote
  const KEYS = [[0, -14, 12, 0], [3.4, -10, 10, 0], [4.45, -16, 5, 1], [7.4, -14, 4, 0], [7.9, -10, 6, 0], [8.65, 92, 4, 1], [11.3, 88, 6, 0], [11.65, 62, 30, 1],
    [14.6, -18, 42, 0], [15.05, -80, 18, 1], [18.9, 0, 6, 1], [23.4, 2, 4, 0], [23.75, 44, 12, 1], [24.9, 6, 6, 1], [27.2, 2, 6, 0], [27.8, -4, 48, 0], [29.6, -2, 50, 0], [30.3, 0, 6, 0],
    [33.85, 4, 4, 0], [34.2, 180, 0, 1], [36.15, 180, -2, 0], [36.55, 336, -6, 1], [39.5, 344, -4, 0], [41.6, 340, -2, 0], [42.0, 372, 68, 1], [44.6, 340, 60, 0], [45.4, 352, 30, 0], [46.0, 290, 38, 1],
    [50.6, 445, 34, 0], [51.4, 420, 52, 0], [52.9, 380, 45, 0], [53.4, 360, 2, 1], [55.3, 360, 0, 0], [55.45, 362, 62, 1], [56.0, 360, -28, 1], [56.6, 360, -10, 0], [60, 360, -6, 0]];
  function angulos(t) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const [t0, y0, p0] = KEYS[i], [t1, y1, p1, c] = KEYS[i + 1]; const u = clamp((t - t0) / (t1 - t0));
    const k = c ? inOutExpo(clamp((t - t0) / Math.min(0.32, t1 - t0))) : u * u * (3 - 2 * u);
    return { yaw: lerp(y0, y1, k) * D, pitch: lerp(p0, p1, k) * D };
  }
  const trajVaca = (t) => { const k = clamp((t - 15.0) / 3.9); return V(lerp(-34, 30, k), 6 + 6 * Math.sin(k * Math.PI), lerp(-15, -11, k)); };
  const trajNeide = (t) => { const k = clamp((t - 46.0) / 4.6); return V(lerp(-12, 12, k), 4.3 + 0.8 * Math.sin(k * Math.PI), lerp(6.6, 5.2, k)); };
  function cam(t) {
    let p = V(0.5, 1.62, -1.25), fov = 64;
    p.z += 0.3 * expoOut(clamp((t - 5.25) / 0.4)) * (t > 5.25) * (1 - smooth(33.9, 34.3, t));
    if (t >= 33.9) { // corre para dentro: varanda → porta → corredor → banheiro
      const k = smooth(34.15, 36.05, t);
      const pts = [V(0.5, 1.62, -0.95), V(0.0, 1.62, 0.4), V(0.0, 1.62, 4.8), V(0.0, 1.62, 7.5)];
      const s = k * 3, j = Math.min(2, Math.floor(s)); p = pts[j].clone().lerp(pts[j + 1], s - j);
      const senta = smooth(36.6, 37.0, t); p.y = lerp(p.y, 1.12, senta); p.z = lerp(p.z, 7.95, senta);
    }
    let { yaw, pitch } = angulos(t);
    let dir = dirDe(yaw, pitch);
    // segue a vaca e a Dona Neide voando
    const seg = (alvo, k) => { if (k <= 0) return; const d2 = alvo.clone().sub(p).normalize(); dir.lerp(d2, k).normalize(); };
    seg(trajVaca(t).add(V(0, 1, 0)), smooth(15.2, 15.6, t) * (1 - smooth(18.4, 18.8, t)));
    seg(trajNeide(t).add(V(0, 1, 0)), smooth(46.3, 46.8, t) * (1 - smooth(50.2, 50.6, t)));
    seg(posVacaCai(t).add(V(0, 1.2, 0)), smooth(55.5, 55.7, t) * (1 - smooth(57.2, 58.5, t)) * 0.85);
    { const k = clamp(t - 11.9); seg(V(8.4 - 3 * k - 0.3 * k * k, 1.86 + 2.2 * k + 0.2 * k * k, -5.5 - 1.5 * k), smooth(11.9, 12.3, t) * (1 - smooth(14.3, 14.7, t)) * 0.9); }
    seg(V(11.4, 2.1, -1.6), smooth(8.8, 9.2, t) * (1 - smooth(11.2, 11.5, t)) * 0.7);
    fov = 64 - 14 * smooth(9.0, 9.5, t) * (1 - smooth(10.9, 11.3, t)) - 12 * smooth(15.4, 15.9, t) * (1 - smooth(18.2, 18.7, t)) - 10 * smooth(46.4, 46.9, t) * (1 - smooth(50.0, 50.5, t)) + 6 * smooth(41.6, 42.2, t) * (1 - smooth(45, 46, t)) + 10 * smooth(36.4, 37.0, t) * (1 - smooth(41.4, 41.8, t)) + 8 * smooth(55.6, 56.2, t);
    return { p, dir, fov };
  }
  const posVacaCai = (t) => { const k = clamp((t - 55.4) / 0.6); return V(-0.22, lerp(16, 0.0, k * k), 6.6); };
  const tremor = (t) => {
    let s = 0.35 * forca(t);
    s += 1.0 * Math.exp(-Math.max(0, t - 4.5) * 3) * (t > 4.5);
    s += 1.2 * Math.exp(-Math.max(0, t - 41.6) * 1.2) * (t > 41.6);
    s += 1.6 * Math.exp(-Math.max(0, t - 56.0) * 4) * (t > 56.0);
    s += 0.6 * Math.exp(-Math.max(0, t - 23.7) * 4) * (t > 23.7);
    s *= (t > 36.6 && t < 41.6) ? 0.6 : 1;
    return s;
  };
  function poseCamera(t) {
    const c = cam(t), s = tremor(t), mao = 0.03;
    let by = 0, bx = 0; for (const ps of T.passos) { const d = t - ps; if (d > 0 && d < 0.3) { by -= 0.06 * Math.exp(-d * 12); bx += 0.03 * Math.sin(ps * 9) * Math.exp(-d * 10); } }
    const off = V(bx + ruido(t, 0.7) * mao + ruido(t + 9, 16) * 0.03 * s, by + ruido(t + 3, 0.6) * mao + ruido(t + 5, 15) * 0.03 * s, 0);
    const dir = c.dir.clone().applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.5) * 0.03 + ruido(t + 11, 13) * 0.014 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.45) * 0.02 + ruido(t + 13, 12) * 0.012 * s);
    return { p: c.p.clone().add(off), dir, fov: c.fov, roll: ruido(t + 7, 0.4) * 0.04 + ruido(t + 17, 10) * 0.025 * s + bx * 0.8 };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = cm.fov; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(64, 1080 / 1920, 0.03, 3000);
