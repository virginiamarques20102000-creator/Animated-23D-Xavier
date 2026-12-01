import { fotografar } from "../placa";
const junta = async (a: string, b: string) => { const im = (s: string) => new Promise<HTMLImageElement>((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = s; }); const [x, y] = await Promise.all([im(a), im(b)]);
  const c = document.createElement("canvas"); c.width = 960; c.height = Math.round(960 * x.height / x.width); const g = c.getContext("2d")!; g.drawImage(x, 0, 0, c.width, c.height); g.drawImage(y, 0, 0, c.width, c.height); return c.toDataURL("image/jpeg", 0.85); };
(window as any).foto = async (id: string, z: number, d: number, y: number) => { const r = await fotografar(id, { x: 0, y, z: z - d, fov: 46 }, z); return await junta(r.fundo, r.frente); };
(window as any).__ok = true;
