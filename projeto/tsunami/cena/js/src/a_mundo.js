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
