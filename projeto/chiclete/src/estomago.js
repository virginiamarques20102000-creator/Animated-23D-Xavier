// Dentro do estômago: túnel rosa/vermelho low poly e molhado, que se contrai em ondas (peristaltismo),
// suco gástrico verde no fundo com bolhas, o chiclete rosa e pedaços de comida (feijão, arroz, pão)
// sendo empurrados juntos para a frente.
import * as THREE from "three";
import { mat, tex, noise, stains, esfera, box, rng } from "../../ps1b/src/motor.js";

export function criaEstomago(op = {}) {
  const dream = !!op.dream;
  const cena = new THREE.Scene();
  cena.background = new THREE.Color(dream ? 0x100428 : 0x200406);
  cena.fog = new THREE.FogExp2(dream ? 0x2a0a50 : 0x3a0a0c, 0.16);
  const R = rng(700);
  const parede = mat(tex(64, 64, (g) => {
    noise(g, 64, 64, dream ? [150, 50, 170] : [176, 58, 66], 30, 701, 2); stains(g, 64, 64, dream ? "rgb(60,20,120)" : "rgb(110,20,34)", 50, 702, 0.45); stains(g, 64, 64, dream ? "rgb(255,120,220)" : "rgb(230,120,130)", 30, 703, 0.35);
    g.strokeStyle = "rgba(90,10,20,0.6)"; g.lineWidth = 1; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(0, i * 7 + 3); for (let x = 0; x < 64; x += 8) g.lineTo(x, i * 7 + 3 + Math.sin(x * 0.4 + i) * 3); g.stroke(); }
  }, [3, 8]), 0xffffff, { double: true, emissive: dream ? 0x2a0640 : 0x300608, ei: 1 });
  parede.side = THREE.BackSide;
  const COMP = 26, SEGS = 52, RAD = 18;
  const geo = new THREE.CylinderGeometry(1.6, 1.6, COMP, RAD, SEGS, true); geo.rotateX(Math.PI / 2);
  const base = geo.attributes.position.array.slice();
  const tubo = new THREE.Mesh(geo, parede); tubo.receiveShadow = true; cena.add(tubo);
  // dobras (rugas gástricas): anéis grossos
  const dobras = [];
  for (let i = 0; i < 14; i++) { const d = new THREE.Mesh(new THREE.TorusGeometry(1.45, 0.16, 5, 16), mat(null, dream ? 0xa040c0 : 0xb03844, { emissive: dream ? 0x300850 : 0x2a0408 })); d.position.z = -COMP / 2 + i * 2 + 1; d.rotation.z = R() * 3; cena.add(d); dobras.push(d); }
  // suco gástrico
  const suco = new THREE.Mesh(new THREE.PlaneGeometry(4, COMP, 8, 40), mat(null, dream ? 0x20e0ff : 0x6a9a20, { emissive: dream ? 0x0890b0 : 0x2a4a08, ei: 1.2, transp: true, opacity: 0.85, solo: 1 }));
  suco.rotation.x = -Math.PI / 2; suco.position.y = -0.95; cena.add(suco);
  const sb = suco.geometry.attributes.position.array.slice();
  const bolhas = []; for (let i = 0; i < 40; i++) { const b = esfera(0.03 + R() * 0.05, 6, 4, mat(null, 0xb8e060, { emissive: 0x405a10, transp: true, opacity: 0.8, solo: 1 }), 0, 0, 0, cena); bolhas.push({ b, x: (R() - 0.5) * 2.2, z: (R() - 0.5) * 20, f: R() }); }

  // chiclete: bolota rosa amassada
  const cg = new THREE.IcosahedronGeometry(0.28, 1); const p = cg.attributes.position;
  for (let j = 0; j < p.count; j++) { const k = 1 + Math.sin(p.getX(j) * 13) * Math.cos(p.getY(j) * 11) * 0.18; p.setXYZ(j, p.getX(j) * k * 1.2, p.getY(j) * k * 0.8, p.getZ(j) * k); }
  cg.computeVertexNormals();
  const chiclete = new THREE.Mesh(cg, mat(null, 0xff70b0, { emissive: 0x501830 })); chiclete.castShadow = true; cena.add(chiclete);
  // olhinhos esbugalhados no chiclete
  const pupilas = [];
  for (const s of [-1, 1]) { const o = esfera(0.075, 10, 8, mat(null, 0xffffff, { emissive: 0x303030 }), s * 0.1, 0.12, 0.22, chiclete); const p = esfera(0.035, 8, 6, mat(null, 0x101010), 0, 0, 0.055, o); pupilas.push(p); }
  // comida
  const feijao = mat(null, 0x4a2418), arroz = mat(null, 0xf0ece0), pao = mat(tex(8, 8, (g) => noise(g, 8, 8, [214, 168, 100], 30, 704, 1)), 0xffffff), alface = mat(null, 0x6ab040, { double: true });
  const comida = [];
  for (let i = 0; i < 70; i++) {
    const tipo = i % 5; let m;
    if (tipo === 0 || tipo === 1) m = esfera(0.06, 6, 4, feijao, 0, 0, 0, cena, [1.5, 0.9, 1]);
    else if (tipo === 2) m = esfera(0.03, 5, 3, arroz, 0, 0, 0, cena, [2.2, 0.8, 0.8]);
    else if (tipo === 3) m = box(0.14, 0.12, 0.12, pao, 0, 0, 0, cena);
    else { m = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.16, 2, 2), alface); cena.add(m); }
    comida.push({ m, x: (R() - 0.5) * 1.8, y: -0.75 + R() * 0.5, z: (R() - 0.5) * 16, r: R() * 6, v: 0.6 + R() * 0.5 });
  }
  // amigo feijão (com olhinhos e boca)
  const amigo = esfera(0.16, 9, 7, feijao, 0, -10, 0, cena, [1.5, 1, 1]);
  for (const s of [-1, 1]) { const o = esfera(0.05, 8, 6, mat(null, 0xffffff, { emissive: 0x303030 }), s * 0.06, 0.06, 0.13, amigo); esfera(0.024, 6, 4, mat(null, 0x101010), 0, 0, 0.04, o); }
  const sorriso = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.01, 4, 10, Math.PI), mat(null, 0x101010)); sorriso.position.set(0, -0.03, 0.15); sorriso.rotation.z = Math.PI; amigo.add(sorriso);
  cena.add(new THREE.HemisphereLight(dream ? 0xc090ff : 0xff9090, dream ? 0x102040 : 0x401010, 0.9));
  const lanterna = new THREE.PointLight(0xffd0c0, 9, 9, 1.4); cena.add(lanterna);
  const brilho = new THREE.PointLight(0xff5060, 3, 6, 1.5); brilho.position.set(0, 0.8, -6); cena.add(brilho);
  return { cena, tubo, geo, base, COMP, dobras, suco, sb, bolhas, chiclete, comida, lanterna, pupilas, amigo };
}

// onda de contração que anda para -z
export function quadroEstomago(E, u, cam) {
  const a = E.geo.attributes.position.array;
  for (let i = 0; i < a.length; i += 3) {
    const x = E.base[i], y = E.base[i + 1], z = E.base[i + 2];
    const onda = 1 - 0.22 * Math.max(0, Math.sin(z * 0.55 + u * 3.2)) - 0.05 * Math.sin(Math.atan2(y, x) * 5 + z);
    a[i] = x * onda; a[i + 1] = y * onda;
  }
  E.geo.attributes.position.needsUpdate = true; E.geo.computeVertexNormals();
  E.dobras.forEach((d) => { const s = 1 - 0.2 * Math.max(0, Math.sin(d.position.z * 0.55 + u * 3.2)); d.scale.set(s, s, 1); });
  const sa = E.suco.geometry.attributes.position.array;
  for (let i = 0; i < sa.length; i += 3) sa[i + 2] = Math.sin(E.sb[i] * 3 + u * 2) * 0.03 + Math.sin(E.sb[i + 1] * 1.5 - u * 3) * 0.04;
  E.suco.geometry.attributes.position.needsUpdate = true;
  E.bolhas.forEach((o) => { const f = (u * 0.7 + o.f) % 1; o.b.position.set(o.x, -0.95 + f * 0.08, o.z); o.b.scale.setScalar(f < 0.85 ? 1 : (1 - f) * 6); });
  const avanco = u * 0.9;
  E.chiclete.position.set(Math.sin(u * 1.3) * 0.08, -0.62 + Math.sin(u * 2.1) * 0.04, 2 - avanco);
  E.chiclete.rotation.set(Math.sin(u * 0.9) * 0.25, Math.sin(u * 0.6) * 0.5, Math.sin(u) * 0.2);
  E.pupilas.forEach((p, i) => p.position.set(Math.sin(u * 7 + i) * 0.025, Math.cos(u * 5.3 + i * 2) * 0.025, 0.055));
  E.comida.forEach((c) => {
    const z = ((c.z - avanco * c.v + 8) % 16 + 16) % 16 - 8 + E.chiclete.position.z;
    c.m.position.set(c.x, c.y + Math.sin(u * 2 + c.r) * 0.03, z); c.m.rotation.set(c.r + u * 0.5, c.r * 2 + u * 0.3, 0);
  });
  E.lanterna.position.copy(cam.position).add(new THREE.Vector3(0.3, 0.4, 0));
}
