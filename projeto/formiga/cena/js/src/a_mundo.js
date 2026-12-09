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
