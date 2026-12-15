import * as THREE from "three";
import { W, H, ceu } from "./motor.js";
import { criaBoneco, aplica, pose } from "./boneco.js";
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setSize(W, H, false); r.shadowMap.enabled = true; r.toneMapping = THREE.ACESFilmicToneMapping;
const cena = new THREE.Scene(); cena.fog = new THREE.Fog(0x401810, 10, 60);
cena.add(ceu([[0, "#1a0808"], [0.35, "#6a1a0a"], [0.5, "#e0641a"], [0.56, "#ffb040"], [1, "#2a1008"]], 3));
cena.add(new THREE.HemisphereLight(0xffa070, 0x201018, 1.0));
const d = new THREE.DirectionalLight(0xffc090, 2.2); d.position.set(3, 4, 5); d.castShadow = true; cena.add(d);
const b = criaBoneco({ seed: 4, camisa: 0x2e3a4e, mangaLonga: true });
cena.add(b); aplica(b, pose({ px: 0.05 }));
const b2 = criaBoneco({ seed: 9, pele: [210, 200, 190], camisa: 0x111111, calca: 0x111111, boca: "sorriso", barba: false, bone: 0x101010 });
b2.position.set(0.9, 0, -0.6); b2.userData.J.matRosto.map = b2.userData.J.rostos.vidrado; cena.add(b2); aplica(b2, pose({}));
const chao = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshLambertMaterial({ color: 0x5a2a18 })); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
const cam = new THREE.PerspectiveCamera(40, W / H, 0.05, 900);
window.__seek = async (t) => {
  if (t < 1) { cam.position.set(0.35, 1.72, 0.9); cam.lookAt(0, 1.62, 0); }
  else { cam.position.set(1.2, 1.3, 4.2); cam.lookAt(0.4, 1.0, 0); }
  r.render(cena, cam);
};
document.getElementById("raiz").dataset.duration = 2;
window.__pronto = true;
