import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
const raiz = document.getElementById("raiz")!; raiz.dataset.duration = "1";
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(1920, 1080, false); raiz.appendChild(R.domElement);
R.toneMapping = THREE.ACESFilmicToneMapping; R.outputColorSpace = THREE.SRGBColorSpace; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
const cena = new THREE.Scene(), L = new GLTFLoader();
const peca = async (n: string) => (await L.loadAsync(`assets/mvk/${n}.gltf`)).scene;
async function montar() {
  const hdr = await new HDRLoader().loadAsync("assets/hdr/kloofendal_48d_partly_cloudy_puresky.hdr"); hdr.mapping = THREE.EquirectangularReflectionMapping; cena.background = hdr; cena.environment = hdr;
  const sol = new THREE.DirectionalLight("#fff1dc", 3); sol.position.set(-10, 15, 10); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15 }); cena.add(sol);
  const nomes = ["Roof_RoundTiles_6x8", "Roof_Front_Brick6", "Wall_Plaster_WoodGrid", "Corner_Exterior_Wood", "Floor_UnevenBrick"];
  const [roof, front, wall, corner, floor] = await Promise.all(nomes.map(peca));
  // casa 3 módulos (6 m) de largura x 4 (8 m) de fundo, 2 andares, telhado por cima
  const casa = new THREE.Group(); cena.add(casa);
  for (let f = 0; f < 2; f++) for (let i = 0; i < 3; i++) { const w = wall.clone(); w.position.set(-2 + i * 2, f * 3, 4); casa.add(w); const b = wall.clone(); b.position.set(-2 + i * 2, f * 3, -4); b.rotation.y = Math.PI; casa.add(b); }
  for (let f = 0; f < 2; f++) for (let i = 0; i < 4; i++) { const w = wall.clone(); w.position.set(3, f * 3, -3 + i * 2); w.rotation.y = Math.PI / 2; casa.add(w); const b = wall.clone(); b.position.set(-3, f * 3, -3 + i * 2); b.rotation.y = -Math.PI / 2; casa.add(b); }
  const r = roof.clone(); r.position.set(0, 6, 0); casa.add(r); const fr = front.clone(); fr.position.set(0, 6, 4); casa.add(fr);
  for (let i = -6; i <= 6; i += 2) for (let j = -4; j <= 10; j += 2) { const fl = floor.clone(); fl.position.set(i, 0, j); cena.add(fl); }
  const r2 = roof.clone(); r2.position.set(10, 0, 0); cena.add(r2); const ax = new THREE.AxesHelper(5); ax.position.set(10, 0.1, 0); cena.add(ax);
  cena.traverse((o: any) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
  const cam = new THREE.PerspectiveCamera(50, 16 / 9, 0.1, 500); cam.position.set(4, 5, 18); cam.lookAt(3, 3, 0);
  R.render(cena, cam);
}
(window as any).__hf = { buildReady: { cena: montar() } };
