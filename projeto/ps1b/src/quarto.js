// 04:30 — quarto escuro; luz laranja do poste entra pela janela com grade e projeta as barras na parede.
import * as THREE from "three";
import { mat, tex, noise, stains, box, boxM, plane, cyl, esfera, ceu, seg, lerp, ease, clamp } from "./motor.js";
import { criaBoneco, pose, mistura, aplica, olhos } from "./boneco.js";

export function criaQuarto() {
  const cena = new THREE.Scene();
  cena.fog = new THREE.Fog(0x05040a, 3, 11);
  const piso = mat(tex(64, 64, (g) => {
    noise(g, 64, 64, [108, 70, 44], 24, 11, 2);
    g.fillStyle = "rgba(30,15,6,0.85)"; for (let y = 0; y < 64; y += 16) g.fillRect(0, y, 64, 1);
    for (const [x, y] of [[20, 0], [50, 16], [8, 32], [38, 48]]) g.fillRect(x, y, 1, 16);
    stains(g, 64, 64, "rgb(20,10,5)", 10, 4, 0.3);
  }, [3, 3]), 0xffffff);
  const parede = mat(tex(64, 64, (g) => { noise(g, 64, 64, [150, 160, 132], 14, 12, 2); stains(g, 64, 64, "rgb(40,48,28)", 22, 13, 0.35); g.fillStyle = "rgba(30,30,20,0.4)"; g.fillRect(0, 60, 64, 4); }, [1, 1]), 0xffffff, { flat: true });
  const madeira = mat(tex(16, 32, (g) => { noise(g, 16, 32, [92, 58, 34], 20, 15); g.fillStyle = "rgba(40,20,8,0.5)"; for (let x = 0; x < 16; x += 4) g.fillRect(x, 0, 1, 32); }), 0xffffff);
  const lencol = mat(tex(32, 32, (g) => { noise(g, 32, 32, [120, 30, 34], 18, 16, 2); g.fillStyle = "rgba(240,210,150,0.7)"; for (let y = 3; y < 32; y += 8) for (let x = (y % 16 ? 2 : 6); x < 32; x += 8) { g.fillRect(x, y, 3, 1); g.fillRect(x + 1, y - 1, 1, 3); } }, [2, 2]), 0xffffff);
  const metal = mat(null, 0x2a2c30);

  // piso, teto, paredes
  const p = plane(5, 5, piso); p.rotation.x = -Math.PI / 2; cena.add(p);
  const tt = plane(5, 5, mat(tex(16, 16, (g) => noise(g, 16, 16, [170, 165, 150], 12, 14)), 0xffffff)); tt.rotation.x = Math.PI / 2; tt.position.y = 2.6; cena.add(tt);
  const pa = (w, h, x, y, z, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h, 4, 4), parede); m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; m.castShadow = true; const uv = m.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / 1.6, uv.getY(i) * h / 1.6); cena.add(m); return m; };
  pa(5, 2.6, 0, 1.3, -2.5, 0); pa(5, 2.6, -2.5, 1.3, 0, Math.PI / 2); pa(5, 2.6, 0, 1.3, 2.5, Math.PI);
  // parede da janela (x = 2.5), abertura de z -0.9 a 0.3, y 1.0 a 2.0
  pa(1.6, 2.6, 2.5, 1.3, -1.7, -Math.PI / 2); pa(2.2, 2.6, 2.5, 1.3, 1.4, -Math.PI / 2);
  pa(1.2, 1.0, 2.5, 0.5, -0.3, -Math.PI / 2); pa(1.2, 0.6, 2.5, 2.3, -0.3, -Math.PI / 2);
  for (const lado of [1]) { const pp = pa(1.2, 2.6, 2.5, 1.3, -0.3, Math.PI / 2); pp.visible = false; pp.castShadow = false; }
  // vista: céu noturno avermelhado e muro
  const c = ceu([[0, "#020206"], [0.38, "#140810"], [0.5, "#4a1410"], [0.55, "#8a3010"], [1, "#100404"]], 21, 40); c.scale.setScalar(0.1); c.position.set(2.5, 1, 0); cena.add(c);
  boxM(0.3, 2.4, 6, mat(tex(32, 32, (g) => { noise(g, 32, 32, [60, 56, 52], 20, 30, 2); }), 0xffffff), 4.6, 1.2, -0.3, cena, 2);
  // grade da janela (projeta sombra)
  for (let i = 0; i < 5; i++) cyl(0.015, 0.015, 1.0, 5, metal, 2.52, 1.5, -0.8 + i * 0.25, cena);
  for (let i = 0; i < 3; i++) { const b = cyl(0.015, 0.015, 1.2, 5, metal, 2.52, 1.02 + i * 0.48, -0.3, cena); b.rotation.x = Math.PI / 2; }
  // cortina rasgada de lado
  const cort = mat(tex(16, 32, (g) => { noise(g, 16, 32, [90, 70, 50], 20, 18, 2); g.fillStyle = "rgba(0,0,0,0.3)"; for (let x = 0; x < 16; x += 3) g.fillRect(x, 0, 1, 32); }), 0xffffff, { double: true });
  const ct = new THREE.Mesh(new THREE.PlaneGeometry(0.45, 2.0, 6, 3), cort); const cp = ct.geometry.attributes.position;
  for (let i = 0; i < cp.count; i++) cp.setZ(i, Math.sin(cp.getX(i) * 40) * 0.03); ct.geometry.computeVertexNormals();
  ct.position.set(2.42, 1.55, -1.1); ct.rotation.y = -Math.PI / 2; ct.castShadow = true; cena.add(ct);

  // cama
  const cama = new THREE.Group(); cama.position.set(0.9, 0, -1.25); cena.add(cama);
  boxM(1.0, 0.35, 2.0, madeira, 0, 0.175, 0, cama, 0.5);
  boxM(1.04, 0.85, 0.07, madeira, 0, 0.42, -1.03, cama, 0.5);
  box(0.96, 0.16, 1.94, mat(tex(8, 8, (g) => noise(g, 8, 8, [190, 180, 160], 16, 17)), 0xffffff), 0, 0.43, 0, cama);
  esfera(0.3, 8, 5, mat(null, 0xb0a898), 0, 0.56, -0.78, cama, [0.95, 0.28, 0.55]);
  // coberta: plano deformado (dobras)
  const cg = new THREE.BoxGeometry(1.04, 0.22, 1.28, 6, 1, 8); const pos = cg.attributes.position;
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i); if (pos.getY(i) > 0) pos.setY(i, pos.getY(i) + Math.sin(z * 9 + x * 3) * 0.025 + (Math.abs(x) < 0.3 ? 0.04 : 0)); }
  cg.computeVertexNormals();
  const cob = new THREE.Mesh(cg, lencol); cob.position.set(0, 0.62, 0.36); cob.castShadow = cob.receiveShadow = true; cama.add(cob);

  // criado-mudo, celular, copo, santinho
  const cm = new THREE.Group(); cm.position.set(-0.02, 0, -2.1); cena.add(cm);
  boxM(0.45, 0.55, 0.4, madeira, 0, 0.275, 0, cm, 0.5);
  cyl(0.04, 0.035, 0.11, 8, mat(null, 0xd0d8d0, { transp: true, opacity: 0.6 }), 0.13, 0.605, -0.08, cm);
  const telaTex = tex(64, 128, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, "#0a1830"); gr.addColorStop(1, "#1a0a20"); g.fillStyle = gr; g.fillRect(0, 0, 64, 128);
    g.fillStyle = "#ffffff"; g.font = "bold 19px monospace"; g.textAlign = "center"; g.fillText("04:30", 32, 40);
    g.font = "7px monospace"; g.fillStyle = "#a8c8ff"; g.fillText("ALARME", 32, 54);
    g.fillStyle = "#e03030"; g.beginPath(); g.arc(18, 100, 8, 0, 7); g.fill(); g.fillStyle = "#30c050"; g.beginPath(); g.arc(46, 100, 8, 0, 7); g.fill();
  });
  telaTex.wrapS = telaTex.wrapT = THREE.ClampToEdgeWrapping; telaTex.center.set(0.5, 0.5); telaTex.rotation = -Math.PI / 2; telaTex.repeat.set(1, -1);
  const telaMat = mat(null, 0x000000, { emissive: 0xffffff, ei: 1, solo: 1 }); telaMat.emissiveMap = telaTex;
  box(0.08, 0.012, 0.16, mat(null, 0x0a0a0a), -0.06, 0.556, 0.05, cm);
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.14), telaMat); tela.rotation.x = -Math.PI / 2; tela.rotation.z = Math.PI / 2; tela.position.set(-0.06, 0.5635, 0.05); cm.add(tela);
  // guarda-roupa, ventilador, cadeira com roupa, quadro de santo
  boxM(0.6, 2.0, 1.4, madeira, -2.15, 1.0, -0.8, cena, 0.5);
  box(0.62, 0.02, 0.02, mat(null, 0x1a1008), -2.15, 1.0, -0.8, cena);
  const vent = new THREE.Group(); vent.position.set(-1.3, 0, 0.6); vent.rotation.y = 0.7; cena.add(vent);
  cyl(0.2, 0.22, 0.05, 10, mat(null, 0x2a2a2e), 0, 0.03, 0, vent); cyl(0.018, 0.018, 1.1, 6, mat(null, 0x8a8a8a), 0, 0.6, 0, vent);
  const mot = cyl(0.09, 0.09, 0.15, 10, mat(null, 0x2a2a2e), 0, 1.2, 0, vent); mot.rotation.x = Math.PI / 2;
  const gr = new THREE.Mesh(new THREE.TorusGeometry(0.25, 0.01, 4, 16), mat(null, 0xb0b0b0)); gr.position.set(0, 1.2, 0.13); vent.add(gr);
  const helice = new THREE.Group(); helice.position.set(0, 1.2, 0.11); vent.add(helice);
  for (let i = 0; i < 3; i++) { const h = esfera(0.11, 6, 4, mat(null, 0x3a7ab0), 0, 0.12, 0, null, [0.6, 1, 0.08]); const gp = new THREE.Group(); gp.rotation.z = i * 2.094; gp.add(h); helice.add(gp); }
  const cad = new THREE.Group(); cad.position.set(-0.7, 0, 1.6); cad.rotation.y = 2.6; cena.add(cad);
  box(0.42, 0.04, 0.42, mat(null, 0x8a2a20), 0, 0.45, 0, cad);
  for (const [x, z] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) cyl(0.015, 0.015, 0.45, 5, metal, x, 0.22, z, cad);
  box(0.42, 0.4, 0.03, mat(null, 0x8a2a20), 0, 0.68, -0.2, cad);
  box(0.48, 0.5, 0.02, mat(null, 0x3a4a6a), 0.02, 0.66, -0.17, cad).rotation.z = -0.1; // uniforme pendurado
  box(0.3, 0.4, 0.02, mat(tex(16, 24, (g) => { g.fillStyle = "#2a1a10"; g.fillRect(0, 0, 16, 24); g.fillStyle = "#c89a50"; g.fillRect(2, 2, 12, 20); g.fillStyle = "#6a3020"; g.fillRect(5, 5, 6, 7); g.fillStyle = "#e0c0a0"; g.fillRect(6, 6, 4, 4); g.fillStyle = "#3050a0"; g.fillRect(4, 12, 8, 9); }), 0xffffff), -0.9, 1.75, -2.49, cena);
  box(0.1, 0.02, 0.25, mat(null, 0x1a40a0), 0.25, 0.01, 0.2, cena).rotation.y = 0.3;
  box(0.1, 0.02, 0.25, mat(null, 0x1a40a0), 0.4, 0.01, 0.35, cena).rotation.y = -0.2;

  // luzes
  cena.add(new THREE.HemisphereLight(0x302840, 0x100808, 0.35));
  const sp = new THREE.SpotLight(0xff8a3a, 60, 14, 0.45, 0.5, 1.6); sp.position.set(5.5, 2.9, 0.2); sp.target.position.set(0.3, 1.0, -1.1);
  sp.castShadow = true; sp.shadow.mapSize.set(1536, 1536); sp.shadow.bias = -0.0008; cena.add(sp, sp.target);
  const fill = new THREE.PointLight(0x5a78c0, 1.6, 3.2, 1.2); fill.position.set(1.7, 1.7, -0.4); cena.add(fill);
  const luzCel = new THREE.PointLight(0x8fd0ff, 2, 2.8, 1.5); luzCel.position.set(0.85, 0.8, -2.0); cena.add(luzCel);

  const bon = criaBoneco({ camisa: 0xc8c4b8, calca: 0x2a3550, seed: 4 });
  bon.position.set(0.9, 0.62 - 0.95, -1.15); cena.add(bon);
  bon.userData.J.pee.visible = bon.userData.J.ped.visible = false;
  return { cena, bon, telaMat, luzCel, helice, tela, cm };
}

export const DEITADO = pose({ qx: -Math.PI / 2, px: 0.12, beZ: 0.2, bdZ: -0.2, ceX: -0.3, cdX: -0.3 });
export const ALCANCA = pose({ qx: -Math.PI / 2, px: -0.05, py: 0.55, cy: 0.25, beZ: 0.2, ceX: -0.3, bdX: -0.5, bdZ: -1.25, cdX: -0.2 });
export const SENTADO = pose({ qx: -0.08, cx: 0.22, px: 0.3, peX: -Math.PI / 2 + 0.08, pdX: -Math.PI / 2 + 0.08, beX: -0.25, beZ: 0.12, ceX: -0.7, bdX: -0.25, bdZ: -0.12, cdX: -0.7 });
export const MAO = pose({ qx: -0.1, cx: 0.32, px: 0.35, py: 0.12, peX: -Math.PI / 2 + 0.08, pdX: -Math.PI / 2 + 0.08, beX: -0.3, beZ: 0.12, ceX: -0.8, bdX: -1.0, bdY: 0.3, bdZ: 0.35, cdX: -2.15 });
export const OLHA = pose({ qx: -0.08, cx: 0.18, cy: 0.25, px: -0.02, py: 0.75, peX: -Math.PI / 2 + 0.08, pdX: -Math.PI / 2 + 0.08, beX: -0.25, beZ: 0.12, ceX: -0.7, bdX: -0.25, bdZ: -0.12, cdX: -0.7 });

export function quadroQuarto(Q, t, cam) {
  const toca = t < 3.0;
  const pis = toca ? (Math.floor(t * 4) % 2 ? 1 : 0.35) : clamp(1 - (t - 3.0) * 0.5, 0.2, 1);
  Q.telaMat.emissiveIntensity = pis; Q.luzCel.intensity = 2.2 * pis;
  Q.helice.rotation.z = t * 22;
  let p;
  if (t < 1.8) p = DEITADO;
  else if (t < 3.0) p = mistura(DEITADO, ALCANCA, seg(t, 1.8, 2.6));
  else if (t < 3.6) p = mistura(ALCANCA, DEITADO, seg(t, 3.0, 3.6));
  else if (t < 5.2) p = mistura(DEITADO, SENTADO, seg(t, 3.8, 5.2));
  else if (t < 6.6) p = mistura(SENTADO, MAO, seg(t, 5.3, 6.0));
  else p = mistura(MAO, OLHA, seg(t, 6.6, 7.3));
  p = { ...p, y: p.y + Math.sin(t * 1.5) * 0.004 };
  aplica(Q.bon, p);
  olhos(Q.bon, t < 0.9 ? "fechado" : t < 1.0 ? "meio" : t < 5.2 ? (Math.floor(t * 3) % 7 === 0 ? "fechado" : "meio") : t < 6.6 ? "fechado" : "vidrado");

  cam.fov = 66; cam.updateProjectionMatrix();
  if (t < 5.0) {
    const k = ease(t / 5.0);
    cam.position.set(lerp(2.2, 1.95, k), lerp(1.75, 1.5, k), lerp(0.6, 0.1, k));
    cam.lookAt(lerp(0.5, 0.75, k), lerp(0.6, 0.85, k), lerp(-1.7, -1.5, k));
  } else {
    // aproxima do rosto: ele vira e encara a câmera
    const k = ease((t - 5.0) / 3.0);
    cam.position.set(lerp(1.95, 1.75, k), lerp(1.5, 1.5, k), lerp(0.1, -0.5, k));
    cam.lookAt(lerp(0.75, 0.88, k), lerp(0.85, 1.32, k), lerp(-1.5, -1.05, k));
  }
}
