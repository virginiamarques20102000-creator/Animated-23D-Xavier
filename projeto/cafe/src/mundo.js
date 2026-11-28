// Mundo do vídeo do café (1727): terra tropical verde, rio, palmeiras, roça vazia (Brasil), casa colonial
// francesa com varanda (Guiana), gaiola com a muda guardada por cadeados, e o cafezal sem fim (hoje).
// Materiais físicos, texturas fotografadas e modelos escaneados (Poly Haven, CC0), sombras do sol. Sem contorno.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { hash, fbm, vnoise, clamp, lerp, smooth } from "./util.js";
import * as TX from "./texturas.js";

export const CASA = { x: 0, z: -90 };            // centro da casa
export const VARANDA_Z = -85.6, PISO = 0.45;      // frente da varanda e altura do piso
export const GAIOLA = new THREE.Vector3(-4.4, PISO, -86.7);
export const ROCA = { x: 0, z: 0 };
export const CAFEZAL = { x: 0, z: -260 };

export function altura(x, z) {
  const rio = -1.6 * Math.exp(-Math.pow((x - 40 - 6 * Math.sin(z * 0.03)) / 13, 2)) * smooth((60 - Math.abs(z - 10)) / 30);
  const morros = 7 * (fbm(x * 0.012 + 4, z * 0.012, 4, 9) - 0.45) * smooth((-z - 170) / 40);
  const longe = Math.pow(fbm(x * 0.004 + 3, z * 0.004, 5, 17), 2.2) * 170 * smooth((Math.hypot(x, z + 130) - 260) / 200);
  const leve = (fbm(x * 0.05, z * 0.05, 3, 4) - 0.5) * 0.35;
  return rio + morros + longe + leve;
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

function canvasTex(w, h, desenhar, srgb = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; desenhar(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

export class Mundo {
  constructor(scene, R) {
    this.scene = scene; this.R = R; this.uT = { value: 0 };
    this.grupo = new THREE.Group(); scene.add(this.grupo);
    this.chao(); this.roca(); this.rio(); this.trilha(); this.capim(); this.arvores(); this.palmeiras(); this.casa(); this.gaiola(); this.cafezal(); this.reais();
  }

  chao() {
    const S = 1600, N = 300;
    const geo = new THREE.PlaneGeometry(S, S, N, N); geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position, cor = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i) - 120;
      pos.setZ(i, z); pos.setY(i, altura(x, z));
      const m = fbm(x * 0.03, z * 0.03, 4, 2);
      cor[i * 3] = lerp(0.85, 1.1, m); cor[i * 3 + 1] = lerp(0.9, 1.08, m); cor[i * 3 + 2] = lerp(0.85, 1.0, m);
    }
    geo.setAttribute("color", new THREE.BufferAttribute(cor, 3)); geo.computeVertexNormals();
    // chão de grama verde (cor pintada) com o relevo da terra fotografada
    const map = canvasTex(512, 512, (g, w, h) => {
      const im = g.createImageData(w, h);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const n = fbm(x / w * 8, y / h * 8, 5, 3, 8), k = vnoise(x / w * 64, y / h * 64, 2, 64);
        const i = (y * w + x) * 4; im.data[i] = (70 + n * 40) * (0.85 + k * 0.3); im.data[i + 1] = (118 + n * 50) * (0.85 + k * 0.3); im.data[i + 2] = (40 + n * 20) * (0.85 + k * 0.3); im.data[i + 3] = 255;
      }
      g.putImageData(im, 0, 0);
    });
    map.repeat.set(S / 6, S / 6);
    const nor = this.R.chao.nor.clone(); nor.wrapS = nor.wrapT = THREE.RepeatWrapping; nor.repeat.set(S / 2.6, S / 2.6); nor.needsUpdate = true;
    const mat = new THREE.MeshStandardMaterial({ map, normalMap: nor, normalScale: new THREE.Vector2(0.6, 0.6), roughness: 0.95, vertexColors: true, envMapIntensity: 0.6 });
    mat.onBeforeCompile = (sh) => {
      sh.vertexShader = "varying vec3 vWP;\n" + sh.vertexShader.replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;");
      sh.fragmentShader = "varying vec3 vWP;\n" + sh.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
        float alt = vWP.y;
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.16, 0.28, 0.12), smoothstep(12.0, 60.0, alt) * 0.8);   // serras de mata
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.32, 0.27, 0.18), smoothstep(-0.4, -1.2, alt));         // barranco do rio`);
    };
    const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; this.grupo.add(m);
  }

  // roça vazia em 1727: terra arada em sulcos
  roca() {
    const W = 26, L = 22, geo = new THREE.PlaneGeometry(W, L, 160, 110); geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i) + ROCA.x, z = pos.getZ(i) + ROCA.z;
      const sulco = 0.12 * (0.5 + 0.5 * Math.cos(z * Math.PI * 2 / 1.1)) * smooth((L / 2 - Math.abs(z - ROCA.z)) / 1.5) * smooth((W / 2 - Math.abs(x - ROCA.x)) / 1.5);
      pos.setX(i, x); pos.setZ(i, z); pos.setY(i, altura(x, z) + 0.02 + sulco);
    }
    geo.computeVertexNormals();
    const k = this.R.areia, rp = (t) => { t = t.clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(W / 2.2, L / 2.2); t.needsUpdate = true; return t; };
    const alpha = canvasTex(256, 256, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, w * 0.35, w / 2, h / 2, w * 0.5); gr.addColorStop(0, "#fff"); gr.addColorStop(1, "#000"); g.fillStyle = gr; g.fillRect(0, 0, w, h); }, false);
    alpha.wrapS = alpha.wrapT = THREE.ClampToEdgeWrapping;
    const mat = new THREE.MeshStandardMaterial({ map: rp(k.diff), normalMap: rp(k.nor), roughness: 1, color: 0xd2a07a, alphaMap: alpha, transparent: true, depthWrite: true });
    const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; this.grupo.add(m);
  }

  rio() {
    const geo = new THREE.PlaneGeometry(60, 240, 1, 1); geo.rotateX(-Math.PI / 2);
    const nor = canvasTex(256, 256, (g, w, h) => {
      const im = g.createImageData(w, h);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const f = (a, b) => fbm(a / w * 6, b / h * 6, 4, 5, 6);
        const dx = f(x + 1, y) - f(x - 1, y), dy = f(x, y + 1) - f(x, y - 1);
        const i = (y * w + x) * 4; im.data[i] = 128 - dx * 400; im.data[i + 1] = 128 - dy * 400; im.data[i + 2] = 255; im.data[i + 3] = 255;
      }
      g.putImageData(im, 0, 0);
    }, false);
    nor.repeat.set(8, 30); this.aguaNor = nor;
    const mat = new THREE.MeshStandardMaterial({ color: 0x3b5d55, roughness: 0.08, metalness: 0.1, normalMap: nor, normalScale: new THREE.Vector2(0.35, 0.35), envMapIntensity: 1.2, transparent: true, opacity: 0.92 });
    const m = new THREE.Mesh(geo, mat); m.position.set(40, -0.75, 10); m.receiveShadow = true; this.grupo.add(m);
  }

  // trilha de terra até a varanda
  trilha() {
    const geo = new THREE.PlaneGeometry(2.4, 40, 6, 80); geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) { const z = pos.getZ(i) - 65, x = pos.getX(i) + 1.3 + Math.sin(z * 0.15) * 0.4; pos.setX(i, x); pos.setZ(i, z); pos.setY(i, altura(x, z) + 0.025); }
    geo.computeVertexNormals();
    const alpha = TX.texEstrada(true);
    const k = this.R.areia, rp = (t) => { t = t.clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 16); t.needsUpdate = true; return t; };
    const mat = new THREE.MeshStandardMaterial({ map: rp(k.diff), normalMap: rp(k.nor), alphaMap: alpha, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, roughness: 1, color: 0xe8d4b6 });
    alpha.repeat.set(1, 1);
    const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; m.renderOrder = 1; this.grupo.add(m);
  }

  capim() {
    const tufo = new THREE.BufferGeometry(), P = [], C = [], I = [];
    for (let b = 0; b < 9; b++) {
      const a = hash(b * 3.1) * Math.PI * 2, inc = 0.2 + hash(b * 5.7) * 0.45, h = 0.22 + hash(b * 9.3) * 0.25, w = 0.014;
      const dx = Math.cos(a), dz = Math.sin(a), px = -dz, pz = dx, base = P.length / 3, seg = 4;
      for (let s = 0; s <= seg; s++) {
        const u = s / seg, y = h * u, off = Math.sin(inc) * h * u * u * 1.1, ww = w * (1 - u * 0.9);
        const cx = dx * off + dx * 0.03, cz = dz * off + dz * 0.03;
        P.push(cx - px * ww, y, cz - pz * ww, cx + px * ww, y, cz + pz * ww);
        const k = 0.45 + 0.55 * u; C.push(k, k, k, k, k, k);
      }
      for (let s = 0; s < seg; s++) { const q = base + s * 2; I.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); }
    }
    tufo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); tufo.setAttribute("color", new THREE.Float32BufferAttribute(C, 3));
    tufo.setIndex(I); tufo.computeVertexNormals();
    const nn = tufo.attributes.normal; for (let i = 0; i < nn.count; i++) nn.setXYZ(i, 0, 1, 0);
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.8, envMapIntensity: 0.5 });
    shaderVento(mat, this.uT, 0.05, false);
    const pontos = [];
    const zonas = [[0, 0, 34, 30, 15000], [-75, 1.3, 24, 26, 15000], [-260, 0, 60, 60, 4000]];
    for (const [zc, xc, rx, rz, n] of zonas) for (let i = 0; i < n; i++) {
      const x = xc + (hash(i * 1.7 + zc) * 2 - 1) * rx, z = zc + (hash(i * 2.3 - zc) * 2 - 1) * rz;
      if (Math.abs(x - ROCA.x) < 12.5 && Math.abs(z - ROCA.z) < 10.5) continue;                // roça
      if (z < -55 && z > -96 && Math.abs(x - 1.3 - Math.sin(z * 0.15) * 0.4) < 1.1) continue;  // trilha
      if (Math.abs(x - CASA.x) < 6.6 && z < -84.6 && z > -96) continue;                         // casa
      if (altura(x, z) < -0.5) continue;                                                          // rio
      if (fbm(x * 0.2, z * 0.2, 3, 6) < 0.36) continue;
      pontos.push([x, z, i]);
    }
    const im = new THREE.InstancedMesh(tufo, mat, pontos.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    const cores = ["#7fbf3f", "#93cf4a", "#6aa836", "#a8d65a", "#5e9a30", "#b9db6a"].map((c) => new THREE.Color(c));
    pontos.forEach(([x, z, i], k) => {
      const s = 0.8 + hash(i * 3.3) * 0.9;
      e.set((hash(i) - 0.5) * 0.2, hash(i * 7.7) * Math.PI * 2, 0); q.setFromEuler(e);
      M.compose(new THREE.Vector3(x, altura(x, z), z), q, new THREE.Vector3(s, s * (0.8 + hash(i * 4.4) * 0.5), s)); im.setMatrixAt(k, M);
      im.setColorAt(k, cores[Math.floor(hash(i * 9.9) * cores.length)].clone().multiplyScalar(0.9 + hash(i * 5.1) * 0.2));
    });
    im.receiveShadow = true; this.grupo.add(im);
  }

  copa(blobs, n, tex, tam, seed, sombra = true) {
    const geo = new THREE.PlaneGeometry(1, 1);
    const mat = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.7, envMapIntensity: 0.7 });
    shaderVento(mat, this.uT, 0.02, true);
    const im = new THREE.InstancedMesh(geo, mat, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    const centro = new Float32Array(n * 3), tot = blobs.reduce((s, b) => s + b[3] ** 2, 0);
    let k = 0;
    for (const [bx, by, bz, br] of blobs) {
      const nb = Math.round((n * br * br) / tot);
      for (let i = 0; i < nb && k < n; i++, k++) {
        const r = (j) => hash(seed * 13.1 + k * 3.7 + j * 1.31);
        const th = r(1) * Math.PI * 2, ph = Math.acos(2 * r(2) - 1), rr = br * Math.pow(r(3), 0.3);
        e.set(r(4) * Math.PI, r(5) * Math.PI * 2, r(6) * Math.PI); q.setFromEuler(e);
        const s = tam * (0.75 + r(7) * 0.5);
        M.compose(new THREE.Vector3(bx + Math.sin(ph) * Math.cos(th) * rr, by + Math.cos(ph) * rr * 0.8, bz + Math.sin(ph) * Math.sin(th) * rr), q, new THREE.Vector3(s, s, s)); im.setMatrixAt(k, M);
        centro[k * 3] = bx; centro[k * 3 + 1] = by; centro[k * 3 + 2] = bz;
        im.setColorAt(k, new THREE.Color().setScalar(0.8 + r(8) * 0.35));
      }
    }
    im.count = k; geo.setAttribute("aCentro", new THREE.InstancedBufferAttribute(centro, 3));
    im.castShadow = sombra; im.receiveShadow = true;
    im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.45, side: THREE.DoubleSide });
    this.grupo.add(im); return im;
  }

  galho(pts, r0, r1, mat) {
    const curva = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)));
    const seg = 20, rad = 9, fr = curva.computeFrenetFrames(seg, false), P = [], N = [], U = [], I = [];
    for (let i = 0; i <= seg; i++) {
      const u = i / seg, c = curva.getPointAt(u), r = lerp(r0, r1, Math.pow(u, 0.8));
      for (let j = 0; j <= rad; j++) {
        const a = (j / rad) * Math.PI * 2, n = fr.normals[i].clone().multiplyScalar(Math.cos(a)).add(fr.binormals[i].clone().multiplyScalar(Math.sin(a)));
        P.push(c.x + n.x * r, c.y + n.y * r, c.z + n.z * r); N.push(n.x, n.y, n.z); U.push(j / rad * 2, u * curva.getLength() / (r0 * 8));
      }
    }
    for (let i = 0; i < seg; i++) for (let j = 0; j < rad; j++) { const a = i * (rad + 1) + j, b = a + rad + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    const m = new THREE.Mesh(g, mat); m.castShadow = true; m.receiveShadow = true; this.grupo.add(m);
  }

  arvore(x, z, s, seed, nFolhas) {
    const casca = this.casca || (this.casca = (() => { const { map, normal } = TX.texCasca(); return new THREE.MeshStandardMaterial({ map, normalMap: normal, roughness: 0.95, envMapIntensity: 0.5 }); })());
    const by = altura(x, z), P = (a, b, c) => [x + a * s, by + b * s, z + c * s];
    this.galho([P(0, -0.3, 0), P(0.05, 1.4, 0.02), P(-0.1, 2.6, 0.1), P(0, 3.4, 0)], 0.32 * s, 0.18 * s, casca);
    const blobs = [];
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2 + hash(seed + i) * 0.6, L = 2.2 + hash(seed * 3 + i) * 1.2, up = 1.2 + hash(seed * 5 + i);
      const x1 = Math.cos(a) * L, z1 = Math.sin(a) * L;
      this.galho([P(0, 2.9, 0), P(x1 * 0.4, 3.3 + up * 0.4, z1 * 0.4), P(x1, 3.4 + up, z1)], 0.14 * s, 0.04 * s, casca);
      blobs.push([x + x1 * s * 0.85, by + (3.8 + up) * s, z + z1 * s * 0.85, (1.5 + hash(seed * 7 + i) * 0.6) * s]);
    }
    blobs.push([x, by + 5.3 * s, z, 2.3 * s]);
    const tex = this.texArv || (this.texArv = TX.texFolhas(["#3f7f22", "#5c9e2c", "#2f6a1c", "#76b23a", "#4c8a26"], 3, 30, "oval"));
    this.copa(blobs, nFolhas, tex, 0.9 * s, seed);
  }

  arvores() {
    const L = [[-18, 6, 1.1, 1400], [16, -14, 1.0, 1200], [-22, -20, 1.2, 1200], [-12, -70, 1.1, 1400], [12, -98, 1.2, 1500], [-14, -102, 1.0, 1200], [18, -72, 0.9, 1000]];
    L.forEach(([x, z, s, n], i) => this.arvore(x, z, s, 30 + i, n));
    for (let i = 0; i < 40; i++) { const x = (hash(i * 8.1) * 2 - 1) * 110, z = -120 + (hash(i * 3.9) * 2 - 1) * 170; if (Math.abs(x) < 20 || Math.abs(x - 40) < 14 || (z < -170 && Math.abs(x) < 95)) continue; this.arvore(x, z, 0.8 + hash(i) * 0.6, 60 + i, 450); }
  }

  // palmeira: tronco anelado e curvo + folhas compridas (folíolos recortados)
  palmeiras() {
    const tf = canvasTex(128, 512, (g, w, h) => {
      g.clearRect(0, 0, w, h); g.strokeStyle = "#5d7a2a"; g.lineWidth = 5; g.beginPath(); g.moveTo(w / 2, h); g.lineTo(w / 2, 0); g.stroke();
      for (let y = 8; y < h - 6; y += 7) for (const s of [-1, 1]) {
        const L = (w / 2 - 4) * Math.sin(Math.PI * (1 - y / h) * 0.95 + 0.05), c = 50 + hash(y * s) * 40;
        g.strokeStyle = `rgb(${50 + c * 0.3},${110 + c},${30 + c * 0.2})`; g.lineWidth = 4; g.beginPath(); g.moveTo(w / 2, y); g.quadraticCurveTo(w / 2 + s * L * 0.6, y - 6, w / 2 + s * L, y + 10); g.stroke();
      }
    });
    tf.wrapS = tf.wrapT = THREE.ClampToEdgeWrapping;
    const fmat = new THREE.MeshStandardMaterial({ map: tf, alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.65, envMapIntensity: 0.7 });
    const tmat = new THREE.MeshStandardMaterial({ color: 0x8a7458, roughness: 0.9 });
    const folhaGeo = (() => { const g = new THREE.PlaneGeometry(0.9, 3.6, 1, 12); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const v = p.getY(i) + 1.8, u = v / 3.6; p.setY(i, 0); p.setZ(i, v); p.setY(i, 0.8 * u - 1.6 * u * u); } g.computeVertexNormals(); return g; })();
    const lugares = [[29, -6], [27, 14], [30, 28], [26, -22], [52, 5], [55, 24], [-9, -58], [10, -60], [-7, -82], [8.5, -81], [-9.5, -94], [9.5, -95], [24, -84], [-24, -88], [3.5, 14], [-10, 15], [14, 10]];
    lugares.forEach(([x, z], k) => {
      const h = 6 + hash(k * 2.2) * 4, inc = (hash(k * 3.3) - 0.5) * 1.4, by = altura(x, z);
      const pts = [[x, by - 0.2, z], [x + inc * 0.2, by + h * 0.4, z + inc * 0.1], [x + inc * 0.6, by + h * 0.8, z + inc * 0.3], [x + inc, by + h, z + inc * 0.5]];
      this.galho(pts, 0.2, 0.14, tmat);
      const topo = new THREE.Vector3(...pts[3]);
      for (let f = 0; f < 11; f++) {
        const m = new THREE.Mesh(folhaGeo, fmat); m.position.copy(topo);
        m.rotation.set(0, (f / 11) * Math.PI * 2 + hash(k + f) * 0.4, 0); m.rotateX(-0.25 - hash(k * 7 + f) * 0.5);
        m.castShadow = true; m.receiveShadow = true; this.grupo.add(m);
      }
    });
  }

  // casa colonial: paredes de reboco branco, janelas com venezianas azuis, telhado de telha, varanda de madeira
  casa() {
    const G = new THREE.Group(); G.position.set(CASA.x, 0, CASA.z); this.grupo.add(G);
    const reboco = canvasTex(512, 512, (g, w, h) => { const im = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const n = fbm(x / 60, y / 60, 5, 8, 0), d = vnoise(x / 4, y / 4, 3, 0); const v = 225 + n * 25 - d * 10 - (y > h * 0.85 ? (y - h * 0.85) * 0.6 : 0); const i = (y * w + x) * 4; im.data[i] = v; im.data[i + 1] = v - 6; im.data[i + 2] = v - 18; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); });
    reboco.repeat.set(3, 1);
    const telha = canvasTex(512, 512, (g, w, h) => { for (let r = 0; r < 16; r++) for (let c = 0; c < 10; c++) { const x = c * w / 10 + (r % 2) * w / 20, y = r * h / 16; const gr = g.createLinearGradient(x, 0, x + w / 10, 0); const b = 150 + hash(r * 10 + c) * 40; gr.addColorStop(0, `rgb(${b * 0.7},${b * 0.33},${b * 0.2})`); gr.addColorStop(0.5, `rgb(${b},${b * 0.5},${b * 0.3})`); gr.addColorStop(1, `rgb(${b * 0.6},${b * 0.28},${b * 0.18})`); g.fillStyle = gr; g.fillRect(x, y, w / 10, h / 16 + 3); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(x, y + h / 16 - 3, w / 10, 3); } });
    telha.repeat.set(4, 3);
    const madeira = canvasTex(256, 256, (g, w, h) => { const im = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const n = fbm(x / 80, y / 6, 4, 2, 0); const v = 0.6 + n * 0.5; const i = (y * w + x) * 4; im.data[i] = 120 * v; im.data[i + 1] = 82 * v; im.data[i + 2] = 52 * v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); });
    const mParede = new THREE.MeshStandardMaterial({ map: reboco, roughness: 0.92 }), mTelha = new THREE.MeshStandardMaterial({ map: telha, roughness: 0.75 });
    const mMadeira = new THREE.MeshStandardMaterial({ map: madeira, roughness: 0.8 }), mAzul = new THREE.MeshStandardMaterial({ color: 0x3f6fa0, roughness: 0.6 }), mEscuro = new THREE.MeshStandardMaterial({ color: 0x1d1b1a, roughness: 0.6 });
    const caixa = (w, h, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; G.add(m); return m; };
    caixa(12, 3.6, 7, mParede, 0, 1.8 + 0.3, -1.5);                 // corpo da casa (fundo z = -5..2)
    caixa(12.3, 0.3, 7.3, new THREE.MeshStandardMaterial({ color: 0xbdb3a3, roughness: 0.9 }), 0, 0.15, -1.5); // embasamento
    // telhado de quatro águas (prisma) por cima, avançando sobre a varanda
    const tg = new THREE.CylinderGeometry(0.01, 1, 1, 4, 1); tg.rotateY(Math.PI / 4);
    const tel = new THREE.Mesh(tg, mTelha); tel.scale.set(10.2, 2.4, 8.4); tel.position.set(0, 3.9 + 1.2, -0.4); tel.castShadow = true; tel.receiveShadow = true; G.add(tel);
    // varanda: piso, colunas, degraus
    caixa(12, PISO, 3.2, mMadeira, 0, PISO / 2, 3.6);
    for (const x of [-5.6, -2.8, 0, 2.8, 5.6]) caixa(0.22, 3.4, 0.22, mParede, x, PISO + 1.7, 5.0);
    caixa(12.4, 0.25, 0.4, mParede, 0, PISO + 3.45, 5.0);
    for (let k = 0; k < 2; k++) caixa(2.2, 0.15, 0.4, mMadeira, 1.3, 0.075 + k * 0.15, 5.4 - k * 0.0 + 0.4 * (1 - k));
    // janelas e porta
    for (const x of [-4.2, 4.2]) { caixa(1.3, 1.6, 0.08, new THREE.MeshStandardMaterial({ color: 0x5a6a78, metalness: 0.3, roughness: 0.15 }), x, PISO + 1.6, 2.02); caixa(0.6, 1.7, 0.06, mAzul, x - 0.98, PISO + 1.6, 2.06); caixa(0.6, 1.7, 0.06, mAzul, x + 0.98, PISO + 1.6, 2.06); }
    caixa(1.5, 2.5, 0.1, mMadeira, -1.3, PISO + 1.25, 2.04);
    // lampião da varanda (luz quente)
    const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 8), new THREE.MeshStandardMaterial({ color: 0xffd28a, emissive: 0xffa94a, emissiveIntensity: 3 }));
    lamp.position.set(2.6, PISO + 2.6, 2.3); G.add(lamp);
    this.luzCasa = new THREE.PointLight(0xffa860, 0, 6, 2); this.luzCasa.position.copy(lamp.position); G.add(this.luzCasa);
    const preench = new THREE.RectAreaLight ? null : null; // (sem area light: usamos uma luz pontual suave)
    this.luzVaranda = new THREE.PointLight(0xfff0dd, 1.6, 9, 1.2); this.luzVaranda.position.set(-2, PISO + 2.2, 5.6); G.add(this.luzVaranda);
  }

  // gaiola de ferro com a muda de café num vaso, sobre uma mesinha; os cadeados são do main (física)
  gaiola() {
    const G = new THREE.Group(); G.position.copy(GAIOLA); this.grupo.add(G);
    const ferro = new THREE.MeshStandardMaterial({ color: 0x2b2a2c, metalness: 0.8, roughness: 0.4 });
    const madeira = new THREE.MeshStandardMaterial({ color: 0x6b4a30, roughness: 0.8 });
    const t = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 0.6), madeira); t.position.y = 0.78; t.castShadow = true; G.add(t);
    for (const [x, z] of [[-0.4, -0.25], [0.4, -0.25], [-0.4, 0.25], [0.4, 0.25]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.78, 0.05), madeira); p.position.set(x, 0.39, z); p.castShadow = true; G.add(p); }
    const vaso = new THREE.Mesh(new THREE.LatheGeometry([0.07, 0.1, 0.11, 0.115, 0.12].map((r, i) => new THREE.Vector2(r, i * 0.05)), 20), new THREE.MeshStandardMaterial({ color: 0xa65a35, roughness: 0.7 }));
    vaso.position.y = 0.81; vaso.castShadow = true; G.add(vaso);
    this.muda = this.mudaCafe(0.55); this.muda.position.set(0, 1.0, 0); G.add(this.muda);
    const barras = [], R = 0.3, H = 0.7;
    for (let i = 0; i < 18; i++) { const a = (i / 18) * Math.PI * 2; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, H, 5), ferro); b.position.set(Math.cos(a) * R, 0.81 + H / 2, Math.sin(a) * R); G.add(b); barras.push(b); }
    for (const y of [0.82, 0.81 + H * 0.5, 0.81 + H]) { const r = new THREE.Mesh(new THREE.TorusGeometry(R, 0.012, 6, 32), ferro); r.rotation.x = Math.PI / 2; r.position.y = y; G.add(r); }
    const domo = new THREE.Mesh(new THREE.SphereGeometry(R, 18, 8, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x2b2a2c, metalness: 0.8, roughness: 0.4, wireframe: true })); domo.position.y = 0.81 + H; G.add(domo);
    const argola = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.01, 6, 16), ferro); argola.position.y = 0.81 + H + R + 0.04; G.add(argola);
  }

  // galho/muda de café: folhas escuras brilhantes, frutos vermelhos e amarelos
  mudaCafe(alt, frutos = 0) {
    const G = new THREE.Group();
    const fol = this.texCafe || (this.texCafe = canvasTex(128, 256, (g, w, h) => { g.clearRect(0, 0, w, h); const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, "#173f14"); gr.addColorStop(0.5, "#2f6b22"); gr.addColorStop(1, "#1d4a18"); g.fillStyle = gr; g.beginPath(); g.moveTo(w / 2, 4); g.bezierCurveTo(w * 0.98, h * 0.3, w * 0.9, h * 0.8, w / 2, h - 4); g.bezierCurveTo(w * 0.1, h * 0.8, w * 0.02, h * 0.3, w / 2, 4); g.fill(); g.strokeStyle = "#7fae52"; g.lineWidth = 3; g.beginPath(); g.moveTo(w / 2, 10); g.lineTo(w / 2, h - 10); g.stroke(); g.lineWidth = 1.5; for (let y = 40; y < h - 30; y += 22) for (const s of [-1, 1]) { g.beginPath(); g.moveTo(w / 2, y); g.quadraticCurveTo(w / 2 + s * 20, y - 6, w / 2 + s * 40, y - 14); g.stroke(); } }));
    fol.wrapS = fol.wrapT = THREE.ClampToEdgeWrapping;
    const mf = new THREE.MeshStandardMaterial({ map: fol, alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.35, envMapIntensity: 1.0 });
    const caule = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.014, alt, 6), new THREE.MeshStandardMaterial({ color: 0x5a4a2a })); caule.position.y = alt / 2; G.add(caule);
    const fg = new THREE.PlaneGeometry(0.07, 0.15); fg.translate(0, 0.075, 0);
    for (let i = 0; i < 12; i++) {
      const y = alt * (0.25 + (i / 12) * 0.75), a = i * 2.4;
      const f = new THREE.Mesh(fg, mf); f.position.y = y; f.rotation.set(0, a, 0); f.rotateX(0.9 - (i / 12) * 0.3); f.scale.setScalar(1.3 - i * 0.04); f.castShadow = true; G.add(f);
    }
    const mv = new THREE.MeshStandardMaterial({ color: 0xb01c18, roughness: 0.25 }), ma = new THREE.MeshStandardMaterial({ color: 0xd9a62a, roughness: 0.3 });
    for (let i = 0; i < frutos; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.014, 10, 8), i % 4 === 0 ? ma : mv); const a = i * 1.7, y = alt * (0.35 + (i % 6) * 0.1); s.position.set(Math.cos(a) * 0.025, y, Math.sin(a) * 0.025); s.scale.y = 1.15; G.add(s); }
    return G;
  }

  // cafezal: milhares de pés em fileiras seguindo os morros, com frutos vermelhos
  cafezal() {
    const tex = TX.texFolhas(["#1f4f17", "#2f6b22", "#24561a", "#3d7a2a", "#194212"], 12, 36, "miuda");
    const partes = [];
    for (let i = 0; i < 46; i++) {
      const p = new THREE.PlaneGeometry(0.75, 0.75), r = (j) => hash(i * 9.1 + j);
      const th = r(1) * Math.PI * 2, y = 0.25 + r(2) * 1.45, rr = 0.6 * Math.sin(Math.PI * (y / 1.8)) * (0.5 + 0.5 * r(3));
      p.rotateX(r(4) * Math.PI); p.rotateY(r(5) * Math.PI * 2); p.translate(Math.cos(th) * rr, y, Math.sin(th) * rr); partes.push(p);
    }
    const geo = mergeGeometries(partes); geo.computeBoundingSphere();
    const mat = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.45, envMapIntensity: 0.9 });
    const lugares = [];
    for (let row = -55; row <= 55; row++) for (let c = -65; c <= 65; c++) {
      const x = CAFEZAL.x + c * 1.35 + (row % 2) * 0.6, z = CAFEZAL.z + row * 2.1 + Math.sin(c * 0.05) * 1.5;
      if (hash(row * 131 + c) < 0.04) continue;
      lugares.push([x, z, row, c]);
    }
    const im = new THREE.InstancedMesh(geo, mat, lugares.length), M = new THREE.Matrix4(), q = new THREE.Quaternion();
    lugares.forEach(([x, z, row, c], k) => { const s = 0.85 + hash(k * 1.3) * 0.3; q.setFromEuler(new THREE.Euler(0, hash(k) * 6, 0)); M.compose(new THREE.Vector3(x, altura(x, z) - 0.05, z), q, new THREE.Vector3(s, s * (0.9 + hash(k * 2) * 0.25), s)); im.setMatrixAt(k, M); im.setColorAt(k, new THREE.Color().setScalar(0.85 + hash(k * 3) * 0.3)); });
    im.castShadow = true; im.receiveShadow = true;
    im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.45, side: THREE.DoubleSide });
    this.grupo.add(im); this.cafe = im;
    // frutos vermelhos nos pés mais próximos do centro
    const fr = new THREE.InstancedMesh(new THREE.SphereGeometry(0.03, 8, 6), new THREE.MeshStandardMaterial({ color: 0xb3201a, roughness: 0.3 }), 9000);
    let n = 0;
    lugares.forEach(([x, z, row, c], k) => {
      if (Math.abs(row) > 9 || Math.abs(c) > 18) return;
      for (let j = 0; j < 30 && n < 9000; j++) { const a = hash(k * 7 + j) * 6.28, y = 0.4 + hash(k * 3 + j) * 1.2, rr = 0.5 * Math.sin(Math.PI * y / 1.8) + 0.05; M.makeTranslation(x + Math.cos(a) * rr, altura(x, z) + y, z + Math.sin(a) * rr); fr.setMatrixAt(n++, M); }
    });
    fr.count = n; this.grupo.add(fr);
  }

  reais() {
    const por = (nome, lista) => {
      const base = this.R.mod[nome];
      base.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; if (o.material) o.material.envMapIntensity = 0.6; } });
      for (const [x, z, s, ry, dy = 0] of lista) { const c = base.clone(); c.position.set(x, altura(x, z) + dy, z); c.scale.setScalar(s); c.rotation.y = ry; this.grupo.add(c); }
    };
    por("pedra", [[22.5, 4, 0.9, 1], [23.5, 18, 1.2, 2], [-6, -64, 0.5, 0.4], [6.5, -67, 0.6, 2.2], [-15, 2, 0.8, 3], [13.5, -6, 0.7, 4.1]]);
    por("galhos", [[-13.5, -2, 1.5, 1.1], [14, 3, 1.4, 2.3]]);
  }

  atualizar(t) { this.uT.value = t; if (this.aguaNor) this.aguaNor.offset.set(t * 0.01, -t * 0.03); }
}
