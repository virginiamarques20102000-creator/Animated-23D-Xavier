// Fotografa o cenário 3D de um plano em duas camadas: FUNDO (o que está além do assunto, com o céu) e FRENTE
// (o que está entre a câmera e o assunto, fundo transparente). Câmera reta como no motor 2.5D (sem giro),
// com margem de 30 % para os movimentos de câmera do plano.
import * as THREE from "three";
import { cenario, ceu, ehNoite, liberar, ceuFumaca } from "./vulcao";
export type CamM = { x: number; y: number; z: number; fov: number; shift?: number };
export const MARGEM = 1.3, MARGEM_V = 1.75, PW = Math.round(1920 * MARGEM), PH = Math.round(1080 * MARGEM_V);
/** extensão (em metros) da placa colocada como plano na profundidade zp */
export const extensao = (c: CamM, zp: number) => { const d = zp - c.z, t = Math.tan((c.fov * Math.PI) / 360), hw = d * t * MARGEM, hh = d * t * MARGEM_V * (1080 / 1920), f = 960 / t, yc = c.y + ((c.shift ?? 0) * d) / f; return { x0: c.x - hw, x1: c.x + hw, y0: yc - hh, y1: yc + hh }; };
let R: THREE.WebGLRenderer | null = null;
export const fotografar = async (setId: string, c: CamM, zs: number) => {
  if (!R) { R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); R.setPixelRatio(1); R.setSize(PW, PH, false); R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; }
  const C = await cenario(setId), sky = await ceu(C.ceu);
  const cena = new THREE.Scene(); cena.add(C.grupo); cena.environment = sky; cena.environmentIntensity = C.amb;
  R.toneMappingExposure = C.exposicao ?? (ehNoite(setId) ? 1.15 : 1.0);
  if (C.neblina) cena.fog = new THREE.Fog(C.neblina[0], C.neblina[1], C.neblina[2]);
  const sol = new THREE.DirectionalLight(C.corSol, C.forca); sol.position.set(c.x + C.sol[0], C.sol[1], -(zs + C.sol[2])); sol.target.position.set(c.x, 0, -zs); cena.add(sol, sol.target);
  sol.castShadow = true; sol.shadow.mapSize.set(3072, 3072); Object.assign(sol.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 120 }); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.03;
  cena.add(new THREE.HemisphereLight("#8a7470", "#ff6a2a", 0.45));
  const luzes = [...(C.luzes ?? [])].sort((a, b) => Math.hypot(a[0] - c.x, a[2] - zs) - Math.hypot(b[0] - c.x, b[2] - zs)).slice(0, 8);
  for (const [lx, ly, lz, lc, li, ld] of luzes) { const p = new THREE.PointLight(lc, li, ld, 1.6); p.position.set(lx, ly, -lz); cena.add(p); }
  if (ehNoite(setId)) { const p = new THREE.PointLight("#ffa850", 40, 22, 1.5); p.position.set(c.x + 1.5, 3.2, -(zs - 1.5)); cena.add(p); }
  if (C.interior) { const p = new THREE.PointLight("#ffb060", 14, 14, 1.7); p.position.set(c.x, 3.2, -(zs - 1)); cena.add(p); }
  const vf = (2 * Math.atan(Math.tan((c.fov * Math.PI) / 360) * MARGEM_V * (1080 / 1920)) * 180) / Math.PI;
  const cam = new THREE.PerspectiveCamera(vf, PW / PH, 0.1, 2000); cam.position.set(c.x, c.y, -c.z); cam.setViewOffset(PW, PH, 0, -(c.shift ?? 0), PW, PH);
  const d = zs - c.z, corte = Math.max(0.3, d - 0.35);
  // fundo: com céu, só o que está depois do assunto
  cena.background = C.interior ? new THREE.Color("#1a1410") : ceuFumaca(setId.split("@")[1] ?? "brasa"); cam.near = corte; cam.far = 2000; cam.updateProjectionMatrix();
  R.setClearColor(0x000000, 1); R.render(cena, cam); const fundo = R.domElement.toDataURL("image/jpeg", 0.9);
  // máscara da lava (só o fundo): lava branca, o resto preto — o vídeo anima a lava por cima da placa
  let mascara: string | null = null; const lavas: THREE.Mesh[] = []; C.grupo.traverse((o: any) => { if (o.isMesh && o.userData.lava) lavas.push(o); });
  if (lavas.length) { const salvo = new Map<any, any>(), preto = new THREE.MeshBasicMaterial({ color: 0x000000 }), branco = new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }); const fog = cena.fog, bg = cena.background;
    C.grupo.traverse((o: any) => { if (o.isMesh) { salvo.set(o, o.material); o.material = o.userData.lava ? branco : preto; } }); cena.fog = null; cena.background = new THREE.Color(0x000000);
    R.render(cena, cam); mascara = R.domElement.toDataURL("image/jpeg", 0.85); salvo.forEach((m, o) => (o.material = m)); cena.fog = fog; cena.background = bg; }
  // frente: sem céu, só o que está entre a câmera e o assunto
  cena.background = null; cena.fog = null; cam.near = 0.1; cam.far = corte; cam.updateProjectionMatrix();
  R.setClearColor(0x000000, 0); R.render(cena, cam); const frente = R.domElement.toDataURL("image/png");
  cena.remove(C.grupo); liberar(setId); R.renderLists.dispose();
  return { fundo, frente, mascara };
};
