// Tsunami — POV na praia. 60 s, 9:16, desenhado em 1440x2560. Unidade = metro. O mar fica para -z.
// Contrato: criarCena(canvas, tempo) -> { quadro(t) } ; cada quadro é determinístico (nada depende do relógio).
// Gerado por: cat src/a_mundo.js src/b_pessoas.js src/c_camera.js src/d_quadro.js > cena.js
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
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
const texBrilho = canvasTex(128, 128, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.35, "rgba(255,255,255,0.5)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, w, w); });
const RUIDO_GLSL = `
  float hash3(vec3 p){ p=fract(p*0.3183099+.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float noise3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
    return mix(mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z); }
  float fbm3(vec3 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*noise3(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=.5; } return s/.97; }
  float fbm2(vec2 p){ return fbm3(vec3(p, 0.37)); }`;
const SOL = V(-0.42, 0.72, 0.55).normalize();          // direção do sol (atrás e à esquerda de quem olha o mar)
const CEU_GLSL = `
  uniform vec3 uSol;
  vec3 ceu(vec3 d){
    float h = max(d.y, 0.);
    vec3 c = mix(vec3(0.93, 0.80, 0.66), vec3(0.24, 0.47, 0.78), pow(h, 0.5));
    float s = max(dot(d, uSol), 0.);
    c += vec3(1., 0.92, 0.75) * (pow(s, 900.) * 60. + pow(s, 12.) * 0.25);
    if (d.y < 0.) c = mix(c, vec3(0.42, 0.55, 0.6), clamp(-d.y * 6., 0., 1.));
    return c; }`;

// ---------- relevo, mar e onda (funções do tempo usadas em todo lugar) ----------
const areiaY = (z) => (z >= -12 ? 0.012 * (z + 12) : Math.max(0.035 * (z + 12), -7));
const T_RECUA = [9.7, 12.9], NIVEL_BAIXO = -2.6;
const nivelMar = (t) => lerp(0, NIVEL_BAIXO, smooth(T_RECUA[0], T_RECUA[1], t));
const T_IMPACTO = 39.55, NIVEL_ENCHENTE = 2.85;
const ondaZ = (t) => -320 + 14.6 * (t - 16.6);                         // frente da onda (crista)
const ondaH = (t) => smooth(16.6, 19.6, t) * lerp(34, 40, smooth(19.6, 39.0, t));
const ondaCurva = (t) => smooth(29.0, 37.2, t);
const ondaBase = (t) => Math.max(nivelMar(t), areiaY(ondaZ(t)));
const P_TORRE = V(-4.5, 0, 31);                                         // posto de salva-vidas (centro)
const ALT_PLAT = 3.0;                                                   // altura da plataforma acima da areia

// ---------- montagem ----------
export async function criarCena(canvas, T) {
  const DUR = T.dur, PR = window.devicePixelRatio || 1, W = 1080, H = 1920;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(PR); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const COR_NEVOA = new THREE.Color().setRGB(0.86, 0.78, 0.7);
  scene.fog = new THREE.FogExp2(COR_NEVOA.clone(), 0.0011);
  const camera = new THREE.PerspectiveCamera(64, W / H, 0.05, 6000); scene.add(camera);
  const std = (cor, rug = 0.6, metal = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, metalness: metal, ...extra });
  const sombras = (o, cast = true, rec = true) => { o.traverse((m) => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = rec; } }); return o; };
  const M = {};
  const uTempo = { value: 0 }, uSol = { value: SOL.clone() };
  const uNevoa = { value: COR_NEVOA.clone() }, uDens = { value: 0.0011 };

  // ---------- texturas PBR ----------
  const tl = new THREE.TextureLoader();
  const carrega = async (n, srgb) => { const t = await tl.loadAsync(`assets/tex/${n}`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  async function pbr(nome, { tam = 1, rug = 1, ns = 1, cor = "#ffffff" } = {}) {
    const [map, normalMap, roughnessMap] = await Promise.all([carrega(nome + ".jpg", true), carrega(nome + "_n.png", false), carrega(nome + "_r.jpg", false)]);
    const m = new THREE.MeshStandardMaterial({ map, normalMap, roughnessMap, roughness: rug, color: cor, normalScale: new THREE.Vector2(ns, ns) });
    m.userData.tam = tam; return m;
  }
  [M.areia, M.madeira, M.concreto, M.casca, M.reboco, M.asfalto] = await Promise.all([pbr("areia", { tam: 2.2, ns: 1.0 }), pbr("madeira", { tam: 1.4, ns: 0.6 }), pbr("concreto", { tam: 2, ns: 0.6 }), pbr("casca", { tam: 0.8, ns: 1.4 }), pbr("reboco", { tam: 2.2, ns: 0.5 }), pbr("asfalto", { tam: 4, ns: 0.6 })]);
  function caixaG(w, h, d, tam = 1) {
    const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv, dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
    for (let f = 0; f < 6; f++) for (let i = 0; i < 4; i++) { const k = f * 4 + i; uv.setXY(k, uv.getX(k) * dims[f][0] / tam, uv.getY(k) * dims[f][1] / tam); }
    return g;
  }
  const caixa = (w, h, d, x, y, z, mat, pai = scene) => { const m = new THREE.Mesh(caixaG(w, h, d, mat.userData?.tam || 1), mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; pai.add(m); return m; };
  const cil = (r1, r2, h, mat, seg = 12) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), mat); m.castShadow = m.receiveShadow = true; return m; };

  // ---------- céu (gradiente + sol + nuvens) e ambiente para reflexos ----------
  const matCeu = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uSol, uTempo },
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); vec4 p = modelViewMatrix*vec4(position,1.); gl_Position = projectionMatrix*p; gl_Position.z = gl_Position.w*0.9999; }`,
    fragmentShader: `${RUIDO_GLSL} ${CEU_GLSL} uniform float uTempo; varying vec3 vD;
      void main(){ vec3 d = normalize(vD); vec3 c = ceu(d);
        if (d.y > 0.0) { vec2 p = d.xz / (d.y + 0.08) * 1.3 + vec2(uTempo*0.004, 0.);
          float n = fbm2(p*1.1) * 0.7 + fbm2(p*3.7 + 4.) * 0.3;
          float cob = smoothstep(0.58, 0.6, n) * smoothstep(0.0, 0.12, d.y) * (1. - smoothstep(0.5, 0.9, d.y));
          float borda = smoothstep(0.58, 0.6, n) * (1. - smoothstep(0.6, 0.625, n));   // traço da nuvem (desenho)
          float lum = 0.86 + 0.3 * step(0.55, fbm2(p*2.3 + vec2(0.3, 0.9))) + 0.12 * step(0.66, n);
          vec3 nuvem = vec3(1.02, 1.0, 0.97) * lum * 1.15 + vec3(1.,0.9,0.7)*pow(max(dot(d,uSol),0.),6.)*0.4;
          c = mix(c, nuvem, cob * 0.95); c = mix(c, vec3(0.42, 0.36, 0.34), borda * 0.55 * smoothstep(0.0, 0.1, d.y)); }
        gl_FragColor = vec4(c, 1.); }` });
  const ceuM = new THREE.Mesh(new THREE.SphereGeometry(4000, 48, 24), matCeu); ceuM.frustumCulled = false; scene.add(ceuM);
  { const envCena = new THREE.Scene(); const s2 = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { uSol },
      vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
      fragmentShader: `${CEU_GLSL} varying vec3 vD; void main(){ vec3 d = normalize(vD); vec3 c = ceu(d); if(d.y<0.) c = mix(vec3(0.62,0.55,0.42), vec3(0.2,0.42,0.48), smoothstep(-0.05,-0.3,d.y)); gl_FragColor = vec4(min(c, vec3(8.)), 1.); }` }));
    envCena.add(s2); const pmrem = new THREE.PMREMGenerator(renderer); scene.environment = pmrem.fromScene(envCena, 0, 0.1, 500).texture; scene.environmentIntensity = 0.75; }

  // ---------- luz ----------
  const hemi = new THREE.HemisphereLight("#bcdcf0", "#d9c29a", 0.55); scene.add(hemi);
  const sol = new THREE.DirectionalLight("#fff3df", 3.1); scene.add(sol); scene.add(sol.target);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, { left: -34, right: 34, top: 34, bottom: -34, near: 1, far: 260 }); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.04; sol.shadow.radius = 3;
  const solEm = (c) => { sol.target.position.copy(c); sol.position.copy(c).addScaledVector(SOL, 120); sol.target.updateMatrixWorld(); };

  // ---------- areia (relevo pela função areiaY), molhada perto da água ----------
  const uMolhado = { value: 0.12 }, uEnchente = { value: 0 };
  { const g = new THREE.PlaneGeometry(900, 420, 180, 420); g.rotateX(-Math.PI / 2); g.translate(0, 0, -150);
    const p = g.attributes.position, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, areiaY(z) + 0.05 * n1(x * 0.21 + z * 0.13) + 0.025 * n1(x * 0.9 - z * 0.7)); uv.setXY(i, x / M.areia.userData.tam, -z / M.areia.userData.tam); }
    g.computeVertexNormals();
    const m = M.areia.clone(); m.color.set("#f1e2c4");
    m.onBeforeCompile = (sh) => {
      sh.uniforms.uMolhado = uMolhado; sh.uniforms.uEnchente = uEnchente;
      sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vMundo;").replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\nvMundo = (modelMatrix*vec4(transformed,1.)).xyz;");
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vMundo; uniform float uMolhado, uEnchente; ${RUIDO_GLSL}`)
        .replace("#include <map_fragment>", `#include <map_fragment>
          float molh = max(1. - smoothstep(uMolhado - 0.06, uMolhado + 0.08 + 0.05*noise3(vMundo*0.7), vMundo.y), uEnchente);
          diffuseColor.rgb *= mix(1., 0.62, molh);
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(0.92,0.97,1.0), molh);`)
        .replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.28, molh);`);
    };
    const chao = new THREE.Mesh(g, m); chao.receiveShadow = true; scene.add(chao); M.chao = chao; }

  // ---------- água: mar, enchente e a onda (shader próprio: cor pela profundidade, reflexo do céu, espuma) ----------
  const AGUA_GLSL = `${RUIDO_GLSL} ${CEU_GLSL}
    uniform float uTempo, uDens; uniform vec3 uNevoa;
    float areiaY(float z){ return z >= -12. ? 0.012*(z+12.) : max(0.035*(z+12.), -7.); }
    vec3 normalOnda(vec2 p, float amp){
      float e = 0.08; float t = uTempo;
      float h0 = fbm2(p*0.35 + vec2(t*0.05, t*0.07)) + 0.5*fbm2(p*1.3 - vec2(t*0.12, -t*0.09));
      float hx = fbm2((p+vec2(e,0.))*0.35 + vec2(t*0.05, t*0.07)) + 0.5*fbm2((p+vec2(e,0.))*1.3 - vec2(t*0.12, -t*0.09));
      float hz = fbm2((p+vec2(0.,e))*0.35 + vec2(t*0.05, t*0.07)) + 0.5*fbm2((p+vec2(0.,e))*1.3 - vec2(t*0.12, -t*0.09));
      return normalize(vec3((h0-hx)/e*amp, 1., (h0-hz)/e*amp)); }
    vec3 toonAgua(vec3 c){ float l = dot(c, vec3(0.3,0.55,0.15)) + 1e-4; float q = (floor(l*6.) + smoothstep(0.35, 0.65, fract(l*6.))) / 6.; return mix(c, c*q/l, 0.75); }
    vec3 aplicaNevoa(vec3 c, float dist){ float f = 1. - exp(-uDens*uDens*dist*dist); return mix(c, uNevoa, f); }`;
  const uNivel = { value: 0 };
  const matMar = new THREE.ShaderMaterial({ transparent: true, depthWrite: true, uniforms: { uTempo, uSol, uNevoa, uDens, uNivel, uTurvo: { value: 0 }, uEspuma: { value: 1 } },
    vertexShader: `varying vec3 vM; void main(){ vec4 w = modelMatrix*vec4(position,1.); vM = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `${AGUA_GLSL} uniform float uNivel, uTurvo, uEspuma; varying vec3 vM;
      void main(){
        vec3 V = normalize(cameraPosition - vM); float dist = length(cameraPosition - vM);
        float prof = vM.y - areiaY(vM.z);
        float amp = mix(0.35, 0.08, smoothstep(30., 400., dist));
        vec3 N = normalOnda(vM.xz, amp * (1. + uTurvo));
        float fr = 0.02 + 0.98*pow(1. - max(dot(N, V), 0.), 5.);
        vec3 R = reflect(-V, N); R.y = abs(R.y);
        vec3 refl = ceu(R);
        vec3 raso = vec3(0.12, 0.62, 0.58), fundo = vec3(0.02, 0.18, 0.30);
        vec3 agua = mix(raso, fundo, smoothstep(0.5, 9., prof));
        agua = mix(agua, vec3(0.32, 0.36, 0.22), uTurvo);
        vec3 c = agua * (0.35 + 0.65*max(dot(N, uSol), 0.)) + refl*fr;
        // espuma: na beira (lava e volta) e manchas soltas
        float onda = sin(vM.z*0.9 + uTempo*1.6 + noise3(vec3(vM.xz*0.2, uTempo*0.2))*4.)*0.5 + 0.5;
        float beira = (1. - smoothstep(0.0, 0.35 + 0.25*onda, prof)) * uEspuma;
        float manchas = smoothstep(0.62, 0.8, fbm2(vM.xz*0.6 + vec2(uTempo*0.1, uTempo*0.03))) * (0.25 + uTurvo*1.2);
        float esp = clamp(beira * smoothstep(0.35, 0.6, fbm2(vM.xz*1.8 + uTempo*0.3)) * 1.6 + manchas * smoothstep(0.45, 0.6, fbm2(vM.xz*4.)), 0., 1.);
        c = mix(c, vec3(0.95, 0.97, 0.96) * (0.6 + 0.5*max(dot(N, uSol), 0.)), esp);
        c = aplicaNevoa(toonAgua(c), dist);
        float a = mix(smoothstep(0.0, 0.9, prof), 1., max(uTurvo, esp));
        gl_FragColor = vec4(c, clamp(a + fr*0.4, 0., 1.)); }` });
  const mar = new THREE.Mesh(new THREE.PlaneGeometry(6000, 3400, 1, 1).rotateX(-Math.PI / 2).translate(0, 0, -1400), matMar); mar.renderOrder = 1; scene.add(mar);
  // enchente: mesma água, mais turva, cobrindo tudo (aparece depois da onda)
  const matEnchente = matMar.clone(); matEnchente.uniforms = { ...matMar.uniforms, uTurvo: { value: 0.55 }, uEspuma: { value: 0 }, uNivel };
  const enchente = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1600, 1, 1).rotateX(-Math.PI / 2), matEnchente); enchente.position.y = NIVEL_ENCHENTE; enchente.visible = false; enchente.renderOrder = 1; scene.add(enchente);

  // a onda: folha (largura x perfil) refeita a cada quadro a partir de um perfil com crista e lábio
  const OX = 220, OU = 64, LARG = 1100;
  const PERFIL_LISO = [[-9, 0.32], [-5, 0.36], [-2.6, 0.5], [-1.2, 0.78], [-0.45, 0.96], [0, 1.0], [0.3, 0.96], [0.55, 0.86], [0.75, 0.72], [0.9, 0.6], [1.05, 0.47], [1.25, 0.33], [1.5, 0.19], [1.85, 0.07], [2.3, 0.0]];
  const PERFIL_LABIO = [[-9, 0.32], [-5, 0.36], [-2.6, 0.5], [-1.2, 0.8], [-0.45, 0.98], [0, 1.04], [0.32, 1.06], [0.6, 0.97], [0.78, 0.78], [0.66, 0.66], [0.46, 0.7], [0.32, 0.6], [0.3, 0.35], [0.42, 0.1], [0.75, 0.0]];
  const gOnda = new THREE.BufferGeometry();
  const posO = new Float32Array(OX * OU * 3), uO = new Float32Array(OX * OU);
  const idxO = []; for (let i = 0; i < OX - 1; i++) for (let j = 0; j < OU - 1; j++) { const a = i * OU + j, b = (i + 1) * OU + j; idxO.push(a, b, a + 1, b, b + 1, a + 1); }
  for (let i = 0; i < OX; i++) for (let j = 0; j < OU; j++) uO[i * OU + j] = j / (OU - 1);
  gOnda.setAttribute("position", new THREE.BufferAttribute(posO, 3)); gOnda.setAttribute("aU", new THREE.BufferAttribute(uO, 1)); gOnda.setIndex(idxO);
  const catmull = (P, u) => { const n = P.length - 1, s = clamp(u) * n, i = Math.min(n - 1, Math.floor(s)), f = s - i; const p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(n, i + 2)];
    const c = (a, b, cc, d) => 0.5 * ((2 * b) + (-a + cc) * f + (2 * a - 5 * b + 4 * cc - d) * f * f + (-a + 3 * b - 3 * cc + d) * f * f * f); return [c(p0[0], p1[0], p2[0], p3[0]), c(p0[1], p1[1], p2[1], p3[1])]; };
  const uOnda = { value: 0 };
  const matOnda = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uTempo, uSol, uNevoa, uDens, uOndaH: uOnda, uOndaB: { value: 0 } },
    vertexShader: `attribute float aU; varying float vU; varying vec3 vM; void main(){ vU = aU; vec4 w = modelMatrix*vec4(position,1.); vM = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `${AGUA_GLSL} uniform float uOndaH, uOndaB; varying float vU; varying vec3 vM;
      void main(){
        vec3 Ng = normalize(cross(dFdx(vM), dFdy(vM))); vec3 V = normalize(cameraPosition - vM); if (dot(Ng, V) < 0.) Ng = -Ng;
        float dist = length(cameraPosition - vM);
        vec3 pn = normalOnda(vec2(vM.x, vM.y*1.6 + vM.z), 0.5);
        vec3 N = normalize(Ng + (pn - vec3(0.,1.,0.)) * 0.6);
        float fr = 0.02 + 0.98*pow(1. - max(dot(N, V), 0.), 5.);
        float t = uTempo;
        vec3 R = reflect(-V, N); R.y = abs(R.y);
        // face: verde-água translúcido perto da crista, azul-escuro embaixo
        float alt = clamp((vM.y - uOndaB) / max(uOndaH, 1.), 0., 1.2);
        vec3 corpo = mix(vec3(0.02, 0.2, 0.34), vec3(0.1, 0.62, 0.6), smoothstep(0.2, 0.95, alt));
        
        corpo += vec3(0.1, 0.5, 0.42) * pow(max(dot(-V, uSol) * 0.5 + 0.5, 0.), 4.) * smoothstep(0.5, 1., alt) * 0.8;
        vec3 c = corpo * (0.45 + 0.55*max(dot(N, uSol), 0.)) + ceu(R)*fr;
        float dentro = (1. - smoothstep(0.55, 0.7, vU)) * smoothstep(0.45, 0.5, vU) * step(0.5, -dot(Ng, vec3(0.,1.,0.)) + 0.5);
        if (!gl_FrontFacing || dot(Ng, vec3(0.,1.,0.)) < -0.2) c = vec3(0.06, 0.42, 0.44) * (0.8 + 0.5*fbm2(vec2(vM.x*0.2, vM.z*0.2 + t*0.4))) + vec3(0.25,0.55,0.5)*0.25;
        // espuma: crista e lábio brancos, riscos descendo pela face, pé da onda borbulhando
        float crista = smoothstep(0.36, 0.46, vU) * (1. - smoothstep(0.52, 0.62, vU)) + smoothstep(0.58, 0.7, vU) * (1. - smoothstep(0.7, 0.8, vU)) * 0.7;
        float riscos = smoothstep(0.62, 0.85, fbm2(vec2(vM.x*0.35, vM.y*0.06 - t*0.9))) * smoothstep(0.62, 0.9, vU) * 0.6;
        float pe = smoothstep(0.86, 0.99, vU);
        float turb = fbm2(vec2(vM.x*0.5, vM.y*0.5 + vM.z*0.5) + t*0.7);
        float esp = clamp(crista * smoothstep(0.3, 0.55, turb + 0.12) * 1.3 + riscos + pe * smoothstep(0.35, 0.6, turb), 0., 1.);
        c = mix(c, vec3(0.96, 0.98, 0.98) * (0.55 + 0.55*max(dot(N, uSol), 0.)), esp);
        gl_FragColor = vec4(aplicaNevoa(toonAgua(c), dist), 1.); }`,
  });
  const onda = new THREE.Mesh(gOnda, matOnda); onda.frustumCulled = false; scene.add(onda);
  function atualizaOnda(t) {
    const Hh = ondaH(t), zf = ondaZ(t), b = ondaBase(t), cu = ondaCurva(t);
    onda.visible = Hh > 0.05 && t < T_IMPACTO + 0.15;
    if (!onda.visible) return;
    uOnda.value = Hh; matOnda.uniforms.uOndaB.value = b;
    const prof = [];
    for (let j = 0; j < OU; j++) { const u = j / (OU - 1); const a = catmull(PERFIL_LISO, u), c = catmull(PERFIL_LABIO, u); prof.push([lerp(a[0], c[0], cu), lerp(a[1], c[1], cu)]); }
    for (let i = 0; i < OX; i++) {
      const fx = i / (OX - 1), x = (fx - 0.5) * LARG;
      const varia = 1 + 0.12 * n1(x * 0.012 + 3) + 0.05 * n1(x * 0.05 + t * 0.3);
      const atras = 0.006 * x * x / 100;                                 // a onda é levemente curva
      for (let j = 0; j < OU; j++) {
        const [s, y] = prof[j]; const k = (i * OU + j) * 3; const hh = Hh * varia;
        const tremor = j > OU * 0.45 ? 0.35 * n1(x * 0.3 + j * 0.7 + t * 3.0) : 0;
        posO[k] = x; posO[k + 1] = b + y * hh + tremor; posO[k + 2] = zf + s * hh - atras;
      }
    }
    gOnda.attributes.position.needsUpdate = true;
  }
  // borrifo: névoa branca que sobe da crista
  const NB = 420, borrifo = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: texBrilho, transparent: true, opacity: 0.55, depthWrite: false, color: "#f4f8f8", fog: true }), NB);
  borrifo.frustumCulled = false; scene.add(borrifo);
  const rB = rng(77), dadosB = Array.from({ length: NB }, () => ({ x: (rB() - 0.5) * 700, f: rB(), v: 0.6 + rB() * 0.8, s: 0.6 + rB() }));

  // ---------- objetos da praia ----------
  const listra = (cores, n = 8, larg = 512) => canvasTex(larg, 64, (g, w, h) => { for (let i = 0; i < n; i++) { g.fillStyle = cores[i % cores.length]; g.fillRect(i * w / n, 0, w / n + 1, h); } });
  const CORES_SOL = [["#e8352e", "#ffffff"], ["#1c6fd1", "#ffd23a"], ["#ff8a1e", "#ffffff"], ["#16a37f", "#fff3c8"], ["#e83f86", "#ffe14a"], ["#6b3fd6", "#ffffff"], ["#ffd23a", "#1c9fd1"]];
  function guardaSol(cores, inclina = 0) {
    const g = new THREE.Group(); const tex = listra(cores, 12);
    const lona = new THREE.Mesh(new THREE.ConeGeometry(1.15, 0.42, 24, 1, true), new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: 0.85 }));
    lona.position.y = 2.15; g.add(lona);
    const haste = cil(0.018, 0.018, 2.3, std("#d9d6cf", 0.4, 0.6)); haste.position.y = 1.0; g.add(haste);
    const borda = new THREE.Mesh(new THREE.TorusGeometry(1.13, 0.012, 4, 24), std(cores[0], 0.8)); borda.rotation.x = Math.PI / 2; borda.position.y = 1.94; g.add(borda);
    g.rotation.z = inclina; return sombras(g);
  }
  function cadeira(cor) {
    const g = new THREE.Group(), tex = listra([cor, "#ffffff"], 6, 256), lona = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9, side: THREE.DoubleSide }), al = std("#cfd2d4", 0.35, 0.8);
    const assento = new THREE.Mesh(new THREE.PlaneGeometry(0.55, 0.5, 1, 4), lona); assento.rotation.x = -Math.PI / 2 + 0.12; assento.position.set(0, 0.28, 0); g.add(assento);
    const encosto = new THREE.Mesh(new THREE.PlaneGeometry(0.55, 0.6), lona); encosto.rotation.x = -0.45; encosto.position.set(0, 0.52, 0.32); g.add(encosto);
    for (const s of [-1, 1]) { const p1 = cil(0.012, 0.012, 0.72, al, 6); p1.position.set(0.28 * s, 0.32, 0.12); p1.rotation.x = 0.55; g.add(p1); const p2 = cil(0.012, 0.012, 0.6, al, 6); p2.position.set(0.28 * s, 0.25, -0.05); p2.rotation.x = -0.6; g.add(p2); }
    return sombras(g);
  }
  function isopor(w = 0.55, h = 0.4, d = 0.38, texto = null) {
    const g = new THREE.Group();
    const corpo = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, 0.03), new THREE.MeshStandardMaterial({ color: "#f2f1ec", roughness: 0.95, map: texto ? canvasTex(512, 256, (c, W2, H2) => { c.fillStyle = "#f4f3ee"; c.fillRect(0, 0, W2, H2); c.fillStyle = "#d8262a"; c.font = "bold 92px sans-serif"; c.textAlign = "center"; c.fillText(texto[0], W2 / 2, 120); c.fillStyle = "#1c5fc4"; c.font = "bold 50px sans-serif"; c.fillText(texto[1], W2 / 2, 200); }) : null }));
    corpo.position.y = h / 2; g.add(corpo);
    const tampa = new THREE.Mesh(new RoundedBoxGeometry(w + 0.02, 0.06, d + 0.02, 3, 0.02), std("#1c6fd1", 0.6)); tampa.position.y = h + 0.02; g.add(tampa);
    return sombras(g);
  }
  function toalha(cores) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.7), new THREE.MeshStandardMaterial({ map: listra(cores, 7, 256), roughness: 0.95 }));
    m.rotation.x = -Math.PI / 2; m.receiveShadow = true; return m;
  }
  // folha de coqueiro: tira com folíolos desenhados (alfa)
  const texFolha = canvasTex(256, 1024, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = "#5c6e2a"; g.lineWidth = 7; g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.stroke();
    for (let y = 20; y < h - 10; y += 13) { const L = (w / 2 - 6) * Math.sin(Math.PI * Math.min(1, (y / h) * 1.15)); const cor = ["#3f7a22", "#4f8c2a", "#356a1c", "#5f9a34"][(y / 13) % 4 | 0]; g.strokeStyle = cor; g.lineWidth = 6;
      for (const s of [-1, 1]) { g.beginPath(); g.moveTo(w / 2, y); g.quadraticCurveTo(w / 2 + s * L * 0.5, y + 14, w / 2 + s * L, y + 34); g.stroke(); } } });
  const matFolha = new THREE.MeshStandardMaterial({ map: texFolha, alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.7 });
  function coqueiro(alt, curva, rot, sem) {
    const g = new THREE.Group(), r = rng(sem);
    const pts = []; for (let i = 0; i <= 10; i++) { const k = i / 10; pts.push(V(curva * k * k, alt * k, 0)); }
    const cur = new THREE.CatmullRomCurve3(pts);
    const tronco = new THREE.Mesh(new THREE.TubeGeometry(cur, 24, 0.16, 10), M.casca.clone()); tronco.material.color.set("#b9a58a");
    { const uv = tronco.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * alt * 3, uv.getY(i) * 1.2); }
    g.add(tronco); const topo = cur.getPoint(1);
    const cocos = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), std("#5f7a2a", 0.6)); for (let i = 0; i < 5; i++) { const c = cocos.clone(); c.position.copy(topo).add(V(Math.cos(i * 1.3) * 0.2, -0.25, Math.sin(i * 1.3) * 0.2)); g.add(c); }
    for (let i = 0; i < 11; i++) {
      const L = 3.2 + r() * 1.2, gf = new THREE.PlaneGeometry(0.9, L, 1, 8); gf.translate(0, L / 2, 0);
      const p = gf.attributes.position; for (let k = 0; k < p.count; k++) { const y = Math.max(0, p.getY(k) / L); p.setZ(k, -Math.pow(y, 1.6) * L * 0.55); p.setX(k, p.getX(k) * (1 - y * 0.2)); }
      gf.computeVertexNormals(); const f = new THREE.Mesh(gf, matFolha); f.position.copy(topo);
      f.rotation.set(0, i * 0.57 + r() * 0.3, 0); f.rotateX(-0.6 - r() * 0.7); g.add(f);
    }
    g.rotation.y = rot; return sombras(g);
  }
  const praia = new THREE.Group(); scene.add(praia);   // tudo que a onda leva (some depois)
  const rP = rng(9);
  // guarda-sóis, cadeiras, toalhas e isopores espalhados (longe do caminho da câmera)
  const GS = [[-7, 3], [8, 7], [14, 2], [-15, 8], [-22, 1], [22, 9], [30, 4], [-30, 6], [5, 15], [-12, 17], [18, 18], [-38, 14], [40, 13], [-50, 4], [52, 6], [-8, -4], [12, -6]];
  GS.forEach(([x, z], i) => {
    const gs = guardaSol(CORES_SOL[i % CORES_SOL.length], (rP() - 0.5) * 0.15); gs.position.set(x, areiaY(z), z); praia.add(gs);
    if (i % 2 === 0) { const c = cadeira(CORES_SOL[(i + 2) % 7][0]); c.position.set(x + 0.6, areiaY(z), z + 0.4); c.rotation.y = Math.PI + (rP() - 0.5) * 0.6; praia.add(c); }
    const tw = toalha(CORES_SOL[(i + 3) % 7].concat(["#ffffff"])); tw.position.set(x - 0.7, areiaY(z) + 0.02, z + 0.6); tw.rotation.z = (rP() - 0.5) * 0.8; praia.add(tw);
    if (i % 3 === 1) { const is = isopor(); is.position.set(x + 0.9, areiaY(z), z - 0.5); is.rotation.y = rP() * 3; praia.add(is); }
  });
  // a cadeira e o guarda-sol do protagonista
  const P_CADEIRA = V(1.2, areiaY(-3.4), -3.4);
  const meuSol = guardaSol(["#ffd23a", "#e8352e"], 0.08); meuSol.position.set(P_CADEIRA.x + 1.9, areiaY(P_CADEIRA.z + 1.2), P_CADEIRA.z + 1.2); praia.add(meuSol);
  const minhaCadeira = cadeira("#1c9fd1"); minhaCadeira.position.copy(P_CADEIRA); minhaCadeira.rotation.y = 0; praia.add(minhaCadeira);
  { const tw = toalha(["#16a37f", "#ffffff", "#ffd23a"]); tw.position.set(P_CADEIRA.x - 0.9, P_CADEIRA.y + 0.02, P_CADEIRA.z + 0.2); praia.add(tw); }
  // chinelos ao lado da cadeira
  for (const s of [-1, 1]) { const ch = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.02, 0.26, 2, 0.01), std("#2a7ad6", 0.7)); ch.position.set(P_CADEIRA.x + 0.4 + s * 0.07, P_CADEIRA.y + 0.01, P_CADEIRA.z - 0.6); ch.rotation.y = s * 0.2; ch.castShadow = true; praia.add(ch); }

  // quiosques com teto de palha
  const texPalha = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#b08a4a"; g.fillRect(0, 0, w, h); const r = rng(3); for (let i = 0; i < 2600; i++) { g.strokeStyle = ["#c9a560", "#8a6a34", "#d8b978", "#9c7a3e"][i % 4]; g.lineWidth = 1 + r() * 2; const x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 6, y + 14 + r() * 20); g.stroke(); } });
  texPalha.wrapS = texPalha.wrapT = THREE.RepeatWrapping; texPalha.repeat.set(6, 2);
  function quiosque(x, z, nome) {
    const g = new THREE.Group(); g.position.set(x, areiaY(z), z);
    const teto = new THREE.Mesh(new THREE.ConeGeometry(3.6, 1.6, 10, 1, true), new THREE.MeshStandardMaterial({ map: texPalha, side: THREE.DoubleSide, roughness: 1 })); teto.position.y = 3.3; g.add(teto);
    for (let i = 0; i < 6; i++) { const p = cil(0.09, 0.1, 2.6, M.madeira); const a = i / 6 * Math.PI * 2; p.position.set(Math.cos(a) * 2.6, 1.3, Math.sin(a) * 2.6); g.add(p); }
    const balcao = caixa(3.4, 1.05, 0.7, 0, 0.52, -1.2, M.madeira, g);
    const placa = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.55), new THREE.MeshStandardMaterial({ roughness: 0.8, map: canvasTex(512, 110, (c, w, h) => { c.fillStyle = "#1c6fd1"; c.fillRect(0, 0, w, h); c.fillStyle = "#ffd23a"; c.font = "bold 64px sans-serif"; c.textAlign = "center"; c.fillText(nome, w / 2, 78); }) }));
    placa.position.set(0, 2.45, -2.62); placa.rotation.y = Math.PI; g.add(placa);
    for (let i = 0; i < 3; i++) { const m = cil(0.45, 0.45, 0.03, std("#ffffff", 0.5)); m.position.set(-2 + i * 2, 0.72, -3.6); g.add(m); const pe = cil(0.03, 0.03, 0.72, std("#ffffff", 0.5), 6); pe.position.set(-2 + i * 2, 0.36, -3.6); g.add(pe); }
    praia.add(sombras(g)); return g;
  }
  quiosque(9, 38, "QUIOSQUE DO MAR"); quiosque(-26, 39, "BAR DA ONDA"); quiosque(36, 40, "COCO GELADO");
  // posto de salva-vidas (escada virada para o mar)
  const torre = new THREE.Group(); torre.position.set(P_TORRE.x, areiaY(P_TORRE.z), P_TORRE.z); scene.add(torre);
  { const madB = M.madeira.clone(); madB.color.set("#f2efe8");
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const p = caixa(0.14, ALT_PLAT + 0.1, 0.14, sx * 0.95, (ALT_PLAT + 0.1) / 2, sz * 0.95, madB, torre); p.rotation.z = -sx * 0.04; p.rotation.x = sz * 0.04; }
    caixa(2.3, 0.1, 2.3, 0, ALT_PLAT, 0, M.madeira, torre);
    for (const [sx, sz, w, d] of [[0, 1, 2.3, 0.06], [-1, 0, 0.06, 2.3], [1, 0, 0.06, 2.3]]) caixa(w, 0.08, d, sx * 1.12, ALT_PLAT + 1.0, sz * 1.12, madB, torre);
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) caixa(0.07, 1.0, 0.07, sx * 1.12, ALT_PLAT + 0.5, sz * 1.12, madB, torre);
    const cab = caixa(1.6, 1.5, 1.2, 0, ALT_PLAT + 0.8, 0.45, std("#e8352e", 0.7), torre);
    caixa(1.8, 0.08, 1.4, 0, ALT_PLAT + 1.6, 0.45, std("#f2efe8", 0.7), torre);
    const placa = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.4), new THREE.MeshStandardMaterial({ map: canvasTex(512, 128, (c, w, h) => { c.fillStyle = "#ffd23a"; c.fillRect(0, 0, w, h); c.fillStyle = "#c81e1e"; c.font = "bold 70px sans-serif"; c.textAlign = "center"; c.fillText("SALVA-VIDAS", w / 2, 92); }) }));
    placa.position.set(0, ALT_PLAT + 1.25, -0.16); placa.rotation.y = Math.PI; torre.add(placa);
    // bandeira vermelha
    const mastro = cil(0.025, 0.025, 2.2, std("#d9d6cf", 0.4, 0.6), 6); mastro.position.set(1.15, ALT_PLAT + 3.2, 1.15); torre.add(mastro);
    const bg = new THREE.PlaneGeometry(0.9, 0.55, 8, 1); bg.translate(0.45, 0, 0); const band = new THREE.Mesh(bg, new THREE.MeshStandardMaterial({ color: "#d8201e", side: THREE.DoubleSide, roughness: 0.8 })); band.position.set(1.15, ALT_PLAT + 4.0, 1.15); torre.add(band); M.bandeira = band;
    // escada (lado do mar, z negativo)
    const deg = ALT_PLAT / 0.3 | 0;
    for (const s of [-1, 1]) { const l = caixa(0.07, ALT_PLAT + 0.4, 0.07, s * 0.33, (ALT_PLAT + 0.4) / 2 - 0.05, -1.55, madB, torre); l.rotation.x = -0.2; }
    for (let i = 1; i <= deg; i++) { const y = i * ALT_PLAT / (deg + 0.5); caixa(0.66, 0.05, 0.07, 0, y, -1.55 - (ALT_PLAT / 2 - y) * 0.2 - 0.02 + ALT_PLAT * 0.0, M.madeira, torre); }
    sombras(torre); }
  const escadaZ = (y) => P_TORRE.z - 1.55 - (ALT_PLAT / 2 - y) * 0.2;        // z do degrau na altura y (acima da areia)

  // calçadão, rua e prédios atrás da praia
  { caixa(900, 0.7, 6, 0, areiaY(46) + 0.0, 47, M.concreto);
    const r = new THREE.Mesh(new THREE.PlaneGeometry(900, 14).rotateX(-Math.PI / 2), M.asfalto.clone()); { const uv = r.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 900 / 4, uv.getY(i) * 14 / 4); } r.position.set(0, areiaY(46) + 0.36, 57); r.receiveShadow = true; scene.add(r);
    const rb = rng(21);
    const facadeTex = (base, varanda) => canvasTex(256, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); for (let y = 10; y < h; y += 32) for (let x = 12; x < w; x += 42) { g.fillStyle = rb() < 0.25 ? "#e8d9b0" : "#2a3a48"; g.fillRect(x, y, 26, 20); g.fillStyle = "rgba(255,255,255,0.25)"; g.fillRect(x, y, 26, 3); }
      if (varanda) for (let y = 30; y < h; y += 32) { g.fillStyle = "rgba(255,255,255,0.75)"; g.fillRect(0, y, w, 4); } });
    const cores = ["#f2e6d0", "#e9c9a4", "#cfe1e6", "#f4d6c6", "#e6e2d6", "#d9c7a0", "#bcd6c9", "#f2f0ea", "#e8b8a0"];
    let x = -300; while (x < 300) { const w = 14 + rb() * 16, h = 18 + rb() * 42, d = 16; const t = facadeTex(cores[(rb() * cores.length) | 0], rb() < 0.6); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(w / 12, h / 24);
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ map: t, roughness: 0.85 })); m.position.set(x + w / 2, h / 2 + areiaY(46), 72 + rb() * 6); m.receiveShadow = true; scene.add(m); x += w + 2 + rb() * 3; } }
  // coqueiros na beira do calçadão e na areia
  const coqs = [];
  for (let i = 0; i < 26; i++) { const x = -120 + i * 9.5 + (rng(i)() - 0.5) * 3; if (Math.abs(x - P_TORRE.x) < 4) continue; const z = 43 + rng(i + 4)() * 2; const c = coqueiro(7 + rng(i + 9)() * 3, (rng(i + 1)() - 0.5) * 2.6, rng(i + 2)() * 6, i); c.position.set(x, areiaY(z), z); scene.add(c); coqs.push(c); }
  // morro verde à esquerda entrando no mar e uma ilha longe
  function morro(r, alt, sem, verde) {
    const g = new THREE.IcosahedronGeometry(r, 5); const p = g.attributes.position, c = new Float32Array(p.count * 3); const rr = rng(sem);
    const of = [rr() * 9, rr() * 9, rr() * 9];
    for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)).normalize(); const nn = n1(v.x * 3 + of[0]) * 0.18 + n1(v.y * 5 + of[1]) * 0.08 + n1(v.z * 7 + of[2]) * 0.05; const R = r * (1 + nn);
      const y = Math.max(v.y, -0.2); p.setXYZ(i, v.x * R, y * alt * (1 + nn), v.z * R);
      const rocha = clamp(1 - v.y * 2.5 + n1(v.x * 9 + v.z * 7) * 0.4); const cc = new THREE.Color(verde).lerp(new THREE.Color("#6f6a62"), rocha * 0.8); c[i * 3] = cc.r; c[i * 3 + 1] = cc.g; c[i * 3 + 2] = cc.b; }
    g.setAttribute("color", new THREE.BufferAttribute(c, 3)); g.computeVertexNormals();
    return new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, flatShading: false }));
  }
  { const m1 = morro(140, 120, 5, "#3f7a32"); m1.position.set(-330, -6, -170); scene.add(m1);
    const m2 = morro(90, 70, 8, "#4a8a3a"); m2.position.set(-220, -6, -300); scene.add(m2);
    const m3 = morro(160, 90, 12, "#5a8f50"); m3.position.set(420, -8, -1300); scene.add(m3);
    const m4 = morro(220, 260, 14, "#3f6f3a"); m4.position.set(-500, -8, 260); scene.add(m4);
    const m5 = morro(260, 220, 15, "#4a7a40"); m5.position.set(520, -8, 300); scene.add(m5); }
  // fundo do mar exposto: pedras, algas e peixes pulando
  const pedras = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 1), std("#5a5650", 0.9), 90); { const r = rng(31), mt = new THREE.Matrix4();
    for (let i = 0; i < 90; i++) { const z = -16 - r() * 80, x = (r() - 0.5) * 120, s = 0.2 + r() * r() * 1.2; mt.compose(V(x, areiaY(z) - s * 0.3, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 3, r() * 3, r() * 3)), V(s, s * 0.6, s * 0.9)); pedras.setMatrixAt(i, mt); } pedras.receiveShadow = pedras.castShadow = true; scene.add(pedras); }
  const algas = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 7).rotateX(-Math.PI / 2), std("#2f4a1e", 0.5), 140); { const r = rng(33), mt = new THREE.Matrix4();
    for (let i = 0; i < 140; i++) { const z = -14 - r() * 70, x = (r() - 0.5) * 100, s = 0.15 + r() * 0.5; mt.compose(V(x, areiaY(z) + 0.03, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, r() * 6, 0)), V(s * (1 + r()), 1, s)); algas.setMatrixAt(i, mt); } scene.add(algas); }

  // ======================= PESSOAS (bonecos articulados) =======================
  const G = {}; for (const n of ["mao_aberta", "mao_caneca", "mao_punho", "mao_reza", "coco", "siri", "peixe",
    "cida_cabeca", "cida_queixo", "cida_tronco", "cida_braco", "cida_antebraco", "cida_coxa", "cida_canela",
    "vend_cabeca", "vend_queixo", "vend_tronco", "vend_braco", "vend_antebraco", "vend_coxa", "vend_canela"]) G[n] = await carregaMalha(n);
  function espelhaX(g) { const h = g.clone(); h.scale(-1, 1, 1); const ix = h.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; } h.index.needsUpdate = true; h.computeVertexNormals(); return h; }
  const GE = {}; const espelho = (n) => GE[n] || (GE[n] = espelhaX(G[n]));
  const texIris = (cor) => canvasTex(128, 128, (g, w) => { g.fillStyle = "#f7f3ea"; g.fillRect(0, 0, w, w); g.fillStyle = "#120c08"; g.beginPath(); g.arc(w / 2, w / 2, 30, 0, 7); g.fill(); g.fillStyle = "#ffffff"; g.beginPath(); g.arc(w / 2 + 10, w / 2 - 10, 7, 0, 7); g.fill(); });   // olho de desenho: branco grande, pupila preta
  const HING = V(0.0, 0.122, 0.005);
  class Pessoa {
    constructor(nome, { iris = "#4a3420", escala = 1, tinta = null, pai = scene } = {}) {
      const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, envMapIntensity: 0.8 }); if (tinta) mat.color.set(tinta);
      this.mat = mat; this.raiz = new THREE.Group(); this.raiz.scale.setScalar(escala); pai.add(this.raiz);
      const mm = (geo, p) => { const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; p.add(m); return m; };
      this.quadril = new THREE.Group(); this.quadril.position.y = 0.9; this.raiz.add(this.quadril);
      this.torso = new THREE.Group(); this.quadril.add(this.torso); mm(G[nome + "_tronco"], this.torso);
      this.pesc = new THREE.Group(); this.pesc.position.set(0, 0.53, 0); this.torso.add(this.pesc);
      mm(G[nome + "_cabeca"], this.pesc);
      this.queixo = new THREE.Group(); this.queixo.position.copy(HING); this.pesc.add(this.queixo); const q = mm(G[nome + "_queixo"], this.queixo); q.position.copy(HING).negate();
      this.olhos = [];
      const mo = new THREE.MeshPhysicalMaterial({ map: texIris(iris), roughness: 0.1, clearcoat: 1 }), mp = new THREE.MeshStandardMaterial({ color: mat.color.clone().multiply(new THREE.Color(nome === "cida" ? "#c98a63" : "#9a6242")), roughness: 0.6 });
      for (const s of [-1, 1]) {
        const g = new THREE.Group(); g.position.set(0.034 * s, 0.166, 0.083); this.pesc.add(g);
        const o = new THREE.Mesh(new THREE.SphereGeometry(0.0185, 20, 14).rotateY(-Math.PI / 2), mo); const oo = new THREE.Group(); oo.add(o); g.add(oo);
        const pal = new THREE.Mesh(new THREE.SphereGeometry(0.0195, 18, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), mp); const pg = new THREE.Group(); pg.add(pal); g.add(pg);
        this.olhos.push({ g, oo, pg });
      }
      // sobrancelhas grossas de desenho (sobem no susto, mexem quando fala)
      this.sobr = [];
      const ms = new THREE.MeshStandardMaterial({ color: "#2a1a10", roughness: 0.9 });
      for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(0.036 * s, 0.193, 0.092); this.pesc.add(g);
        const b = new THREE.Mesh(new RoundedBoxGeometry(0.036, 0.009, 0.01, 2, 0.004), ms); b.rotation.x = -0.25; g.add(b); this.sobr.push({ g, s }); }
      this.bracos = []; this.pernas = [];
      for (const s of [1, -1]) {   // 1 = direito (x negativo do boneco é a esquerda dele; o rosto olha +z, então a direita dele é -x)
        const omb = new THREE.Group(); omb.position.set(-0.18 * s, 0.46, 0); this.torso.add(omb);
        mm(G[nome + "_braco"], omb);
        const cot = new THREE.Group(); cot.position.y = -0.28; omb.add(cot);
        mm(s > 0 ? G[nome + "_antebraco"] : espelho(nome + "_antebraco"), cot);
        const mao = new THREE.Group(); mao.position.set(0, -0.33, 0.02); cot.add(mao);
        this.bracos.push({ omb, cot, mao, s });
        const qd = new THREE.Group(); qd.position.set(-0.09 * s, -0.04, 0); this.quadril.add(qd);
        mm(G[nome + "_coxa"], qd);
        const joe = new THREE.Group(); joe.position.y = -0.42; qd.add(joe); mm(G[nome + "_canela"], joe);
        this.pernas.push({ qd, joe, s });
      }
      this.nome = nome;
    }
    // pose: ângulos em radianos. Convenção: braço/perna para frente = x negativo; joelho dobra = x positivo; cotovelo dobra = x negativo
    pose(p) {
      const z = (o, a) => o.rotation.set(a?.[0] || 0, a?.[1] || 0, a?.[2] || 0);
      this.quadril.position.y = 0.9 + (p.alt || 0);
      z(this.quadril, p.quadril); z(this.torso, p.torso); z(this.pesc, p.cab);
      const bo = p.boca || 0; this.queixo.rotation.x = 0.58 * Math.pow(bo, 0.8);
      const esp = p.espanto || 0, ri = p.riso || 0;
      const [bd, be] = this.bracos, [pd, pe] = this.pernas;
      z(bd.omb, p.ombD); z(be.omb, p.ombE); bd.cot.rotation.set(p.cotD || 0, 0, 0); be.cot.rotation.set(p.cotE || 0, 0, 0);
      z(pd.qd, p.quadD); z(pe.qd, p.quadE); pd.joe.rotation.x = p.joeD || 0; pe.joe.rotation.x = p.joeE || 0;
      const pis = p.pisca || 0;
      this.olhos.forEach((o) => { o.pg.rotation.x = lerp(-0.4 - 0.5 * esp + 0.18 * ri, 1.45, pis); o.g.scale.setScalar(1 + 0.28 * esp - 0.1 * ri); });
      this.sobr.forEach((b) => { b.g.position.y = 0.193 + 0.014 * esp + 0.007 * bo + 0.004 * ri; b.g.rotation.z = b.s * (0.32 * esp - 0.18 * ri + 0.1 * bo); });
      if (bo > 0) { this.pesc.rotation.x += -0.12 * bo; this.pesc.rotation.z += 0.05 * bo * Math.sin(bo * 9); }   // cabeça acompanha a fala
    }
    olhar(alvoMundo, peso = 1) {
      this.raiz.updateMatrixWorld(true);
      this.olhos.forEach((o) => { const l = o.g.worldToLocal(alvoMundo.clone()).normalize(); const d = V(0, 0, 1).lerp(l, 0.9 * peso).normalize(); o.oo.quaternion.setFromUnitVectors(V(0, 0, 1), d); });
    }
  }
  const pisca = (t, sem) => { const f = (t * 0.31 + sem * 0.17) % 1; const k = (t + sem) % 3.7; return k < 0.14 ? Math.sin(k / 0.14 * Math.PI) : 0; };
  // ciclos de movimento
  function andar(fase, amp = 1) {
    const s = Math.sin(fase), c = Math.cos(fase);
    return { alt: -0.02 * Math.abs(c) * amp, torso: [0.05, 0.08 * s * amp, 0], cab: [0, -0.06 * s * amp, 0],
      quadD: [-0.42 * s * amp, 0, 0], quadE: [0.42 * s * amp, 0, 0], joeD: (0.15 + 0.6 * Math.max(0, -Math.cos(fase - 0.6))) * amp, joeE: (0.15 + 0.6 * Math.max(0, Math.cos(fase - 0.6))) * amp,
      ombD: [0.35 * s * amp, 0, 0.08], ombE: [-0.35 * s * amp, 0, -0.08], cotD: -0.25 - 0.15 * amp, cotE: -0.25 - 0.15 * amp };
  }
  function correr(fase, amp = 1) {
    const s = Math.sin(fase), c = Math.cos(fase);
    return { alt: -0.06 + 0.07 * Math.abs(c) * amp, torso: [0.32, 0.14 * s, 0], cab: [-0.25, -0.12 * s, 0],
      quadD: [-0.95 * s * amp - 0.15, 0, 0], quadE: [0.95 * s * amp - 0.15, 0, 0], joeD: 0.35 + 1.2 * Math.max(0, -Math.cos(fase - 0.9)), joeE: 0.35 + 1.2 * Math.max(0, Math.cos(fase - 0.9)),
      ombD: [0.9 * s * amp, 0, 0.18], ombE: [-0.9 * s * amp, 0, -0.18], cotD: -1.45, cotE: -1.45 };
  }
  const misturaPose = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[key], y = b[key]; if (Array.isArray(x) || Array.isArray(y)) { const xa = x || [0, 0, 0], ya = y || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => lerp(xa[i] || 0, ya[i] || 0, k)); } else o[key] = lerp(x || 0, y || 0, k); } return o; };
  const somaPose = (a, b) => { const o = { ...a }; for (const key in b) { const y = b[key]; if (Array.isArray(y)) { const x = o[key] || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => (x[i] || 0) + (y[i] || 0)); } else o[key] = (o[key] || 0) + y; } return o; };

  const cida = new Pessoa("cida", { iris: "#5a3a22" });
  const vend = new Pessoa("vend", { iris: "#2a1a10" });
  // acessórios: balde da Cida, peixe na mão dela, isopor do vendedor (alça no ombro)
  const balde = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.1, 0.22, 16, 1, true), std("#ffd23a", 0.5, 0, { side: THREE.DoubleSide })); b.position.y = -0.13; balde.add(b);
    const f = new THREE.Mesh(new THREE.CircleGeometry(0.1, 16).rotateX(-Math.PI / 2), std("#e0b82a", 0.5)); f.position.y = -0.24; balde.add(f);
    const alca = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.006, 4, 16, Math.PI), std("#888", 0.4, 0.7)); balde.add(alca);
    for (let i = 0; i < 3; i++) { const p = new THREE.Mesh(G.peixe, std("#ffffff", 0.4, 0, { vertexColors: true })); p.scale.setScalar(0.5); p.position.set((i - 1) * 0.04, -0.06, 0); p.rotation.set(-1.2, i, 0.3); balde.add(p); } sombras(balde); }
  cida.bracos[1].mao.add(balde);
  const peixeMao = new THREE.Mesh(G.peixe, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.3 })); peixeMao.scale.setScalar(0.9); peixeMao.rotation.set(0, 0, Math.PI / 2); peixeMao.position.set(0, -0.06, 0.03); cida.bracos[0].mao.add(peixeMao);
  const isoporV = isopor(0.5, 0.36, 0.34, ["PICOLÉ", "MATE • COCO"]); isoporV.position.set(-0.3, -0.25, 0.0); isoporV.rotation.y = Math.PI / 2; vend.torso.add(isoporV);
  { const alca = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.9, 5), std("#1c1c1c", 0.8)); alca.position.set(-0.07, 0.24, 0.03); alca.rotation.z = -0.62; vend.torso.add(alca); }
  const picole = new THREE.Group(); { const p = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.1, 0.022, 3, 0.012), std("#ff5f8a", 0.35)); p.position.y = 0.07; picole.add(p); const pa = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.07, 0.004), std("#e8d0a0", 0.8)); pa.position.y = 0.0; picole.add(pa); }
  vend.bracos[0].mao.add(picole); picole.position.set(0, -0.06, 0.04); picole.rotation.x = Math.PI;

  // figurantes: banhistas ao longe (mesmos bonecos com outras cores)
  const figurantes = []; { const rF = rng(55); const L = [[-18, -6], [16, -8], [-26, 2], [24, -2], [-9, -9], [32, 6], [-34, -4], [6, -10], [-40, 9], [42, 1]];
    L.forEach(([x, z], i) => { const nome = i % 2 ? "vend" : "cida"; const tintas = ["#ffffff", "#d0e0ff", "#ffe0c0", "#e0ffd8", "#ffd0e0", "#f0f0d0"]; const p = new Pessoa(nome, { tinta: tintas[i % tintas.length], escala: 0.92 + rF() * 0.15, iris: "#3a2a1a" });
      p.raiz.position.set(x, areiaY(z), z); p.raiz.rotation.y = Math.PI + (rF() - 0.5) * 1.5; figurantes.push({ p, x0: x, z0: z, sem: rF() * 10, vel: 3.2 + rF() * 1.5, lado: (rF() - 0.5) * 30 }); }); }

  // peixes pulando no fundo exposto
  const NPX = 26, peixes = new THREE.InstancedMesh(G.peixe, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.25, metalness: 0.2 }), NPX); peixes.castShadow = true; scene.add(peixes);
  const dadosPx = (() => { const r = rng(61); return Array.from({ length: NPX }, () => ({ x: -8 + (r() - 0.5) * 22, z: -15 - r() * 22, f: r() * 10, v: 1.6 + r() * 1.4, ry: r() * 6 })); })();
  const mtTmp = new THREE.Matrix4(), qTmp = new THREE.Quaternion();
  function atualizaPeixes(t) {
    const vis = t > 11.4 && t < T_IMPACTO; peixes.visible = vis; if (!vis) return;
    dadosPx.forEach((d, i) => { const ciclo = (t * d.v + d.f) % 1; const pulo = Math.sin(Math.min(1, ciclo / 0.35) * Math.PI) * 0.22 * (ciclo < 0.35);
      const y = areiaY(d.z) + 0.03 + pulo; const rol = ciclo < 0.35 ? Math.sin(ciclo * 40) * 0.8 : 1.45 + 0.2 * Math.sin(t * 20 + i);
      qTmp.setFromEuler(new THREE.Euler(0, d.ry + 0.3 * Math.sin(t * 9 + i), rol)); mtTmp.compose(V(d.x, y, d.z), qTmp, V(1, 1, 1)); peixes.setMatrixAt(i, mtTmp); });
    peixes.instanceMatrix.needsUpdate = true;
  }
  // coqueiros e bandeira balançam
  function vento(t) {
    const forte = 1 + 3 * smooth(30, 39, t);
    coqs.forEach((c, i) => { c.children.forEach((f, j) => { if (f.material === matFolha) f.rotation.z = 0.08 * forte * Math.sin(t * (1.3 + 0.1 * j) + i + j); }); });
    if (M.bandeira) { const p = M.bandeira.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i); p.setZ(i, Math.sin(x * 6 - t * 9 * forte) * 0.08 * x * forte); } p.needsUpdate = true; }
  }

  // ======================= MÃOS DO PROTAGONISTA (presas à câmera) =======================
  const matMao = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, envMapIntensity: 0.7 });
  const maos = { D: {}, E: {} };
  for (const pose of ["aberta", "caneca", "punho", "reza"]) {
    for (const lado of ["D", "E"]) { const m = new THREE.Mesh(lado === "D" ? G["mao_" + pose] : espelho("mao_" + pose), matMao); m.visible = false; m.castShadow = false; m.receiveShadow = true; camera.add(m); maos[lado][pose] = m; }
  }
  const coco = new THREE.Mesh(G.coco, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5 })); coco.visible = false; camera.add(coco);
  const cocoChao = new THREE.Mesh(G.coco, coco.material); cocoChao.visible = false; cocoChao.castShadow = true; scene.add(cocoChao);
  const siri = new THREE.Mesh(G.siri, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.35 })); siri.visible = false; camera.add(siri);
  // sunga vermelha boiando
  const sunga = new THREE.Mesh((() => { const s = new THREE.Shape(); s.moveTo(-0.17, 0.1); s.lineTo(0.17, 0.1); s.quadraticCurveTo(0.12, -0.02, 0.04, -0.12); s.lineTo(-0.04, -0.12); s.quadraticCurveTo(-0.12, -0.02, -0.17, 0.1);
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: true, bevelSize: 0.006, bevelThickness: 0.004, bevelSegments: 2 }); g.rotateX(-Math.PI / 2); return g; })(), std("#d8201e", 0.4));
  sunga.visible = false; scene.add(sunga);

  // ======================= DESTROÇOS DA ENCHENTE =======================
  const destrocos = new THREE.Group(); destrocos.visible = false; scene.add(destrocos);
  const boiando = [];
  { const rD = rng(88);
    const add = (o, x, z, afunda = 0.1, gira = 1) => { o.position.set(x, NIVEL_ENCHENTE, z); destrocos.add(o); boiando.push({ o, x, z, afunda, gira, sem: rD() * 10, ry: rD() * 6, inc: (rD() - 0.5) * gira }); return o; };
    for (let i = 0; i < 8; i++) { const g = guardaSol(CORES_SOL[i % 7]); g.rotation.set(0, 0, 0); const h = new THREE.Group(); const vira = rD() < 0.5; g.rotation.x = vira ? Math.PI : Math.PI / 2; g.position.y = vira ? 2.0 : 0.0; h.add(g); add(h, -14 + rD() * 26, 22 + rD() * 24, 0.2); }
    for (let i = 0; i < 6; i++) add(cadeira(CORES_SOL[i % 7][0]), -12 + rD() * 22, 24 + rD() * 20, 0.25);
    for (let i = 0; i < 7; i++) add(isopor(), -14 + rD() * 26, 22 + rD() * 22, 0.2);
    for (let i = 0; i < 14; i++) { const c = new THREE.Mesh(G.coco, coco.material); c.scale.setScalar(0.9); add(c, -10 + rD() * 18, 25 + rD() * 16, 0.05); }
    for (let i = 0; i < 9; i++) { const p = caixa(1.2 + rD(), 0.08, 0.2, 0, 0, 0, M.madeira, new THREE.Group()); const h = new THREE.Group(); h.add(p); add(h, -12 + rD() * 22, 22 + rD() * 22, 0.02); }
    for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.25, 20, 14), new THREE.MeshStandardMaterial({ map: listra(["#e8352e", "#ffffff", "#1c6fd1", "#ffd23a"], 8, 256), roughness: 0.35 })); add(b, -8 + rD() * 16, 26 + rD() * 14, -0.08); }
    for (let i = 0; i < 10; i++) { const f = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 3.4).rotateX(-Math.PI / 2), matFolha); add(f, -12 + rD() * 22, 22 + rD() * 22, 0.0, 0.1); }
    for (let i = 0; i < 12; i++) { const ch = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.02, 0.26, 2, 0.01), std(["#2a7ad6", "#ffd23a", "#e8352e", "#16a37f"][i % 4], 0.7)); add(ch, -9 + rD() * 16, 26 + rD() * 14, -0.005, 0.2); }
    for (let i = 0; i < 5; i++) { const tw = toalha(CORES_SOL[i % 7].concat(["#ffffff"])); tw.rotation.x = 0; const h = new THREE.Group(); tw.rotation.x = -Math.PI / 2; h.add(tw); add(h, -10 + rD() * 20, 24 + rD() * 18, -0.01, 0.1); }
    destrocos.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); }
  // boia de flamingo da Dona Cida e o isopor grande do vendedor (barco)
  const flamingo = new THREE.Group(); { const rosa = std("#ff6fae", 0.25, 0, { envMapIntensity: 1.2 });
    const anel = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.2, 16, 32), rosa); anel.rotation.x = Math.PI / 2; flamingo.add(anel);
    const pesc = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0, 0.1, 0.5), V(0, 0.6, 0.62), V(0, 0.95, 0.45), V(0, 1.05, 0.62)]), 20, 0.08, 10), rosa); flamingo.add(pesc);
    const cab = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), rosa); cab.position.set(0, 1.08, 0.66); flamingo.add(cab);
    const bico = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.16, 10), std("#222", 0.4)); bico.rotation.x = Math.PI / 2 + 0.5; bico.position.set(0, 1.03, 0.8); flamingo.add(bico);
    for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.025, 8, 6), std("#111", 0.2)); o.position.set(0.1 * s, 1.12, 0.72); flamingo.add(o); }
    sombras(flamingo); scene.add(flamingo); flamingo.visible = false; }
  const barcoIsopor = isopor(1.1, 0.55, 0.75, ["PICOLÉ", "MATE • COCO"]); barcoIsopor.children[1].visible = false; scene.add(barcoIsopor); barcoIsopor.visible = false;

  // ======================= DEBAIXO D'ÁGUA =======================
  const fundoAgua = new THREE.Group(); fundoAgua.visible = false; scene.add(fundoAgua);
  const NBL = 260, bolhas = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshPhysicalMaterial({ color: "#e8fbff", roughness: 0.05, transmission: 0, transparent: true, opacity: 0.55, emissive: "#9fe8f0", emissiveIntensity: 0.25 }), NBL); bolhas.frustumCulled = false; fundoAgua.add(bolhas);
  const dadosBl = (() => { const r = rng(71); return Array.from({ length: NBL }, () => ({ x: (r() - 0.5) * 4, y: (r() - 0.5) * 4, z: -0.4 - r() * 4, s: 0.008 + r() * r() * 0.06, v: 0.8 + r() * 2.5, f: r() * 10 })); })();
  const raios = []; for (let i = 0; i < 7; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 14), new THREE.MeshBasicMaterial({ map: texBrilho, transparent: true, opacity: 0.18, blending: THREE.AdditiveBlending, depthWrite: false, color: "#bff6ff", fog: false })); fundoAgua.add(m); raios.push(m); }
  const turvo = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: texBrilho, transparent: true, opacity: 0.35, depthWrite: false, color: "#d8c8a0", fog: false }), 60); turvo.frustumCulled = false; fundoAgua.add(turvo);
  const voando = []; { const r = rng(91); const objs = [guardaSol(CORES_SOL[2]), cadeira("#e8352e"), isopor(), new THREE.Mesh(G.coco, coco.material), new THREE.Mesh(G.peixe, peixes.material), new THREE.Mesh(G.peixe, peixes.material), new THREE.Mesh(G.coco, coco.material), new THREE.Mesh(G.peixe, peixes.material)];
    objs.forEach((o, i) => { fundoAgua.add(o); voando.push({ o, a: V((r() - 0.5) * 3, (r() - 0.5) * 2.5, -1.5 - r() * 3), b: V((r() - 0.5) * 3, (r() - 0.5) * 2.5, -1 - r() * 3), w: V(r() * 5, r() * 5, r() * 5) }); }); }

  // ======================= CÂMERA (POV) =======================
  const dirDe = (yaw, pitch) => V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
  // [tempo, yaw°, pitch°, curva]  yaw 0 = olhando o mar (-z), 90 = direita (+x), 180 = terra. curva 1 = chicote
  const KEYS = [[0, -10, -5, 0], [1.4, -6, -7, 0], [2.3, -2, -14, 0], [3.7, -4, -9, 0], [4.9, 6, -4, 0], [5.6, 34, -6, 1], [9.4, 22, -4, 0], [9.95, -4, -6, 1],
    [11.0, -2, -11, 0], [11.5, -22, -14, 1], [12.2, -12, -9, 0], [15.3, -10, -7, 0], [15.6, -10, 2, 0], [16.4, -6, -5, 0], [17.4, -2, 1, 0], [18.6, 0, 3, 0],
    [19.35, -2, 9, 1], [20.4, -26, 9, 0], [21.7, 18, 8, 0], [22.9, 4, 5, 0], [23.25, 178, -6, 1], [24.3, 184, -4, 0], [24.6, 352, 4, 1], [25.7, 356, 6, 0],
    [26.05, 190, -4, 1], [26.4, 250, -6, 1], [28.7, 245, -5, 0], [29.2, 300, -2, 1], [30.5, 296, -3, 0], [30.85, 186, 10, 1], [31.9, 182, 18, 0], [32.3, 180, 52, 1],
    [33.4, 180, 44, 0], [34.3, 180, 10, 0], [34.7, 362, -62, 1], [35.9, 358, -58, 0], [36.25, 360, 22, 1], [37.2, 352, 32, 0], [38.1, 372, 42, 0], [38.9, 360, 66, 0], [39.55, 362, 80, 0],
    [42.0, 366, -4, 0], [42.4, 372, -14, 0], [45.8, 368, -12, 0], [46.3, 318, -3, 1], [48.7, 312, -2, 0], [49.1, 392, -4, 1], [52.9, 340, -5, 0], [53.25, 352, -58, 1], [54.5, 350, -50, 0],
    [54.85, 378, -12, 1], [56.1, 384, -10, 0], [56.45, 322, -3, 1], [60, 318, -2, 0]];
  function angulos(t) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const [t0, y0, p0] = KEYS[i], [t1, y1, p1, c] = KEYS[i + 1]; const u = clamp((t - t0) / (t1 - t0));
    const k = c ? inOutExpo(clamp((t - t0) / Math.min(0.34, t1 - t0))) : u * u * (3 - 2 * u);
    return { yaw: lerp(y0, y1, k) * D, pitch: lerp(p0, p1, k) * D };
  }
  // caminho da corrida até o posto
  const P_ESCADA = V(P_TORRE.x, 0, 28.7);
  const curvaCorrida = new THREE.CatmullRomCurve3([V(1.2, 0, -5.0), V(1.0, 0, 3.5), V(-1.0, 0, 12.5), V(-3.3, 0, 21.5), V(P_ESCADA.x, 0, P_ESCADA.z)]);
  const T_CORRE = [23.0, 32.0];
  const progCorrida = (t) => { const k = clamp((t - T_CORRE[0]) / (T_CORRE[1] - T_CORRE[0])); return 0.55 * k + 0.45 * k * k * (3 - 2 * k); };
  const EYE = 1.62, Y_PLAT = areiaY(P_TORRE.z) + ALT_PLAT;
  // onde a câmera boia depois da onda
  const posBoia = (t) => V(0.8 + 0.035 * (t - 42), NIVEL_ENCHENTE + 0.3, 36.6 + 0.04 * (t - 42));
  function cam(t) {
    let p, onde = "sentado", passo = 0;
    if (t < 15.55) { p = V(P_CADEIRA.x, P_CADEIRA.y + 0.86, P_CADEIRA.z + 0.05); p.y += 0.006 * Math.sin(t * 1.4); }
    else if (t < T_CORRE[0]) {
      onde = "pe"; const lev = smooth(15.55, 16.25, t); const anda = smooth(16.3, 18.3, t) - 0.18 * smooth(19.5, 20.3, t);
      const z = lerp(P_CADEIRA.z + 0.05, P_CADEIRA.z - 0.3, lev) - 1.8 * anda; p = V(P_CADEIRA.x, lerp(P_CADEIRA.y + 0.86, areiaY(z) + EYE, lev), z);
      passo = (t > 16.3 && t < 18.3) ? (t - 16.3) * 2.0 : 0;
    } else if (t < 32.15) {
      onde = "corre"; const k = progCorrida(t); const q = curvaCorrida.getPoint(k); p = V(q.x, areiaY(q.z) + EYE - 0.06, q.z);
      passo = (t - T_CORRE[0]) * 3.3;
    } else if (t < 34.6) {
      onde = "escada"; const k = smooth(32.2, 34.3, t); const sobe = k + 0.04 * Math.sin(k * Math.PI * 7);
      p = V(P_TORRE.x + 0.02 * Math.sin(t * 6), lerp(areiaY(P_ESCADA.z) + EYE, Y_PLAT + EYE - 0.25, clamp(sobe)), lerp(P_ESCADA.z, escadaZ(ALT_PLAT) - 0.3, k));
      const pisa = smooth(34.15, 34.6, t); p.z = lerp(p.z, 30.25, pisa); p.y = lerp(p.y, Y_PLAT + EYE, pisa);
    } else if (t < T_IMPACTO) { onde = "torre"; p = V(P_TORRE.x + 0.1 * smooth(36, 38, t), Y_PLAT + EYE, 30.25); p.y -= 0.12 * smooth(38.6, 39.4, t); }
    else if (t < 42.05) {
      onde = "fundo"; const k = (t - T_IMPACTO) / (42.05 - T_IMPACTO);
      const a = V(P_TORRE.x, Y_PLAT + EYE, 30.25), b = V(-3.0, 1.0, 33.4), c = V(-0.5, 1.5, 35.6), d = posBoia(42.05).add(V(0, -0.3, 0));
      const cur = new THREE.CatmullRomCurve3([a, b, c, d]); p = cur.getPoint(clamp(k * k * (3 - 2 * k) * 0.9 + k * 0.1));
    } else { onde = "boia"; p = posBoia(t); p.y += (0.12 * Math.sin(t * 1.7) + 0.05 * Math.sin(t * 3.1 + 1)) * (1 - 0.6 * janela(42.3, 42.8, 45.6, 46.1, t)); }
    let { yaw, pitch } = angulos(t);
    let dir = dirDe(yaw, pitch);
    const seg = (alvo, k) => { if (k <= 0) return; const d2 = alvo.clone().sub(p).normalize(); dir.lerp(d2, k).normalize(); };
    const cab = (pp) => { pp.raiz.updateMatrixWorld(true); return pp.pesc.localToWorld(V(0, 0.15, 0.05)); };
    const wV = janela(5.75, 6.2, 9.5, 9.9, t) * 0.9 + janela(26.35, 26.8, 28.6, 29.0, t) * 0.85 + janela(49.2, 49.7, 52.6, 53.1, t) * 0.85, wC = janela(12.2, 12.7, 16.9, 17.6, t) * 0.75 + janela(46.4, 46.8, 48.5, 48.9, t) * 0.85 + janela(56.5, 57.0, 60.5, 61, t) * 0.85;
    seg(cab(vend), janela(5.75, 6.2, 9.5, 9.9, t) * 0.9 + janela(26.35, 26.8, 28.6, 29.0, t) * 0.85 + janela(29.25, 29.7, 30.4, 30.8, t) * 0.8 + janela(49.2, 49.7, 52.6, 53.1, t) * 0.85);
    seg(cab(cida), janela(12.2, 12.7, 16.9, 17.6, t) * 0.75 + janela(34.75, 35.1, 35.8, 36.1, t) * 0.8 + janela(46.4, 46.8, 48.5, 48.9, t) * 0.85 + janela(56.5, 57.0, 60.5, 61, t) * 0.85);
    seg(sunga.position.clone(), janela(54.9, 55.3, 56.0, 56.3, t) * 0.8);
    // corrida: a direção do caminho manda no yaw quando olha para frente
    let fov = 66 - 16 * Math.min(1, wV + wC) - 10 * janela(19.3, 19.8, 22.6, 23.1, t) + 4 * janela(36.1, 36.6, 39.0, 39.6, t) + 6 * (onde === "fundo");
    let roll = 0;
    if (onde === "fundo") { const k = t - T_IMPACTO; dir = dirDe(yaw + k * 3.8 + Math.sin(k * 5) * 0.8, Math.sin(k * 2.7) * 1.1 - 0.2); roll = k * 2.6 + Math.sin(k * 4) * 0.6; }
    return { p, dir, fov, onde, passo, roll };
  }
  const tremor = (t) => {
    let s = 0;
    s += 0.5 * janela(19.3, 19.5, 22.8, 23.0, t) + 0.8 * janela(23.0, 23.3, 32.0, 32.2, t);
    s += 0.35 * janela(32.2, 32.4, 34.4, 34.6, t);
    s += smooth(36.0, 39.5, t) * (t < T_IMPACTO) * 1.6;
    s += 2.5 * Math.exp(-Math.max(0, t - T_IMPACTO) * 2) * (t > T_IMPACTO);
    s += 0.15 * (t > 42) ;
    return s;
  };
  function poseCamera(t) {
    const c = cam(t), eb = bocaDe("EU", t) * ((t > 19.9 && t < 40) || t > 42 ? 1 : 0.25), s = tremor(t) + 0.9 * eb, mao = 0.022;
    let bx = 0, by = 0;
    if (c.passo > 0) { const ph = c.passo * Math.PI; const corre = c.onde === "corre" ? 1 : 0.4; by = -Math.abs(Math.sin(ph)) * 0.06 * corre; bx = Math.sin(ph) * 0.035 * corre; }
    const off = V(bx + ruido(t, 0.7) * mao + ruido(t + 9, 14) * 0.02 * s, by + ruido(t + 3, 0.6) * mao + ruido(t + 5, 15) * 0.02 * s, 0);
    const dir = c.dir.clone().applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.45) * 0.035 + ruido(t + 11, 11) * 0.016 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.4) * 0.025 + ruido(t + 13, 10) * 0.014 * s);
    return { p: c.p.clone().add(off), dir, fov: c.fov - 7 * eb, roll: c.roll + ruido(t + 7, 0.35) * 0.05 + ruido(t + 17, 9) * 0.03 * s + bx * 0.9, onde: c.onde, passo: c.passo };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = 2 * Math.atan(Math.tan(cm.fov * D / 2) * 1.158) / D; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(66, W / H, 0.05, 6000);

  // ======================= VISUAL "DESENHO 3D" (estudo do vídeo de referência) =======================
  // Referência: cel-shading em 2 faixas (luz chapada + sombra), quase sem brilho especular, sombra projetada macia,
  // sujeira/manchas escuras pintadas nas superfícies, contorno marrom-escuro (feito no pós, pela profundidade),
  // lente olho-de-peixe forte, paleta quente e levemente dessaturada, pretos levantados, vinheta e grão.
  const TOON_FUNC = `
    float toonNL(float d){ return smoothstep(0.0, 0.07, d) * 0.74 + smoothstep(0.40, 0.47, d) * 0.26; }
    float tHash(vec3 p){ p = fract(p*0.3183099 + .1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
    float tNoise(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3.-2.*f);
      return mix(mix(mix(tHash(i), tHash(i+vec3(1,0,0)), f.x), mix(tHash(i+vec3(0,1,0)), tHash(i+vec3(1,1,0)), f.x), f.y),
                 mix(mix(tHash(i+vec3(0,0,1)), tHash(i+vec3(1,0,1)), f.x), mix(tHash(i+vec3(0,1,1)), tHash(i+vec3(1,1,1)), f.x), f.y), f.z); }`;
  const LUZ_TOON = THREE.ShaderChunk.lights_physical_pars_fragment.replace(
    "vec3 irradiance = dotNL * directLight.color;", "vec3 irradiance = toonNL( dot( geometryNormal, directLight.direction ) ) * directLight.color;");
  function toonifica(mat) {
    if (!mat || !mat.isMeshStandardMaterial || mat.userData.toon) return;
    mat.userData.toon = true;
    const prev = mat.onBeforeCompile && mat.onBeforeCompile !== THREE.Material.prototype.onBeforeCompile ? mat.onBeforeCompile : null;
    const suja = mat.userData.suja ?? 1;
    mat.onBeforeCompile = (sh, r) => {
      if (prev) prev.call(mat, sh, r);
      sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vToonO;")
        .replace("#include <begin_vertex>", "#include <begin_vertex>\nvToonO = position;");
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vToonO; ${TOON_FUNC}`)
        .replace("#include <lights_physical_pars_fragment>", LUZ_TOON)
        .replace("#include <color_fragment>", `#include <color_fragment>
          { float gm = tNoise(vToonO*2.3)*0.55 + tNoise(vToonO*7.9 + 3.1)*0.3 + tNoise(vToonO*23.)*0.15;
            diffuseColor.rgb *= 1. - ${(0.2 * suja).toFixed(3)}*smoothstep(0.52, 0.82, gm); }`)
        .replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
          reflectedLight.directSpecular *= 0.12; reflectedLight.indirectSpecular *= 0.3;`);
    };
    mat.customProgramCacheKey = () => "toon|" + suja + "|" + (prev ? prev.toString() : "");
    mat.needsUpdate = true;
  }
  scene.traverse((o) => { if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(toonifica); });
  // luz de fim de tarde quente (a referência é toda banhada numa luz âmbar), ambiente quente e forte para sombras claras
  sol.color.set("#ffd6a0"); sol.intensity = 2.7; sol.shadow.radius = 6;
  hemi.color.set("#f3d6b4"); hemi.groundColor.set("#b98a62"); hemi.intensity = 0.95; scene.environmentIntensity = 0.45;

  // ======================= PÓS: profundidade de campo, bloom, tone mapping, lente =======================
  const RW = Math.round(W * PR), RH = Math.round(H * PR);
  const rtCena = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, samples: 2 });
  rtCena.depthTexture = new THREE.DepthTexture(RW, RH); rtCena.depthTexture.type = THREE.FloatType;
  const rtDof = new THREE.WebGLRenderTarget(Math.round(RW / 2), Math.round(RH / 2), { type: THREE.HalfFloatType });
  const COC_GLSL = `uniform sampler2D tProf; uniform float uNear, uFar, uFoco, uK, uKPerto, uCocMax;
    float distDe(vec2 uv){ float d = texture2D(tProf, uv).x; return (uNear*uFar)/(uFar - d*(uFar-uNear)); }
    float cocDe(float z){ float c = 1. - uFoco/z; c = c>0. ? c*uK : -c*uK*uKPerto; return min(c, uCocMax); }`;
  const uDof = { tCor: { value: rtCena.texture }, tProf: { value: rtCena.depthTexture }, uNear: { value: 0.05 }, uFar: { value: 6000 }, uFoco: { value: 10 }, uK: { value: 0.0 }, uKPerto: { value: 0.25 }, uCocMax: { value: 0.0035 }, uAsp: { value: W / H }, uRes: { value: new THREE.Vector2(RW / 2, RH / 2) } };
  const quadDof = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: uDof, depthTest: false, depthWrite: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: `uniform sampler2D tCor; uniform float uAsp; uniform vec2 uRes; ${COC_GLSL} varying vec2 vUv;
      void main(){ float zc = distDe(vUv); float cc = cocDe(zc);
        vec3 s = texture2D(tCor, vUv).rgb; float w = 1.; float px = 1./uRes.x;
        for(int i=1;i<40;i++){ float fi=float(i); float r = sqrt(fi/39.)*uCocMax; float a = fi*2.39996;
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
      float invZ(vec2 uv){ return 1./distDe(uv); }
      void main(){ vec3 a = texture2D(tCor, vUv).rgb; vec4 b = texture2D(tDof, vUv); float c = max(cocDe(distDe(vUv)), b.a);
        float k = smoothstep(0.7/uRes.x, 2.6/uRes.x, c); vec3 col = mix(a, b.rgb, k);
        // contorno de tinta: laplaciano de 1/z (zero em qualquer plano; acende em silhuetas e quinas)
        float d0 = texture2D(tProf, vUv).x;
        if (d0 < 0.99999) {
          vec2 px = vec2(uRes.x/380.) / uRes; float z0 = invZ(vUv); float e = 0.;
          for (int i = 0; i < 4; i++) { vec2 o = (i==0? vec2(1.,0.) : i==1? vec2(0.,1.) : i==2? vec2(0.7,0.7) : vec2(0.7,-0.7)) * px;
            float zp = invZ(vUv + o), zm = invZ(vUv - o);
            float sil = max(abs(zp - z0), abs(zm - z0)) / z0;                  // degrau (silhueta)
            float qui = abs(zp + zm - 2.*z0) / z0;                              // dobra (quina)
            e = max(e, max(smoothstep(0.035, 0.09, sil), smoothstep(0.006, 0.018, qui))); }
          float dist = 1./z0; e *= 1. - smoothstep(220., 900., dist);            // longe, o traço some na névoa
          e *= 1. - k*0.3;
          col = mix(col, col*0.12 + vec3(0.06, 0.038, 0.026), e);
        }
        gl_FragColor = vec4(col, 1.); }` }));
  composer.addPass(combina);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.03, 0.3, 0.97); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0.0008 }, uRes: { value: new THREE.Vector2(RW, RH) }, uMolhado: { value: 0 }, uAgua: { value: 0 }, uBranco: { value: 0 }, uPreto: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur, uRes; uniform float uT,uAb,uMolhado,uAgua,uBranco,uPreto; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec2 uv = vUv;
        // lente olho-de-peixe (barril) como na referência; a câmera renderiza mais aberta para compensar o zoom do centro
        { vec2 q = (uv - .5) * vec2(0.5625, 1.) * 2.; float r2 = dot(q, q); q *= (1. + 0.12*r2) / (1. + 0.12*1.3164); uv = q / vec2(0.5625, 1.) * .5 + .5; }
        // lente molhada: gotas grandes escorrendo
        if(uMolhado>0.){ for(int i=0;i<9;i++){ float fi=float(i); vec2 c=vec2(fract(sin(fi*12.7)*437.5), fract(sin(fi*7.3)*91.1)*1.2 - uT*0.05*(1.+fract(fi*0.37))); c.y=fract(c.y);
            vec2 q=(uv-c)*vec2(1.,1.78); float r=length(q); float rr=0.03+0.03*fract(fi*0.61); float g=smoothstep(rr, rr*0.4, r);
            uv += q*(-1.6)*g*uMolhado; } }
        if(uAgua>0.){ uv += vec2(sin(uv.y*22.+uT*3.), cos(uv.x*18.+uT*2.6))*0.004*uAgua; }
        vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=uv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        { vec2 px = 1./uRes; vec3 m = texture2D(tDiffuse, uv).rgb;   // nitidez (unsharp) para o quadro não parecer embaçado
          vec3 v = (texture2D(tDiffuse, uv+vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv-vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv+vec2(0.,px.y)).rgb + texture2D(tDiffuse, uv-vec2(0.,px.y)).rgb)*0.25;
          c += (m - v) * 0.85; c = max(c, 0.); }
        c = mix(c, c*vec3(0.45,0.95,1.0)+vec3(0.0,0.06,0.07), uAgua);
        // gradação da referência: quente, um pouco dessaturada, contraste baixo, pretos levantados (marrom), vinheta, grão
        float l = dot(c, vec3(0.299,0.587,0.114)); c = mix(vec3(l), c, 0.9);
        c = c*vec3(1.05, 0.985, 0.88) + vec3(0.035, 0.022, 0.012)*(1.-l);
        c = mix(c, smoothstep(0.0, 1.0, c), 0.12);
        vec2 q=vUv-.5; q.x*=0.6; c*=mix(1., smoothstep(.82,.2,length(q)), .38 + .3*uAgua);
        
        c = mix(c, vec3(0.97,1.,1.), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================
  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const chave = (L, t) => { let i = 0; while (i < L.length - 2 && L[i + 1][0] <= t) i++; const [t0, a] = L[i], [t1, b] = L[i + 1]; const u = clamp((t - t0) / (t1 - t0)); return lerp(a, b, u * u * (3 - 2 * u)); };
  const viraPara = (de, para) => Math.atan2(para.x - de.x, para.z - de.z);   // rotation.y para o boneco (que olha +z) encarar um ponto
  const andaEntre = (pts, t) => { let i = 0; while (i < pts.length - 2 && pts[i + 1][0] <= t) i++; const [t0, x0, z0] = pts[i], [t1, x1, z1] = pts[i + 1]; const k = clamp((t - t0) / (t1 - t0)); return { x: lerp(x0, x1, k), z: lerp(z0, z1, k), anda: t > t0 && t < t1 && (x0 !== x1 || z0 !== z1), dir: Math.atan2(x1 - x0, z1 - z0) }; };

  // ---------- Dona Cida ----------
  const CIDA_ANDA = [[0, -1.8, -10.6], [10.0, -1.8, -10.6], [10.85, -2.6, -13.4], [11.95, -2.6, -13.4], [13.55, -0.5, -7.1], [17.0, -0.5, -7.1], [18.55, -2.4, -12.4], [20.3, -2.4, -12.4], [23.0, -2.2, -3.0], [28.0, -3.0, 9.5], [31.5, -4.2, 21.0], [33.7, P_TORRE.x + 0.05, 28.3], [60, P_TORRE.x + 0.05, 28.3]];
  function poseCida(t, camPos) {
    const r = cida.raiz; let p = {};
    const boca = bocaDe("CIDA", t);
    if (t < T_IMPACTO) {
      flamingo.visible = false; balde.visible = t < 20.3; peixeMao.visible = t > 11.5 && t < 20.3;
      const a = andaEntre(CIDA_ANDA, t);
      if (t < 33.75) {
        r.position.set(a.x, areiaY(a.z), a.z);
        if (t > 20.3) {   // corre atrás do protagonista, uns 1,7 s depois dele
          const k = progCorrida(t - 1.7), q = curvaCorrida.getPoint(k), tg = curvaCorrida.getTangent(k), off = lerp(-1.4, 0, smooth(30, 33.5, t));
          const b = smooth(20.3, 24.7, t); const x = lerp(-2.4, q.x + off, b), z = lerp(-12.4, q.z, b);
          r.position.set(x, areiaY(z), z); r.rotation.y = b < 0.98 ? Math.atan2(q.x + off - x + 0.01, q.z - z + 0.01) * (1 - b) + Math.atan2(tg.x, tg.z) * b : Math.atan2(tg.x, tg.z);
          p = correr(t * 9.5, 0.95); p.ombD = [-2.3 + 0.5 * Math.sin(t * 9.5), 0, 0.4]; p.ombE = [-2.3 - 0.5 * Math.sin(t * 9.5), 0, -0.4]; p.cotD = -0.6; p.cotE = -0.6; p.espanto = 1;   // braços para cima, desesperada
        } else if (a.anda) { p = andar(t * 6.5, 0.9); r.rotation.y = a.dir; }
        else {
          // parada: olhando o mar, depois falando com a câmera, catando peixe
          let ry = Math.PI; if (t > 11.6 && t < 17.0) ry = viraPara(r.position, camPos); if (t >= 17.0) ry = Math.PI + 0.3;
          if (t > 19.4) ry = lerp(Math.PI + 0.3, Math.PI, smooth(19.4, 19.8, t));
          r.rotation.y = t > 11.0 && t < 11.6 ? lerp(r.rotation.y, ry, 0.5) : ry;
          p = { ombD: [0.1, 0, 0.5], ombE: [0.1, 0, -0.5], cotD: -1.6, cotE: -1.6 };                       // mãos na cintura
          const cata = janela(10.9, 11.15, 11.45, 11.75, t) + janela(18.6, 18.8, 19.1, 19.35, t);
          if (cata > 0) p = misturaPose(p, { torso: [1.1, 0, 0], cab: [-0.5, 0, 0], quadD: [-0.5, 0, 0], quadE: [-0.5, 0, 0], joeD: 0.9, joeE: 0.9, alt: -0.22, ombD: [-1.2, 0, 0.1], ombE: [-0.6, 0, -0.1], cotD: -0.2, cotE: -0.3 }, cata);
          const fala = janela(13.5, 13.7, 15.2, 15.5, t);
          if (fala > 0) p = misturaPose(p, { ombD: [-1.7 - 0.25 * Math.sin(t * 7), 0, 0.3], cotD: -0.9, ombE: [-0.4 - 0.2 * Math.sin(t * 5), 0, -0.2], cotE: -0.6, torso: [-0.05, 0.1 * Math.sin(t * 3), 0], cab: [-0.1 + 0.08 * Math.sin(t * 6), 0, 0.06 * Math.sin(t * 4)] }, fala);
          const desdem = janela(15.6, 15.9, 16.9, 17.2, t);   // "ah, deixa disso" com a mão
          if (desdem > 0) p = misturaPose(p, { ombD: [-0.9, 0.3, 0.6 + 0.4 * Math.sin(t * 11)], cotD: -1.3, cab: [0.05, -0.3, 0] }, desdem);
          const susto = janela(19.4, 19.6, 20.3, 20.4, t);
          if (susto > 0) p = misturaPose(p, { ombD: [-2.4, 0, 0.4], ombE: [-2.4, 0, -0.4], cotD: -0.4, cotE: -0.4, torso: [-0.2, 0, 0], cab: [-0.35, 0, 0], espanto: 1 }, susto);
          p.alt = (p.alt || 0) + 0.008 * Math.sin(t * 2.2);
        }
      } else {
        // subindo a escada atrás do protagonista
        const k = smooth(33.8, 36.4, t), sobe = k * 2.2; const y0 = areiaY(28.7);
        r.position.set(P_TORRE.x + 0.05, y0 + sobe, escadaZ(sobe + 0.45) - 0.42); r.rotation.y = 0;
        const ph = t * 7;
        p = { torso: [0.15, 0, 0], cab: [-0.9 * janela(34.6, 34.9, 35.9, 36.1, t) - 0.2, 0, 0], ombD: [-2.6 + 0.4 * Math.sin(ph), 0, 0.15], ombE: [-2.6 - 0.4 * Math.sin(ph), 0, -0.15], cotD: -0.5, cotE: -0.5,
          quadD: [-0.9 - 0.4 * Math.sin(ph), 0, 0], quadE: [-0.9 + 0.4 * Math.sin(ph), 0, 0], joeD: 1.2 + 0.4 * Math.sin(ph), joeE: 1.2 - 0.4 * Math.sin(ph), espanto: 1 };
      }
    } else {
      // boiando na boia de flamingo
      balde.visible = false; peixeMao.visible = t > 46.0 && t < 50.5;
      const b = V(-1.3 + 0.03 * (t - 42), NIVEL_ENCHENTE + 0.06 * Math.sin(t * 1.6 + 1), 34.9 + 0.04 * (t - 42));
      flamingo.visible = true; flamingo.position.copy(b); flamingo.rotation.set(0.06 * Math.sin(t * 1.3), viraPara(b, camPos) + 0.6 + 0.1 * Math.sin(t * 0.7), 0.05 * Math.sin(t * 1.7));
      r.position.set(b.x, b.y - 0.95, b.z); r.rotation.y = viraPara(b, camPos);
      p = { ombD: [-0.4, 0, 1.1], ombE: [-0.4, 0, -1.1], cotD: -0.6, cotE: -0.6, quadD: [-0.4, 0, 0.1], quadE: [-0.2, 0, -0.1], joeD: 0.6, joeE: 0.4 };
      const fala = janela(46.5, 46.8, 49.0, 49.4, t);
      if (fala > 0) p = misturaPose(p, { ombD: [-2.5 - 0.2 * Math.sin(t * 8), 0, 0.3], cotD: -0.5, cab: [-0.1, 0, 0.1 * Math.sin(t * 5)], torso: [0, 0.15 * Math.sin(t * 3), 0] }, fala);
      const ri = janela(56.2, 56.5, 60, 61, t);
      if (ri > 0) { const tr = Math.sin(t * 22) * 0.05; p = misturaPose(p, { torso: [-0.25 + tr, 0, 0], cab: [-0.45 + tr * 2, 0, 0.08 * Math.sin(t * 9)], ombD: [-1.45, 0.2, 0.25], cotD: -0.1, ombE: [-0.6, 0, -0.5], cotE: -2.0 }, ri); }
    }
    p.riso = Math.max(janela(12.5, 12.8, 15.0, 15.4, t) * 0.7, janela(46.2, 46.5, 48.4, 48.9, t), janela(56.3, 56.6, 60, 61, t));
    p.boca = boca; p.pisca = pisca(t, 1.3); if (t > 19.3 && t < 40) p.espanto = Math.max(p.espanto || 0, 0.6);
    cida.pose(p); cida.olhar(camPos, 1);
  }
  // ---------- vendedor ----------
  const VEND_ANDA = [[0, 6.5, -6.3], [5.0, 6.5, -6.3], [11.6, -3.4, -6.6], [14.2, -7.6, -7.4], [21.4, -7.6, -7.4]];
  function poseVend(t, camPos, posEU) {
    const r = vend.raiz; let p = {};
    const boca = bocaDe("VENDEDOR", t);
    if (t < T_IMPACTO) {
      barcoIsopor.visible = false; picole.visible = false; isoporV.visible = true;
      if (t < 21.4) {
        const a = andaEntre(VEND_ANDA, t); r.position.set(a.x, areiaY(a.z), a.z);
        if (a.anda) { p = andar(t * 6.2, 0.85); r.rotation.y = a.dir; p.cab = [0, 0.5 * janela(5.6, 6.0, 10.0, 10.6, t), 0]; p.ombE = [-0.2, 0, -0.25]; p.cotE = -1.2;
          if (boca > 0.05 || janela(5.9, 6.0, 10.2, 10.3, t) > 0) { p.ombD = [-2.6 + 0.3 * Math.sin(t * 5), 0, 0.2]; p.cotD = -0.6; } }
        else { r.rotation.y = Math.PI; p = { ombD: [0, 0, 0.12], ombE: [0, 0, -0.25], cotE: -1.0, cotD: -0.3 }; if (t > 20.4) { r.rotation.y = Math.PI; p = misturaPose(p, { torso: [-0.15, 0, 0], ombD: [-2.0, 0, 0.3], cotD: -0.5, espanto: 1 }, smooth(20.4, 20.8, t)); } }
      } else {
        // correndo ao lado do protagonista (fica para trás e desvia para o quiosque)
        const kE = progCorrida(t); const lag = lerp(0.0, 0.11, smooth(26.3, 30.5, t));
        const q = curvaCorrida.getPoint(clamp(kE - 0.02 - lag)); let alvo = V(q.x - 1.8, 0, q.z - 0.4);
        const ini = V(-7.6, 0, -7.4); const ent = smooth(21.4, 25.6, t); alvo = ini.clone().lerp(alvo, ent);
        const sai = smooth(30.8, 34.5, t); alvo.lerp(V(-13, 0, 32), sai);
        const prev = V(r.position.x, 0, r.position.z);
        r.position.set(alvo.x, areiaY(alvo.z), alvo.z);
        const dz = curvaCorrida.getTangent(clamp(kE)); r.rotation.y = Math.atan2(dz.x, dz.z) * (1 - sai) + sai * Math.atan2(-6, 8) + (1 - ent) * 0.6;
        p = correr(t * 9.8, 1); p.ombE = [-0.3, 0, -0.35]; p.cotE = -1.3;
        const fala = janela(26.2, 26.4, 29.4, 29.6, t);
        if (fala > 0) { p = misturaPose(p, { cab: [-0.1, -0.9, 0], ombD: [-1.6 + 0.3 * Math.sin(t * 9), 0, 0.5], cotD: -0.6 }, fala); }
      }
      vend.raiz.visible = true;
    } else {
      isoporV.visible = false; barcoIsopor.visible = t > 47.5;
      const k = clamp((t - 48.3) / 5.6); const b = V(lerp(6.0, -5.5, k), NIVEL_ENCHENTE - 0.18 + 0.05 * Math.sin(t * 1.9), lerp(34.4, 34.8, k));
      barcoIsopor.position.copy(b); barcoIsopor.rotation.set(0.05 * Math.sin(t * 1.4), -Math.PI / 2 + 0.2 * Math.sin(t * 0.5), 0.07 * Math.sin(t * 1.9));
      vend.raiz.visible = t > 47.5; r.position.set(b.x, b.y + 0.12 - 0.5, b.z); r.rotation.y = viraPara(b, camPos);
      p = { quadD: [-1.55, 0, 0.15], quadE: [-1.55, 0, -0.15], joeD: 1.6, joeE: 1.6, ombE: [-0.3, 0, -0.5], cotE: -0.8, torso: [0.05, 0, 0] };
      picole.visible = true;
      const fala = janela(49.0, 49.3, 52.9, 53.2, t);
      p = misturaPose(p, somaPose(p, { ombD: [-2.8 + 0.25 * Math.sin(t * 6), 0, 0.15], cotD: -0.3, cab: [-0.1, 0, 0.1 * Math.sin(t * 4)] }), fala);
    }
    p.riso = janela(49.2, 49.5, 52.5, 53, t) * 0.8; p.espanto = Math.max(p.espanto || 0, boca > 0.1 && t < 40 ? 0.6 : 0);
    p.boca = boca; p.pisca = pisca(t, 2.9); if (t > 20.4 && t < 40) p.espanto = 1;
    vend.pose(p); vend.olhar(t < T_IMPACTO && t > 21 ? posEU : camPos, 1);
  }
  // ---------- figurantes ----------
  function poseFigurantes(t) {
    figurantes.forEach((f, i) => {
      const vis = t < T_IMPACTO; f.p.raiz.visible = vis; if (!vis) return;
      const foge = Math.max(0, t - (20.8 + (i % 4) * 0.5));
      if (foge <= 0) { f.p.pose({ ombD: [0.05 * Math.sin(t + i), 0, 0.12], ombE: [0, 0, -0.12], cotD: -0.2, cotE: -0.2, cab: [0, 0.3 * Math.sin(t * 0.3 + f.sem), 0], pisca: pisca(t, f.sem) }); f.p.raiz.position.set(f.x0, areiaY(f.z0), f.z0); }
      else { const z = f.z0 + foge * f.vel, x = f.x0 + f.lado * (1 - Math.exp(-foge * 0.08)) * 0.3; f.p.raiz.position.set(x, areiaY(z), z); f.p.raiz.rotation.y = 0.15 * Math.sign(f.lado); f.p.pose({ ...correr(t * 9.5 + f.sem, 1), espanto: 1 }); }
    });
  }
  // ---------- mãos do protagonista ----------
  const mBase = new THREE.Matrix4(), qMao = new THREE.Quaternion();
  const baseMao = (f, b) => { const z = f.clone().normalize().negate(); const y = b.clone().sub(z.clone().multiplyScalar(b.dot(z))).normalize(); const x = V(0, 0, 0).crossVectors(y, z); mBase.makeBasis(x, y, z); return qMao.setFromRotationMatrix(mBase).clone(); };
  function pos_mao(lado, pose, p, f, b) { const m = maos[lado][pose]; m.visible = false; m.position.copy(p); m.quaternion.copy(baseMao(f, b)); return m; }
  function atualizaMaos(t, cm) {
    for (const l of ["D", "E"]) for (const k in maos[l]) maos[l][k].visible = false;
    coco.visible = false; siri.visible = false;
    const sw = (a) => Math.sin(a);
    if (t < 19.62) {
      // segurando o coco; gole de canudo em 2.0–3.9
      const gole = janela(1.9, 2.5, 3.4, 4.0, t), lev = janela(15.55, 15.8, 16.1, 16.4, t), cai = smooth(19.35, 19.62, t);
      const c = V(lerp(0.06, 0.015, gole), lerp(-0.29, -0.19, gole) - 0.05 * lev + 0.006 * sw(t * 1.3) + 0.05 * cai, lerp(-0.44, -0.34, gole));
      c.y -= 0.075; c.x += 0.03; coco.visible = true; coco.position.copy(c); coco.quaternion.setFromEuler(new THREE.Euler(0.25 + 0.45 * gole, 0, -0.12)); coco.scale.setScalar(0.62);
      pos_mao("D", "caneca", c.clone().add(V(0.1, -0.012, 0.05)), V(-1, 0.1, -0.35), V(0.2, 0.3, 1));
      if (t > 15.55 && t < 19.35) pos_mao("E", "aberta", V(-0.1, -0.34 + 0.08 * lev, -0.34), V(0.15, 0.2, -1), V(0, 1, 0.1));
    }
    if (t >= 19.62 && t < 23.1) { const k = smooth(19.62, 19.95, t) * (1 - smooth(22.7, 23.1, t)); const tr = 0.008 * sw(t * 31);
      pos_mao("D", "aberta", V(0.1, lerp(-0.42, -0.16, k) + tr, -0.42), V(0.15, 1, 0.1), V(-0.1, 0.1, 1));
      pos_mao("E", "aberta", V(-0.1, lerp(-0.42, -0.17, k) - tr, -0.42), V(-0.15, 1, 0.1), V(0.1, 0.1, 1)); }
    if (cm.onde === "corre") { const ph = cm.passo * Math.PI;
      pos_mao("D", "punho", V(0.11, -0.3 + 0.08 * sw(ph), -0.36 - 0.07 * sw(ph)), V(-0.25, 0.5 + 0.4 * sw(ph), -1), V(0.4, 1, 0.2));
      pos_mao("E", "punho", V(-0.11, -0.3 - 0.08 * sw(ph), -0.36 + 0.07 * sw(ph)), V(0.25, 0.5 - 0.4 * sw(ph), -1), V(-0.4, 1, 0.2)); }
    if (cm.onde === "escada") { const ph = (t - 32.2) * 5.4; const a = Math.max(0, sw(ph)), bb = Math.max(0, -sw(ph));
      pos_mao("D", "punho", V(0.08, -0.22 + 0.24 * a, -0.4), V(0, 1, -0.5), V(0, 0.4, 1));
      pos_mao("E", "punho", V(-0.08, -0.22 + 0.24 * bb, -0.4), V(0, 1, -0.5), V(0, 0.4, 1)); }
    if (t > 34.6 && t < 36.2) { pos_mao("D", "punho", V(0.1, -0.3, -0.36), V(0, -0.4, -1), V(0, 1, -0.3)); pos_mao("E", "punho", V(-0.1, -0.3, -0.36), V(0, -0.4, -1), V(0, 1, -0.3)); }
    if (t >= 36.2 && t < T_IMPACTO) { const k = smooth(36.2, 36.6, t); const tr = 0.005 * sw(t * 40) * smooth(37, 39, t);
      pos_mao("D", "reza", V(0.012, lerp(-0.4, -0.22, k) + tr, -0.25), V(-0.03, 0.55, -0.85), V(1, 0.08, 0.2));
      pos_mao("E", "reza", V(-0.012, lerp(-0.4, -0.22, k) + tr, -0.25), V(0.03, 0.55, -0.85), V(-1, 0.08, 0.2)); }
    if (cm.onde === "fundo") { const k = t - T_IMPACTO;
      pos_mao("D", "aberta", V(0.09 + 0.05 * sw(k * 9), -0.17 + 0.1 * sw(k * 7), -0.42), V(0.3 * sw(k * 5), 0.6, -1), V(0, 1, 0.3));
      pos_mao("E", "aberta", V(-0.09 + 0.05 * sw(k * 8), -0.2 + 0.1 * sw(k * 6 + 1), -0.42), V(-0.3 * sw(k * 6), 0.6, -1), V(0, 1, 0.3)); }
    if (cm.onde === "boia") {
      if (t > 42.3 && t < 46.1) { const k = smooth(42.3, 42.9, t), sac = 0.035 * sw(t * 18) * janela(43.0, 43.2, 45.4, 45.8, t), joga = smooth(45.75, 46.1, t);
        const m = pos_mao("D", "aberta", V(0.05 + sac + 0.2 * joga, lerp(-0.45, -0.1, k) + 0.15 * joga, -0.4 - 0.05 * joga), V(0.2, 1, -0.25), V(0.1, -0.25, 1));
        const ponta = V(-0.03, -0.005, -0.19).applyQuaternion(m.quaternion).add(m.position);
        siri.visible = joga < 0.95; mBase.makeBasis(V(-1, 0, 0), V(0, 0, 1), V(0, 1, 0)); siri.quaternion.setFromRotationMatrix(mBase).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0.25 * sw(t * 23), 0.3 * sw(t * 9), 0.2 * sw(t * 17)))); siri.scale.setScalar(0.62);
        siri.position.copy(ponta).sub(V(0.065, 0.012, 0.11).multiplyScalar(0.62).applyQuaternion(siri.quaternion));
        if (joga > 0) siri.position.add(V(0.8 * joga, 0.5 * joga, -0.6 * joga));
        pos_mao("E", "aberta", V(-0.1, -0.36 + 0.03 * sw(t * 2), -0.36), V(0, -0.3, -1), V(0, 1, -0.2)); }
      else if (t > 53.2 && t < 54.7) { const k = janela(53.2, 53.6, 54.3, 54.7, t);
        pos_mao("D", "aberta", V(0.08 + 0.03 * sw(t * 6), -0.3 - 0.12 * k, -0.3), V(0.1, -0.6, -1), V(0, 1, -0.3));
        pos_mao("E", "aberta", V(-0.08 - 0.03 * sw(t * 6), -0.3 - 0.12 * k, -0.3), V(-0.1, -0.6, -1), V(0, 1, -0.3)); }
      else if (t > 54.85 && t < 56.3) { const k = janela(54.85, 55.2, 55.9, 56.3, t);
        pos_mao("D", "aberta", V(0.07, lerp(-0.4, -0.19, k), lerp(-0.35, -0.55, k)), V(-0.15, 0.35, -1), V(0, 1, 0.3)); }
      else { const ph = t * 1.8;   // remando de leve
        pos_mao("D", "aberta", V(0.11 + 0.03 * sw(ph), -0.33 + 0.03 * sw(ph * 2), -0.36 + 0.06 * Math.cos(ph)), V(0.2, -0.25, -1), V(0, 1, -0.1));
        pos_mao("E", "aberta", V(-0.11 - 0.03 * sw(ph + 1), -0.33 + 0.03 * sw(ph * 2 + 1), -0.36 + 0.06 * Math.cos(ph + 1)), V(-0.2, -0.25, -1), V(0, 1, -0.1)); }
    }
  }
  // coco que cai na areia quando ele vê a onda
  const posCocoCai = () => { camera.updateMatrixWorld(); return camera.localToWorld(V(0.075, -0.28, -0.47)); };
  let cocoQueda = null;

  const FOCO = [[0, 9], [1.8, 9], [2.3, 0.55], [3.7, 0.55], [4.4, 14], [5.8, 4.5], [9.7, 3.5], [10.0, 30], [11.6, 12], [13.5, 4], [15.4, 4], [17.4, 300], [23.2, 200], [26.3, 2.6], [29.0, 2.6], [29.3, 4.5], [30.7, 12], [32.2, 1.5], [34.6, 1.8], [36.1, 80], [38.6, 30], [39.6, 4], [42.0, 4], [42.4, 0.6], [45.8, 0.6], [46.2, 3.5], [49.0, 3.6], [49.2, 4], [53.0, 1.2], [54.8, 2.8], [56.3, 3.6], [60, 3.6]];

  function quadro(t) {
    uTempo.value = t;
    // ---------- mar, onda, ambiente ----------
    const depois = t >= T_IMPACTO;
    const nv = depois ? NIVEL_ENCHENTE : nivelMar(t);
    mar.position.y = nv; matMar.uniforms.uTurvo.value = depois ? 0.55 : 0; matMar.uniforms.uEspuma.value = depois ? 0 : 1;
    matMar.side = depois ? THREE.DoubleSide : THREE.FrontSide;
    uMolhado.value = depois ? 9 : 0.12; uEnchente.value = depois ? 1 : 0;
    // a areia descoberta pelo mar fica molhada
    atualizaPeixes(t); vento(t);
    praia.visible = !depois; destrocos.visible = depois;
    // ---------- câmera ----------
    { const c0 = poseCamera(t); aplicaCamera(c0, camera); poseCida(t, camera.position); poseVend(t, camera.position, camera.position); }
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    const ca = poseCamera(Math.max(0, t - 1 / 120)); aplicaCamera(ca, camAnt);
    const debaixo = cm.onde === "fundo" && t > T_IMPACTO + 0.12;
    atualizaOnda(t);
    { const vis = onda.visible && ondaH(t) > 2; borrifo.visible = vis;
      if (vis) { const Hh = ondaH(t), zf = ondaZ(t), b = ondaBase(t), cu = ondaCurva(t); const mt = new THREE.Matrix4(), q = new THREE.Quaternion();
        camera.updateMatrixWorld(); camera.getWorldQuaternion(q);
        dadosB.forEach((d, i) => { const f = (d.f + t * d.v * 0.25) % 1; const y = b + Hh * (1.0 + 0.05 * cu) + f * Hh * 0.35 * (0.6 + d.s * 0.4); const z = zf + Hh * lerp(0.1, 0.55, cu) - f * 6 - 0.006 * d.x * d.x / 100;
          const pp = V(d.x, y, z); const dc = pp.distanceTo(camera.position); const s = (2 + d.s * 4) * (0.3 + f) * Hh / 20 * smooth(20, 45, dc); mt.compose(pp, q, V(s, s, s)); borrifo.setMatrixAt(i, mt); });
        borrifo.instanceMatrix.needsUpdate = true; } }
    // ---------- destroços boiando ----------
    if (depois) boiando.forEach((b, i) => { const dr = (t - T_IMPACTO) * 0.25; b.o.position.set(b.x + 0.4 * Math.sin(t * 0.3 + b.sem) + dr * 0.3, NIVEL_ENCHENTE - b.afunda + 0.07 * Math.sin(t * 1.5 + b.sem * 2) + 0.04 * Math.sin(t * 2.7 + b.sem), b.z + dr * 0.5);
      b.o.rotation.set(0.08 * Math.sin(t * 1.3 + b.sem) * b.gira + b.inc * 0.3, b.ry + 0.1 * t * (i % 2 ? 1 : -1) * b.gira, 0.08 * Math.sin(t * 1.7 + b.sem) * b.gira); });
    // sunga
    sunga.visible = t > 53.0; if (sunga.visible) { const k = t - 53; sunga.position.set(0.55 + 0.22 * k, NIVEL_ENCHENTE + 0.09 + 0.05 * Math.sin(t * 1.8), 35.7 - 0.16 * k); sunga.rotation.set(0.55 + 0.1 * Math.sin(t * 1.6), 0.2 + 0.15 * Math.sin(t * 0.4), 0.1 * Math.sin(t * 2.1)); sunga.scale.setScalar(1.3); }
    // ---------- pessoas ----------
    poseCida(t, camera.position);
    poseVend(t, camera.position, camera.position);
    poseFigurantes(t);
    atualizaMaos(t, cm);
    // coco caindo
    if (t > 19.62 && t < T_IMPACTO) { if (!cocoQueda) { const c = new THREE.Vector3(); cocoQueda = c; } const k = clamp((t - 19.62) / 0.45); const z0 = P_CADEIRA.z - 2.0; const ini = V(1.32, areiaY(z0) + 1.25, z0 - 0.38), fim = V(1.36, areiaY(z0 - 0.5) + 0.08, z0 - 0.5);
      cocoChao.visible = true; cocoChao.position.copy(ini.clone().lerp(fim, k * k)); cocoChao.position.y = lerp(ini.y, fim.y, k * k) + (k >= 1 ? 0 : 0); cocoChao.rotation.set(k * 2.4, 0, k * 1.1 + 0.4); cocoChao.scale.setScalar(0.85); } else cocoChao.visible = false;
    // ---------- debaixo d'água ----------
    fundoAgua.visible = debaixo; ceuM.visible = !debaixo;
    if (debaixo) {
      scene.fog.color.setRGB(0.04, 0.24, 0.26); scene.fog.density = 0.38; uNevoa.value.setRGB(0.04, 0.24, 0.26); uDens.value = 0.38;
      scene.background = scene.fog.color;
      fundoAgua.position.copy(camera.position); const k = t - T_IMPACTO;
      const mt = new THREE.Matrix4(), q = new THREE.Quaternion();
      dadosBl.forEach((b, i) => { const y = ((b.y + k * b.v + 2) % 4) - 2; const s = b.s * (1 + 0.2 * Math.sin(t * 20 + i)); mt.compose(V(b.x + 0.1 * Math.sin(t * 3 + b.f), y, b.z).applyAxisAngle(V(0, 1, 0), k * 1.5), q, V(s, s, s)); bolhas.setMatrixAt(i, mt); }); bolhas.instanceMatrix.needsUpdate = true;
      camera.getWorldQuaternion(q);
      for (let i = 0; i < 60; i++) { const a = i * 2.4 + k * 0.7, r = 0.5 + (i % 7) * 0.45; mt.compose(V(Math.cos(a) * r, Math.sin(i * 1.7 + k) * 1.5, Math.sin(a) * r), q, V(0.9 + (i % 3), 0.9 + (i % 3), 1)); turvo.setMatrixAt(i, mt); } turvo.instanceMatrix.needsUpdate = true;
      raios.forEach((m, i) => { m.position.set(-3 + i, 3, -2 - (i % 3)); m.rotation.set(0.2, i * 0.4, 0.25 + 0.1 * Math.sin(t + i)); m.material.opacity = 0.12 + 0.06 * Math.sin(t * 2 + i); });
      voando.forEach((v, i) => { const kk = clamp(k / 2.5); v.o.position.copy(v.a.clone().lerp(v.b, kk)).applyAxisAngle(V(0, 1, 0), k * 1.2); v.o.rotation.set(v.w.x * k, v.w.y * k, v.w.z * k); });
    } else {
      scene.fog.color.copy(COR_NEVOA); scene.fog.density = depois ? 0.0008 : 0.0005; uNevoa.value.copy(COR_NEVOA); uDens.value = scene.fog.density; scene.background = null;
    }
    // ---------- luz ----------
    solEm(camera.position.clone().addScaledVector(cm.dir, 14));
    renderer.toneMappingExposure = 1.15;
    // ---------- foco, pós ----------
    uDof.uFoco.value = chave(FOCO, t);
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.0022); }
    final.uniforms.uT.value = t;
    final.uniforms.uAgua.value = debaixo ? 1 : 0;
    final.uniforms.uBranco.value = smooth(39.15, 39.55, t) * (1 - smooth(39.6, 39.9, t)) * 0.92;
    final.uniforms.uMolhado.value = depois && !debaixo ? 0.9 * (1 - smooth(42.4, 45.5, t)) : 0;
    final.uniforms.uPreto.value = smooth(59.55, 59.95, t);
    // ---------- desenha ----------
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far;
    renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
