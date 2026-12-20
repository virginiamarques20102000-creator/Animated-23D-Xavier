// Pós DREAMCORE (cópia do ps1b/pos.js + lente olho-de-peixe leve, ondulação de sonho). Original: brilho (bloom) suave, aberração cromática nas bordas,
// nitidez exagerada (halo de "TV/upscale"), leve calor nas cores, vinheta.
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";

const Final = {
  uniforms: { tDiffuse: { value: null }, res: { value: new THREE.Vector2(1080, 1920) }, ca: { value: 5.0 }, sharp: { value: 0.6 }, vin: { value: 0.45 }, sat: { value: 1.35 }, quente: { value: 0.0 }, barril: { value: 0.14 }, onda: { value: 0.0 }, tempo: { value: 0 }, whip: { value: 0 }, flash: { value: 0 }, psico: { value: 0 }, vhs: { value: 0.6 }, niveis: { value: 22 }, tom: { value: 0 }, desbota: { value: 0 }, glitch: { value: 0 }, sombraCor: { value: new THREE.Vector3(0.22, 0.26, 0.1) }, luzCor: { value: new THREE.Vector3(1.0, 0.86, 0.6) } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform vec2 res; uniform float ca, sharp, vin, sat, quente, barril, onda, tempo, whip, flash, psico, vhs, niveis, tom, desbota, glitch; uniform vec3 sombraCor, luzCor; varying vec2 vUv;
    vec3 gira(vec3 c, float a){ const vec3 k = vec3(0.57735); float co = cos(a); return c * co + cross(k, c) * sin(a) + k * dot(k, c) * (1.0 - co); }
    void main(){
      vec2 c0 = vUv - 0.5; float d0 = dot(c0, c0);
      vec2 uv = 0.5 + c0 * (1.0 - barril + barril * d0 * 2.0);
      uv.x += vhs * 0.0016 * sin(uv.y * 90.0 + tempo * 7.0) + vhs * 0.003 * step(0.985, fract(uv.y * 3.0 - tempo * 0.35));
      if (glitch > 0.0) { float b = floor(uv.y * 22.0 + floor(tempo * 30.0) * 7.0); float h = fract(sin(b * 12.9898) * 43758.5453); uv.x += (h - 0.5) * 0.12 * glitch * step(0.45, fract(h * 7.3)); }
      uv += onda * vec2(sin(uv.y * 18.0 + tempo * 3.0), cos(uv.x * 14.0 + tempo * 2.3)) * 0.01;
      vec2 vUv = uv;
      vec2 c = vUv - 0.5; float d = length(c);
      vec2 off = c * (ca + glitch * 30.0) * (0.4 + d * 1.6) / res * 2.0;
      vec3 col;
      col.r = texture2D(tDiffuse, vUv + off).r;
      col.g = texture2D(tDiffuse, vUv).g;
      col.b = texture2D(tDiffuse, vUv - off).b;
      vec2 px = 1.0 / res * 1.5;
      vec3 blur = (texture2D(tDiffuse, vUv + vec2(px.x,0.)).rgb + texture2D(tDiffuse, vUv - vec2(px.x,0.)).rgb + texture2D(tDiffuse, vUv + vec2(0.,px.y)).rgb + texture2D(tDiffuse, vUv - vec2(0.,px.y)).rgb) * 0.25;
      col += (col - blur) * sharp * 2.0;
      if (whip > 0.0) { vec3 acc = vec3(0.); for (int i = -6; i <= 6; i++) acc += texture2D(tDiffuse, vUv + vec2(float(i) * whip * 0.012, 0.)).rgb; col = mix(col, acc / 13.0, min(1.0, whip * 1.5)); }
      float l = dot(col, vec3(0.299,0.587,0.114)); col = mix(vec3(l), col, sat);
      col += vec3(quente, quente*0.4, -quente*0.6);
      // DIVISÃO DE TONS (filme de Natal 35 mm anos 90): sombras verde-petróleo, luzes douradas, pretos lavados
      float lt = dot(col, vec3(0.299,0.587,0.114));
      col = mix(col, col * mix(sombraCor * 1.6 + 0.35, luzCor * 1.25, smoothstep(0.08, 0.75, lt)), tom);
      col = col * (1.0 - desbota * 0.22) + desbota * vec3(0.10, 0.075, 0.05);
      if (psico > 0.0) col = gira(col, psico * sin(tempo * 1.3 + vUv.y * 5.0 + vUv.x * 2.0) * 0.9);
      col = floor(col * niveis + 0.5) / niveis;
      col *= 1.0 - vhs * 0.14 * step(0.5, fract(gl_FragCoord.y * 0.5));
      col *= 1.0 - vin * smoothstep(0.35, 0.85, d * 1.25);
      col = mix(col, vec3(1.0), flash);
      gl_FragColor = vec4(clamp(col,0.,1.), 1.0);
    }`,
};

export function criaPos(r, W, H, o = {}) {
  const comp = new EffectComposer(r);
  comp.setPixelRatio(1); comp.setSize(W, H);
  const rp = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera());
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), o.bloom ?? 0.55, o.raio ?? 0.65, o.limiar ?? 0.72);
  const out = new OutputPass();
  const fin = new ShaderPass(Final); fin.uniforms.res.value.set(W, H);
  comp.addPass(rp); comp.addPass(bloom); comp.addPass(out); comp.addPass(fin);
  return { comp, rp, bloom, fin, render(cena, cam) { rp.scene = cena; rp.camera = cam; comp.render(); } };
}
