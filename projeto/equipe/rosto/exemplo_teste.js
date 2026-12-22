// TESTE do rosto low poly: 3 personagens em close (3 faixas), passando por todas as expressões (1,2 s cada).
import * as THREE from "three";
import { W, H, textoPixel, padraoLiso, clamp } from "/home/user/Animated-23D-Xavier/projeto/ps1b/src/motor.js";
import { criaBoneco } from "/home/user/Animated-23D-Xavier/projeto/ps1b/src/boneco.js";
import { criaRostoLowPoly, expressao, transicao, nuvemNoNariz } from "/home/user/Animated-23D-Xavier/projeto/equipe/rosto/rostolowpoly.js";

padraoLiso(true);
const LISTA = ["neutro", "fala", "nojo", "cheirando", "choque", "riso", "culpado", "dor_de_barriga", "alivio", "frio_tremendo", "desconfiado", "apaixonado", "chorando", "careta_meme", "bravo", "piscadinha", "sono", "fazendo_forca", "alivio_pos_pum"];
const D = 1.2, DUR = LISTA.length * D;
const RW = W / 2, RH = H / 2, FH = RH / 3;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true; r.autoClear = false;
const ov = document.getElementById("ov").getContext("2d");
const cena = new THREE.Scene();
cena.add(new THREE.HemisphereLight(0xfff4e8, 0x403028, 1.1));
const key = new THREE.DirectionalLight(0xfff0e0, 2.2); key.position.set(-2, 3, 4); cena.add(key);
const rim = new THREE.DirectionalLight(0xa0c0ff, 0.8); rim.position.set(3, 2, -3); cena.add(rim);

const P = [
  { nome: "SEU JUVENAL", fundo: 0xb8902a, bon: { pele: [200, 150, 112], camisa: 0x8a2030, seed: 11 },
    rosto: { pele: [204, 146, 108], cabelo: [120, 110, 100], penteado: "calvo", bigode: "bigodao", barba: 0.5, idade: 1, oculos: "quadrado", iris: [70, 90, 110], seed: 11, nariz: 1.25, orelhudo: true }, yaw: 0 },
  { nome: "TIA CLEIDE", fundo: 0x3aa090, bon: { pele: [150, 96, 66], camisa: 0xd06090, seed: 12 },
    rosto: { pele: [158, 102, 70], cabelo: [30, 20, 16], penteado: "cuia", coque: true, barba: 0, batom: "rgba(170,30,60,1)", cilios: true, iris: [60, 36, 20], seed: 12, sardas: true, largura: 0.95 }, yaw: 0.55 },
  { nome: "JEFFINHO", fundo: 0x6a4ab0, bon: { pele: [92, 60, 44], camisa: 0x20a040, seed: 13 },
    rosto: { pele: [98, 64, 46], cabelo: [18, 14, 12], penteado: "curto", bone: 0xe03020, boneLogo: 0xffe020, barba: 0.4, bigode: "fino", iris: [40, 26, 16], seed: 13, pinta: true, banguela: true, queixo: 1.3 }, yaw: -0.2 },
];
P.forEach((p, i) => {
  p.b = criaBoneco(p.bon); p.b.position.set(i * 3, 0, 0); cena.add(p.b);
  criaRostoLowPoly(p.b, p.rosto);
  p.cam = new THREE.PerspectiveCamera(30, RW / FH, 0.02, 50);
});
const _v = new THREE.Vector3();
window.__seek = async (t) => {
  const i = Math.min(LISTA.length - 1, Math.floor(t / D)), u = t - i * D;
  const nome = LISTA[i];
  ov.clearRect(0, 0, W, H);
  P.forEach((p, k) => {
    if (u < 0.15 && i > 0) transicao(p.b, LISTA[i - 1], nome, t, u / 0.15); else expressao(p.b, nome, t, 1);
    if (nome === "cheirando") nuvemNoNariz(cena, p.b, t, 1); else if (p.b.userData.RL.nuvem) nuvemNoNariz(cena, p.b, t, 0);
    p.b.updateMatrixWorld(true);
    p.b.userData.RL.cabeca.getWorldPosition(_v);
    const a = p.yaw + 0.12 * Math.sin(t * 0.5 + k);
    p.cam.position.set(_v.x + Math.sin(a) * 0.68, _v.y + 0.03, _v.z + Math.cos(a) * 0.68); p.cam.lookAt(_v.x, _v.y - 0.005, _v.z);
    const y0 = RH - FH * (k + 1);
    r.setViewport(0, y0, RW, FH); r.setScissor(0, y0, RW, FH); r.setScissorTest(true);
    r.setClearColor(p.fundo); r.clear(); r.render(cena, p.cam);
    textoPixel(ov, p.nome, 30, (k + 1) * (H / 3) - 70, 10, 4, "#ffffff", "left");
  });
  ov.fillStyle = "#000"; for (let k = 1; k < 3; k++) ov.fillRect(0, k * H / 3 - 4, W, 8);
  textoPixel(ov, nome.toUpperCase().replace(/_/g, " "), W / 2, 40, 14, 6, "#ffe030");
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
