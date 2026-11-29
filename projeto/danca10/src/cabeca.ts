// "The Dancing Plague of 1518" — versão de ~10 min. Cenários 3D (placas pré-renderizadas por plano) + personagens 2.5D.
import { Cam, VW, VH, P, Act, drawAct, drawLayer, drawSprite, Sprite, Layer, glow, caption, bigText, stamp, post, tint, weather, fire, clamp, lerp, smooth, easeIn, hash, puff, beam } from "../../medieval2d/src/engine";
import type { Outfit, FrontOpts } from "../../medieval2d/src/toon";
import { dinT, soco } from "../../src/videos/dinamica";
import { extensao, CamM } from "./placa";
import PAL from "../som/palavras.json";

export const OFF = 0.5;
type Pw = { w: string; s: number; e: number };
const FR: Pw[][] = []; { let cur: Pw[] = []; for (const p of PAL as Pw[]) { cur.push(p); if (/[.?!]$/.test(p.w)) { FR.push(cur); cur = []; } } if (cur.length) FR.push(cur); }
export const F = (i: number) => FR[i][0].s + OFF;
const norm = (s: string) => s.toLowerCase().replace(/[^a-z]/g, "");
export const W = (i: number, k: string, n = 0) => { const lst = FR[i].filter((p) => norm(p.w) === k); const p = lst[n] ?? FR[i][Math.floor(FR[i].length * 0.4)]; return p.s + OFF; };
export const FIM_VOZ = FR[FR.length - 1].slice(-1)[0].e + OFF, DUR = Math.ceil(FIM_VOZ + 5);
