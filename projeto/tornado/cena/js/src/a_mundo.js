// Tornado — POV, versão realista. 60 s, 9:16, desenhado em 1440x2560 (pixel ratio da página).
// Contrato: criarCena(canvas, tempo) -> { quadro(t) } ; cada quadro é determinístico (nada depende do relógio).
// Gerado por: cat src/a_mundo.js src/b_camera.js src/c_quadro.js > cena.js
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { EXRLoader } from "three/addons/loaders/EXRLoader.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { carregaMalha } from "./malha.js";

// ---------- utilidades ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const expoOut = (k) => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * k));
const inOutExpo = (k) => (k <= 0 ? 0 : k >= 1 ? 1 : k < 0.5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2);
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const n1 = (x) => { const i = Math.floor(x), f = x - i, h = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }; const u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u) * 2 - 1; };
const ruido = (t, s) => n1(t * s) * 0.6 + n1(t * s * 2.13 + 7.1) * 0.3 + n1(t * s * 4.7 + 3.3) * 0.1;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function canvasTex(w, h, desenhar, srgb = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; desenhar(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const texBrilho = canvasTex(128, 128, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.4, "rgba(255,255,255,0.4)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, w, w); });
const RUIDO_GLSL = `
  float hash3(vec3 p){ p=fract(p*0.3183099+.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float noise3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
    return mix(mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z); }
  float fbm3(vec3 p, int o){ float s=0., a=.5, t=0.; for(int i=0;i<5;i++){ if(i>=o) break; s+=a*noise3(p); t+=a; p=p*2.03+vec3(1.7,9.2,3.1); a*=.5; } return s/t; }`;

// ---------- montagem ----------
export async function criarCena(canvas, T) {
  const DUR = T.dur, PR = window.devicePixelRatio || 1, W = 1080, H = 1920;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(PR); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1.2;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(new THREE.Color("#7f877f"), 0.0065);
  const camera = new THREE.PerspectiveCamera(64, W / H, 0.02, 3000); scene.add(camera);

  // ---------- texturas e materiais PBR ----------
  const tl = new THREE.TextureLoader();
  const carrega = async (n, srgb) => { const t = await tl.loadAsync(`assets/tex/${n}`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  async function pbr(nome, { tam = 1, rug = 1, ns = 1, cor = "#ffffff", semR = false, metal = 0 } = {}) {
    const [map, normalMap, roughnessMap] = await Promise.all([carrega(nome + ".jpg", true), carrega(nome + "_n.png", false), semR ? null : carrega(nome + "_r.jpg", false)]);
    const m = new THREE.MeshStandardMaterial({ map, normalMap, roughnessMap, roughness: rug, metalness: metal, color: cor, normalScale: new THREE.Vector2(ns, ns) });
    m.userData.tam = tam; return m;
  }
  const M = {};
  [M.grama, M.asfalto, M.reboco, M.telha, M.madeira, M.azulejo, M.piso, M.casca, M.concreto] = await Promise.all([
    pbr("grama", { tam: 3, ns: 0.9 }), pbr("asfalto", { tam: 4, ns: 0.7 }), pbr("reboco", { tam: 2.2, ns: 0.6 }), pbr("telha", { tam: 2.4, ns: 1.2 }),
    pbr("madeira", { tam: 1.4, ns: 0.6 }), pbr("azulejo", { tam: 1.2, ns: 0.8 }), pbr("piso", { tam: 1.0, ns: 0.6 }), pbr("casca", { tam: 1.2, ns: 1.5 }), pbr("concreto", { tam: 2.0, ns: 0.6 })]);
  const reboco = (cor) => { const m = M.reboco.clone(); m.color.set(cor); m.userData.tam = M.reboco.userData.tam; return m; };
  const std = (cor, rug = 0.6, metal = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, metalness: metal, ...extra });
  M.vidro = std("#1c2328", 0.04, 0.5, { envMapIntensity: 1.6 });
  M.aluminio = std("#c9cbcc", 0.35, 0.85); M.pintBranca = std("#e9e7e1", 0.55); M.ferro = std("#2a2a2c", 0.5, 0.7);
  M.porcelana = new THREE.MeshPhysicalMaterial({ color: "#f3f2ee", roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.05 });
  M.plasticoBr = std("#eceae4", 0.42); M.plasticoVd = std("#2d5e3a", 0.5);
  const folhasTex = await carrega("folhas.png", true);

  // geometria de caixa com UV em metros (textura em escala real)
  function caixaG(w, h, d, tam = 1) {
    const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv, dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
    for (let f = 0; f < 6; f++) for (let i = 0; i < 4; i++) { const k = f * 4 + i; uv.setXY(k, uv.getX(k) * dims[f][0] / tam, uv.getY(k) * dims[f][1] / tam); }
    return g;
  }
  const sombras = (o, cast = true, rec = true) => { o.traverse((m) => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = rec; } }); return o; };
  const caixa = (w, h, d, x, y, z, mat, pai = scene) => { const m = new THREE.Mesh(caixaG(w, h, d, mat.userData?.tam || 1), mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; pai.add(m); return m; };
  function plano(w, h, mat, tam = mat.userData?.tam || 1) { const g = new THREE.PlaneGeometry(w, h); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / tam, uv.getY(i) * h / tam); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; return m; }

  // ---------- luz ----------
  const hemi = new THREE.HemisphereLight("#a9b3a8", "#4b4a3c", 0.55); scene.add(hemi);
  const sol = new THREE.DirectionalLight("#e9eee2", 1.1); sol.position.set(-40, 90, 30); scene.add(sol); scene.add(sol.target);
  sol.target.position.set(4, 0, 0); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 10, far: 220 }); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.03; sol.shadow.radius = 4;
  const pmrem = new THREE.PMREMGenerator(renderer);
  const hdrCalmo = await new EXRLoader().loadAsync("assets/hdri/sky.exr"); hdrCalmo.mapping = THREE.EquirectangularReflectionMapping;
  const envCalmo = pmrem.fromEquirectangular(hdrCalmo).texture;

  // ---------- tornado: caminho e força (mesmos tempos da versão anterior) ----------
  const posTornado = (t) => {
    if (t < 33) return V(lerp(-70, -22, t / 33), 0, lerp(-330, -95, (t / 33) ** 1.3));
    if (t < 53) return V(lerp(-22, 2, smooth(33, 46, t)), 0, lerp(-95, -30, smooth(33, 44, t)));
    return V(lerp(2, 160, smooth(53, 60, t)), 0, lerp(-30, -160, smooth(53, 60, t)));
  };
  const forca = (t) => clamp(0.25 + 0.75 * smooth(2, 30, t)) * (1 - smooth(52.6, 54.2, t));

  // ---------- céu: base de nuvens de tempestade girando em volta do tornado; abre para o céu real (HDRI) no fim ----------
  const ceuMat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uT: { value: 0 }, uCalma: { value: 0 }, uTor: { value: V(0, 0, -100) }, uHdr: { value: hdrCalmo }, uEsc: { value: 0 } },
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z = gl_Position.w; }`,
    fragmentShader: `uniform float uT,uCalma,uEsc; uniform vec3 uTor; uniform sampler2D uHdr; varying vec3 vD;
      ${RUIDO_GLSL}
      void main(){ vec3 d=normalize(vD); float e=max(d.y,0.);
        // plano de nuvens a 1400 m; coordenadas giram em volta do tornado
        vec2 p = d.xz/(max(d.y,0.02))*1.4; vec2 c0 = uTor.xz/1000.; vec2 r=p-c0; float rad=length(r);
        float giro = uT*0.05 + 1.6/(0.5+rad*1.6) + uT*0.03/(0.3+rad); vec2 q = c0 + mat2(cos(giro),-sin(giro),sin(giro),cos(giro))*r;
        float base = fbm3(vec3(q*0.9, uT*0.015), 5);
        float baixo = fbm3(vec3(q*2.6 + vec2(uT*0.05,0.), uT*0.03+3.), 4);
        float dens = smoothstep(0.32, 0.72, base*0.75 + baixo*0.45);
        vec3 claro = vec3(0.56,0.61,0.57), escuro = vec3(0.17,0.19,0.18);
        vec3 c = mix(claro, escuro, dens);
        c = mix(c, escuro*0.8, smoothstep(1.2, 0.1, rad) * 0.6);               // parede de nuvem perto do funil
        c *= 1.0 - 0.45*uEsc;
        float hz = smoothstep(0.0, 0.12, e);
        vec3 horiz = vec3(0.62,0.66,0.58) + vec3(0.12,0.1,0.0)*pow(max(0.,1.-abs(d.y*12.)),3.)*0.6; // faixa clara (luz de tempestade)
        c = mix(horiz*(1.-0.35*uEsc), c, hz);
        // chuva ao longe: cortinas verticais
        float cort = fbm3(vec3(atan(d.z,d.x)*8., 0., uT*0.05), 3); c = mix(c, vec3(0.42,0.45,0.43), smoothstep(0.55,0.75,cort)*(1.-smoothstep(0.,0.25,e))*0.5);
        vec2 uv = vec2(atan(d.z, d.x)/(2.*3.14159265)+0.5, asin(clamp(d.y,-1.,1.))/3.14159265+0.5);
        vec3 calmo = texture2D(uHdr, uv).rgb * 0.9;
        c = mix(c, calmo, uCalma);
        if (d.y < 0.) c = mix(vec3(0.33,0.35,0.31), calmo, uCalma);
        gl_FragColor = vec4(c, 1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  ceuMat.toneMapped = true;
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(2500, 64, 32), ceuMat); ceu.renderOrder = -10; ceu.frustumCulled = false; scene.add(ceu);
  // ambiente (reflexos) a partir do céu de tempestade
  const ceuCena = new THREE.Scene(); const ceuEnv = new THREE.Mesh(new THREE.SphereGeometry(100, 32, 16), ceuMat); ceuCena.add(ceuEnv);
  ceuMat.uniforms.uT.value = 20; const envTempestade = pmrem.fromScene(ceuCena, 0.04).texture;
  scene.environment = envTempestade; scene.environmentIntensity = 0.9;

  // ---------- tornado volumétrico (ray marching em resolução reduzida, composto na cena com teste de profundidade) ----------
  const TH = 190, TR = 95;
  const torGeo = new THREE.CylinderGeometry(TR, TR, TH, 48, 1, false); torGeo.translate(0, TH / 2, 0);
  const torMat = new THREE.ShaderMaterial({
    side: THREE.BackSide, transparent: true, depthWrite: false, depthTest: false,
    uniforms: { uC: { value: V(0, 0, 0) }, uT: { value: 0 }, uA: { value: 1 }, uNevoa: { value: new THREE.Color("#7f877f") }, uDens: { value: 0.0065 }, uLuz: { value: 1 } },
    vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform vec3 uC, uNevoa; uniform float uT, uA, uDens, uLuz; varying vec3 vW;
      ${RUIDO_GLSL}
      const float H=${TH.toFixed(1)}; const float R=${TR.toFixed(1)};
      float raioF(float y){ float k=clamp(y/H,0.,1.); return mix(6.5, 46., pow(k,1.9)); }
      vec2 eixo(float y){ float k=y/H; return vec2(sin(y*0.021+uT*0.33)*7., cos(y*0.017+uT*0.27)*5.)*k + vec2(k*k*22., -k*k*8.); }
      float dens(vec3 p, int o, out float tipo){
        vec2 q=p.xz-eixo(p.y); float r=length(q);
        float ang = uT*1.1 + 1.6*log(r+4.) - p.y*0.012; float cs=cos(ang), sn=sin(ang);
        vec2 qr = vec2(cs*q.x - sn*q.y, sn*q.x + cs*q.y);
        float n = fbm3(vec3(qr.x*0.06, p.y*0.022 - uT*0.5, qr.y*0.06), o);
        float rf = raioF(p.y)*(0.8+0.45*n);
        float funil = smoothstep(rf, rf*0.45, r) * smoothstep(0., 4., p.y);
        float detr = smoothstep(30., 0., p.y) * smoothstep(42., 9., r) * smoothstep(0.38, 0.72, n);
        float nuvem = smoothstep(115., 175., p.y) * smoothstep(R, 45., r) * smoothstep(0.32, 0.6, n);
        tipo = detr/(funil+detr+nuvem+1e-3);
        return (funil*1.5 + detr*0.9 + nuvem*1.2) * uA;
      }
      void main(){
        vec3 ro=cameraPosition, rd=normalize(vW-cameraPosition);
        vec2 oc=ro.xz-uC.xz; float a=dot(rd.xz,rd.xz), b=dot(oc,rd.xz), c=dot(oc,oc)-R*R; float disc=b*b-a*c; if(disc<0.) discard;
        float sq=sqrt(disc); float t0=(-b-sq)/a, t1=(-b+sq)/a;
        float ty0=(0.-ro.y)/rd.y, ty1=(H-ro.y)/rd.y; if(ty0>ty1){ float s=ty0; ty0=ty1; ty1=s; }
        t0=max(max(t0,ty0),0.); t1=min(t1,ty1); if(t1<=t0) discard;
        const int N=44; float dt=(t1-t0)/float(N);
        float tt=t0+dt*hash3(vec3(gl_FragCoord.xy, fract(uT*7.)*100.));
        vec3 col=vec3(0.); float Tr=1.; float tq=-1.;
        for(int i=0;i<N;i++){
          vec3 p=ro+rd*tt - vec3(uC.x,0.,uC.z); float tipo, t2;
          float d=dens(p,3,tipo);
          if(d>0.01){
            if(tq<0.) tq=tt;
            float d2=dens(p+vec3(-4.,9.,3.),1,t2);
            float luz=exp(-d2*1.3);
            vec3 base=mix(vec3(0.24,0.26,0.25), vec3(0.32,0.27,0.21), tipo);
            vec3 cc=base*(0.22+0.8*luz)*(0.65+0.45*clamp(p.y/H,0.,1.))*uLuz;
            float al=1.-exp(-d*dt*0.24);
            col+=Tr*al*cc; Tr*=1.-al; if(Tr<0.02) break;
          }
          tt+=dt;
        }
        if(tq<0.) discard;
        float f=1.-exp(-tq*uDens*0.42); col=mix(col, uNevoa*(1.-Tr), f);
        gl_FragColor=vec4(col, 1.-Tr);
      }`,
  });
  const torCena = new THREE.Scene(); const torProxy = new THREE.Mesh(torGeo, torMat); torProxy.frustumCulled = false; torCena.add(torProxy);
  const ESC_TOR = 1 / 3;
  const rtTor = new THREE.WebGLRenderTarget(Math.round(W * PR * ESC_TOR), Math.round(H * PR * ESC_TOR), { type: THREE.HalfFloatType });
  const torComp = new THREE.Mesh(torGeo, new THREE.ShaderMaterial({
    side: THREE.BackSide, transparent: true, depthWrite: false, fog: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: { tLow: { value: rtTor.texture }, uRes: { value: new THREE.Vector2(W * PR, H * PR) } },
    vertexShader: `void main(){ gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tLow; uniform vec2 uRes; void main(){ gl_FragColor = texture2D(tLow, gl_FragCoord.xy/uRes); }`,
  }));
  torComp.frustumCulled = false; torComp.renderOrder = 5; scene.add(torComp);

  // ---------- bairro ----------
  const R = rng(21);
  { const chao = plano(1400, 1400, M.grama); chao.rotation.x = -Math.PI / 2; scene.add(chao); }
  { const rua = plano(900, 7.2, M.asfalto); rua.rotation.x = -Math.PI / 2; rua.position.set(0, 0.02, -13); scene.add(rua);
    const tinta = std("#d9d2b0", 0.7); for (let x = -200; x < 200; x += 6) { const f = new THREE.Mesh(new THREE.PlaneGeometry(3, 0.12), tinta); f.rotation.x = -Math.PI / 2; f.position.set(x, 0.025, -13); f.receiveShadow = true; scene.add(f); }
    for (const z of [-8.95, -17.05]) { caixa(900, 0.14, 1.7, 0, 0.07, z, M.concreto); caixa(900, 0.16, 0.15, 0, 0.08, z + (z > -13 ? -0.92 : 0.92), M.concreto); } }
  // casas comuns de bairro: reboco pintado, telha cerâmica, janelas de vidro com moldura, muro com portão e caixa d'água
  const CORES = ["#e7dcc6", "#d9c9a2", "#cfd9dc", "#e8d2b8", "#e2e0d8", "#d8c4b0", "#c9d2bd", "#efe3c4"];
  function telhado(larg, prof, alt, pai, x = 0, y = 0, z = 0) {
    const g = new THREE.Group(); g.position.set(x, y, z); pai.add(g);
    const hd = prof / 2 + 0.45, s = Math.hypot(hd, alt), a = Math.atan2(alt, hd);
    for (const lado of [1, -1]) { const m = caixa(larg + 0.9, 0.07, s, 0, alt / 2, lado * hd / 2, M.telha, g); m.rotation.x = lado * a; }
    const cum = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, larg + 0.9, 10, 1, false, 0, Math.PI), M.telha); cum.rotation.z = Math.PI / 2; cum.position.y = alt + 0.02; cum.castShadow = true; g.add(cum);
    const sh = new THREE.Shape(); sh.moveTo(-prof / 2, 0); sh.lineTo(prof / 2, 0); sh.lineTo(0, alt - 0.05); sh.closePath();
    for (const lado of [1, -1]) { const ge = new THREE.ShapeGeometry(sh); const uv = ge.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 2.2, uv.getY(i) / 2.2); const m = new THREE.Mesh(ge, g.userData.parede); m.rotation.y = Math.PI / 2 * lado; m.position.x = lado * larg / 2; m.userData.oit = true; g.add(m); }
    return g;
  }
  function janela(pai, x, y, z, w, h, rot = 0) {
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rot; pai.add(g);
    caixa(w, h, 0.04, 0, 0, -0.04, M.vidro, g);
    caixa(w + 0.1, 0.06, 0.1, 0, h / 2, 0, M.aluminio, g); caixa(w + 0.16, 0.05, 0.2, 0, -h / 2 - 0.02, 0.04, M.pintBranca, g);
    for (const s of [-1, 1]) caixa(0.06, h, 0.1, s * w / 2, 0, 0, M.aluminio, g);
    caixa(0.04, h, 0.06, 0, 0, 0.0, M.aluminio, g);
    return g;
  }
  function casa(x, z, w, d, rot, cor) {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rot; scene.add(g); const par = reboco(cor);
    caixa(w, 2.9, d, 0, 1.45, 0, par, g); caixa(w + 0.04, 0.35, d + 0.04, 0, 0.17, 0, reboco("#9a968c"), g);
    const tl = telhado(w, d, 1.5, g, 0, 2.9, 0); tl.children.forEach((m) => { if (m.userData.oit) m.material = par; }); tl.rotation.y = Math.PI / 2; tl.scale.set(d / w * 0 + 1, 1, 1);
    tl.rotation.y = 0; // cumeeira ao longo de x
    const porta = caixa(0.9, 2.1, 0.06, w * 0.18, 1.05, d / 2 + 0.01, M.madeira, g); porta.material = M.madeira;
    janela(g, -w * 0.22, 1.55, d / 2 + 0.03, 1.3, 1.0); if (w > 9.5) janela(g, w * 0.38, 1.55, d / 2 + 0.03, 1.0, 1.0);
    // muro baixo com portão
    const mur = reboco("#d6d0c4"); caixa(w + 1.5, 1.1, 0.18, -0.2, 0.55, d / 2 + 3.2, mur, g).scale.x = 0.62; g.children[g.children.length - 1].position.x = -w * 0.2 - 0.5;
    const gp = new THREE.Group(); gp.position.set(w * 0.36, 0, d / 2 + 3.2); g.add(gp); for (let i = 0; i < 18; i++) caixa(0.025, 1.4, 0.025, -1.4 + i * 0.165, 0.7, 0, M.ferro, gp); caixa(3.0, 0.05, 0.04, 0, 1.35, 0, M.ferro, gp); caixa(3.0, 0.05, 0.04, 0, 0.1, 0, M.ferro, gp);
    if (R() < 0.55) { const cx = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.5, 0.75, 20), std("#2d5d9a", 0.45)); cx.position.set(-w * 0.25, 4.1, -0.6); cx.castShadow = true; g.add(cx); }
    return g;
  }
  for (let i = -6; i <= 6; i++) { const x = i * 14 + (R() - 0.5) * 3; if (Math.abs(x) < 2) continue; casa(x, -24 - R() * 2, 9 + R() * 3, 8, 0, CORES[(R() * 8) | 0]); }
  for (let i = -5; i <= 5; i++) { const x = i * 16; if (x > -12 && x < 28) continue; casa(x, 4, 10, 8, Math.PI, CORES[(R() * 8) | 0]); }
  // postes e fiação (bem brasileiro)
  const fios = [];
  for (let x = -60; x <= 60; x += 30) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, 9, 10), M.concreto); p.position.set(x + 7, 4.5, -9.6); p.castShadow = true; scene.add(p); caixa(1.6, 0.12, 0.12, x + 7, 8.4, -9.6, M.concreto); }
  { const fm = new THREE.LineBasicMaterial({ color: "#1a1a1a" }); for (const dz of [-0.6, 0, 0.6]) { const pts = []; for (let x = -53; x <= 67; x += 1) { const k = ((x - 7) % 30 + 30) % 30 / 30; pts.push(V(x, 8.4 - Math.sin(k * Math.PI) * 0.7, -9.6 + dz * 1.2)); } const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), fm); l.userData.pts = pts.map((p) => p.clone()); fios.push(l); scene.add(l); } }

  // árvores: tronco com casca, galhos e milhares de folhas (cartões com transparência)
  const arvores = [];
  const folhaMat = new THREE.MeshStandardMaterial({ map: folhasTex, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.85, color: "#c8d8b8" });
  const folhaGeo = new THREE.PlaneGeometry(1.3, 1.3);
  function arvore(x, z, s, n = 160) {
    const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g); const Rr = rng((x * 7 + z * 13) | 0);
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.13 * s, 0.24 * s, 3.0 * s, 12), M.casca); tr.position.y = 1.5 * s; g.add(tr);
    const copa = new THREE.Group(); copa.position.y = 2.6 * s; g.add(copa);
    for (let k = 0; k < 5; k++) { const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.04 * s, 0.09 * s, 1.8 * s, 8), M.casca); const a = k / 5 * 6.28 + Rr(); gl.position.set(Math.cos(a) * 0.5 * s, 0.5 * s, Math.sin(a) * 0.5 * s); gl.rotation.set(Math.sin(a) * 0.8, 0, -Math.cos(a) * 0.8); copa.add(gl); }
    const im = new THREE.InstancedMesh(folhaGeo, folhaMat, n); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    for (let i = 0; i < n; i++) { let px, py, pz; do { px = Rr() * 2 - 1; py = Rr() * 2 - 1; pz = Rr() * 2 - 1; } while (px * px + py * py + pz * pz > 1);
      e.set(Rr() * 6.28, Rr() * 6.28, Rr() * 6.28); q.setFromEuler(e); const sc = (0.7 + Rr() * 0.6) * s;
      m4.compose(V(px * 2.0 * s, py * 1.5 * s + 1.0 * s, pz * 2.0 * s), q, V(sc, sc, sc)); im.setMatrixAt(i, m4);
      im.setColorAt(i, new THREE.Color().setHSL(0.24 + Rr() * 0.05, 0.35 + Rr() * 0.2, 0.32 + Rr() * 0.22)); }
    im.castShadow = true; im.receiveShadow = true; copa.add(im); tr.castShadow = tr.receiveShadow = true;
    arvores.push({ g, copa, f: Rr() * 6 }); return g;
  }
  for (let i = 0; i < 24; i++) { const x = (R() - 0.5) * 170, z = -18.5 - R() * 2 - (R() < 0.5 ? 0 : 14); if (Math.abs(x) < 4) continue; arvore(x, z, 0.95 + R() * 0.6, 110); }
  arvore(-8, -4, 1.35, 260); arvore(25, -3, 1.15, 220); arvore(-14, 2, 1.25, 200); arvore(-9.5, -10.4, 1.0, 140);

  // grama de verdade perto da casa (lâminas instanciadas que balançam com o vento)
  const uVento = { value: 0 }, uTv = { value: 0 };
  { const bg = new THREE.BufferGeometry(); const p = [0, 0, 0, 0.012, 0, 0, 0.003, 0.5, 0, 0.0085, 0.5, 0, 0.006, 1, 0.0];
    bg.setAttribute("position", new THREE.Float32BufferAttribute(p.map((v, i) => v), 3)); bg.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4]); bg.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.75, side: THREE.DoubleSide });
    mat.onBeforeCompile = (sh) => { sh.uniforms.uVento = uVento; sh.uniforms.uTv = uTv;
      sh.vertexShader = "uniform float uVento, uTv;\n" + sh.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
        vec4 wp0 = instanceMatrix*vec4(0.,0.,0.,1.); float fase = wp0.x*0.35 + wp0.z*0.21;
        float k = position.y*position.y; transformed.x += k*(0.08 + 0.35*uVento)*(0.6+0.4*sin(uTv*(3.+6.*uVento)+fase*3.)) ; transformed.z += k*0.12*uVento*sin(uTv*5.+fase*5.);`);
      sh.vertexShader = sh.vertexShader.replace("#include <beginnormal_vertex>", "vec3 objectNormal = vec3(0.,0.,1.);"); };
    const N = 52000; const im = new THREE.InstancedMesh(bg, mat, N); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(); const Rg = rng(77);
    let i = 0; while (i < N) { const x = -12 + Rg() * 40, z = -8.0 + Rg() * 7.6; if (x > -2.2 && x < 2.2 && z > -2.3) continue; if (x > 11.2 && z > -6.3) continue;
      q.setFromAxisAngle(V(0, 1, 0), Rg() * 6.28); const h = 0.07 + Rg() * 0.12; m4.compose(V(x, 0, z), q, V(1 + Rg(), h, 1)); im.setMatrixAt(i, m4);
      im.setColorAt(i, new THREE.Color().setHSL(0.22 + Rg() * 0.06, 0.45 + Rg() * 0.2, 0.17 + Rg() * 0.16)); i++; }
    im.receiveShadow = true; im.frustumCulled = false; scene.add(im); }
  // cerca de madeira pintada (a dele)
  { for (let x = -10; x <= 11; x += 0.16) { const r = caixa(0.09, 0.95, 0.025, x, 0.47, -8.2, M.pintBranca); r.rotation.z = (R() - 0.5) * 0.02; }
    caixa(21.2, 0.08, 0.035, 0.5, 0.75, -8.18, M.pintBranca); caixa(21.2, 0.08, 0.035, 0.5, 0.25, -8.18, M.pintBranca); }

  // ---------- a casa dele (porta em z=0, corredor até o banheiro) ----------
  const casaCor = reboco("#ece2c8"), dentroCor = reboco("#efe9dd");
  caixa(5.6, 3, 0.25, -3.3, 1.5, 0, casaCor); caixa(5.6, 3, 0.25, 3.3, 1.5, 0, casaCor); caixa(1.0, 0.8, 0.25, 0, 2.6, 0, casaCor);
  caixa(0.25, 3, 9, -6.0, 1.5, 4.5, casaCor); caixa(0.25, 3, 9, 6.0, 1.5, 4.5, casaCor); caixa(12.2, 3, 0.25, 0, 1.5, 9.0, casaCor);
  caixa(12.3, 0.4, 0.3, 0, 0.2, -0.02, reboco("#8f8a80"));
  for (const s of [-1, 1]) janela(scene, s * 3.2, 1.7, -0.16, 1.6, 1.2);
  { const bat = caixa(0.08, 2.2, 0.3, -0.54, 1.1, -0.02, M.pintBranca); caixa(0.08, 2.2, 0.3, 0.54, 1.1, -0.02, M.pintBranca); caixa(1.16, 0.08, 0.3, 0, 2.2, -0.02, M.pintBranca);
    const pf = new THREE.Group(); pf.position.set(0.5, 0, 0.1); scene.add(pf); caixa(0.92, 2.15, 0.04, -0.46, 1.08, 0, M.madeira, pf); pf.rotation.y = -1.9; }  // porta da frente aberta
  caixa(0.15, 2.8, 6.0, -0.75, 1.4, 3.0, dentroCor); caixa(0.15, 2.8, 6.0, 0.75, 1.4, 3.0, dentroCor);
  // banheiro: azulejo até 1,8 m, pintura acima
  caixa(0.15, 1.8, 2.8, -1.35, 0.9, 7.5, M.azulejo); caixa(0.15, 1.8, 2.8, 1.35, 0.9, 7.5, M.azulejo); caixa(2.8, 1.8, 0.15, 0, 0.9, 8.85, M.azulejo);
  caixa(0.15, 1.0, 2.8, -1.35, 2.3, 7.5, dentroCor); caixa(0.15, 1.0, 2.8, 1.35, 2.3, 7.5, dentroCor); caixa(2.8, 1.0, 0.15, 0, 2.3, 8.85, dentroCor);
  caixa(0.95, 2.8, 0.15, -0.88, 1.4, 6.05, dentroCor); caixa(0.95, 2.8, 0.15, 0.88, 1.4, 6.05, dentroCor); caixa(0.8, 0.7, 0.15, 0, 2.45, 6.05, dentroCor);
  { const pb = plano(2.7, 2.8, M.piso); pb.rotation.x = -Math.PI / 2; pb.position.set(0, 0.012, 7.45); scene.add(pb);
    const pc = plano(6, 1.5, M.madeira); pc.rotation.set(-Math.PI / 2, 0, Math.PI / 2); pc.position.set(0, 0.012, 3); scene.add(pc);
    const pv = plano(4, 2.2, M.piso); pv.rotation.x = -Math.PI / 2; pv.position.set(0, 0.16, -1.1); scene.add(pv); caixa(4, 0.15, 2.2, 0, 0.075, -1.1, M.concreto); }
  // pia com gabinete, espelho, toalha, papel, frascos, janelinha basculante
  caixa(0.62, 0.72, 0.42, 1.08, 0.36, 7.2, M.madeira); { const tampo = new THREE.Mesh(new RoundedBoxGeometry(0.66, 0.06, 0.46, 3, 0.02), M.porcelana); tampo.position.set(1.08, 0.75, 7.2); tampo.castShadow = true; scene.add(tampo); }
  { const torn = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.014, 0.16, 12), M.aluminio); torn.position.set(1.2, 0.86, 7.2); torn.rotation.z = 0.9; scene.add(torn); }
  caixa(0.02, 0.75, 0.55, 1.27, 1.55, 7.2, std("#c8d4d8", 0.02, 1.0, { envMapIntensity: 1.2 }));
  { const tw = new THREE.Mesh(new RoundedBoxGeometry(0.05, 0.6, 0.38, 3, 0.02), new THREE.MeshPhysicalMaterial({ color: "#5f8fb0", roughness: 0.95, sheen: 1, sheenColor: new THREE.Color("#9fc4dd") })); tw.position.set(-1.28, 1.1, 7.6); tw.castShadow = true; scene.add(tw); }
  { const rolo = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.058, 0.1, 20), std("#f6f5f0", 0.9)); rolo.rotation.x = Math.PI / 2; rolo.rotation.z = Math.PI / 2; rolo.position.set(-1.22, 0.72, 7.9); scene.add(rolo); }
  for (const [x, z, c, h] of [[0.85, 7.08, "#e0405a", 0.18], [0.92, 7.0, "#f0c040", 0.14]]) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, h, 14), std(c, 0.3)); f.position.set(x, 0.78 + h / 2, z); scene.add(f); }
  { const jb = caixa(0.6, 0.35, 0.04, 0.5, 2.25, 8.8, std("#dfe6e8", 0.35, 0, { emissive: "#7f8a8a", emissiveIntensity: 0.5 })); }
  // vaso sanitário (louça)
  { const g = new THREE.Group(); g.position.set(0, 0, 8.25); scene.add(g);
    const perf = [V(0.0, 0, 0), V(0.13, 0, 0), V(0.12, 0.12, 0), V(0.16, 0.3, 0), V(0.2, 0.4, 0), V(0.205, 0.42, 0), V(0.17, 0.42, 0), V(0.14, 0.33, 0), V(0.05, 0.2, 0)].map((p) => new THREE.Vector2(p.x, p.y));
    const b = new THREE.Mesh(new THREE.LatheGeometry(perf, 40), M.porcelana); b.scale.z = 1.25; g.add(b);
    const ass = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.025, 12, 40), M.porcelana); ass.rotation.x = Math.PI / 2; ass.scale.set(1, 1.25, 0.6); ass.position.set(0, 0.44, 0); g.add(ass);
    const cx = new THREE.Mesh(new RoundedBoxGeometry(0.44, 0.38, 0.17, 4, 0.03), M.porcelana); cx.position.set(0, 0.62, 0.38); g.add(cx); sombras(g); }
  // porta do banheiro (dobradiça em x=-0.4)
  const portaB = new THREE.Group(); portaB.position.set(-0.4, 0, 6.05); scene.add(portaB);
  caixa(0.8, 2.1, 0.04, 0.4, 1.05, 0, M.madeira, portaB); { const mac = new THREE.Mesh(new THREE.SphereGeometry(0.03, 12, 10), M.aluminio); mac.position.set(0.72, 1.0, -0.05); portaB.add(mac); }
  // quadro no corredor
  { const q = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.38), std("#ffffff", 0.5, 0, { map: canvasTex(400, 300, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#9cc3dc"); gr.addColorStop(0.55, "#e9e1c8"); gr.addColorStop(0.56, "#5a7a4a"); gr.addColorStop(1, "#3a5a30"); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = "#7a5a3a"; g.fillRect(250, 120, 60, 50); g.fillStyle = "#8a2a1a"; g.beginPath(); g.moveTo(240, 122); g.lineTo(280, 95); g.lineTo(320, 122); g.fill(); }) }));
    q.rotation.y = Math.PI / 2; q.position.set(-0.66, 1.6, 3.2); scene.add(q); caixa(0.03, 0.44, 0.56, -0.67, 1.6, 3.2, M.madeira); }
  // teto e telhado (são arrancados em 41,6 s)
  const teto = new THREE.Group(); scene.add(teto);
  caixa(12.2, 0.15, 9.2, 0, 3.0, 4.5, dentroCor, teto);
  { const tg = new THREE.Group(); teto.add(tg); tg.userData.parede = casaCor; const t2 = telhado(9.2, 12.2, 2.0, tg, 0, 3.07, 4.5); t2.rotation.y = Math.PI / 2; t2.children.forEach((m) => { if (m.userData.oit) m.material = casaCor; }); }
  const lampadaB = new THREE.PointLight("#ffe7c4", 0, 7, 1.6); lampadaB.position.set(0, 2.6, 7.4); scene.add(lampadaB);
  const lampVis = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 12), new THREE.MeshStandardMaterial({ color: "#fff6e0", emissive: "#fff0d0", emissiveIntensity: 3 })); lampVis.position.set(0, 2.85, 7.4); teto.add(lampVis);
  const luzCorr = new THREE.PointLight("#ffe7c4", 0, 6, 1.6); luzCorr.position.set(0, 2.6, 3); scene.add(luzCorr);

  // ---------- varal da vizinha ----------
  for (const x of [6.5, 10.5]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 2.1, 10), M.ferro); p.position.set(x, 1.05, -5.5); p.castShadow = true; scene.add(p); }
  { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 4.0, 6), std("#cfcfcf", 0.4, 0.6)); f.rotation.z = Math.PI / 2; f.position.set(8.5, 2.0, -5.5); scene.add(f); }
  const texCalcinha = (cor, estilo) => canvasTex(256, 220, (g, w, h) => {
    g.fillStyle = cor; g.beginPath(); g.moveTo(6, 8); g.lineTo(w - 6, 8); g.bezierCurveTo(w - 10, 90, w - 70, 150, w / 2 + 26, h - 6); g.lineTo(w / 2 - 26, h - 6); g.bezierCurveTo(70, 150, 10, 90, 6, 8); g.fill();
    const Rr = rng(cor.length * 7); g.globalAlpha = 0.18; for (let i = 0; i < 4000; i++) { g.fillStyle = Rr() < 0.5 ? "#000" : "#fff"; g.fillRect(Rr() * w, Rr() * h, 1, 1); } g.globalAlpha = 1;
    g.globalCompositeOperation = "source-atop"; g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(0, 8, w, 10);
    if (estilo === 1) { g.fillStyle = "rgba(255,255,255,0.55)"; for (let i = 0; i < 40; i++) { g.beginPath(); g.arc(Rr() * w, Rr() * h, 5, 0, 7); g.fill(); } }
    if (estilo === 2) { g.strokeStyle = "rgba(255,255,255,0.35)"; g.lineWidth = 2; for (let x = -h; x < w; x += 14) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + h, h); g.stroke(); } }
    g.globalCompositeOperation = "source-over"; });
  const calcinhas = [["#e9dfd2", 0], ["#d88aa0", 1], ["#f1f0ea", 0], ["#c9a68e", 2], ["#7d9cc4", 1], ["#e7c0c8", 0]].map(([c, e], i) => {
    const geo = new THREE.PlaneGeometry(0.62, 0.53, 8, 8); const base = geo.attributes.position.array.slice();
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: texCalcinha(c, e), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.9 })); m.castShadow = true; scene.add(m);
    return { m, base, x0: 6.8 + i * 0.62, f: i * 1.37 }; });
  const prendedores = calcinhas.map((c) => { const p = caixa(0.02, 0.07, 0.015, c.x0, 1.98, -5.49, std("#3a8ad0", 0.4)); return p; });

  // ---------- casa da vizinha (à direita), janela virada para ele ----------
  { const rosa = reboco("#e8c4bc");
    caixa(8, 3.2, 10, 16.6, 1.6, -1, rosa); { const tg = new THREE.Group(); scene.add(tg); tg.userData.parede = rosa; const tl = telhado(10, 9, 1.8, tg, 16.6, 3.2, -1); tl.rotation.y = Math.PI / 2; tl.children.forEach((m) => { if (m.userData.oit) m.material = rosa; }); }
    caixa(0.14, 1.05, 10, 11.5, 0.52, -1, rosa); caixa(0.14, 0.75, 10, 11.5, 2.83, -1, rosa); caixa(0.14, 1.4, 3.35, 11.5, 1.75, 2.33, rosa); caixa(0.14, 1.4, 4.95, 11.5, 1.75, -4.98, rosa);
    caixa(1.1, 3.2, 0.12, 12.05, 1.6, 4.0, rosa); caixa(1.1, 3.2, 0.12, 12.05, 1.6, -6.0, rosa); caixa(0.05, 3.2, 10, 12.55, 1.6, -1, reboco("#d8cfc0"));
    caixa(1.1, 0.12, 10, 12.05, 0.32, -1, M.piso);
    caixa(0.22, 0.06, 2.1, 11.44, 1.05, -1.6, M.pintBranca); caixa(0.16, 0.08, 2.0, 11.46, 2.45, -1.6, M.aluminio);
    for (const z of [-0.6, -2.6]) caixa(0.14, 1.4, 0.06, 11.46, 1.75, z, M.aluminio);
    { const vid = caixa(0.03, 1.36, 0.95, 11.52, 1.75, -2.1, M.vidro); vid.material = M.vidro.clone(); vid.material.transparent = true; vid.material.opacity = 0.35; }
    const cort = new THREE.MeshPhysicalMaterial({ color: "#efe2b0", roughness: 0.9, sheen: 0.6, side: THREE.DoubleSide });
    for (const z of [-0.78, -2.42]) { const g = new THREE.PlaneGeometry(0.45, 1.3, 10, 1); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 40) * 0.025); const c = new THREE.Mesh(g, cort); c.rotation.y = Math.PI / 2; c.position.set(11.62, 1.78, z); scene.add(c); }
    const luzN = new THREE.PointLight("#ffd9a8", 1.6, 6, 1.6); luzN.position.set(13.8, 2.6, -1.6); scene.add(luzN);
    { const est = new THREE.Group(); est.position.set(12.4, 0.38, -0.2); scene.add(est); caixa(0.25, 1.4, 0.9, 0, 0.7, 0, M.madeira, est); } }

  // ---------- personagens: malhas orgânicas geradas por SDF (gerar/*.py) ----------
  const G = {}; for (const n of ["mao_aberta", "mao_punho", "mao_caneca", "mao_celular", "mao_reza", "vaca_corpo", "vaca_perna_f", "vaca_perna_t", "vaca_rabo", "neide_cabeca", "neide_pe", "neide_sentada", "neide_braco", "neide_antebraco"]) G[n] = await carregaMalha(n);
  const espelhaX = (g) => { const c = g.clone(); const p = c.attributes.position, n = c.attributes.normal; for (let i = 0; i < p.count; i++) { p.setX(i, -p.getX(i)); n.setX(i, -n.getX(i)); } const ix = c.index.array.slice(); for (let i = 0; i < ix.length; i += 3) { const a = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = a; } c.setIndex(new THREE.BufferAttribute(ix, 1)); return c; };
  const peleMat = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.5, sheen: 0.35, sheenRoughness: 0.45, sheenColor: new THREE.Color("#ff9e86"), clearcoat: 0.08, clearcoatRoughness: 0.5 });
  const pelagem = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.82, sheen: 0.25, sheenRoughness: 0.8, sheenColor: new THREE.Color("#7a7a7a") });
  const tecido = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.92, sheen: 0.8, sheenRoughness: 0.6, sheenColor: new THREE.Color("#ffd0dc") });
  const malhaM = (n, mat, pai) => { const m = new THREE.Mesh(G[n], mat); m.castShadow = true; m.receiveShadow = true; if (pai) pai.add(m); return m; };
  const olho = (r, iris = "#3a2a1a") => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), new THREE.MeshPhysicalMaterial({ color: "#efece6", roughness: 0.1, clearcoat: 1 })); g.add(b);
    const ir = new THREE.Mesh(new THREE.SphereGeometry(r * 0.52, 16, 10), new THREE.MeshPhysicalMaterial({ color: iris, roughness: 0.15, clearcoat: 1 })); ir.position.z = r * 0.62; ir.scale.z = 0.5; g.add(ir); return g; };

  // Dona Neide
  const neide = new THREE.Group(); scene.add(neide); const nq = {};
  { nq.pe = malhaM("neide_pe", tecido, neide); nq.sent = malhaM("neide_sentada", tecido, neide);
    nq.cab = new THREE.Group(); neide.add(nq.cab); malhaM("neide_cabeca", peleMat, nq.cab);
    for (const s of [-1, 1]) { const o = olho(0.0115, "#4a3a2a"); o.position.set(0.031 * s, 0.163, 0.08); nq.cab.add(o);
      const aro = new THREE.Mesh(new THREE.TorusGeometry(0.021, 0.0022, 8, 28), std("#b08d4a", 0.3, 1)); aro.position.set(0.033 * s, 0.163, 0.104); aro.scale.y = 0.85; nq.cab.add(aro);
      const len = new THREE.Mesh(new THREE.CircleGeometry(0.02, 24), new THREE.MeshPhysicalMaterial({ color: "#ffffff", roughness: 0.02, transmission: 0.95, transparent: true, opacity: 0.25 })); len.position.copy(aro.position); len.scale.y = 0.85; nq.cab.add(len);
      const haste = caixa(0.002, 0.002, 0.1, 0.055 * s, 0.165, 0.055, std("#b08d4a", 0.3, 1), nq.cab); haste.rotation.y = 0.15 * s; }
    caixa(0.022, 0.002, 0.002, 0, 0.166, 0.104, std("#b08d4a", 0.3, 1), nq.cab);
    const cores = ["#e07fa0", "#7fb4e0", "#e0d07f"]; for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 1.7 - 0.85; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.019, 0.019, 0.055, 14), std(cores[i % 3], 0.45));
      b.position.set(Math.sin(a) * 0.075, 0.255 + 0.025 * Math.cos(a), -Math.cos(a) * 0.08 - 0.01); b.rotation.set(0, -a, Math.PI / 2); nq.cab.add(b); }
    nq.bracos = []; for (const s of [-1, 1]) { const omb = new THREE.Group(); neide.add(omb); malhaM("neide_braco", tecido, omb); const cot = new THREE.Group(); cot.position.y = -0.27; omb.add(cot); const ab = malhaM("neide_antebraco", tecido, cot); if (s < 0) ab.geometry = espelhaX(G.neide_antebraco); nq.bracos.push({ omb, cot, s }); }
    nq.agulhas = new THREE.Group(); nq.bracos[1].cot.add(nq.agulhas); nq.agulhas.position.set(0, -0.33, 0.04);
    for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.32, 8), std("#c9c9c9", 0.2, 1)); a.rotation.z = s * 0.6 + Math.PI / 2; nq.agulhas.add(a); }
    const nov = new THREE.Mesh(new THREE.SphereGeometry(0.05, 18, 14), new THREE.MeshPhysicalMaterial({ color: "#b8303a", roughness: 1, sheen: 1, sheenColor: new THREE.Color("#ff8080") })); nov.position.set(0, -0.06, 0.05); nq.agulhas.add(nov); }
  function poseNeide(sentada) { nq.pe.visible = !sentada; nq.sent.visible = sentada; const dy = sentada ? -0.78 : 0; nq.cab.position.set(0, 1.27 + dy, 0); nq.bracos.forEach((b) => b.omb.position.set(0.19 * b.s, 1.25 + dy, 0)); }
  // cadeira de balanço
  const cadeira = new THREE.Group(); scene.add(cadeira);
  { const m = M.madeira; caixa(0.56, 0.05, 0.52, 0, 0.45, 0, m, cadeira);
    for (let i = 0; i < 5; i++) caixa(0.07, 0.62, 0.025, -0.2 + i * 0.1, 0.8, -0.27, m, cadeira); caixa(0.6, 0.07, 0.04, 0, 1.12, -0.27, m, cadeira);
    for (const s of [-1, 1]) { const arco = new THREE.Mesh(new THREE.TorusGeometry(0.7, 0.02, 8, 30, 1.3), m); arco.rotation.set(0, Math.PI / 2, -Math.PI / 2 - 0.65); arco.position.set(s * 0.26, 0.72, 0.0); cadeira.add(arco);
      for (const z of [0.2, -0.22]) caixa(0.035, 0.42, 0.035, s * 0.26, 0.24, z, m, cadeira); caixa(0.05, 0.04, 0.5, s * 0.3, 0.68, 0.0, m, cadeira); caixa(0.035, 0.22, 0.035, s * 0.3, 0.57, 0.2, m, cadeira); }
    sombras(cadeira); }

  // a vaca (escala 1 = vaca adulta; no fim cai um bezerro)
  const vaca = new THREE.Group(); scene.add(vaca); const vq = {};
  { malhaM("vaca_corpo", pelagem, vaca);
    vq.pernas = []; for (const [x, z, n] of [[0.55, 0.2, "vaca_perna_f"], [0.55, -0.2, "vaca_perna_f"], [-0.62, 0.2, "vaca_perna_t"], [-0.62, -0.2, "vaca_perna_t"]]) { const g = new THREE.Group(); g.position.set(x, 1.05, z); vaca.add(g); malhaM(n, pelagem, g); vq.pernas.push(g); }
    vq.rabo = new THREE.Group(); vq.rabo.position.set(-1.0, 1.5, 0); vaca.add(vq.rabo); malhaM("vaca_rabo", pelagem, vq.rabo);
    for (const s of [-1, 1]) { const o = olho(0.026, "#140c08"); o.position.set(1.36, 1.5, 0.15 * s); o.rotation.y = s * 1.1 + Math.PI / 2 - Math.PI / 2; o.lookAt(V(1.36 + 0.5, 1.5, 0.15 * s + 0.6 * s)); vaca.add(o); }
    vq.cab = vaca; }
  // destroços: tábuas, telhas, chapas, galhos, folhas
  const destrocos = [];
  { const Rd = rng(31); const chapa = std("#9aa0a4", 0.45, 0.8); const tipos = [() => caixa(1.6, 0.04, 0.18, 0, 0, 0, M.madeira), () => caixa(0.42, 0.03, 0.26, 0, 0, 0, M.telha), () => caixa(1.2, 0.01, 0.8, 0, 0, 0, chapa),
      () => { const g = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.05, 1.4, 6), M.casca); scene.add(g); return g; }, () => { const g = new THREE.Mesh(folhaGeo, folhaMat); g.scale.setScalar(0.5); scene.add(g); return g; }];
    for (let i = 0; i < 90; i++) { const m = tipos[i % 5](); destrocos.push({ m, a: Rd() * 6.28, r: 6 + Rd() * 30, h: 2 + Rd() * 40, w: 0.5 + Rd() * 0.9, sp: V(Rd() * 4, Rd() * 4, Rd() * 4), perto: i < 30 }); } }
  const lixeira = new THREE.Group(); scene.add(lixeira);
  { const l = new THREE.Mesh(new RoundedBoxGeometry(0.58, 1.0, 0.7, 3, 0.04), M.plasticoVd); lixeira.add(l); const tp = new THREE.Mesh(new RoundedBoxGeometry(0.62, 0.06, 0.76, 2, 0.02), M.plasticoVd); tp.position.y = 0.52; lixeira.add(tp);
    for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.05, 16), M.ferro); r.rotation.z = Math.PI / 2; r.position.set(0.3 * s, -0.48, -0.3); lixeira.add(r); } sombras(lixeira); }
  const cadPlast = new THREE.Group(); scene.add(cadPlast);
  { const m = M.plasticoBr; const ass = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.04, 0.44, 2, 0.015), m); ass.position.y = 0.45; cadPlast.add(ass);
    const enc = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.4, 0.03, 2, 0.012), m); enc.position.set(0, 0.68, -0.24); enc.rotation.x = -0.15; cadPlast.add(enc);
    for (const [x, z] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.024, 0.46, 8), m); p.position.set(x * 1.1, 0.22, z * 1.1); p.rotation.set(z * 0.3, 0, -x * 0.3); cadPlast.add(p); } sombras(cadPlast); }

  // chuva (traços finos em volta da câmera) e poeira no ar
  const NC = 5200, chuvaGeo = new THREE.BufferGeometry(), chuvaPos = new Float32Array(NC * 6), chuvaBase = new Float32Array(NC * 3);
  { const Rc = rng(99); for (let i = 0; i < NC * 3; i++) chuvaBase[i] = Rc(); }
  chuvaGeo.setAttribute("position", new THREE.BufferAttribute(chuvaPos, 3));
  const chuva = new THREE.LineSegments(chuvaGeo, new THREE.LineBasicMaterial({ color: "#d3d9dc", transparent: true, opacity: 0.32, depthWrite: false })); chuva.frustumCulled = false; scene.add(chuva);
  const NP = 900, pGeo = new THREE.BufferGeometry(), pBase = new Float32Array(NP * 3), pPos = new Float32Array(NP * 3);
  for (let i = 0; i < NP * 3; i++) pBase[i] = R();
  pGeo.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
  const particulas = new THREE.Points(pGeo, new THREE.PointsMaterial({ map: texBrilho, color: "#8a7f68", size: 0.03, transparent: true, opacity: 0.6, depthWrite: false })); particulas.frustumCulled = false; scene.add(particulas);

  // ---------- mãos do POV (malhas realistas), mangas de moletom, caneca e celular ----------
  const POSES = ["aberta", "punho", "caneca", "celular", "reza"];
  const mangaMat = new THREE.MeshPhysicalMaterial({ color: "#5d6470", roughness: 0.95, sheen: 0.7, sheenRoughness: 0.6, sheenColor: new THREE.Color("#a0a8b8") });
  function mangaGeo() { const g = new THREE.CylinderGeometry(0.052, 0.062, 1, 28, 24, true); g.translate(0, 0.5, 0); const p = g.attributes.position; const Rm = rng(5);
    for (let i = 0; i < p.count; i++) { const y = p.getY(i), a = Math.atan2(p.getZ(i), p.getX(i)); const dob = 1 + 0.07 * Math.sin(y * 26 + Math.sin(a * 3) * 2) * Math.max(0, 1 - y * 1.4) + 0.03 * Math.sin(a * 5 + y * 9); p.setX(i, p.getX(i) * dob); p.setZ(i, p.getZ(i) * dob); }
    g.computeVertexNormals(); return g; }
  function bracoPOV(esq) {
    const g = new THREE.Group(); camera.add(g);
    const manga = new THREE.Mesh(mangaGeo(), mangaMat); g.add(manga);
    const punhoM = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.012, 10, 28), mangaMat); g.add(punhoM);
    const mao = new THREE.Group(); g.add(mao); const ms = {};
    for (const p of POSES) { const m = new THREE.Mesh(esq ? espelhaX(G["mao_" + p]) : G["mao_" + p], peleMat); m.visible = false; mao.add(m); ms[p] = m; }
    const mtx = new THREE.Matrix4(), xa = V(0, 0, 0), ya = V(0, 0, 0), za = V(0, 0, 0);
    return { g, mao, ms,
      set(ombro, punho, cima, pose = "aberta", gira = 0) {
        g.visible = true; for (const p of POSES) ms[p].visible = p === pose;
        za.copy(ombro).sub(punho).normalize();               // +z local da mão = antebraço (para trás)
        ya.copy(cima).addScaledVector(za, -cima.dot(za)).normalize().applyAxisAngle(za, gira);
        xa.crossVectors(ya, za).normalize();
        mtx.makeBasis(xa, ya, za); mao.quaternion.setFromRotationMatrix(mtx); mao.position.copy(punho);
        const fim = punho.clone().addScaledVector(za, 0.09), L = ombro.distanceTo(fim);
        manga.position.copy(fim); manga.quaternion.setFromUnitVectors(V(0, 1, 0), za); manga.scale.set(1, L, 1);
        punhoM.position.copy(fim).addScaledVector(za, 0.01); punhoM.quaternion.setFromUnitVectors(V(0, 0, 1), za);
      } };
  }
  const bE = bracoPOV(true), bD = bracoPOV(false);
  // caneca de cerâmica com estampa
  const caneca = new THREE.Group(); camera.add(caneca);
  { const perf = [[0, 0], [0.039, 0], [0.041, 0.004], [0.042, 0.1], [0.038, 0.1], [0.037, 0.008], [0, 0.008]].map(([x, y]) => new THREE.Vector2(x, y));
    const esm = new THREE.MeshPhysicalMaterial({ color: "#efece6", roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.08 });
    const corpo = new THREE.Mesh(new THREE.LatheGeometry(perf, 48), esm); corpo.position.y = -0.05; caneca.add(corpo);
    const asa = new THREE.Mesh(new THREE.TorusGeometry(0.026, 0.0075, 12, 30, Math.PI * 1.2), esm); asa.rotation.z = -Math.PI * 0.6; asa.position.set(0.044, 0.0, 0); caneca.add(asa);
    const cafe = new THREE.Mesh(new THREE.CircleGeometry(0.037, 32), new THREE.MeshPhysicalMaterial({ color: "#1e1008", roughness: 0.05, clearcoat: 1 })); cafe.rotation.x = -Math.PI / 2; cafe.position.y = 0.035; caneca.add(cafe);
    const est = new THREE.Mesh(new THREE.CylinderGeometry(0.0425, 0.0425, 0.06, 32, 1, true, -0.65, 1.3), new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.3, map: canvasTex(512, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = "#b8231f"; g.textAlign = "center"; g.font = "800 96px Montserrat"; g.fillText("Nº 1", w / 2, 110); g.font = "800 62px Montserrat"; g.fillText("CORAJOSO", w / 2, 200); }) }));
    est.position.y = 0.002; caneca.add(est); caneca.traverse((m) => { if (m.isMesh) m.castShadow = true; }); }
  const canecaMundo = new THREE.Group(); scene.add(canecaMundo); canecaMundo.add(caneca.clone(true));
  const cacos = []; for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.TetrahedronGeometry(0.02 + (i % 3) * 0.008), M.porcelana); m.scale.y = 0.3; scene.add(m); const r = rng(i + 3); m.userData = { v: V((r() - 0.5) * 2.2, 0.6 + r() * 1.2, (r() - 0.5) * 2.2) }; cacos.push(m); }
  // celular (vidro preto, tela de chamada)
  const celular = new THREE.Group(); camera.add(celular);
  { const c = new THREE.Mesh(new RoundedBoxGeometry(0.073, 0.152, 0.0085, 4, 0.008), std("#1d1e20", 0.25, 0.6)); celular.add(c);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.067, 0.146), new THREE.MeshStandardMaterial({ color: "#000", roughness: 0.08, metalness: 0.2, emissive: "#ffffff", emissiveIntensity: 0.9, emissiveMap: canvasTex(402, 876, (g, w, h) => {
      const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, "#2b3440"); q.addColorStop(1, "#0d1116"); g.fillStyle = q; g.fillRect(0, 0, w, h);
      g.fillStyle = "#cfd6de"; g.textAlign = "center"; g.font = "500 30px sans-serif"; g.fillText("00:47", w / 2, 230);
      g.fillStyle = "#ffffff"; g.font = "600 46px sans-serif"; g.fillText("Defesa Civil", w / 2, 170); g.font = "300 30px sans-serif"; g.fillStyle = "#9aa6b2"; g.fillText("199", w / 2, 280);
      for (let i = 0; i < 6; i++) { g.fillStyle = "rgba(255,255,255,0.14)"; g.beginPath(); g.arc(90 + (i % 3) * 111, 470 + Math.floor(i / 3) * 140, 46, 0, 7); g.fill(); }
      g.fillStyle = "#e5483e"; g.beginPath(); g.arc(w / 2, h - 130, 52, 0, 7); g.fill(); g.fillStyle = "#fff"; g.fillRect(w / 2 - 24, h - 136, 48, 12); }) }));
    tela.position.z = 0.0044; celular.add(tela); }
