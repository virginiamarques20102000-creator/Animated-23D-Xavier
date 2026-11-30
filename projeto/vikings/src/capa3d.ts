// Capa (thumbnail) realista: praia ao pôr do sol vermelho, frota viking chegando, aldeia em chamas na falésia,
// guerreiros em silhueta (manequim da Universal Animation Library posado), brasas, raios de luz e bloom.
// Rochas e falésias fotogramétricas do Poly Haven (CC0), céu HDRI do Poly Haven, barcos montados por código.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { barco, ceu, rnd } from "./sets3d";

const LW = 2560, LH = 1440, P = new URLSearchParams(location.search), VAR = +(P.get("v") ?? 0);
const L = new GLTFLoader();
const nat = async (n: string) => (await L.loadAsync(`assets/ph/${n}/1k/${n}_1k.gltf`)).scene;
const radial = (stops: [number, string][], s = 128) => { const c = document.createElement("canvas"); c.width = c.height = s; const g = c.getContext("2d")!, gr = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  stops.forEach(([k, cc]) => gr.addColorStop(k, cc)); g.fillStyle = gr; g.fillRect(0, 0, s, s); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const T_FOGO = radial([[0, "rgba(255,250,220,1)"], [0.25, "rgba(255,190,80,0.9)"], [0.6, "rgba(255,90,20,0.35)"], [1, "rgba(120,20,0,0)"]]);
const T_FUMO = radial([[0, "rgba(40,30,28,0.9)"], [0.6, "rgba(30,24,22,0.45)"], [1, "rgba(20,16,14,0)"]]);
const T_BRASA = radial([[0, "rgba(255,255,230,1)"], [0.3, "rgba(255,170,60,0.9)"], [1, "rgba(255,80,0,0)"]], 32);
const sprite = (t: THREE.Texture, add: boolean, op = 1) => new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, opacity: op, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending });

(window as any).capa = async () => {
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setPixelRatio(1); R.setSize(LW, LH, false);
  R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 0.82; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(R.domElement);
  const S = new THREE.Scene(), sky = await ceu(VAR === 1 ? "qwantani_dusk_2_puresky" : "industrial_sunset_02_puresky"); S.background = sky; S.environment = sky; S.environmentIntensity = 0.55; S.backgroundIntensity = 0.75;
  S.fog = new THREE.FogExp2(new THREE.Color("#7a3a22"), 0.0085);
  const r = rnd(865);
  // chão: areia molhada e o mar refletindo o céu
  const tSand = (() => { const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d")!; g.fillStyle = "#6a5440"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 9000; i++) { g.fillStyle = ["#5a4434", "#7a6450", "#4a3a2c", "#8a7058"][i % 4]; g.fillRect(Math.random() * 512, Math.random() * 512, 2, 2); } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(40, 40); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const areia = new THREE.Mesh(new THREE.PlaneGeometry(400, 120), new THREE.MeshStandardMaterial({ map: tSand, color: "#8a7a70", roughness: 0.97, metalness: 0 })); areia.rotation.x = -Math.PI / 2; areia.position.set(0, 0, 20); areia.receiveShadow = true; S.add(areia);
  const mg = new THREE.PlaneGeometry(1200, 900, 200, 160); const mp = mg.attributes.position as THREE.BufferAttribute; for (let i = 0; i < mp.count; i++) { const x = mp.getX(i), y = mp.getY(i); mp.setZ(i, 0.18 * Math.sin(x * 0.4) * Math.cos(y * 0.33) + 0.08 * Math.sin(x * 1.3 + y)); } mg.computeVertexNormals();
  const mar = new THREE.Mesh(mg, new THREE.MeshStandardMaterial({ color: "#1c1a22", roughness: 0.08, metalness: 0.85 })); mar.rotation.x = -Math.PI / 2; mar.position.set(0, -0.15, -490); S.add(mar);
  const esp = new THREE.Mesh(new THREE.PlaneGeometry(400, 0.8), new THREE.MeshBasicMaterial({ color: "#ffd8b0", transparent: true, opacity: 0.55 })); esp.rotation.x = -Math.PI / 2; esp.position.set(0, -0.05, -40.5); S.add(esp);
  // falésias e rochas reais (Poly Haven)
  const cl1 = await nat("coastal_cliff_04"), cl2 = await nat("coastal_cliff_01"), rk = await nat("coast_rocks_03"), rk2 = await nat("coast_rocks_05"), rk3 = await nat("coast_land_rocks_02");
  const por = (o: THREE.Object3D, x: number, y: number, z: number, s: number, ry: number) => { const c = o.clone(); c.position.set(x, y, z); c.scale.setScalar(s); c.rotation.y = ry; c.traverse((m: any) => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; } }); S.add(c); return c; };
  por(cl1, -62, -1, -78, 1.6, 0.9); por(cl2, 75, -1, -95, 1.7, -0.7); por(cl2, -140, -2, -170, 2.2, 0.4);
  por(rk, -26, -0.6, -36, 0.4, 1.2); por(rk, 30, -0.6, -42, 0.35, -0.4);
  for (let i = 0; i < 14; i++) por(r() < 0.5 ? rk2 : rk3, (r() < 0.5 ? -1 : 1) * (6 + r() * 26), -0.2, -8 - r() * 26, 0.6 + r() * 1.3, r() * 6);
  // a frota: barcos encalhados na areia e outros chegando
  const navios = new THREE.Group(); S.add(navios); const W3 = (o: THREE.Object3D) => o;
  barco(navios, -21, 34, Math.PI * 0.7, 1.1, 11, { remos: false, vela: false, y: -0.1, inclina: 0.05 }); barco(navios, 20, 38, Math.PI * 0.33, 1.05, 12, { remos: false, vela: false, y: -0.15, inclina: -0.04 });
  for (let i = 0; i < 9; i++) barco(navios, -70 + i * 17 + r() * 6, 60 + r() * 70, -Math.PI / 2 + (r() - 0.5) * 0.5, 1.2, 20 + i, { remos: true, y: -0.6 });
  navios.traverse((m: any) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); W3(navios);
  // aldeia em chamas na falésia (fogo, fumaça e luz)
  const fogo = (x: number, y: number, z: number, esc: number, n = 26) => { const gr = new THREE.Group(); gr.position.set(x, y, z); S.add(gr);
    for (let i = 0; i < n; i++) { const sp = new THREE.Sprite(sprite(T_FOGO, true, 0.5)); const h = r(); sp.position.set((r() - 0.5) * esc * 1.2, h * esc * 1.6, (r() - 0.5) * esc * 0.6); sp.scale.setScalar(esc * (1.4 - h * 0.9) * (0.7 + r() * 0.6)); gr.add(sp); }
    for (let i = 0; i < 22; i++) { const sp = new THREE.Sprite(sprite(T_FUMO, false, 0.75)); const h = 1 + i * 0.45; sp.position.set((r() - 0.3) * esc + i * esc * 0.18, esc * (1.2 + h), (r() - 0.5) * esc); sp.scale.setScalar(esc * (1.6 + h * 0.6)); gr.add(sp); }
    const pl = new THREE.PointLight("#ff6a20", 160 * esc, 40 * esc, 2); pl.position.set(0, esc * 0.8, 0); gr.add(pl); };
  fogo(-48, 11, -70, 4.2); fogo(-36, 9.5, -64, 3.0); fogo(-60, 12, -82, 3.4); fogo(-22, 1.2, -36, 0.9); fogo(52, 9, -80, 2.6);
  // casas e um mosteiro em silhueta no alto da falésia, pegando fogo
  const casa = (x: number, y: number, z: number, w: number, h: number, ry: number) => { const m = new THREE.MeshStandardMaterial({ color: "#1a120c", roughness: 1 }); const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, w * 0.6), m); b.position.set(x, y + h / 2, z); b.rotation.y = ry; S.add(b);
    const t = new THREE.Mesh(new THREE.ConeGeometry(w * 0.78, h * 0.9, 4), m); t.position.set(x, y + h + h * 0.45, z); t.rotation.y = ry + Math.PI / 4; S.add(t); };
  casa(-50, 10, -72, 7, 4, 0.3); casa(-40, 9, -66, 5, 3, -0.2); casa(-58, 11, -80, 6, 3.5, 0.6);
  const torre = new THREE.Mesh(new THREE.BoxGeometry(3.6, 12, 3.6), new THREE.MeshStandardMaterial({ color: "#16100c", roughness: 1 })); torre.position.set(-44, 16, -76); S.add(torre);
  const cz1 = new THREE.Mesh(new THREE.BoxGeometry(0.5, 3, 0.5), torre.material); cz1.position.set(-44, 23.5, -76); S.add(cz1); const cz2 = new THREE.Mesh(new THREE.BoxGeometry(2, 0.5, 0.5), torre.material); cz2.position.set(-44, 24.2, -76); S.add(cz2);
  // guerreiros: manequim da animação posado, com elmo, escudo, machado, barba e manto de pele
  const lib = await L.loadAsync("assets/anim/AnimationLibrary_Godot_Standard.gltf"), lib2 = await L.loadAsync("assets/anim/ual2.glb");
  const clips = new Map([...lib.animations.map((a) => [a.name, [a, lib.scene]]), ...lib2.animations.map((a) => [a.name, [a, lib2.scene]])] as [string, [THREE.AnimationClip, THREE.Object3D]][]);
  const pele = new THREE.MeshStandardMaterial({ color: "#2a1c16", roughness: 0.75 }), ferro = new THREE.MeshStandardMaterial({ color: "#8a8c90", roughness: 0.32, metalness: 0.9 }), couro = new THREE.MeshStandardMaterial({ color: "#2a1a10", roughness: 0.85 });
  const madeira = new THREE.MeshStandardMaterial({ color: "#3a2616", roughness: 0.8 }), pelo = new THREE.MeshStandardMaterial({ color: "#3a3028", roughness: 1 });
  const osso = (m: THREE.Object3D, n: string) => { let o: THREE.Object3D | null = null; m.traverse((x) => { if (x.name.replace(/\./g, "") === n) o = x; }); return o as unknown as THREE.Object3D; };
  const guerreiro = (x: number, z: number, ry: number, clip: string, t: number, esc = 1, cor = "#7a1a1a", heroi = false) => {
    const [cl, base] = clips.get(clip)!, u2 = base === lib2.scene; const m = skClone(base) as THREE.Group; m.traverse((o: any) => { if (o.isMesh) { o.material = pele; o.castShadow = true; o.receiveShadow = true; } });
    m.position.set(x, 0, z); m.rotation.y = ry; m.scale.setScalar(esc); S.add(m); const mx = new THREE.AnimationMixer(m); const a = mx.clipAction(cl); a.play(); a.time = t; mx.update(0);
    const cab = osso(m, u2 ? "Head" : "DEF-head"), mE = osso(m, u2 ? "hand_l" : "DEF-handL"), mD = osso(m, u2 ? "hand_r" : "DEF-handR"), peito = osso(m, u2 ? "spine_03" : "DEF-spine003");
    const elmo = new THREE.Mesh(new THREE.SphereGeometry(0.13, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), ferro); elmo.position.set(0, 0.155, 0.0); cab.add(elmo);
    const aro = new THREE.Mesh(new THREE.TorusGeometry(0.128, 0.012, 8, 24), ferro); aro.rotation.x = Math.PI / 2; aro.position.set(0, 0.155, 0.0); cab.add(aro);
    const nasal = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.1, 0.02), ferro); nasal.position.set(0, 0.11, 0.125); cab.add(nasal);
    const ponta = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.05, 8), ferro); ponta.position.set(0, 0.29, 0); cab.add(ponta);
    const barba = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.24, 10), pelo); barba.rotation.x = Math.PI; barba.position.set(0, -0.02, 0.1); cab.add(barba);
    const cabelo = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 0.28, 12, 1, true), pelo); cabelo.position.set(0, -0.04, -0.03); cab.add(cabelo);
    const manto = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.32, 0.95, 16, 1, true, Math.PI * 0.6, Math.PI * 0.8), new THREE.MeshStandardMaterial({ color: cor, roughness: 0.9, side: THREE.DoubleSide })); manto.position.set(0, -0.32, -0.06); peito.add(manto);
    const malha = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.2, 0.62, 16), new THREE.MeshStandardMaterial({ color: "#5a5a5e", roughness: 0.45, metalness: 0.75 })); malha.position.set(0, -0.2, 0); peito.add(malha);
    const cinto = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.025, 6, 20), couro); cinto.rotation.x = Math.PI / 2; cinto.position.set(0, -0.42, 0); peito.add(cinto);
    const gola = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.07, 8, 18), pelo); gola.rotation.x = Math.PI / 2; gola.position.set(0, 0.12, 0); peito.add(gola);
    const esc2 = new THREE.Group(); mE.add(esc2); const disco = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.035, 32), new THREE.MeshStandardMaterial({ color: heroi ? "#6a1414" : ["#5a1a12", "#3a2a1a", "#1a2a3a", "#4a3a12"][Math.floor(r() * 4)], roughness: 0.7 }));
    disco.rotation.z = Math.PI / 2; disco.position.set(0.04, 0.05, 0); esc2.add(disco); const bossa = new THREE.Mesh(new THREE.SphereGeometry(0.08, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), ferro); bossa.rotation.z = -Math.PI / 2; bossa.position.set(0.06, 0.05, 0); esc2.add(bossa);
    const borda = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.015, 6, 32), ferro); borda.rotation.y = Math.PI / 2; borda.position.set(0.04, 0.05, 0); esc2.add(borda);
    const machado = new THREE.Group(); mD.add(machado); const cabo = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, heroi ? 1.4 : 0.85, 8), madeira); cabo.position.set(0, 0.05, 0); machado.add(cabo);
    const sh = new THREE.Shape(); sh.moveTo(0, -0.05); sh.quadraticCurveTo(0.12, -0.08, 0.2, -0.2); sh.quadraticCurveTo(0.26, 0.02, 0.2, 0.18); sh.quadraticCurveTo(0.12, 0.08, 0, 0.06); sh.closePath();
    const lamina = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.012, bevelEnabled: false }), ferro); lamina.rotation.y = -Math.PI / 2; lamina.position.set(0.006, heroi ? 0.66 : 0.4, 0.0); machado.add(lamina); machado.rotation.set(0, 0, Math.PI / 2);
    return m; };
  // o herói no primeiro plano, machado erguido, e o exército vindo pela praia
  guerreiro(VAR === 2 ? -1.2 : 1.45, -3.0, -0.35, "Sword_Attack", 0.42, 1.12, "#6a1010", true);
  for (let i = 0; i < 26; i++) { const x = -14 + r() * 28, z = -9 - r() * 22; if (Math.abs(x - 1.3) < 2.2 && z > -12) continue; guerreiro(x, z, -0.1 + (r() - 0.5) * 0.6, ["Walk_Loop", "Jog_Fwd_Loop", "Sword_Idle", "Idle_Loop"][i % 4], r() * 1.2, 0.95 + r() * 0.12, ["#5a1a12", "#2a2a3a", "#4a3a1a", "#3a1a2a"][i % 4]); }
  // luz: sol baixo atrás (contraluz) + preenchimento frio
  const sol = new THREE.DirectionalLight("#ff8a48", 3.2); sol.position.set(-20, 14, -90); sol.target.position.set(0, 0, 0); sol.castShadow = true; sol.shadow.mapSize.set(4096, 4096); Object.assign(sol.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 220 }); S.add(sol, sol.target);
  const rim = new THREE.DirectionalLight("#ffb070", 2.4); rim.position.set(18, 8, -30); S.add(rim); S.add(new THREE.HemisphereLight("#6a4a5a", "#2a1a12", 0.35));
  const frente = new THREE.PointLight("#ff7a30", 14, 8, 2); frente.position.set(3.5, 2.6, -1.5); S.add(frente);
  // brasas no ar e raios de luz
  for (let i = 0; i < 520; i++) { const sp = new THREE.Sprite(sprite(T_BRASA, true, 0.9)); sp.position.set(-30 + r() * 60, r() * 16, -4 - r() * 70); sp.scale.setScalar(0.06 + r() * 0.22 * (1 + (-sp.position.z) / 30)); S.add(sp); }
  const raio = (x: number, y: number, z: number, ang: number, len: number, w: number, op: number) => { const g = new THREE.PlaneGeometry(w, len); g.translate(0, -len / 2, 0); const c = document.createElement("canvas"); c.width = 64; c.height = 256; const k = c.getContext("2d")!; const gr = k.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "rgba(255,200,140,1)"); gr.addColorStop(1, "rgba(255,120,60,0)"); k.fillStyle = gr; k.fillRect(0, 0, 64, 256);
    const hz = k.createLinearGradient(0, 0, 64, 0); hz.addColorStop(0, "rgba(0,0,0,1)"); hz.addColorStop(0.5, "rgba(0,0,0,0)"); hz.addColorStop(1, "rgba(0,0,0,1)"); k.globalCompositeOperation = "destination-out"; k.fillStyle = hz; k.fillRect(0, 0, 64, 256);
    const t = new THREE.CanvasTexture(c); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })); m.position.set(x, y, z); m.rotation.z = ang; S.add(m); };
  for (let i = 0; i < 7; i++) raio(-8 + i * 3.4, 34, -95, -0.35 + i * 0.1, 110, 6 + r() * 6, 0.07 + r() * 0.05);
  const solDisco = new THREE.Sprite(sprite(radial([[0, "rgba(255,250,230,1)"], [0.15, "rgba(255,210,150,0.9)"], [0.5, "rgba(255,120,60,0.25)"], [1, "rgba(255,60,20,0)"]], 256), true, 1)); solDisco.position.set(-22, 9, -170); solDisco.scale.setScalar(30); (solDisco.material as THREE.SpriteMaterial).opacity = 0.7; (solDisco.material as THREE.SpriteMaterial).fog = false; S.add(solDisco);
  // câmera baixa, olhando o herói de baixo para cima
  const cam = new THREE.PerspectiveCamera(38, LW / LH, 0.1, 3000); cam.position.set(0.3, 1.0, 1.6); cam.lookAt(0, 3.2, -30);
  const comp = new EffectComposer(R); comp.setSize(LW, LH); comp.addPass(new RenderPass(S, cam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(LW, LH), 0.42, 0.5, 0.9)); comp.addPass(new OutputPass());
  comp.render();
  // acabamento 2D: contraste, vinheta, aberração de cor leve, grão
  const out = document.createElement("canvas"); out.width = LW; out.height = LH; const g = out.getContext("2d")!; g.filter = "contrast(1.12) saturate(1.18)"; g.drawImage(R.domElement, 0, 0); g.filter = "none";
  const vg = g.createRadialGradient(LW / 2, LH * 0.52, LH * 0.35, LW / 2, LH * 0.52, LW * 0.62); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(10,2,0,0.78)"); g.fillStyle = vg; g.fillRect(0, 0, LW, LH);
  { const ce = g.createLinearGradient(0, 0, 0, LH * 0.62); ce.addColorStop(0, "rgba(70,8,10,0.85)"); ce.addColorStop(0.55, "rgba(190,50,20,0.35)"); ce.addColorStop(1, "rgba(255,140,60,0)"); g.globalCompositeOperation = "multiply"; g.fillStyle = ce; g.fillRect(0, 0, LW, LH * 0.62); }
  g.globalCompositeOperation = "screen"; const fl = g.createRadialGradient(LW * 0.33, LH * 0.38, 0, LW * 0.33, LH * 0.38, LW * 0.35); fl.addColorStop(0, "rgba(255,150,70,0.35)"); fl.addColorStop(1, "rgba(255,80,20,0)"); g.fillStyle = fl; g.fillRect(0, 0, LW, LH); g.globalCompositeOperation = "source-over";
  const im = g.getImageData(0, 0, LW, LH), d = im.data; for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 14; d[i] += n; d[i + 1] += n; d[i + 2] += n; } g.putImageData(im, 0, 0);
  (window as any).RESULT = out.toDataURL("image/jpeg", 0.95); return true;
};
