// Thumbnail realista: close do Rei Leproso com máscara de prata (metal de verdade refletindo o pôr do sol), coroa de ouro,
// capuz de cota de malha e sobreveste branca com a cruz de Jerusalém; atrás, o exército de Saladino até o horizonte,
// estandartes amarelos e poeira contra o céu vermelho. Fundo desfocado (render em duas camadas), bloom e acabamento 2D.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { ceu, rnd } from "./levante";

const LW = 2560, LH = 1440, P = new URLSearchParams(location.search), VAR = +(P.get("v") ?? 0);
const L = new GLTFLoader();
const nat = async (n: string) => (await L.loadAsync(`assets/ph/${n}/1k/${n}_1k.gltf`)).scene;
const radial = (stops: [number, string][], s = 128) => { const c = document.createElement("canvas"); c.width = c.height = s; const g = c.getContext("2d")!, gr = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  stops.forEach(([k, cc]) => gr.addColorStop(k, cc)); g.fillStyle = gr; g.fillRect(0, 0, s, s); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const T_PO = radial([[0, "rgba(200,150,100,0.85)"], [0.6, "rgba(170,110,70,0.35)"], [1, "rgba(150,90,50,0)"]]);
const T_GRAO = radial([[0, "rgba(255,240,200,1)"], [0.35, "rgba(255,190,110,0.7)"], [1, "rgba(255,120,40,0)"]], 32);
const sprite = (t: THREE.Texture, add: boolean, op = 1) => new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, opacity: op, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending });
const tex = (w: number, h: number, f: (g: CanvasRenderingContext2D) => void, srgb = true) => { const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d")!); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const gs = (a: number, s: number) => Math.exp(-(a / s) * (a / s));

// ---------- a máscara ----------
const R0 = 0.105, SX = 0.8, SY = 1.17, SZ = 0.92;
const PH0 = Math.PI / 2 - 1.32, PHL = 2.64, TH0 = 0.42, THL = 2.05;
// relevo do rosto (nx, ny = direção normalizada; frente = +z)
const relevo = (nx: number, ny: number) => {
  const ax = Math.abs(nx);
  const narizPerfil = ny > -0.24 ? 0.18 + 0.82 * Math.min(1, Math.max(0, (0.2 - ny) / 0.44)) : gs(ny + 0.24, 0.05);
  const nariz = 0.03 * gs(nx, 0.075 + 0.04 * Math.max(0, -ny)) * narizPerfil * (ny < 0.24 ? 1 : gs(ny - 0.24, 0.05));
  const asa = 0.008 * gs(ny + 0.2, 0.05) * gs(ax - 0.1, 0.05);
  const testa = 0.013 * gs(ny - 0.21, 0.055) * gs(ax - 0.27, 0.2);
  const orbita = -0.014 * gs(ny - 0.07, 0.075) * gs(ax - 0.3, 0.12);
  const maca = 0.007 * gs(ny + 0.06, 0.09) * gs(ax - 0.45, 0.12);
  const bochecha = -0.005 * gs(ny + 0.3, 0.1) * gs(ax - 0.42, 0.1);
  const labioS = 0.006 * gs(ny + 0.4, 0.035) * gs(nx, 0.16), labioI = 0.007 * gs(ny + 0.48, 0.035) * gs(nx, 0.13);
  const fenda = -0.004 * gs(ny + 0.44, 0.012) * gs(nx, 0.15);
  const tempora = -0.008 * gs(ny - 0.2, 0.15) * gs(ax - 0.62, 0.1);
  const queixo = 0.011 * gs(ny + 0.66, 0.07) * gs(nx, 0.2);
  return tempora + nariz + asa + testa + orbita + maca + bochecha + labioS + labioI + fenda + queixo;
};
// olho amendoado (furo na máscara)
const OLHO_X = 0.3, OLHO_Y = 0.075;
const noOlho = (nx: number, ny: number, folga = 0) => { const dx = Math.abs(nx) - OLHO_X, k = dx / (0.145 + folga); if (Math.abs(k) >= 1) return false;
  const dy = ny - OLHO_Y - 0.035 * dx / 0.145; return Math.abs(dy) < (0.042 + folga) * (1 - k * k) * (dy > 0 ? 1.1 : 0.85); };
const mascara = () => {
  const g = new THREE.SphereGeometry(R0, 320, 240, PH0, PHL, TH0, THL); const p = g.attributes.position as THREE.BufferAttribute, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); const f = Math.max(0, v.z), r = R0 + relevo(v.x, v.y) * Math.min(1, f * 1.6) * 1.0;
    const afina = 1 - 0.2 * Math.max(0, -v.y - 0.05) - 0.05 * Math.max(0, v.y - 0.3); p.setXYZ(i, v.x * r * SX * afina, v.y * r * SY, v.z * r * SZ * (1 - 0.06 * Math.max(0, -v.y))); }
  g.computeVertexNormals();
  // alpha (furos dos olhos) e relevo fino (filete gravado na borda, arabescos na testa)
  const S = 1024; const uv2n = (u: number, vv: number) => { const phi = PH0 + u * PHL, th = TH0 + (1 - vv) * THL; return [-Math.cos(phi) * Math.sin(th), Math.cos(th)]; };
  const alpha = tex(S, S, (c) => { const im = c.createImageData(S, S); for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const [nx, ny] = uv2n(x / S, 1 - y / S); const o = noOlho(nx, ny) ? 0 : 255; const k = (y * S + x) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = o; im.data[k + 3] = 255; } c.putImageData(im, 0, 0); }, false);
  const bump = tex(S, S, (c) => { const im = c.createImageData(S, S); for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const u = x / S, vv = 1 - y / S; const [nx, ny] = uv2n(u, vv);
    let b = 128; const bordaU = Math.min(u, 1 - u), bordaV = Math.min(vv, 1 - vv);
    if (bordaU < 0.025 || bordaV < 0.02) b = 175; else if (bordaU < 0.032 || bordaV < 0.027) b = 90;
    if (noOlho(nx, ny, 0.018) && !noOlho(nx, ny, 0.004)) b = 170;
    if (ny > 0.3 && ny < 0.55) { const ondas = Math.sin(nx * 60 + Math.sin(ny * 40) * 2.2) * Math.sin(ny * 48); if (Math.abs(ondas) < 0.12 && Math.abs(nx) < 0.55) b = 150; }
    b += (Math.random() - 0.5) * 10; const k = (y * S + x) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = b; im.data[k + 3] = 255; } c.putImageData(im, 0, 0); }, false);
  const prata = new THREE.MeshPhysicalMaterial({ color: "#e2dcd4", metalness: 1, roughness: 0.33, clearcoat: 0.6, clearcoatRoughness: 0.15, alphaMap: alpha, alphaTest: 0.5, bumpMap: bump, bumpScale: 1.4, side: THREE.DoubleSide, envMapIntensity: 0.95 });
  const m = new THREE.Mesh(g, prata); m.castShadow = m.receiveShadow = true; return m;
};

(window as any).capa = async () => {
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true }); R.setPixelRatio(1); R.setSize(LW, LH, false);
  R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 0.9; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(R.domElement);
  const S = new THREE.Scene(), sky = await ceu(VAR === 1 ? "belfast_sunset_puresky" : "industrial_sunset_02_puresky"); S.background = sky; S.environment = sky; S.environmentIntensity = 0.8; S.backgroundIntensity = 0.85;
  S.backgroundRotation.y = VAR === 1 ? 2.2 : 0.4; S.environmentRotation.y = S.backgroundRotation.y + Math.PI;
  S.fog = new THREE.FogExp2(new THREE.Color("#b0663a"), 0.0042);
  const r = rnd(1177);
  const FUNDO = new THREE.Group(), REI = new THREE.Group(); S.add(FUNDO, REI);

  // ---------- fundo: planície de areia, montes, o exército de Saladino ----------
  const tAreia = tex(512, 512, (g) => { g.fillStyle = "#a07a52"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 12000; i++) { g.fillStyle = ["#8a6644", "#b48a60", "#7a5a3c", "#c09a6c"][i % 4]; g.fillRect(Math.random() * 512, Math.random() * 512, 2, 2); } });
  tAreia.wrapS = tAreia.wrapT = THREE.RepeatWrapping; tAreia.repeat.set(160, 160);
  const cg = new THREE.PlaneGeometry(3000, 3000, 220, 220); const cp = cg.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < cp.count; i++) { const x = cp.getX(i), y = cp.getY(i); cp.setZ(i, 1.6 * Math.sin(x * 0.012) * Math.cos(y * 0.017) + 0.7 * Math.sin(x * 0.05 + y * 0.03)); } cg.computeVertexNormals();
  const chao = new THREE.Mesh(cg, new THREE.MeshStandardMaterial({ map: tAreia, color: "#c89868", roughness: 0.98, metalness: 0 })); chao.rotation.x = -Math.PI / 2; chao.position.y = -1.9; chao.receiveShadow = true; FUNDO.add(chao);
  const monte = await nat("namaqualand_cliff_02"), monte2 = await nat("mountainside"), pedra = await nat("namaqualand_boulder_03");
  const poe = (o: THREE.Object3D, x: number, y: number, z: number, s: number, ry: number) => { const c = o.clone(); c.position.set(x, y, z); c.scale.setScalar(s); c.rotation.y = ry; c.traverse((m: any) => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; } }); FUNDO.add(c); return c; };
  poe(monte2, -520, -14, -900, 9, 0.4); poe(monte2, 380, -14, -1000, 10, 2.6); poe(monte, -160, -3, -560, 7, 1.2); poe(monte, 260, -3, -620, 8, -0.6);
  for (let i = 0; i < 10; i++) poe(pedra, -40 + r() * 80, -1.9, -14 - r() * 40, 0.6 + r() * 1.4, r() * 6);
  // o exército: milhares de cavaleiros (silhuetas instanciadas), lanças, turbantes brancos, estandartes amarelos
  const N = 9000; const mats = { esc: new THREE.MeshStandardMaterial({ color: "#2a1c14", roughness: 0.9 }), pano: new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.8 }), ferro: new THREE.MeshStandardMaterial({ color: "#c8c8d0", roughness: 0.25, metalness: 0.9 }) };
  const cavalo = new THREE.InstancedMesh(new THREE.BoxGeometry(0.62, 1.0, 2.1), mats.esc, N), pescoco = new THREE.InstancedMesh(new THREE.BoxGeometry(0.4, 1.0, 0.45), mats.esc, N);
  const pernas = new THREE.InstancedMesh(new THREE.BoxGeometry(0.5, 1.15, 1.7), mats.esc, N), cav = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.24, 0.55, 4, 8), mats.pano, N);
  const tur = new THREE.InstancedMesh(new THREE.SphereGeometry(0.17, 10, 8), mats.pano, N), lanca = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.025, 0.025, 3.6, 5), mats.ferro, N);
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), sc = new THREE.Vector3(1, 1, 1), pos = new THREE.Vector3(), col = new THREE.Color();
  const roupas = ["#e8e0cc", "#8a2a1a", "#2a4a2a", "#d8b040", "#3a3a5a", "#f0ece0", "#6a3a1a"];
  for (let i = 0; i < N; i++) {
    const fila = Math.pow(r(), 1.25), z = -48 - fila * 600, larg = 90 + fila * 700, x = (r() - 0.5) * larg, ry = (r() - 0.5) * 0.5 + 0.08;
    const y0 = -1.9 + 1.6 * Math.sin(x * 0.012) * Math.cos(-z * 0.017) + 0.7 * Math.sin(x * 0.05 - z * 0.03);
    const pp = (dx: number, dy: number, dz: number, m: THREE.InstancedMesh, rx = 0, rz = 0) => { pos.set(x + dx * Math.cos(ry) + dz * Math.sin(ry), y0 + dy, z - dx * Math.sin(ry) + dz * Math.cos(ry)); E.set(rx, ry, rz); Q.setFromEuler(E); M4.compose(pos, Q, sc); m.setMatrixAt(i, M4); };
    pp(0, 1.55, 0, cavalo); pp(0, 2.15, 1.05, pescoco, 0.5); pp(0, 0.6, 0, pernas); pp(0, 2.55, -0.1, cav); pp(0, 3.0, -0.08, tur); if (r() < 0.3) pp(0.35, 3.3, 0.2, lanca, -0.35 + r() * 0.5, (r() - 0.5) * 0.3); else { M4.makeScale(0, 0, 0); lanca.setMatrixAt(i, M4); }
    col.set(roupas[Math.floor(r() * roupas.length)]); cav.setColorAt(i, col); col.set(r() < 0.75 ? "#f2efe6" : "#c8a040"); tur.setColorAt(i, col);
    const tom = 0.6 + r() * 0.5; col.setRGB(0.22 * tom, 0.14 * tom, 0.09 * tom); cavalo.setColorAt(i, col); pescoco.setColorAt(i, col); pernas.setColorAt(i, col);
  }
  for (const m of [cavalo, pescoco, pernas, cav, tur, lanca]) { m.castShadow = true; m.receiveShadow = true; FUNDO.add(m); }
  const tBand = tex(128, 160, (g) => { g.fillStyle = "#f0c020"; g.fillRect(0, 0, 128, 160); g.fillStyle = "#c08a10"; g.fillRect(0, 0, 128, 10); g.fillRect(0, 150, 128, 10); g.fillStyle = "#8a1a10"; g.beginPath(); g.arc(64, 80, 26, 0, 7); g.fill(); g.fillStyle = "#f0c020"; g.beginPath(); g.arc(72, 76, 22, 0, 7); g.fill(); });
  const band = new THREE.MeshStandardMaterial({ map: tBand, roughness: 0.75, side: THREE.DoubleSide }), haste = new THREE.MeshStandardMaterial({ color: "#3a2616", roughness: 0.8 });
  for (let i = 0; i < 110; i++) { const fila = Math.pow(r(), 0.8), z = -50 - fila * 600, x = (r() - 0.5) * (120 + fila * 650); const gr = new THREE.Group(); gr.position.set(x, -1.9 + 1.2, z);
    const h = 6.5 + r() * 2; const hs = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, h, 6), haste); hs.position.y = h / 2; gr.add(hs);
    const pg = new THREE.PlaneGeometry(1.8, 2.4, 10, 1); const pa = pg.attributes.position as THREE.BufferAttribute; for (let k = 0; k < pa.count; k++) pa.setZ(k, 0.22 * Math.sin(pa.getX(k) * 3 + r() * 6) * (pa.getX(k) + 0.9));
    pg.computeVertexNormals(); const pn = new THREE.Mesh(pg, band); pn.position.set(0.95, h - 1.4, 0); gr.add(pn); gr.rotation.y = (r() - 0.5) * 0.8; gr.traverse((m: any) => { if (m.isMesh) m.castShadow = true; }); FUNDO.add(gr); }
  // poeira levantada pelo exército e partículas no ar
  for (let i = 0; i < 260; i++) { const sp = new THREE.Sprite(sprite(T_PO, false, 0.38)); const fila = r(); sp.position.set((r() - 0.5) * (200 + fila * 800), -1 + r() * 9, -60 - fila * 600); sp.scale.setScalar(18 + r() * 40 + fila * 40); FUNDO.add(sp); }
  for (let i = 0; i < 420; i++) { const sp = new THREE.Sprite(sprite(T_GRAO, true, 0.8)); sp.position.set(-6 + r() * 12, -2 + r() * 5, -1.5 - r() * 14); sp.scale.setScalar(0.012 + r() * 0.05); FUNDO.add(sp); }
  const solDisco = new THREE.Sprite(sprite(radial([[0, "rgba(255,250,230,1)"], [0.12, "rgba(255,220,160,0.95)"], [0.45, "rgba(255,130,60,0.3)"], [1, "rgba(255,60,20,0)"]], 256), true, 0.85));
  (solDisco.material as THREE.SpriteMaterial).fog = false; solDisco.position.set(-120, 22, -900); solDisco.scale.setScalar(260); FUNDO.add(solDisco);

  // ---------- o rei ----------
  REI.add(mascara());
  const breu = new THREE.Mesh(new THREE.SphereGeometry(R0 * 0.9, 48, 32), new THREE.MeshBasicMaterial({ color: "#050304" })); breu.scale.set(SX, SY, SZ * 0.95); REI.add(breu);
  // olhos lá dentro: escuros, úmidos, com um brilho de luz
  for (const s of [-1, 1]) { const n = new THREE.Vector3(s * OLHO_X, OLHO_Y, 0); n.z = Math.sqrt(1 - n.x * n.x - n.y * n.y); const rr = R0 * 0.82; const o = new THREE.Mesh(new THREE.SphereGeometry(0.0125, 24, 16), new THREE.MeshPhysicalMaterial({ color: "#3a302a", roughness: 0.05, clearcoat: 1, metalness: 0 }));
    o.position.set(n.x * rr * SX, n.y * rr * SY, n.z * rr * SZ - 0.004); REI.add(o);
    const ir = new THREE.Mesh(new THREE.CircleGeometry(0.0062, 24), new THREE.MeshPhysicalMaterial({ color: "#2a3a46", roughness: 0.1, clearcoat: 1 })); ir.position.copy(o.position).add(new THREE.Vector3((VAR === 2 ? -1 : 1) * 0.0034, 0.0012, 0.0118)); REI.add(ir);
    const pu = new THREE.Mesh(new THREE.CircleGeometry(0.0028, 16), new THREE.MeshBasicMaterial({ color: "#000" })); pu.position.copy(ir.position).add(new THREE.Vector3(0, 0, 0.0004)); REI.add(pu);
    const br = new THREE.Mesh(new THREE.CircleGeometry(0.0011, 12), new THREE.MeshBasicMaterial({ color: "#ffe8c8" })); br.position.copy(ir.position).add(new THREE.Vector3(0.0022, 0.0022, 0.0008)); REI.add(br); }
  // rebites de ouro na borda da máscara
  const ouro = new THREE.MeshPhysicalMaterial({ color: "#e8b84a", metalness: 1, roughness: 0.22, clearcoat: 0.5, envMapIntensity: 1.3 });
  { const v = new THREE.Vector3(); for (let k = 0; k <= 22; k++) { const u = k / 22; for (const [phi, th] of [[PH0 + 0.05, TH0 + 0.12 + u * (THL - 0.3)], [PH0 + PHL - 0.05, TH0 + 0.12 + u * (THL - 0.3)]] as [number, number][]) {
      if (k % 3) continue; v.set(-Math.cos(phi) * Math.sin(th), Math.cos(th), Math.sin(phi) * Math.sin(th)); const rr = R0 * 1.005; const b = new THREE.Mesh(new THREE.SphereGeometry(0.0032, 12, 8), ouro); b.position.set(v.x * rr * SX, v.y * rr * SY, v.z * rr * SZ); REI.add(b); } } }
  // capuz de cota de malha em volta do rosto e descendo até os ombros
  const tMalha = tex(256, 256, (g) => { g.fillStyle = "#1a1a1c"; g.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 8) for (let x = 0; x < 256; x += 8) { const ox = (y / 8) % 2 ? 4 : 0; g.strokeStyle = "#9a9aa2"; g.lineWidth = 2.2; g.beginPath(); g.ellipse(x + ox, y, 3.4, 4.2, 0, 0, 7); g.stroke(); } });
  tMalha.wrapS = tMalha.wrapT = THREE.RepeatWrapping; tMalha.repeat.set(12, 9);
  const tMalhaB = tMalha.clone(); tMalhaB.colorSpace = THREE.NoColorSpace; tMalhaB.needsUpdate = true;
  const malha = new THREE.MeshStandardMaterial({ map: tMalha, bumpMap: tMalhaB, bumpScale: 2, color: "#8a8a90", metalness: 0.9, roughness: 0.5, side: THREE.DoubleSide });
  const capuz = new THREE.Mesh(new THREE.SphereGeometry(R0 * 1.2, 64, 48, Math.PI / 2 + 1.12, 2 * Math.PI - 2.24, 0, 2.75), malha); capuz.scale.set(SX * 1.05, SY * 1.02, SZ * 1.08); capuz.position.set(0, 0.004, -0.012); REI.add(capuz);
  const pesc = new THREE.Mesh(new THREE.CylinderGeometry(R0 * 0.82, R0 * 1.25, 0.14, 48, 1, true), malha); pesc.position.set(0, -0.15, -0.025); REI.add(pesc);
  const tSobre = tex(512, 512, (g) => { g.fillStyle = "#ece6d8"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(120,100,80,${Math.random() * 0.06})`; g.fillRect(Math.random() * 512, Math.random() * 512, 2, 12); }
    g.fillStyle = "#d4a020"; const cx = 256, cy = 230, a = 40, b = 120; g.fillRect(cx - a / 2, cy - b, a, b * 2); g.fillRect(cx - b, cy - a / 2, b * 2, a);
    for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { g.fillRect(cx + dx * 72 - 8, cy + dy * 72 - 26, 16, 52); g.fillRect(cx + dx * 72 - 26, cy + dy * 72 - 8, 52, 16); } });
  // tronco: elipsoide de ombros com a sobreveste (frente) e o manto vermelho por cima dos ombros
  const tronco = new THREE.Mesh(new THREE.SphereGeometry(0.26, 96, 48, 0, Math.PI * 2, 0, Math.PI * 0.62), new THREE.MeshStandardMaterial({ map: tSobre, roughness: 0.85 }));
  tSobre.wrapS = THREE.RepeatWrapping; tSobre.offset.x = 0.25; tronco.scale.set(1.05, 0.9, 0.62); tronco.position.set(0, -0.42, -0.03); REI.add(tronco);
  const mantoG = new THREE.SphereGeometry(0.272, 96, 48, Math.PI * 0.12 + Math.PI / 2, Math.PI * 1.76, 0, Math.PI * 0.6);
  const manto = new THREE.Mesh(mantoG, new THREE.MeshPhysicalMaterial({ color: "#5a0a10", roughness: 0.7, side: THREE.DoubleSide }));
  manto.scale.set(1.08, 0.93, 0.66); manto.position.set(0, -0.42, -0.03); REI.add(manto);
  
  // coroa de ouro com flores-de-lis e pedras
  const coroa = new THREE.Group(); coroa.position.set(0, R0 * SY * 0.6, -0.012); coroa.rotation.z = 0.06; REI.add(coroa);
  const aro = new THREE.Mesh(new THREE.CylinderGeometry(R0 * 1.0, R0 * 1.03, 0.026, 64, 1, true), ouro); aro.scale.set(SX * 1.12, 1, SZ * 1.15); (aro.material as THREE.Material).side = THREE.DoubleSide; coroa.add(aro);
  const gema = (c: string) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.05, transmission: 0.2, clearcoat: 1, emissive: c, emissiveIntensity: 0.25 });
  for (let k = 0; k < 10; k++) { const a = (k / 10) * Math.PI * 2, rx = R0 * SX * 1.14, rz = R0 * SZ * 1.17; const gr = new THREE.Group(); gr.position.set(Math.sin(a) * rx, 0, Math.cos(a) * rz); gr.rotation.y = a; coroa.add(gr);
    const lis = new THREE.Shape(); lis.moveTo(-0.012, 0); lis.lineTo(-0.012, 0.012); lis.quadraticCurveTo(-0.03, 0.02, -0.02, 0.038); lis.quadraticCurveTo(-0.01, 0.03, -0.004, 0.026); lis.quadraticCurveTo(-0.006, 0.045, 0, 0.058);
    lis.quadraticCurveTo(0.006, 0.045, 0.004, 0.026); lis.quadraticCurveTo(0.01, 0.03, 0.02, 0.038); lis.quadraticCurveTo(0.03, 0.02, 0.012, 0.012); lis.lineTo(0.012, 0); lis.closePath();
    const lm = new THREE.Mesh(new THREE.ExtrudeGeometry(lis, { depth: 0.004, bevelEnabled: true, bevelSize: 0.0015, bevelThickness: 0.0015, bevelSegments: 3 }), ouro); lm.position.set(0, 0.012, -0.002); if (k % 2) lm.scale.setScalar(0.7); gr.add(lm);
    const gm = new THREE.Mesh(new THREE.SphereGeometry(0.0065, 16, 12), gema(["#c0101a", "#1a40c0", "#10a040"][k % 3])); gm.position.set(0, 0, 0.006); gm.scale.z = 0.6; gr.add(gm); }
  // pose: rosto virado um pouco para a esquerda (para o texto), cabeça levemente erguida
  REI.position.set(VAR === 2 ? -0.13 : 0.13, -0.012, -0.54); REI.rotation.set(-0.08, VAR === 2 ? 0.3 : -0.3, VAR === 2 ? -0.03 : 0.03);
  REI.traverse((m: any) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });

  // ---------- luz ----------
  const sol = new THREE.DirectionalLight("#ffb070", 2.4); sol.position.set(-160, 40, -700); sol.target.position.set(0, 0, -40); sol.castShadow = true; sol.shadow.mapSize.set(4096, 4096);
  Object.assign(sol.shadow.camera, { left: -120, right: 120, top: 60, bottom: -60, near: 10, far: 1600 }); S.add(sol, sol.target);
  S.add(new THREE.HemisphereLight("#d89a70", "#3a2418", 0.25));
  const LR = new THREE.Group(); S.add(LR);
  const borda = new THREE.SpotLight("#ff8a40", 40, 4, 0.6, 0.6, 1.5); borda.position.set(REI.position.x + (VAR === 2 ? -0.7 : 0.7), 0.3, -1.4); borda.target = REI; LR.add(borda);
  const borda2 = new THREE.SpotLight("#ffc890", 8, 4, 0.6, 0.6, 1.5); borda2.position.set(REI.position.x + (VAR === 2 ? 0.6 : -0.6), 0.45, -1.3); borda2.target = REI; LR.add(borda2);
  const chave = new THREE.SpotLight("#ffd0a0", 3, 4, 0.5, 0.8, 1.5); chave.position.set(REI.position.x + (VAR === 2 ? 0.5 : -0.5), 0.35, 0.2); chave.target = REI; LR.add(chave);
  const baixo = new THREE.PointLight("#ff8040", 0.6, 2, 2); baixo.position.set(REI.position.x, -0.4, -0.3); LR.add(baixo);
  for (const l of LR.children as THREE.SpotLight[]) { l.castShadow = false; }

  // ---------- câmera e as duas camadas ----------
  const cam = new THREE.PerspectiveCamera(30, LW / LH, 0.02, 4000); cam.position.set(0, -0.01, 0); cam.lookAt(0, 0.0, -1);
  // 1) fundo com bloom
  REI.visible = false; LR.visible = false;
  const comp = new EffectComposer(R); comp.setSize(LW, LH); comp.addPass(new RenderPass(S, cam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(LW, LH), 0.5, 0.6, 0.85)); comp.addPass(new OutputPass());
  comp.render(); const fundo = document.createElement("canvas"); fundo.width = LW; fundo.height = LH; fundo.getContext("2d")!.drawImage(R.domElement, 0, 0);
  // 2) o rei sozinho, fundo transparente (o céu continua refletindo na prata)
  { const c = document.createElement("canvas"); c.width = 1024; c.height = 512; const k = c.getContext("2d")!; const gr = k.createLinearGradient(0, 0, 0, 512);
    gr.addColorStop(0, "#2a2c34"); gr.addColorStop(0.3, "#8a8c94"); gr.addColorStop(0.46, "#e0dcd6"); gr.addColorStop(0.56, "#d0905c"); gr.addColorStop(0.72, "#5a4a44"); gr.addColorStop(1, "#1a1618"); k.fillStyle = gr; k.fillRect(0, 0, 1024, 512);
    const sp = (x: number, y: number, r: number, c: string) => { const q = k.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, c); q.addColorStop(1, "rgba(0,0,0,0)"); k.fillStyle = q; k.fillRect(0, 0, 1024, 512); };
    sp(VAR === 2 ? 640 : 380, 220, 130, "rgba(255,248,236,1)"); sp(VAR === 2 ? 380 : 640, 240, 100, "rgba(255,140,70,0.8)"); sp(512, 240, 70, "rgba(255,200,150,0.6)");
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.mapping = THREE.EquirectangularReflectionMapping; S.environment = t; S.environmentIntensity = 1.0; S.environmentRotation.set(0, 0, 0); }
  REI.visible = true; LR.visible = true; FUNDO.visible = false; S.background = null; S.fog = null; R.setClearColor(0x000000, 0); R.clear(); R.render(S, cam);
  const rei = document.createElement("canvas"); rei.width = LW; rei.height = LH; rei.getContext("2d")!.drawImage(R.domElement, 0, 0);
  // composição: fundo desfocado, brilho atrás da cabeça, o rei nítido, acabamento
  const out = document.createElement("canvas"); out.width = LW; out.height = LH; const g = out.getContext("2d")!;
  g.filter = "blur(12px) contrast(1.08) saturate(1.2)"; g.drawImage(fundo, -20, -20, LW + 40, LH + 40); g.filter = "none";
  { const ce = g.createLinearGradient(0, 0, 0, LH * 0.6); ce.addColorStop(0, "rgba(90,10,12,0.8)"); ce.addColorStop(0.6, "rgba(200,60,20,0.3)"); ce.addColorStop(1, "rgba(255,140,60,0)"); g.globalCompositeOperation = "multiply"; g.fillStyle = ce; g.fillRect(0, 0, LW, LH * 0.6); }
  const hx = LW * (0.5 + (VAR === 2 ? -0.2 : 0.2)), hy = LH * 0.45;
  g.globalCompositeOperation = "screen"; const halo = g.createRadialGradient(hx, hy, 0, hx, hy, LW * 0.3); halo.addColorStop(0, "rgba(255,170,90,0.55)"); halo.addColorStop(0.5, "rgba(255,110,40,0.2)"); halo.addColorStop(1, "rgba(255,60,20,0)"); g.fillStyle = halo; g.fillRect(0, 0, LW, LH);
  g.globalCompositeOperation = "source-over"; g.filter = "contrast(1.1) saturate(1.1)"; g.drawImage(rei, 0, 0); g.filter = "none";
  const vg = g.createRadialGradient(hx, LH * 0.5, LH * 0.3, LW / 2, LH * 0.5, LW * 0.65); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(8,2,0,0.75)"); g.fillStyle = vg; g.fillRect(0, 0, LW, LH);
  const im = g.getImageData(0, 0, LW, LH), d = im.data; for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 10; d[i] += n; d[i + 1] += n; d[i + 2] += n; } g.putImageData(im, 0, 0);
  (window as any).RESULT = out.toDataURL("image/jpeg", 0.95); return true;
};
