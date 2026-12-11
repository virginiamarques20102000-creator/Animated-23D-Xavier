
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
