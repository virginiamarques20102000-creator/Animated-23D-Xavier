// Rua de madrugada, chovendo: Zé sentado no meio-fio, debaixo do toldo de um mercadinho fechado (porta de
// aço pichada), cruz verde de farmácia piscando, poste de sódio do outro lado — onde a sombra dele espera.
import * as THREE from "three";
import { mat, tex, noise, stains, box, boxM, plane, cyl, esfera, lerp, clamp, rng } from "./motor.js";
import { criaBoneco, pose, aplica, olhos, boca, fecharMao } from "./boneco.js";
import { criaZe, papel, holeriteTex } from "./h_comum.js";

export function criaRua() {
  const cena = new THREE.Scene();
  cena.background = new THREE.Color(0x020306);
  cena.fog = new THREE.FogExp2(0x05070c, 0.11);
  const R = rng(500);
  const asfalto = mat(tex(64, 64, (g) => { noise(g, 64, 64, [30, 32, 36], 14, 501, 2); stains(g, 64, 64, "rgb(10,10,12)", 20, 502, 0.4); g.fillStyle = "rgba(200,190,140,0.5)"; g.fillRect(30, 0, 3, 22); g.fillRect(30, 40, 3, 22); }, [2, 4]), 0xffffff);
  const calcada = mat(tex(32, 32, (g) => { noise(g, 32, 32, [104, 100, 94], 14, 503, 2); g.fillStyle = "rgba(30,30,30,0.7)"; for (let i = 0; i < 32; i += 16) { g.fillRect(i, 0, 1, 32); g.fillRect(0, i, 32, 1); } }, [6, 2]), 0xffffff);
  const muro = mat(tex(32, 32, (g) => { noise(g, 32, 32, [120, 112, 100], 16, 504, 2); stains(g, 32, 32, "rgb(30,40,30)", 18, 505, 0.4); }), 0xffffff);
  const aco = mat(tex(32, 32, (g) => {
    noise(g, 32, 32, [110, 112, 116], 8, 506, 1); g.fillStyle = "rgba(0,0,0,0.45)"; for (let y = 0; y < 32; y += 2) g.fillRect(0, y, 32, 1);
    const cores = ["#c03030", "#3060c0", "#e0e0e0", "#30a040"]; for (let i = 0; i < 9; i++) { g.fillStyle = cores[i % 4]; g.globalAlpha = 0.7; g.fillRect(2 + (i * 11) % 26, 14 + (i * 5) % 12, 2 + (i % 3) * 2, 1 + (i % 2)); }
    g.globalAlpha = 1; g.fillStyle = "#101010"; g.font = "bold 7px monospace"; g.fillText("ZE", 4, 24);
  }), 0xffffff);

  // rua (x de -6 a 6, a rua corre em x), calçada de cá (z>1.2) e de lá (z<-3)
  const rua = plane(30, 4.2, asfalto, [10, 1.4]); rua.rotation.x = -Math.PI / 2; rua.position.set(0, 0, -0.9); cena.add(rua);
  const c1 = boxM(30, 0.16, 2.6, calcada, 0, 0.08, 2.5, cena, 1);
  const c2 = boxM(30, 0.16, 2.6, calcada, 0, 0.08, -4.3, cena, 1);
  // fachadas do lado de cá: mercadinho fechado e farmácia
  boxM(4.0, 3.2, 0.3, muro, 0, 1.6, 3.9, cena, 1);
  boxM(3.0, 2.4, 0.05, aco, -0.3, 1.25, 3.72, cena, 1.2);
  boxM(4.0, 0.06, 1.1, mat(null, 0x7a2020), 0, 2.65, 3.2, cena, 1).rotation.x = -0.15; // toldo
  box(3.0, 0.4, 0.05, mat(tex(64, 8, (g) => { g.fillStyle = "#e8d020"; g.fillRect(0, 0, 64, 8); g.fillStyle = "#a01010"; g.font = "bold 7px monospace"; g.fillText("MERCADINHO BOM PRECO", 1, 7); }), 0xffffff), -0.3, 2.95, 3.72, cena);
  boxM(3.0, 3.2, 0.3, muro, 3.6, 1.6, 3.9, cena, 1);
  const cruzMat = mat(null, 0x000000, { emissive: 0x20ff60, ei: 3, solo: 1 });
  const cruz = new THREE.Group(); cruz.position.set(2.6, 2.6, 3.4); cena.add(cruz);
  box(0.42, 0.13, 0.06, cruzMat, 0, 0, 0, cruz, false); box(0.13, 0.42, 0.06, cruzMat, 0, 0, 0, cruz, false);
  const luzCruz = new THREE.PointLight(0x30ff70, 2.5, 6, 1.3); luzCruz.position.set(2.4, 2.3, 3.0); cena.add(luzCruz);
  // do outro lado: muro, portão, poste de sódio
  boxM(30, 2.6, 0.3, muro, 0, 1.3, -5.6, cena, 1);
  box(1.8, 2.1, 0.06, mat(null, 0x1a2a3a), -2.5, 1.2, -5.43, cena);
  const poste = new THREE.Group(); poste.position.set(-0.6, 0, -3.5); cena.add(poste);
  cyl(0.06, 0.09, 6.5, 6, mat(null, 0x707070), 0, 3.25, 0, poste);
  const braco = cyl(0.04, 0.04, 1.4, 5, mat(null, 0x707070), 0, 6.3, 0.6, poste); braco.rotation.x = Math.PI / 2;
  const lamp = mat(null, 0x000000, { emissive: 0xffa040, ei: 3, solo: 1 }); box(0.3, 0.08, 0.5, lamp, 0, 6.2, 1.3, poste, false);
  const sodio = new THREE.SpotLight(0xff9a40, 120, 12, 0.5, 0.6, 1.3); sodio.position.set(-0.6, 6.15, -2.2); sodio.target.position.set(-0.6, 0, -2.6); sodio.castShadow = true; sodio.shadow.mapSize.set(1024, 1024); cena.add(sodio, sodio.target);
  // fios
  for (const y of [6.0, 6.25]) { const f = cyl(0.008, 0.008, 30, 3, mat(null, 0x080808), 0, y, -3.4, cena); f.rotation.z = Math.PI / 2; }
  // poças que refletem o neon e o poste
  const poca = (x, z, w, d, cor) => { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 10), mat(null, 0x000000, { emissive: cor, ei: 0.35, transp: true, opacity: 0.85, solo: 1 })); m.rotation.x = -Math.PI / 2; m.scale.set(w, d, 1); m.position.set(x, 0.005, z); cena.add(m); return m; };
  const pocas = [poca(1.4, 0.4, 0.9, 0.4, 0x30ff70), poca(-0.6, -1.8, 1.3, 0.6, 0xff9a40), poca(-2.2, 0.2, 0.7, 0.3, 0xff9a40), poca(0.4, 1.05, 0.45, 0.14, 0x30ff70)];

  cena.add(new THREE.HemisphereLight(0x304060, 0x080808, 0.3));
  const rosto = new THREE.PointLight(0xffa060, 1.6, 2.5, 1.3); rosto.position.set(0.2, 1.1, 0.5); cena.add(rosto);
  const raio = new THREE.DirectionalLight(0xc0d0ff, 0); raio.position.set(-5, 10, 4); cena.add(raio);

  // chuva: segmentos caindo
  const NC = 2600; const cp = new Float32Array(NC * 6); const sem = [];
  for (let i = 0; i < NC; i++) sem.push([(R() - 0.5) * 12, R() * 7, (R() - 0.5) * 10 - 0.5, 0.8 + R() * 0.4]);
  const cg = new THREE.BufferGeometry(); cg.setAttribute("position", new THREE.BufferAttribute(cp, 3));
  const chuva = new THREE.LineSegments(cg, new THREE.LineBasicMaterial({ color: 0x9aaac0, transparent: true, opacity: 0.45 })); chuva.frustumCulled = false; cena.add(chuva);
  // gotas pingando do toldo
  // ondas nas poças
  const aneis = []; for (let i = 0; i < 18; i++) { const a = new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 12), mat(null, 0x000000, { emissive: 0x8090a0, ei: 0.5, transp: true, opacity: 0.4, double: true, solo: 1 })); a.rotation.x = -Math.PI / 2; cena.add(a); aneis.push({ a, x: (R() - 0.5) * 4, z: (R() - 0.5) * 3 - 0.6, f: R() }); }

  const bon = criaZe(); bon.position.set(0.35, 0.16, 1.45); bon.rotation.y = Math.PI; cena.add(bon);
  const moedas = new THREE.Group(); cena.add(moedas);
  const ouro = mat(null, 0xd8b048), prata = mat(null, 0xc8ccd0);
  [[0, 0, 0, ouro], [0.026, 0.006, 0.012, prata], [-0.022, 0.009, -0.008, ouro], [0.004, 0.013, -0.024, prata]].forEach(([x, y, z, m], i) => { const c = cyl(0.012 - (i === 3 ? 0.002 : 0), 0.012, 0.003, 12, m, x, y, z, moedas); c.rotation.set(0.2 * i, 0, 0.15 * i); if (i % 2) { const n = cyl(0.007, 0.007, 0.0035, 10, i === 1 ? ouro : prata, x, y, z, moedas); n.rotation.copy(c.rotation); } });
  // a sombra do outro lado da rua
  const sombra = criaBoneco({ camisaTex: tex(8, 8, (k) => noise(k, 8, 8, [18, 18, 22], 6, 405)), calca: 0x0a0a0e, sapato: 0x050505, pele: [38, 30, 30], cabelo: [6, 6, 6], seed: 4, bigode: true, idade: 1, mancha: false });
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.075, 6, 4), mat(null, 0x000000, { emissive: 0xff1808, ei: 4, solo: 1 })); e.position.set(s * 0.31, 0.12, 0.86); sombra.userData.J.cab.add(e); }
  sombra.position.set(-0.6, 0.16, -3.25); sombra.scale.setScalar(1.15); cena.add(sombra);
  const olhoLuz = new THREE.PointLight(0xff2010, 0.8, 1.2, 1.5); cena.add(olhoLuz);
  // holerite na sarjeta
  const pap = papel(0.21, 0.28, holeriteTex()); pap.rotation.x = -Math.PI / 2 + 0.03; pap.rotation.z = 0.5 + Math.PI; pap.position.set(0.95, 0.008, 1.05); cena.add(pap);
  return { cena, bon, moedas, sombra, olhoLuz, chuva, sem, cp, cg, aneis, cruzMat, luzCruz, raio, pap, pocas };
}

const SENTA = pose({ y: -0.8, cx: 0.35, px: 0.45, peX: -2.0, pdX: -2.0, jeX: 2.4, jdX: 2.4, peZ: 0.1, pdZ: -0.1, beX: -0.35, beZ: 0.12, ceX: -1.5, bdX: -0.4, bdZ: -0.25, cdX: -0.9 });
const OLHA = pose({ ...SENTA, cx: 0.12, px: -0.1 });
const _v = new THREE.Vector3();

export function quadroRua(Rr, u, olharFrente = 0) {
  // chuva
  for (let i = 0; i < Rr.sem.length; i++) {
    const [x, y0, z, v] = Rr.sem[i]; const y = ((y0 - u * 9 * v) % 7 + 7) % 7;
    Rr.cp.set([x + 0.1, y, z, x + 0.1 - 0.02, y + 0.3, z], i * 6);
  }
  Rr.cg.attributes.position.needsUpdate = true;
  Rr.aneis.forEach((o) => { const f = (u * 1.4 + o.f) % 1; o.a.position.set(o.x, 0.01, o.z); o.a.scale.setScalar(0.02 + f * 0.12); o.a.material.opacity = 0.45 * (1 - f); });
  // neon falhando
  const k = Math.floor(u * 20); const r = Math.abs(Math.sin(k * 91.7) * 4375.5) % 1;
  const nf = r > 0.9 ? 0.15 : 1; Rr.cruzMat.emissiveIntensity = 3 * nf; Rr.luzCruz.intensity = 2.5 * nf;
  Rr.pocas[0].material.emissiveIntensity = 0.35 * nf; Rr.pocas[3].material.emissiveIntensity = 0.35 * nf;
  // Zé
  const p = { ...(olharFrente ? { ...OLHA } : SENTA) };
  p.y += Math.sin(u * 1.2) * 0.004;
  aplica(Rr.bon, p); fecharMao(Rr.bon, 0.15, "e"); fecharMao(Rr.bon, 0.5, "d");
  olhos(Rr.bon, olharFrente ? "arregalado" : u % 3.1 < 0.12 ? "fechado" : "meio");
  Rr.bon.updateMatrixWorld(true); Rr.bon.userData.J.palmae.getWorldPosition(_v);
  Rr.moedas.position.copy(_v).add(new THREE.Vector3(0, 0.022, 0));
  // sombra parada, respirando
  aplica(Rr.sombra, pose({ px: -0.05 + Math.sin(u * 0.8) * 0.01, py: 0.15, beZ: 0.05, bdZ: -0.05 }));
  olhos(Rr.sombra, "arregalado"); boca(Rr.sombra, "fechada");
  Rr.sombra.updateMatrixWorld(true); Rr.sombra.userData.J.cab.getWorldPosition(_v); Rr.olhoLuz.position.copy(_v).add(new THREE.Vector3(0, 0, 0.25));
}
