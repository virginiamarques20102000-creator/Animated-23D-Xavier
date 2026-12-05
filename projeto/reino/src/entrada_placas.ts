import { PLACAS } from "./filme";
import { fotografar } from "./placa";
(window as any).PLACAS = PLACAS;
(window as any).placa = async (i: number) => { const p = PLACAS[i]; if (!p.set) return null; return await fotografar(p.set, p.cam, p.zs); };
(window as any).__hf = { buildReady: { cena: Promise.resolve() } };
