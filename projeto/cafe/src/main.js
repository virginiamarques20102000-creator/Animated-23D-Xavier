// "A história do café" (20 s): 1727, o sargento Palheta traz as mudas escondidas num buquê.
// Mesmo motor do teste do Lampião: mundo realista (HDRI, texturas fotografadas, modelos escaneados), luz e cor
// medidas nos 3 MP4 de referência, bonecos 2D iluminados pela cena, câmera em golpes, física simulada.
import * as THREE from "three";
import { EffectComposer, RenderPass, EffectPass, DepthOfFieldEffect, BloomEffect, ToneMappingEffect, ToneMappingMode, VignetteEffect } from "postprocessing";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { clamp, lerp, smooth, hash, camKeys, tremida, simular } from "./util.js";
import { Mundo, altura, GAIOLA, PISO, CAFEZAL } from "./mundo.js";
import { Boneco, POSE_PADRAO, passo } from "./boneco.js";
import { PALHETA, FRANCES, ESPOSA } from "./figurinos.js";
import { Atmosfera, Grade } from "./efeitos.js";
import * as TX from "./texturas.js";

export const DUR = 20.6;
const W = { ano: 0.3, brasil: 1.86, unico: 2.6, cafe1: 3.1, franceses: 4.28, guardavam: 4.76, mudas: 5.4, sete: 5.78, chaves: 6.08, guiana: 6.66, ai: 7.66, sargento: 7.98, francisco: 8.36, palheta: 9.2, foi: 9.54, la: 9.92, despedida: 10.94, esposa: 11.64, governador: 12.02, deu: 12.5, buque: 13.06, flores: 13.46, escondidas: 14.6, meio: 15.2, estavam: 15.58, mudas2: 16.04, cafe2: 16.38, hoje: 17.38, brasil2: 17.86, maior: 18.5, cafe3: 19.24, mundo: 19.6 };
const LEGENDAS = [["Em 1727,", 0], ["o Brasil", 1.84], ["não tinha", 2.1], ["um único", 2.44], ["pé de", 2.78], ["café.", 3.1], ["Os franceses", 4.16], ["guardavam", 4.76], ["as mudas", 5.26], ["a sete", 5.68], ["chaves,", 6.08], ["na Guiana.", 6.44], ["Aí, o", 7.66], ["sargento", 7.98], ["Francisco", 8.36], ["de Melo", 8.74], ["Palheta", 9.2], ["foi até lá.", 9.54], ["E, na", 10.72], ["despedida,", 10.94], ["a esposa", 11.58], ["do governador", 11.92], ["deu pra ele", 12.5], ["um buquê", 12.94], ["de flores.", 13.36], ["Escondidas", 14.6], ["no meio,", 15.04], ["estavam", 15.58], ["as mudas", 15.88], ["de café.", 16.28], ["Hoje,", 17.38], ["o Brasil é", 17.78], ["o maior", 18.4], ["produtor", 18.64], ["de café", 19.1], ["do mundo.", 19.44]];

// planos (início, fim) e dissolves de ~5 quadros
const CORTES = [4.05, 7.52, 10.66, 14.46, 17.26];
const FADE = 0.16;

// ---------- física ----------
const PAL_A = [0, 0, 3];
const gota = { t0: W.cafe1 + 0.08 };
const NC = 7, CAD = Array.from({ length: NC }, (_, k) => ({ t: W.sete + 0.02 + k * 0.075, a: (k / NC) * Math.PI * 1.3 - 0.4 + Math.PI * 0.25, y: 0.95 + (k % 3) * 0.17 }));
// cadeado: cai acelerando (u²) da altura + quica e balança como pêndulo amortecido no gancho
const cadeado = (c, t) => {
  const u = t - c.t;
  if (u < -0.35) return null;
  const queda = u < 0 ? 0.55 * (u / 0.35) ** 2 : 0;
  const quique = u >= 0 ? 0.05 * Math.exp(-u * 12) * Math.abs(Math.sin(u * 30)) : 0;
  const ang = u >= 0 ? 0.7 * Math.exp(-u * 3.2) * Math.cos(u * 11) : 0;
  return { y: queda + quique, ang };
};

export async function criarCena(canvas, raiz) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.05, 3000);

  // recursos reais (Poly Haven, CC0)
  const tl = new THREE.TextureLoader(), gl = new GLTFLoader();
  const tex = (f, srgb) => new Promise((ok) => tl.load(f, (t) => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; ok(t); }));
  const kit = async (n) => ({ diff: await tex(`assets/ph/${n}/1k/${n}_diff_1k.jpg`, true), nor: await tex(`assets/ph/${n}/1k/${n}_nor_gl_1k.jpg`), arm: await tex(`assets/ph/${n}/1k/${n}_arm_1k.jpg`) });
  const mod = (n) => new Promise((ok, erro) => gl.load(`assets/ph/${n}/1k/${n}_1k.gltf`, (g) => ok(g.scene), undefined, erro));
  const R = { chao: await kit("dry_ground_rocks"), areia: await kit("forrest_sand_01"), mod: {} };
  [R.mod.pedra, R.mod.galhos] = await Promise.all(["boulder_01", "dry_branches_medium_01"].map(mod));
  const mundo = new Mundo(scene, R);

  const pmrem = new THREE.PMREMGenerator(renderer), hdr = new HDRLoader(); hdr.setDataType(THREE.FloatType);
  const carregar = (f) => new Promise((ok, erro) => hdr.load(f, ok, undefined, erro));
  const [hDia, hAur] = await Promise.all([carregar("assets/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr"), carregar("assets/ph/qwantani_dawn_puresky/qwantani_dawn_puresky_2k.hdr")]);
  const semSol = (h, lim) => { const d = h.image.data.slice(); for (let i = 0; i < d.length; i++) if (i % 4 !== 3) d[i] = Math.min(d[i], lim); const t = new THREE.DataTexture(d, h.image.width, h.image.height, THREE.RGBAFormat, THREE.FloatType); t.mapping = THREE.EquirectangularReflectionMapping; t.needsUpdate = true; return t; };
  for (const h of [hDia, hAur]) h.mapping = THREE.EquirectangularReflectionMapping;
  const ceus = { dia: { bg: hDia, env: pmrem.fromEquirectangular(semSol(hDia, 8)).texture }, ouro: { bg: hAur, env: pmrem.fromEquirectangular(semSol(hAur, 8)).texture } };

  const sol = new THREE.DirectionalLight(0xffffff, 3);
  sol.castShadow = true; sol.shadow.mapSize.set(4096, 4096); sol.shadow.bias = -0.0003; sol.shadow.normalBias = 0.025;
  scene.add(sol, sol.target);
  const hemi = new THREE.HemisphereLight(0x9cc8ff, 0x5a6a40, 0.4); scene.add(hemi);

  const pal = new Boneco(PALHETA, scene), fra = new Boneco(FRANCES, scene), esp = new Boneco(ESPOSA, scene);

  // ---------- objetos com física ----------
  const latao = new THREE.MeshStandardMaterial({ color: 0xc9a046, metalness: 0.9, roughness: 0.3 });
  const cads = CAD.map(() => {
    const g = new THREE.Group(), corpo = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.03, 16), latao); corpo.rotation.x = Math.PI / 2; corpo.position.y = -0.045;
    const arco = new THREE.Mesh(new THREE.TorusGeometry(0.022, 0.006, 6, 16, Math.PI), new THREE.MeshStandardMaterial({ color: 0x9aa0a6, metalness: 1, roughness: 0.25 })); arco.position.y = -0.02;
    g.add(corpo, arco); g.traverse((o) => (o.castShadow = true)); scene.add(g); return g;
  });
  const gotaM = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), new THREE.MeshStandardMaterial({ color: 0x3a2214, roughness: 0.05, metalness: 0.2 })); scene.add(gotaM);
  // buquê: cone de papel, flores, folhas, e o galho de café escondido no meio
  const buque = new THREE.Group(); scene.add(buque);
  const papel = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.3, 20, 1, true), new THREE.MeshStandardMaterial({ color: 0xf0e6d2, roughness: 0.8, side: THREE.DoubleSide }));
  papel.rotation.x = Math.PI; papel.position.y = -0.05; buque.add(papel);
  const flores = [];
  const corFlor = ["#d8323f", "#f4f0ea", "#f2b8c6", "#f6d04d", "#c2185b", "#ffffff"];
  corFlor.forEach((c, i) => {
    const t = (() => { const cv = document.createElement("canvas"); cv.width = cv.height = 128; const g = cv.getContext("2d"); for (let k = 0; k < 10; k++) { const a = (k / 10) * Math.PI * 2; g.fillStyle = TX.shade(c, (k % 2 ? -0.12 : 0.05)); g.beginPath(); g.ellipse(64 + Math.cos(a) * 28, 64 + Math.sin(a) * 28, 30, 18, a, 0, Math.PI * 2); g.fill(); } g.fillStyle = TX.shade(c, -0.3); g.beginPath(); g.arc(64, 64, 18, 0, Math.PI * 2); g.fill(); g.fillStyle = "#e8c64a"; g.beginPath(); g.arc(64, 64, 8, 0, Math.PI * 2); g.fill(); const tt = new THREE.CanvasTexture(cv); tt.colorSpace = THREE.SRGBColorSpace; return tt; })();
    for (let j = 0; j < 3; j++) {
      const f = new THREE.Mesh(new THREE.CircleGeometry(0.05, 16), new THREE.MeshStandardMaterial({ map: t, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, roughness: 0.6 }));
      const a = (i * 3 + j) * 2.4, r = 0.03 + (j % 3) * 0.035;
      f.userData = { base: new THREE.Vector3(Math.cos(a) * r, 0.11 + (1 - r / 0.1) * 0.04, Math.sin(a) * r), a };
      f.position.copy(f.userData.base); f.lookAt(f.userData.base.clone().multiplyScalar(3).add(new THREE.Vector3(0, 0.5, 0))); buque.add(f); flores.push(f);
    }
  });
  const ramo = mundo.mudaCafe(0.24, 16); ramo.scale.setScalar(0.001); buque.add(ramo);

  // poeira, vapor da caneca, poeira no ar
  const texP = TX.texFumaca(3);
  const fumos = Array.from({ length: 30 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texP, color: 0xffffff, transparent: true, depthWrite: false })); s.visible = false; scene.add(s); return s; });

  // ---------- pós ----------
  const composer = new EffectComposer(renderer, { multisampling: 4, frameBufferType: THREE.HalfFloatType });
  composer.addPass(new RenderPass(scene, camera));
  const dof = new DepthOfFieldEffect(camera, { focusDistance: 5, focusRange: 2, bokehScale: 3, resolutionScale: 0.5 }); dof.target = new THREE.Vector3();
  const atm = new Atmosfera(camera), grade = new Grade();
  composer.addPass(new EffectPass(camera, atm));
  composer.addPass(new EffectPass(camera, dof));
  composer.addPass(new EffectPass(camera, new BloomEffect({ intensity: 0.45, luminanceThreshold: 0.82, luminanceSmoothing: 0.25, mipmapBlur: true, radius: 0.7 }), new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }), grade, new VignetteEffect({ offset: 0.3, darkness: 0.5 })));

  const NM = 200, pm = new Float32Array(NM * 3);
  const motas = new THREE.Points(new THREE.BufferGeometry().setAttribute("position", new THREE.BufferAttribute(pm, 3)), new THREE.PointsMaterial({ map: TX.texFumaca(21), size: 0.03, color: 0xfff0d0, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending }));
  scene.add(motas);
  const moverMotas = (t, c) => { const fw = new THREE.Vector3(c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]).normalize(); for (let i = 0; i < NM; i++) { const d = 1 + hash(i * 3.1) * 6, ox = (hash(i * 5.3) - 0.5) * d * 0.9, oy = (hash(i * 7.7) - 0.5) * d * 1.4; pm[i * 3] = c.pos[0] + fw.x * d + ox * fw.z + Math.sin(t * 0.3 + i) * 0.15 + t * 0.04; pm[i * 3 + 1] = c.pos[1] + fw.y * d + oy + Math.sin(t * 0.23 + i * 2) * 0.1; pm[i * 3 + 2] = c.pos[2] + fw.z * d - ox * fw.x; } motas.geometry.attributes.position.needsUpdate = true; };

  const sobre = document.createElement("canvas"); sobre.width = 1080; sobre.height = 1920;
  Object.assign(sobre.style, { position: "absolute", inset: "0", width: "100%", height: "100%", pointerEvents: "none" }); raiz.appendChild(sobre);
  const leg = document.createElement("div"); leg.id = "legenda"; raiz.appendChild(leg);

  // ---------- luz por plano (níveis medidos nas referências) ----------
  let EXPO = 1.15;
  const luz = (modo, foco, raio) => {
    const dia = modo === "dia";
    const d = dia ? new THREE.Vector3(0.554, 0.742, 0.377) : new THREE.Vector3(0.81, 0.167, 0.56); d.normalize();
    sol.position.copy(foco).addScaledVector(d, 150); sol.target.position.copy(foco);
    const sc = sol.shadow.camera; sc.left = -raio; sc.right = raio; sc.top = raio; sc.bottom = -raio; sc.near = 1; sc.far = 400; sc.updateProjectionMatrix();
    sol.color.set(dia ? 0xfff0d8 : 0xffa860); sol.intensity = dia ? 3.3 : 3.2;
    hemi.color.set(dia ? 0x9ec4f0 : 0x7f8cc0); hemi.groundColor.set(dia ? 0x4d5a36 : 0x4a3a30); hemi.intensity = dia ? 0.35 : 0.3;
    scene.background = ceus[modo].bg; scene.backgroundIntensity = dia ? 0.62 : 0.85; scene.environment = ceus[modo].env; scene.environmentIntensity = dia ? 0.32 : 0.32;
    atm.set(d, dia ? 0xfff2dc : 0xffb878, dia ? 0xa9c6e2 : 0x9a8ca8, dia ? 0.0022 : 0.003, dia ? 0.55 : 0.6);
    grade.set(dia ? { uSombra: [0.8, 0.9, 1.24], uLuz: [1.12, 1.09, 1.04], uSat: -0.05, uContraste: 0.5, uExpo: EXPO, uPreto: 0 } : { uSombra: [0.82, 0.8, 1.25], uLuz: [1.12, 1.04, 0.94], uSat: -0.05, uContraste: 0.5, uExpo: EXPO, uPreto: 0 });
    mundo.luzCasa.intensity = dia ? 0 : 2.5;
  };
  const aplicaCam = (c, t, sh = [0, 0]) => {
    camera.position.set(c.pos[0] + Math.sin(t * 0.7) * 0.02, c.pos[1] + Math.sin(t * 0.9 + 1) * 0.015, c.pos[2]);
    camera.lookAt(...c.look); camera.fov = c.fov; camera.updateProjectionMatrix(); camera.setViewOffset(1080, 1920, sh[0], sh[1], 1080, 1920);
  };
  const piscar = (t, seed) => { const per = 2.6 + hash(seed) * 1.2; return ((t + seed * 0.7) % per) < 0.1 ? 1 : 0; };
  const esconder = () => { [pal.mesh, fra.mesh, esp.mesh, gotaM, buque, motas, ...cads].forEach((m) => (m.visible = false)); fumos.forEach((s) => (s.visible = false)); };
  const fumo = (k0, n, base, cor, t, per, sobe, escala, op) => { for (let i = 0; i < n; i++) { const s = fumos[k0 + i], u = ((t + i * per / n) % per) / per; s.position.set(base.x + Math.sin(u * 6 + i) * 0.03, base.y + u * sobe, base.z); const sc = escala * (0.3 + u); s.scale.set(sc, sc, 1); s.material.color.set(cor); s.material.opacity = op * Math.sin(Math.PI * u); s.visible = true; } };

  // ---------- câmeras ----------
  const camA = camKeys({ pos: [72, 42, 62], look: [12, 0, 2], fov: 50 }, [
    { t: 0, d: 1.6, pos: [60, 34, 52], look: [8, 0, 2], fov: 50 },
    { t: W.brasil - 0.04, d: 1.0, pos: [8, 5.5, 15], look: [0, 1, 1], fov: 44 },
    { t: W.unico - 0.04, d: 0.55, pos: [1.5, 1.55, 7.8], look: [0, 1.15, 3], fov: 34 },
    { t: W.cafe1 - 0.04, d: 0.5, pos: [0.75, 1.4, 5.6], look: [0.05, 1.12, 3], fov: 28 },
  ]);
  const camB = camKeys({ pos: [-1.2, 1.7, -79.5], look: [-4.2, 1.25, -86.7], fov: 42 }, [
    { t: CORTES[0], d: 1.0, pos: [-1.6, 1.65, -80.3], look: [-4.2, 1.25, -86.6], fov: 40 },
    { t: W.franceses - 0.04, d: 0.55, pos: [-2.6, 1.55, -82.0], look: [-4.0, 1.35, -86.5], fov: 34 },
    { t: W.mudas - 0.04, d: 0.5, pos: [-4.05, 1.62, -84.7], look: [-4.4, 1.38, -86.7], fov: 30 },
    { t: W.sete - 0.04, d: 0.5, pos: [-3.6, 1.7, -84.1], look: [-4.4, 1.35, -86.7], fov: 34 },
    { t: W.guiana - 0.04, d: 0.8, pos: [2.5, 3.4, -74.5], look: [-1.5, 1.4, -88], fov: 46 },
  ]);
  const PZ = (t) => -61.5 - 1.35 * (t - CORTES[1] + 0.2);
  const camC = camKeys({ pos: [4.3, 1.45, -60.6], look: [1.2, 1.1, -62.4], fov: 38 }, [
    { t: CORTES[1], d: 1.2, pos: (t) => [4.6, 1.45, PZ(t) + 0.3], look: (t) => [1.25, 1.05, PZ(t)], fov: 38 },
    { t: W.francisco - 0.04, d: 0.5, pos: (t) => [3.3, 1.4, PZ(t) + 0.05], look: (t) => [1.25, 1.15, PZ(t)], fov: 32 },
    { t: W.foi - 0.04, d: 0.8, pos: (t) => [6.5, 2.6, PZ(t) + 6.5], look: [1.0, 1.6, -86], fov: 44 },
  ]);
  const camD = camKeys({ pos: [6.2, 1.9, -77.6], look: [1.1, 1.25, -85.4], fov: 40 }, [
    { t: CORTES[2], d: 1.2, pos: [5.6, 1.85, -78.4], look: [1.1, 1.25, -85.4], fov: 39 },
    { t: W.esposa - 0.04, d: 0.5, pos: [2.2, 1.65, -81.9], look: [0.15, 1.5, -86.0], fov: 32 },
    { t: W.deu - 0.04, d: 0.45, pos: [4.0, 1.5, -80.6], look: [1.05, 1.2, -85.3], fov: 36 },
    { t: W.buque - 0.04, d: 0.5, pos: [2.9, 1.25, -82.7], look: [1.75, 1.0, -84.55], fov: 30 },
  ]);
  const camE = camKeys({ pos: [2.55, 1.1, -83.2], look: [1.72, 0.98, -84.5], fov: 26 }, [
    { t: W.escondidas - 0.04, d: 0.6, pos: [2.2, 1.06, -83.7], look: [1.72, 0.98, -84.5], fov: 21 },
    { t: W.mudas2 - 0.04, d: 0.5, pos: [3.2, 1.35, -82.3], look: [1.85, 1.15, -84.5], fov: 32 },
  ]);
  const camF = camKeys({ pos: [3.3, 1.45, -258.75], look: [0.15, 1.15, -258.95], fov: 34 }, [
    { t: W.brasil2 - 0.04, d: 1.0, pos: [7, 4.5, -256], look: [0, 1, -259.5], fov: 42 },
    { t: W.maior - 0.04, d: 1.3, pos: [30, 11, -256.5], look: [-40, 0, -263], fov: 46 },
    { t: 19.5, d: 1.4, lin: true, pos: [36, 15, -255], look: [-40, 0, -264], fov: 48 },
  ]);

  // ---------- planos ----------
  function planoA(t) {
    const c = camA(t), alto = c.pos[1] > 8; EXPO = 1.25;
    luz("dia", alto ? new THREE.Vector3(10, 0, 0) : new THREE.Vector3(0, 0, 3), alto ? 70 : 12); if (alto) atm.uniforms.get("uMax").value = 0.28;
    aplicaCam(c, t); if (!alto) moverMotas(t, c), (motas.visible = true);
    const P = POSE_PADRAO(); P.olhos = "meio"; P.sobr = 0.35; P.boca = "reta"; P.piscar = piscar(t, 1); P.respira = 0.5 + 0.5 * Math.sin(t * 2.3);
    P.caneca = true; P.bD = [0.9, -2.0]; P.bE = [-0.25, 0.2];
    // olha a caneca vazia, vira de cabeça pra baixo: só cai uma gota
    const vira = smooth((t - W.unico) / 0.4);
    P.bD = [lerp(0.9, 0.55, vira), lerp(-2.0, -2.5, vira)];
    if (t > W.cafe1) { const u = t - W.cafe1; P.olhos = "ponto"; P.sobr = -0.5; P.boca = "triste"; P.dir = 0.25; P.cab = 0.08 * Math.min(1, u * 4); }
    pal.pose(P, PAL_A, camera.position, [1, 1, 1]);
    if (t > gota.t0 && t < gota.t0 + 0.6) {
      const m = pal.maoMundo(), u = t - gota.t0; gotaM.visible = true;
      gotaM.position.set(m.x, Math.max(0.02, m.y + 0.06 - 4.9 * u * u), m.z + 0.03); gotaM.scale.set(1, 1 + Math.min(1.5, u * 6), 1);
    }
    dof.target.set(PAL_A[0], 1.1, PAL_A[2]); dof.bokehScale = alto ? 0.8 : 4; dof.cocMaterial.focusRange = alto ? 80 : 1.6;
  }
  function planoB(t) {
    const c = camB(t), sh = tremida(t, CAD.map((k) => [k.t, 4])); EXPO = 1.75;
    luz("dia", new THREE.Vector3(-3, 0, -86), 14); aplicaCam(c, t, sh); moverMotas(t, c); motas.visible = true;
    const P = POSE_PADRAO(); P.sobr = 0.8; P.olhos = "meio"; P.boca = "reta"; P.piscar = piscar(t, 4); P.respira = 0.5 + 0.5 * Math.sin(t * 2);
    P.bE = [0.5, 0.9]; P.bD = [-0.5, -0.9]; P.dir = -0.3;  // mãos para trás, de guarda
    if (t > W.chaves + 0.2) { const u = t - W.chaves - 0.2; P.boca = "sorriso"; P.cab = -0.06 * Math.exp(-u * 4) * Math.sin(u * 14); P.dir = 0.3; }
    fra.pose(P, [-3.6, PISO, -86.2], camera.position, [1, 1, 1]);
    CAD.forEach((k, i) => { const s = cadeado(k, t), m = cads[i]; if (!s) return; m.visible = true; m.position.set(GAIOLA.x + Math.cos(k.a) * 0.31, GAIOLA.y + k.y + s.y, GAIOLA.z + Math.sin(k.a) * 0.31); m.rotation.set(0, -k.a + Math.PI / 2, s.ang); });
    dof.target.set(GAIOLA.x, GAIOLA.y + 1.1, GAIOLA.z); dof.bokehScale = 4; dof.cocMaterial.focusRange = t > W.guiana ? 6 : 1.4;
  }
  function planoC(t) {
    const c = camC(t); EXPO = 1.2;
    luz("dia", new THREE.Vector3(1.2, 0, PZ(t) - 4), 16); aplicaCam(c, t); moverMotas(t, c); motas.visible = true;
    const P = POSE_PADRAO(); P.dir = 1; P.olhos = "ponto"; P.sobr = 0.45; P.boca = "reta"; P.piscar = piscar(t, 2);
    passo(P, t, 1.35, 1);
    if (t > W.sargento - 0.05 && t < W.sargento + 0.7) { P.gestoD = "chapeu"; P.gD = Math.sin(Math.PI * clamp((t - W.sargento + 0.05) / 0.7)); }
    pal.pose(P, [1.25, 0, PZ(t)], camera.position, [1, 1, 1]);
    dof.target.set(1.25, 1.2, PZ(t)); dof.bokehScale = 4; dof.cocMaterial.focusRange = t > W.foi ? 9 : 1.8;
  }
  const maoEsp = new THREE.Vector3(), maoPal = new THREE.Vector3();
  function poseBuque(m, t) { buque.visible = true; buque.position.copy(m).add(new THREE.Vector3(0.06, 0.02, 0.06)); buque.rotation.set(0.15, t * 0.2, -0.1); }
  function planoD(t) {
    const c = camD(t); EXPO = 1.6;
    luz("ouro", new THREE.Vector3(1, 0, -85), 12); aplicaCam(c, t); moverMotas(t, c); motas.visible = true;
    const E = POSE_PADRAO(); E.olhos = "meio"; E.sobr = -0.1; E.boca = "sorriso"; E.dir = 0.35; E.piscar = piscar(t, 6); E.respira = 0.5 + 0.5 * Math.sin(t * 2);
    E.bD = [0.55, -1.4]; E.bE = [-0.2, 0.3];
    if (t > W.despedida - 0.1 && t < W.esposa + 0.2) { const u = t - W.despedida + 0.1; E.bE = [-2.4 + 0.25 * Math.sin(u * 14), -0.4]; }   // acena de leve
    if (t > W.deu - 0.05) { const u = clamp((t - W.deu + 0.05) / 0.3); E.bD = [lerp(0.55, 1.35, u), lerp(-1.4, -0.4, u)]; }
    if (t > W.flores) { E.piscadela = 1; E.olhos = "ponto"; }
    esp.pose(E, [0.15, PISO, -86.05], camera.position, [1, 1, 1]);
    const P = POSE_PADRAO(); P.dir = -0.4; P.olhos = "ponto"; P.sobr = 0.4; P.boca = "reta"; P.piscar = piscar(t, 7);
    P.bD = [0.2, -0.2]; P.bE = [-0.2, 0.2];
    if (t > W.deu + 0.15) { const u = clamp((t - W.deu - 0.15) / 0.25); P.bE = [lerp(-0.2, -1.2, u), lerp(0.2, 0.5, u)]; }
    if (t > W.flores) { P.sobr = -0.2; P.olhos = "meio"; P.cab = 0.05; }   // desconfiado
    pal.pose(P, [1.95, 0, -84.5], camera.position, [1, 1, 1]);
    esp.mesh.updateMatrixWorld(); pal.mesh.updateMatrixWorld();
    // o buquê passa de mão em mão num arco (0,35 s)
    maoEsp.copy(esp.maoMundo()); const pe = pal.mesh; const ml = new THREE.Vector3(-0.32, 0.86, 0.05).applyMatrix4(pe.matrixWorld);
    const u = smooth((t - W.deu - 0.05) / 0.38);
    const p = maoEsp.clone().lerp(ml, u); p.y += Math.sin(Math.PI * u) * 0.15;
    poseBuque(p, t);
    dof.target.copy(t < W.deu ? new THREE.Vector3(0.15, 1.4, -86) : p); dof.bokehScale = 4; dof.cocMaterial.focusRange = 1.4;
  }
  function planoE(t) {
    const c = camE(t); EXPO = 1.6;
    luz("ouro", new THREE.Vector3(1, 0, -85), 10); aplicaCam(c, t); moverMotas(t, c); motas.visible = true;
    const P = POSE_PADRAO(); P.dir = -0.3; P.olhos = "meio"; P.sobr = -0.2; P.boca = "reta"; P.piscar = piscar(t, 8);
    P.bE = [-1.2, 0.5]; P.bD = [0.2, -0.2];
    const ab = smooth((t - W.meio) / 0.4), sobe = smooth((t - W.estavam) / 0.45);
    if (t > W.mudas2) { const u = t - W.mudas2; P.olhos = "choque"; P.sobr = -0.9; P.boca = "aberta"; P.cab = 0.1 * Math.exp(-u * 5) * Math.sin(u * 20); }
    if (t > W.cafe2 + 0.45) { const u = t - W.cafe2 - 0.45; P.olhos = "meio"; P.sobr = 0.7; P.boca = "sorriso"; P.dir = Math.sin(u * 7) * 0.7; }   // olha pros lados, malandro
    pal.pose(P, [1.95, 0, -84.5], camera.position, [1, 1, 1]); pal.mesh.updateMatrixWorld();
    const ml = new THREE.Vector3(-0.32, 0.86, 0.05).applyMatrix4(pal.mesh.matrixWorld);
    // esconde atrás das costas no fim
    const tras = smooth((t - 16.85) / 0.35);
    poseBuque(ml.clone().add(new THREE.Vector3(0, 0, -0.35 * tras)), t);
    flores.forEach((f) => { const b = f.userData.base; f.position.set(b.x * (1 + ab * 1.6), b.y - ab * 0.03, b.z * (1 + ab * 1.6)); f.rotation.z = ab * (f.userData.a % 1); });
    const s = 0.001 + sobe * (1 + 0.12 * Math.sin(Math.PI * clamp((t - W.estavam - 0.45) / 0.3))); ramo.scale.setScalar(s); ramo.position.y = 0.02;
    dof.target.copy(t < W.mudas2 ? ml.clone().add(new THREE.Vector3(0, 0.12, 0)) : new THREE.Vector3(1.95, 1.2, -84.5)); dof.bokehScale = 4.5; dof.cocMaterial.focusRange = 0.6;
  }
  function planoF(t) {
    const c = camF(t), alto = c.pos[1] > 6; EXPO = alto ? 1.5 : 1.3;
    luz("ouro", alto ? new THREE.Vector3(0, 0, -262) : new THREE.Vector3(0, 0, -259), alto ? 45 : 12); if (alto) atm.uniforms.get("uMax").value = 0.3; aplicaCam(c, t); if (!alto) moverMotas(t, c), (motas.visible = true);
    const P = POSE_PADRAO(); P.olhos = "meio"; P.sobr = 0.1; P.boca = "sorriso"; P.dir = 0.2; P.caneca = true; P.bD = [0.9, -2.0]; P.piscar = piscar(t, 9);
    const g1 = clamp((t - 17.9) / 0.3) - clamp((t - 18.6) / 0.3); if (g1 > 0) { P.bD = [lerp(0.9, 0.5, g1), lerp(-2.0, -2.6, g1)]; P.olhos = "fechado"; }
    const px = [0.15, altura(0.15, -258.95), -258.95];
    pal.pose(P, px, camera.position, [1, 1, 1]);
    const m = pal.maoMundo(); fumo(0, 6, new THREE.Vector3(m.x, m.y + 0.12, m.z + 0.03), 0xffffff, t, 1.6, 0.5, 0.12, 0.35);
    dof.target.set(px[0], 1.2, px[2]); dof.bokehScale = alto ? 0.8 : 4; dof.cocMaterial.focusRange = alto ? 90 : 1.6;
  }

  const planos = [planoA, planoB, planoC, planoD, planoE, planoF];
  const gctx = sobre.getContext("2d");
  const desenhar = (i, t) => { esconder(); mundo.atualizar(t); planos[i](t); composer.render(); };
  function quadro(t) {
    t = clamp(t, 0, DUR - 1 / 60);
    let i = CORTES.findIndex((c) => t < c); if (i < 0) i = CORTES.length;
    gctx.clearRect(0, 0, 1080, 1920);
    const corte = CORTES[i - 1];
    if (i > 0 && t < corte + FADE) {
      desenhar(i - 1, t); gctx.globalAlpha = smooth(1 - (t - corte) / FADE); gctx.drawImage(canvas, 0, 0); gctx.globalAlpha = 1;
    }
    desenhar(i, t);
    let txt = ""; for (const [w, s] of LEGENDAS) if (t >= s - 0.02) txt = w; leg.textContent = txt;
  }
  return { quadro };
}
