import { fotografar } from "../placa";
(window as any).foto = async (id: string, z: number, d: number, y: number) => await fotografar(id, { x: 0, y, z: z - d, fov: 46 }, z);
(window as any).__ok = true;
