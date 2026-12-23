// "E se o Kevin vomitasse no Oceano Atlântico?" — versão REALISTA (PS2). ZERO texto na tela.
import * as THREE from "three";
import { T, LIPS } from "../cena/dados.js";
import { criaPessoa, fala, pisca } from "./humano2.js";
import { criaTerra, criaJato, LL } from "./terra.js";
import { criaMar, criaJangada, criaCosta, criaFumo, poeChapeu, altura, criaGaivota, criaPeixe } from "./mar.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { criaPos } from "../../equipe/realista/src/pos_realista.js";
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), PI = Math.PI;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lin = (t, a, b) => cl((t - a) / (b - a)), sv = (x) => x * x * (3 - 2 * x), rampa = (t, a, b) => sv(lin(t, a, b)), mix = (a, b, k) => a + (b - a) * k;
const RW = 720, RH = 1280;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
const pos = criaPos(r, RW, RH, { bloom: 0.22, limiar: 0.85 }); { const u = pos.fin.uniforms; u.ca.value = 1.6; u.sharp.value = 0.32; u.vin.value = 0.46; u.contraste.value = 1.2; u.grao.value = 0.03; u.niveis.value = 72; }
// troca de plano por deslize lateral rápido com borrão (~0,25 s), medida na referência
const chic = new ShaderPass({ uniforms: { tDiffuse: { value: null }, dx: { value: 0 }, bl: { value: 0 } }, vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
  fragmentShader: "uniform sampler2D tDiffuse; uniform float dx, bl; varying vec2 vUv; void main(){ vec3 c = vec3(0.); for (int i = 0; i < 24; i++) { float x = vUv.x + dx + bl * (float(i) / 23. - 0.5); x = 1. - abs(1. - mod(x, 2.)); c += texture2D(tDiffuse, vec2(x, vUv.y)).rgb; } gl_FragColor = vec4(c / 24., 1.); }" }); chic.enabled = false; pos.comp.addPass(chic);
const DESLIZES = [8.04, 9.33], MEIO = 0.125;
function desliza(t) { chic.enabled = false; for (const c of DESLIZES) { const d = t - c; if (Math.abs(d) >= MEIO) continue; const k = 1 - Math.abs(d) / MEIO; chic.enabled = true; chic.uniforms.dx.value = (d < 0 ? 1 : -1) * k * k * 0.75; chic.uniforms.bl.value = k * 0.28; } }
const cam = new THREE.PerspectiveCamera(40, RW / RH, 0.02, 600);
const TX = {}; const ld = new THREE.TextureLoader();
await Promise.all(["terra.jpg", "terra_masc.jpg", "ruido.png", "vomito.jpg", "vomito_jato.jpg", "ondas.png", "ceu.jpg", "fumo.png", ...["Planks005", "Planks002", "Bark002", "Rock026", "Ground010", "Ground003", "Fabric027", "Fabric019"].map((x) => x + ".jpg")].map(async (n) => { const t = await ld.loadAsync("tex/" + n), k = n.split(".")[0]; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (!/masc|ruido|ondas/.test(k)) t.colorSpace = THREE.SRGBColorSpace; TX[k] = t; }));

// ================= ESPAÇO =================
const E = criaTerra(TX), jato = criaJato(E.cena, TX);
const kevin = await criaPessoa("kevin.glb", { boca: [0, 1.455, 0.149] }); E.cena.add(kevin.grupo);
const BOCA_AB = kevin.ossos.head.worldToLocal(V3(0, 1.455 - 0.021, 0.149 - 0.022));   // meio da boca ABERTA
const ESC = 2.45; kevin.grupo.scale.setScalar(ESC);
{ // Atlântico de frente, norte pra cima (levemente inclinado)
  const f = V3(0, 0.06, 1).normalize(); E.terra.quaternion.setFromUnitVectors(LL(-21, -3), f); const n = V3(0, 1, 0).applyQuaternion(E.terra.quaternion); n.addScaledVector(f, -n.dot(f)).normalize(); const up = V3(0, 1, 0).addScaledVector(f, -f.y).normalize();
  const a = Math.atan2(V3().crossVectors(n, up).dot(f), n.dot(up)); E.terra.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(f, a - 0.1)); E.terra.updateMatrixWorld(true); }
const HIT = V3(-0.03, 0.2, 1).normalize(); E.U.hit.value.copy(HIT).applyQuaternion(E.terra.quaternion.clone().invert());
function kevinTerra(t, o = {}) {
  const resp = Math.sin(t * 2.2) * 0.012, esp = o.espasmo ?? 0, inc = o.incl ?? 1;
  kevin.pose({ quadril: [0.62 * inc, 0, 0], peito: [(0.78 + resp + esp * 0.05) * inc, o.vira ?? 0, o.tomba ?? 0], cabeca: o.cab ?? [0.16 + esp * 0.07, -0.26, 0.06], th_e: [0.12, -0.9, -0.6], th_d: [-0.12, -0.9, -0.6], sh_e: [0.05, -0.5, -0.9], sh_d: [-0.05, -0.5, -0.9] });
  kevin.bocaEm(o.boca ?? V3(0, 1.2, 0.5));
  const ab = (l, s) => { const n = (l === "l" ? o.mE : o.mD) ?? V3(s * 0.9, 0.27, 0.4); const nn = n.clone().normalize(), d = V3(-s * 0.15, -0.75, 0.62); d.addScaledVector(nn, -d.dot(nn)).normalize();
    kevin.mao(l, nn.clone().multiplyScalar(1.045), V3(s, 0.25, -0.35), d, nn.clone().negate()); E.U.ao.value[l === "l" ? 0 : 1].set(...nn.clone().addScaledVector(d, 0.12).normalize().toArray(), 0.24); };
  if (o.mE !== null) ab("l", 1); if (o.mD !== null) ab("r", -1); kevin.dedos(0.22);
}
function espacoBase(t, mancha) { E.U.t.value = t; E.U.nuv.value = 0.02 + t * 0.0012; E.U.mancha.value = mancha; }
function vomita(t, ini, fim, rr = 0.04) {
  const a = kevin.ossos.head.localToWorld(BOCA_AB.clone()).addScaledVector(kevin.frente(), -0.045); const b = HIT.clone();
  jato(t, { a, c1: a.clone().add(V3(0, -0.02, 0.34)), c2: b.clone().add(V3(0, 0.42, 0.34)), b, nb: HIT, ini, fim, r: rr });
}
const CAMA = { p: V3(0, 0.8, 6.6), o: V3(0, 0.4, 0) };   // enquadramento do 1º = último quadro
const PLANOS = []; const plano = (a, b, cena, f) => PLANOS.push({ a, b, cena, f });
// 1) abertura: começa médio no Kevin vomitando e RECUA até a Terra inteira; no "Oceano" corta pro 3/4 do impacto
function abre(t, o = {}) {
  const gol = Math.sin(t * 7.2) * 0.5 + 0.5; espacoBase(t, 0.16 + 0.26 * rampa(t, 0, 4.3)); kevinTerra(t, { espasmo: gol, ...o }); const j = Math.sin(t * 3.1) > 0.55 ? 1 : 0;
  kevin.rosto({ boca: 0.95 + gol * 0.18, boca_larga: 0.12, aperta: 0.45 + gol * 0.35, sobrancelha_preocupada: 1.3, sobrancelha_sobe: (1 - gol) * 0.6, nojo: 0.35 + gol * 0.3, piscaE: gol * 0.45, piscaD: gol * 0.45, bochecha: (1 - gol) * 0.25 }); vomita(t, 0, 1);
}
plano(0, 1.94, E.cena, (t) => { abre(t); const k = rampa(t, 0.0, 1.75), a = mix(-0.1, 0.05, k), d = mix(3.55, CAMA.p.z, k); cam.fov = 34; cam.position.set(Math.sin(a) * d, mix(1.12, CAMA.p.y, k), Math.cos(a) * d); cam.lookAt(0, mix(0.72, CAMA.o.y, k), mix(0.2, 0, k)); });
plano(1.94, T.n1[0], E.cena, (t) => { abre(t); const k = lin(t, 1.94, 4.27), a = mix(0.5, 0.24, sv(k)), d = mix(4.7, 4.25, k); cam.fov = 34; cam.position.set(Math.sin(a) * d, mix(0.05, 0.3, k), Math.cos(a) * d); cam.lookAt(-0.12, mix(0.52, 0.48, k), 0.25); });
// 2) "Esse é o Kevin..." — ressaca, limpa a boca com as costas da mão
const semJato = (t) => { const m = kevin.boca(); jato(t, { a: m, c1: m, c2: m, b: m, nb: V3(0, 0, 1), ini: 0, fim: 0 }); };
plano(T.n1[0], 5.47, E.cena, (t) => {
  espacoBase(t, 0.42); const k = rampa(t, 4.32, 4.62) - rampa(t, 5.12, 5.42) * 0.55, esf = Math.sin((t - 4.6) * 9) * rampa(t, 4.6, 4.75) * (1 - rampa(t, 5.0, 5.15));
  kevinTerra(t, { incl: 0.86, cab: [0.1 + 0.05 * Math.sin(t * 2.1), 0.05 + 0.1 * rampa(t, 4.7, 5.4), 0.1], boca: V3(0.02, 1.3, 0.3), mD: null });
  const f = kevin.frente(); const alvo = kevin.boca().addScaledVector(f, 0.2).add(V3(-0.27 + esf * 0.07, -0.13, -0.04)); kevin.mao("r", V3(-0.95, 0.75, 0.55).lerp(alvo, k), V3(-1, -0.5, 0.2), V3(1, 0.22, 0.05), f.clone().negate(), 1);
  E.U.ao.value[1].set(0, 9, 0, 0.1); semJato(t);
  kevin.rosto({ sobrancelha_preocupada: 1, triste: 0.7, aperta: 0.5, piscaE: Math.max(0.3, pisca(t, 1.05)), piscaD: Math.max(0.3, pisca(t, 1.05)), nojo: 0.25 });
  const a = mix(0.16, 0.24, lin(t, 4.27, 5.47)); cam.fov = 30; cam.position.set(Math.sin(a) * 4.5, 1.35, Math.cos(a) * 4.5); cam.lookAt(0, 0.98, 0.1);
});
// 3) "Comeu pastel de rodoviária" — a bochecha estufa
plano(5.47, T.k1[0], E.cena, (t) => {
  espacoBase(t, 0.42); const e = rampa(t, 5.94, 6.14), tr = Math.sin(t * 5) * 0.02 * e;
  kevinTerra(t, { incl: 0.82 + 0.1 * e + tr, cab: [mix(0.02, -0.05, e) + tr, -0.12, -0.05], boca: V3(0, mix(1.36, 1.42, e), 0.28) }); semJato(t);
  kevin.rosto({ bochecha: e * 1.15, bico: e * 0.25, arregalado: e, sobrancelha_sobe: e * 0.7, sobrancelha_preocupada: 1, aperta: 0.45 * (1 - e), triste: 0.5 * (1 - e), piscaE: (1 - e) * Math.max(0.25, pisca(t, 2.0)), piscaD: (1 - e) * Math.max(0.25, pisca(t, 2.0)) });
  const a = mix(-0.2, -0.13, lin(t, 5.47, 6.56)); cam.fov = 30; const d = mix(4.4, 4.0, lin(t, 5.47, 6.56)); cam.position.set(Math.sin(a) * d, 1.4, Math.cos(a) * d); cam.lookAt(0, 1.1, 0.1);
});
// 4) "Blééé!" — golfada e mergulho até o Atlântico
plano(T.k1[0], T.m1[0], E.cena, (t) => {
  const ab = rampa(t, 6.54, 6.62), gol = Math.sin(t * 9) * 0.5 + 0.5, z = rampa(t, 6.78, 7.36); espacoBase(t, 0.42 + 0.14 * rampa(t, 6.8, 7.36));
  kevinTerra(t, { incl: 0.95, espasmo: gol, boca: V3(0, 1.27, 0.45) }); const l = fala(LIPS, "k1", t);
  kevin.rosto({ boca: ab * (0.85 + 0.25 * l.boca), boca_larga: ab * 0.2, aperta: 0.6, sobrancelha_preocupada: 1, nojo: 0.4, piscaE: 0.3, piscaD: 0.3 }); vomita(t, 0, lin(t, 6.56, 6.86), 0.044);
  const p0 = V3(-0.5, 1.35, 4.3), p1 = V3(0.42, 0.8, 2.9), o0 = V3(0, 0.95, 0.1), o1 = V3(0.02, 0.12, 0.9); cam.fov = mix(30, 34, z); cam.position.copy(p0).lerp(p1, z); cam.lookAt(o0.lerp(o1, z));
});
// ================= MAR DO CEARÁ =================
const M = criaMar(TX), jang = criaJangada(TX), costa = criaCosta(TX); M.cena.add(jang, costa.g);
const PB = [0, 1.5948, 0.1583]; const pesc = await criaPessoa("pescador.glb", { boca: PB }); poeChapeu(pesc, TX, PB); jang.add(pesc.grupo); pesc.grupo.position.set(0, 0.17, 0.55);
const gaiv = criaGaivota(), peixe = criaPeixe(); M.cena.add(gaiv.g); jang.add(peixe.g); peixe.g.scale.setScalar(1.05); gaiv.g.scale.setScalar(1.5);
const GOTAS = Array.from({ length: 34 }, (_, i) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.05 + (i % 5) * 0.018, 8, 6), new THREE.MeshPhongMaterial({ color: i % 3 ? 0x8aa838 : 0xe8f0e8, shininess: 60 })); m.visible = false; M.cena.add(m); return m; });
function espirra(t, t0, p, f = 1) { GOTAS.forEach((m, i) => { const u = t - t0, a = i * 2.4, v = (1 + (i % 7) * 0.28) * f, y = (2.2 + (i % 5) * 0.75) * f * u - 5 * u * u; m.visible = u > 0 && y > -0.2; m.position.set(p.x + Math.cos(a) * v * u, p.y + y, p.z + Math.sin(a) * v * u); m.scale.setScalar(f); }); }
const FEDOR = criaFumo(M.cena, TX, 70, 0xa9b22e, 0.3);
function marBase(t, o = {}) {
  M.U.t.value = t; M.U.onda.value.set(...(o.onda ?? [0, 999, 6]), 0); M.U.slick.value.set(...(o.slick ?? [0, 1, 999, 0])); costa.balanca(t);
  const h = (x, z) => altura(x, z, t); jang.position.y = (h(0, 1.4) + h(0, -1.4) + h(0.6, 0) + h(-0.6, 0)) / 4 + 0.06; jang.rotation.set(-(h(0, 1.4) - h(0, -1.4)) / 2.8 * 0.6, 0, (h(0.6, 0) - h(-0.6, 0)) / 1.2 * 0.4); jang.updateMatrixWorld(true); FEDOR.forEach((s) => (s.visible = false)); pesc.grupo.rotation.y = 0; gaiv.g.visible = peixe.g.visible = false; pesc.dentes(true); GOTAS.forEach((m) => (m.visible = false));
}
const PEE = { th_e: [0.2, -1, 0.16], th_d: [-0.2, -1, 0.1], sh_e: [0.08, -1, -0.16], sh_d: [-0.08, -1, -0.2] };   // de pé, pernas abertas, joelho mole
// 5) "É o quê?!" — pescador da cintura pra cima, a onda verde vindo atrás
plano(T.m1[0], T.n2[0], M.cena, (t) => {
  const u = lin(t, 7.36, 8.04); marBase(t, { onda: [mix(2.6, 3.6, u), mix(-34, -20, u), 5.5], slick: [0, -1, mix(27, 13, u), 0.35] }); costa.g.visible = false;
  const s = rampa(t, 7.42, 7.54); pesc.grupo.rotation.y = -0.38; pesc.pose({ ...PEE, quadril: [0.02, 0, 0], peito: [-0.05 * s, 0.1, 0], cabeca: [-0.06, 0.02, 0.09], ua_e: [0.55, -0.9, 0.1], fa_e: [0.5, 0.45, 0.75], ua_d: [-0.55, -0.9, 0.1], fa_d: [-0.5, 0.45, 0.75] }); pesc.dedos(0.12);
  const l = fala(LIPS, "m1", t, 1.5); pesc.rosto({ ...l, boca: l.boca + 0.22 * s, sorriso: 1.2 * (1 - s), arregalado: 1.7 * s, sobrancelha_sobe: 1.5 * s, sobrancelha_preocupada: 1.6 * s }); cam.fov = 30; cam.position.set(-1.5, 1.8, 3.75 - u * 0.15); cam.lookAt(0.16, 1.62, 0);
});
// 6) "Cheiro de vômito..." — aberto: a nuvem de fedor passa pela jangada em direção à costa
function fedor(t, t0, o) { FEDOR.forEach((s, i) => { const d = s.userData, x = (d.a - 0.5) * o.lx, z = o.z0 + d.b * o.lz - (t - t0) * o.v, y = 0.6 + d.c * d.c * o.h; s.visible = i % 2 === 0; s.position.set(x + Math.sin(t * 0.7 + i) * 0.6, y + Math.sin(t * 0.9 + i * 2) * 0.25, z); s.scale.setScalar(o.tam * (0.7 + d.d * 0.7)); s.material.rotation = d.a * 6.28 + t * 0.12 * (d.b - 0.5); s.material.opacity = o.op * (0.5 + d.c * 0.5); }); }
plano(T.n2[0], 9.33, M.cena, (t) => {
  const u = lin(t, 8.04, 9.33); costa.g.visible = true; marBase(t, { slick: [0.12, 1, mix(3.5, -6, u), 0.45] }); fedor(t, 8.04, { lx: 26, z0: -6, lz: 24, v: 7, h: 5, tam: 6.5, op: 0.27 });
  pesc.pose({ ...PEE, peito: [0, 1.5 - 1.0 * rampa(t, 8.5, 9.2), 0], quadril: [0, 1.2 - 0.9 * rampa(t, 8.5, 9.2), 0], cabeca: [0, 1.9 - 1.3 * rampa(t, 8.4, 9.1), 0] }); pesc.rosto({});
  { // a gaivota entra no fedor, apaga e despenca no mar
    const q = 8.62, x0 = V3(1.5, 3.7, 3.2), g = gaiv.g; g.visible = true; g.rotation.order = "YXZ"; const v = V3(-2.2, 0.1, 1.5), yaw = Math.atan2(v.x, v.z);
    if (t < q) { g.position.copy(x0).addScaledVector(v, t - q); g.rotation.set(-0.1, yaw, 0.12 * Math.sin(t * 4)); gaiv.bate(t, 1); }
    else { const d = t - q; g.position.copy(x0).add(V3(-1.2 * d, 0.9 * d - 6.2 * d * d, 0.8 * d)); g.rotation.set(rampa(d, 0.05, 0.6) * 0.9, yaw, rampa(d, 0, 0.32) * 3.3); gaiv.bate(t, 1 - rampa(d, 0, 0.1)); if (g.position.y < altura(g.position.x, g.position.z, t) - 0.35) g.visible = false; }
    espirra(t, 9.45, V3(0.5, 0, 3.86), 1.1); }
  cam.fov = 38; cam.position.set(mix(3.4, 2.6, u), mix(5.2, 4.7, u), mix(15.5, 14, u)); cam.lookAt(0, 2.6, -8);
});
// 7) "...ácido butírico" — corpo inteiro, tampa o nariz e recua de nojo
plano(9.33, T.x1[0], M.cena, (t) => {
  const k = rampa(t, 9.36, 9.58), u = lin(t, 9.33, 11.37), ab = Math.sin((t - 9.6) * 11) * rampa(t, 9.6, 9.8); costa.g.visible = true; marBase(t, { slick: [0.12, 1, -6 - u * 4, 0.45] }); fedor(t, 9.33, { lx: 14, z0: -14, lz: 15, v: 3, h: 3.5, tam: 4, op: 0.12 });
  pesc.pose({ ...PEE, quadril: [-0.05 * k, 0, 0], peito: [-0.24 * k, 0.12, 0.04 * k], cabeca: [-0.08 * k, 0.28 * k, 0.12 * k] }); const b = pesc.boca(), f = pesc.frente();
  pesc.mao("r", b.clone().addScaledVector(f, 0.10).add(V3(-0.065, -0.082, 0)), V3(-1, -0.6, 0.3), V3(0.35, 0.92, 0), V3(0.8, -0.3, -0.5), k); pesc.mao("l", b.clone().add(V3(0.42 + ab * 0.09, -0.05, 0.34)), V3(1, -0.8, 0), V3(0.12 + ab * 0.25, 1, 0.1), V3(0, 0, 1), k); pesc.dedos(0.75, "r"); pesc.dedos(0.08, "l");
  { // até o peixe foge do cesto
    const d = t - 9.52, g = peixe.g; g.visible = d > 0 && d < 0.95; g.position.set(-0.5 + 2.0 * d, 0.45 + 4.1 * d - 4.9 * d * d, 0.8 + 1.0 * d); g.rotation.order = "YXZ"; g.rotation.set(-1.1 + d * 2.5, 1.15, Math.sin(t * 26) * 0.25); peixe.ca.rotation.y = Math.sin(t * 40) * 0.7; const w = jang.localToWorld(V3(1.35, 0, 1.72)); espirra(t, 10.42, w, 0.7); }
  pesc.dentes(k < 0.3); pesc.rosto({ nojo: k * 1.2, aperta: k * 0.75, sobrancelha_brava: k * 0.7, triste: k * 0.35, piscaE: k * 0.25, piscaD: k * 0.25 }); cam.fov = 32; cam.position.set(1.0, 1.5, 5.7 - u * 1.1); cam.lookAt(-0.06, 1.24, 0);
});
{ // conferência de anatomia (t >= 100, fora do filme): corpo inteiro e plano médio
  const D = new THREE.Scene(); D.background = new THREE.Color(0x6a7a88); D.add(new THREE.HemisphereLight(0xffffff, 0x887766, 1.2)); const l = new THREE.DirectionalLight(0xffecd0, 2.2); l.position.set(2, 3, 4); l.castShadow = true; l.shadow.normalBias = 0.01; l.shadow.mapSize.set(2048, 2048); D.add(l);
  plano(100, 200, D, (t) => { const i = Math.floor(t - 100), p = i % 2 ? pesc : kevin, pai = p.grupo.parent, pp = p.grupo.position.clone(), es = p.grupo.scale.x; D.add(p.grupo); p.grupo.position.set(0, 0, 0); p.grupo.scale.setScalar(1);
    p.pose({ ...PEE, ua_e: [0.5, -0.9, 0.15], fa_e: [0.35, 0.1, 0.9], ua_d: [-0.35, -1, 0], fa_d: [-0.15, -1, 0.35] }); p.dedos(0.2); p.rosto(i > 3 ? { boca: 0.8, arregalado: 1, sobrancelha_sobe: 1 } : {}); cam.fov = 30; if (i < 2) { cam.position.set(1, 1.2, 4.1); cam.lookAt(0, 0.92, 0); } else { cam.position.set(0.4, 1.4, 2.3); cam.lookAt(0, 1.35, 0); }
    D.userData.volta = () => { pai.add(p.grupo); p.grupo.position.copy(pp); p.grupo.scale.setScalar(es); }; }); PLANOS[PLANOS.length - 1].fimQ = () => D.userData.volta(); }
const FIM = 10.16;
window.__seek = async (t) => { const P = PLANOS.find((p) => t >= p.a && t < p.b) || PLANOS[PLANOS.length - 1]; P.f(t, (t - P.a) / (P.b - P.a)); { const mar = P.cena === M.cena, u = pos.fin.uniforms; r.toneMappingExposure = mar ? 0.68 : 0.9; u.quente.value = mar ? -0.012 : -0.004; u.sat.value = mar ? 1.14 : 1.06; u.sharp.value = mar ? 0.6 : 0.5; u.vin.value = mar ? 0.36 : 0.3; pos.bloom.strength = mar ? 0.12 : 0.2; } if (P.cena === M.cena) M.cena.getObjectByName("enche").intensity = t < 9.33 ? 2.5 : 0.7; desliza(t); cam.updateProjectionMatrix(); pos.render(P.cena, cam, t); P.fimQ?.(); };
document.getElementById("raiz").dataset.duration = FIM; window.__pronto = true;
