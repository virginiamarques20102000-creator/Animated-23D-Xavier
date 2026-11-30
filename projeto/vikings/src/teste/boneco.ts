import { carregarMocap, desenhaBoneco, carregarBichos, desenhaAnimais, comContorno, Boneco } from "../mocap";
import type { Outfit } from "../../../medieval2d/src/toon";
const O = (o: Partial<Outfit>): Outfit => ({ jacket: "#5a4a3a", pants: "#3a3028", boots: "#2a2018", ...o } as Outfit);
const VK = O({ jacket: "#5a1a1a", pants: "#2a2020", hat: "gjermundbu", cap: "#7a828c", mane: "#141010", beard: "#141010", braid: true, fur: "#8a8a8a", shield: "#141414", shieldB: "#e8c040", shieldP: 4, belt: "#3a2a1a" });
const RU = O({ jacket: "#2a3a6a", hat: "spangen", cap: "#8a929c", mane: "#c0501e", beard: "#c0501e", beardLong: true, shield: "#e8dcc0", shieldB: "#8a1a1a", shieldP: 1, cara: { cicatriz: 1 } });
const EN = O({ jacket: "#3e5a44", hat: "nasal", cap: "#8a929c", moustache: "#4a3020", shield: "#2a3a7a", shieldB: "#e8c040", shieldP: 0, belt: "#4a3020" });
const MO = O({ jacket: "#2a2420", dress: "#2a2420", hat: "hood", cap: "#2a2420", belt: "#e8dcc0" });
const KI = O({ jacket: "#1e6a6a", hat: "crown", hair: "#8a5a2a", beard: "#8a5a2a", fur: "#e8e0d0", cloak: "#7a1a2a" });
(window as any).foto = async (t: number) => {
  await carregarMocap(); await carregarBichos();
  const cv = document.getElementById("c") as HTMLCanvasElement, g = cv.getContext("2d")!; g.fillStyle = "#8aa0b8"; g.fillRect(0, 0, 1920, 1080); g.fillStyle = "#5a7a3a"; g.fillRect(0, 560, 1920, 520);
  const cam = { x: 0, y: 1.4, z: -7, fov: 50, shift: 0 };
  const A = desenhaAnimais([{ tipo: "Horse", id: 1, x: 4.6, z: 4, giro: Math.PI / 2, clip: "Run", t }, { tipo: "Sheep", id: 2, x: -5.5, z: 6, giro: 0.6, clip: "Idle", t }], cam); comContorno(g, A, 3);
  const L: Boneco[] = [
    { o: VK, id: 11, x: -4.2, z: 2, giro: Math.PI / 2, clip: "Sword_Regular_Combo", t, arma: "sword", escudo: true, expr: "shout" },
    { o: EN, id: 21, x: -2.9, z: 2, giro: -Math.PI / 2, clip: "Sword_Block", t, arma: "sword", escudo: true, expr: "fear" },
    { o: RU, id: 12, x: -1.2, z: 2, giro: 0.4, clip: "TreeChopping_Loop", t, arma: "axe", expr: "stern" },
    { o: EN, id: 22, x: 0.4, z: 2, giro: -0.3, clip: "Death01", t: t % 3, loop: false, expr: "pained" },
    { o: VK, id: 13, x: 1.8, z: 2, giro: 0.8, clip: "OverhandThrow", t, arma: "torch", expr: "shout" },
    { o: MO, id: 31, x: -2.0, z: 5, giro: 0, clip: "Walk_Loop", t, expr: "sad" },
    { o: KI, id: 41, x: 0, z: 5.5, giro: -0.5, clip: "Idle_Talking_Loop", t, arma: "sword", expr: "stern" },
    { o: EN, id: 23, x: 2.0, z: 5, giro: Math.PI / 2, clip: "Pistol_Aim_Neutral", t, armaE: "bow", arco: 0.9, expr: "stern" },
    { o: RU, id: 14, x: 4.6, z: 4.05, giro: Math.PI / 2, clip: "Driving_Loop", t, expr: "shout", y: 1.05 },
  ];
  L.sort((a, b) => b.z - a.z).forEach((b) => desenhaBoneco(g, cam, b));
  return true;
};
