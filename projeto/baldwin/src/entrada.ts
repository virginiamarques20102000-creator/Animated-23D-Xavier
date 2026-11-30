import { quadro, preparar, DUR, MEIOS, PLACAS, INFO } from "./filme";
import { VW, VH } from "../../medieval2d/src/engine";
const raiz = document.getElementById("raiz")!; raiz.dataset.duration = String(DUR); (window as any).MEIOS = MEIOS; (window as any).INFO = INFO; (window as any).PLACAS = PLACAS;
const cv = document.createElement("canvas"); cv.width = VW; cv.height = VH; raiz.appendChild(cv); const g = cv.getContext("2d")!;
(window as any).__seek = async (t: number) => { await preparar(t); g.setTransform(1, 0, 0, 1, 0, 0); quadro(g, t); };
(window as any).__hf = { buildReady: { cena: (async () => { await document.fonts.ready; await (window as any).__seek(0); })() } };
