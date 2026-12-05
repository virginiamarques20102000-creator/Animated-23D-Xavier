// "30 dias num reino medieval dominado pelos mortos" — narração em português (Kokoro pm_santa). Cenários 3D medievais (placas pré-renderizadas por plano) + o sobrevivente 2.5D com captura de movimento, zumbis únicos.
import { Cam, VW, VH, P, Act, drawAct, drawLayer, drawSprite, Sprite, Layer, glow, caption, bigText, stamp, post, tint, weather, fire, clamp, lerp, smooth, easeIn, easeOut, hash, puff, beam, smokeCol, boom, mixc, rng } from "../../medieval2d/src/engine";
import type { Outfit, FrontOpts } from "../../medieval2d/src/toon";
import { INK } from "../../medieval2d/src/toon";
import FALAS_J from "../som/falas.json";
import { dinT, soco } from "../../src/videos/dinamica";
import { extensao, CamM } from "./placa";
import { ehNoite } from "./reino";
import { carregarMocap, carregarBichos, desenhaBoneco, desenhaAnimais, comContorno, ehLoop, LOCO, velPasso, duracao } from "./mocap";
import type { Boneco, Arma, Animal } from "./mocap";
import PAL from "../som/palavras.json";

export const OFF = 0.5;
type Pw = { w: string; s: number; e: number };
const FR: Pw[][] = []; { let cur: Pw[] = []; for (const p of PAL as Pw[]) { cur.push(p); if (/[.?!]$/.test(p.w)) { FR.push(cur); cur = []; } } if (cur.length) FR.push(cur); }
export const F = (i: number) => FR[i][0].s + OFF;
const norm = (s: string) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z]/g, "");
export const W = (i: number, k: string, n = 0) => { const lst = FR[i].filter((p) => norm(p.w) === k); if (!lst.length) throw new Error(`palavra "${k}" não está na frase ${i}`); return lst[Math.min(n, lst.length - 1)].s + OFF; };
export const FIMF = (i: number) => FR[i][FR[i].length - 1].e + OFF;
export const NFR = FR.length;
export const PALS = (i: number) => FR[i].map((p) => ({ w: norm(p.w), s: p.s + OFF }));
export const FIM_VOZ = FR[FR.length - 1].slice(-1)[0].e + OFF, DUR = Math.ceil(FIM_VOZ + 5);
