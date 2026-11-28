// Teste de ~12 s no estilo das referências: mundo 3D realista (luz do sol, sombras, céu com nuvens, desfoque de
// fundo, bloom), bonecos 2D chapados, câmera em golpes que voa entre os planos, física por simulação, legenda
// palavra a palavra. Narração: a voz do usuário (abertura de "O fim de Lampião").
import * as THREE from "three";
import { EffectComposer, RenderPass, EffectPass, DepthOfFieldEffect, BloomEffect, ToneMappingEffect, ToneMappingMode, VignetteEffect } from "postprocessing";
import { clamp, lerp, smooth, expoOut, hash, camKeys, tremida, simular } from "./util.js";
import { Mundo, POSTE_CARTAZ } from "./mundo.js";
import { Boneco, LAMPIAO, SOLDADO, POSE_PADRAO, andar, correr, desenharQuepe, desenharBoneco } from "./boneco.js";
import * as TX from "./texturas.js";
import { Atmosfera, Grade } from "./efeitos.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

export const DUR = 12.1;
// tempos das palavras (s) na voz montada
const W = { procurado: 1.64, nordeste: 2.48, durante: 3.28, conseguiu: 4.70, escapar: 5.30, das: 5.84, forcas: 5.96, policiais: 6.30, mas: 7.20, manha: 8.14, julho: 8.58, ano: 9.16, tudo: 11.01, mudou: 11.17 };
const LEGENDAS = [["Lampião", 0], ["era", 0.58], ["o homem", 0.88], ["mais", 1.2], ["procurado", 1.64], ["do Nordeste.", 2.3], ["Durante", 3.28], ["quase", 3.56], ["20 anos", 3.76], ["conseguiu", 4.7], ["escapar", 5.3], ["das forças", 5.84], ["policiais.", 6.3], ["Mas,", 7.2], ["em uma", 7.9], ["manhã", 8.14], ["de julho", 8.46], ["de 1938,", 9.06], ["tudo", 11.01], ["mudou.", 11.17]];

// ---------- planos ----------
const T_AB = [4.57, 4.70], T_BC = [7.04, 7.20];
// câmera lenta de 40 % por 0,4 s no impacto (só o mundo; a voz segue)
const TH = W.forcas;
const tau = (t) => (t < TH ? t : t < TH + 0.4 ? TH + (t - TH) * 0.4 : TH + 0.16 + (t - TH - 0.4));

// ---------- física do plano B (pré-calculada) ----------
const LAMP_B = [0.4, 0, -100];
const S1 = (tt) => { const z0 = -117, v = 3.6, t0 = 4.5; const zh = z0 + v * (TH - t0); return tt < TH ? z0 + v * (tt - t0) : zh + 0.9 * (1 - Math.exp(-(tt - TH) * 5)); };
const S2 = (tt) => { const z0 = -119.6, v = 3.4, t0 = 4.5, tb = TH + 0.1, tf = TH + 0.5; if (tt < tb) return z0 + v * (tt - t0); const zb = z0 + v * (tb - t0); const u = Math.min(tt, tf) - tb; return zb + v * u - (v / (2 * (tf - tb))) * u * u; };
const TR = 5.33; // solta a pedra
const PR = [0.36, 1.32, -100.3];
const PH = [-0.45, 1.5, S1(TH) + 0.1];
const G = 9.8, TV = TH - TR;
const V0 = [(PH[0] - PR[0]) / TV, (PH[1] - PR[1] + 0.5 * G * TV * TV) / TV, (PH[2] - PR[2]) / TV];
const pedraVoo = (tt) => { const u = tt - TR; return [PR[0] + V0[0] * u, PR[1] + V0[1] * u - 0.5 * G * u * u, PR[2] + V0[2] * u]; };
const pedraDepois = simular({ t0: TH, p: PH, v: [0.35, 2.4, 4.2], w: 14, r: 0.06, e: 0.42, mu: 0.8, ate: 5 });
const quepe = simular({ t0: TH, p: [-0.45, 1.52, S1(TH) - 0.05], v: [0.25, 4.2, -2.4], w: -13, r: 0.07, e: 0.3, mu: 1.4, rolar: false, ate: 5 });
const pedraEm = (tt) => (tt < TR ? null : tt < TH ? { p: pedraVoo(tt), ang: (tt - TR) * 25 } : (() => { const s = pedraDepois.em(tt); return { p: [s.x, s.y, s.z], ang: 15.75 + s.ang }; })());
// queda do soldado 1: tomba para trás acelerando, quica e fica
const quedaS1 = (tt) => { const u = tt - TH - 0.05; if (u < 0) return 0; if (u < 0.42) return -1.5 * (u / 0.42) ** 2; const v = u - 0.42; return -1.5 + 0.11 * Math.sin(v * 20) * Math.exp(-v * 7); };
const T_CHAO_S1 = TH + 0.47;
// Lampião foge
const LB_Z = (tt) => { const t0 = 6.05; if (tt < t0) return LAMP_B[2]; const u = tt - t0, a = 11, vm = 5.6, tu = vm / a; return LAMP_B[2] + (u < tu ? 0.5 * a * u * u : 0.5 * a * tu * tu + vm * (u - tu)); };

// cartaz: voa no vento e bate no poste
const T_CART0 = 1.38, T_CART = 1.95;

// ---------- montagem ----------
export async function criarCena(canvas, raiz) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(1);
  renderer.setSize(1080, 1920, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 3000);
  // recursos reais (Poly Haven, CC0, via espelho no GitHub): texturas fotografadas e modelos escaneados
  const tl = new THREE.TextureLoader(), gl = new GLTFLoader();
  const tex = (f, srgb) => new Promise((ok) => tl.load(f, (t) => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; ok(t); }));
  const kit = async (pasta, n) => ({ diff: await tex(`assets/ph/${pasta}/1k/${n}_diff_1k.jpg`, true), nor: await tex(`assets/ph/${pasta}/1k/${n}_nor_gl_1k.jpg`), arm: await tex(`assets/ph/${pasta}/1k/${n}_arm_1k.jpg`) });
  const mod = (n) => new Promise((ok, erro) => gl.load(`assets/ph/${n}/1k/${n}_1k.gltf`, (g) => ok(g.scene), undefined, erro));
  const R = { chao: await kit("dry_ground_rocks", "dry_ground_rocks"), areia: await kit("forrest_sand_01", "forrest_sand_01"), mod: {} };
  [R.mod.pedra, R.mod.tronco, R.mod.toco, R.mod.galhos, R.mod.arbusto] = await Promise.all(["boulder_01", "dead_tree_trunk", "dead_quiver_trunk", "dry_branches_medium_01", "didelta_spinosa"].map(mod));
  const mundo = new Mundo(scene, R);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const ceus = {};
  // luz de ambiente e reflexos vindos de céus FOTOGRAFADOS (HDRI); o fundo continua o céu pintado
  const hdr = new HDRLoader();
  const carregar = (f) => new Promise((ok, erro) => hdr.load(f, ok, undefined, erro));
  // céus REAIS sem chão (pure sky): fundo e luz de ambiente. O sol do céu do dia já coincide com o nosso sol.
  hdr.setDataType(THREE.FloatType);
  const [hDia, hAur] = await Promise.all([carregar("assets/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr"), carregar("assets/ph/qwantani_dawn_puresky/qwantani_dawn_puresky_2k.hdr")]);
  const semSol = (h, lim) => { // cópia sem o disco do sol (o sol já é a luz direcional) para a luz de ambiente
    const d = h.image.data.slice(); for (let i = 0; i < d.length; i++) if (i % 4 !== 3) d[i] = Math.min(d[i], lim);
    const t = new THREE.DataTexture(d, h.image.width, h.image.height, THREE.RGBAFormat, THREE.FloatType); t.mapping = THREE.EquirectangularReflectionMapping; t.colorSpace = THREE.LinearSRGBColorSpace; t.needsUpdate = true; return t;
  };
  for (const h of [hDia, hAur]) h.mapping = THREE.EquirectangularReflectionMapping;
  ceus.dia = { bg: hDia, env: pmrem.fromEquirectangular(semSol(hDia, 8)).texture };
  ceus.aurora = { bg: hAur, env: pmrem.fromEquirectangular(semSol(hAur, 8)).texture };

  const sol = new THREE.DirectionalLight(0xffffff, 3);
  sol.castShadow = true; sol.shadow.mapSize.set(4096, 4096); sol.shadow.bias = -0.0003; sol.shadow.normalBias = 0.025; sol.shadow.radius = 3;
  scene.add(sol, sol.target);
  const hemi = new THREE.HemisphereLight(0x9cc8ff, 0xb0835a, 1);
  scene.add(hemi);

  // bonecos
  const lamp = new Boneco(LAMPIAO, scene);
  const s1 = new Boneco(SOLDADO("#8f8a52", true), scene);
  const s2 = new Boneco(SOLDADO("#7f8a4e", false), scene);

  // cartaz (plano com dobra) — o rosto é o do Lampião desenhado no estilo
  const texC = TX.texCartaz((g, x, y, r) => {
    const c = document.createElement("canvas"); c.width = 900; c.height = 1100; const gg = c.getContext("2d");
    const P = POSE_PADRAO(); P.olhos = "meio"; P.sobr = 0.7;
    desenharBoneco(gg, LAMPIAO, P);
    g.drawImage(c, 160, 40, 580, 700, x - r * 1.45, y - r * 1.3, r * 2.9, r * 3.5);
  });
  const cartazGeo = new THREE.PlaneGeometry(0.62, 0.85, 12, 16);
  const cartazBase = cartazGeo.attributes.position.array.slice();
  const cartaz = new THREE.Mesh(cartazGeo, new THREE.MeshStandardMaterial({ map: texC, side: THREE.DoubleSide, roughness: 0.9 }));
  cartaz.castShadow = true; scene.add(cartaz);

  // pedra, quepe solto, caneca 3D
  const pedra = new THREE.Mesh(new THREE.DodecahedronGeometry(0.065, 1), new THREE.MeshStandardMaterial({ color: 0x7d746a, roughness: 0.85 }));
  pedra.castShadow = true; scene.add(pedra);
  const qc = document.createElement("canvas"); qc.width = 300; qc.height = 220; desenharQuepe(qc.getContext("2d"), 150, 120, 118, 0, "#8f8a52");
  const qt = new THREE.CanvasTexture(qc); qt.colorSpace = THREE.SRGBColorSpace;
  const quepeM = new THREE.Mesh(new THREE.PlaneGeometry(300 / 512, 220 / 512), new THREE.MeshLambertMaterial({ map: qt, alphaTest: 0.5, side: THREE.DoubleSide, emissive: 0xffffff, emissiveMap: qt, emissiveIntensity: 0.42 }));
  quepeM.castShadow = true; quepeM.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: qt, alphaTest: 0.5 }); scene.add(quepeM);
  const canecaM = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.04, 0.09, 16, 1, true), new THREE.MeshStandardMaterial({ color: 0xb9c0c6, metalness: 0.8, roughness: 0.35, side: THREE.DoubleSide }));
  canecaM.castShadow = true; scene.add(canecaM);

  // poeira (sprites)
  const texP = TX.texFumaca(3);
  const poeira = [];
  for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texP, color: 0xc9a77f, transparent: true, depthWrite: false })); s.visible = false; scene.add(s); poeira.push(s); }
  const eventosPoeira = [
    ...pedraDepois.toques.map((k) => ({ t: k.t, p: [k.x, 0.05, k.z], f: Math.min(1, k.forca / 4) * 0.6 })),
    ...quepe.toques.map((k) => ({ t: k.t, p: [k.x, 0.05, k.z], f: 0.7 })),
    { t: T_CHAO_S1, p: [-0.45, 0.1, S1(T_CHAO_S1) - 1.2], f: 1.6 },
    { t: T_CHAO_S1, p: [-0.45, 0.1, S1(T_CHAO_S1) - 0.4], f: 1.2 },
    { t: TH + 0.12, p: [0.9, 0.05, S2(TH + 0.2)], f: 0.9 }, { t: TH + 0.3, p: [0.9, 0.05, S2(TH + 0.4)], f: 0.8 },
    { t: 6.1, p: [0.4, 0.05, -99.6], f: 1.0 },
  ];

  // ---------- pós-processamento ----------
  const composer = new EffectComposer(renderer, { multisampling: 4, frameBufferType: THREE.HalfFloatType });
  composer.addPass(new RenderPass(scene, camera));
  const dof = new DepthOfFieldEffect(camera, { focusDistance: 5, focusRange: 3, bokehScale: 2.5, resolutionScale: 0.5 });
  dof.target = new THREE.Vector3();
  const bloom = new BloomEffect({ intensity: 0.45, luminanceThreshold: 0.82, luminanceSmoothing: 0.25, mipmapBlur: true, radius: 0.7 });
  const tone = new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL });
  const atm = new Atmosfera(camera);
  const grade = new Grade();
  const vin = new VignetteEffect({ offset: 0.3, darkness: 0.5 });
  composer.addPass(new EffectPass(camera, atm));
  composer.addPass(new EffectPass(camera, dof));
  composer.addPass(new EffectPass(camera, bloom, tone, grade, vin));

  // poeira fina flutuando no ar (pega a luz do sol): pontos que derivam devagar perto da câmera
  const NM = 220, pm = new Float32Array(NM * 3);
  const motas = new THREE.Points(new THREE.BufferGeometry().setAttribute("position", new THREE.BufferAttribute(pm, 3)),
    new THREE.PointsMaterial({ map: TX.texFumaca(21), size: 0.035, color: 0xfff0d0, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true }));
  scene.add(motas);
  const moverMotas = (t, c, cor) => {
    const fw = new THREE.Vector3(c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]).normalize();
    for (let i = 0; i < NM; i++) {
      const d = 1.2 + hash(i * 3.1) * 7, ox = (hash(i * 5.3) - 0.5) * d * 0.9, oy = (hash(i * 7.7) - 0.5) * d * 1.4;
      const dx = Math.sin(t * 0.3 + i) * 0.15 + t * 0.05, dy = Math.sin(t * 0.23 + i * 2) * 0.1;
      pm[i * 3] = c.pos[0] + fw.x * d + ox * fw.z + dx; pm[i * 3 + 1] = c.pos[1] + fw.y * d + oy + dy; pm[i * 3 + 2] = c.pos[2] + fw.z * d - ox * fw.x;
    }
    motas.geometry.attributes.position.needsUpdate = true; motas.material.color.set(cor); motas.visible = true;
  };

  // camada de transição (o quadro do plano anterior por cima, sumindo)
  const sobre = document.createElement("canvas"); sobre.width = 1080; sobre.height = 1920;
  Object.assign(sobre.style, { position: "absolute", inset: "0", width: "100%", height: "100%", pointerEvents: "none" });
  raiz.appendChild(sobre);
  const flash = document.createElement("div");
  Object.assign(flash.style, { position: "absolute", inset: "0", background: "#fff", opacity: "0", pointerEvents: "none" });
  raiz.appendChild(flash);
  const leg = document.createElement("div"); leg.id = "legenda"; raiz.appendChild(leg);

  // ---------- luz por plano ----------
  const luz = (modo, foco, raio) => {
    const dia = modo === "dia";
    const d = dia ? new THREE.Vector3(0.554, 0.742, 0.377) : new THREE.Vector3(0.81, 0.167, 0.56); // = sol dos céus fotografados
    d.normalize();
    sol.position.copy(foco).addScaledVector(d, 120); sol.target.position.copy(foco);
    const sc = sol.shadow.camera; sc.left = -raio; sc.right = raio; sc.top = raio; sc.bottom = -raio; sc.near = 1; sc.far = 300; sc.updateProjectionMatrix();
    sol.color.set(dia ? 0xfff0d8 : 0xffa860); sol.intensity = dia ? 3.3 : 3.0;
    hemi.color.set(dia ? 0x9ec4f0 : 0x6f7fb8); hemi.groundColor.set(dia ? 0x6b5a48 : 0x4a3a40); hemi.intensity = dia ? 0.35 : 0.28;
    scene.background = ceus[modo].bg; scene.backgroundIntensity = dia ? 0.62 : 0.85; scene.environment = ceus[modo].env; scene.environmentIntensity = dia ? 0.32 : 0.3;
    atm.set(d, dia ? 0xfff2dc : 0xffb878, dia ? 0xa9c6e2 : 0x8e86a8, dia ? 0.0022 : 0.003, dia ? 0.55 : 0.6);
    grade.set(dia ? { uSombra: [0.8, 0.9, 1.24], uLuz: [1.12, 1.09, 1.04], uSat: -0.12, uContraste: 0.5, uExpo: 1.18, uPreto: 0.0 }
                  : { uSombra: [0.82, 0.8, 1.25], uLuz: [1.12, 1.04, 0.94], uSat: -0.08, uContraste: 0.5, uExpo: 1.1, uPreto: 0.0 });
    mundo.atualizar(0, !dia);
  };

  // ---------- câmeras ----------
  const camA = camKeys({ pos: [-1.15, 1.62, 5.75], look: [-2.35, 1.52, 2.6], fov: 34 }, [
    { t: 0.0, d: 1.6, pos: [-1.4, 1.6, 5.15], look: [-2.42, 1.5, 2.6], fov: 32 },
    { t: W.procurado - 0.03, d: 0.55, pos: [1.3, 1.75, 8.3], look: [-3.0, 1.32, 1.9], fov: 38 },
    { t: W.nordeste, d: 1.25, pos: [4.5, 9.5, 15], look: [-1.5, 0.4, -5], fov: 46 },
    { t: W.durante - 0.05, d: 1.1, pos: [9, 30, 26], look: [-0.5, 0, -32], fov: 50 },
    { t: 3.95, d: 1.6, lin: true, pos: [8, 27, 17], look: [-0.5, 0, -42], fov: 50 },
  ]);
  const pz = (t) => { const p = pedraEm(tau(t)); return p ? p.p[2] : PR[2]; };
  const camB = camKeys({ pos: [2.9, 1.55, -93.4], look: [0.0, 1.2, -104], fov: 40 }, [
    { t: 4.62, d: 1.2, pos: [2.7, 1.55, -93.9], look: [0.05, 1.2, -104], fov: 38 },
    { t: 4.96, d: 0.5, pos: [2.0, 1.45, -95.9], look: [0.15, 1.15, -102.0], fov: 33 },
    { t: TR - 0.01, d: 0.25, pos: (t) => { const p = pedraEm(tau(t)); const q = p ? p.p : PR; return [q[0] + 1.2, q[1] + 0.3, Math.max(q[2], PH[2] + 1.4) + 3.0]; }, look: (t) => { const p = pedraEm(tau(t)); const q = p ? p.p : PR; return [q[0], q[1], Math.max(q[2], PH[2]) - 1.2]; }, fov: 36 },
    { t: TH - 0.1, d: 0.25, pos: [1.0, 1.55, -108.0], look: [-0.4, 1.2, -111.9], fov: 34 },
    { t: W.policiais, d: 0.75, pos: [-1.2, 2.8, -121], look: [0.9, 0.6, -106], fov: 46 },
    { t: 6.9, d: 1, lin: true, pos: [-1.0, 2.9, -120.4], look: [0.9, 0.6, -105.4], fov: 45 },
  ]);
  // amanhecer: a câmera olha para o sol nascente, o Lampião fica contra a luz (como o pôr do sol da referência)
  const LCx = -6.15, LCz = 1.45, fx = 0.766, fz = 0.643, cpc = (d, y) => [LCx - fx * d, y, LCz - fz * d];
  const camC = camKeys({ pos: cpc(12.5, 4.6), look: [LCx + 2, 1.9, LCz + 1.6], fov: 48 }, [
    { t: 7.1, d: 1.0, pos: cpc(12, 4.3), look: [LCx + 2, 1.8, LCz + 1.6], fov: 47 },
    { t: W.manha - 0.03, d: 0.6, pos: cpc(4.8, 1.7), look: [LCx, 1.05, LCz], fov: 40 },
    { t: W.julho, d: 2.2, pos: cpc(3.6, 1.5), look: [LCx, 1.1, LCz], fov: 36 },
    { t: 9.7, d: 1.3, pos: cpc(3.0, 1.42), look: [LCx, 1.12, LCz], fov: 33 },
    { t: W.tudo - 0.02, d: 0.2, pos: cpc(1.55, 1.3), look: [LCx, 1.16, LCz], fov: 27 },
    { t: 11.5, d: 1, lin: true, pos: cpc(1.5, 1.3), look: [LCx, 1.16, LCz], fov: 26 },
  ]);

  // caneca: sai da mão de verdade no susto (posição da mão calculada pela pose desenhada)
  const tmp = document.createElement("canvas"); tmp.width = 900; tmp.height = 1100;
  const Pc = POSE_PADRAO(); Pc.sentado = true; Pc.dir = 0.35; Pc.bD = [0.9, -2.0]; Pc.bE = [-0.5, 0.8];
  const mc = desenharBoneco(tmp.getContext("2d"), LAMPIAO, Pc).maoD;
  const cp = camC(W.tudo).pos, LC = [-6.15, 0, 1.45], ry = Math.atan2(cp[0] - LC[0], cp[2] - LC[2]);
  const maoC = [LC[0] + Math.cos(ry) * mc[0], mc[1] - 0.08, LC[2] - Math.sin(ry) * mc[0]];
  const caneca = simular({ t0: W.tudo + 0.03, p: maoC, v: [Math.cos(ry) * 1.3, 2.3, -Math.sin(ry) * 1.3 + 0.4], w: 16, r: 0.05, e: 0.35, mu: 1.0, rolar: false, ate: 3 });
  const piscar = (t, seed) => { const per = 2.6 + hash(seed) * 1.2; const u = ((t + seed * 0.7) % per); return u < 0.1 ? 1 : 0; };
  const poseLamp = POSE_PADRAO, v3 = new THREE.Vector3();

  function aplicaCam(c, t, shake) {
    camera.position.set(...c.pos);
    // mão leve (deriva orgânica) para nunca ficar parada
    camera.position.x += Math.sin(t * 0.7) * 0.025; camera.position.y += Math.sin(t * 0.9 + 1) * 0.018;
    camera.lookAt(c.look[0], c.look[1], c.look[2]);
    camera.fov = c.fov; camera.updateProjectionMatrix();
    camera.setViewOffset(1080, 1920, shake[0], shake[1], 1080, 1920);
  }

  function esconderTudo() { [lamp.mesh, s1.mesh, s2.mesh, pedra, quepeM, canecaM, motas].forEach((m) => (m.visible = false)); poeira.forEach((s) => (s.visible = false)); }

  function desenharPoeira(tt, raioVisivel) {
    let k = 0;
    for (const ev of eventosPoeira) {
      const u = tt - ev.t; if (u < 0 || u > 1.4) continue;
      for (let j = 0; j < 4 && k < poeira.length; j++, k++) {
        const s = poeira[k], a = hash(ev.t * 100 + j) * Math.PI * 2, sp = 0.6 + hash(ev.t * 50 + j) * 0.8;
        const e = 1 - Math.exp(-u * 4);
        s.position.set(ev.p[0] + Math.cos(a) * sp * e * ev.f * 0.7, ev.p[1] + 0.1 + e * 0.35 * ev.f, ev.p[2] + Math.sin(a) * sp * e * ev.f * 0.7);
        const sc = (0.25 + e * 0.9) * ev.f; s.scale.set(sc, sc, 1);
        s.material.opacity = 0.75 * (1 - u / 1.4) ** 1.5; s.visible = true;
      }
    }
  }

  // ---------- plano A: o procurado + drone ----------
  function planoA(t) {
    esconderTudo();
    const c = camA(t);
    const foco = new THREE.Vector3(...c.look);
    const alto = c.pos[1] > 6;
    luz("dia", alto ? new THREE.Vector3(-1, 0, -14) : foco, alto ? 55 : 14);
    mundo.atualizar(t, false);
    aplicaCam(c, t, [0, 0]);
    if (!alto) moverMotas(t, c, 0xfff2d8);
    const P = poseLamp();
    let pos = [-2.4, 0, 2.6];
    P.olhos = "meio"; P.sobr = 0.65; P.boca = "sorriso"; P.dir = 0.15; P.piscar = piscar(t, 1);
    P.respira = 0.5 + 0.5 * Math.sin(t * 2.4);
    P.bD = [0.25, -0.5]; P.bE = [-0.2, 0.45];
    P.gestoD = "queixo"; P.gD = clamp((t - 0.1) / 0.35) - clamp((t - 1.5) / 0.3); P.cab = 0.07 * P.gD + 0.02 * Math.sin(t * 1.7);
    if (P.gD > 0) P.sobr = 0.65 + 0.25 * Math.sin(t * 3);
    if (t > T_CART + 0.05 && t < 2.45) { const u = t - T_CART - 0.05; P.dir = -0.6; P.sobr = -0.3; P.olhos = "ponto"; P.boca = "reta"; P.cab = -0.12 * Math.exp(-u * 6) * Math.cos(u * 18); }
    if (t > 2.12 && t < 2.75) { P.gestoE = "chapeu"; P.gE = Math.sin(Math.PI * clamp((t - 2.12) / 0.6)); }
    if (t >= 2.45) { P.boca = "sorriso"; P.dir = -0.1; }
    if (t > 2.85) {
      const u = t - 2.85, fase = u * 7.5;
      pos = [lerp(-2.4, -0.9, smooth(u / 1.5)), andar(P, fase), 2.6 - 1.35 * u];
      P.dir = -0.2;
    }
    lamp.pose(P, pos, camera.position, [1.02, 1.02, 1.02]);
    // cartaz
    const pc = POSTE_CARTAZ;
    const fim = new THREE.Vector3(pc.x + 0.075, 1.15, pc.z);
    const arr = cartazGeo.attributes.position.array;
    if (t < T_CART0) cartaz.visible = false;
    else {
      cartaz.visible = true;
      const u = clamp((t - T_CART0) / (T_CART - T_CART0));
      const ini = new THREE.Vector3(2.5, 3.4, 5.5), meio = new THREE.Vector3(-0.8, 2.6, 4.2);
      const p = ini.clone().lerp(meio, u).lerp(meio.clone().lerp(fim, u), u);
      cartaz.position.copy(p);
      cartaz.rotation.set(Math.sin(u * 9) * 0.6 * (1 - u), Math.PI / 2 + (1 - u) * 2.2, Math.sin(u * 7 + 1) * 0.5 * (1 - u));
      const tb = t - T_CART;
      for (let i = 0; i < arr.length; i += 3) {
        const x = cartazBase[i], y = cartazBase[i + 1];
        let z = 0;
        if (tb < 0) z = Math.sin(x * 6 + t * 14) * 0.06 + Math.sin(y * 5 + t * 11) * 0.05; // tremulando no vento
        else z = Math.sin(x * 7 + y * 3) * 0.05 * Math.exp(-tb * 7) * Math.cos(tb * 30) + (y > 0.3 ? 0.012 : 0); // bate e assenta
        arr[i + 2] = z;
      }
      cartazGeo.attributes.position.needsUpdate = true; cartazGeo.computeVertexNormals();
      if (tb >= 0) { const sq = 1 + 0.08 * Math.exp(-tb * 9) * Math.cos(tb * 40); cartaz.scale.set(sq, 2 - sq, 1); } else cartaz.scale.set(1, 1, 1);
    }
    dof.target.copy(alto ? new THREE.Vector3(-1, 0, -20) : new THREE.Vector3(pos[0], 1.4, pos[2]));
    dof.bokehScale = alto ? 0.8 : 4.5; dof.cocMaterial.focusRange = alto ? 60 : 1.8;
    return { trem: [0, 0], tinta: 1 };
  }

  // ---------- plano B: a pedrada no soldado ----------
  function planoB(t) {
    esconderTudo();
    const tt = tau(t);
    const c = camB(t);
    const sh = tremida(t, [[TH, 16], [T_CHAO_S1 + 0.25, 7]]);
    luz("dia", new THREE.Vector3(0, 0, -108), 18);
    mundo.atualizar(tt, false);
    aplicaCam(c, t, sh);
    moverMotas(tt, c, 0xfff2d8);
    // Lampião: espera, prepara, arremessa, comemora, foge
    const P = poseLamp(); P.dir = 1; P.olhos = "meio"; P.sobr = 0.75; P.boca = "sorriso"; P.piscar = piscar(tt, 2);
    P.respira = 0.5 + 0.5 * Math.sin(tt * 3); P.agacha = 0.25; P.pedra = tt < TR; P.bracoDAtras = tt >= 4.95 && tt < 5.33;
    P.bE = [-0.5, 0.5]; P.bD = [0.35, -0.4]; P.pE = [-0.25, 0.05]; P.pD = [0.3, -0.1];
    const W0 = 4.95;
    if (tt >= W0 && tt < 5.30) { const u = smooth((tt - W0) / 0.35); P.bD = [lerp(0.35, -1.9, u), lerp(-0.4, -0.5, u)]; P.incl = -0.28 * u; P.agacha = 0.25 + 0.2 * u; P.bE = [lerp(-0.5, 0.9, u), 0.3]; P.boca = "dentes"; P.sobr = 1; }
    if (tt >= 5.30) { const u = tt - 5.30; P.cab += 0.22 * Math.exp(-u * 7) * Math.sin(u * 16); }
    if (tt >= 5.30 && tt < 5.37) { const u = (tt - 5.30) / 0.07; P.bD = [lerp(-1.9, 2.0, u), lerp(-0.5, 0.15, u)]; P.incl = lerp(-0.28, 0.32, u); P.agacha = 0.45; P.bE = [lerp(0.9, -1.0, u), 0.4]; P.boca = "dentes"; P.sobr = 1; }
    else if (tt >= 5.37) { const u = clamp((tt - 5.37) / 0.4); const e = 1 - Math.exp(-u * 5); P.bD = [lerp(2.0, 0.7, e), lerp(0.15, 0.6, e)]; P.incl = lerp(0.32, 0.12, e); P.agacha = lerp(0.45, 0.3, e); P.bE = [-1.0, 0.4]; P.olhos = "ponto"; }
    let lz = LB_Z(tt), ly = 0;
    if (tt >= TH + 0.02) { P.olhos = "feliz"; P.boca = "riso"; P.sobr = 0.2; const r = Math.abs(Math.sin(tt * 22)); ly += 0.018 * r; P.incl += 0.05 * Math.sin(tt * 22); P.respira = r; P.cab = -0.12 - 0.05 * r; P.gestoE = "boca"; P.gE = clamp((tt - TH - 0.1) / 0.2) * (tt < 6.05 ? 1 : 0); }
    if (tt >= 6.05) { const fase = (tt - 6.05) * 14; ly = correr(P, fase, -1); P.dir = -1; P.agacha = 0; }
    lamp.pose(P, [LAMP_B[0], ly, lz], camera.position, [1.04, 1.04, 1.04]);
    // soldado 1
    const A = poseLamp(); A.dir = -1; A.olhos = "ponto"; A.sobr = 0.9; A.boca = "grito"; A.rubor = 0.2;
    let rz = 0;
    if (tt < TH) { const y = correr(A, (tt - 4.5) * 13, -1); A.boca = "aberta"; s1.pose(A, [-0.45, y, S1(tt)], camera.position, [1, 1, 1]); }
    else {
      A.semChapeu = true; A.olhos = tt < TH + 0.6 ? "choque" : "espiral"; A.boca = tt < TH + 0.6 ? "grito" : "aberta"; A.sobr = -0.6;
      A.estrelas = tt > T_CHAO_S1 ? tt * 1.2 : 0;
      A.bE = [-1.2, -0.6]; A.bD = [1.4, 0.4]; A.pE = [0.5, 0.3]; A.pD = [0.2, 0];
      rz = quedaS1(tt);
      const ch = tt - T_CHAO_S1;
      if (ch > 0.3) { rz += 0.14 * Math.sin(clamp((ch - 0.3) / 0.6) * Math.PI); A.bD = [1.4 + 0.3 * Math.sin(tt * 18) * Math.exp(-(ch - 0.3) * 3), 0.4]; A.pE = [0.5 + 0.2 * Math.sin(tt * 15 + 1) * Math.exp(-(ch - 0.3) * 3), 0.3]; }
      s1.pose(A, [-0.45, 0.34 * Math.min(1, -rz / 1.5), S1(tt)], camera.position, [1, 1, 1], rz);
    }
    // soldado 2: freia e se assusta
    const B = poseLamp(); B.dir = -1; B.olhos = "ponto"; B.sobr = 0.8; B.boca = "aberta"; B.piscar = piscar(tt, 5);
    if (tt < TH + 0.1) { const y = correr(B, (tt - 4.5) * 12.5 + 1.3, -1); s2.pose(B, [0.95, y, S2(tt)], camera.position, [1, 1, 1]); }
    else { const u = clamp((tt - TH - 0.1) / 0.4); B.olhos = "choque"; B.sobr = -1; B.suor = clamp(u * 2); B.incl = 0.25 * (1 - u) - 0.08; B.bE = [-0.9, -1.2]; B.bD = [0.9, 1.2]; B.gestoD = "boca"; B.gestoE = "boca"; B.gD = B.gE = clamp((tt - TH - 0.25) / 0.2); B.cab = 0.1 * Math.exp(-u * 4) * Math.sin(u * 14); B.agacha = 0.3 * (1 - u); B.quadril = Math.sin(tt * 55) * 3 * u; B.piscar = ((tt * 4) % 1) < 0.08 ? 1 : 0; const rec = 0.4 * smooth((tt - TH - 0.65) / 0.35); if (rec > 0 && rec < 0.39) { B.pE = [-0.35, 0.2]; B.pD = [0.2, 0]; } s2.pose(B, [0.95, 0, S2(tt) - rec], camera.position, [1, 1, 1]); }
    // pedra
    const pe = pedraEm(tt);
    if (pe) { pedra.visible = true; pedra.position.set(...pe.p); pedra.rotation.set(pe.ang, pe.ang * 0.6, 0); }
    // quepe
    if (tt >= TH) { const q = quepe.em(tt); quepeM.visible = true; quepeM.position.set(q.x, q.y - 0.06, q.z); quepeM.lookAt(camera.position.x, q.y - 0.06, camera.position.z); quepeM.rotateZ(q.ang); }
    desenharPoeira(tt);
    const alvo = tt < TR ? new THREE.Vector3(LAMP_B[0], 1.4, LAMP_B[2]) : tt < TH + 0.3 ? new THREE.Vector3(...(pe ? pe.p : PH)) : t < W.policiais + 0.2 ? new THREE.Vector3(-0.45, 1.2, S1(tt)) : new THREE.Vector3(-0.2, 1, -112);
    if (tt >= TH && tt < TH + 0.3) alvo.set(-0.45, 1.6, S1(tt));
    dof.target.copy(alvo); dof.bokehScale = 4; dof.cocMaterial.focusRange = t > W.policiais + 0.3 ? 8 : 2.2;
    return { flash: t >= TH && t < TH + 0.12 ? 0.45 * (1 - (t - TH) / 0.12) : 0 };
  }

  // ---------- plano C: o amanhecer e o susto ----------
  function planoC(t) {
    esconderTudo();
    const c = camC(t);
    const sh = tremida(t, [[W.tudo, 18]]);
    luz("aurora", new THREE.Vector3(-5.5, 0, 1.5), 14);
    mundo.atualizar(t, true);
    aplicaCam(c, t, sh);
    moverMotas(t, c, 0xffd09a);
    const P = poseLamp(); P.sentado = true; P.dir = 0.35; P.olhos = "meio"; P.sobr = 0.25; P.boca = "sorriso"; P.piscar = piscar(t, 3);
    P.respira = 0.5 + 0.5 * Math.sin(t * 2.2); P.caneca = true;
    P.bD = [0.9, -2.0]; P.bE = [-0.5, 0.8];
    // gole na palavra "julho"
    const g1 = clamp((t - 8.55) / 0.35) - clamp((t - 9.6) / 0.35);
    P.gestoE = "queixo"; P.gE = clamp((t - 9.7) / 0.35) - clamp((t - 10.9) / 0.1); P.cab = 0.06 * P.gE + 0.02 * Math.sin(t * 1.3);
    if (g1 > 0) { P.bD = [lerp(0.9, 0.5, g1), lerp(-2.0, -2.6, g1)]; P.olhos = g1 > 0.6 ? "fechado" : P.olhos; }
    let pulo = 0;
    if (t >= W.tudo) {
      const u = t - W.tudo;
      pulo = 0.13 * Math.sin(Math.PI * clamp(u / 0.32)); P.quadril = Math.sin(t * 70) * 4 * Math.exp(-u * 2);
      P.olhos = "choque"; P.boca = "grito"; P.sobr = -1; P.caneca = false; P.suor = clamp(u * 4); P.dir = 0;
      P.chapeuY = -110 * Math.exp(-u * 7) * Math.abs(Math.cos(u * 14)); P.chapeuRot = 0.25 * Math.exp(-u * 6) * Math.sin(u * 20);
      P.gestoD = "cabeca"; P.gestoE = "cabeca"; P.gD = P.gE = clamp(u / 0.12); P.cab = 0.14 * Math.exp(-u * 5) * Math.sin(u * 22);
      const q = caneca.em(t); canecaM.visible = true; canecaM.position.set(q.x, q.y, q.z); canecaM.rotation.set(q.ang, 0, q.ang * 0.5);
    }
    lamp.pose(P, [-6.15, pulo, 1.45], camera.position, [1, 1, 1]);
    cartaz.visible = true;
    dof.target.set(-6.15, 1.0, 1.45); dof.bokehScale = 4.5; dof.cocMaterial.focusRange = 1.6;
    return { flash: t >= W.tudo && t < W.tudo + 0.15 ? 0.6 * (1 - (t - W.tudo) / 0.15) : 0 };
  }

  const planos = [planoA, planoB, planoC];
  const gctx = sobre.getContext("2d");
  function desenhar(i, t) {
    const r = planos[i](t) || {};
    composer.render();
    return r;
  }

  function quadro(t) {
    t = clamp(t, 0, DUR - 1 / 60);
    let i = t < T_AB[1] ? 0 : t < T_BC[1] ? 1 : 2;
    let fade = 0, anterior = -1;
    if (t >= T_AB[0] && t < T_AB[1]) { anterior = 0; i = 1; fade = 1 - (t - T_AB[0]) / (T_AB[1] - T_AB[0]); }
    if (t >= T_BC[0] && t < T_BC[1]) { anterior = 1; i = 2; fade = 1 - (t - T_BC[0]) / (T_BC[1] - T_BC[0]); }
    gctx.clearRect(0, 0, 1080, 1920);
    if (anterior >= 0) { desenhar(anterior, t); gctx.globalAlpha = smooth(fade); gctx.drawImage(canvas, 0, 0); gctx.globalAlpha = 1; }
    const r = desenhar(i, t);
    flash.style.opacity = String(r.flash || 0);
    // legenda
    let txt = ""; for (const [w, s] of LEGENDAS) if (t >= s - 0.02) txt = w;
    leg.textContent = txt;
  }

  return { quadro };
}

