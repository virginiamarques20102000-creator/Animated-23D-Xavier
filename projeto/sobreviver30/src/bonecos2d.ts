// Personagens 2D do canal (contorno de tinta, olhos esbugalhados, captura de movimento) como SPRITES dentro da cena 3D PS1:
// cada personagem é desenhado num canvas próprio a cada quadro e vira uma placa que sempre encara a câmera, com sombra no chão.
import * as THREE from "three";
import { carregarMocap, desenhaBoneco } from "../../lobisomem/src/mocap";
import type { Boneco } from "../../lobisomem/src/mocap";
import type { Outfit } from "../../medieval2d/src/toon";
import type { Visual } from "./ps1";

export { carregarMocap };
const VWm = 1920, VHm = 1080; // tela do motor 2D
const OC = document.createElement("canvas"); OC.width = VWm; OC.height = VHm; const og = OC.getContext("2d")!;
const CAM2 = { x: 0, y: 0.91, z: -11.8, fov: 40 };
// recorte em volta do boneco (em pixels da tela 2D): largo o bastante para quem está deitado
const LADO = 760, X0 = VWm / 2 - LADO / 2, Y0 = 30;
type Spr = { cv: HTMLCanvasElement; g: CanvasRenderingContext2D; tex: THREE.CanvasTexture; spr: THREE.Sprite; sombra: THREE.Mesh };
const SPRS = new Map<string, Spr>();
const sombraMat = new THREE.MeshBasicMaterial({ color: "#000000", transparent: true, opacity: 0.35, depthWrite: false });
const novo = (): Spr => { const cv = document.createElement("canvas"); cv.width = 256; cv.height = 256; const g = cv.getContext("2d")!; const tex = new THREE.CanvasTexture(cv); tex.magFilter = THREE.NearestFilter; tex.minFilter = THREE.LinearFilter; tex.colorSpace = THREE.SRGBColorSpace;
  const spr = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, alphaTest: 0.08 })); spr.center.set(0.5, 0.06); const sombra = new THREE.Mesh(new THREE.CircleGeometry(0.42, 12), sombraMat); sombra.rotation.x = -Math.PI / 2; sombra.scale.set(1, 0.5, 1); return { cv, g, tex, spr, sombra }; };
/** visual do PS1 → roupa do boneco 2D (sempre olhudo, cada um com o seu rosto) */
const HAT: Record<string, string> = { capuz: "hood", chapeu: "cap", cabelo: "hair", touca: "bonnet", careca: "tonsure", veu: "veil", mitra: "mitre", coroa: "crown" };
export const roupa = (v: Visual, id: number): Outfit => { const mulher = v.cab === "veu" || v.cab === "touca";
  return { jacket: v.tunica, pants: mulher ? v.tunica : "#4a4038", boots: "#2a2018", dress: mulher ? v.tunica : undefined, hat: HAT[v.cab ?? "cabelo"], cap: v.corCab, hair: v.corCab ?? "#4a3a2a", beard: v.barba, skin: v.pele, belt: "#3a2a1a",
    build: (v.esc ?? 1) < 0.85 ? "kid" : (v.esc ?? 1) > 1.08 ? "stout" : undefined, cloak: v.manto, cara: { olhudo: true, olho: 1.0 + ((id * 0.37) % 0.45), sob: 0.8 + ((id * 0.53) % 1), sobI: ((id * 1.7) % 6) - 3 } as any } as Outfit; };
/** desenha o boneco e devolve o sprite posicionado no mundo 3D */
export const sprite2D = (chave: string, b: Omit<Boneco, "x" | "z"> & { wx: number; wy: number; wz: number }, cor: string) => { let s = SPRS.get(chave); if (!s) { s = novo(); SPRS.set(chave, s); }
  og.clearRect(0, 0, VWm, VHm); desenhaBoneco(og, CAM2 as any, { ...b, x: 0, z: 0, y: b.y ?? 0 } as Boneco);
  s.g.clearRect(0, 0, 256, 256); s.g.imageSmoothingEnabled = true; s.g.drawImage(OC, X0, Y0, LADO, LADO, 0, 0, 256, 256); s.tex.needsUpdate = true;
  // tamanho no mundo: o recorte de LADO px na distância da câmera 2D corresponde a ~3,6 m
  const k = 3.4; s.spr.scale.set(k, k, 1); s.spr.position.set(b.wx, b.wy - 0.06 * k * 0, b.wz); (s.spr.material as THREE.SpriteMaterial).color.set(cor);
  s.sombra.position.set(b.wx, b.wy + 0.02, b.wz); return s; };
