import { quadro, DUR } from "./filme";
import { VW, VH } from "../../src/videos/hitler/engine";
const raiz = document.getElementById("raiz")!; raiz.dataset.duration = String(DUR);
const cv = document.createElement("canvas"); cv.width = VW; cv.height = VH; raiz.appendChild(cv); const g = cv.getContext("2d")!;
let ultimo = 0;
(window as any).__hf = (window as any).__hf || { buildReady: {} };
(window as any).__hf.buildReady.cena = (async () => { await document.fonts.ready; quadro(g, ultimo); })();
window.addEventListener("hf-seek", (e: any) => { ultimo = e.detail.time; g.setTransform(1, 0, 0, 1, 0, 0); quadro(g, ultimo); });
