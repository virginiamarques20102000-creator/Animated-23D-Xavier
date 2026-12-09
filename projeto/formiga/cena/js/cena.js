// Formiga — POV. 60 s, 9:16, desenhado em 1440x2560 (pixel ratio da página). Unidade = milímetro.
// Contrato: criarCena(canvas, tempo) -> { quadro(t) } ; cada quadro é determinístico (nada depende do relógio).
// Gerado por: cat src/a_mundo.js src/b_formigas.js src/c_camera.js src/d_quadro.js > cena.js
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { carregaMalha } from "./malha.js";

// ---------- utilidades ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const janela = (a, b, c, d, x) => smooth(a, b, x) * (1 - smooth(c, d, x));
const expoOut = (k) => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * k));
const inOutExpo = (k) => (k <= 0 ? 0 : k >= 1 ? 1 : k < 0.5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2);
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const n1 = (x) => { const i = Math.floor(x), f = x - i, h = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }; const u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u) * 2 - 1; };
const ruido = (t, s) => n1(t * s) * 0.6 + n1(t * s * 2.13 + 7.1) * 0.3 + n1(t * s * 4.7 + 3.3) * 0.1;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const D = Math.PI / 180;
function canvasTex(w, h, desenhar, srgb = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; desenhar(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const texBrilho = canvasTex(128, 128, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.35, "rgba(255,255,255,0.45)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, w, w); });
const RUIDO_GLSL = `
  float hash3(vec3 p){ p=fract(p*0.3183099+.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float noise3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
    return mix(mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z); }
  float fbm3(vec3 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*noise3(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=.5; } return s/.97; }`;

// ---------- geografia do jardim (mm) ----------
const TZ = -128;                                   // borda da toalha (z menor = em cima da toalha)
const trilhaX = (z) => 5 * Math.sin(z * 0.025) - 0.04 * Math.max(0, -z - 60);
const naToalha = (x, z) => z < TZ && z > -900 && Math.abs(x) < 450;
const altToalha = (x, z) => 0.9 + 0.35 * Math.sin(x * 0.021 + 1.0) * Math.sin(z * 0.017 + 0.4) * smooth(TZ, TZ - 30, z);
function altTerra(x, z) {
  const r = Math.hypot(x, z);
  let h = 13 * Math.exp(-((r / 25) ** 2)) - 7 * Math.exp(-((r / 4.6) ** 2));
  h += 0.3 * Math.sin(x * 0.11 + z * 0.07) * Math.sin(z * 0.13 - x * 0.05) + 0.12 * Math.sin(x * 0.53 + 1) * Math.sin(z * 0.47);
  return h;
}
const altSolo = (x, z) => (naToalha(x, z) ? Math.max(altTerra(x, z), altToalha(x, z)) : altTerra(x, z));
const BISC = V(-30, 0, -172); BISC.y = altToalha(BISC.x, BISC.z);   // biscoito
const R_BISC = 25;
const CO = V(0, -3000, 0);
const RIO_PTS = [[98, -200], [70, -160], [44, -146], [36, -132], [30, -110], [26, -78], [18, -52], [10, -36]].flatMap((p, i, a) => i ? Array.from({ length: 8 }, (_, k) => [lerp(a[i - 1][0], p[0], k / 8), lerp(a[i - 1][1], p[1], k / 8)]) : []);                          // origem da câmara do formigueiro

// ---------- montagem ----------
export async function criarCena(canvas, T) {
  const DUR = T.dur, PR = window.devicePixelRatio || 1, W = 1080, H = 1920;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(PR); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(78, W / H, 0.08, 9000); scene.add(camera);

  // ---------- texturas ----------
  const tl = new THREE.TextureLoader();
  const carrega = async (n, srgb, rep = true) => { const t = await tl.loadAsync(`assets/tex/${n}`); if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  async function pbr(nome, { rep = 1, rug = 1, ns = 1, cor = "#ffffff", semR = false, ext = "jpg" } = {}) {
    const [map, normalMap, roughnessMap] = await Promise.all([carrega(`${nome}.${ext}`, true), carrega(nome + "_n.png", false), semR ? null : carrega(nome + "_r.jpg", false)]);
    for (const t of [map, normalMap, roughnessMap]) if (t) t.repeat.set(rep, rep);
    return new THREE.MeshStandardMaterial({ map, normalMap, roughnessMap, roughness: rug, color: cor, normalScale: new THREE.Vector2(ns, ns) });
  }
  const M = {};
  [M.terra, M.barro, M.toalha, M.biscoito, M.creme] = await Promise.all([
    pbr("terra", { rep: 1, ns: 1.0 }), pbr("barro", { rep: 1, ns: 0.8 }), pbr("toalha", { rep: 1, ns: 0.8 }), pbr("biscoito", { ns: 1.2 }), pbr("creme", { ns: 0.6 })]);
  const texFolha = await carrega("folha.png", true, false), texFolhaN = await carrega("folha_n.png", false, false);
  const texPetala = await carrega("petala.png", true, false), texPetalaN = await carrega("petala_n.png", false, false);
  const texGrama = await carrega("grama.jpg", true, false), texGramaN = await carrega("grama_n.png", false, false);
  const std = (cor, rug = 0.6, metal = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, metalness: metal, ...extra });
  const sombras = (o, cast = true, rec = true) => { o.traverse((m) => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = rec; } }); return o; };
  // UV planar por posição do mundo (textura em escala real: rep = mm por repetição)
  function uvPlanar(g, mmPorRep, eixo = "xz") {
    const p = g.attributes.position, uv = new Float32Array(p.count * 2);
    for (let i = 0; i < p.count; i++) { const a = eixo === "xz" ? p.getX(i) : p.getX(i), b = eixo === "xz" ? p.getZ(i) : p.getY(i); uv[i * 2] = a / mmPorRep; uv[i * 2 + 1] = -b / mmPorRep; }
    g.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); return g;
  }

  // ---------- céu (domo) e ambiente ----------
  const ceuMat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uSol: { value: V(0.45, 0.62, -0.64).normalize() }, uT: { value: 0 } },
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `${RUIDO_GLSL} varying vec3 vD; uniform vec3 uSol; uniform float uT;
      void main(){ vec3 d=normalize(vD); float h=d.y;
        vec3 zen=vec3(0.10,0.34,0.95), hor=vec3(0.62,0.82,1.0), chao=vec3(0.26,0.2,0.13);
        vec3 c = mix(hor, zen, pow(clamp(h,0.,1.),0.55));
        float s=max(dot(d,uSol),0.); c += vec3(1.0,0.85,0.6)*(pow(s,8.)*0.35 + pow(s,180.)*6.0 + pow(s,3000.)*60.);
        // nuvens fofas
        if(h>0.){ vec2 p = d.xz/(h+0.12)*1.3 + vec2(uT*0.004,0.); float n = fbm3(vec3(p*1.6, 0.3));
          float nv = smoothstep(0.52,0.78,n)*smoothstep(0.0,0.25,h); c = mix(c, vec3(1.0,0.99,0.97)*(0.92+0.25*s), nv*0.9); }
        c = mix(c, chao, smoothstep(0.02,-0.08,h));
        gl_FragColor = vec4(c*1.15,1.); }`,
  });
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(8000, 48, 24), ceuMat); ceu.renderOrder = -10; scene.add(ceu);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envCena = new THREE.Scene(); envCena.add(new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), ceuMat));
  const envExterno = pmrem.fromScene(envCena, 0, 0.1, 500).texture;
  scene.environment = envExterno;

  // luzes
  const hemi = new THREE.HemisphereLight("#cfe6ff", "#7a5e3e", 0.45); scene.add(hemi);
  const sol = new THREE.DirectionalLight("#fff1dc", 3.4); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  scene.add(sol); scene.add(sol.target);
  const DIR_SOL = V(0.45, 0.62, -0.64).normalize();
  function solEm(c, raio) {   // sombra centrada perto da câmera
    sol.position.copy(c).addScaledVector(DIR_SOL, 600); sol.target.position.copy(c);
    const s = sol.shadow.camera; s.left = -raio; s.right = raio; s.top = raio; s.bottom = -raio; s.near = 1; s.far = 1400; s.updateProjectionMatrix();
  }

  const externo = new THREE.Group(); scene.add(externo);     // tudo do jardim
  const camara = new THREE.Group(); camara.position.copy(CO); scene.add(camara);

  // ---------- chão do jardim ----------
  {
    const g = new THREE.PlaneGeometry(1000, 1000, 500, 500); g.rotateX(-Math.PI / 2);
    const p = g.attributes.position, cor = new Float32Array(p.count * 3);
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i); p.setY(i, altTerra(x, z));
      const r = Math.hypot(x, z); const buraco = Math.exp(-((r / 3.6) ** 2)); const k = 1 - 0.92 * buraco;
      const umid = 0.85 + 0.15 * Math.sin(x * 0.05) * Math.sin(z * 0.04);
      cor[i * 3] = k * umid; cor[i * 3 + 1] = k * umid; cor[i * 3 + 2] = k * umid;
    }
    g.setAttribute("color", new THREE.BufferAttribute(cor, 3)); g.computeVertexNormals(); uvPlanar(g, 60);
    const m = M.terra.clone(); m.vertexColors = true;
    const chao = new THREE.Mesh(g, m); chao.receiveShadow = true; externo.add(chao);
    const g2 = new THREE.RingGeometry(480, 7000, 64, 1); g2.rotateX(-Math.PI / 2); uvPlanar(g2, 60);
    const longe = new THREE.Mesh(g2, M.terra); longe.position.y = -0.3; longe.receiveShadow = true; externo.add(longe);
  }

  // ---------- toalha de piquenique ----------
  {
    const g = new THREE.PlaneGeometry(900, 780, 300, 260); g.rotateX(-Math.PI / 2); g.translate(0, 0, TZ - 390);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, altToalha(x, z)); }
    // barra: a borda dobra até o chão
    for (let i = 0; i < p.count; i++) { const z = p.getZ(i); if (z > TZ - 1.5) p.setY(i, lerp(p.getY(i), altTerra(p.getX(i), z) - 0.2, clamp((z - (TZ - 1.5)) / 1.5))); }
    g.computeVertexNormals(); uvPlanar(g, 40);
    const toalha = new THREE.Mesh(g, M.toalha); toalha.receiveShadow = true; externo.add(toalha);
    // franja de fios soltos na borda
    const fg = new THREE.CylinderGeometry(0.08, 0.05, 1, 4, 1); fg.translate(0, 0.5, 0);
    const N = 900, fr = new THREE.InstancedMesh(fg, std("#f2e9e0", 0.9), N), r = rng(31), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    for (let i = 0; i < N; i++) {
      const x = -450 + 900 * i / N + r() * 0.8, z = TZ + 0.2;
      q.setFromEuler(new THREE.Euler(Math.PI / 2 - 0.3 + r() * 0.6, r() - 0.5, r() * 0.4 - 0.2));
      m4.compose(V(x, altTerra(x, z) + 0.3, z), q, V(1, 1.2 + r() * 2.5, 1)); fr.setMatrixAt(i, m4);
      fr.setColorAt(i, new THREE.Color(Math.floor(x / 20) % 2 ? "#e8e0d6" : "#d2353a"));
    }
    externo.add(fr);
  }

  // ---------- grama (lâminas instanciadas, balançando no vento) ----------
  const uVento = { value: 0 };
  {
    const g = new THREE.PlaneGeometry(1, 1, 1, 10); g.translate(0, 0.5, 0);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) * (1 - 0.92 * Math.pow(y, 1.6))); }
    const mat = new THREE.MeshStandardMaterial({ map: texGrama, normalMap: texGramaN, roughness: 0.55, side: THREE.DoubleSide });
    mat.onBeforeCompile = (s) => {
      s.uniforms.uVento = uVento;
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform float uVento; attribute vec2 aCurva;")
        .replace("#include <begin_vertex>", `#include <begin_vertex>
          float yy = position.y; float fase = aCurva.y;
          transformed.z += aCurva.x * yy * yy + (sin(uVento*1.7 + fase) * 0.05 + sin(uVento*3.1 + fase*2.3)*0.02) * yy * yy;
          transformed.x += sin(uVento*1.3 + fase*1.7) * 0.025 * yy * yy;`);
      // luz atravessando a folha (contraluz)
      s.fragmentShader = s.fragmentShader.replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * vec3(0.10,0.16,0.02);");
    };
    const N = 46000, gr = new THREE.InstancedMesh(g, mat, N), r = rng(7), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), curva = new Float32Array(N * 2);
    let n = 0;
    while (n < N) {
      const x = (r() - 0.5) * 900, z = -120 + r() * 560;
      const dt = x - trilhaX(z); if (z < -18 && z > -132 && dt > -9 - 5 * r() && dt < 17 + 5 * r()) continue;
      const rm = Math.hypot(x, z); if (rm < 36 + r() * 10) continue;
      if (z < -25 && z > -140 && RIO_PTS.some(([a, b]) => (x - a) ** 2 + (z - b) ** 2 < 15 * 15)) continue;
      if (r() < 0.5 && Math.hypot(x, z) > 420) continue;
      const h = 35 + r() * 95 + (rm > 200 ? 40 * r() : 0), w = 2.4 + r() * 3.2;
      q.setFromEuler(new THREE.Euler(0, r() * Math.PI * 2, 0));
      m4.compose(V(x, altTerra(x, z) - 0.5, z), q, V(w, h, h)); gr.setMatrixAt(n, m4);
      const c = new THREE.Color().setHSL(0.24 + r() * 0.08, 0.55 + r() * 0.3, 0.32 + r() * 0.2); gr.setColorAt(n, c);
      curva[n * 2] = 0.1 + r() * 0.35; curva[n * 2 + 1] = r() * 6.28; n++;
    }
    g.setAttribute("aCurva", new THREE.InstancedBufferAttribute(curva, 2));
    gr.castShadow = true; gr.receiveShadow = true; gr.frustumCulled = false; externo.add(gr);
  }

  // ---------- pedrinhas, grãos de areia e folhas secas ----------
  {
    const gp = new THREE.IcosahedronGeometry(1, 3), p = gp.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); const k = 1 + 0.18 * n1(v.x * 2.3 + 5) + 0.12 * n1(v.y * 3.1 + 2) + 0.1 * n1(v.z * 2.7 + 9); v.multiplyScalar(k); v.y *= 0.7; p.setXYZ(i, v.x, v.y, v.z); }
    gp.computeVertexNormals();
    const cores = ["#b9a48a", "#8d8077", "#d8c7b4", "#a87b5f", "#6f6a66", "#c9b28f", "#e2d6cc", "#9c8f86"];
    const matPedra = M.terra.clone(); matPedra.map = M.terra.map.clone(); matPedra.map.repeat.set(0.15, 0.15); matPedra.normalMap = M.terra.normalMap.clone(); matPedra.normalMap.repeat.set(0.15, 0.15); matPedra.color.set("#ffffff");
    const N = 700, pd = new THREE.InstancedMesh(gp, matPedra, N), r = rng(13), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    for (let i = 0; i < N; i++) {
      let x, z; do { x = (r() - 0.5) * 700; z = -125 + r() * 500; } while (Math.abs(x - trilhaX(z)) < 4 && z < -15);
      const s = r() < 0.85 ? 0.4 + r() * 1.6 : 3 + r() * 8;
      q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6)); m4.compose(V(x, altTerra(x, z) + s * 0.25, z), q, V(s, s, s)); pd.setMatrixAt(i, m4);
      pd.setColorAt(i, new THREE.Color(cores[Math.floor(r() * cores.length)]));
    }
    sombras(pd); externo.add(pd);
    // grãos miúdos perto da trilha e do formigueiro
    const gg = new THREE.IcosahedronGeometry(1, 1);
    const NG = 6000, gs = new THREE.InstancedMesh(gg, std("#ffffff", 0.7), NG);
    for (let i = 0; i < NG; i++) {
      const zz = -128 + r() * 140, base = r() < 0.4 ? V(0, 0, 0) : V(trilhaX(zz), 0, zz);
      const a = r() * 6.28, d = r() < 0.4 ? r() * 45 : r() * 16; const x = base.x + Math.cos(a) * d, z = base.z + Math.sin(a) * d;
      if (naToalha(x, z)) { i--; continue; }
      const s = 0.08 + r() * r() * 0.4;
      q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6)); m4.compose(V(x, altTerra(x, z) + s * 0.3, z), q, V(s, s * 0.8, s)); gs.setMatrixAt(i, m4);
      gs.setColorAt(i, new THREE.Color(cores[Math.floor(r() * cores.length)]).multiplyScalar(0.8 + r() * 0.4));
    }
    gs.receiveShadow = true; gs.castShadow = true; externo.add(gs);
  }

  // ---------- flores gigantes (vistas da altura de uma formiga) ----------
  const flores = new THREE.Group(); externo.add(flores);
  function petalaGeo(L, Wd, concha) {
    const g = new THREE.PlaneGeometry(Wd, L, 6, 10); g.translate(0, L / 2, 0); const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, concha * (y / L) ** 2 * L * 0.5 - 0.12 * Math.abs(x) ** 1.5 * 0); p.setZ(i, p.getZ(i) + (x / Wd) ** 2 * Wd * 0.25); }
    // base da pétala fica em v=1 na textura (ponta estreita): inverte v
    const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
    g.computeVertexNormals(); return g;
  }
  function flor(pos, alt, tipo, rot = 0, incl = 0.1) {
    const f = new THREE.Group(); f.position.copy(pos); f.position.y = altTerra(pos.x, pos.z); f.rotation.y = rot;
    const topo = V(Math.sin(incl) * alt * 0.25, alt, 0);
    const caule = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0, -2, 0), V(topo.x * 0.2, alt * 0.4, 0), V(topo.x * 0.7, alt * 0.8, 0), topo]), 24, tipo.caule || 1.6, 10);
    f.add(new THREE.Mesh(caule, std("#4f9a2e", 0.5)));
    // folha no caule
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 40, 4, 8), new THREE.MeshStandardMaterial({ map: texFolha, normalMap: texFolhaN, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.5 }));
    fl.geometry.translate(0, 20, 0); fl.position.set(topo.x * 0.15, alt * 0.3, 0); fl.rotation.set(0.2, rot * 2, -1.0); f.add(fl);
    const cab = new THREE.Group(); cab.position.copy(topo); cab.rotation.set(tipo.olha || -0.25, 0, incl); f.add(cab);
    const mp = new THREE.MeshStandardMaterial({ map: texPetala, normalMap: texPetalaN, color: tipo.cor, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.55 });
    mp.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * 0.22;"); };
    const gp = petalaGeo(tipo.L, tipo.W, tipo.concha || 0.3);
    for (let i = 0; i < tipo.n; i++) {
      const pe = new THREE.Mesh(gp, mp); const a = (i / tipo.n) * Math.PI * 2 + (i % 2) * 0.08;
      pe.rotation.set(0, a, 0, "YXZ"); pe.rotateX(-Math.PI / 2 + (tipo.abre || 0.25) + (i % 3) * 0.04); cab.add(pe);
    }
    const miolo = new THREE.Mesh(new THREE.SphereGeometry(tipo.miolo, 32, 16), std(tipo.corMiolo, 0.85));
    miolo.scale.y = 0.45; cab.add(miolo);
    // pontinhos de pólen no miolo
    const pg = new THREE.SphereGeometry(0.6, 6, 4), np = 120, pol = new THREE.InstancedMesh(pg, std(tipo.corPolen || "#ffb21a", 0.7), np), r = rng(Math.floor(pos.x * 7 + pos.z)), m4 = new THREE.Matrix4();
    for (let i = 0; i < np; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * tipo.miolo * 0.9; m4.makeTranslation(Math.cos(a) * d, tipo.miolo * 0.45 * Math.sqrt(1 - (d / tipo.miolo) ** 2), Math.sin(a) * d); pol.setMatrixAt(i, m4); }
    cab.add(pol);
    sombras(f); flores.add(f); return f;
  }
  const TIPOS = {
    margarida: { cor: "#ffffff", L: 30, W: 7, n: 22, miolo: 9, corMiolo: "#ffbf1f", abre: 0.15 },
    papoula: { cor: "#ff2a1d", L: 34, W: 30, n: 5, miolo: 6, corMiolo: "#2a1a24", corPolen: "#1a1024", abre: 0.75, concha: 0.8 },
    cosmos: { cor: "#ff5fb8", L: 30, W: 14, n: 8, miolo: 6, corMiolo: "#ffd02a", abre: 0.2 },
    azul: { cor: "#4f63ff", L: 22, W: 6, n: 16, miolo: 5, corMiolo: "#2b2a8f", corPolen: "#6b5cff", abre: 0.35 },
    amarela: { cor: "#ffd51a", L: 26, W: 9, n: 14, miolo: 8, corMiolo: "#8a4a12", corPolen: "#5a2e0a", abre: 0.1 },
    laranja: { cor: "#ff8a1a", L: 24, W: 12, n: 10, miolo: 6, corMiolo: "#ffcf3a", abre: 0.3 },
  };
  {
    const r = rng(99), nomes = Object.keys(TIPOS);
    const fixas = [[-70, -60, "papoula", 150], [60, -95, "margarida", 130], [-40, 40, "cosmos", 170], [80, 10, "amarela", 140], [-110, -20, "azul", 110],
      [30, 70, "laranja", 160], [-20, -110, "margarida", 120], [120, -60, "papoula", 190], [-150, 60, "margarida", 210], [150, 80, "cosmos", 200], [10, 110, "azul", 130], [-60, 140, "amarela", 220]];
    for (const [x, z, t, h] of fixas) flor(V(x, 0, z), h, TIPOS[t], r() * 6.28, (r() - 0.5) * 0.4);
    for (let i = 0; i < 46; i++) {
      const a = r() * 6.28, d = 160 + r() * 380; const x = Math.cos(a) * d, z = 40 + Math.sin(a) * d; if (naToalha(x, z) || z < -110) { i--; continue; }
      flor(V(x, 0, z), 120 + r() * 220, TIPOS[nomes[Math.floor(r() * nomes.length)]], r() * 6.28, (r() - 0.5) * 0.5);
    }
  }

  // ---------- joaninha numa folha de grama, borboleta ----------
  const joaninha = new THREE.Mesh(await carregaMalha("joaninha"), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.05 }));
  joaninha.position.set(-14, altTerra(-14, -70) + 0.2, -70); joaninha.rotation.y = 1.2; sombras(joaninha); externo.add(joaninha);
  const borboleta = new THREE.Group(); externo.add(borboleta);
  const asaMat = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.4, transparent: true, map: canvasTex(256, 256, (g, w) => {
    g.clearRect(0, 0, w, w); g.beginPath(); g.moveTo(0, w * 0.5); g.bezierCurveTo(w * 0.3, -w * 0.1, w * 1.1, w * 0.05, w * 0.95, w * 0.45); g.bezierCurveTo(w * 0.9, w * 0.7, w * 0.6, w * 1.0, w * 0.35, w * 0.95); g.closePath();
    const gr = g.createRadialGradient(0, w * 0.5, 10, 0, w * 0.5, w); gr.addColorStop(0, "#0b1d6a"); gr.addColorStop(0.35, "#1f7bff"); gr.addColorStop(0.8, "#28e0ff"); gr.addColorStop(0.92, "#0a0a14"); g.fillStyle = gr; g.fill();
    g.fillStyle = "#ffffff"; for (const [x, y] of [[0.8, 0.35], [0.85, 0.5], [0.7, 0.75]]) { g.beginPath(); g.arc(x * w, y * w, 6, 0, 7); g.fill(); } }) });
  const asaE = new THREE.Mesh(new THREE.PlaneGeometry(34, 34).translate(17, 0, 0), asaMat), asaD = asaE.clone(); asaD.scale.x = -1;
  const corpoB = new THREE.Mesh(new THREE.CapsuleGeometry(1.5, 18, 4, 8), std("#151515", 0.5)); corpoB.rotation.x = Math.PI / 2;
  borboleta.add(asaE, asaD, corpoB); asaE.rotation.x = asaD.rotation.x = -Math.PI / 2;

  // ---------- formigueiro: monte com grãos maiores ----------
  {
    const gg = new THREE.IcosahedronGeometry(1, 1); const matPedraM = M.terra.clone(); matPedraM.map = M.terra.map.clone(); matPedraM.map.repeat.set(0.1, 0.1); const N = 3200, mg = new THREE.InstancedMesh(gg, matPedraM, N), r = rng(55), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    for (let i = 0; i < N; i++) {
      const a = r() * 6.28, d = 5 + Math.pow(r(), 0.7) * 38; const x = Math.cos(a) * d, z = Math.sin(a) * d; const s = 0.18 + r() * r() * 0.7;
      q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6)); m4.compose(V(x, altTerra(x, z) + s * 0.2, z), q, V(s, s * 0.7, s)); mg.setMatrixAt(i, m4);
      mg.setColorAt(i, new THREE.Color().setHSL(0.07 + r() * 0.03, 0.4 + r() * 0.2, 0.3 + r() * 0.3));
    }
    sombras(mg); externo.add(mg);
  }

  // ---------- piquenique: biscoito recheado, morango, copo, confeitos, açúcar ----------
  const piq = new THREE.Group(); externo.add(piq);
  const biscoito = new THREE.Group(); biscoito.position.copy(BISC); piq.add(biscoito);
  {
    const R = R_BISC;
    const prof = [V(0, 0, 0), V(R - 2, 0, 0), V(R - 0.4, 0.5, 0), V(R, 2.5, 0), V(R - 0.4, 4.5, 0), V(R - 2, 5, 0), V(0, 5, 0)].map((v) => new THREE.Vector2(v.x, v.y));
    const gl = new THREE.LatheGeometry(prof, 96); gl.computeVertexNormals();
    const lado = M.biscoito.clone(); lado.map = M.biscoito.map.clone(); lado.map.repeat.set(8, 0.3); lado.normalMap = M.biscoito.normalMap.clone(); lado.normalMap.repeat.set(8, 0.3); lado.roughnessMap = null; lado.roughness = 0.75;
    const topoG = new THREE.CircleGeometry(R - 1.9, 96); topoG.rotateX(-Math.PI / 2);
    for (const y of [0, 8.5]) {
      const d = new THREE.Mesh(gl, lado); d.position.y = y; biscoito.add(d);
      const tp = new THREE.Mesh(topoG, M.biscoito); tp.position.y = y + 5.02; biscoito.add(tp);
    }
    const cr = new THREE.Mesh(new THREE.CylinderGeometry(R - 1.6, R - 1.6, 3.6, 96, 2), M.creme); cr.position.y = 6.75; biscoito.add(cr);
    // farelos em volta
    const gf = new THREE.IcosahedronGeometry(1, 1); const N = 60, fa = new THREE.InstancedMesh(gf, std("#3d2012", 0.8), N), r = rng(8), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    for (let i = 0; i < N; i++) { const a = r() * 6.28, d = R + 2 + r() * 30; const s = 0.3 + r() * r() * 1.6; q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6)); m4.compose(V(Math.cos(a) * d, s * 0.4, Math.sin(a) * d), q, V(s, s * 0.7, s)); fa.setMatrixAt(i, m4); }
    biscoito.add(fa); sombras(biscoito);
  }
  // biscoito esmagado (aparece depois do pisão)
  const esmagado = new THREE.Group(); esmagado.position.copy(BISC); esmagado.visible = false; piq.add(esmagado);
  const pedacos = [];
  {
    const gf = new THREE.IcosahedronGeometry(1, 2), p = gf.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); v.multiplyScalar(1 + 0.3 * n1(v.x * 3 + 1) * n1(v.z * 3 + 4)); p.setXYZ(i, v.x, v.y * 0.6, v.z); } gf.computeVertexNormals();
    const r = rng(77);
    for (let i = 0; i < 70; i++) {
      const creme = r() < 0.25; const m = new THREE.Mesh(gf, creme ? M.creme : M.biscoito); const s = 1 + r() * r() * 7;
      m.scale.setScalar(s); const a = r() * 6.28, d = Math.sqrt(r()) * 34; m.userData = { fim: V(Math.cos(a) * d, s * 0.35, Math.sin(a) * d), rot: V(r() * 6, r() * 6, r() * 6), sobe: 8 + r() * 30 };
      m.castShadow = m.receiveShadow = true; esmagado.add(m); pedacos.push(m);
    }
  }
  // morango
  {
    const g = new THREE.SphereGeometry(1, 64, 48), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); const k = v.y < 0 ? 1 - 0.45 * (-v.y) ** 1.6 : 1; v.x *= k; v.z *= k; v.y *= 1.15; p.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals();
    const mo = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: "#e0141f", roughness: 0.25, clearcoat: 0.6, sheen: 0.3, sheenColor: new THREE.Color("#ff8a8a") }));
    mo.scale.setScalar(22); mo.rotation.set(1.3, 0.3, 0.2); const morango = new THREE.Group(); morango.position.set(-105, altToalha(-105, -235) + 14, -235); morango.add(mo);
    const sg = new THREE.SphereGeometry(0.06, 6, 4); sg.scale(1, 1.6, 1); const N = 260, se = new THREE.InstancedMesh(sg, std("#ffd84a", 0.5), N), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    for (let i = 0; i < N; i++) { const y = 1 - 2 * (i + 0.5) / N, rr = Math.sqrt(1 - y * y), a = i * 2.39996; const v = V(Math.cos(a) * rr, y, Math.sin(a) * rr); const k = v.y < 0 ? 1 - 0.45 * (-v.y) ** 1.6 : 1; v.x *= k; v.z *= k; v.y *= 1.15; q.setFromUnitVectors(V(0, 1, 0), v.clone().normalize()); m4.compose(v.multiplyScalar(1.0), q, V(1, 1, 1)); se.setMatrixAt(i, m4); }
    mo.add(se);
    for (let i = 0; i < 6; i++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(6, 14).translate(0, 7, 0), new THREE.MeshStandardMaterial({ map: texFolha, alphaTest: 0.5, side: THREE.DoubleSide, color: "#7fd04a" })); s.rotation.set(0, i, 0, "YXZ"); s.rotateX(-1.2); s.position.y = 1.0; s.scale.setScalar(1 / 22); mo.add(s); }
    sombras(morango); piq.add(morango);
  }
  // copo de refrigerante (deitado, derramado)
  const COPO = V(105, 0, -215);
  {
    const prof = [V(0, 0), V(32, 0), V(45, 110), V(46.5, 112), V(43.5, 112), V(30.5, 2), V(0, 2)].map((v) => new THREE.Vector2(v.x, v.y));
    const g = new THREE.LatheGeometry(prof, 80); g.computeVertexNormals();
    const copo = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: "#e8202c", roughness: 0.28, clearcoat: 0.8, side: THREE.DoubleSide }));
    copo.position.copy(COPO).setY(altToalha(COPO.x, COPO.z) + 38); copo.rotation.set(0, 0, 0); copo.rotation.z = Math.PI / 2 - 0.12; copo.rotation.y = 0.5;
    sombras(copo); piq.add(copo);
  }
  // confeitos coloridos (lentilhas de chocolate)
  {
    const g = new THREE.SphereGeometry(1, 32, 16); g.scale(1, 0.45, 1);
    const cores = ["#ff2b3a", "#ffd21a", "#2b7bff", "#26c24a", "#ff8a1a", "#9b4dff", "#ff5fb0"]; const r = rng(4);
    const pos = [[-75, -150], [-58, -138], [40, -150], [-10, -205], [70, -180], [-85, -190], [25, -240], [-45, -235], [92, -150], [-120, -160], [5, -275], [55, -265]];
    for (const [x, z] of pos) { const c = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: cores[Math.floor(r() * cores.length)], roughness: 0.15, clearcoat: 1, clearcoatRoughness: 0.05 })); c.scale.setScalar(6 + r() * 1.5); c.position.set(x, altToalha(x, z) + 2.6, z); c.rotation.set(r() * 0.3, r() * 6, r() * 0.3); sombras(c); piq.add(c); }
  }
  // cristais de açúcar derramados (destino da fila de formigas)
  const ACUCAR = V(42, 0, -165);
  {
    const g = new THREE.BoxGeometry(1, 1, 1); const N = 260, ac = new THREE.InstancedMesh(g, new THREE.MeshPhysicalMaterial({ color: "#ffffff", roughness: 0.1, transmission: 0, clearcoat: 1, transparent: true, opacity: 0.85 }), N), r = rng(66), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    for (let i = 0; i < N; i++) { const a = r() * 6.28, d = Math.pow(r(), 0.8) * 16; const x = ACUCAR.x + Math.cos(a) * d, z = ACUCAR.z + Math.sin(a) * d; const s = 0.4 + r() * 0.8; q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6)); m4.compose(V(x, altToalha(x, z) + s * 0.4 + (16 - d) * 0.15 * r(), z), q, V(s, s, s)); ac.setMatrixAt(i, m4); }
    sombras(ac); piq.add(ac);
  }

  // ---------- tênis da criança ----------
  const tenis = new THREE.Mesh(await carregaMalha("tenis"), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.55 }));
  sombras(tenis); tenis.visible = false; externo.add(tenis);

  // ---------- refrigerante: gota, poça, correnteza com a folha ----------
  const texOnda = (() => {
    const n = 256, d = new Uint8Array(n * n * 4), r = rng(3), h = new Float32Array(n * n);
    for (let k = 0; k < 40; k++) { const cx = r() * n, cy = r() * n, rr = 8 + r() * 30, a = r() - 0.5; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let dx = Math.abs(x - cx), dy = Math.abs(y - cy); dx = Math.min(dx, n - dx); dy = Math.min(dy, n - dy); h[y * n + x] += a * Math.exp(-(dx * dx + dy * dy) / (rr * rr)); } }
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const gx = h[y * n + (x + 1) % n] - h[y * n + (x + n - 1) % n], gy = h[((y + 1) % n) * n + x] - h[((y + n - 1) % n) * n + x]; const v = V(-gx * 6, -gy * 6, 1).normalize(); const i = (y * n + x) * 4; d[i] = (v.x * 0.5 + 0.5) * 255; d[i + 1] = (v.y * 0.5 + 0.5) * 255; d[i + 2] = (v.z * 0.5 + 0.5) * 255; d[i + 3] = 255; }
    const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t;
  })();
  const refriMat = new THREE.MeshPhysicalMaterial({ color: "#ff7a0a", roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.02, normalMap: texOnda, normalScale: new THREE.Vector2(0.6, 0.6), transparent: true, opacity: 0.86, emissive: "#ff5a00", emissiveIntensity: 0.18 });
  const gotaRefri = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 24), refriMat); gotaRefri.visible = false; externo.add(gotaRefri);
  const poca = new THREE.Mesh(new THREE.CircleGeometry(1, 64).rotateX(-Math.PI / 2), refriMat); poca.visible = false; externo.add(poca);
  const bolhas = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), refriMat, 80); bolhas.visible = false; externo.add(bolhas);
  // caminho da correnteza: do copo, passa pela formiga, sai da toalha e desce até o formigueiro
  const caminhoRio = new THREE.CatmullRomCurve3([V(98, 0, -200), V(70, 0, -160), V(44, 0, -146), V(36, 0, -132), V(30, 0, -110), V(26, 0, -78), V(18, 0, -52), V(10, 0, -36)]);
  const rioMat = refriMat.clone(); rioMat.color.set("#ff5e00"); rioMat.opacity = 0.95; rioMat.emissiveIntensity = 0.35; rioMat.envMapIntensity = 0.35; rioMat.roughness = 0.12; rioMat.clearcoat = 0.25; rioMat.specularIntensity = 0.35; rioMat.transparent = false; rioMat.opacity = 1; rioMat.emissive.set("#ff4a00");
  const rioFrente = { value: 0 };
  const rio = (() => {
    const n = 300, larg = 24, pos = [], uv = [], idx = [];
    for (let i = 0; i <= n; i++) {
      const u = i / n, p = caminhoRio.getPointAt(u), tg = caminhoRio.getTangentAt(u), lado = V(-tg.z, 0, tg.x).normalize();
      for (let j = 0; j <= 8; j++) { const k = j / 8 - 0.5, w = larg * (0.8 + 0.25 * Math.sin(u * 30)); const q = p.clone().addScaledVector(lado, k * w); q.y = altSolo(q.x, q.z) + 0.6 * Math.cos(k * Math.PI) + 0.15; pos.push(q.x, q.y, q.z); uv.push(u, j / 8); }
    }
    for (let i = 0; i < n; i++) for (let j = 0; j < 8; j++) { const a = i * 9 + j, b = a + 9; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, rioMat); m.receiveShadow = true; m.visible = false; externo.add(m); return m;
  })();
  const folhaBarco = (() => {
    const g = new THREE.PlaneGeometry(11, 18, 8, 12); const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, 0.03 * x * x + 0.006 * y * y); } g.rotateX(-Math.PI / 2); g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: texFolha, normalMap: texFolhaN, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.45, color: "#ffffff" }));
    sombras(m); externo.add(m); return m;
  })();

  // ---------- câmara do formigueiro (manhã, dentro da terra) ----------
  const luzVaga = new THREE.PointLight("#c8ff6a", 0, 120, 1.6), luzTunel = new THREE.PointLight("#ffe9c0", 0, 160, 1.4), luzRaio = new THREE.SpotLight("#ffe2a8", 0, 120, 0.32, 0.6, 1.2);
  {
    const g = new THREE.SphereGeometry(1, 160, 96), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const v = V(p.getX(i) * 46, p.getY(i) * 24 + 15, p.getZ(i) * 46);
      const k = 1 + 0.06 * n1(v.x * 0.15 + 3) * n1(v.z * 0.13 + 1) + 0.03 * n1(v.y * 0.4 + v.x * 0.2);
      v.x *= k; v.z *= k; v.y = Math.max(v.y, 0.2 * n1(v.x * 0.3) * n1(v.z * 0.3)); p.setXYZ(i, v.x, v.y, v.z);
    }
    g.computeVertexNormals(); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) { uv.setXY(i, (p.getX(i) + p.getZ(i) * 0.7) / 30, (p.getY(i) + p.getZ(i) * 0.5) / 30); }
    const m = M.barro.clone(); m.color.set("#e0906a"); m.side = THREE.BackSide; const cav = new THREE.Mesh(g, m); cav.receiveShadow = true; camara.add(cav);
    // chão mais plano da câmara (terra batida)
    const gc = new THREE.CircleGeometry(46, 64); gc.rotateX(-Math.PI / 2); uvPlanar(gc, 14); const ch = new THREE.Mesh(gc, M.terra); ch.position.y = 0.05; ch.receiveShadow = true; camara.add(ch);
    // túnel de saída (sobe para a luz)
    const tc = new THREE.CatmullRomCurve3([V(36, 3, -4), V(52, 6, -6), V(70, 16, -4), V(86, 32, 0), V(96, 52, 4)]);
    const tg = new THREE.TubeGeometry(tc, 80, 4.5, 24, false); const tuv = tg.attributes.uv; for (let i = 0; i < tuv.count; i++) tuv.setXY(i, tuv.getX(i) * 10, tuv.getY(i) * 2);
    const tm = M.barro.clone(); tm.side = THREE.BackSide; camara.add(new THREE.Mesh(tg, tm));
    const boca = new THREE.Mesh(new THREE.CircleGeometry(5, 32), new THREE.MeshBasicMaterial({ color: new THREE.Color(8, 7.5, 6.5) })); boca.position.copy(tc.getPointAt(1)); boca.lookAt(tc.getPointAt(0.95)); camara.add(boca);
    camara.userData.tunel = tc;
    // túnel por onde a chefe entra
    const te = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(-36, 3, -14), V(-52, 4, -22), V(-70, 8, -26)]), 40, 4.5, 20, false); camara.add(new THREE.Mesh(te, tm));
    // raízes descendo do teto
    const rm = std("#c9a27a", 0.8);
    const r = rng(21);
    for (let i = 0; i < 9; i++) {
      const x = (r() - 0.5) * 60, z = (r() - 0.5) * 60, y0 = 36; const pts = []; for (let k = 0; k <= 6; k++) pts.push(V(x + n1(i * 3 + k) * 3, y0 - k * (2 + r() * 1.6), z + n1(i * 7 + k) * 3));
      camara.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, 0.7 - 0.0 * i, 8), rm));
    }
    // a raiz que pinga orvalho bem em cima da cama
    const rp = [V(4, 37, 6), V(3, 32, 4), V(1.2, 28, 2.5), V(0.4, 25.5, 2.0)];
    camara.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rp), 30, 0.6, 8), rm));
    // cama: uma pétala cor-de-rosa
    const cama = new THREE.Mesh(petalaGeo(30, 26, -0.25), new THREE.MeshStandardMaterial({ map: texPetala, normalMap: texPetalaN, color: "#e8559c", alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.6 }));
    cama.rotation.x = -Math.PI / 2; cama.position.set(0, 0.5, 15); cama.receiveShadow = true; camara.add(cama);
    // estoque: granulado colorido, sementes, mirtilo
    const gg = new THREE.CapsuleGeometry(0.55, 2.4, 4, 10); const cores = ["#ff2b3a", "#ffd21a", "#2b7bff", "#26c24a", "#ff8a1a", "#ffffff", "#ff5fb0", "#9b4dff"];
    const N = 260, gr = new THREE.InstancedMesh(gg, new THREE.MeshPhysicalMaterial({ roughness: 0.3, clearcoat: 0.6 }), N), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    for (let i = 0; i < N; i++) { const a = r() * 6.28, d = Math.pow(r(), 0.7) * 14; const h = Math.max(0, 9 - d * 0.6) * r(); q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6)); m4.compose(V(26 + Math.cos(a) * d, 0.6 + h, -18 + Math.sin(a) * d), q, V(1, 1, 1)); gr.setMatrixAt(i, m4); gr.setColorAt(i, new THREE.Color(cores[i % cores.length])); }
    sombras(gr); camara.add(gr);
    const mir = new THREE.Mesh(new THREE.SphereGeometry(9, 48, 32), new THREE.MeshPhysicalMaterial({ color: "#3d4cc0", roughness: 0.45, clearcoat: 0.3 })); mir.position.set(-24, 9, -22); sombras(mir); camara.add(mir);
    const sg = new THREE.SphereGeometry(1, 16, 12); sg.scale(1.6, 0.8, 1);
    for (let i = 0; i < 14; i++) { const s = new THREE.Mesh(sg, std(i % 2 ? "#d9b26a" : "#a8743a", 0.6)); s.scale.setScalar(1.4 + r()); s.position.set(-10 + r() * 22, 0.9, -32 + r() * 8); s.rotation.y = r() * 6; sombras(s); camara.add(s); }
    // vaga-lume dormindo no teto, servindo de luminária
    const vg = new THREE.Group(); vg.position.set(-14, 33, -8);
    const vgCorpo = new THREE.Mesh(new THREE.CapsuleGeometry(2.2, 6, 6, 16), std("#3b2a1c", 0.5)); vgCorpo.rotation.z = Math.PI / 2;
    const vgLuz = new THREE.Mesh(new THREE.SphereGeometry(2.6, 24, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(5.5, 7, 1.6) })); vgLuz.position.x = 4.5; vgLuz.scale.set(1.2, 0.9, 0.9);
    const vgBr = new THREE.Sprite(new THREE.SpriteMaterial({ map: texBrilho, color: "#d8ff6a", transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending })); vgBr.scale.setScalar(26); vgBr.position.x = 4.5;
    vg.add(vgCorpo, vgLuz, vgBr); camara.add(vg); camara.userData.vgLuz = vgLuz; camara.userData.vgBr = vgBr;
    luzVaga.position.set(-9, 30, -8); camara.add(luzVaga);
    // cogumelinhos que brilham (azul e rosa) nas paredes
    const cogs = [[-34, 0, 10, "#38e8ff"], [-30, 0, 18, "#ff4fd8"], [30, 0, 20, "#38e8ff"], [34, 0, 12, "#ff4fd8"], [12, 0, -36, "#7dff6a"]];
    camara.userData.cogLuzes = [];
    for (const [x, y, z, c] of cogs) {
      const g = new THREE.Group(); g.position.set(x, y, z);
      for (let k = 0; k < 3; k++) { const h = 3 + k * 1.6, rr = 1.4 + k * 0.5;
        const pe = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.5, h, 10), std("#f4ead8", 0.6)); pe.position.set(k * 1.8 - 1.8, h / 2, (k % 2) * 1.4); g.add(pe);
        const ch = new THREE.Mesh(new THREE.SphereGeometry(rr, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 2.2, roughness: 0.4 })); ch.scale.y = 0.6; ch.position.set(k * 1.8 - 1.8, h, (k % 2) * 1.4); g.add(ch); }
      const lz = new THREE.PointLight(c, 40, 40, 1.6); lz.position.set(0, 5, 0); g.add(lz); camara.userData.cogLuzes.push(lz);
      camara.add(g);
    }
    luzTunel.position.set(40, 6, -4); camara.add(luzTunel);
    // feixe de sol entrando por um furinho no teto, batendo na cama
    luzRaio.position.set(10, 46, 2); luzRaio.target.position.set(0, 0, 2); camara.add(luzRaio, luzRaio.target); luzRaio.castShadow = true; luzRaio.shadow.mapSize.set(1024, 1024); luzRaio.shadow.bias = -0.0005;
    const feixe = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 7, 48, 32, 1, true), new THREE.MeshBasicMaterial({ color: "#ffe9b0", transparent: true, opacity: 0.12, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    feixe.position.set(5, 23, 2); feixe.quaternion.setFromUnitVectors(V(0, 1, 0), V(10, 46, 0).normalize()); camara.add(feixe);
    // poeirinha no feixe
    const NPo = 220, po = new Float32Array(NPo * 3); for (let i = 0; i < NPo; i++) { const k = r(); po[i * 3] = lerp(10, 0, k) + (r() - 0.5) * 6 * k; po[i * 3 + 1] = lerp(46, 0, k); po[i * 3 + 2] = lerp(2, 2, k) + (r() - 0.5) * 6 * k; }
    const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.BufferAttribute(po, 3));
    const poeira = new THREE.Points(pg, new THREE.PointsMaterial({ size: 0.25, map: texBrilho, color: "#fff1c8", transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); camara.add(poeira); camara.userData.poeira = poeira;
  }
  // gota de orvalho (na ponta da raiz, cai na cara dele)
  const gotaMat = new THREE.MeshPhysicalMaterial({ color: "#dff4ff", roughness: 0, metalness: 0, transparent: true, opacity: 0.45, clearcoat: 1, envMapIntensity: 2.5, ior: 1.33 });
  const gota = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 24), gotaMat); camara.add(gota);

  // ======================= FORMIGAS (rig procedural) =======================
  const G = {};
  for (const n of ["corpo", "coxa", "femur", "tibia", "tarso", "escapo", "funiculo", "mandibula"]) G[n] = await carregaMalha(n);
  const quitina = (cor, rug = 0.34) => new THREE.MeshPhysicalMaterial({ vertexColors: true, color: cor, roughness: rug, clearcoat: 0.9, clearcoatRoughness: 0.18 });
  const olhoMat = new THREE.MeshPhysicalMaterial({ color: "#0c0b0e", roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.04, envMapIntensity: 1.6 });
  const geoOlho = new THREE.SphereGeometry(1, 32, 24);
  const _q = new THREE.Quaternion(), _v = V(0, 0, 0), _w = V(0, 0, 0), UP = V(0, 1, 0);
  // coloca uma peça unitária (eixo +y) entre A e B; k = espessura relativa
  function liga(m, A, B, k = 1, roll = null) {
    _v.subVectors(B, A); const L = _v.length(); m.position.copy(A); m.quaternion.setFromUnitVectors(UP, _v.divideScalar(L || 1));
    m.scale.set(L * k, L, L * k);
  }
  // IK de dois ossos: joelho entre H e T, dobrado para o lado do "polo"
  function ik2(H, Tg, L1, L2, polo) {
    const d = V(0, 0, 0).subVectors(Tg, H); let dist = d.length(); d.divideScalar(dist || 1);
    dist = clamp(dist, Math.abs(L1 - L2) + 0.01, (L1 + L2) * 0.999);
    const a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist), h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
    const per = polo.clone().addScaledVector(d, -polo.dot(d)).normalize();
    return { K: H.clone().addScaledVector(d, a).addScaledVector(per, h), T: H.clone().addScaledVector(d, dist) };
  }
  // pernas: [lado, par]; ancoragem no tórax, pé em repouso (referencial do corpo)
  const PERNAS = [];
  for (const par of [0, 1, 2]) for (const lado of [-1, 1]) PERNAS.push({ lado, par,
    anc: V(0.4 * lado, [1.38, 1.32, 1.3][par], [-1.25, -0.55, 0.05][par]),
    pe: V([3.0, 3.7, 3.4][par] * lado, 0, [-3.9, -0.5, 3.0][par]),
    L: [[0.55, 1.45, 1.5, 1.2], [0.5, 1.5, 1.5, 1.2], [0.55, 1.7, 1.8, 1.4]][par],
    grupo: (par + (lado > 0 ? 1 : 0)) % 2 });

  class Formiga {
    constructor(cor, { corpo = true, olhos = true, escala = 1, corPernas = null } = {}) {
      this.esc = escala; this.raiz = new THREE.Group(); this.raiz.scale.setScalar(escala); scene.add(this.raiz);
      this.mundo = new THREE.Group(); scene.add(this.mundo);           // pernas ficam em coordenadas do mundo
      const mc = quitina(cor), mp = quitina(corPernas || cor, 0.4);
      if (corpo) { this.corpo = new THREE.Mesh(G.corpo, mc); this.raiz.add(this.corpo); }
      if (olhos) for (const s of [-1, 1]) { const o = new THREE.Mesh(geoOlho, olhoMat); o.scale.set(0.27, 0.34, 0.33); o.position.set(0.72 * s, 1.88, -2.68); o.rotation.y = -0.5 * s; this.raiz.add(o); }
      this.pernas = PERNAS.map((p) => { const ms = ["coxa", "femur", "tibia", "tarso"].map((n) => { const m = new THREE.Mesh(G[n], mp); m.castShadow = true; this.mundo.add(m); return m; }); return { ...p, ms }; });
      this.antenas = [-1, 1].map((s) => { const e = new THREE.Mesh(G.escapo, mp), f = new THREE.Mesh(G.funiculo, mp); e.castShadow = f.castShadow = true; this.mundo.add(e, f); return { s, e, f }; });
      this.mands = [-1, 1].map((s) => { const m = new THREE.Mesh(G.mandibula, mp); m.castShadow = true; this.raiz.add(m); return { s, m }; });
      sombras(this.raiz);
      this.mat = new THREE.Matrix4();
    }
    set visivel(v) { this.raiz.visible = v; this.mundo.visible = v; }
    // st: { pos, yaw, pitch, roll, s (distância andada), alt, empina (0..1), gesto:{i:Vector3 no corpo}, antena:{abre, sobe, onda, t}, boca, t, cab (inclina cabeça) }
    pose(st) {
      const e = this.esc, t = st.t || 0;
      const empina = st.empina || 0;
      this.raiz.position.copy(st.pos); this.raiz.rotation.set(0, 0, 0); this.raiz.rotation.order = "YXZ";
      this.raiz.rotation.y = st.yaw || 0; this.raiz.rotation.x = (st.pitch || 0) + empina * 0.55; this.raiz.rotation.z = st.roll || 0;
      this.raiz.position.y += (st.alt || 0) * e + empina * 0.9 * e + Math.abs(Math.sin((st.s || 0) * 1.9)) * 0.06 * e;
      this.raiz.updateMatrixWorld(true); this.mat.copy(this.raiz.matrixWorld);
      const B = this.mat, S = 1.7, s = (st.s || 0) / e;
      const nivel = new THREE.Matrix4().compose(st.pos, _q.setFromEuler(new THREE.Euler(0, st.yaw || 0, 0)), V(e, e, e));
      for (const p of this.pernas) {
        const A = p.anc.clone().applyMatrix4(B), C = p.anc.clone().add(V(0.32 * p.lado, -0.22, 0)).applyMatrix4(B);
        let F;
        const g = st.gesto && st.gesto[p.par * 2 + (p.lado > 0 ? 1 : 0)];
        if (g && g.peso > 0) F = g.v.clone().applyMatrix4(B);
        if (!g || g.peso < 1) {
          const c = s / S + p.grupo * 0.5 + p.par * 0.04, f = c - Math.floor(c);
          let dz, lev = 0; if (f < 0.5) dz = lerp(-S / 2, S / 2, f / 0.5); else { const k = (f - 0.5) / 0.5; dz = lerp(S / 2, -S / 2, k); lev = Math.sin(k * Math.PI) * 0.55; }
          const pe = p.pe.clone(); pe.z += dz; if (empina > 0 && p.par === 2) pe.z += 0.6 * empina;
          const Fw = pe.applyMatrix4(nivel); Fw.y = (st.chao ? st.chao(Fw.x, Fw.z) : st.pos.y) + lev * e + 0.05 * e;
          F = F ? F.lerp(Fw, 1 - g.peso) : Fw;
        }
        const [Lc, Lf, Lt, Lta] = p.L.map((x) => x * e);
        // tarso: parte do pé e aponta para fora/baixo
        const fora = F.clone().sub(C); fora.y = 0; fora.normalize();
        const Ts = F.clone().addScaledVector(fora, -Lta * 0.78).add(V(0, Lta * 0.55, 0));
        const polo = fora.clone().add(V(0, 0.75, 0));
        const { K, T: Tt } = ik2(C, Ts, Lf, Lt, polo);
        liga(p.ms[0], A, C, 2.2); liga(p.ms[1], C, K, 1.0); liga(p.ms[2], K, Tt, 1.0); liga(p.ms[3], Tt, F, 1.0);
      }
      // antenas: escapo sai da testa, funículo dobra para a frente ("cotovelo")
      const an = st.antena || {};
      for (const a of this.antenas) {
        const base = V(0.3 * a.s, 2.05, -3.05).applyMatrix4(B);
        const onda = an.onda ?? 1, ab = an.abre ?? 0.5, so = an.sobe ?? 0.4;
        const yaw = (st.yaw || 0) + a.s * (-0.45 - ab * 0.5) + onda * 0.25 * ruido(t + a.s * 3.1, 1.3);
        const pit = (st.pitch || 0) + empina * 0.55 + so + onda * 0.2 * ruido(t + 7 + a.s, 1.1);
        const d1 = V(Math.sin(yaw) * Math.cos(pit), Math.sin(pit), -Math.cos(yaw) * Math.cos(pit));
        const cot = base.clone().addScaledVector(d1, 1.7 * e);
        const pit2 = pit - 0.9 - (an.cai || 0) + onda * 0.3 * ruido(t + 11 + a.s * 5, 1.7), yaw2 = yaw + a.s * 0.5;
        const d2 = V(Math.sin(yaw2) * Math.cos(pit2), Math.sin(pit2), -Math.cos(yaw2) * Math.cos(pit2));
        liga(a.e, base, cot, 1.0); liga(a.f, cot, cot.clone().addScaledVector(d2, 1.9 * e), 1.0);
      }
      // mandíbulas abrem com a fala
      const boca = st.boca || 0;
      for (const m of this.mands) { m.m.position.set(0.26 * m.s, 1.28, -3.2); m.m.rotation.set(-Math.PI / 2 - 0.25, 0, 0, "XYZ"); m.m.rotateZ(-m.s * (0.12 + boca * 0.55)); m.m.scale.set(m.s * 0.95, 0.95, 0.95); }
    }
  }

  // óculos e prancheta da chefe
  function oculos() {
    const g = new THREE.Group(); const ouro = std("#d9a93a", 0.25, 1);
    for (const s of [-1, 1]) { const ar = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.035, 8, 32), ouro); ar.position.set(0.42 * s, 1.95, -3.15); ar.rotation.y = 0.35 * s; g.add(ar);
      const le = new THREE.Mesh(new THREE.CircleGeometry(0.33, 24), new THREE.MeshPhysicalMaterial({ color: "#ffffff", transparent: true, opacity: 0.18, roughness: 0, clearcoat: 1 })); le.position.copy(ar.position); le.rotation.copy(ar.rotation); g.add(le);
      const has = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.1, 6), ouro); has.rotation.x = Math.PI / 2; has.position.set(0.72 * s, 1.95, -2.62); g.add(has); }
    const ponte = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.03, 6, 12, Math.PI), ouro); ponte.position.set(0, 1.98, -3.22); g.add(ponte);
    return g;
  }
  function prancheta() {
    const g = new THREE.Group();
    const placa = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.08, 2.8), std("#a5703d", 0.6)); g.add(placa);
    const papel = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 2.4), new THREE.MeshStandardMaterial({ roughness: 0.9, map: canvasTex(128, 160, (c, w, h) => { c.fillStyle = "#fbf8f0"; c.fillRect(0, 0, w, h); c.strokeStyle = "#5a6a8a"; c.lineWidth = 3; for (let y = 34; y < h - 10; y += 16) { c.beginPath(); c.moveTo(12, y); c.lineTo(w - 12 - (y % 3) * 14, y); c.stroke(); } c.fillStyle = "#d22"; c.font = "bold 22px sans-serif"; c.fillText("META: 50x", 10, 24); }) }));
    papel.rotation.x = -Math.PI / 2; papel.position.y = 0.05; papel.position.z = 0.15; g.add(papel);
    const clipe = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.18, 0.35), std("#c9ccd0", 0.25, 1)); clipe.position.set(0, 0.1, -1.25); g.add(clipe);
    sombras(g); return g;
  }

  // personagens
  const chefe = new Formiga("#9a1f1a"); chefe.raiz.add(oculos());
  const pranch = prancheta(); scene.add(pranch);
  const colega = new Formiga("#1d1f2a");
  const graoColega = new THREE.Mesh(new THREE.CapsuleGeometry(0.75, 2.6, 6, 16), new THREE.MeshPhysicalMaterial({ color: "#ff4fa0", roughness: 0.25, clearcoat: 0.8 }));
  graoColega.rotation.x = Math.PI / 2 - 0.2; graoColega.position.set(0, 3.2, 0.8); colega.raiz.add(graoColega); graoColega.castShadow = true;
  // fila na trilha (vão e voltam carregando cristais de açúcar e granulado)
  const CORES_F = ["#3a1c12", "#1d1f2a", "#7a2a14", "#a2471c", "#2b1810", "#5a1810"];
  const fila = []; { const r = rng(17); for (let i = 0; i < 14; i++) { const f = new Formiga(CORES_F[i % CORES_F.length], { escala: 0.92 + r() * 0.16 }); f.carga = null;
    if (i % 2) { const c = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1.3, 1.3), new THREE.MeshPhysicalMaterial({ color: "#ffffff", roughness: 0.1, clearcoat: 1, transparent: true, opacity: 0.9 })); c.position.set(0, 1.2, -4.0); c.rotation.set(0.5, 0.6, 0.2); f.raiz.add(c); }
    fila.push(f); } }
  // multidão no formigueiro
  const povo = []; { const r = rng(23); for (let i = 0; i < 22; i++) { const f = new Formiga(CORES_F[(i * 5) % CORES_F.length], { escala: 0.9 + r() * 0.2 }); f.fase = r() * 6; f.ang = (i / 22) * Math.PI * 2 + r() * 0.2; f.dist = 13 + r() * 18; povo.push(f); } }
  // formigas dormindo na câmara (fundo)
  const dorminhocas = [0, 1].map((i) => new Formiga(CORES_F[i + 2]));

  // ---------- EU: patas, antenas e mandíbulas em primeira pessoa ----------
  const corEu = "#d4561a";
  const eu = new Formiga(corEu);
  const euAnt = eu.antenas; const euMand = [-1, 1].map((s) => { const m = new THREE.Mesh(G.mandibula, new THREE.MeshPhysicalMaterial({ vertexColors: true, color: "#4a200c", roughness: 0.6, clearcoat: 0.2, clearcoatRoughness: 0.3 })); m.visible = false; return { s, m }; });
  // migalha que ele leva no fim (bem pequenininha)
  const migalha = (() => { const g = new THREE.IcosahedronGeometry(1, 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); v.multiplyScalar(1 + 0.25 * n1(v.x * 4 + 2) * n1(v.y * 4)); p.setXYZ(i, v.x, v.y * 0.7, v.z); } g.computeVertexNormals(); const m = new THREE.Mesh(g, M.biscoito); m.scale.setScalar(0.75); m.castShadow = true; eu.raiz.add(m); return m; })();
  // fios de refrigerante grudando nas patas
  const fiosRefri = [0, 1, 2, 3].map(() => { const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 8, 1), refriMat); m.geometry.translate(0, 0.5, 0); m.visible = false; scene.add(m); return m; });

  // ======================= CORPO E CÂMERA DO POV =======================
  const dirDe = (yaw, pitch) => V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
  const yawPara = (de, para) => Math.atan2(para.x - de.x, -(para.z - de.z));
  const L = (x, y, z) => V(x, y, z).add(CO);
  // [tempo, yaw°, pitch°, curva]  curva 1 = chicote (giro rápido de câmera na mão)
  const KEYS = [[0, 0, 86, 0], [2.9, 0, 84, 0], [3.4, 10, 80, 0], [5.0, 30, 62, 0], [5.6, 100, 4, 1], [6.25, 96, 6, 0], [6.6, -56, 2, 1], [12.1, -56, 3, 0], [12.45, -38, 22, 1], [13.6, -48, 10, 0],
    [14.0, -56, 4, 0], [15.05, -56, 6, 0], [15.4, 70, 2, 1], [17.44, 74, 16, 0],
    [17.45, 0, 10, 0], [17.9, 0, -24, 0], [19.3, 4, -18, 0], [19.6, -75, 2, 1], [20.2, -70, 4, 0], [20.5, 0, -2, 1], [21.0, 0, -4, 0], [21.2, 0, 6, 0], [24.2, 0, -12, 0], [25.8, -10, -16, 0],
    [26.6, -33, -10, 0], [27.0, -33, -10, 0], [28.6, -33, 24, 0], [31.0, -30, 34, 0], [33.4, -33, 10, 0], [33.6, -33, 6, 0], [35.85, -33, 20, 0], [36.1, -33, -18, 1], [36.8, -33, -10, 0],
    [37.15, -33, -6, 0], [37.5, -12, 74, 1], [39.65, -16, 72, 0], [39.95, 99, -14, 1], [41.4, 99, -12, 0], [41.7, -65, 6, 1], [42.3, -65, 4, 0], [42.6, -60, -54, 1], [45.1, -50, -46, 0], [45.4, 56, 0, 1], [45.95, 56, -4, 0],
    [46.0, 56, -4, 0], [50.4, 207, 2, 0], [51.0, 212, 10, 0], [52.5, 212, 8, 0], [52.9, 212, -40, 1], [53.9, 212, -34, 0], [54.3, 212, 8, 1], [55.35, 212, 6, 0], [55.65, 150, 14, 1], [56.5, 112, 16, 0], [56.9, 64, 12, 1],
    [57.85, 70, 10, 0], [58.35, 70, 84, 1], [60, 72, 88, 0]];
  function angulos(t) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const [t0, y0, p0] = KEYS[i], [t1, y1, p1, c] = KEYS[i + 1]; const u = clamp((t - t0) / (t1 - t0));
    const k = c ? inOutExpo(clamp((t - t0) / Math.min(0.34, t1 - t0))) : u * u * (3 - 2 * u);
    return { yaw: lerp(y0, y1, k) * D, pitch: lerp(p0, p1, k) * D };
  }
  // ---- trajetos ----
  const tun = camara.userData.tunel;
  const caminhoB = new THREE.CatmullRomCurve3([V(0, 0, -2), V(0.5, 0, -12), V(2, 0, -26), V(trilhaX(-45), 0, -45), V(trilhaX(-70), 0, -70), V(trilhaX(-95), 0, -95), V(trilhaX(-112), 0, -112), V(2, 0, -126), V(-2, 0, -133), V(-8.8, 0, -139.3)]);
  const compB = caminhoB.getLength();
  const VB = 28, T_ANDA = 17.6, T_PARA_COL = 20.93;
  const sCol = VB * (T_PARA_COL - T_ANDA) + 8, sBate = sCol - 5.6, T_BATE = T_ANDA + sBate / VB;
  const pB = (s) => { const p = caminhoB.getPointAt(clamp(s / compB)); p.y = altSolo(p.x, p.z); return p; };
  const P_BISC0 = V(-8.8, 0, -139.3), P_BISC1 = V(-15, 0, -148.8), P_FUGA = V(40, 0, -140);
  // parâmetro do rio onde ele fica preso
  let uPreso = 0; { let best = 1e9; for (let i = 0; i <= 400; i++) { const u = i / 400, p = caminhoRio.getPointAt(u); const d = Math.hypot(p.x - P_FUGA.x, p.z - P_FUGA.z); if (d < best) { best = d; uPreso = u; } } }
  const T_ONDA = 45.4, T_PULA = 46.0, T_CHEGA = 50.4;
  const frenteRio = (t) => t < T_ONDA ? lerp(0, uPreso - 0.02, smooth(43.0, T_ONDA, t) * 0) + (t > 43.5 ? uPreso * clamp((t - 43.5) / (T_PULA - 43.5)) : 0) : t < T_PULA ? uPreso * clamp((t - 43.5) / (T_PULA - 43.5)) : lerp(uPreso, 1.02, clamp((t - T_PULA) / (T_CHEGA - T_PULA)));
  const uFolha = (t) => t < T_PULA ? Math.max(0, frenteRio(t) - 0.012) : lerp(uPreso, 1, (() => { const k = clamp((t - T_PULA) / (T_CHEGA - T_PULA)); return k < 0.85 ? k / 0.85 * 0.97 : 0.97 + 0.03 * smooth(0.85, 1, k); })());
  const posFolha = (t) => { const u = clamp(uFolha(t), 0, 1), p = caminhoRio.getPointAt(u); p.y = altSolo(p.x, p.z) + 1.0 + 0.25 * Math.sin(t * 9); return p; };
  const P_CHEGA = V(10, 0, -36), P_FALA = V(8, 0, -30.5), CHEFE_F = V(4, 0, -23.5);
  // posição do corpo (sobre o chão), sem câmera
  function corpoEu(t) {
    if (t < 17.45) {               // câmara
      if (t < 15.2) return { p: L(0, 0.5, 2 + 2.9 * (1 - smooth(5.0, 5.6, t))), interno: true };
      const k = smooth(15.2, 17.4, t);
      const pts = [L(0, 0.5, 2), L(20, 0.8, -2)]; for (let i = 0; i <= 8; i++) { const c = tun.getPointAt(i / 8 * 0.86); pts.push(c.clone().add(CO).add(V(0, -4.1, 0))); }
      const cv = new THREE.CatmullRomCurve3(pts); return { p: cv.getPointAt(k), interno: true, tun: true };
    }
    if (t < T_BATE) { const s = Math.max(0, VB * (t - T_ANDA)); const p = pB(s); if (t < T_ANDA) p.y -= 3.2 * (1 - smooth(17.45, T_ANDA, t)); return { p }; }
    if (t < 24.2) return { p: pB(sBate) };
    if (t < 27.0) { const k = smooth(24.2, 27.0, t); return { p: pB(lerp(sBate, compB, k)) }; }
    const naT = (v) => V(v.x, altToalha(v.x, v.z), v.z);
    if (t < 33.6) return { p: naT(P_BISC0.clone().lerp(P_BISC1, smooth(27.6, 33.4, t))) };
    if (t < 39.9) return { p: naT(P_BISC1.clone().lerp(V(-14, 0, -147.3), smooth(36.0, 36.4, t))) };
    if (t < T_PULA) return { p: naT(V(-14, 0, -147.3).lerp(P_FUGA, smooth(39.9, 41.4, t))) };
    if (t < T_CHEGA) { const p = posFolha(t); p.y += 0.35 * smooth(T_PULA, T_PULA + 0.2, t) + 1.6 * Math.sin(clamp((t - T_PULA) / 0.3) * Math.PI); return { p, folha: true }; }
    const k = smooth(T_CHEGA + 0.15, 51.2, t); const p = P_CHEGA.clone().lerp(P_FALA, k); p.y = altSolo(p.x, p.z) + 1.2 * Math.sin(clamp((t - T_CHEGA) / 0.3) * Math.PI); return { p };
  }
  // tabela da distância percorrida (para o passo das patas) + guinada do corpo
  const DT = 1 / 240, NT = Math.ceil(DUR / DT) + 2, S_TAB = new Float32Array(NT);
  { let ant = corpoEu(0).p, yAnt = angulos(0).yaw, s = 0; for (let i = 1; i < NT; i++) { const t = i * DT, p = corpoEu(t).p, y = angulos(Math.max(0, t - 0.2)).yaw; const d = p.distanceTo(ant); if (d < 3) s += d; s += Math.abs(y - yAnt) * 1.4; S_TAB[i] = s; ant = p; yAnt = y; } }
  const sEu = (t) => { const f = clamp(t / DT, 0, NT - 1.001), i = Math.floor(f); return lerp(S_TAB[i], S_TAB[i + 1], f - i); };
  // colega e chefe
  const posColega = (t) => {
    if (t < 24.0) { const s = Math.min(sCol, VB * Math.max(0, t - T_ANDA) + 8); return pB(s); }
    const s = sCol + 20 * (t - 24.0); if (s < compB - 20) return pB(s);
    const fim = pB(compB - 20); const k = s - (compB - 20); const d = ACUCAR.clone().sub(fim).setY(0).normalize(); const p = fim.addScaledVector(d, k); p.y = altSolo(p.x, p.z); return p;
  };
  const chefeCamara = (t) => { const a = L(-38, 0.6, -14), b = L(-9, 0.6, -4); return a.lerp(b, smooth(6.0, 7.8, t)); };
  function posTenis(t) {
    const alvo = BISC.clone().add(V(-4, 0, -12)); let y, xz;
    if (t < 41.25) { const k = smooth(36.8, 39.6, t); y = lerp(330, 135, k) - 40 * smooth(39.6, 41.25, t) + 8 * Math.sin(t * 2.3); const sobre = P_BISC1.clone().addScaledVector(dirDe(-12 * D, 0), 0.27 * y); xz = sobre.lerp(alvo, smooth(39.5, 41.25, t)); }
    else { const k = clamp((t - 41.25) / 0.25); y = lerp(95, 0, k * k); xz = alvo; if (t > T.pisao) y = 0.9 + 0.4 * Math.exp(-(t - T.pisao) * 9) * Math.sin((t - T.pisao) * 40); }
    if (t > 44.5) y += 300 * smooth(44.5, 47, t) ** 2;
    return V(xz.x, BISC.y + y, xz.z);
  }
  const tremor = (t) => {
    let s = 0;
    s += 1.2 * Math.exp(-Math.max(0, t - T.gota) * 5) * (t > T.gota);
    s += 0.5 * janela(3.4, 3.6, 5.3, 5.7, t);
    s += 1.4 * Math.exp(-Math.max(0, t - T_BATE) * 6) * (t > T_BATE);
    s += 0.45 * janela(33.8, 34.2, 35.9, 36.0, t) + 1.2 * Math.exp(-Math.max(0, t - 36.0) * 6) * (t > 36.0);
    s += 0.25 * janela(39.9, 40.0, 41.3, 41.4, t);
    s += 3.0 * Math.exp(-Math.max(0, t - T.pisao) * 2.2) * (t > T.pisao);
    s += 1.0 * Math.exp(-Math.max(0, t - T.gota_refri) * 4) * (t > T.gota_refri) + 0.35 * janela(42.6, 42.8, 45.3, 45.6, t);
    s += 0.55 * janela(T_PULA, T_PULA + 0.2, T_CHEGA - 0.2, T_CHEGA, t) + 1.0 * Math.exp(-Math.max(0, t - T_CHEGA) * 5) * (t > T_CHEGA);
    s += 0.5 * janela(55.4, 55.6, 57.6, 57.9, t);
    s += 1.4 * Math.exp(-Math.max(0, t - 58.4) * 6) * (t > 58.4);
    return s;
  };
  const FOCO = [[0, 22], [0.35, 4], [1.0, 7], [3.0, 22], [5.6, 34], [6.6, 11], [15.3, 40], [17.45, 26], [17.9, 6], [19.3, 7], [19.6, 70], [20.4, 10], [21.0, 4], [21.3, 7], [24.2, 16], [27.0, 16], [28.6, 13], [31.0, 9], [33.6, 5],
    [36.1, 4], [37.4, 220], [39.6, 140], [39.95, 30], [41.7, 75], [42.6, 6], [45.2, 6], [45.45, 30], [46.0, 22], [50.4, 12], [52.7, 9], [52.95, 3.6], [53.9, 3.6], [54.3, 9], [55.6, 22], [57.9, 22], [58.4, 250]];
  const foco = (t) => { let i = 0; while (i < FOCO.length - 2 && FOCO[i + 1][0] <= t) i++; const [a, fa] = FOCO[i], [b, fb] = FOCO[i + 1]; const k = smooth(a, a + Math.min(0.45, b - a), t); return Math.exp(lerp(Math.log(fa), Math.log(fb), k)); };

  // 1 = de costas (acordando no começo; desmaio no fim)
  const deitado = (t) => Math.max(1 - smooth(5.0, 5.6, t), smooth(58.3, 58.65, t));
  function cam(t) {
    const c = corpoEu(t); let { yaw, pitch } = angulos(t); let roll = 0, fov = 78;
    const yC = angulos(Math.max(0, t - 0.2)).yaw;    // o corpo segue a cabeça com atraso
    let p;
    if (t < 5.6) {                                   // de costas na pétala
      const k = smooth(5.0, 5.6, t);
      p = L(0, 1.4, 2).lerp(c.p.clone().add(V(0, 2.5, 0)).addScaledVector(dirDe(yC, 0), 2.4), k);
      roll = 0.6 * Math.sin(clamp((t - 3.4) / 0.8) * Math.PI) - 0.8 * Math.sin(clamp((t - 4.25) / 0.7) * Math.PI) - 2 * Math.PI * inOutExpo(clamp((t - 5.0) / 0.6));
    } else {
      p = c.p.clone().add(V(0, 2.5, 0)).addScaledVector(dirDe(yC, 0), 2.4);
      if (c.folha) { const u = clamp(uFolha(t), 0.001, 0.999), tg = caminhoRio.getTangentAt(u); const yy = Math.atan2(tg.x, -tg.z); yaw = lerp(yaw, yy + 0.3 * ruido(t, 0.8), janela(T_PULA, T_PULA + 0.3, T_CHEGA - 0.3, T_CHEGA, t)); pitch = lerp(pitch, -0.12 + 0.08 * ruido(t + 3, 1.3), janela(T_PULA, T_PULA + 0.3, T_CHEGA - 0.3, T_CHEGA, t)); const tg2 = caminhoRio.getTangentAt(clamp(u + 0.03, 0, 1)); roll = -Math.atan2(tg2.x, -tg2.z) + Math.atan2(tg.x, -tg.z); roll = clamp(roll * 4, -0.5, 0.5); fov = 88; }
    }
    // passo: balanço da cabeça
    const s = sEu(t); p.y += 0.07 * Math.abs(Math.sin(s * Math.PI / 0.85)); p.addScaledVector(dirDe(yC + Math.PI / 2, 0), 0.05 * Math.sin(s * Math.PI / 1.7));
    // pulos e quedas
    if (t > 58.3) { const k = smooth(58.3, 58.7, t); p.y = lerp(p.y, c.p.y + 1.1, k); p.addScaledVector(dirDe(yC, 0), -1.4 * k); roll += 0.35 * k; }
    if (t > 36.0 && t < 36.8) p.y -= 0.8 * Math.sin(clamp((t - 36.0) / 0.8) * Math.PI);
    if (t > 33.6 && t < 36.0) p.y += 0.6 * smooth(33.6, 35.8, t);
    let dir = dirDe(yaw, pitch);
    const seg = (alvo, k) => { if (k <= 0) return; const d2 = alvo.clone().sub(p).normalize(); dir.lerp(d2, k).normalize(); };
    seg(chefeCamara(t).add(V(0, 3.4, 0)), janela(6.45, 6.75, 12.05, 12.4, t) * 0.85 + janela(13.7, 14.1, 15.0, 15.25, t) * 0.8);
    seg(posColega(t).add(V(0, 2.8 + 1.4 * janela(21.15, 21.5, 23.6, 24.0, t), 0)), janela(20.5, 20.8, 21.0, 21.02, t) * 0.7 + janela(21.15, 21.45, 23.9, 24.2, t) * 0.85);
    seg(posTenis(t).add(V(0, 10, 0)), janela(37.6, 37.9, 39.5, 39.75, t) * 0.75);
    seg(CHEFE_F.clone().setY(altSolo(CHEFE_F.x, CHEFE_F.z) + 4.4), janela(50.8, 51.2, 52.6, 52.85, t) * 0.85 + janela(54.15, 54.4, 55.3, 55.5, t) * 0.85);
    seg(posFolha(t), janela(45.45, 45.7, 45.92, 46.02, t) * 0.6);
    fov += -10 * janela(6.5, 7.2, 14.8, 15.2, t) - 14 * janela(27.0, 29.5, 33.3, 33.7, t) + 6 * janela(37.4, 37.8, 39.6, 39.9, t) + 6 * janela(39.9, 40.2, 41.3, 41.6, t) - 8 * janela(50.8, 51.3, 55.3, 55.6, t) + 8 * janela(55.4, 55.8, 57.8, 58.2, t) + 6 * smooth(58.3, 59.4, t);
    fov += 9 * Math.exp(-Math.max(0, t - T.pisao) * 4) * (t > T.pisao);
    // ---------- TERCEIRA PESSOA: câmera atrás e acima da formiga, mais afastada ----------
    const de3 = deitado(t), cab = c.p.clone().add(V(0, 2.0 - 1.2 * de3, 0)).addScaledVector(dirDe(yC, 0), 1.2 * (1 - de3));
    const yawD = Math.atan2(dir.x, -dir.z), pitD = Math.asin(clamp(dir.y, -1, 1));
    let dist = 21, alto = 5.5; if (c.folha) { dist = 22; alto = 10; }
    const od = dirDe(yawD, clamp(pitD, -0.55, 0.22));
    let p3 = cab.clone().addScaledVector(od, -dist).add(V(0, alto, 0));
    let alvo = cab.clone().addScaledVector(dirDe(yawD, clamp(pitD, -0.7, 0.55)), 9);
    if (c.tun) {                                     // no túnel: câmera vem logo atrás, pelo próprio túnel
      const k = smooth(15.2, 15.6, t); p3.lerp(L(4, 9, 16), k); alvo.lerp(cab, k);   // fica na câmara vendo ele correr pro túnel
    }
    if (de3 > 0) {                                   // de costas (acordando / desmaio): visto de cima, girando devagar
      const a = 0.9 + t * 0.12, cima = cab.clone().add(V(Math.sin(a) * 8, 17, Math.cos(a) * 8));
      const k = de3; p3.lerp(cima, k); alvo.lerp(cab, k); roll *= 1 - k;
    }
    if (t < 5.6) { roll = 0; const k = smooth(5.0, 5.8, t); const cima = cab.clone().add(V(Math.sin(0.9 + t * 0.12) * 8, 17, Math.cos(0.9 + t * 0.12) * 8)); p3 = cima.lerp(p3, k);
    }
    const chao3 = c.interno ? CO.y + 1.0 : (c.folha ? c.p.y + 0.8 : altSolo(p3.x, p3.z) + 1.2);
    if (p3.y < chao3) p3.y = chao3;
    if (c.interno && !c.tun) { const r = Math.hypot(p3.x - CO.x, p3.z - CO.z); if (r > 40) { p3.x = CO.x + (p3.x - CO.x) * 40 / r; p3.z = CO.z + (p3.z - CO.z) * 40 / r; } }
    const dir3 = alvo.clone().sub(p3).normalize();
    const fov3 = 50 + (fov - 78) * 0.45;
    return { p: p3, dir: dir3, fov: fov3, roll: roll * 0.5, corpo: c, yawCorpo: yC, s, foco: p3.distanceTo(cab), cab, deitado: de3 };
  }
  function poseCamera(t) {
    const c = cam(t), sh = tremor(t), mao = 0.03;
    const off = V(ruido(t, 0.7) * mao + ruido(t + 9, 17) * 0.05 * sh, ruido(t + 3, 0.6) * mao + ruido(t + 5, 16) * 0.05 * sh, 0);
    const dir = c.dir.clone().applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.5) * 0.035 + ruido(t + 11, 13) * 0.02 * sh).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.45) * 0.025 + ruido(t + 13, 12) * 0.016 * sh);
    return { ...c, p: c.p.clone().add(off), dir, roll: c.roll + ruido(t + 7, 0.4) * 0.05 + ruido(t + 17, 10) * 0.03 * sh };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = cm.fov; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(78, W / H, 0.08, 9000);

  // ======================= PÓS: profundidade de campo macro, bloom, tone mapping, lente =======================
  const RW = Math.round(W * PR), RH = Math.round(H * PR);
  const rtCena = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, samples: 2 });
  rtCena.depthTexture = new THREE.DepthTexture(RW, RH); rtCena.depthTexture.type = THREE.FloatType;
  const rtDof = new THREE.WebGLRenderTarget(Math.round(RW / 2), Math.round(RH / 2), { type: THREE.HalfFloatType });
  const COC_GLSL = `uniform sampler2D tProf; uniform float uNear, uFar, uFoco, uK, uKPerto, uCocMax;
    float distDe(vec2 uv){ float d = texture2D(tProf, uv).x; return (uNear*uFar)/(uFar - d*(uFar-uNear)); }
    float cocDe(float z){ float c = 1. - uFoco/z; c = c>0. ? c*uK : -c*uK*uKPerto; return min(c, uCocMax); }`;
  const uDof = { tCor: { value: rtCena.texture }, tProf: { value: rtCena.depthTexture }, uNear: { value: 0.08 }, uFar: { value: 9000 }, uFoco: { value: 20 }, uK: { value: 0.016 }, uKPerto: { value: 0.06 }, uCocMax: { value: 0.012 }, uAsp: { value: W / H }, uRes: { value: new THREE.Vector2(RW / 2, RH / 2) } };
  const quadDof = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: uDof, depthTest: false, depthWrite: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: `uniform sampler2D tCor; uniform float uAsp; uniform vec2 uRes; ${COC_GLSL} varying vec2 vUv;
      void main(){ float zc = distDe(vUv); float cc = cocDe(zc);            // coc em fração da largura
        vec3 s = texture2D(tCor, vUv).rgb; float w = 1.; float px = 1./uRes.x;
        for(int i=1;i<56;i++){ float fi=float(i); float r = sqrt(fi/55.)*uCocMax; float a = fi*2.39996;
          vec2 o = vec2(cos(a), sin(a)*uAsp)*r; vec2 u = vUv + o;
          float zs = distDe(u); float cs = cocDe(zs); if(zs > zc) cs = min(cs, cc*1.2+0.0006);
          float wi = clamp((cs - r)/(px*2.) + 1., 0., 1.);
          vec3 c = texture2D(tCor, u).rgb; c = min(c, vec3(40.)); s += c*wi; w += wi; }
        gl_FragColor = vec4(s/w, cc); }` }));
  const cenaDof = new THREE.Scene(); cenaDof.add(quadDof); const camOrto = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const composer = new EffectComposer(renderer); composer.setPixelRatio(PR); composer.setSize(W, H);
  const combina = new ShaderPass(new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, tCor: { value: rtCena.texture }, tProf: { value: rtCena.depthTexture }, tDof: { value: rtDof.texture }, uNear: uDof.uNear, uFar: uDof.uFar, uFoco: uDof.uFoco, uK: uDof.uK, uKPerto: uDof.uKPerto, uCocMax: uDof.uCocMax, uRes: { value: new THREE.Vector2(RW, RH) } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tCor, tDof; uniform vec2 uRes; ${COC_GLSL} varying vec2 vUv;
      void main(){ vec3 a = texture2D(tCor, vUv).rgb; vec4 b = texture2D(tDof, vUv); float c = max(cocDe(distDe(vUv)), b.a);
        float k = smoothstep(0.7/uRes.x, 2.6/uRes.x, c); gl_FragColor = vec4(mix(a, b.rgb, k), 1.); }` }));
  composer.addPass(combina);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.22, 0.5, 0.92); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0.004 }, uVin: { value: 1.0 }, uRes: { value: new THREE.Vector2(RW, RH) }, uMolhado: { value: 0 }, uLaranja: { value: 0 }, uBranco: { value: 0 }, uPreto: { value: 0 }, uDesmaio: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur, uRes; uniform float uT,uAb,uVin,uMolhado,uLaranja,uBranco,uPreto,uDesmaio; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec2 uv = vUv;
        // lente molhada: gota escorrendo distorce a imagem
        if(uMolhado>0.){ vec2 q = uv-vec2(.5,.62); q.x*=0.56; float r=length(q); float bolha = smoothstep(.42,.05,r);
          uv += normalize(q+1e-4)*(-0.06*bolha + 0.012*sin(r*60.-uT*8.))*uMolhado; }
        vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=uv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        if(uMolhado>0.){ vec3 bl=vec3(0.); for(int i=0;i<8;i++){ float a=float(i)*.785; bl+=texture2D(tDiffuse, uv+vec2(cos(a),sin(a)*0.56)*0.012).rgb; } c=mix(c, bl/8., uMolhado*0.7); }
        c = mix(c, c*vec3(1.25,0.75,0.35)+vec3(0.12,0.05,0.), uLaranja);
        float l = dot(c, vec3(0.299,0.587,0.114)); c = mix(vec3(l), c, 1.14);   // cores vivas
        c = mix(c, c*c*(3.-2.*c), 0.18);
        vec2 q=vUv-.5; q.x*=0.6; c*=mix(1., smoothstep(.8,.18,length(q)), .3*uVin);
        c *= 1. - uDesmaio*smoothstep(0.12, 0.5, length(q)*(1.6 - uDesmaio));
        float g=h(floor(vUv*uRes)+fract(uT*7.)*91.)-.5; c+=g*0.02;
        c = mix(c, vec3(1.,0.98,0.94), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================
  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const falando = (quem, t) => T.falas.some((f) => f.quem === quem && t > f.ini && t < f.ini + f.dur);
  // decalque de sombra do tênis (escurece o chão em volta da formiga)
  const sombraTenis = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: texBrilho, color: "#000000", transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }));
  sombraTenis.material.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <map_fragment>", "float aM = texture2D(map, vMapUv).a; diffuseColor = vec4(0.,0.,0., aM * opacity);"); };
  externo.add(sombraTenis);
  const tmp = V(0, 0, 0), mB = new THREE.Matrix4(), qB = new THREE.Quaternion();
  const HIP_CAM = [V(-0.55, -1.05, 0.7), V(0.55, -1.05, 0.7), V(-0.65, -1.15, 1.4), V(0.65, -1.15, 1.4), V(-0.6, -1.25, 2.1), V(0.6, -1.25, 2.1)];
  const PE_EU = [V(-1.6, 0, -5.7), V(1.6, 0, -5.7), V(-3.3, 0, -1.8), V(3.3, 0, -1.8), V(-2.7, 0, 2.4), V(2.7, 0, 2.4)];
  const LEU = [[0.55, 1.9, 1.9, 1.45], [0.55, 1.9, 1.9, 1.45], [0.5, 1.7, 1.7, 1.3], [0.5, 1.7, 1.7, 1.3], [0.55, 1.8, 1.9, 1.4], [0.55, 1.8, 1.9, 1.4]];

  function pernasEu(t, cm) {
    const c = cm.corpo, S = 1.7, s = cm.s;
    mB.compose(c.p, qB.setFromEuler(new THREE.Euler(0, cm.yawCorpo, 0)), V(1, 1, 1));
    const camM = camera.matrixWorld;
    // peso do modo "patas para o ar / perto da cara" (referencial da câmera)
    const wCam = Math.max(1 - smooth(5.15, 5.6, t), janela(52.7, 52.95, 54.0, 54.3, t), smooth(58.35, 58.7, t));
    const grudado = janela(42.4, 42.55, 45.7, 45.95, t), naFolha = c.folha ? 1 : 0;
    eu.pernas.forEach((p, i) => {
      const lado = p.lado, par = p.par, Ls = LEU[i];
      // --- andando ---
      const Hw = p.anc.clone().applyMatrix4(mB);
      let sg = s; if (naFolha) sg = 0;
      const cc = sg / S + p.grupo * 0.5 + par * 0.04, f = cc - Math.floor(cc);
      let dz, lev = 0; if (f < 0.5) dz = lerp(-S / 2, S / 2, f / 0.5); else { const k = (f - 0.5) / 0.5; dz = lerp(S / 2, -S / 2, k); lev = Math.sin(k * Math.PI) * 0.6; }
      const pe = PE_EU[i].clone(); pe.z += dz; if (naFolha) pe.x *= 1.25;
      // tremedeira de emoção / esforço
      pe.x += 0.12 * ruido(t * 3 + i, 9) * (janela(27.2, 27.6, 33.4, 33.6, t) + 2 * janela(39.9, 40, 41.3, 41.4, t));
      let Fw = pe.applyMatrix4(mB); Fw.y = altSolo(Fw.x, Fw.z) + lev + 0.05; if (naFolha) Fw.y = c.p.y + 0.05;
      // empurrando o biscoito: patas da frente na parede do biscoito
      if (par === 0) {
        const wB = janela(33.7, 34.0, 35.95, 36.05, t);
        if (wB > 0) {
          const dc = c.p.clone().sub(BISC).setY(0).normalize(), a = lado * 0.07; const dd = V(dc.x * Math.cos(a) - dc.z * Math.sin(a), 0, dc.x * Math.sin(a) + dc.z * Math.cos(a));
          const alvo = BISC.clone().addScaledVector(dd, R_BISC + 0.15).add(V(0, 3.2 + 0.25 * Math.sin(t * 23 + i), 0)); Fw.lerp(alvo, wB);
        }
        // apresentando a migalha / patinhas pra cima de nervoso
        const wN = janela(39.6, 39.75, 39.85, 39.95, t) + janela(45.45, 45.6, 45.8, 45.95, t);
        if (wN > 0) Fw.lerp(camera.localToWorld(V(0.9 * lado, -0.3, -2.2)), clamp(wN));
      }
      // grudado no refrigerante: as patas sobem e voltam presas por fios
      let levRef = 0;
      if (grudado > 0) { const fase = (t * 1.6 + i * 0.37) % 1; levRef = Math.sin(Math.min(1, fase / 0.7) * Math.PI) * (fase < 0.7 ? 1 : 0); Fw.y += levRef * 1.6 * grudado * (i < 4 ? 1 : 0.4); }
      // --- referencial da câmera (de costas, esfregando os olhos, desmaio, mostrando a migalha) ---
      let Hc = camM.clone ? HIP_CAM[i].clone().applyMatrix4(camM) : Hw;
      let Fc;
      if (t < 6) {
        const bate = 0.5 * Math.sin(t * (9 + i) + i * 1.7) + 0.3 * ruido(t + i * 3, 4);
        Fc = V([0.55, 0.95, 1.05][par] * lado + 0.3 * bate, -0.45 + [0.55, 0.0, -0.45][par] + 0.35 * bate, -2.1 - 0.35 * par + 0.25 * bate);
        const esf = janela(1.3, 1.5, 2.9, 3.1, t);            // esfregando os olhos
        if (par === 0 && esf > 0) Fc.lerp(V(0.32 * lado + 0.12 * Math.sin(t * 14 + lado), 0.05 + 0.1 * Math.cos(t * 14), -0.55), esf);
      } else if (t < 57) {                                    // mostrando a migalha para a chefe
        Fc = par === 0 ? V(0.42 * lado, -0.62, -1.5) : par === 1 ? V(2.0 * lado, -1.9, -1.2) : V(1.8 * lado, -2.1, 0.4);
      } else {                                                 // desmaio: patinhas pro alto, tremendo
        const tr = 0.15 * Math.sin(t * 31 + i * 2) * Math.exp(-Math.max(0, t - 58.9) * 1.5);
        Fc = V([0.55, 0.95, 1.05][par] * lado + tr, -0.4 + [0.55, 0.0, -0.45][par] + tr, -2.2 - 0.35 * par);
      }
      Fc.applyMatrix4(camM);
      const H = Hw.lerp(Hc, wCam), F = Fw.lerp(Fc, wCam);
      const C = H.clone().add(V(0, -0.22, 0)).addScaledVector(V(lado, 0, 0).applyQuaternion(wCam > 0.5 ? camera.quaternion : qB), 0.32);
      const fora = F.clone().sub(C); const foraH = fora.clone().setY(0);
      const fd = foraH.lengthSq() > 1e-6 ? foraH.normalize() : fora.normalize();
      const Ts = F.clone().addScaledVector(fd, -Ls[3] * 0.78).add(V(0, Ls[3] * 0.55, 0)).lerp(F.clone().addScaledVector(C.clone().sub(F).normalize(), Ls[3] * 0.9), wCam);
      const polo = fd.clone().add(V(0, 1.4, 0)).lerp(V(lado, 0, 0).applyQuaternion(camera.quaternion).add(V(0, 0, 0)), wCam);
      const { K, T: Tt } = ik2(C, Ts, Ls[1], Ls[2], polo);
      liga(p.ms[0], H, C, 2.2); liga(p.ms[1], C, K, 1.45); liga(p.ms[2], K, Tt, 1.5); liga(p.ms[3], Tt, F, 1.5);
      // fios de refrigerante
      if (false) { const fio = fiosRefri[i]; fio.visible = grudado > 0.2 && levRef > 0.05 && F.y - (c.p.y + 0.6) < 2.5 && F.y > c.p.y + 0.6; if (fio.visible) { const base = F.clone(); base.y = c.p.y + 0.6; const topo = F.clone(); const L2 = topo.distanceTo(base); fio.position.copy(base); fio.quaternion.setFromUnitVectors(UP, topo.clone().sub(base).normalize()); const r = 0.08 * (1 - levRef * 0.6); fio.scale.set(r, L2, r); } }
    });
    // antenas do POV (referencial da câmera)
    const fareja = janela(17.8, 18.0, 19.35, 19.5, t), murcha = janela(23.6, 23.9, 26.0, 26.6, t), alerta = Math.max(janela(27.0, 27.4, 33.4, 33.8, t), janela(37.3, 37.6, 39.7, 39.9, t), janela(55.4, 55.6, 57.6, 57.9, t));
    const panico = Math.max(janela(39.8, 39.9, 41.4, 41.6, t), janela(42.4, 42.6, 45.4, 45.6, t)), mole = smooth(58.3, 58.8, t) + (1 - smooth(1.0, 2.0, t)) * 0.7;
    const bate = Math.exp(-Math.max(0, t - T_BATE) * 5) * (t > T_BATE);
    for (const a of euAnt) {
      const sd = a.s, onda = 0.6 + 2.5 * fareja + 2 * panico;
      const base = V(0.36 * sd, 0.5, -0.05);
      let d1 = V(0.38 * sd, 0.78 - 0.35 * murcha + 0.15 * alerta - 0.3 * mole - 0.4 * bate, -0.5 + 0.3 * bate);
      d1.x += 0.08 * onda * ruido(t + sd * 3, 1.6); d1.y += 0.08 * onda * ruido(t + 5 + sd, 1.9);
      let d2 = V(0.12 * sd, -0.25 - 0.75 * fareja - 0.5 * murcha + 0.4 * alerta - 0.4 * mole, -1);
      d2.x += 0.15 * onda * ruido(t + 9 + sd * 7, 2.3); d2.y += 0.25 * fareja * Math.sin(t * 17 + sd) + 0.15 * onda * ruido(t + 2 + sd * 4, 2.1);
      const B0 = base.applyMatrix4(camM), Cc = camera.localToWorld(V(0.36 * sd, 0.5, -0.05).addScaledVector(d1.normalize(), 1.75));
      const dirW = d2.normalize().transformDirection(camM);
      liga(a.e, B0, Cc, 0.75); liga(a.f, Cc, Cc.clone().addScaledVector(dirW, 1.95), 0.6);
    }
    // mandíbulas do POV: abrem com a fala; fecham na migalha
    const bocaEu = bocaDe("EU", t), segura = janela(36.05, 36.2, 58.3, 58.5, t);
    for (const m of euMand) {
      m.m.position.set(0.2 * m.s, -0.86 + 0.12 * segura, -0.45);
      m.m.quaternion.setFromUnitVectors(UP, V(-0.1 * m.s, 0.2, -1).normalize());
      m.m.rotateZ(-m.s * (0.08 + bocaEu * 0.45 * (1 - segura) + 0.12 * Math.max(0, Math.sin(t * 5)) * janela(33.6, 33.8, 35.9, 36, t)) * 1);
      m.m.scale.set(m.s * 0.5, 0.5, 0.5);
    }
    migalha.visible = segura > 0.01;
    migalha.position.set(0, -0.6 - 0.08 * janela(52.8, 53.0, 54.0, 54.2, t) - 0.3 * (1 - segura), -0.98 + 0.1 * janela(52.8, 53, 54, 54.2, t));
    migalha.rotation.set(t * 0.2, 0.7, 0.3);
  }

  // ---------- EU em terceira pessoa: corpo inteiro posado como os outros personagens ----------
  function poseEu(t, cm) {
    const c = cm.corpo, de = cm.deitado;
    const fareja = janela(17.8, 18.0, 19.35, 19.5, t), murcha = janela(23.6, 23.9, 26.0, 26.6, t), alerta = Math.max(janela(27.0, 27.4, 33.4, 33.8, t), janela(37.3, 37.6, 39.7, 39.9, t), janela(55.4, 55.6, 57.6, 57.9, t));
    const panico = Math.max(janela(39.8, 39.9, 41.4, 41.6, t), janela(42.4, 42.6, 45.4, 45.6, t)), mole = smooth(58.3, 58.8, t) + (1 - smooth(1.0, 2.0, t)) * 0.7;
    const segura = janela(36.05, 36.2, 58.3, 58.5, t), grudado = janela(42.4, 42.55, 45.7, 45.95, t);
    const empurra = janela(33.7, 34.0, 35.95, 36.05, t), mostra = janela(52.7, 52.95, 54.0, 54.3, t), sobe = janela(45.45, 45.6, 45.8, 45.95, t);
    const g = {};
    if (de > 0) {                       // de costas: as seis patinhas se debatendo no ar
      for (let i = 0; i < 6; i++) { const par = i >> 1, lado = i & 1 ? 1 : -1;
        const bate = (t < 10 ? 0.6 * Math.sin(t * (9 + i) + i * 1.7) * (0.3 + 0.7 * janela(0.4, 0.8, 5.0, 5.3, t)) : 0.25 * Math.sin(t * 31 + i * 2) * Math.exp(-Math.max(0, t - 58.9) * 1.5));
        g[i] = { peso: de, v: V(lado * (1.8 + 0.5 * par) + 0.3 * bate, -3.4 - 0.4 * Math.abs(bate), [-3.2, -0.5, 2.0][par] + 0.6 * bate) }; }
    }
    if (empurra > 0) for (const i of [0, 1]) g[i] = { peso: empurra, v: V((i ? 1 : -1) * (0.9 + 0.1 * Math.sin(t * 23 + i)), 3.3, -5.0) };
    if (mostra > 0) for (const i of [0, 1]) g[i] = { peso: mostra, v: V((i ? 1 : -1) * 1.3, 2.9 + 0.2 * Math.sin(t * 6), -4.4) };
    if (sobe > 0) for (const i of [0, 1]) g[i] = { peso: sobe, v: V((i ? 1 : -1) * 1.2, 3.0, -5.2) };
    if (grudado > 0) for (let i = 0; i < 6; i++) { if (g[i]) continue; const par = i >> 1, lado = i & 1 ? 1 : -1, fase = (t * 1.6 + i * 0.37) % 1, lev = Math.sin(Math.min(1, fase / 0.7) * Math.PI) * (fase < 0.7 ? 1 : 0);
      g[i] = { peso: grudado * lev, v: V(lado * [3.0, 3.7, 3.4][par], 1.4, [-3.9, -0.5, 3.0][par]) }; }
    const rol = Math.PI * de;
    const pos = c.p.clone(); pos.y += 2.6 * de;
    const s = c.folha ? 0 : cm.s;
    const chao = c.interno || c.folha ? () => c.p.y : altSolo;
    eu.pose({ pos, yaw: cm.yawCorpo, s, t, roll: rol, pitch: 0, empina: 0.5 * empurra + 0.55 * mostra + 0.35 * sobe + 0.25 * alerta * (1 - de) + 0.15 * grudado * Math.abs(Math.sin(t * 7)),
      gesto: g, boca: bocaDe("EU", t) * (1 - segura), chao,
      antena: { onda: 0.6 + 2.5 * fareja + 2 * panico, sobe: 0.4 - 0.6 * murcha + 0.4 * alerta - 0.5 * mole - 0.6 * fareja, cai: 0.5 * murcha + 0.7 * mole + 0.5 * fareja, abre: 0.5 } });
    migalha.visible = segura > 0.01;
    migalha.position.set(0, 1.0 - 0.3 * (1 - segura), -4.05); migalha.rotation.set(t * 0.2, 0.7, 0.3);
  }

  function andarNPC(f, { pos, yaw, s, t, empina = 0, gesto = null, boca = 0, antena = null, pitch = 0, chao = altSolo }) {
    f.pose({ pos, yaw, s, t, empina, gesto, boca, antena, pitch, chao });
  }

  let quadroAnt = -1;
  function quadro(t) {
    t = clamp(t, 0, DUR);
    const interno = t < 17.45;
    camara.visible = interno; externo.visible = !interno; ceu.visible = !interno;
    // ---------- câmera ----------
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    const ca = poseCamera(Math.max(0, t - 1 / 120)); aplicaCamera(ca, camAnt);
    // ---------- luz ----------
    if (interno) {
      scene.environmentIntensity = 0.06; sol.intensity = 0; hemi.intensity = 0.1; hemi.color.set("#ffd2a0"); hemi.groundColor.set("#3a2414");
      luzVaga.intensity = 110 * (0.85 + 0.15 * Math.sin(t * 2.2)); luzTunel.intensity = 220 + 900 * smooth(15.5, 17.3, t); luzRaio.intensity = 1100;
      camara.userData.vgLuz.scale.setScalar(1 + 0.05 * Math.sin(t * 2.2)); camara.userData.cogLuzes.forEach((l, i) => (l.intensity = 45 * (0.85 + 0.15 * Math.sin(t * 1.7 + i)))); camara.userData.poeira.rotation.y = t * 0.02;
      renderer.toneMappingExposure = 1.0 + 1.6 * smooth(16.4, 17.4, t);
    } else {
      scene.environmentIntensity = 1.0; sol.intensity = 3.4; hemi.intensity = 0.5; hemi.color.set("#cfe6ff"); hemi.groundColor.set("#6b8a3a");
      luzVaga.intensity = luzTunel.intensity = luzRaio.intensity = 0; camara.userData.cogLuzes.forEach((l) => (l.intensity = 0));
      renderer.toneMappingExposure = 1.0 + 1.2 * (1 - smooth(17.45, 18.1, t)) - 0.15 * janela(37.2, 38.0, 41.3, 41.6, t);
    }
    const raioSombra = t > 36.8 && t < 42.5 ? 170 : 80;
    solEm(cm.p.clone().addScaledVector(cm.dir.clone().setY(0).normalize(), raioSombra * 0.4), raioSombra);
    ceuMat.uniforms.uT.value = t; uVento.value = t;
    // ---------- câmara: gota, chefe, dorminhocas ----------
    {
      const g0 = V(0.4, 24.6, 2), cair = clamp((t - 0.25) / 0.17);
      gota.visible = t < T.gota; const cresce = 0.6 + 0.8 * smooth(0, 0.25, t);
      gota.scale.set(cresce, cresce * (1.15 + 0.4 * cair), cresce); gota.position.copy(g0).add(V(0, -cresce - 1660 * 0.5 * Math.max(0, t - 0.25) ** 2 * 0.001 * 1000 / 1000, 0)); gota.position.y = lerp(g0.y - cresce, 1.6, cair * cair);
    }
    chefe.visivel = interno ? t > 5.9 : t > 50.0; pranch.visible = chefe.raiz.visible;
    dorminhocas.forEach((f) => (f.visivel = interno));
    if (interno) {
      const p = chefeCamara(t), eup = L(0, 0.5, 2);
      const anda = smooth(6.0, 7.8, t); const yaw = anda < 1 ? yawPara(L(-38, 0, -14), L(-9, 0, -4)) * (1 - smooth(7.3, 7.9, t)) + yawPara(p, eup) * smooth(7.3, 7.9, t) : yawPara(p, eup);
      const grita = janela(14.8, 14.95, 15.8, 16.2, t), fala = falando("CHEFE", t) ? 1 : 0;
      const g = {}; g[1] = { peso: grita, v: V(2.2, 3.4, -4.6) }; g[0] = { peso: 1, v: V(-0.9, 2.2, -4.1) };
      andarNPC(chefe, { pos: p, yaw: yaw + grita * 0.6, s: (p.distanceTo(L(-38, 0.6, -14))) + Math.abs(yaw) * 0.6, t, empina: 0.35 + 0.25 * fala + 0.4 * grita, gesto: g, boca: bocaDe("CHEFE", t), antena: { abre: 0.4, sobe: 0.5 + 0.3 * grita, onda: 0.6 + fala }, chao: () => CO.y + 0.55 });
      dorminhocas[0].pose({ pos: L(26, 0.2, 18), yaw: 2.4, s: 0, t: t * 0.3, pitch: 0, roll: 0.5, antena: { onda: 0.2, sobe: -0.1, cai: 0.4 }, chao: () => CO.y + 0.2 });
      dorminhocas[1].pose({ pos: L(-24, 0.2, 20), yaw: -0.6, s: 0, t: t * 0.3 + 4, roll: -0.4, antena: { onda: 0.2, sobe: -0.1, cai: 0.4 }, chao: () => CO.y + 0.2 });
    } else if (t > 50.0) {
      const p = CHEFE_F.clone(); p.y = altSolo(p.x, p.z); const yaw = yawPara(p, P_FALA);
      const espia = janela(50.9, 51.2, 52.4, 52.8, t) + janela(52.9, 53.2, 54.0, 54.4, t) * 1.2;
      const g = {}; g[0] = { peso: 1, v: V(-0.9, 2.2, -4.1) };
      andarNPC(chefe, { pos: p, yaw, s: 0, t, empina: 0.3 - 0.25 * espia, pitch: 0.18 * espia, gesto: g, boca: bocaDe("CHEFE", t), antena: { abre: 0.4, sobe: 0.3, onda: 0.4 } });
    }
    if (chefe.raiz.visible) { // prancheta na pata da frente
      chefe.raiz.updateMatrixWorld(true); pranch.position.copy(V(-0.75, 2.4, -4.3).applyMatrix4(chefe.raiz.matrixWorld)); pranch.quaternion.copy(chefe.raiz.getWorldQuaternion(new THREE.Quaternion())); pranch.rotateX(1.05); pranch.rotateY(0.35);
    }
    // ---------- trilha: colega e fila ----------
    const naTrilha = !interno && t < 34;
    colega.visivel = naTrilha; fila.forEach((f) => (f.visivel = naTrilha));
    if (naTrilha) {
      const p = posColega(t); const ahead = posColega(t + 0.05); let yaw = ahead.distanceToSquared(p) > 1e-6 ? yawPara(p, ahead) : yawPara(pB(sCol - 1), pB(sCol));
      const vira = janela(21.12, 21.5, 23.7, 24.1, t); yaw += Math.PI * 0.88 * vira;
      const reclama = janela(21.15, 21.4, 23.5, 23.8, t);
      const g = {}; g[0] = { peso: reclama, v: V(-1.0 + 0.6 * Math.sin(t * 6), 3.2, -4.4) }; g[1] = { peso: reclama, v: V(1.6, 3.6 + 0.5 * Math.sin(t * 7), -4.0) };
      let sc = Math.min(sCol, VB * Math.max(0, t - T_ANDA) + 8) + 3 * vira + (t > 24 ? 20 * (t - 24) : 0);
      // susto quando é atropelado
      const susto = Math.exp(-Math.max(0, t - T_BATE) * 7) * (t > T_BATE);
      andarNPC(colega, { pos: p.clone().addScaledVector(dirDe(yaw - Math.PI * 0.88 * vira, 0), 0.6 * susto + 4.5 * vira), yaw, s: sc, t, empina: 0.7 * reclama + 0.4 * susto, gesto: g, boca: bocaDe("COLEGA", t), antena: { abre: 0.5, sobe: 0.4 + 0.4 * reclama, onda: 0.5 + reclama } });
      // fila (duas faixas à direita da trilha)
      const comp = compB + 60;
      const pontoFila = (s, lat) => { let p, tg; if (s < compB - 20) { p = pB(s); tg = caminhoB.getTangentAt(clamp(s / compB)); } else { const fim = pB(compB - 20); const d = ACUCAR.clone().sub(fim).setY(0).normalize(); p = fim.addScaledVector(d, s - (compB - 20)); tg = d; } const ld = V(-tg.z, 0, tg.x).normalize(); p.addScaledVector(ld, lat); p.y = altSolo(p.x, p.z); return { p, tg }; };
      fila.forEach((f, i) => {
        const vai = i % 2 === 0, v = 21 + (i % 3) * 2; let s = ((i * 37.7 + (vai ? v : -v) * t) % comp + comp) % comp; s = Math.max(4, s);
        const { p, tg } = pontoFila(s, vai ? 6.5 : 12.5); const yaw = Math.atan2(tg.x, -tg.z) + (vai ? 0 : Math.PI);
        andarNPC(f, { pos: p, yaw, s: s * (vai ? 1 : -1) + 100, t: t + i, antena: { onda: 0.8 } });
      });
    }
    // ---------- piquenique: biscoito, tênis, refrigerante ----------
    if (!interno) {
      const pisou = t > T.pisao; biscoito.visible = !pisou; esmagado.visible = pisou;
      if (pisou) { const k = clamp((t - T.pisao) / 0.8); pedacos.forEach((m) => { const u = m.userData; const kk = expoOut(k); m.position.set(u.fim.x * (0.4 + 0.6 * kk), u.fim.y + u.sobe * 4 * k * (1 - k) * (1 - k), u.fim.z * (0.4 + 0.6 * kk)); m.rotation.set(u.rot.x * k, u.rot.y * k, u.rot.z * k); }); }
      tenis.visible = t > 36.8 && t < 50;
      if (tenis.visible) {
        const pt = posTenis(t), y = pt.y - BISC.y, xz = pt;
        tenis.position.copy(pt); tenis.rotation.set(0.25 * (1 - smooth(41.0, 41.45, t)), 0.6, 0.12 * (1 - smooth(41.0, 41.45, t)));
        tenis.castShadow = y < 60;
        const ss = smooth(36.8, 41.4, t) * (1 - smooth(41.5, 41.7, t)) * (1 - smooth(44.6, 46, t));
        sombraTenis.visible = ss > 0; sombraTenis.material.opacity = 0.62 * ss; sombraTenis.position.set(xz.x + 20, BISC.y + 0.25, xz.z + 30); sombraTenis.scale.set(320 - 160 * smooth(37, 41.3, t), 1, 380 - 160 * smooth(37, 41.3, t));
      } else sombraTenis.visible = false;
      // gota de refrigerante e poça
      const tg = T.gota_refri; const yP = altToalha(P_FUGA.x, P_FUGA.z);
      gotaRefri.visible = t > tg - 0.45 && t < tg; if (gotaRefri.visible) { const k = (t - (tg - 0.45)) / 0.45; gotaRefri.position.set(P_FUGA.x + 2.5, lerp(260, yP + 3, k * k), P_FUGA.z - 3); gotaRefri.scale.set(3.4, 4.6 + 2 * k, 3.4); }
      poca.visible = t > tg && t < 47; if (poca.visible) { const k = expoOut(clamp((t - tg) / 0.35)); poca.position.set(P_FUGA.x + 1.5, yP + 0.35, P_FUGA.z - 1.5); poca.scale.set(11 * k + 0.1, 1, 9.5 * k + 0.1); }
      bolhas.visible = t > tg && t < 46.5;
      if (bolhas.visible) { const m4 = new THREE.Matrix4(), r = rng(5); for (let i = 0; i < 80; i++) { const a = r() * 6.28, v = 6 + r() * 30, vy = 10 + r() * 40, dt = t - tg; let p;
        if (i < 40) { const k = Math.min(dt, 0.7); p = V(P_FUGA.x + 2 + Math.cos(a) * v * k, yP + 1 + vy * k - 110 * k * k, P_FUGA.z - 2 + Math.sin(a) * v * k); if (p.y < yP + 0.4) p.y = -1e4; const z0 = 0.2 + r() * 0.35; m4.compose(p, qB.identity(), V(z0, z0 * 1.3, z0)); }
        else { const per = 0.6 + r(), fase = ((dt + r() * per) % per) / per; p = V(P_FUGA.x + (r() - 0.5) * 18, yP + 0.6 + fase * 0.4, P_FUGA.z + (r() - 0.5) * 16); const sz = 0.15 + 0.25 * r(); m4.compose(p, qB.identity(), V(sz, sz, sz)); }
        bolhas.setMatrixAt(i, m4); } bolhas.instanceMatrix.needsUpdate = true; }
      rio.visible = t > 43.5; rio.geometry.setDrawRange(0, Math.max(0, Math.min(300, Math.floor(Math.max(frenteRio(t), t > T_PULA - 0.3 ? uFolha(t) + 0.3 : 0) * 300))) * 48); texOnda.offset.set(t * 0.4, t * 0.9);
      const pf = posFolha(t), uf = clamp(uFolha(t), 0.001, 0.999), tgf = caminhoRio.getTangentAt(uf);
      folhaBarco.position.copy(pf); folhaBarco.rotation.set(0.05 * Math.sin(t * 5), Math.atan2(-tgf.x, -tgf.z) + 0.25 * Math.sin(t * 1.7), 0.06 * Math.sin(t * 4.3));
      if (t > T_CHEGA) { folhaBarco.position.copy(posFolha(T_CHEGA)); }
      // borboleta passeando
      { const k = t * 0.25 + 1.3; borboleta.position.set(60 * Math.sin(k * 1.3) - 30, 70 + 25 * Math.sin(k * 2.1) + 6 * Math.sin(t * 9), -60 + 90 * Math.cos(k)); borboleta.rotation.y = -k * 1.3; const ab = 0.9 * Math.sin(t * 22); asaE.rotation.y = ab; asaD.rotation.y = -ab; }
    }
    // ---------- formigueiro: festa ----------
    const naFesta = !interno && t > 49.5;
    povo.forEach((f) => (f.visivel = naFesta));
    if (naFesta) {
      const festa = smooth(55.3, 55.6, t) * (1 - smooth(58.6, 59.4, t));
      povo.forEach((f, i) => {
        let a = f.ang; const p = V(Math.cos(a) * f.dist, 0, Math.sin(a) * f.dist);
        if (p.distanceTo(P_FALA) < 9 || p.distanceTo(CHEFE_F) < 7) p.add(V(9, 0, 9)); p.y = altSolo(p.x, p.z);
        const yaw = yawPara(p, P_FALA) + 0.3 * Math.sin(f.fase);
        const pula = festa * Math.max(0, Math.sin(t * 9 + f.fase)) * 1.2;
        const g = {}; g[0] = { peso: festa, v: V(-1.2, 4.2 + 0.8 * Math.sin(t * 12 + f.fase), -3.4) }; g[1] = { peso: festa, v: V(1.2, 4.2 + 0.8 * Math.sin(t * 12 + f.fase + 2), -3.4) };
        andarNPC(f, { pos: p.clone().add(V(0, pula, 0)), yaw, s: festa * t * 3, t: t + f.fase, empina: festa * 0.9, gesto: g, boca: festa * (0.5 + 0.5 * Math.sin(t * 11 + f.fase)), antena: { onda: 0.6 + 2 * festa, sobe: 0.4 + festa * 0.5 } });
      });
    }
    // ---------- eu ----------
    poseEu(t, cm);
    // ---------- foco, pós ----------
    uDof.uFoco.value = cm.foco;
    uDof.uK.value = 0.004;
    const s0 = camera.position.clone().project(camAnt); final.uniforms.uBlur.value.set(-s0.x * 0.5, -s0.y * 0.5).clampLength(0, 0.05);
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.015); }
    final.uniforms.uT.value = t;
    final.uniforms.uMolhado.value = 0;
    final.uniforms.uLaranja.value = 0;
    final.uniforms.uBranco.value = janela(16.9, 17.42, 17.46, 17.9, t) * 0.95;
    final.uniforms.uDesmaio.value = smooth(58.6, 59.5, t);
    final.uniforms.uPreto.value = smooth(59.45, 59.75, t);
    // ---------- desenha ----------
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far;
    renderer.setRenderTarget(rtDof); renderer.render(cenaDof, camOrto); renderer.setRenderTarget(null);
    composer.render();
    quadroAnt = t;
  }
  return { quadro };
}
