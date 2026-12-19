import * as THREE from "./lib/three.module.js";
const D = window.DADOS, BEAT = D.beat, BAR = D.bar;
const W = 1080, H = 1920;
const raiz = document.getElementById("raiz"); raiz.dataset.duration = String(D.dur.toFixed(2));
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1); renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
raiz.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(60, W / H, 0.05, 300); scene.add(camera);

// ================= utilidades
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = (k) => k * k * (3 - 2 * k);
const easeOut = (k) => 1 - Math.pow(1 - k, 3);
const backOut = (k) => { const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function rnd(s) { return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }
const grad = (() => { const d = new Uint8Array([178, 255]); const t = new THREE.DataTexture(d, 2, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const toon = (c, o = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: grad, ...o });
const linhaMats = {};
const linhaMat = (w) => linhaMats[w] || (linhaMats[w] = new THREE.ShaderMaterial({
  uniforms: { w: { value: w } }, side: THREE.BackSide,
  vertexShader: "uniform float w; void main(){ vec3 p=position+normal*w; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.0);}",
  fragmentShader: "void main(){ gl_FragColor=vec4(0.05,0.035,0.04,1.0);}",
}));
function malha(geo, mat, contorno = 0.012, sombra = true) {
  const m = new THREE.Mesh(geo, mat); m.castShadow = sombra; m.receiveShadow = true;
  if (contorno > 0) { const o = new THREE.Mesh(geo, linhaMat(contorno)); m.add(o); }
  return m;
}
function canvasTex(w, h, desenhar, rep) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); desenhar(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
}
const INK = "#120c0e";

// ================= luzes
const hemi = new THREE.HemisphereLight(0xfff6ea, 0xe0a07a, 1.9); scene.add(hemi);
const sol = new THREE.DirectionalLight(0xfff0dc, 2.2); sol.position.set(-3, 7, 5); sol.castShadow = true;
sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20 }); sol.shadow.bias = -0.0008;
scene.add(sol); scene.add(sol.target);
const sirene = new THREE.PointLight(0xff2030, 0, 6); sirene.position.set(1.5, 2.2, 1.5); scene.add(sirene);

// ================= CENÁRIOS
const sets = {};
// ---- sala redonda (muro de ondas azuis, chão de tábuas com anéis), igual ao gráfico da referência
sets.quarto = new THREE.Group(); scene.add(sets.quarto);
{
  const S = sets.quarto;
  const chaoTex = canvasTex(2048, 2048, (g, w, h) => {
    g.fillStyle = "#f0a256"; g.fillRect(0, 0, w, h); const r = rnd(11);
    for (let y = 0; y < h; y += 56) { let x = -r() * 300;
      while (x < w) { const L = 240 + r() * 360; g.fillStyle = `hsl(${25 + r() * 6},${80 + r() * 8}%,${60 + r() * 7}%)`; g.fillRect(x + 3, y + 3, L - 6, 50); g.fillStyle = "rgba(150,60,20,.4)"; g.fillRect(x, y, 3, 56); x += L; }
      g.fillStyle = "rgba(140,60,20,.45)"; g.fillRect(0, y, w, 4); }
    const cx = w / 2, cy = h / 2, cores = ["#fff0d6", "#ff8a2a", "#ffe3bd", "#ff5a3c", "#fff0d6", "#9b6cf0", "#ffcc35"];
    [300, 262, 226, 190, 155, 120, 70].forEach((rr, i) => { g.beginPath(); g.arc(cx, cy, rr, 0, 7); g.fillStyle = cores[i]; g.fill(); g.lineWidth = 6; g.strokeStyle = "rgba(90,30,10,.35)"; g.stroke(); });
  });
  const chao = new THREE.Mesh(new THREE.CircleGeometry(14, 96), toon(0xffffff, { map: chaoTex })); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; S.add(chao);
  const ondas = (c1, c2) => canvasTex(512, 256, (g, w, h) => { g.fillStyle = c1; g.fillRect(0, 0, w, h); const R = 64;
    for (let row = -1; row < h / (R / 2) + 2; row++) for (let col = -1; col < w / R + 2; col++) { const x = col * R + (row % 2 ? R / 2 : 0), y = row * (R / 2);
      for (let k = 5; k >= 1; k--) { g.beginPath(); g.arc(x, y + R / 2, (k / 5) * R * 0.62, Math.PI, 0); g.fillStyle = k % 2 ? c1 : c2; g.fill(); } } }, [16, 1]);
  const mR = 6.5, mH = 2.3;
  const muro = new THREE.Mesh(new THREE.CylinderGeometry(mR, mR, mH, 128, 1, true), toon(0xffffff, { map: ondas("#2f86d6", "#8fd0ff"), side: THREE.BackSide })); muro.position.y = mH / 2 + 0.5; S.add(muro);
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(mR, mR, 0.5, 128, 1, true), toon(0xffffff, { side: THREE.BackSide, map: canvasTex(256, 64, (g, w, h) => { g.fillStyle = "#2a6fb8"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 16) { g.fillStyle = "#1d5596"; g.fillRect(x, 0, 5, h); } }, [60, 1]) }));
  rod.position.y = 0.25; S.add(rod);
  const beira = new THREE.Mesh(new THREE.TorusGeometry(mR - 0.05, 0.12, 10, 128), toon(0xfff0d2)); beira.rotation.x = Math.PI / 2; beira.position.y = mH + 0.5; S.add(beira);
  // varal de rendinha em cima (como na referência)
  const renda = new THREE.Mesh(new THREE.CylinderGeometry(mR - 0.1, mR - 0.1, 0.35, 128, 1, true), new THREE.MeshBasicMaterial({ side: THREE.BackSide, transparent: true, alphaTest: 0.5, map: canvasTex(256, 64, (g, w, h) => {
    g.clearRect(0, 0, w, h); g.fillStyle = "#fff7ea"; g.fillRect(0, 0, w, 22); for (let x = 0; x < w; x += 32) { g.beginPath(); g.arc(x + 16, 22, 15, 0, Math.PI); g.fill(); }
    g.fillStyle = "#ffb04a"; for (let x = 0; x < w; x += 32) { g.beginPath(); g.arc(x + 16, 26, 5, 0, 7); g.fill(); } }, [40, 1]) }));
  renda.position.y = mH + 0.3; S.add(renda);
  // cama listrada
  const cama = new THREE.Group(); cama.position.set(-2.2, 0, -2.6); cama.rotation.y = 0.5; S.add(cama);
  const estr = malha(new THREE.BoxGeometry(1.5, 0.35, 2.4), toon(0x8a4a2a), 0.02); estr.position.y = 0.2; cama.add(estr);
  const colcha = malha(new THREE.BoxGeometry(1.55, 0.18, 1.7), toon(0xffffff, { map: canvasTex(256, 256, (g, w, h) => { for (let y = 0; y < h; y += 32) { g.fillStyle = ["#ff5a7a", "#ffd23a", "#38c6b8", "#fff0d6"][(y / 32) % 4]; g.fillRect(0, y, w, 32); } }) }), 0.02); colcha.position.set(0, 0.45, 0.3); cama.add(colcha);
  const trav = malha(new THREE.CapsuleGeometry(0.2, 0.7, 6, 12), toon(0xfff6ea), 0.02); trav.rotation.z = Math.PI / 2; trav.position.set(0, 0.5, -0.85); cama.add(trav);
  const cab = malha(new THREE.BoxGeometry(1.6, 0.9, 0.12), toon(0x8a4a2a), 0.02); cab.position.set(0, 0.55, -1.2); cama.add(cab);
  // estante com caixa de lenço e placa
  const est = new THREE.Group(); est.position.set(2.3, 0, -2.9); est.rotation.y = -0.55; S.add(est);
  const mesa = malha(new THREE.BoxGeometry(0.8, 0.6, 0.6), toon(0xffa53a), 0.018); mesa.position.y = 0.3; est.add(mesa);
  const caixaL = malha(new THREE.BoxGeometry(0.4, 0.2, 0.25), toon(0x7fd0ff), 0.012); caixaL.position.y = 0.7; est.add(caixaL);
  const lencoT = malha(new THREE.ConeGeometry(0.08, 0.16, 6), toon(0xffffff), 0.01); lencoT.position.y = 0.86; est.add(lencoT);
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.5), toon(0xffffff, { transparent: true, map: canvasTex(512, 180, (g, w, h) => {
    g.fillStyle = "#ff7a2a"; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 30); g.fill(); g.lineWidth = 10; g.strokeStyle = INK; g.stroke();
    g.font = "bold 92px Anton, Impact"; g.fillStyle = "#fff"; g.textAlign = "center"; g.lineWidth = 12; g.strokeText("ATCHIM!", w / 2, 128); g.fillText("ATCHIM!", w / 2, 128); }) }));
  placa.position.set(0, 2.0, -6.3); placa.lookAt(0, 2.0, 0); S.add(placa);
  const quadro = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.7), toon(0xffffff, { map: canvasTex(256, 200, (g, w, h) => {
    g.fillStyle = "#fff6e6"; g.fillRect(0, 0, w, h); g.lineWidth = 14; g.strokeStyle = "#ff5a3c"; g.strokeRect(0, 0, w, h);
    g.fillStyle = "#7a4528"; g.beginPath(); g.arc(128, 100, 55, 0, 7); g.fill(); g.fillStyle = "#9be03a"; g.beginPath(); g.ellipse(160, 140, 22, 40, 0, 0, 7); g.fill(); g.fillStyle = "#111"; g.fillRect(70, 45, 116, 26); }) }));
  const aq = -0.9; quadro.position.set(Math.sin(aq) * 6.3, 1.6, -Math.cos(aq) * 6.3); quadro.lookAt(0, 1.6, 0); S.add(quadro);
}
// ---- fundo de raios (sunburst), preso na câmera
const raiosMat = new THREE.ShaderMaterial({
  uniforms: { t: { value: 0 }, c1: { value: new THREE.Color("#7b3cf0") }, c2: { value: new THREE.Color("#9a62ff") }, c3: { value: new THREE.Color("#c9a2ff") }, n: { value: 18 } },
  vertexShader: "varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}",
  fragmentShader: `varying vec2 vUv; uniform float t,n; uniform vec3 c1,c2,c3;
  void main(){ vec2 p=(vUv-0.5)*vec2(1.0,1.78); float a=atan(p.y,p.x)+t*0.25; float r=length(p);
    float s=step(0.5,fract(a/6.28318*n)); vec3 c=mix(c1,c2,s); c=mix(c3,c,smoothstep(0.02,0.55,r));
    // ondinhas sutis (seigaiha) por cima
    vec2 q=p*9.0; q.x+=mod(floor(q.y),2.0)*0.5; vec2 f=fract(q)-vec2(0.5,0.0); float w=length(f); float ring=step(0.5,fract(w*4.0));
    c=mix(c,c*1.08,ring*0.35*smoothstep(0.1,0.6,r)); gl_FragColor=vec4(c,1.0); }`,
  depthWrite: false,
});
const raios = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), raiosMat); raios.position.z = -25; raios.renderOrder = -10; camera.add(raios);
sets.raios = new THREE.Group(); scene.add(sets.raios);
const PALETAS = {
  roxo: ["#6d2fe0", "#8b55ff", "#d1b0ff"], amarelo: ["#ffb300", "#ffcf3a", "#fff2b0"], rosa: ["#ff3d8b", "#ff6fae", "#ffd0e4"],
  verdeagua: ["#12a89a", "#1fc4b4", "#b8fff4"], vermelho: ["#e0302a", "#ff5a3c", "#ffd0b0"], azul: ["#1a2a7a", "#24389a", "#5b7be0"],
  verde: ["#2a9a3a", "#47c24f", "#d4ffb0"], laranja: ["#ff6a1a", "#ff8f3a", "#ffe0b0"],
};
// ---- portão na chuva
sets.portao = new THREE.Group(); scene.add(sets.portao);
const chuva = [];
{
  const S = sets.portao;
  const calc = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), toon(0xffffff, { map: canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#9aa3b5"; g.fillRect(0, 0, w, h); g.strokeStyle = "#7a8296"; g.lineWidth = 6; for (let i = 0; i <= w; i += 64) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } }, [20, 20]) }));
  calc.rotation.x = -Math.PI / 2; calc.receiveShadow = true; S.add(calc);
  const casa = malha(new THREE.BoxGeometry(14, 4, 0.4), toon(0xf2c94c), 0.03); casa.position.set(0, 2, -2.4); S.add(casa);
  for (let i = -3; i <= 3; i++) { const b = malha(new THREE.CylinderGeometry(0.04, 0.04, 2.0, 8), toon(0x1c1c24), 0.012); b.position.set(i * 0.25, 1.0, -1.6); S.add(b); }
  const t1 = malha(new THREE.BoxGeometry(1.9, 0.1, 0.1), toon(0x1c1c24), 0.012); t1.position.set(0, 1.95, -1.6); S.add(t1);
  const t2 = t1.clone(); t2.position.y = 0.3; S.add(t2);
  for (const x of [-1.15, 1.15]) { const p = malha(new THREE.BoxGeometry(0.35, 2.4, 0.35), toon(0xe0b040), 0.02); p.position.set(x, 1.2, -1.6); S.add(p); }
  const pM = toon(0x6a7a9a, { transparent: true, opacity: 0.6 });
  for (const [x, z, s] of [[0.8, 0.9, 0.5], [-1.0, 1.4, 0.7], [1.6, -0.3, 0.4]]) { const p = new THREE.Mesh(new THREE.CircleGeometry(s, 24), pM); p.rotation.x = -Math.PI / 2; p.position.set(x, 0.01, z); S.add(p); }
  const nM = toon(0x7d8597);
  for (let i = 0; i < 8; i++) { const n = new THREE.Group(); n.position.set(-8 + i * 2.4, 6 + (i % 3) * 0.6, -6 - (i % 2) * 2); for (let k = 0; k < 4; k++) { const s = malha(new THREE.SphereGeometry(1, 14, 10), nM, 0.05, false); s.scale.setScalar(0.9 + ((i * 7 + k * 3) % 5) * 0.2); s.position.set(k * 1.1 - 1.6, (k % 2) * 0.5, 0); n.add(s); } S.add(n); }
  const gM = new THREE.MeshBasicMaterial({ color: 0xd8ecff, transparent: true, opacity: 0.75 });
  const gG = new THREE.BoxGeometry(0.012, 0.35, 0.012); const r = rnd(4);
  for (let i = 0; i < 260; i++) { const m = new THREE.Mesh(gG, gM); m.userData.b = [(r() - 0.5) * 8, r() * 6, (r() - 0.5) * 5 + 0.5, 3 + r() * 2]; m.rotation.z = 0.15; S.add(m); chuva.push(m); }
}
// ---- noite de São João
sets.noite = new THREE.Group(); scene.add(sets.noite);
{
  const S = sets.noite;
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(80, 32, 16), new THREE.MeshBasicMaterial({ side: THREE.BackSide, map: canvasTex(16, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#070b2a"); gr.addColorStop(0.5, "#1b2a78"); gr.addColorStop(1, "#ff8a5a"); g.fillStyle = gr; g.fillRect(0, 0, w, h); }) }));
  S.add(ceu);
  const est = []; const r = rnd(9); for (let i = 0; i < 400; i++) { const a = r() * 6.28, b = r() * 1.3; est.push(Math.cos(a) * Math.cos(b) * 70, Math.sin(b) * 70 + 2, Math.sin(a) * Math.cos(b) * 70); }
  const eg = new THREE.BufferGeometry(); eg.setAttribute("position", new THREE.Float32BufferAttribute(est, 3)); S.add(new THREE.Points(eg, new THREE.PointsMaterial({ color: 0xfff6c0, size: 0.35 })));
  const lua = new THREE.Mesh(new THREE.CircleGeometry(4, 32), new THREE.MeshBasicMaterial({ color: 0xfff0b0 })); lua.position.set(-18, 30, -50); lua.lookAt(0, 0, 0); S.add(lua);
  const corB = [0xff3b3b, 0xffd21f, 0x2f86d6, 0x2bd45a, 0xff7ad0];
  const tri = new THREE.BufferGeometry().setFromPoints([V(-0.22, 0, 0), V(0.22, 0, 0), V(0, -0.45, 0)]); tri.computeVertexNormals();
  for (let f = 0; f < 5; f++) for (let i = 0; i < 26; i++) { const k = i / 25; const b = new THREE.Mesh(tri, new THREE.MeshBasicMaterial({ color: corB[(i + f) % 5], side: THREE.DoubleSide }));
    b.position.set(lerp(-9, 9, k), -2 + f * 1.6 - 1.2 * Math.sin(Math.PI * k), -6 - f * 1.5); S.add(b); }
  // casinhas lá embaixo
  for (let i = 0; i < 10; i++) { const c = malha(new THREE.BoxGeometry(1.6, 1.4, 1.4), toon([0xffb04a, 0xff6a6a, 0x7fd0ff, 0xb08aff][i % 4]), 0.04); c.position.set(-12 + i * 2.7, -9, -8 - (i % 3)); S.add(c);
    const tel = malha(new THREE.ConeGeometry(1.25, 0.8, 4), toon(0xc0392b), 0.04); tel.rotation.y = Math.PI / 4; tel.position.set(-12 + i * 2.7, -7.9, -8 - (i % 3)); S.add(tel); }
}
// ---- mar de meleca
sets.mar = new THREE.Group(); scene.add(sets.mar);
const marGeo = new THREE.PlaneGeometry(40, 40, 70, 70); marGeo.rotateX(-Math.PI / 2);
const marBase = marGeo.attributes.position.array.slice();
{
  const S = sets.mar;
  const agua = new THREE.Mesh(marGeo, new THREE.MeshToonMaterial({ color: 0x8fdc2a, gradientMap: grad, emissive: 0x1c4a00 })); agua.receiveShadow = true; S.add(agua);
  const bolhasM = new THREE.MeshToonMaterial({ color: 0xd8ff9a, gradientMap: grad });
  const r = rnd(21); for (let i = 0; i < 40; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.05 + r() * 0.1, 10, 8), bolhasM); b.position.set((r() - 0.5) * 12, 0.05, (r() - 0.5) * 10); S.add(b); }
  const ilha = malha(new THREE.CylinderGeometry(1.4, 1.8, 0.5, 20), toon(0xffd98a), 0.03); ilha.position.set(4.5, 0, -6); S.add(ilha);
  const tronco = malha(new THREE.CylinderGeometry(0.1, 0.15, 2.4, 8), toon(0x9a5a2a), 0.02); tronco.position.set(4.5, 1.4, -6); tronco.rotation.z = 0.15; S.add(tronco);
  for (let i = 0; i < 5; i++) { const fo = malha(new THREE.ConeGeometry(0.25, 1.6, 4), toon(0x2bb04a), 0.02); fo.position.set(4.3, 2.6, -6); fo.rotation.set(Math.cos(i * 1.25) * 1.2, i, Math.sin(i * 1.25) * 1.2); S.add(fo); }
}
const fundos = { quarto: 0xffc898, raios: 0x000000, portao: 0x8a96ad, noite: 0x070b2a, mar: 0xffc898 };

// ================= PERSONAGENS
const PH0 = Math.PI / 2 - 1.15, PHL = 2.3, TH0 = Math.PI / 2 - 1.0, THL = 2.0;
function criaPersonagem(cfg) {
  const P = { cfg };
  const pele = toon(cfg.pele), camisa = toon(cfg.camisa), calca = toon(cfg.calca);
  P.root = new THREE.Group(); scene.add(P.root);
  P.corpo = new THREE.Group(); P.root.add(P.corpo);
  P.quadril = new THREE.Group(); P.quadril.position.y = 0.42; P.corpo.add(P.quadril);
  P.pernas = [];
  for (const s of [-1, 1]) {
    const p = new THREE.Group(); p.position.set(s * 0.12, 0, 0); P.quadril.add(p);
    const coxa = malha(new THREE.CapsuleGeometry(0.1, 0.2, 6, 12), calca); coxa.position.y = -0.17; p.add(coxa);
    const ten = malha(new THREE.SphereGeometry(0.115, 16, 12), toon(cfg.tenis)); ten.scale.set(0.95, 0.62, 1.5); ten.position.set(0, -0.37, 0.05); p.add(ten);
    const sola = malha(new THREE.CylinderGeometry(0.105, 0.105, 0.04, 16), toon(0xf4f4f4), 0.006); sola.scale.set(1, 1, 1.6); sola.position.set(0, -0.41, 0.05); p.add(sola);
    if (cfg.listras) for (let k = 0; k < 3; k++) { const l = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.006, 4, 20, Math.PI), new THREE.MeshBasicMaterial({ color: 0xf4f4f4 })); l.rotation.y = Math.PI / 2; l.position.set(0, -0.36, 0.0 + k * 0.05); l.scale.set(1, 0.65, 1.5); p.add(l); }
    P.pernas.push(p);
  }
  P.tronco = new THREE.Group(); P.quadril.add(P.tronco);
  const barriga = malha(new THREE.CapsuleGeometry(0.25, 0.22, 8, 20), camisa, 0.014); barriga.scale.set(1.1, 1, 0.85); barriga.position.y = 0.24; P.tronco.add(barriga);
  if (cfg.estampa) { const e = new THREE.Mesh(new THREE.CircleGeometry(0.13, 24), new THREE.MeshToonMaterial({ map: cfg.estampa, transparent: true, gradientMap: grad })); e.position.set(0, 0.3, 0.218); P.tronco.add(e); P.estampa = e; }
  // mancha verde de meleca na camiseta (aparece no "pra camiseta")
  P.mancha = new THREE.Mesh(new THREE.CircleGeometry(0.1, 20), new THREE.MeshToonMaterial({ color: 0x9be03a, gradientMap: grad, transparent: true })); P.mancha.position.set(-0.08, 0.42, 0.215); P.mancha.scale.set(1, 1.4, 1); P.mancha.visible = false; P.tronco.add(P.mancha);
  const gola = malha(new THREE.TorusGeometry(0.13, 0.03, 8, 20), camisa, 0.008); gola.rotation.x = Math.PI / 2; gola.position.y = 0.54; P.tronco.add(gola);
  P.pescoco = new THREE.Group(); P.pescoco.position.y = 0.58; P.tronco.add(P.pescoco);
  const pesc = malha(new THREE.CylinderGeometry(0.08, 0.09, 0.12, 12), pele, 0.008); pesc.position.y = 0.02; P.pescoco.add(pesc);
  P.cabeca = new THREE.Group(); P.cabeca.position.y = 0.43; P.pescoco.add(P.cabeca);
  const R = 0.52; P.R = R;
  const cranio = malha(new THREE.SphereGeometry(R, 48, 36), pele, 0.017); cranio.scale.set(1, 0.97, 0.94); P.cabeca.add(cranio); P.sc = cranio.scale;
  for (const s of [-1, 1]) { const o = malha(new THREE.SphereGeometry(0.1, 16, 12), pele, 0.013); o.scale.set(0.45, 1, 0.8); o.position.set(s * R * 0.97, -0.02, -0.02); P.cabeca.add(o);
    if (cfg.brinco) { const b = malha(new THREE.TorusGeometry(0.05, 0.012, 6, 16), toon(0xffc83a), 0.005); b.position.set(s * R * 0.98, -0.14, 0); P.cabeca.add(b); } }
  // rosto desenhado
  const c = document.createElement("canvas"); c.width = c.height = 1024; P.g = c.getContext("2d");
  P.tex = new THREE.CanvasTexture(c); P.tex.colorSpace = THREE.SRGBColorSpace; P.tex.anisotropy = 8;
  const rosto = new THREE.Mesh(new THREE.SphereGeometry(R * 1.004, 64, 48, PH0, PHL, TH0, THL), new THREE.MeshToonMaterial({ map: P.tex, transparent: true, gradientMap: grad, alphaTest: 0.02 }));
  rosto.scale.copy(cranio.scale); P.cabeca.add(rosto);
  P.noRosto = (x, y, r = R) => { const ph = PH0 + (x / 1024) * PHL, th = TH0 + (y / 1024) * THL; return V(-r * Math.cos(ph) * Math.sin(th) * P.sc.x, r * Math.cos(th) * P.sc.y, r * Math.sin(ph) * Math.sin(th) * P.sc.z); };
  const nariz = malha(new THREE.SphereGeometry(0.075, 20, 14), toon(cfg.nariz || cfg.pele), 0.012); nariz.scale.set(1.3, 0.85, 0.9); nariz.position.copy(P.noRosto(512, 625, R * 0.99)); P.cabeca.add(nariz); P.nariz = nariz;
  cfg.cabelo(P, R);
  // braços
  const braco = (s) => {
    const ombro = new THREE.Group(); ombro.position.set(s * 0.32, 0.45, 0); P.tronco.add(ombro);
    const manga = malha(new THREE.CapsuleGeometry(0.085, 0.08, 6, 12), camisa); manga.position.y = -0.07; ombro.add(manga);
    const sup = malha(new THREE.CapsuleGeometry(0.065, 0.14, 6, 12), cfg.mangaLonga ? camisa : pele); sup.position.y = -0.13; ombro.add(sup);
    const cot = new THREE.Group(); cot.position.y = -0.25; ombro.add(cot);
    const ant = malha(new THREE.CapsuleGeometry(0.06, 0.14, 6, 12), cfg.mangaLonga ? camisa : pele); ant.position.y = -0.1; cot.add(ant);
    const mao = new THREE.Group(); mao.position.y = -0.24; cot.add(mao);
    const palma = malha(new THREE.SphereGeometry(0.072, 16, 12), pele, 0.01); palma.scale.set(1, 1.05, 0.62); mao.add(palma);
    const dedos = [];
    for (let i = 0; i < 4; i++) { const d = new THREE.Group(); d.position.set((i - 1.5) * 0.032 * s, -0.058, 0); mao.add(d);
      const f = malha(new THREE.CapsuleGeometry(0.018, 0.05, 4, 8), pele, 0.007); f.position.y = -0.032; d.add(f); dedos.push(d); }
    const ded = new THREE.Group(); ded.position.set(-s * 0.058, -0.01, 0.02); mao.add(ded);
    const pol = malha(new THREE.CapsuleGeometry(0.019, 0.042, 4, 8), pele, 0.007); pol.position.y = -0.03; ded.add(pol); ded.rotation.z = s * 0.9;
    const segura = new THREE.Group(); segura.position.set(0, -0.08, 0.06); mao.add(segura);
    return { ombro, cot, mao, dedos, ded, segura, s, manga: ant };
  };
  P.bD = braco(-1); P.bE = braco(1);
  return P;
}
// ---- garoto (referência da 2ª foto): boné preto pra trás, cabelo cacheado, camiseta preta com carinha triste, tênis listrado
const estampaKid = canvasTex(256, 256, (g, w, h) => {
  g.clearRect(0, 0, w, h); g.lineWidth = 16; g.strokeStyle = "#f2f2f2"; g.beginPath(); g.arc(128, 120, 95, 0, 7); g.stroke();
  g.lineWidth = 12; for (const x of [90, 166]) { g.beginPath(); g.moveTo(x - 18, 80); g.lineTo(x + 18, 116); g.moveTo(x + 18, 80); g.lineTo(x - 18, 116); g.stroke(); }
  g.beginPath(); g.arc(128, 190, 42, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
  g.fillStyle = "#f2f2f2"; for (const [x, l] of [[60, 40], [110, 60], [190, 34]]) { g.beginPath(); g.roundRect(x - 6, 205, 12, l, 6); g.fill(); }
});
const kid = criaPersonagem({
  pele: 0x9a5a34, nariz: 0xa8653a, camisa: 0x1e1e24, calca: 0x2c2c36, tenis: 0x1a1a1f, listras: true, estampa: estampaKid,
  cabelo(P, R) {
    const preto = toon(0x141012);
    // boné virado pra trás
    const bone = new THREE.Group(); P.cabeca.add(bone); bone.rotation.x = -0.18;
    const copa = malha(new THREE.SphereGeometry(R * 1.06, 40, 20, 0, Math.PI * 2, 0, 1.25), preto, 0.016); copa.scale.set(1, 0.95, 0.98); bone.add(copa);
    const aba = malha(new THREE.CylinderGeometry(0.42, 0.42, 0.04, 32, 1, false, -1.0, 2.0), toon(0x1b1b20), 0.014); aba.position.set(0, R * 0.36, -R * 0.62); aba.rotation.x = 0.28; aba.rotation.y = Math.PI; aba.scale.set(1, 1, 1.15); bone.add(aba);
    const fecho = malha(new THREE.BoxGeometry(0.26, 0.05, 0.03), toon(0x5a5a66), 0.008); fecho.position.set(0, R * 0.36, R * 0.96); fecho.rotation.x = -0.4; bone.add(fecho);
    const furo = new THREE.Mesh(new THREE.CircleGeometry(0.08, 20, 0, Math.PI), new THREE.MeshBasicMaterial({ color: 0x3a2014 })); furo.position.set(0, R * 0.38, R * 0.985); furo.rotation.x = -0.35; bone.add(furo);
    const botao = malha(new THREE.SphereGeometry(0.035, 10, 8), preto, 0.006); botao.position.y = R * 1.02; bone.add(botao);
    // cachos saindo do boné
    const r = rnd(3);
    for (let i = 0; i < 26; i++) { const a = -2.4 + (i / 25) * 4.8; const cacho = malha(new THREE.SphereGeometry(0.065 + r() * 0.03, 10, 8), preto, 0.01);
      cacho.position.set(Math.sin(a) * R * 1.02, R * 0.12 + Math.cos(a * 1.1) * 0.05 + r() * 0.05 - (Math.abs(a) > 1.5 ? 0.1 : 0), -Math.cos(a) * R * 0.98); P.cabeca.add(cacho); }
    for (let i = 0; i < 6; i++) { const cacho = malha(new THREE.SphereGeometry(0.06, 10, 8), preto, 0.01); cacho.position.copy(P.noRosto(330 + i * 75, 150 + (i % 2) * 25, R * 1.02)); P.cabeca.add(cacho); }
  },
});
// ---- mãe: coque cacheado, blusa rosa, argolas
const mae = criaPersonagem({
  pele: 0xd08a58, nariz: 0xd6915e, camisa: 0xff5f9e, calca: 0x3a5aa0, tenis: 0xffd0e0, brinco: true,
  cabelo(P, R) {
    const cab = toon(0x2a1a12);
    const capa = malha(new THREE.SphereGeometry(R * 1.04, 40, 20, 0, Math.PI * 2, 0, 1.15), cab, 0.016); capa.rotation.x = -0.35; P.cabeca.add(capa);
    const coque = new THREE.Group(); coque.position.set(0, R * 0.95, -R * 0.35); P.cabeca.add(coque);
    const r = rnd(7); for (let i = 0; i < 14; i++) { const s = malha(new THREE.SphereGeometry(0.13 + r() * 0.05, 12, 10), cab, 0.012); s.position.set((r() - 0.5) * 0.34, (r() - 0.3) * 0.3, (r() - 0.5) * 0.3); coque.add(s); }
    const laco = malha(new THREE.TorusGeometry(0.2, 0.04, 8, 20), toon(0xffd21f), 0.01); laco.rotation.x = Math.PI / 2 - 0.3; laco.position.set(0, R * 0.8, -R * 0.3); P.cabeca.add(laco);
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const c = malha(new THREE.SphereGeometry(0.07, 10, 8), cab, 0.01); c.position.set(s * R * 0.92, 0.12 - i * 0.12, -0.1 - i * 0.04); P.cabeca.add(c); }
  },
});

// ================= DESENHO DOS ROSTOS
function olho(g, cx, cy, rx, ry, ang, st, pal, cor) {
  g.save(); g.translate(cx, cy); g.rotate(ang);
  const fecha = clamp(pal);
  if (fecha > 0.9) { g.beginPath(); g.moveTo(-rx, 0); g.quadraticCurveTo(0, ry * 0.3, rx, 0); g.lineWidth = 22; g.strokeStyle = INK; g.lineCap = "round"; g.stroke(); g.restore(); return; }
  g.beginPath(); g.ellipse(0, 0, rx, ry, 0, 0, 7); g.fillStyle = "#fbf9ee"; g.fill();
  g.save(); g.beginPath(); g.ellipse(0, 0, rx, ry, 0, 0, 7); g.clip();
  if (st.espiral) {
    g.strokeStyle = INK; g.lineWidth = 12; g.beginPath(); const rot = st.t * 9;
    for (let a = 0; a < 6 * Math.PI; a += 0.15) { const r = a * rx * 0.045; g.lineTo(Math.cos(a + rot) * r, Math.sin(a + rot) * r * ry / rx); } g.stroke();
  } else {
    const px = st.olharX * rx * 0.35, py = st.olharY * ry * 0.3, pr = st.pupila || 1;
    if (cor) { g.beginPath(); g.ellipse(px, py, rx * 0.55 * pr, ry * 0.55 * pr, 0, 0, 7); g.fillStyle = cor; g.fill(); }
    g.beginPath(); g.ellipse(px, py, rx * (cor ? 0.3 : 0.5) * pr, ry * (cor ? 0.3 : 0.52) * pr, 0, 0, 7); g.fillStyle = INK; g.fill();
    g.beginPath(); g.ellipse(px - rx * 0.18, py - ry * 0.22, rx * 0.15, ry * 0.13, 0, 0, 7); g.fillStyle = "#fff"; g.fill();
    g.beginPath(); g.ellipse(px + rx * 0.18, py + ry * 0.24, rx * 0.07, ry * 0.06, 0, 0, 7); g.fill();
  }
  if (fecha > 0.01) { g.fillStyle = st.peleLid; g.beginPath(); g.rect(-rx - 4, -ry - 4, rx * 2 + 8, ry * 2 * fecha + 4); g.fill(); g.beginPath(); g.moveTo(-rx - 4, -ry + ry * 2 * fecha); g.quadraticCurveTo(0, -ry + ry * 2 * fecha + 18, rx + 4, -ry + ry * 2 * fecha); g.lineWidth = 16; g.strokeStyle = INK; g.stroke(); }
  g.restore();
  g.beginPath(); g.ellipse(0, 0, rx, ry, 0, 0, 7); g.lineWidth = 18; g.strokeStyle = INK; g.stroke();
  g.restore();
}
function sobr(g, cx, cy, ang, curva, larg, esp = 34) { g.save(); g.translate(cx, cy); g.rotate(ang); g.beginPath(); g.moveTo(-larg / 2, 10); g.quadraticCurveTo(0, -curva, larg / 2, 10); g.lineWidth = esp; g.lineCap = "round"; g.strokeStyle = INK; g.stroke(); g.restore(); }
function lagrimas(g, xs, y, k) { if (k <= 0) return; g.save(); g.fillStyle = "#7fd3ff"; g.strokeStyle = INK; g.lineWidth = 8; for (const x of xs) { g.beginPath(); g.roundRect(x - 15, y, 30, 40 + k * 300, 15); g.fill(); g.stroke(); } g.restore(); }
function suor(g, x, y, s) { if (s <= 0) return; g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(0, -55); g.bezierCurveTo(28, -10, 34, 28, 0, 34); g.bezierCurveTo(-34, 28, -28, -10, 0, -55); g.fillStyle = "#9fe3ff"; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); g.restore(); }
const espinhas = [[250, 330, 16], [300, 640, 18], [210, 560, 13], [760, 330, 15], [800, 610, 19], [720, 680, 14], [520, 250, 14], [600, 560, 11], [840, 500, 12]];
function rostoKid(st) {
  const g = kid.g; g.clearRect(0, 0, 1024, 1024);
  // olheiras roxas
  g.strokeStyle = "rgba(90,40,120,.55)"; g.lineWidth = 22; g.lineCap = "round";
  for (const [x, y] of [[365, 600], [665, 592]]) { g.beginPath(); g.arc(x, y - 70, 110, Math.PI * 0.25, Math.PI * 0.75); g.stroke(); }
  // espinhas
  if (!st.limpo) for (const [x, y, r] of espinhas) { g.beginPath(); g.arc(x, y, r + 8, 0, 7); g.fillStyle = "rgba(200,40,40,.45)"; g.fill(); g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = "#e8423a"; g.fill(); g.beginPath(); g.arc(x - r * 0.25, y - r * 0.3, r * 0.42, 0, 7); g.fillStyle = "#ffd45a"; g.fill(); }
  st.peleLid = "#9a5a34";
  const s = st.surpresa || 0, palB = st.cansado ? 0.42 : 0.18;
  olho(g, 365, 470, 128 + s * 12, 132 + s * 20, 0.05, st, Math.max(st.piscar, palB - s * 0.4 + (st.pal || 0)));
  olho(g, 665, 462, 134 + s * 12, 140 + s * 20, -0.05, st, Math.max(st.piscar, palB - 0.06 - s * 0.4 + (st.pal || 0)));
  sobr(g, 360, 300 - s * 55 - (st.sobe || 0) * 40, 0.18 - (st.triste || 0) * 0.45 + (st.bravo || 0) * 0.3, 20 + s * 30, 190, 40);
  sobr(g, 670, 292 - s * 55 - (st.sobe || 0) * 50, -0.18 + (st.triste || 0) * 0.45 - (st.bravo || 0) * 0.3, 20 + s * 30, 200, 40);
  // boca aberta com dentes tortos e língua (como na foto)
  const ab = st.abre, w = 280 + ab * 40, h = 22 + ab * 170, cx = 505, cy = 790, sor = st.sorriso || 0;
  g.save(); g.translate(cx, cy); g.rotate(-0.06);
  const forma = () => { g.beginPath(); g.moveTo(-w / 2, -sor * 20); g.quadraticCurveTo(0, -14 + sor * 26, w / 2, -10 - sor * 24); g.bezierCurveTo(w / 2 - 6, h * 1.2, -w / 2 + 6, h * 1.25, -w / 2, -sor * 20); g.closePath(); };
  forma(); g.fillStyle = "#4e0f18"; g.fill();
  g.save(); forma(); g.clip();
  const dentes = [[-95, 52, 46], [-38, 58, 62], [22, 52, 50], [80, 46, 40]];
  for (const [x, dw, dh] of dentes) { g.beginPath(); g.roundRect(x - dw / 2, -40, dw - 4, dh + 30, 8); g.fillStyle = "#f3e7b5"; g.fill(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke(); }
  g.beginPath(); g.ellipse(20, h * 1.05, w * 0.3, h * 0.42, -0.1, 0, 7); g.fillStyle = "#ff6f8a"; g.fill(); g.lineWidth = 6; g.strokeStyle = "#c2405a"; g.beginPath(); g.moveTo(20, h * 0.75); g.lineTo(20, h * 1.2); g.stroke();
  g.restore(); forma(); g.lineWidth = 17; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke();
  // babinha verde no canto da boca
  if (!st.limpo) { g.fillStyle = "#9be03a"; g.strokeStyle = INK; g.lineWidth = 7; g.beginPath(); g.roundRect(w / 2 - 30, 0, 24, 50 + 20 * Math.sin(st.t * 3) + h * 0.2, 12); g.fill(); g.stroke(); }
  g.restore();
  lagrimas(g, [365, 665], 600, st.choro || 0); suor(g, 230, 260, st.suor || 0);
  if (st.vermelho) { g.fillStyle = "rgba(255,60,60,.35)"; g.beginPath(); g.ellipse(512, 520, 420, 300, 0, 0, 7); g.fill(); }
  kid.tex.needsUpdate = true;
}
function rostoMae(st) {
  const g = mae.g; g.clearRect(0, 0, 1024, 1024);
  st.peleLid = "#d08a58";
  g.fillStyle = "rgba(230,80,90,.3)"; for (const x of [280, 760]) { g.beginPath(); g.ellipse(x, 660, 75, 42, 0, 0, 7); g.fill(); }
  const s = st.surpresa || 0;
  olho(g, 370, 480, 118 + s * 10, 112 + s * 20, 0.06, st, Math.max(st.piscar, (st.pal || 0.12) - s * 0.3), "#5a8a3a");
  olho(g, 660, 474, 122 + s * 10, 116 + s * 20, -0.06, st, Math.max(st.piscar, (st.palD ?? st.pal ?? 0.12) - s * 0.3), "#5a8a3a");
  // cílios
  g.strokeStyle = INK; g.lineWidth = 12; g.lineCap = "round";
  for (const [x, y, d] of [[260, 440, -1], [770, 434, 1]]) for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(x + d * i * 6, y - i * 26); g.lineTo(x + d * (40 + i * 8), y - 30 - i * 28); g.stroke(); }
  sobr(g, 365, 315 - s * 45 - (st.sobeE || 0) * 50, 0.12 + (st.bravo || 0) * 0.35, 30 + s * 20, 170, 26);
  sobr(g, 665, 305 - s * 45 - (st.sobeD || 0) * 60, -0.12 - (st.bravo || 0) * 0.35, 30 + s * 20, 175, 26);
  const ab = st.abre, w = 210 + ab * 40, h = 10 + ab * 150, cx = 512 + (st.ladoBoca || 0) * 40, cy = 790;
  g.save(); g.translate(cx, cy); g.rotate((st.ladoBoca || 0) * -0.12);
  const forma = () => { g.beginPath(); g.moveTo(-w / 2, 0); g.quadraticCurveTo(0, -10, w / 2, -4); g.bezierCurveTo(w / 2 - 6, h * 1.2, -w / 2 + 6, h * 1.2, -w / 2, 0); g.closePath(); };
  forma(); g.fillStyle = "#5a0f1e"; g.fill(); g.save(); forma(); g.clip(); g.fillStyle = "#fbf6ee"; g.fillRect(-w / 2, -30, w, 44); g.beginPath(); g.ellipse(0, h * 1.05, w * 0.28, h * 0.4, 0, 0, 7); g.fillStyle = "#ff6f8a"; g.fill(); g.restore();
  // batom
  g.lineWidth = 26; g.strokeStyle = "#d8264a"; forma(); g.stroke(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
  g.restore();
  suor(g, 790, 250, st.suor || 0);
  if (st.meleca) { g.fillStyle = "#9be03a"; g.strokeStyle = INK; g.lineWidth = 9; for (const [x, y, r] of [[420, 640, 90], [640, 400, 70], [560, 860, 60]]) { g.beginPath(); g.arc(x, y, r * st.meleca, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.roundRect(x - 14, y, 28, r * 1.4 * st.meleca, 14); g.fill(); g.stroke(); } }
  mae.tex.needsUpdate = true;
}

// ================= MELECA 3D (bolha + fios escorrendo)
const melecaMat = new THREE.MeshToonMaterial({ color: 0x9be03a, gradientMap: grad, emissive: 0x2a5a00, transparent: true, opacity: 0.95 });
const bolhaMat = new THREE.MeshToonMaterial({ color: 0xa6ec3a, gradientMap: grad, emissive: 0x2a5a00, transparent: true, opacity: 0.78 });
const narina = kid.noRosto(560, 680, kid.R * 1.08);
const bolha = malha(new THREE.SphereGeometry(0.1, 28, 20), bolhaMat, 0.012, false); kid.cabeca.add(bolha);
const brilhoB = new THREE.Mesh(new THREE.SphereGeometry(0.025, 10, 8), new THREE.MeshBasicMaterial({ color: 0xf6ffe0 })); brilhoB.scale.set(1, 1.6, 0.5); bolha.add(brilhoB); brilhoB.position.set(-0.045, 0.05, 0.07);
const fios = [];
for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(new THREE.BufferGeometry(), melecaMat); const o = new THREE.Mesh(new THREE.BufferGeometry(), linhaMat(0.005)); kid.cabeca.add(m); kid.cabeca.add(o);
  const gota = malha(new THREE.SphereGeometry(0.03, 12, 10), melecaMat, 0.006, false); kid.cabeca.add(gota); fios.push({ m, o, gota, dx: [-0.03, 0.02, 0.06][i], ph: i * 1.7 }); }
function meleca(t, bolhaS, drip) {
  bolha.visible = bolhaS > 0.05;
  const sb = bolhaS; bolha.scale.setScalar(sb); bolha.position.copy(narina).add(V(0.04 + sb * 0.06, -0.01, 0.03 + sb * 0.08));
  fios.forEach((f, i) => {
    const L = 0.6 * drip * [1, 0.7, 0.85][i] * (0.85 + 0.15 * Math.sin(t * 2 + f.ph)); f.m.visible = f.o.visible = f.gota.visible = L > 0.02;
    if (L <= 0.02) return;
    const p0 = narina.clone().add(V(f.dx, -0.02, 0.02)), sw = Math.sin(t * 2.2 + f.ph) * 0.01;
    const pts = [p0, p0.clone().add(V(0.005, -L * 0.35, 0.05)), p0.clone().add(V(sw, -L * 0.75, 0.08)), p0.clone().add(V(sw * 1.5, -L, 0.09))];
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 14, 0.011 + L * 0.014, 8, false);
    f.m.geometry.dispose(); f.m.geometry = g; f.o.geometry = g; f.gota.position.copy(pts[3]); const s = 0.6 + L * 1.2; f.gota.scale.set(s, s * 1.3, s);
  });
}

// ================= PROPS
const props = {}; let vapor = [], fogoB = null;
props.sorvete = new THREE.Group(); { const c = malha(new THREE.ConeGeometry(0.06, 0.2, 12), toon(0xe0a050), 0.008); c.rotation.x = Math.PI; c.position.y = 0.0; props.sorvete.add(c);
  [[0xff8ac0, 0], [0x8a5a3a, 0.08]].forEach(([cor, y]) => { const b = malha(new THREE.SphereGeometry(0.07, 14, 10), toon(cor), 0.008); b.position.y = 0.12 + y; props.sorvete.add(b); }); }
props.termometro = new THREE.Group(); { const b = malha(new THREE.CapsuleGeometry(0.018, 0.26, 4, 8), toon(0xf4f4f4), 0.006); b.rotation.x = Math.PI / 2; props.termometro.add(b); const p = malha(new THREE.SphereGeometry(0.024, 10, 8), toon(0xff2a2a), 0.006); p.position.z = 0.15; props.termometro.add(p); }
props.caneca = new THREE.Group(); { const c = malha(new THREE.CylinderGeometry(0.07, 0.065, 0.14, 16), toon(0xffffff), 0.008); props.caneca.add(c); const a = malha(new THREE.TorusGeometry(0.04, 0.012, 6, 12), toon(0xffffff), 0.005); a.position.x = 0.08; props.caneca.add(a);
  const ch = new THREE.Mesh(new THREE.CircleGeometry(0.06, 16), toon(0x8a5a2a)); ch.rotation.x = -Math.PI / 2; ch.position.y = 0.065; props.caneca.add(ch);
  vapor = []; for (let i = 0; i < 3; i++) { const v = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.7 })); props.caneca.add(v); vapor.push(v); }
  const alho = malha(new THREE.SphereGeometry(0.05, 10, 8), toon(0xfff3dc), 0.006); alho.scale.set(1, 1.15, 1); alho.position.set(-0.12, 0.0, 0.02); props.caneca.add(alho); }
props.lenco = new THREE.Group(); { const l = malha(new THREE.PlaneGeometry(0.22, 0.22, 4, 4), toon(0xffffff, { side: THREE.DoubleSide }), 0.006); l.rotation.z = 0.5; props.lenco.add(l); }
props.prova = new THREE.Group(); { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.44), toon(0xffffff, { side: THREE.DoubleSide, map: canvasTex(256, 330, (g, w, h) => {
  g.fillStyle = "#fffdf4"; g.fillRect(0, 0, w, h); g.fillStyle = "#ff3b3b"; g.font = "bold 56px Anton, Impact"; g.textAlign = "center"; g.fillText("PROVA", w / 2, 66);
  g.fillStyle = "#9ab"; for (let y = 100; y < h - 20; y += 26) g.fillRect(24, y, w - 48 - (y % 52), 8); }) })); props.prova.add(p); }
props.boia = new THREE.Group(); { const b = malha(new THREE.TorusGeometry(0.42, 0.13, 12, 32), toon(0xffffff, { map: canvasTex(256, 16, (g, w, h) => { for (let x = 0; x < w; x += 32) { g.fillStyle = (x / 32) % 2 ? "#ff3b3b" : "#ffffff"; g.fillRect(x, 0, 32, h); } }) }), 0.015); b.rotation.x = Math.PI / 2; props.boia.add(b); }
props.balao = new THREE.Group(); { // a bolha de meleca virando balão de São João
  const b = malha(new THREE.SphereGeometry(1, 32, 24), bolhaMat, 0.03, false); b.scale.set(1, 1.15, 1); props.balao.add(b);
  const br = new THREE.Mesh(new THREE.SphereGeometry(0.18, 10, 8), new THREE.MeshBasicMaterial({ color: 0xf6ffe0 })); br.scale.set(1, 1.8, 0.5); br.position.set(-0.45, 0.45, 0.8); props.balao.add(br);
  const fogo = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.4, 10), new THREE.MeshBasicMaterial({ color: 0xffa020 })); fogo.position.y = -1.25; fogo.rotation.x = Math.PI; props.balao.add(fogo); fogoB = fogo;
  for (let i = 0; i < 4; i++) { const c = malha(new THREE.CylinderGeometry(0.008, 0.008, 1.0, 4), toon(0x3a2a1a), 0.004); const a = i * Math.PI / 2; c.position.set(Math.cos(a) * 0.35, -1.55, Math.sin(a) * 0.35); c.rotation.set(Math.sin(a) * 0.35, 0, -Math.cos(a) * 0.35); props.balao.add(c); } }
for (const k in props) { props[k].visible = false; scene.add(props[k]); }
function segurar(nome, P, lado = "bE", off = V(0, 0, 0), rot = V(0, 0, 0)) { const p = props[nome]; P[lado].segura.add(p); p.position.copy(off); p.rotation.set(rot.x, rot.y, rot.z); p.visible = true; }
function soltarProps() { for (const k in props) { props[k].visible = false; if (props[k].parent !== scene) scene.add(props[k]); props[k].position.set(0, 0, 0); props[k].rotation.set(0, 0, 0); props[k].scale.setScalar(1); } }

// ================= POSES DOS BRAÇOS: o=[x,z,y] do ombro, c=[x,y,z] do cotovelo, dedo 1 = indicador esticado
const POSES = {
  baixo: { o: [0.05, 0.1, 0], c: [-0.2, 0, 0], d: 0 },
  aponta: { o: [-1.45, 0.25, 0.25], c: [-0.15, 0, 0], d: 1 },
  apontaCima: { o: [-2.7, 0.3, 0], c: [-0.2, 0, 0], d: 1 },
  cima: { o: [-2.6, 0.45, 0], c: [-0.35, 0, 0], d: 0 },
  abre: { o: [-0.4, 1.25, 0], c: [-0.7, 0, 0], d: 0 },
  quadril: { o: [0.15, 0.75, 0], c: [-0.3, 0, -1.9], d: 0 },
  segura: { o: [-1.1, 0.15, -0.2], c: [-0.9, 0, 0], d: 0 },
  mostra: { o: [-1.45, 0.1, -0.3], c: [-0.25, 0, 0], d: 0 },
  nariz: { o: [-0.95, 0.3, -0.75], c: [-2.2, 0, 0], d: 0 },
  manga: { o: [-1.35, -0.15, -0.9], c: [-1.75, 0, 0], d: 0 },
  peito: { o: [-0.6, 0.15, -0.6], c: [-1.9, 0, 0], d: 1 },
  reza: { o: [-1.0, -0.05, -0.55], c: [-1.45, 0, 0], d: 0 },
  zumbi: { o: [-1.5, 0.08, -0.05], c: [-0.05, 0, 0], d: 0 },
  testa: { o: [-1.3, 0.35, -0.6], c: [-2.3, 0, 0], d: 0 },
  joia: { o: [-0.5, 0.35, 0], c: [-1.8, 0, 0], d: 0 },
  nadarA: { o: [-2.9, 0.3, 0], c: [-0.1, 0, 0], d: 0 },
  nadarB: { o: [-0.6, 0.3, 0], c: [-0.3, 0, 0], d: 0 },
  dancaA: { o: [-1.9, 0.9, 0], c: [-1.2, 0, 0], d: 0 },
  dancaB: { o: [-0.5, 0.5, 0], c: [-1.8, 0, 0], d: 1 },
};
function aplicaBraco(b, p, q, k) {
  const A = POSES[p] || POSES.baixo, B = POSES[q] || POSES.baixo, s = b.s;
  b.ombro.rotation.x = lerp(A.o[0], B.o[0], k); b.ombro.rotation.z = s * lerp(A.o[1], B.o[1], k); b.ombro.rotation.y = s * lerp(A.o[2], B.o[2], k);
  b.cot.rotation.x = lerp(A.c[0], B.c[0], k); b.cot.rotation.y = s * lerp(A.c[1], B.c[1], k); b.cot.rotation.z = s * lerp(A.c[2], B.c[2], k);
  const d = lerp(A.d, B.d, k); b.dedos.forEach((f, i) => { f.rotation.x = (i === (s < 0 ? 0 : 3) ? (1 - d) : 1) * 1.6; });
  b.ded.rotation.x = q === "joia" ? -1.6 : 0;
}

// ================= LEGENDAS
const legEl = document.getElementById("leg"), tituloEl = document.getElementById("titulo"), flashEl = document.getElementById("flash"), fadeEl = document.getElementById("fade"), splatEl = document.getElementById("splat");
const DEST = /^(escorreu|nariz|onde|camiseta|funga|assoa|lenço|manga|sorvete|chuva|portão|rachada|trovão|febre|sete|exagero|morrendo|ambulância|alho|frescura|meleca|balão|joão|espinha|olheira|zumbi|acordar|prova|atchim|saúde|cancela|pode|quê|parar|nadar|sarei|certeza|atchiiiim)$/i;
const blocos = [];
D.legendas.forEach((L, li) => {
  const pal = L.pal, tw = L.tw; let i = 0;
  while (i < pal.length) { const n = pal.length - i === 4 ? 2 : Math.min(3, pal.length - i); const tf = i + n < pal.length ? tw[i + n] : L.t1 + 0.25;
    blocos.push({ t0: tw[i], t1: tf, pal: pal.slice(i, i + n), tw: tw.slice(i, i + n), cor: L.q === "M" ? "c" : "y" }); i += n; }
});
let ultimo = null;
function legendas(t) {
  const b = blocos.find((x) => t >= x.t0 - 0.03 && t < x.t1);
  if (b !== ultimo) { ultimo = b; legEl.innerHTML = b ? b.pal.map((p) => `<span class="p">${p}</span>`).join(" ") : ""; }
  if (!b) return;
  [...legEl.children].forEach((el, i) => { const dito = t >= b.tw[i] - 0.03; el.className = "p " + (DEST.test(b.pal[i].normalize("NFC")) && dito ? b.cor : ""); el.style.opacity = dito ? 1 : 0.0; });
  const k = clamp((t - b.t0) / 0.14); legEl.style.transform = `scale(${0.75 + 0.25 * backOut(k)})`;
}

// ================= SPLAT (meleca na lente)
function desenhaSplat() {
  const r = rnd(33); let s = "";
  for (let i = 0; i < 9; i++) { const x = 100 + r() * 880, y = 200 + r() * 1500, rr = 90 + r() * 170; let d = "";
    for (let a = 0; a <= 24; a++) { const ang = a / 24 * Math.PI * 2, q = rr * (0.85 + 0.12 * Math.sin(ang * 5 + i) + 0.06 * Math.sin(ang * 3 - i)); d += (a ? "L" : "M") + (x + Math.cos(ang) * q).toFixed(0) + "," + (y + Math.sin(ang) * q).toFixed(0); }
    s += `<path d="${d}Z" fill="#9be03a" stroke="#120c0e" stroke-width="10" opacity=".93"/><rect x="${x - 18}" y="${y}" width="36" height="${rr * 1.6}" rx="18" fill="#9be03a" stroke="#120c0e" stroke-width="8"/>`;
    s += `<ellipse cx="${x - rr * 0.3}" cy="${y - rr * 0.35}" rx="${rr * 0.16}" ry="${rr * 0.1}" fill="#f2ffd8"/>`; }
  splatEl.innerHTML = s;
}
desenhaSplat();

// ================= PÓS-PROCESSAMENTO: olho-de-peixe, RGB separado, granulado, vinheta
const rt = new THREE.WebGLRenderTarget(W, H, { samples: 4, colorSpace: THREE.SRGBColorSpace });
const posMat = new THREE.ShaderMaterial({
  uniforms: { tD: { value: rt.texture }, k: { value: 0.25 }, rgb: { value: 0 }, t: { value: 0 }, asp: { value: W / H }, cor: { value: new THREE.Vector3(1, 1, 1) } },
  vertexShader: "varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.0,1.0);}",
  fragmentShader: `varying vec2 vUv; uniform sampler2D tD; uniform float k,rgb,t,asp; uniform vec3 cor;
  vec2 dist(vec2 uv, float kk){ vec2 c=uv-0.5; c.x*=asp; float r2=dot(c,c); c*=(1.0+kk*r2)/(1.0+kk*0.32); c.x/=asp; return c+0.5; }
  float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
  void main(){ vec2 uv=dist(vUv,k); vec2 dir=(vUv-0.5)*rgb;
    vec3 c=vec3(texture2D(tD,uv+dir).r, texture2D(tD,uv).g, texture2D(tD,uv-dir).b);
    float g=h(vUv*vec2(1080.0,1920.0)+fract(t*13.0)*100.0)-0.5; c+=g*0.045;
    vec2 v=vUv-0.5; c*=1.0-dot(v,v)*0.35; c*=cor; gl_FragColor=vec4(c,1.0); }`,
});
const posQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), posMat); const posScene = new THREE.Scene(); posScene.add(posQuad); const posCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

// ================= ROTEIRO DE TOMADAS (uma por fala, algumas divididas)
const LG = D.legendas; const T0 = (i) => LG[i].t0, T1 = (i) => LG[i].t1;
// tipos de câmera relativos ao personagem principal da tomada (alvo y = altura da cabeça)
const CAM = {
  close: { p0: V(0.2, 1.45, 2.5), p1: V(0, 1.42, 2.15), a: V(0, 1.3, 0), fov: 48 },
  closeE: { p0: V(-0.75, 1.5, 2.3), p1: V(-0.5, 1.45, 2.05), a: V(0, 1.28, 0), fov: 50 },
  closeD: { p0: V(0.75, 1.5, 2.3), p1: V(0.5, 1.45, 2.05), a: V(0, 1.28, 0), fov: 50 },
  extremo: { p0: V(0.0, 1.45, 1.8), p1: V(0.0, 1.43, 1.55), a: V(0, 1.4, 0), fov: 50 },
  medio: { p0: V(0.45, 1.3, 3.5), p1: V(-0.2, 1.25, 3.05), a: V(0, 0.95, 0), fov: 52 },
  cima: { p0: V(0.1, 3.6, 2.1), p1: V(-0.05, 3.3, 1.8), a: V(0, 0.8, 0.05), fov: 66 },
  baixo: { p0: V(0.7, 0.35, 2.4), p1: V(0.4, 0.45, 2.1), a: V(0, 1.1, 0), fov: 64 },
  aberto: { p0: V(0.0, 1.8, 4.2), p1: V(0.0, 1.6, 3.4), a: V(0, 1.0, 0), fov: 55 },
  peito: { p0: V(0.15, 1.0, 1.9), p1: V(0.05, 1.0, 1.6), a: V(0, 0.95, 0), fov: 52 },
  dupla: { p0: V(0.4, 1.35, 3.0), p1: V(0.1, 1.3, 2.6), a: V(0.45, 1.15, 0), fov: 52 },
  deitado: { p0: V(0.3, 3.2, 0.35), p1: V(0.1, 2.8, 0.25), a: V(0, 0.2, 0.0), fov: 66 },
};
// cada tomada: [início, fim, cenário, paleta, câmera, estado]
const tomadas = [];
const tm = (t0, t1, set, pal, cam, f) => tomadas.push({ t0, t1, set, pal, cam, f });
const i = (id, n = 0) => { let c = -1; return LG.findIndex((l) => l.id === id && ++c === n); };
// ------- introdução
tm(0, T0(0) + 0.05, "quarto", null, "close", { kid: { exp: { cansado: 1 }, bolha: (t) => 0.4 + 0.25 * Math.sin(t * 6), drip: 0.15 }, titulo: 1 });
tm(T0(0) + 0.05, T0(1) - 0.1, "quarto", null, "close", { kid: { exp: { espiral: 1, surpresa: 0.5 }, bolha: 0, drip: 0.45 }, titulo: 1, tremor: 1, rgb: 1 });
// ------- refrão (2 vezes, com câmeras diferentes)
function refrao(n) {
  const a = i("h1", n), b = i("h2", n), c = i("h3", n), d = i("h4", n), e = i("h5", n), f = i("h6", n);
  const meio = (T0(a) + T1(a)) / 2;
  tm(T0(a) - 0.12, meio, n ? "quarto" : "raios", "amarelo", "cima", { kid: { pose: ["abre", "abre"], exp: { surpresa: 0.6 }, bolha: 0.3, drip: 0.55, pula: 1 }, rgb: 0.6 });
  tm(meio, T0(b) - 0.1, n ? "raios" : "quarto", "laranja", n ? "baixo" : "medio", { kid: { pose: ["apontaCima", "aponta"], exp: { sobe: 1 }, bolha: 0.35, drip: 0.7, danca: 1 } });
  tm(T0(b) - 0.1, T0(c) - 0.08, "quarto", null, n ? "closeD" : "closeE", { mae: { pose: ["quadril", "quadril"], exp: { pal: 0.35, sobeD: 1, ladoBoca: 1 } } });
  tm(T0(c) - 0.08, T0(d) - 0.1, n ? "raios" : "quarto", "verdeagua", "peito", { kid: { pose: ["peito", "baixo"], exp: { sorriso: 0.5 }, bolha: 0.2, drip: 0.5, mancha: 1 } });
  tm(T0(d) - 0.1, T0(e) - 0.08, "raios", n ? "rosa" : "roxo", "close", { kid: { pose: ["nariz", "baixo"], exp: { cansado: 1 }, bolha: (t) => 0.15 + 0.6 * Math.abs(Math.sin(Math.PI * t / BEAT)), drip: 0.3, alterna: 1 } });
  tm(T0(e) - 0.08, T0(f) - 0.08, "raios", "verdeagua", "close", { mae: { pose: ["mostra", "baixo"], exp: { bravo: 1, sobeE: 0.5 }, prop: ["lenco", "bD", V(0, -0.02, 0.05)] }, rgb: 0.4 });
  tm(T0(f) - 0.08, f + 1 < LG.length ? T0(f + 1) - 0.1 : T1(f) + 1, "quarto", null, "medio", { kid: { pose: ["manga", "abre"], exp: { sorriso: 1, cansado: 1 }, bolha: 0, drip: 0.15, manga: 1, danca: 1 } });
}
refrao(0);
// ------- verso 1
tm(T0(i("v1")) - 0.1, T0(i("v2")) - 0.1, "portao", null, "medio", { kid: { pose: ["segura", "baixo"], exp: { sorriso: 1 }, bolha: 0.15, drip: 0.1, prop: ["sorvete", "bE", V(0, 0.02, 0.04)] }, chuva: 1 });
tm(T0(i("v2")) - 0.1, T0(i("v3")) - 0.08, "raios", "azul", "baixo", { kid: { pose: ["testa", "abre"], exp: { surpresa: 1 }, bolha: 0.3, drip: 0.4 }, raio: 1, tremor: 1, rgb: 1 });
tm(T0(i("v3")) - 0.08, T0(i("v4")) - 0.08, "quarto", null, "closeD", { mae: { pose: ["segura", "quadril"], exp: { pal: 0.45, palD: 0.2, sobeD: 1 }, prop: ["termometro", "bE", V(0, 0, 0.04)] } });
tm(T0(i("v4")) - 0.08, T0(i("v5")) - 0.08, "raios", "vermelho", "close", { kid: { pose: ["baixo", "testa"], exp: { cansado: 1, triste: 1, suor: 1, vermelho: 1 }, bolha: 0.25, drip: 0.5, termo: 1 } });
tm(T0(i("v5")) - 0.08, T0(i("v5b")) - 0.08, "raios", "rosa", "closeE", { mae: { pose: ["quadril", "quadril"], exp: { pal: 0.5, olharY: -1, sobeE: 1 } } });
tm(T0(i("v5b")) - 0.08, T0(i("v6")) - 0.1, "quarto", null, "deitado", { kid: { pose: ["abre", "testa"], exp: { triste: 1, cansado: 1, choro: 0.5 }, bolha: 0.2, drip: 0.4, deitado: 1 } });
tm(T0(i("v6")) - 0.1, T0(i("v7")) - 0.1, "raios", "vermelho", "baixo", { kid: { pose: ["reza", "reza"], exp: { triste: 1, choro: 1 }, bolha: 0.3, drip: 0.6, ajoelha: 1 }, sirene: 1, tremor: 0.4 });
tm(T0(i("v7")) - 0.1, T0(i("v8")) - 0.1, "quarto", null, "closeD", { mae: { pose: ["segura", "aponta"], exp: { bravo: 0.6, sobeD: 0.6 }, prop: ["caneca", "bE", V(0, 0.02, 0.06)] } });
tm(T0(i("v8")) - 0.1, T0(i("v9")) - 0.1, "raios", "verde", "close", { kid: { pose: ["abre", "abre"], exp: { surpresa: 0.7 }, bolha: (t, k) => 0.3 + 4.5 * easeOut(k), drip: 0.1 }, tremor: 0.3 });
tm(T0(i("v9")) - 0.1, T0(i("h1", 1)) - 0.12, "noite", null, "balao", { kid: { pose: ["cima", "cima"], exp: { surpresa: 1, sorriso: 1 }, bolha: 0, drip: 0.2, voa: 1 } });
refrao(1);
// ------- verso 2
tm(T0(i("w1")) - 0.1, T0(i("w2")) - 0.1, "raios", "roxo", "extremo", { kid: { pose: ["baixo", "baixo"], exp: { cansado: 1, olharX: 0.4 }, bolha: 0.2, drip: 0.3 } });
tm(T0(i("w2")) - 0.1, T0(i("w3")) - 0.08, "raios", "verde", "medio", { kid: { pose: ["zumbi", "zumbi"], exp: { cansado: 1, pal: 0.25, abreMin: 0.4 }, bolha: 0.3, drip: 0.6, zumbi: 1 }, cor: [0.8, 1.05, 0.8] });
tm(T0(i("w3")) - 0.08, T0(i("a0", 1)) - 0.06, "quarto", null, "closeD", { mae: { pose: ["mostra", "quadril"], exp: { bravo: 1 }, prop: ["prova", "bD", V(0, -0.1, 0.05), V(0, 0, 0)] } });
tm(T0(i("a0", 1)) - 0.06, T0(i("w5")) - 0.06, "quarto", null, "close", { kid: { pose: ["abre", "abre"], exp: { pal: 0.9 }, bolha: 0, drip: 0.8, espirro: 1 }, tremor: 1.5, rgb: 1.4, splat: 1 });
tm(T0(i("w5")) - 0.06, T0(i("w6")) - 0.1, "quarto", null, "close", { mae: { pose: ["baixo", "baixo"], exp: { pal: 0.55, meleca: 1 } } });
tm(T0(i("w6")) - 0.1, T0(i("w7")) - 0.08, "raios", "amarelo", "baixo", { kid: { pose: ["reza", "reza"], exp: { triste: 1, choro: 0.4, surpresa: 0.3 }, bolha: 0.3, drip: 0.6 } });
tm(T0(i("w7")) - 0.08, T0(i("w8")) - 0.08, "quarto", null, "closeE", { mae: { pose: ["quadril", "abre"], exp: { sobeE: 1, ladoBoca: -1 }, inclina: 1 } });
tm(T0(i("w8")) - 0.08, T0(i("w9")) - 0.1, "raios", "verdeagua", "cima", { kid: { pose: ["cima", "cima"], exp: { surpresa: 1 }, bolha: 0.4, drip: (t, k) => 0.6 + 0.9 * k, pula: 1 }, rgb: 0.8 });
tm(T0(i("w9")) - 0.1, T0(i("f1")) - 0.12, "mar", null, "mar", { kid: { pose: ["nadarA", "nadarB"], exp: { sorriso: 1 }, bolha: 0.3, drip: 0.2, nada: 1 } });
// ------- final
tm(T0(i("f1")) - 0.12, T0(i("f2")) - 0.08, "raios", "amarelo", "cima", { kid: { pose: ["dancaA", "dancaB"], exp: { sorriso: 1, limpo: 1 }, bolha: 0, drip: 0, pula: 1, danca: 1 } });
tm(T0(i("f2")) - 0.08, T0(i("f3")) - 0.06, "quarto", null, "closeD", { mae: { pose: ["quadril", "quadril"], exp: { pal: 0.55, palD: 0.2, sobeD: 1, ladoBoca: 1 } } });
tm(T0(i("f3")) - 0.06, T0(i("f4")) - 0.06, "quarto", null, "medio", { kid: { pose: ["joia", "quadril"], exp: { sorriso: 1, limpo: 1 }, bolha: 0, drip: 0 } });
tm(T0(i("f4")) - 0.06, T0(i("f5")) - 0.1, "quarto", null, "close", { kid: { pose: ["abre", "abre"], exp: { pal: 0.95, limpo: 1 }, bolha: 0, drip: 1.0, espirro: 1 }, tremor: 2, rgb: 2, splat: 1 });
tm(T0(i("f5")) - 0.1, D.dur + 1, "quarto", null, "close", { mae: { pose: ["baixo", "baixo"], exp: { pal: 0.6, meleca: 1.3 } }, fim: 1 });

// ================= LOOP POR TEMPO
let setAtual = null;
function mostraSet(nome) { if (setAtual === nome) return; setAtual = nome; for (const k in sets) sets[k].visible = k === nome; raios.visible = nome === "raios"; scene.background = new THREE.Color(fundos[nome]); }
function posePersonagem(P, cfg, t, k, ehK) {
  P.root.visible = true; P.root.position.set(0, 0, 0); P.root.rotation.set(0, 0, 0); P.corpo.rotation.set(0, 0, 0); P.corpo.position.set(0, 0, 0);
  const bt = t / BEAT, fase = bt % 1;
  P.quadril.position.y = 0.42 - Math.pow(Math.sin(Math.PI * fase), 2) * 0.03;
  P.tronco.rotation.set(0, Math.sin(t * Math.PI / BEAT / 2) * 0.15, Math.sin(t * Math.PI / BEAT) * 0.04);
  P.pescoco.rotation.set(0.1 * Math.pow(1 - fase, 3) - 0.03, 0, Math.sin(t * Math.PI / BEAT / 2) * 0.07);
  P.pernas.forEach((p) => { p.rotation.set(0, 0, 0); });
  if (cfg.pula) P.root.position.y = Math.abs(Math.sin(Math.PI * bt)) * 0.15;
  if (cfg.inclina) P.pescoco.rotation.z = 0.3;
  if (cfg.deitado) { P.corpo.rotation.x = -Math.PI / 2; P.corpo.position.set(0, 0.2, 0.75); P.tronco.rotation.z = Math.sin(t * 9) * 0.08; }
  if (cfg.ajoelha) { P.pernas.forEach((p) => (p.rotation.x = 1.3)); P.root.position.y = -0.2; }
  if (cfg.zumbi) { P.root.position.z = lerp(-0.4, 0.5, k); P.pernas[0].rotation.x = Math.sin(t * 5) * 0.4; P.pernas[1].rotation.x = -Math.sin(t * 5) * 0.4; P.pescoco.rotation.set(0.25, 0, 0.25); }
  if (cfg.nada) { P.corpo.rotation.x = -1.1; P.root.position.y = -0.55 + Math.sin(t * 3) * 0.05; P.pescoco.rotation.x = 0.9; }
  if (cfg.voa) { P.root.position.y = lerp(-1.6, 1.0, ease(k)) - 2.0; P.pernas[0].rotation.x = Math.sin(t * 7) * 0.6; P.pernas[1].rotation.x = -Math.sin(t * 7) * 0.6; }
  // braços: alterna entre as duas poses no ritmo
  const [pa, pb] = cfg.pose || ["baixo", "baixo"];
  let kk; if (cfg.danca || cfg.nada || cfg.alterna) kk = (Math.sin(Math.PI * bt) + 1) / 2; else kk = clamp((k - 0.45) * 4);
  if (cfg.nada) { aplicaBraco(P.bD, pa, pb, kk); aplicaBraco(P.bE, pb, pa, kk); }
  else { aplicaBraco(P.bD, pa, pb, ease(kk)); aplicaBraco(P.bE, cfg.poseE || pa, cfg.poseE ? cfg.poseE : pb, ease(kk)); }
  if (cfg.pose && cfg.pose[0] === "peito") aplicaBraco(P.bE, "baixo", "baixo", 0);
  if (cfg.pose && (cfg.pose[0] === "segura" || cfg.pose[0] === "mostra") && ehK === false) aplicaBraco(P.bE, cfg.pose[1], cfg.pose[1], 1);
  if (cfg.manga) { aplicaBraco(P.bE, "manga", "manga", 1); aplicaBraco(P.bD, "abre", "abre", 0); P.root.rotation.y = 0.15 * Math.sin(t * 6); }
  // pop de entrada (squash & stretch)
  const pop = clamp(k * 6); const sq = 1 + 0.12 * Math.sin(pop * Math.PI) * (1 - pop);
  P.corpo.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
}
function seek(t) {
  const sh = tomadas.find((s) => t >= s.t0 && t < s.t1) || tomadas[tomadas.length - 1];
  const k = clamp((t - sh.t0) / (sh.t1 - sh.t0)); const f = sh.f;
  mostraSet(sh.set);
  if (sh.set === "raios") { const p = PALETAS[sh.pal] || PALETAS.roxo; raiosMat.uniforms.c1.value.set(p[0]); raiosMat.uniforms.c2.value.set(p[1]); raiosMat.uniforms.c3.value.set(p[2]); raiosMat.uniforms.t.value = t; }
  soltarProps(); kid.root.visible = false; mae.root.visible = false; kid.mancha.visible = false; bolha.visible = false;
  const fala = (q) => { const fr = Math.min(Math.floor(t * 30), D.bocaK.length - 1); const a = (q === "K" ? D.bocaK : D.bocaM); return Math.sqrt(clamp((a[fr] * 0.6 + (a[fr + 1] || 0) * 0.4) * 1.1)); };
  const piscar = ((t + 0.4) % 3.1) < 0.12 ? 1 : 0;
  let alvoP = null;
  if (f.kid) {
    const c = f.kid; posePersonagem(kid, c, t, k, true); alvoP = kid;
    const ex = { t, abre: Math.max(fala("K"), c.exp.abreMin || 0), olharX: c.exp.olharX ?? Math.sin(t * 0.8) * 0.2, olharY: c.exp.olharY ?? 0, piscar: c.exp.espiral ? 0 : piscar, ...c.exp };
    if (c.espirro) { const e = clamp((t - sh.t0) / 0.18); ex.abre = e < 1 ? 0.2 : 1; ex.pal = e < 1 ? 0.95 : 0.9; ex.espiral = false; }
    rostoKid(ex);
    const bs = typeof c.bolha === "function" ? c.bolha(t, k) : c.bolha, dr = typeof c.drip === "function" ? c.drip(t, k) : c.drip;
    meleca(t, bs, dr);
    if (c.mancha) kid.mancha.visible = true;
    if (c.prop) segurar(c.prop[0], kid, c.prop[1], c.prop[2]);
    if (c.termo) { const p = props.termometro; kid.cabeca.add(p); p.visible = true; p.position.copy(kid.noRosto(600, 830, kid.R * 1.02)); p.rotation.set(0.1, 0.5, 0); }
    if (c.nada) { props.boia.visible = true; props.boia.position.set(0, 0.0 + Math.sin(t * 3) * 0.05, 0.1); }
  }
  if (f.mae) {
    const c = f.mae; posePersonagem(mae, c, t, k, false); alvoP = mae;
    rostoMae({ t, abre: fala("M"), olharX: Math.sin(t * 0.6) * 0.2, olharY: 0, piscar, ...c.exp });
    if (c.prop) segurar(c.prop[0], mae, c.prop[1], c.prop[2], c.prop[3] || V(0, 0, 0));
    if (props.caneca.visible) vapor.forEach((v, j) => { const q = (t * 0.8 + j / 3) % 1; v.position.set(Math.sin(q * 6 + j) * 0.03, 0.1 + q * 0.25, 0); v.scale.setScalar(0.6 + q); v.material.opacity = 0.7 * (1 - q); });
  }
  // cenários animados
  if (sh.set === "portao") chuva.forEach((m) => { const [x, y, z, v] = m.userData.b; m.position.set(x, ((y - t * v) % 6 + 6) % 6, z); });
  if (sh.set === "mar") { const p = marGeo.attributes.position.array; for (let j = 0; j < p.length; j += 3) { const x = marBase[j], z = marBase[j + 2]; p[j + 1] = Math.sin(x * 0.9 + t * 2) * 0.08 + Math.cos(z * 1.1 + t * 1.6) * 0.08; } marGeo.attributes.position.needsUpdate = true; marGeo.computeVertexNormals(); }
  if (f.kid && f.kid.voa) { const b = props.balao; b.visible = true; b.position.copy(kid.root.position).add(V(0, 2.55, 0)); b.scale.setScalar(0.9 + 0.03 * Math.sin(t * 8)); fogoB.scale.y = 1 + 0.3 * Math.sin(t * 20); }
  // câmera
  const base = sh.cam === "balao" ? { p0: V(0.6, -0.6, 3.6), p1: V(0.2, 0.6, 3.2), a: V(0, 0.4, 0), fov: 60 } : sh.cam === "mar" ? { p0: V(1.6, 1.4, 2.6), p1: V(0.4, 2.6, 2.4), a: V(0, 0.2, 0), fov: 60 } : CAM[sh.cam];
  const ke = easeOut(k);
  let pos = base.p0.clone().lerp(base.p1, ke), alvo = base.a.clone();
  if (f.kid && f.kid.voa) alvo.y = kid.root.position.y + 1.6;
  if (f.kid && f.kid.alterna) pos.x += (Math.floor(t / BEAT) % 2 ? 0.35 : -0.35);
  const tre = (f.tremor || 0) * Math.max(0, 1 - (t - sh.t0) / 0.6) + (f.tremor ? 0.15 * f.tremor : 0);
  pos.x += Math.sin(t * 93) * 0.02 * tre; pos.y += Math.cos(t * 71) * 0.02 * tre;
  camera.position.copy(pos); camera.lookAt(alvo);
  // soco de zoom no corte
  const z = Math.max(0, 1 - (t - sh.t0) / 0.18); camera.fov = base.fov + z * 9; camera.updateProjectionMatrix();
  sol.position.copy(V(-3, 7, 5)); sol.target.position.set(0, 0, 0);
  // luz de sirene
  sirene.intensity = f.sirene ? 6 : 0; sirene.color.set(Math.floor(t * 4) % 2 ? 0xff2030 : 0x2050ff);
  // pós
  const hitRGB = (f.rgb || 0) * Math.max(0, 1 - (t - sh.t0) / 0.35);
  posMat.uniforms.rgb.value = 0.004 + hitRGB * 0.03 + (f.sirene ? 0.01 : 0); posMat.uniforms.t.value = t;
  posMat.uniforms.k.value = sh.cam === "cima" || sh.cam === "baixo" || sh.cam === "deitado" ? 0.42 : 0.26;
  const cr = f.cor || [1, 1, 1]; let fl = 1; if (f.raio) { const q = (t - sh.t0) % 0.9; fl = q < 0.08 ? 2.2 : 1; }
  posMat.uniforms.cor.value.set(cr[0] * fl, cr[1] * fl, cr[2] * fl);
  // sobreposições
  tituloEl.style.opacity = f.titulo ? clamp(t / 0.15) : 0; tituloEl.style.transform = `scale(${0.85 + 0.15 * backOut(clamp(t / 0.3))}) rotate(-2deg)`;
  if (f.splat) { const q = clamp((t - sh.t0 - 0.2) / 0.08); splatEl.style.opacity = q * clamp(1 - (t - sh.t0 - 0.9) / 0.4); splatEl.style.transform = `scale(${0.6 + 0.4 * backOut(q)}) translateY(${(t - sh.t0) * 40}px)`; } else splatEl.style.opacity = 0;
  flashEl.style.opacity = Math.max(0, 1 - (t - sh.t0) / 0.07) * 0.35;
  fadeEl.style.opacity = f.fim ? clamp((t - (D.dur - 1.0)) / 0.8) : 0;
  legendas(t);
  renderer.setRenderTarget(rt); renderer.render(scene, camera);
  renderer.setRenderTarget(null); renderer.render(posScene, posCam);
}
window.__seek = async (t) => { seek(t); await new Promise((r) => requestAnimationFrame(() => r())); };
await document.fonts.load("112px Anton");
seek(0.5);
window.__hf = { buildReady: { cena: Promise.resolve(true) } };
window.TOMADAS = tomadas.map((s) => [s.t0.toFixed(2), s.t1.toFixed(2), s.set, s.cam]);
