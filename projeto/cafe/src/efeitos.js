// Efeitos de imagem medidos nas referências:
// - Atmosfera: névoa pela distância real (profundidade), mais clara e quente na direção do sol (espalhamento),
//   fria do lado oposto. É o que dá a "perspectiva aérea" dos fundos.
// - Cor: sombras escuras e frias (cinza-violeta), luzes quentes quase brancas, curva em S e saturação
//   que não estoura (as referências: luma mediana 0,50–0,55, sombras ~(40,40,45), saturação p90 0,63–0,78).
import * as THREE from "three";
import { Effect, EffectAttribute, BlendFunction } from "postprocessing";

const fragAtm = /* glsl */ `
uniform vec3 uSol; uniform vec3 uCorSol; uniform vec3 uCorNevoa; uniform float uDens; uniform float uMax; uniform float uTanH; uniform mat3 uRot; uniform float uAlturaRef;
void mainImage(const in vec4 inputColor, const in vec2 uv, const in float depth, out vec4 outputColor) {
  vec3 d = normalize(vec3((uv.x * 2.0 - 1.0) * uTanH * aspect, (uv.y * 2.0 - 1.0) * uTanH, -1.0));
  vec3 wd = normalize(uRot * d);
  float vz = getViewZ(depth);
  float dist = depth >= 0.99999 ? 4000.0 : vz / d.z;
  float s = max(dot(wd, uSol), 0.0);
  vec3 neb = mix(uCorNevoa, uCorSol, pow(s, 5.0) * 0.85 + pow(s, 40.0) * 0.6);
  // mais densa perto do chão (o olhar descendo atravessa mais ar)
  float alt = exp(-max(wd.y, 0.0) * uAlturaRef);
  float a = (1.0 - exp(-dist * uDens)) * uMax * mix(0.55, 1.0, alt);
  if (depth >= 0.99999) a *= 0.18 * alt;
  outputColor = vec4(mix(inputColor.rgb, neb, a), inputColor.a);
}`;

export class Atmosfera extends Effect {
  constructor(camera) {
    super("Atmosfera", fragAtm, {
      attributes: EffectAttribute.DEPTH,
      uniforms: new Map([
        ["uSol", new THREE.Uniform(new THREE.Vector3(0, 1, 0))], ["uCorSol", new THREE.Uniform(new THREE.Color(1, 0.95, 0.85))],
        ["uCorNevoa", new THREE.Uniform(new THREE.Color(0.7, 0.8, 0.9))], ["uDens", new THREE.Uniform(0.004)], ["uMax", new THREE.Uniform(0.85)],
        ["uTanH", new THREE.Uniform(0.36)], ["uRot", new THREE.Uniform(new THREE.Matrix3())], ["uAlturaRef", new THREE.Uniform(6.0)],
      ]),
    });
    this.cam = camera;
  }
  update(renderer, input, dt) {
    this.uniforms.get("uTanH").value = Math.tan(THREE.MathUtils.degToRad(this.cam.fov / 2));
    this.uniforms.get("uRot").value.setFromMatrix4(this.cam.matrixWorld);
  }
  set(sol, corSol, corNevoa, dens, max) {
    this.uniforms.get("uSol").value.copy(sol).normalize();
    this.uniforms.get("uCorSol").value.set(corSol); this.uniforms.get("uCorNevoa").value.set(corNevoa);
    this.uniforms.get("uDens").value = dens; this.uniforms.get("uMax").value = max;
  }
}

const fragGrade = /* glsl */ `
uniform vec3 uSombra; uniform vec3 uLuz; uniform float uSat; uniform float uContraste; uniform float uExpo; uniform float uPreto;
float lum(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
  vec3 c = max(inputColor.rgb * uExpo, 0.0);
  vec3 g = pow(c, vec3(1.0 / 2.2));             // trabalha em "aparência" (gama)
  float l = lum(g);
  // curva em S suave em volta de 0,5
  g = mix(g, smoothstep(0.0, 1.0, g), uContraste);
  // sombras frias, luzes quentes (split toning)
  float ws = 1.0 - smoothstep(0.0, 0.5, l), wl = smoothstep(0.55, 1.0, l);
  g = mix(g, g * uSombra, ws);
  g = mix(g, g * uLuz, wl);
  // saturação com compressão: realça os médios, não estoura os já saturados
  float l2 = lum(g);
  vec3 dlt = g - l2;
  float sat0 = length(dlt) / max(l2, 0.05);
  float k = uSat / (1.0 + sat0 * 1.8);
  g = l2 + dlt * (1.0 + k);
  g = uPreto + g * (1.0 - uPreto);
  outputColor = vec4(pow(clamp(g, 0.0, 1.0), vec3(2.2)), inputColor.a);
}`;

export class Grade extends Effect {
  constructor() {
    super("Grade", fragGrade, {
      uniforms: new Map([
        ["uSombra", new THREE.Uniform(new THREE.Vector3(0.9, 0.93, 1.1))], ["uLuz", new THREE.Uniform(new THREE.Vector3(1.04, 1.0, 0.95))],
        ["uSat", new THREE.Uniform(0.35)], ["uContraste", new THREE.Uniform(0.35)], ["uExpo", new THREE.Uniform(1.0)], ["uPreto", new THREE.Uniform(0.02)],
      ]),
    });
  }
  set(o) { for (const [k, v] of Object.entries(o)) { const u = this.uniforms.get(k); if (u.value && u.value.set) Array.isArray(v) ? u.value.set(...v) : u.value.copy(v); else u.value = v; } }
}
