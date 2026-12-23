// Pós "PS2 realista" (referência: vídeos de ciência com humanos estilo San Andreas/Sims 2): bloom leve, cor quente,
// aberração cromática fraca nas bordas, nitidez de "upscale", vinheta, granulado, poucas cores (leve banding).
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";

const Final = {
  uniforms: { tDiffuse: { value: null }, res: { value: new THREE.Vector2(540, 960) }, ca: { value: 2.2 }, sharp: { value: 0.45 }, vin: { value: 0.5 },
    sat: { value: 1.12 }, quente: { value: 0.035 }, barril: { value: 0.04 }, grao: { value: 0.035 }, contraste: { value: 1.14 }, niveis: { value: 48 }, tempo: { value: 0 }, flash: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform vec2 res; uniform float ca, sharp, vin, sat, quente, barril, grao, niveis, tempo, flash, contraste; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + tempo * 13.1) * 43758.5453); }
    void main(){
      vec2 c0 = vUv - 0.5; float d0 = dot(c0, c0);
      vec2 uv = 0.5 + c0 * (1.0 - barril + barril * d0 * 2.0);
      vec2 c = uv - 0.5; float d = length(c);
      vec2 off = c * ca * (0.3 + d * 1.8) / res * 2.0;
      vec3 col = vec3(texture2D(tDiffuse, uv + off).r, texture2D(tDiffuse, uv).g, texture2D(tDiffuse, uv - off).b);
      vec2 px = 1.0 / res;
      vec3 blur = (texture2D(tDiffuse, uv + vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv - vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv + vec2(0.,px.y)).rgb + texture2D(tDiffuse, uv - vec2(0.,px.y)).rgb) * 0.25;
      col += (col - blur) * sharp * 2.0;
      float l = dot(col, vec3(0.299,0.587,0.114)); col = mix(vec3(l), col, sat);
      col += vec3(quente, quente * 0.45, -quente * 0.7);
      col = (col - 0.45) * contraste + 0.45;
      col += (h(gl_FragCoord.xy) - 0.5) * grao;
      col = floor(col * niveis + 0.5) / niveis;
      col *= 1.0 - vin * smoothstep(0.3, 0.9, d * 1.3);
      col = mix(col, vec3(1.0), flash);
      gl_FragColor = vec4(clamp(col, 0., 1.), 1.0);
    }`,
};

export function criaPos(r, W, H, o = {}) {
  const comp = new EffectComposer(r); comp.setPixelRatio(1); comp.setSize(W, H);
  const rp = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera());
  const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), o.bloom ?? 0.32, o.raio ?? 0.55, o.limiar ?? 0.78);
  const fin = new ShaderPass(Final); fin.uniforms.res.value.set(W, H);
  comp.addPass(rp); comp.addPass(bloom); comp.addPass(new OutputPass()); comp.addPass(fin);
  return { comp, rp, bloom, fin, render(cena, cam, t = 0) { fin.uniforms.tempo.value = t; rp.scene = cena; rp.camera = cam; comp.render(); } };
}
