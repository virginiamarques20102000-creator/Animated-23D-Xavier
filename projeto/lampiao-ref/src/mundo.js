// O mundo 3D do sertão: chão com relevo e serras ao longe, estrada de terra, capim seco instanciado,
// moitas da caatinga, umbuzeiro com milhares de folhas, mandacarus, pedras, cerca de arame, fogueira.
// Materiais físicos (PBR), sombras suaves do sol, céu com nuvens e neblina de distância. Sem contorno.
import * as THREE from "three";
import { hash, fbm, vnoise, clamp, lerp, smooth } from "./util.js";
import * as TX from "./texturas.js";

export const ESTRADA_X = 0;
export const POSTE_CARTAZ = new THREE.Vector3(-4.0, 0, 1.4);
export const ARVORE = new THREE.Vector3(-7.6, 0, -0.6);

export function altura(x, z) {
  const r = Math.hypot(x, z + 60);
  const longe = smooth((r - 140) / 260);
  const serra = Math.pow(fbm(x * 0.004 + 3, z * 0.004, 5, 17), 2.2) * 210 * longe;
  const perto = (fbm(x * 0.05, z * 0.05, 3, 4) - 0.5) * 0.5 * smooth((Math.abs(x - ESTRADA_X) - 4) / 8);
  return serra + perto;
}

const shaderVento = (mat, uni, forca, comCentro) => {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uT = uni;
    sh.vertexShader = "uniform float uT;\n" + (comCentro ? "attribute vec3 aCentro;\n" : "") + sh.vertexShader;
    sh.vertexShader = sh.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
      vec3 ip0 = (instanceMatrix * vec4(0.,0.,0.,1.)).xyz;
      float alt0 = max(position.y, 0.0);
      float fase = ip0.x * 0.37 + ip0.z * 0.21;
      transformed.x += sin(uT * 2.1 + fase) * ${forca.toFixed(3)} * alt0 + sin(uT * 5.3 + fase * 3.) * ${(forca * 0.3).toFixed(3)} * alt0;
      transformed.z += cos(uT * 1.7 + fase) * ${(forca * 0.6).toFixed(3)} * alt0;`);
    if (comCentro) {
      sh.vertexShader = sh.vertexShader.replace("#include <defaultnormal_vertex>", `#include <defaultnormal_vertex>
        vec3 ipN = (instanceMatrix * vec4(0.,0.,0.,1.)).xyz;
        vec3 esf = normalize(ipN - aCentro + vec3(0.,0.25,0.));
        vec3 nq = normalize(mat3(instanceMatrix) * objectNormal);
        transformedNormal = normalize(normalMatrix * normalize(mix(nq, esf, 0.85)));`);
      sh.fragmentShader = sh.fragmentShader.replace("#include <normal_fragment_begin>", `
        float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
        vec3 normal = normalize( vNormal );
        vec3 nonPerturbedNormal = normal;`);
    }
  };
};

export class Mundo {
  constructor(scene, R) {
    this.R = R;
    this.scene = scene;
    this.uT = { value: 0 };
    this.grupo = new THREE.Group(); scene.add(this.grupo);
    this.chao(); this.estrada(); this.capim(); this.vegetacao(); this.cactos(); this.pedras(); this.cerca(); this.fogueira(); this.reais();
  }

  chao() {
    const S = 1600, N = 320;
    const geo = new THREE.PlaneGeometry(S, S, N, N); geo.rotateX(-Math.PI / 2);
    // detalhe extra perto da ação: um segundo chão fino só na área próxima
    const pos = geo.attributes.position, cor = new Float32Array(pos.count * 3), secA = new Float32Array(pos.count);
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i) - 60;
      pos.setZ(i, z); pos.setY(i, altura(x, z));
      const m = fbm(x * 0.03, z * 0.03, 4, 2), sec = Math.max(smooth((altura(x, z) - 6) / 30), smooth((Math.hypot(x, z + 60) - 150) / 120));
      const c = new THREE.Color().setRGB(lerp(0.92, 1.08, m), lerp(0.9, 1.04, m), lerp(0.88, 1.0, m));
      secA[i] = sec;
      cor[i * 3] = c.r; cor[i * 3 + 1] = c.g; cor[i * 3 + 2] = c.b;
    }
    geo.setAttribute("color", new THREE.BufferAttribute(cor, 3));
    geo.setAttribute("aSec", new THREE.BufferAttribute(secA, 1));
    geo.computeVertexNormals();
    // terra seca FOTOGRAFADA (Poly Haven, CC0): cor, relevo e rugosidade/oclusão
    const rep = (t, n) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(n, n); t.anisotropy = 16; return t; };
    const map = rep(this.R.chao.diff, S / 2.6), normal = rep(this.R.chao.nor, S / 2.6), arm = rep(this.R.chao.arm, S / 2.6);
    const mat = new THREE.MeshStandardMaterial({ map, normalMap: normal, normalScale: new THREE.Vector2(1.2, 1.2), aoMap: arm, roughnessMap: arm, roughness: 1, metalness: 0, vertexColors: true, envMapIntensity: 0.6 }); mat.color.setRGB(1.45, 1.3, 1.12);
    // de longe: manchas de mato cinza-esverdeado da caatinga; nas serras, verde seco
    mat.onBeforeCompile = (sh) => {
      sh.vertexShader = "attribute float aSec; varying float vSec; varying vec3 vWP;\n" + sh.vertexShader.replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\n vSec = aSec; vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;");
      sh.fragmentShader = `varying float vSec; varying vec3 vWP;
        float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
        float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hh(i), hh(i+vec2(1,0)), f.x), mix(hh(i+vec2(0,1)), hh(i+vec2(1,1)), f.x), f.y); }
        float fb(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * vn(p); p *= 2.03; a *= .5; } return s; }
      ` + sh.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
        float dc = distance(vWP, cameraPosition);
        float n1 = fb(vWP.xz * 0.11), n2 = fb(vWP.xz * 0.9 + 7.);
        float mato = smoothstep(0.47, 0.6, n1) * smoothstep(18., 55., dc) * (1. - smoothstep(-0.5, 4.5, 4.6 - abs(vWP.x)) );
        vec3 verde = mix(vec3(0.2, 0.27, 0.12), vec3(0.33, 0.38, 0.18), n2);
        diffuseColor.rgb = mix(diffuseColor.rgb, verde * 1.4, mato * 0.45);
        diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(0.13, 0.17, 0.09), vec3(0.24, 0.25, 0.14), n2), vSec * 0.95);`);
    };
    const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; this.grupo.add(m);
  }

  estrada() {
    const L = 420, geo = new THREE.PlaneGeometry(7.5, L, 8, 420); geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const z = pos.getZ(i) - 80, x = pos.getX(i) + ESTRADA_X;
      pos.setX(i, x); pos.setZ(i, z); pos.setY(i, altura(x, z) + 0.02);
    }
    geo.computeVertexNormals();
    const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, uv.getY(i) * (L / 14));
    const alpha = TX.texEstrada(true);
    const rp = (t, a, b) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(a, b); t.anisotropy = 16; return t; };
    const map = rp(this.R.areia.diff, 3, 14 / 2.5), normal = rp(this.R.areia.nor, 3, 14 / 2.5);
    const mat = new THREE.MeshStandardMaterial({ map, normalMap: normal, alphaMap: alpha, transparent: true, roughness: 1, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, envMapIntensity: 0.6, color: 0xe8d2b4 });
    const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; m.renderOrder = 1; this.grupo.add(m);
  }

  // tufo de capim: 6 lâminas finas curvas, cor escura na base e clara na ponta
  capim() {
    const tufo = new THREE.BufferGeometry(), P = [], C = [], I = [];
    for (let b = 0; b < 9; b++) {
      const a = hash(b * 3.1) * Math.PI * 2, inc = 0.25 + hash(b * 5.7) * 0.55, h = 0.3 + hash(b * 9.3) * 0.32, w = 0.011;
      const dx = Math.cos(a), dz = Math.sin(a), px = -dz, pz = dx;
      const base = P.length / 3, seg = 4;
      for (let s = 0; s <= seg; s++) {
        const u = s / seg, y = h * u, off = Math.sin(inc) * h * u * u * 1.1, ww = w * (1 - u * 0.95);
        const cx = dx * off + dx * 0.03, cz = dz * off + dz * 0.03;
        P.push(cx - px * ww, y * Math.cos(inc * u * 0.6), cz - pz * ww, cx + px * ww, y * Math.cos(inc * u * 0.6), cz + pz * ww);
        const k = 0.42 + 0.58 * u; C.push(k, k, k, k, k, k);
      }
      for (let s = 0; s < seg; s++) { const q = base + s * 2; I.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); }
    }
    tufo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3));
    tufo.setAttribute("color", new THREE.Float32BufferAttribute(C, 3));
    tufo.setIndex(I); tufo.computeVertexNormals();
    // normais para cima: capim iluminado como um tapete (sem lado escuro)
    const nn = tufo.attributes.normal; for (let i = 0; i < nn.count; i++) nn.setXYZ(i, 0, 1, 0);
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.85, envMapIntensity: 0.5 });
    shaderVento(mat, this.uT, 0.05, false);
    const pontos = [];
    const zonas = [[-8, 6, 0, 38, 1.0], [-108, 18, 0, 26, 1.0], [-60, 70, 0, 50, 0.28]];
    for (const [zc, rz, xc, rx, dens] of zonas) {
      const n = Math.round(14000 * dens);
      for (let i = 0; i < n; i++) {
        const x = xc + (hash(i * 1.7 + zc) * 2 - 1) * rx, z = zc + (hash(i * 2.3 - zc) * 2 - 1) * (rz + rx * 0.6);
        const naEstrada = Math.abs(x - ESTRADA_X) < 3.3 - vnoise(z * 0.5, 1) * 1.2;
        const cl = fbm(x * 0.18, z * 0.18, 3, 6);
        if (naEstrada || cl < 0.42) continue;
        pontos.push([x, z, cl, i]);
      }
    }
    const im = new THREE.InstancedMesh(tufo, mat, pontos.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    const cores = ["#d8c27f", "#c9ad6a", "#b59a5c", "#a8a464", "#e2cf95", "#9aa35a"].map((c) => new THREE.Color(c));
    pontos.forEach(([x, z, cl, i], k) => {
      const s = 0.7 + hash(i * 3.3) * 0.9 + (cl - 0.42) * 1.5;
      e.set((hash(i) - 0.5) * 0.2, hash(i * 7.7) * Math.PI * 2, 0); q.setFromEuler(e);
      M.compose(new THREE.Vector3(x, altura(x, z), z), q, new THREE.Vector3(s, s * (0.8 + hash(i * 4.4) * 0.5), s));
      im.setMatrixAt(k, M);
      const c = cores[Math.floor(hash(i * 9.9) * cores.length)].clone().multiplyScalar(0.92 + hash(i * 5.1) * 0.16);
      im.setColorAt(k, c);
    });
    im.receiveShadow = true; this.grupo.add(im);
  }

  // folhas instanciadas em volta de copas (lista de esferas), com normal esférica e vento
  copa(blobs, n, tex, tam, cor, seed, sombra = true) {
    const geo = new THREE.PlaneGeometry(1, 1); geo.translate(0, 0.0, 0);
    const mat = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.75, color: cor, envMapIntensity: 0.7 });
    shaderVento(mat, this.uT, 0.02, true);
    const im = new THREE.InstancedMesh(geo, mat, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    const centro = new Float32Array(n * 3);
    const tot = blobs.reduce((s, b) => s + b[3] ** 2, 0);
    let k = 0;
    for (const [bx, by, bz, br] of blobs) {
      const nb = Math.round((n * br * br) / tot);
      for (let i = 0; i < nb && k < n; i++, k++) {
        const r = (j) => hash(seed * 13.1 + k * 3.7 + j * 1.31);
        const th = r(1) * Math.PI * 2, ph = Math.acos(2 * r(2) - 1), rr = br * Math.pow(r(3), 0.3);
        const x = bx + Math.sin(ph) * Math.cos(th) * rr, y = by + Math.cos(ph) * rr * 0.8, z = bz + Math.sin(ph) * Math.sin(th) * rr;
        e.set(r(4) * Math.PI, r(5) * Math.PI * 2, r(6) * Math.PI); q.setFromEuler(e);
        const s = tam * (0.75 + r(7) * 0.5);
        M.compose(new THREE.Vector3(x, y, z), q, new THREE.Vector3(s, s, s)); im.setMatrixAt(k, M);
        centro[k * 3] = bx; centro[k * 3 + 1] = by; centro[k * 3 + 2] = bz;
        im.setColorAt(k, new THREE.Color().setScalar(0.8 + r(8) * 0.35));
      }
    }
    im.count = k;
    geo.setAttribute("aCentro", new THREE.InstancedBufferAttribute(centro, 3));
    im.castShadow = sombra; im.receiveShadow = true;
    im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.45, side: THREE.DoubleSide });
    this.grupo.add(im);
    return im;
  }

  // galhos com raio afinando (tubo próprio)
  galho(pts, r0, r1, mat) {
    const curva = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)));
    const seg = 24, rad = 10, fr = curva.computeFrenetFrames(seg, false);
    const P = [], N = [], U = [], I = [];
    for (let i = 0; i <= seg; i++) {
      const u = i / seg, c = curva.getPointAt(u), r = lerp(r0, r1, Math.pow(u, 0.8));
      for (let j = 0; j <= rad; j++) {
        const a = (j / rad) * Math.PI * 2, n = fr.normals[i].clone().multiplyScalar(Math.cos(a)).add(fr.binormals[i].clone().multiplyScalar(Math.sin(a)));
        const rr = r * (1 + 0.08 * Math.sin(a * 5 + u * 9));
        P.push(c.x + n.x * rr, c.y + n.y * rr, c.z + n.z * rr); N.push(n.x, n.y, n.z); U.push(j / rad * 2, u * curva.getLength() / (r0 * 8));
      }
    }
    for (let i = 0; i < seg; i++) for (let j = 0; j < rad; j++) { const a = i * (rad + 1) + j, b = a + rad + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    const m = new THREE.Mesh(g, mat); m.castShadow = true; m.receiveShadow = true; this.grupo.add(m);
    return curva;
  }

  arvore(base, escala, seed, nFolhas) {
    const casca = this.casca || (this.casca = (() => { const { map, normal } = TX.texCasca(); return new THREE.MeshStandardMaterial({ map, normalMap: normal, roughness: 0.95, envMapIntensity: 0.5 }); })());
    const [bx, by, bz] = [base.x, base.y, base.z], s = escala;
    const P = (x, y, z) => [bx + x * s, by + y * s, bz + z * s];
    this.galho([P(0, -0.3, 0), P(0.05, 1.2, 0.02), P(-0.1, 2.3, 0.1), P(0.0, 3.0, 0)], 0.34 * s, 0.2 * s, casca);
    const blobs = [];
    const nG = 6;
    for (let i = 0; i < nG; i++) {
      const a = (i / nG) * Math.PI * 2 + hash(seed + i) * 0.6, L = 2.6 + hash(seed * 3 + i) * 1.4, up = 1.1 + hash(seed * 5 + i) * 0.9;
      const x1 = Math.cos(a) * L, z1 = Math.sin(a) * L;
      this.galho([P(0, 2.6, 0), P(x1 * 0.35, 2.9 + up * 0.35, z1 * 0.35), P(x1 * 0.75, 3.1 + up * 0.8, z1 * 0.75), P(x1, 3.2 + up, z1)], 0.16 * s, 0.045 * s, casca);
      blobs.push([bx + x1 * s * 0.85, by + (3.5 + up) * s, bz + z1 * s * 0.85, (1.5 + hash(seed * 7 + i) * 0.6) * s]);
    }
    blobs.push([bx, by + 4.9 * s, bz, 2.3 * s]);
    const verdes = ["#5f9a2e", "#76b23a", "#4c8526", "#8cc34a", "#679f34"];
    const tex = this.texArv || (this.texArv = TX.texFolhas(verdes, 3, 30, "oval"));
    this.copa(blobs, nFolhas, tex, 0.95 * s, 0xffffff, seed);
  }

  vegetacao() {
    this.arvore(ARVORE, 1.0, 11, 3200);
    // árvores ao longe (menos folhas)
    const lista = [[-26, -30, 0.9], [22, -18, 1.1], [-38, 18, 1.0], [30, 26, 0.8], [-18, -150, 1.0], [16, -140, 1.2], [-30, -95, 0.9], [26, -88, 1.0], [-14, -125, 0.8], [40, -60, 1.0], [-52, -60, 1.1], [60, -170, 1.2]];
    for (let i = 0; i < 26; i++) { const x = (hash(i * 8.1) * 2 - 1) * 90, z = -60 + (hash(i * 3.9) * 2 - 1) * 150; if (Math.abs(x) > 14) lista.push([x, z, 0.7 + hash(i) * 0.6]); }
    lista.forEach(([x, z, s], i) => this.arvore(new THREE.Vector3(x, altura(x, z), z), s, 40 + i, i < 12 ? 900 : 500));
    // moitas da caatinga (verde-acinzentado, folha miúda)
    const cinza = ["#7d8a55", "#8e9a62", "#6d7a49", "#a0a26c", "#7f8e5c"];
    const tex = TX.texFolhas(cinza, 8, 48, "miuda");
    const blobs = [];
    for (let i = 0; i < 900; i++) {
      const x = (hash(i * 3.3) * 2 - 1) * 85, z = -60 + (hash(i * 7.1) * 2 - 1) * 150;
      if (Math.abs(x) < 6 || (Math.abs(x + 4) < 3 && Math.abs(z - 1.4) < 4) || (Math.abs(x - 0.0) < 9 && Math.abs(z + 108) < 16)) continue;
      if (Math.hypot(x - ARVORE.x, z - ARVORE.z) < 6) continue;
      const r = 0.6 + hash(i * 9.1) * 0.9;
      blobs.push([x, altura(x, z) + r * 0.7, z, r]);
      if (hash(i * 4.4) > 0.5) blobs.push([x + r * 0.7, altura(x, z) + r * 0.6, z + 0.3, r * 0.7]);
    }
    this.copa(blobs, 24000, tex, 0.6, 0xffffff, 77);
  }

  cactos() {
    const perfil = [];
    const R = 0.16, H = 1;
    for (let i = 0; i <= 10; i++) perfil.push(new THREE.Vector2(R, (i / 10) * (H - R)));
    for (let i = 1; i <= 6; i++) { const a = (i / 6) * Math.PI / 2; perfil.push(new THREE.Vector2(Math.max(0.001, Math.cos(a) * R), H - R + Math.sin(a) * R)); }
    const geo = new THREE.LatheGeometry(perfil, 40);
    const pos = geo.attributes.position, cor = new Float32Array(pos.count * 3), secA = new Float32Array(pos.count);
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i), a = Math.atan2(z, x), k = 0.84 + 0.16 * Math.cos(8 * a);
      pos.setX(i, x * k); pos.setZ(i, z * k);
      const c = 0.62 + 0.38 * (0.5 + 0.5 * Math.cos(8 * a)); cor[i * 3] = c; cor[i * 3 + 1] = c; cor[i * 3 + 2] = c;
    }
    geo.setAttribute("color", new THREE.BufferAttribute(cor, 3)); geo.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ color: 0x5d8a46, vertexColors: true, roughness: 0.6, envMapIntensity: 0.7 });
    const add = (x, y, z, sx, h, rx = 0, rz = 0) => {
      const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.scale.set(sx, h, sx); m.rotation.set(rx, 0, rz);
      m.castShadow = true; m.receiveShadow = true; this.grupo.add(m);
    };
    const lugares = [[-11, 5], [-3.5, -9], [7, 3], [9, -14], [-14, -16], [-6, 12], [12, 12], [-20, -4], [18, -6], [5.5, -104], [-6, -98], [8, -118], [-8, -122], [11, -96], [-12, -110], [4.8, -128], [-22, -60], [24, -40], [-30, -130], [32, -110], [-40, 10], [44, -20], [-9, -60], [10, -70]];
    lugares.forEach(([x, z], i) => {
      const y = altura(x, z), h = 2.4 + hash(i * 3.1) * 2.2, s = 1 + hash(i * 5.5) * 0.4;
      add(x, y - 0.05, z, s, h);
      const nb = 1 + Math.floor(hash(i * 8.8) * 3);
      for (let b = 0; b < nb; b++) {
        const a = hash(i * 4 + b) * Math.PI * 2, hb = h * (0.35 + hash(i * 9 + b) * 0.25), off = 0.42 * s;
        const ax = x + Math.cos(a) * off, az = z + Math.sin(a) * off;
        // cotovelo: segmento deitado + braço subindo
        const cot = new THREE.Mesh(geo, mat); cot.scale.set(s * 0.8, off * 1.25, s * 0.8);
        cot.position.set(x, y + hb, z); cot.rotation.set(0, -a, Math.PI / 2 - 0.05); cot.rotation.order = "YZX";
        cot.castShadow = true; this.grupo.add(cot);
        add(ax, y + hb - 0.1, az, s * 0.8, h * (0.45 + hash(i * 2 + b) * 0.25));
      }
    });
  }

  pedras() {
    const geo = new THREE.IcosahedronGeometry(1, 4), pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const v = new THREE.Vector3().fromBufferAttribute(pos, i);
      const k = 1 + (fbm(v.x * 1.5 + 5, v.z * 1.5 + v.y, 4, 3) - 0.5) * 0.7;
      v.multiplyScalar(k); pos.setXYZ(i, v.x, v.y, v.z);
    }
    geo.computeVertexNormals();
    const { normal } = TX.texChao();
    const mat = new THREE.MeshStandardMaterial({ color: 0x9c8a76, roughness: 0.9, normalMap: normal, envMapIntensity: 0.6 });
    const im = new THREE.InstancedMesh(geo, mat, 90), M = new THREE.Matrix4(), q = new THREE.Quaternion();
    let k = 0;
    const add = (x, z, s, sy) => { q.setFromEuler(new THREE.Euler(0, hash(k * 3) * 6, 0)); M.compose(new THREE.Vector3(x, altura(x, z) + s * sy * 0.25, z), q, new THREE.Vector3(s, s * sy, s * (0.8 + hash(k) * 0.4))); im.setMatrixAt(k, M); im.setColorAt(k, new THREE.Color().setScalar(0.8 + hash(k * 7) * 0.4)); k++; };
    for (let i = 0; i < 85; i++) {
      const x = (hash(i * 6.1) * 2 - 1) * 40, z = -60 + (hash(i * 2.9) * 2 - 1) * 90;
      if (Math.abs(x) < 4.2) continue;
      add(x, z, 0.12 + Math.pow(hash(i * 1.3), 3) * 0.9, 0.5 + hash(i * 4.1) * 0.4);
    }
    im.count = k; im.castShadow = true; im.receiveShadow = true; this.grupo.add(im);
  }

  cerca() {
    const madeira = new THREE.MeshStandardMaterial({ color: 0x7a6248, roughness: 0.95 });
    const geo = new THREE.CylinderGeometry(0.055, 0.07, 1.35, 7); geo.translate(0, 0.62, 0);
    const pts = [];
    for (let z = -150; z <= 40; z += 2.6) {
      if ((z > -127 && z < -90) || (z > -3 && z < 10 && Math.abs(z - 1.4) > 1.3)) continue;
      const x = -4.0 + (hash(z) - 0.5) * 0.12, m = new THREE.Mesh(geo, madeira);
      const zz = Math.abs(z - 1.4) < 1.3 ? 1.4 : z;
      m.position.set(x, altura(x, zz), zz); m.rotation.set((hash(z * 3) - 0.5) * 0.08, hash(z) * 3, (hash(z * 5) - 0.5) * 0.08);
      m.castShadow = true; m.receiveShadow = true; this.grupo.add(m);
      pts.push(new THREE.Vector3(x, 0, zz));
    }
    const P = [];
    for (let i = 0; i + 1 < pts.length; i++) for (const h of [0.45, 0.8, 1.15]) P.push(pts[i].x, h, pts[i].z, pts[i + 1].x, h - 0.02, pts[i + 1].z);
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3));
    this.grupo.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x55504a, transparent: true, opacity: 0.8 })));
  }

  fogueira() {
    const G = new THREE.Group(); G.position.set(-6.96, 0, 1.95);
    const madeira = new THREE.MeshStandardMaterial({ color: 0x4a3322, roughness: 0.9 });
    for (let i = 0; i < 5; i++) {
      const l = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 0.7, 7), madeira);
      l.rotation.set(Math.PI / 2 - 0.35, (i / 5) * Math.PI * 2, 0); l.position.y = 0.12; l.castShadow = true; G.add(l);
    }
    const pedra = new THREE.MeshStandardMaterial({ color: 0x8a8178, roughness: 0.9 });
    for (let i = 0; i < 9; i++) {
      const p = new THREE.Mesh(new THREE.DodecahedronGeometry(0.09, 1), pedra), a = (i / 9) * Math.PI * 2;
      p.position.set(Math.cos(a) * 0.45, 0.05, Math.sin(a) * 0.45); p.scale.y = 0.7; G.add(p);
    }
    this.chamas = [];
    const ct = TX.texFumaca(5);
    for (let i = 0; i < 6; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: ct, color: i < 3 ? 0xffb347 : 0xff7a1a, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
      s.position.set((hash(i) - 0.5) * 0.2, 0.3, (hash(i * 3) - 0.5) * 0.2); G.add(s); this.chamas.push(s);
    }
    this.luzFogo = new THREE.PointLight(0xff8a3a, 0, 4.5, 2); this.luzFogo.position.set(0, 0.6, 0); G.add(this.luzFogo);
    this.fumaca = [];
    const ft = TX.texFumaca(9);
    for (let i = 0; i < 14; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: ft, color: 0xd8d0c8, transparent: true, depthWrite: false, opacity: 0 }));
      G.add(s); this.fumaca.push(s);
    }
    this.scene.add(G); this.fogo = G;
  }

  // modelos ESCANEADOS (Poly Haven, CC0): pedras, troncos secos, galhos, arbusto
  reais() {
    const por = (nome, lista) => {
      const base = this.R.mod[nome];
      base.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; if (o.material) o.material.envMapIntensity = 0.6; } });
      for (const [x, z, s, ry, dy = 0] of lista) {
        const c = base.clone(); c.position.set(x, altura(x, z) + dy, z); c.scale.setScalar(s); c.rotation.y = ry; this.grupo.add(c);
      }
    };
    por("pedra", [[-5.88, 1.67, 0.62, 0.5, -0.05], [-9.5, 4.0, 1.1, 1.3, -0.1], [-3.0, -6.0, 0.5, 2.1], [6.5, 6.0, 0.9, 0.2], [-12, -5, 1.3, 4], [5.2, -3.5, 0.45, 1],
      [3.6, -97.5, 0.6, 0.7], [-3.8, -103, 0.85, 2.2], [4.5, -112, 0.7, 3.1], [-4.2, -116, 1.0, 0.4], [-6.5, -98, 1.2, 5.0], [7.5, -106, 1.1, 1.9]]);
    por("tronco", [[-9.8, 0.0, 1.0, 2.8], [-14, 3, 1.2, 0.3], [4.2, -108.5, 0.9, 4.0], [-4.6, -99.0, 0.8, 0.9]]);
    por("toco", [[-11, -3, 1.2, 0], [7.8, -1.5, 1.0, 1], [-15, 9, 1.4, 2], [6.0, -101, 1.1, 3], [-6.2, -110, 1.3, 2], [8.5, -122, 1.2, 1], [12, 8, 1.3, 2], [-20, -20, 1.5, 0.4]]);
    por("galhos", [[-3.6, 3.6, 1.6, 0.5], [-5.2, 0.4, 1.4, 2.0], [3.6, 1.0, 1.5, 1.1], [-3.4, -102, 1.6, 0.7], [3.3, -110, 1.4, 2.5], [-3.5, -114, 1.6, 1.4], [-7.4, 2.6, 1.3, 0.2], [2.9, -96, 1.5, 3.3]]);
    por("arbusto", [[-10.5, 6.5, 0.9, 0.4], [5.8, -115.5, 0.8, 2.0], [-6.0, -106.5, 0.9, 1.0]]);
  }

  atualizar(t, aceso) {
    this.uT.value = t;
    this.fogo.visible = aceso;
    if (!aceso) return;
    this.chamas.forEach((s, i) => {
      const f = 0.75 + 0.25 * Math.sin(t * 17 + i * 2.1) * Math.sin(t * 7.3 + i);
      s.scale.set(0.3 * f + i * 0.015, (0.48 + 0.18 * Math.sin(t * 11 + i)) * f, 1);
      s.position.y = 0.32 + 0.08 * Math.sin(t * 9 + i * 1.7);
      s.material.opacity = 0.7;
    });
    this.luzFogo.intensity = 1.3 + 0.35 * Math.sin(t * 13) * Math.sin(t * 5.1);
    this.fumaca.forEach((s, i) => {
      const per = 2.8, u = ((t + i * (per / this.fumaca.length)) % per) / per;
      s.position.set(Math.sin(u * 5 + i) * 0.15 + u * 0.6, 0.6 + u * 3.2, u * 0.3);
      const sc = 0.4 + u * 1.6; s.scale.set(sc, sc, 1);
      s.material.opacity = 0.35 * Math.sin(u * Math.PI) * (1 - u * 0.5);
    });
  }
}
