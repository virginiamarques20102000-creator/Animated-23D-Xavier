import * as THREE from "./lib/three.module.js";
const D = window.DADOS, BAR = D.bar, BEAT = BAR / 4;
const W = 1080, H = 1920;
const raiz = document.getElementById("raiz");
raiz.dataset.duration = String(D.dur);
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
raiz.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, W / H, 0.05, 200);

// ---------- utilidades
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = (k) => k * k * (3 - 2 * k);
const easeOut = (k) => 1 - Math.pow(1 - k, 3);
const grad = (() => { const d = new Uint8Array([90, 175, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const toon = (c, o = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: grad, ...o });
const linhaMat = (w) => new THREE.ShaderMaterial({
  uniforms: { w: { value: w } }, side: THREE.BackSide,
  vertexShader: "uniform float w; void main(){ vec3 p=position+normal*w; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.0);}",
  fragmentShader: "void main(){ gl_FragColor=vec4(0.06,0.04,0.05,1.0);}",
});
function malha(geo, mat, contorno = 0.012, sombra = true) {
  const m = new THREE.Mesh(geo, mat); m.castShadow = sombra; m.receiveShadow = true;
  if (contorno > 0) { const o = new THREE.Mesh(geo, linhaMat(contorno)); m.add(o); m.userData.linha = o; }
  return m;
}
function canvasTex(w, h, desenhar, rep) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); desenhar(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
}
function rnd(s) { return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }

// ---------- céu (gradiente pêssego)
scene.background = canvasTex(4, 512, (g, w, h) => {
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#ffb98a"); gr.addColorStop(0.55, "#ffd3a6"); gr.addColorStop(1, "#ffe6c4");
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
});
scene.fog = new THREE.Fog(0xffd7ad, 18, 45);

// ---------- luzes
scene.add(new THREE.HemisphereLight(0xfff1dc, 0xd98d5a, 1.25));
const sol = new THREE.DirectionalLight(0xfff0d8, 2.3); sol.position.set(-3, 7, 4); sol.castShadow = true;
sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 20 }); sol.shadow.bias = -0.0008;
scene.add(sol);
const contra = new THREE.DirectionalLight(0xffc8ff, 0.9); contra.position.set(3, 3, -4); scene.add(contra);

// ---------- chão: tábuas laranja + anéis coloridos (como na foto)
const chaoTex = canvasTex(2048, 2048, (g, w, h) => {
  g.fillStyle = "#f2a252"; g.fillRect(0, 0, w, h);
  const r = rnd(11);
  for (let y = 0; y < h; y += 64) {
    let x = -r() * 300;
    while (x < w) { const L = 260 + r() * 380; g.fillStyle = `hsl(${26 + r() * 6},${78 + r() * 8}%,${58 + r() * 8}%)`; g.fillRect(x + 3, y + 3, L - 6, 58);
      g.fillStyle = "rgba(160,70,20,.35)"; g.fillRect(x, y, 3, 64); x += L; }
    g.fillStyle = "rgba(150,65,20,.45)"; g.fillRect(0, y, w, 4);
  }
  // anéis
  const cx = w / 2, cy = h / 2, cores = ["#7d4fd6", "#ffcc35", "#ff8a2a", "#fff0d6", "#ff5a3c", "#ffe3bd"];
  const raios = [235, 205, 175, 148, 120, 92];
  raios.forEach((rr, i) => { g.beginPath(); g.arc(cx, cy, rr, 0, Math.PI * 2); g.fillStyle = cores[i]; g.fill(); g.lineWidth = 8; g.strokeStyle = "rgba(90,30,10,.55)"; g.stroke(); });
  g.beginPath(); g.arc(cx, cy, 66, 0, Math.PI * 2); g.fillStyle = "#9b6cf0"; g.fill(); g.stroke();
});
const chao = new THREE.Mesh(new THREE.CircleGeometry(16, 96), toon(0xffffff, { map: chaoTex }));
chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; scene.add(chao);
chaoTex.repeat.set(1, 1);
// o mesmo chão de tábuas sem anéis lá fora (maior) para não ver a borda
const chaoFora = new THREE.Mesh(new THREE.CircleGeometry(80, 64), toon(0xf0a050));
chaoFora.rotation.x = -Math.PI / 2; chaoFora.position.y = -0.01; scene.add(chaoFora);

// ---------- muro com ondas azuis (seigaiha)
const ondaTex = canvasTex(512, 256, (g, w, h) => {
  g.fillStyle = "#2f86d6"; g.fillRect(0, 0, w, h);
  const R = 64;
  for (let row = -1; row < h / (R / 2) + 2; row++) for (let col = -1; col < w / R + 2; col++) {
    const x = col * R + (row % 2 ? R / 2 : 0), y = row * (R / 2);
    for (let k = 5; k >= 1; k--) { g.beginPath(); g.arc(x, y + R / 2, (k / 5) * R * 0.62, Math.PI, 0); g.fillStyle = k % 2 ? "#2f86d6" : "#8fd0ff"; g.fill(); }
  }
}, [14, 1]);
const muroR = 7.2, muroH = 2.2;
const muro = new THREE.Mesh(new THREE.CylinderGeometry(muroR, muroR, muroH, 128, 1, true), toon(0xffffff, { map: ondaTex, side: THREE.BackSide }));
muro.position.y = muroH / 2 + 0.55; scene.add(muro);
const rodape = new THREE.Mesh(new THREE.CylinderGeometry(muroR, muroR, 0.55, 128, 1, true), toon(0xffffff, { side: THREE.BackSide, map: canvasTex(256, 64, (g, w, h) => {
  g.fillStyle = "#2a6fb8"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 16) { g.fillStyle = "#1d5596"; g.fillRect(x, 0, 5, h); }
}, [60, 1]) }));
rodape.position.y = 0.275; scene.add(rodape);
const beira = new THREE.Mesh(new THREE.TorusGeometry(muroR - 0.05, 0.12, 10, 128), toon(0xfff0d2));
beira.rotation.x = Math.PI / 2; beira.position.y = muroH + 0.55; scene.add(beira);
const beira2 = new THREE.Mesh(new THREE.TorusGeometry(muroR - 0.05, 0.06, 8, 128), toon(0xff7a3a));
beira2.rotation.x = Math.PI / 2; beira2.position.y = 0.56; scene.add(beira2);

// ---------- nuvens e bandeirinhas do Brasil
const nuvMat = toon(0xfff4e6);
const r1 = rnd(5);
for (let i = 0; i < 12; i++) {
  const g = new THREE.Group(); const a = (i / 12) * Math.PI * 2 + r1(), d = 16 + r1() * 10;
  g.position.set(Math.cos(a) * d, 5 + r1() * 6, Math.sin(a) * d);
  for (let k = 0; k < 5; k++) { const s = malha(new THREE.SphereGeometry(1, 16, 12), nuvMat, 0.04, false); s.scale.setScalar(1 + r1() * 1.2); s.position.set((k - 2) * 1.3, r1() * 0.8, r1() * 0.6); g.add(s); }
  g.lookAt(0, g.position.y, 0); scene.add(g);
}
const bandeiras = new THREE.Group(); scene.add(bandeiras);
const corBand = [0x23a84a, 0xffd21f, 0x1f5fd1, 0xffffff];
const triGeo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-0.17, 0, 0), new THREE.Vector3(0.17, 0, 0), new THREE.Vector3(0, -0.36, 0)]); triGeo.computeVertexNormals();
for (let f = 0; f < 4; f++) {
  const a0 = f * Math.PI / 4 + 0.3, p0 = new THREE.Vector3(Math.cos(a0) * muroR, muroH + 0.6, Math.sin(a0) * muroR), p1 = p0.clone().multiplyScalar(-1).setY(muroH + 0.6);
  const n = 34;
  for (let i = 1; i < n; i++) {
    const k = i / n, p = p0.clone().lerp(p1, k); p.y += 1.0 - 0.9 * Math.sin(Math.PI * k);
    const b = new THREE.Mesh(triGeo, toon(corBand[(i + f) % 4], { side: THREE.DoubleSide })); b.position.copy(p);
    b.lookAt(p.x + (p1.z - p0.z), p.y, p.z - (p1.x - p0.x)); b.userData.fase = i * 0.7 + f; bandeiras.add(b);
  }
}

// ---------- roteador num banquinho, com luz que pisca
const roteador = new THREE.Group(); roteador.position.set(1.25, 0, 0.35); roteador.rotation.y = -0.6; scene.add(roteador);
const banco = malha(new THREE.CylinderGeometry(0.28, 0.24, 0.55, 20), toon(0xe0573a), 0.015); banco.position.y = 0.275; roteador.add(banco);
const caixa = malha(new THREE.BoxGeometry(0.42, 0.09, 0.28, 2, 1, 2), toon(0x2b2f3a), 0.012); caixa.position.y = 0.6; roteador.add(caixa);
const antenas = [];
for (const s of [-1, 1]) { const an = malha(new THREE.CapsuleGeometry(0.018, 0.26, 4, 8), toon(0x2b2f3a), 0.008); an.position.set(s * 0.16, 0.76, -0.1); an.rotation.z = s * -0.25; roteador.add(an); antenas.push(an); }
const luzes = [];
for (let i = 0; i < 4; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff2020 })); l.position.set(-0.12 + i * 0.08, 0.61, 0.142); roteador.add(l); luzes.push(l); }
const luzBrilho = new THREE.PointLight(0xff2a2a, 0.0, 1.2); luzBrilho.position.set(0, 0.65, 0.3); roteador.add(luzBrilho);

// ---------- placas de Wi-Fi flutuando
function iconeWifi() {
  const g = new THREE.Group(); const m = toon(0xff3b3b); g.userData.mat = m;
  for (let i = 1; i <= 3; i++) { const t = malha(new THREE.TorusGeometry(i * 0.22, 0.055, 8, 28, Math.PI / 2), m, 0.025, false); t.rotation.z = Math.PI / 4; g.add(t); }
  const p = malha(new THREE.SphereGeometry(0.08, 14, 10), m, 0.025, false); g.add(p);
  const x = new THREE.Group(); const xm = toon(0xffffff);
  for (const s of [-1, 1]) { const b = malha(new THREE.BoxGeometry(0.75, 0.13, 0.1), xm, 0.03, false); b.rotation.z = s * Math.PI / 4; x.add(b); }
  x.position.set(0, 0.35, 0.12); g.add(x); g.userData.x = x;
  return g;
}
const wifis = [[-2.3, 2.9, -2.6, 1.0], [2.5, 3.4, -2.2, 0.85], [0.1, 3.9, -3.6, 1.2], [-3.6, 2.2, -0.6, 0.7], [3.5, 2.4, 0.4, 0.7]].map(([x, y, z, s], i) => {
  const w = iconeWifi(); w.position.set(x, y, z); w.scale.setScalar(s); w.userData.base = new THREE.Vector3(x, y, z); w.userData.i = i; scene.add(w); return w;
});

// ---------- PERSONAGEM
const PELE = 0x6e3f25, MOLETOM = 0x26314a, CALCA = 0x1b1c22;
const pele = toon(PELE), moletom = toon(MOLETOM), calca = toon(CALCA), preto = toon(0x141012), branco = toon(0xf4f4f4);
const boneco = new THREE.Group(); scene.add(boneco);
const quadril = new THREE.Group(); quadril.position.y = 0.42; boneco.add(quadril);
// pernas
const pernas = [];
for (const s of [-1, 1]) {
  const p = new THREE.Group(); p.position.set(s * 0.12, 0, 0); quadril.add(p);
  const coxa = malha(new THREE.CapsuleGeometry(0.095, 0.2, 6, 12), calca); coxa.position.y = -0.17; p.add(coxa);
  const tenis = malha(new THREE.SphereGeometry(0.11, 16, 12), toon(0x2a2a30)); tenis.scale.set(0.95, 0.6, 1.45); tenis.position.set(0, -0.37, 0.05); p.add(tenis);
  const sola = malha(new THREE.CylinderGeometry(0.1, 0.1, 0.03, 16), branco, 0.006); sola.scale.set(1, 1, 1.55); sola.position.set(0, -0.41, 0.05); p.add(sola);
  pernas.push(p);
}
// tronco (moletom)
const tronco = new THREE.Group(); quadril.add(tronco);
const barriga = malha(new THREE.CapsuleGeometry(0.25, 0.22, 8, 20), moletom, 0.014); barriga.scale.set(1.12, 1, 0.85); barriga.position.y = 0.24; tronco.add(barriga);
const barra = malha(new THREE.CylinderGeometry(0.27, 0.27, 0.06, 24), toon(0x1e2740), 0.01); barra.scale.set(1.12, 1, 0.85); barra.position.y = 0.02; tronco.add(barra);
const capuz = malha(new THREE.TorusGeometry(0.2, 0.075, 10, 24), moletom, 0.012); capuz.rotation.x = Math.PI / 2 - 0.25; capuz.position.set(0, 0.55, -0.04); tronco.add(capuz);
for (const s of [-1, 1]) { const c = malha(new THREE.CylinderGeometry(0.009, 0.009, 0.2, 6), branco, 0.004); c.position.set(s * 0.06, 0.4, 0.215); c.rotation.x = -0.15; tronco.add(c);
  const ponta = malha(new THREE.CylinderGeometry(0.013, 0.013, 0.04, 8), toon(0xdddddd), 0.004); ponta.position.set(s * 0.06, 0.29, 0.23); tronco.add(ponta); }
const bolso = malha(new THREE.BoxGeometry(0.34, 0.12, 0.04), toon(0x212b42), 0.006); bolso.position.set(0, 0.16, 0.2); bolso.rotation.x = -0.12; tronco.add(bolso);
const logo = new THREE.Mesh(new THREE.CircleGeometry(0.035, 16), toon(0xffd21f)); logo.position.set(0.14, 0.4, 0.222); logo.rotation.y = 0.25; tronco.add(logo);
// cabeça
const pescoco = new THREE.Group(); pescoco.position.y = 0.6; tronco.add(pescoco);
const cabeca = new THREE.Group(); cabeca.position.y = 0.42; pescoco.add(cabeca);
const R = 0.52;
const cranio = malha(new THREE.SphereGeometry(R, 48, 36), pele, 0.016); cranio.scale.set(1, 0.97, 0.94); cabeca.add(cranio);
for (const s of [-1, 1]) { const o = malha(new THREE.SphereGeometry(0.09, 16, 12), pele, 0.012); o.scale.set(0.5, 1, 0.8); o.position.set(s * R * 0.98, -0.02, -0.02); cabeca.add(o); }
// cabelo curto (topo)
const cabelo = malha(new THREE.SphereGeometry(R * 1.03, 48, 24, 0, Math.PI * 2, 0, 1.05), preto, 0.014); cabelo.scale.set(1, 0.97, 0.95); cabelo.rotation.x = -0.32; cabeca.add(cabelo);
// óculos escuros empurrados pra cima da cabeça
const oculos = new THREE.Group(); oculos.position.set(0, R * 0.78, R * 0.38); oculos.rotation.x = -0.75; cabeca.add(oculos);
for (const s of [-1, 1]) {
  const lente = malha(new THREE.BoxGeometry(0.27, 0.13, 0.04), toon(0x1a1a1f), 0.012); lente.position.x = s * 0.17; oculos.add(lente);
  const haste = malha(new THREE.BoxGeometry(0.025, 0.025, 0.5), toon(0x1a1a1f), 0.008); haste.position.set(s * 0.3, 0.02, -0.25); oculos.add(haste);
  const brilho = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.1), new THREE.MeshBasicMaterial({ color: 0x8a8aa0 })); brilho.position.set(s * 0.17 - 0.06, 0, 0.021); brilho.rotation.z = 0.5; oculos.add(brilho);
}
// rosto desenhado numa casca de esfera (olhos, sobrancelhas, boca)
const PH0 = Math.PI / 2 - 1.15, PHL = 2.3, TH0 = Math.PI / 2 - 1.0, THL = 2.0;
const rostoCanvas = document.createElement("canvas"); rostoCanvas.width = rostoCanvas.height = 1024;
const rg = rostoCanvas.getContext("2d");
const rostoTex = new THREE.CanvasTexture(rostoCanvas); rostoTex.colorSpace = THREE.SRGBColorSpace; rostoTex.anisotropy = 8;
const rosto = new THREE.Mesh(new THREE.SphereGeometry(R * 1.004, 64, 48, PH0, PHL, TH0, THL), new THREE.MeshToonMaterial({ map: rostoTex, transparent: true, gradientMap: grad, alphaTest: 0.02 }));
rosto.scale.copy(cranio.scale); cabeca.add(rosto);
function noRosto(x, y, r = R * 1.0) { // pixel do rosto -> ponto 3D local
  const ph = PH0 + (x / 1024) * PHL, th = TH0 + (y / 1024) * THL;
  return new THREE.Vector3(-r * Math.cos(ph) * Math.sin(th) * cranio.scale.x, r * Math.cos(th) * cranio.scale.y, r * Math.sin(ph) * Math.sin(th) * cranio.scale.z);
}
// nariz 3D
const nariz = malha(new THREE.SphereGeometry(0.075, 20, 14), toon(0x7a4529), 0.012); nariz.scale.set(1.25, 0.85, 0.9); nariz.position.copy(noRosto(512, 625, R * 0.99)); cabeca.add(nariz);
// meleca: tubo verde que escorre + gota
const melecaMat = new THREE.MeshToonMaterial({ color: 0x9be03a, gradientMap: grad, emissive: 0x2a5a00, transparent: true, opacity: 0.93 });
const meleca = new THREE.Mesh(new THREE.BufferGeometry(), melecaMat); cabeca.add(meleca);
const melecaLinha = new THREE.Mesh(new THREE.BufferGeometry(), linhaMat(0.006)); cabeca.add(melecaLinha);
const gota = malha(new THREE.SphereGeometry(0.04, 16, 12), melecaMat, 0.008, false); cabeca.add(gota);
const brilhoGota = new THREE.Mesh(new THREE.SphereGeometry(0.011, 8, 6), new THREE.MeshBasicMaterial({ color: 0xf4ffd8 })); gota.add(brilhoGota); brilhoGota.position.set(-0.014, 0.014, 0.03);
const narina = noRosto(560, 680, R * 1.09);

// braços
function braco(s) {
  const ombro = new THREE.Group(); ombro.position.set(s * 0.33, 0.43, 0); tronco.add(ombro);
  const sup = malha(new THREE.CapsuleGeometry(0.075, 0.16, 6, 12), moletom); sup.position.y = -0.12; ombro.add(sup);
  const cot = new THREE.Group(); cot.position.y = -0.25; ombro.add(cot);
  const ant = malha(new THREE.CapsuleGeometry(0.068, 0.14, 6, 12), moletom); ant.position.y = -0.1; cot.add(ant);
  const punho = malha(new THREE.CylinderGeometry(0.07, 0.065, 0.05, 14), toon(0x1e2740), 0.008); punho.position.y = -0.2; cot.add(punho);
  const mao = new THREE.Group(); mao.position.y = -0.26; cot.add(mao);
  const palma = malha(new THREE.SphereGeometry(0.075, 16, 12), pele, 0.01); palma.scale.set(1, 1.05, 0.62); mao.add(palma);
  const dedos = [];
  for (let i = 0; i < 4; i++) { const d = new THREE.Group(); d.position.set((i - 1.5) * 0.034 * s, -0.06, 0.0); mao.add(d);
    const f = malha(new THREE.CapsuleGeometry(0.019, 0.055, 4, 8), pele, 0.007); f.position.y = -0.035; d.add(f); dedos.push(d); }
  const ded = new THREE.Group(); ded.position.set(-s * 0.06, -0.01, 0.02); mao.add(ded);
  const pol = malha(new THREE.CapsuleGeometry(0.02, 0.045, 4, 8), pele, 0.007); pol.position.y = -0.03; ded.add(pol); ded.rotation.z = s * 0.9;
  return { ombro, cot, mao, dedos, ded };
}
const bD = braco(-1), bE = braco(1); // bD = braço direito do boneco (lado esquerdo da tela)
// celular na mão esquerda do boneco
const celular = new THREE.Group(); bE.mao.add(celular); celular.position.set(0, -0.07, 0.06); celular.rotation.set(0.2, 0, 0);
const celCorpo = malha(new THREE.BoxGeometry(0.12, 0.22, 0.02), toon(0x16161a), 0.008); celular.add(celCorpo);
const telaCanvas = document.createElement("canvas"); telaCanvas.width = 128; telaCanvas.height = 232; const tg = telaCanvas.getContext("2d");
const telaTex = new THREE.CanvasTexture(telaCanvas); telaTex.colorSpace = THREE.SRGBColorSpace;
const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.105, 0.2), new THREE.MeshBasicMaterial({ map: telaTex })); tela.position.z = 0.011; celular.add(tela);
// o celular olha para a câmera ou para o boneco
function desenhaTela(ok, t) {
  tg.fillStyle = ok ? "#1d8f4e" : "#2b2b38"; tg.fillRect(0, 0, 128, 232);
  tg.save(); tg.translate(64, 120); tg.lineCap = "round";
  for (let i = 1; i <= 3; i++) { tg.beginPath(); tg.arc(0, 20, i * 18, -Math.PI * 0.75, -Math.PI * 0.25); tg.lineWidth = 9; tg.strokeStyle = ok ? "#fff" : (i <= 1 + Math.floor(t * 3) % 3 ? "#777" : "#444"); tg.stroke(); }
  tg.beginPath(); tg.arc(0, 20, 6, 0, 7); tg.fillStyle = "#fff"; tg.fill();
  if (!ok) { tg.strokeStyle = "#ff3b3b"; tg.lineWidth = 11; tg.beginPath(); tg.moveTo(-34, -40); tg.lineTo(34, 30); tg.moveTo(34, -40); tg.lineTo(-34, 30); tg.stroke(); }
  tg.restore(); tg.fillStyle = "#fff"; tg.font = "bold 20px sans-serif"; tg.textAlign = "center"; tg.fillText(ok ? "CONECTADO" : "SEM INTERNET", 64, 210);
  telaTex.needsUpdate = true;
}

// ---------- desenho do rosto
function olho(cx, cy, rx, ry, ang, olharX, olharY, fecha, tam) {
  rg.save(); rg.translate(cx, cy); rg.rotate(ang);
  const h = ry * (1 - fecha);
  if (fecha > 0.85) { rg.beginPath(); rg.moveTo(-rx, 0); rg.quadraticCurveTo(0, ry * 0.25, rx, 0); rg.lineWidth = 22; rg.strokeStyle = "#110a0a"; rg.lineCap = "round"; rg.stroke(); rg.restore(); return; }
  rg.beginPath(); rg.ellipse(0, 0, rx, Math.max(h, 4), 0, 0, Math.PI * 2); rg.fillStyle = "#fbfbf6"; rg.fill();
  rg.save(); rg.clip();
  const px = olharX * rx * 0.35, py = olharY * ry * 0.3;
  rg.beginPath(); rg.ellipse(px, py, rx * 0.58 * tam, ry * 0.62 * tam, 0, 0, Math.PI * 2); rg.fillStyle = "#130c0c"; rg.fill();
  rg.beginPath(); rg.ellipse(px - rx * 0.2, py - ry * 0.25, rx * 0.17, ry * 0.15, 0, 0, Math.PI * 2); rg.fillStyle = "#fff"; rg.fill();
  rg.beginPath(); rg.ellipse(px + rx * 0.2, py + ry * 0.28, rx * 0.08, ry * 0.07, 0, 0, Math.PI * 2); rg.fill();
  // pálpebra
  if (fecha > 0.02) { rg.fillStyle = "#6e3f25"; rg.fillRect(-rx - 5, -ry - 5, rx * 2 + 10, ry * fecha * 1.05); }
  rg.restore();
  rg.beginPath(); rg.ellipse(0, 0, rx, Math.max(h, 4), 0, 0, Math.PI * 2); rg.lineWidth = 20; rg.strokeStyle = "#110a0a"; rg.stroke();
  // cílio de cima grosso
  rg.beginPath(); rg.ellipse(0, 0, rx + 4, Math.max(h, 4) + 4, 0, Math.PI * 1.08, Math.PI * 1.92); rg.lineWidth = 30; rg.stroke();
  rg.restore();
}
function sobrancelha(cx, cy, ang, curva, larg = 150) {
  rg.save(); rg.translate(cx, cy); rg.rotate(ang); rg.beginPath(); rg.moveTo(-larg / 2, 12); rg.quadraticCurveTo(0, -curva, larg / 2, 12);
  rg.lineWidth = 34; rg.lineCap = "round"; rg.strokeStyle = "#110a0a"; rg.stroke(); rg.restore();
}
function boca(cx, cy, abre, larg, sorriso) {
  const h = 18 + abre * 175, w = larg;
  rg.save(); rg.translate(cx, cy);
  const forma = () => { rg.beginPath(); rg.moveTo(-w / 2, -sorriso * 0.4); rg.quadraticCurveTo(0, sorriso * 0.5, w / 2, -sorriso * 0.6);
    rg.bezierCurveTo(w / 2 - 8, h * 1.25, -w / 2 + 8, h * 1.25, -w / 2, -sorriso * 0.4); rg.closePath(); };
  forma(); rg.fillStyle = "#5e101b"; rg.fill();
  rg.save(); forma(); rg.clip();
  rg.fillStyle = "#f7f4ec"; rg.fillRect(-w / 2, -60, w, 60 + 30 + sorriso * 0.2);
  rg.strokeStyle = "#cfc8b8"; rg.lineWidth = 3; for (let x = -w / 2 + 48; x < w / 2 - 20; x += 48) { rg.beginPath(); rg.moveTo(x, 0); rg.lineTo(x, 24); rg.stroke(); }
  rg.beginPath(); rg.ellipse(15, h * 1.0, w * 0.3, h * 0.38, 0, 0, Math.PI * 2); rg.fillStyle = "#ff6f7f"; rg.fill();
  rg.restore();
  forma(); rg.lineWidth = 16; rg.strokeStyle = "#110a0a"; rg.lineJoin = "round"; rg.stroke();
  rg.restore();
}
function gotaSuor(x, y, s) {
  rg.save(); rg.translate(x, y); rg.scale(s, s); rg.beginPath(); rg.moveTo(0, -60); rg.bezierCurveTo(30, -10, 36, 30, 0, 36); rg.bezierCurveTo(-36, 30, -30, -10, 0, -60);
  rg.fillStyle = "#9fe3ff"; rg.fill(); rg.lineWidth = 10; rg.strokeStyle = "#110a0a"; rg.stroke();
  rg.beginPath(); rg.ellipse(-8, 10, 7, 13, 0, 0, 7); rg.fillStyle = "#fff"; rg.fill(); rg.restore();
}
function lagrima(x, y, k) {
  if (k <= 0) return; rg.save(); rg.globalAlpha = 0.9; rg.fillStyle = "#7fd3ff"; rg.strokeStyle = "#110a0a"; rg.lineWidth = 8;
  rg.beginPath(); rg.roundRect(x - 16, y, 32, 60 + k * 260, 16); rg.fill(); rg.stroke(); rg.restore();
}
function desenhaRosto(st) {
  rg.clearRect(0, 0, 1024, 1024);
  // bochechas
  rg.fillStyle = "rgba(160,60,40,.28)"; for (const x of [300, 735]) { rg.beginPath(); rg.ellipse(x, 690, 70, 40, 0, 0, 7); rg.fill(); }
  const sx = st.surpresa;
  olho(360, 470 - sx * 10, 128 + sx * 14, 150 + sx * 20, 0.06, st.olharX, st.olharY, st.fecha, 0.95 - sx * 0.25);
  olho(668, 452 - sx * 10, 138 + sx * 14, 165 + sx * 20, -0.05, st.olharX, st.olharY, st.fecha, 0.95 - sx * 0.25);
  sobrancelha(355, 275 - st.sobeE * 50, 0.12 - st.triste * 0.35, 40 + sx * 30, 170);
  sobrancelha(675, 255 - st.sobeD * 60, -0.1 + st.triste * 0.35, 46 + sx * 30, 180);
  boca(515, 790, st.abre, 300 + st.abre * 30, 26 + st.sorri * 30);
  if (st.suor > 0) gotaSuor(250, 300, st.suor);
  lagrima(370, 600, st.choro); lagrima(670, 600, st.choro);
  rostoTex.needsUpdate = true;
}

// ---------- poses dos braços (ombro x,z ; cotovelo x ; ombro y)
const POSES = {
  baixo: { o: [0.05, 0.12, 0], c: [-0.25, 0], dedo: 0 },
  aponta: { o: [-1.45, 0.25, 0.25], c: [-0.15, 0], dedo: 1 },
  aponta2: { o: [-1.2, 0.5, 0.35], c: [-0.35, 0], dedo: 1 },
  corta: { o: [-0.9, 0.55, 0.1], c: [-1.5, 0], dedo: 0.3 },
  cima: { o: [-2.5, 0.35, 0], c: [-0.4, 0], dedo: 1 },
  abre: { o: [-0.5, 1.2, 0], c: [-0.9, 0], dedo: 0 },
  celular: { o: [-0.35, 0.25, -0.3], c: [-1.75, 0.3], dedo: 0 },
  peito: { o: [-0.6, 0.15, -0.6], c: [-1.9, 0], dedo: 0.2 },
  nariz: { o: [-0.9, 0.35, -0.75], c: [-2.25, 0], dedo: 0 },
};
function aplica(b, s, p, q, k) {
  const A = POSES[p], B = POSES[q];
  b.ombro.rotation.x = lerp(A.o[0], B.o[0], k); b.ombro.rotation.z = s * lerp(A.o[1], B.o[1], k); b.ombro.rotation.y = s * lerp(A.o[2], B.o[2], k);
  b.cot.rotation.x = lerp(A.c[0], B.c[0], k); b.cot.rotation.y = s * lerp(A.c[1], B.c[1], k);
  const d = lerp(A.dedo, B.dedo, k);
  b.dedos.forEach((f, i) => { f.rotation.x = (i === (s < 0 ? 0 : 3) ? (1 - d) : 1) * 1.6; });
}

// ---------- legendas (2-3 palavras por vez)
const legEl = document.getElementById("leg"), tituloEl = document.getElementById("titulo"), flashEl = document.getElementById("flash");
const blocos = [];
for (const L of D.legendas) {
  const pals = L.txt.replace(/[,.!]/g, "").replace(/:/g, "").split(/\s+/).filter(Boolean);
  const pesos = pals.map((p) => Math.max(2, p.length)); const tot = pesos.reduce((a, b) => a + b, 0);
  let acc = 0; const tw = pals.map((p, i) => { const t = L.t0 + 0.05 + (acc / tot) * (L.t1 - L.t0 - 0.1); acc += pesos[i]; return t; });
  let i = 0;
  while (i < pals.length) { const n = pals.length - i === 4 ? 2 : Math.min(3, pals.length - i); const grupo = pals.slice(i, i + n);
    const tf = i + n < pals.length ? tw[i + n] : L.t1 + 0.15; blocos.push({ t0: tw[i], t1: tf, pals: grupo, id: L.id }); i += n; }
}
const destaque = /^(cadê\??|caiu|brasil|meleca|wi-fi|internet|sinal|melecado|travado|vermelha|offline|sumiu|voltou|geral|irmão|carnaval)$/i;
let ultimoBloco = null;
function legendas(t) {
  const b = blocos.find((x) => t >= x.t0 && t < x.t1);
  if (b !== ultimoBloco) { legEl.innerHTML = b ? b.pals.map((p) => `<span class="pal ${destaque.test(p) ? "" : "br"}">${p}</span>`).join(" ") : ""; ultimoBloco = b; }
  if (b) { const k = clamp((t - b.t0) / 0.12); const s = 0.6 + 0.4 * easeOut(k) + 0.08 * Math.sin(k * Math.PI);
    legEl.style.transform = `scale(${s}) rotate(${(b.t0 * 7) % 2 > 1 ? -3 : 2}deg)`; }
}

// ---------- linha do tempo
const bar = (t) => t / BAR;
const ordem = D.ordem;
const linhaEm = (t) => ordem[Math.floor(bar(t))] || null;
const sniffs = [9.86, 21.86, 26.3].map((b) => b * BAR);
window.SNIFFS = sniffs;
function comprimentoMeleca(t) {
  // cresce devagar; puxa de volta nas fungadas; no "a meleca até saiu" escorre muito
  let ini = 0; for (const s of sniffs) if (t >= s) ini = s;
  const dt = t - ini;
  let L = 0.06 + 0.32 * (1 - Math.exp(-dt / 9));
  for (const s of sniffs) if (t >= s && t < s + 0.35) L = lerp(0.38, 0.02, easeOut((t - s) / 0.35));
  const hk = [13, 25].map((b) => b * BAR);
  for (const h of hk) if (t >= h && t < h + BAR) L += 0.28 * easeOut(clamp((t - h) / 0.6));
  if (t >= 26.3 * BAR + 0.35) L = 0.03 + 0.05 * clamp((t - 26.3 * BAR - 0.35) / 2);
  return L;
}
function atualizaMeleca(t, L) {
  const p0 = narina.clone();
  const sw = Math.sin(t * 2.3) * 0.012 * (L / 0.3);
  const pts = [p0, p0.clone().add(new THREE.Vector3(0.01, -0.03, 0.03)), p0.clone().add(new THREE.Vector3(0.02 + sw * 0.5, -L * 0.45, 0.09)), p0.clone().add(new THREE.Vector3(0.025 + sw, -L * 0.85, 0.13)), p0.clone().add(new THREE.Vector3(0.025 + sw * 1.4, -L, 0.14))];
  const curva = new THREE.CatmullRomCurve3(pts);
  const g = new THREE.TubeGeometry(curva, 24, 0.017 + L * 0.02, 10, false);
  meleca.geometry.dispose(); meleca.geometry = g; melecaLinha.geometry = g;
  gota.position.copy(pts[4]); const sg = 0.55 + L * 1.4; gota.scale.set(sg, sg * (1.1 + L * 0.8), sg);
}

// tomadas de câmera: [compasso inicial, final, posição de, posição até, olhar de, olhar até, fov]
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const TOMADAS = [
  [0, 1, V(2.1, 1.0, 1.9), V(1.75, 0.85, 1.45), V(1.25, 0.62, 0.35), V(1.25, 0.62, 0.35), 40],
  [1, 2, V(0.2, 3.6, 3.0), V(0, 2.7, 2.25), V(0, 1.0, 0), V(0, 1.05, 0), 58],
  [2, 4, V(0.55, 1.3, 2.7), V(-0.35, 1.25, 2.35), V(0, 1.05, 0), V(0, 1.1, 0), 46],
  [4, 6, V(-1.3, 1.6, 1.8), V(-0.9, 1.45, 1.5), V(0.55, 0.9, 0.1), V(0.4, 0.95, 0.1), 50],
  [6, 8, V(0.05, 1.42, 1.75), V(0.2, 1.38, 1.5), V(0, 1.3, 0), V(0, 1.28, 0), 42],
  [8, 10, V(0.9, 0.45, 2.1), V(0.55, 0.55, 1.85), V(0, 1.15, 0), V(0, 1.15, 0), 50],
  [10, 12, V(0.15, 3.1, 1.7), V(-0.1, 2.85, 1.55), V(0, 0.9, 0.1), V(0, 0.95, 0.1), 66],
  [12, 13, V(-1.6, 1.2, 2.2), V(-1.2, 1.25, 1.9), V(0, 1.1, 0), V(0, 1.1, 0), 50],
  [13, 14, V(0.25, 1.5, 2.1), V(0.12, 1.45, 1.75), V(0, 1.3, 0), V(0, 1.28, 0), 44],
  [14, 18, null, null, V(0, 1.1, 0), V(0, 1.15, 0), 48], // órbita
  [18, 20, V(0, 1.6, 3.2), V(0, 2.3, 5.2), V(0, 1.3, 0), V(0, 2.0, -1), 55],
  [20, 22, V(-0.15, 1.42, 1.65), V(0.1, 1.38, 1.45), V(0, 1.28, 0), V(0, 1.25, 0), 42],
  [22, 23, V(0.15, 3.1, 1.7), V(-0.05, 2.9, 1.55), V(0, 0.9, 0.1), V(0, 0.95, 0.1), 66],
  [23, 24, V(1.0, 0.4, 2.0), V(0.7, 0.5, 1.8), V(0, 1.15, 0), V(0, 1.15, 0), 50],
  [24, 25, V(0.15, 3.1, 1.7), V(-0.05, 2.9, 1.55), V(0, 0.9, 0.1), V(0, 0.95, 0.1), 66],
  [25, 26, V(-0.25, 1.5, 2.1), V(-0.12, 1.45, 1.75), V(0, 1.3, 0), V(0, 1.28, 0), 44],
  [26, 28.2, V(0, 1.4, 2.4), V(0, 4.6, 6.5), V(0, 1.15, 0), V(0, 0.9, 0), 48],
];
function camera3(t) {
  const b = bar(t); const T = TOMADAS.find((x) => b >= x[0] && b < x[1]) || TOMADAS[TOMADAS.length - 1];
  const k = ease(clamp((b - T[0]) / (T[1] - T[0])));
  let pos;
  if (!T[2]) { const a = lerp(-0.7, 0.9, k); pos = V(Math.sin(a) * 2.5, 1.35 + Math.sin(k * Math.PI) * 0.25, Math.cos(a) * 2.5); }
  else pos = T[2].clone().lerp(T[3], k);
  const alvo = T[4].clone().lerp(T[5], k);
  // tremidinha na caixa (tempos 2 e 4) e soco de zoom no 1
  const fb = (t / BEAT) % 4, emBatida = b >= 2 && b < 26;
  let sh = 0; for (const s of [1, 3]) { const d = fb - s; if (d >= 0 && d < 0.4) sh = Math.max(sh, (1 - d / 0.4)); }
  if (emBatida) { pos.x += Math.sin(t * 91) * 0.012 * sh; pos.y += Math.cos(t * 77) * 0.012 * sh; }
  camera.position.copy(pos); camera.lookAt(alvo);
  const soco = emBatida && fb < 0.3 ? (1 - fb / 0.3) * 2.5 : 0;
  camera.fov = T[6] - soco; camera.updateProjectionMatrix();
}

// estado do personagem por trecho
function poseDoTrecho(t) {
  const b = bar(t), id = linhaEm(t) || "", bt = t / BEAT, bi = Math.floor(bt);
  // braço direito (bD) gesticula; braço esquerdo (bE) segura o celular nos versos
  const seqV = ["aponta", "corta", "aponta2", "corta", "abre", "aponta", "corta", "aponta2"];
  let dir = "baixo", esq = "baixo";
  if (b < 1) { dir = "baixo"; esq = "celular"; }
  else if (b < 2) { dir = "abre"; esq = "celular"; }
  else if (id.startsWith("v1")) { dir = seqV[bi % 8]; esq = id === "v1_7" || id === "v1_8" || id === "v1_2" ? "celular" : (bi % 4 < 2 ? "celular" : "peito"); }
  else if (id.startsWith("h")) { dir = id === "h_4" ? "nariz" : (bi % 2 ? "aponta" : "cima"); esq = id === "h_4" ? "baixo" : (bi % 2 ? "abre" : "cima"); if (id === "h_2") { dir = "abre"; esq = "abre"; } }
  else if (id.startsWith("v2")) { dir = seqV[(bi + 3) % 8]; esq = id === "v2_5" || id === "v2_6" ? "celular" : (bi % 4 < 2 ? "peito" : "corta"); }
  else if (b >= 26) { dir = b < 26.3 + 0.0 ? "baixo" : (b < 27 ? "nariz" : "aponta"); esq = "baixo"; }
  return { dir, esq };
}
const estadoBraco = { dir: ["baixo", "baixo", 0], esq: ["celular", "celular", 0] };
const historico = [];
function bracos(t) {
  // pose atual e anterior calculadas do tempo, com transição de 0,18 s (determinístico)
  const tr = 0.18;
  const atual = poseDoTrecho(t), antes = poseDoTrecho(Math.max(0, t - tr));
  // achar quando mudou
  for (const lado of ["dir", "esq"]) {
    let k = 1, de = atual[lado];
    if (antes[lado] !== atual[lado]) { let lo = Math.max(0, t - tr), hi = t; for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (poseDoTrecho(m)[lado] === atual[lado]) hi = m; else lo = m; } de = antes[lado]; k = ease(clamp((t - hi) / tr)); }
    aplica(lado === "dir" ? bD : bE, lado === "dir" ? -1 : 1, de, atual[lado], k);
  }
  return atual;
}

// ---------- cena por tempo
const boca30 = D.boca;
function seek(t) {
  const b = bar(t), id = linhaEm(t) || "", bt = t / BEAT;
  const rap = b >= 2 && b < 26;
  // balanço com a batida
  const fase = bt % 1, pulo = rap ? Math.pow(Math.sin(Math.PI * fase), 2) : 0.2 * Math.sin(t * 2);
  const gancho = id.startsWith("h");
  boneco.position.y = gancho ? Math.abs(Math.sin(Math.PI * bt)) * 0.12 : 0;
  quadril.position.y = 0.42 - pulo * 0.035;
  tronco.rotation.y = Math.sin(t * Math.PI / BEAT / 2) * (rap ? 0.18 : 0.05);
  tronco.rotation.z = Math.sin(t * Math.PI / BEAT) * (rap ? 0.05 : 0.02);
  pescoco.rotation.x = (rap ? 0.16 * Math.pow(1 - fase, 3) - 0.04 : 0) + (b < 1 ? 0.35 : 0);
  pescoco.rotation.z = Math.sin(t * Math.PI / BEAT / 2) * 0.08;
  pernas.forEach((p, i) => { p.rotation.x = 0; p.position.y = 0; });
  boneco.rotation.y = 0;
  const pose = bracos(t);
  // olhar para o celular quando ele está levantado
  const olhaCel = pose.esq === "celular" && (b < 2 || id === "v1_2" || id === "v1_7" || id === "v2_5");
  if (olhaCel) { pescoco.rotation.x += 0.25; pescoco.rotation.y = 0.35; } else pescoco.rotation.y = 0;
  celular.visible = pose.esq === "celular" || (estadoBraco && b < 26 && pose.esq !== "cima" && pose.esq !== "abre" && !gancho);
  if (gancho || b >= 26) celular.visible = pose.esq === "celular";
  const voltou = b >= 18;
  desenhaTela(voltou, t);
  // rosto
  const fr = Math.floor(t * 30), ab = boca30[Math.min(fr, boca30.length - 1)] || 0, ab2 = boca30[Math.min(fr + 1, boca30.length - 1)] || 0;
  const piscar = ((t + 0.37) % 3.3) < 0.12 ? 1 - Math.abs(((t + 0.37) % 3.3) / 0.06 - 1) : 0;
  const cade = id === "h_1" || id === "h_3";
  const st = {
    abre: Math.sqrt(clamp((ab * 0.6 + ab2 * 0.4) * 1.1)) * (b < 2 ? 0 : 1) + (b < 1 ? 0.05 : 0),
    olharX: olhaCel ? 0.6 : Math.sin(t * 0.7) * 0.25, olharY: olhaCel ? 0.6 : 0.1,
    fecha: Math.max(piscar, id === "h_4" ? 0.15 : 0), surpresa: cade ? 1 : (b >= 1 && b < 2 ? 0.7 : (id === "v1_4" ? 0.6 : 0)),
    sobeE: cade ? 1 : (id.startsWith("v") ? 0.3 + 0.3 * Math.sin(bt * Math.PI) : 0.2), sobeD: cade ? 1.2 : 0.6,
    triste: id === "h_4" || id === "v1_8" ? 1 : 0, sorri: id === "v2_4" || id === "v2_2" ? 1 : 0,
    suor: gancho || (b >= 1 && b < 2) ? 1 : 0, choro: id === "h_4" ? clamp((b - 13) * 2) : 0,
  };
  if (b >= 26.3 && b < 26.45) st.fecha = 1; // fungada: aperta os olhos
  desenhaRosto(st);
  atualizaMeleca(t, comprimentoMeleca(t));
  // roteador: vermelho piscando até o sinal voltar, depois verde
  const pisca = Math.floor(t * 3) % 2 === 0;
  luzes.forEach((l, i) => l.material.color.set(voltou ? 0x29e05a : (i === 0 || pisca ? 0xff2020 : 0x441010)));
  luzBrilho.color.set(voltou ? 0x29e05a : 0xff2a2a); luzBrilho.intensity = voltou ? 1.2 : (pisca ? 1.4 : 0.2);
  // ícones de wi-fi: vermelhos com X, ficam verdes quando voltou
  wifis.forEach((w) => {
    const i = w.userData.i, k = clamp((b - 18 - i * 0.12) / 0.4);
    w.position.copy(w.userData.base); w.position.y += Math.sin(t * 1.3 + i) * 0.12;
    w.rotation.y = Math.sin(t * 0.8 + i) * 0.35 + easeOut(k) * Math.PI * 2;
    w.userData.mat.color.set(k > 0.5 ? 0x2bd45a : 0xff3b3b);
    w.userData.x.visible = k < 0.5;
    const pul = rap ? 1 + 0.06 * Math.pow(1 - (bt % 1), 4) : 1; w.scale.setScalar(w.userData.base ? [1.0, 0.85, 1.2, 0.7, 0.7][i] * pul * (1 + 0.3 * Math.sin(Math.PI * k)) : 1);
  });
  bandeiras.children.forEach((f) => { f.rotation.z = Math.sin(t * 3 + f.userData.fase) * 0.15; });
  camera3(t);
  // título no começo, flash nos refrões
  const ti = b < 2 ? clamp((t - 0.25) / 0.25) * clamp((2 * BAR - t) / 0.3) : 0;
  tituloEl.style.opacity = ti; tituloEl.style.transform = `scale(${0.7 + 0.3 * easeOut(clamp((t - 0.25) / 0.3))}) rotate(-3deg)`;
  let fl = 0; for (const h of [2, 10, 14, 18, 22, 26]) { const d = t - h * BAR; if (d >= 0 && d < 0.25) fl = Math.max(fl, 0.55 * (1 - d / 0.25)); }
  flashEl.style.opacity = fl;
  legendas(b >= 2 ? t : -1);
  renderer.render(scene, camera);
}
window.__seek = async (t) => { seek(t); await new Promise((r) => requestAnimationFrame(() => r())); };
await document.fonts.load("150px Anton");
seek(0);
window.__hf = { buildReady: { cena: Promise.resolve(true) } };
