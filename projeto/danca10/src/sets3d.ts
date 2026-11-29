// Cenários 3D medievais montados com as peças do Medieval Village MegaKit (Quaternius, CC0), céus HDRI e plantas do
// Poly Haven (CC0). Coordenadas do motor 2.5D: x direita, y cima, z para longe da câmera (no three: z = -z).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";

const L = new GLTFLoader();
const PECAS = new Map<string, Promise<THREE.Object3D>>();
const peca = (n: string) => { let p = PECAS.get(n); if (!p) { p = L.loadAsync(`assets/mvk/${n}.gltf`).then((g) => g.scene); PECAS.set(n, p); } return p; };
const NAT = new Map<string, Promise<THREE.Object3D>>();
const natureza = (n: string) => { let p = NAT.get(n); if (!p) { p = L.loadAsync(`assets/ph/${n}/1k/${n}_1k.gltf`).then((g) => g.scene); NAT.set(n, p); } return p; };
const HDR = new Map<string, Promise<THREE.Texture>>();
export const ceu = (n: string) => { let p = HDR.get(n); if (!p) { p = new HDRLoader().loadAsync(`assets/hdr/${n}.hdr`).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; }); HDR.set(n, p); } return p; };

const rnd = (s: number) => () => ((s = (s * 16807 + 11) % 2147483647) / 2147483647);
const W3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, -z);
/** coloca uma cópia da peça no grupo, em coordenadas do motor (z para longe), girada em y */
const por = async (g: THREE.Object3D, n: string, x: number, y: number, z: number, ry = 0, s = 1) => { const o = (await peca(n)).clone(); o.position.copy(W3(x, y, z)); o.rotation.y = ry; o.scale.setScalar(s); g.add(o); return o; };

// ---------------- casa modular ----------------
export type Casa = { x: number; z: number; giro?: number; larg: 2 | 3 | 4; fundo: 3 | 4 | 5 | 6 | 7; andares: number; base?: "tijolo" | "reboco"; seed?: number; sacada?: boolean; chamine?: boolean; trepadeira?: boolean; porta?: boolean; fechada?: boolean };
const TELHADO: Record<string, string> = { "4x6": "Roof_RoundTiles_4x6", "4x8": "Roof_RoundTiles_4x8", "4x4": "Roof_RoundTiles_4x4", "6x6": "Roof_RoundTiles_6x6", "6x8": "Roof_RoundTiles_6x8", "6x10": "Roof_RoundTiles_6x10", "6x12": "Roof_RoundTiles_6x12", "6x14": "Roof_RoundTiles_6x14", "8x8": "Roof_RoundTiles_8x8", "8x10": "Roof_RoundTiles_8x10", "8x12": "Roof_RoundTiles_8x12", "8x14": "Roof_RoundTiles_8x14" };
export const casa = async (pai: THREE.Object3D, c: Casa) => {
  const g = new THREE.Group(); g.position.copy(W3(c.x, 0, c.z)); g.rotation.y = c.giro ?? 0; pai.add(g);
  const r = rnd((c.seed ?? 1) * 97 + 13), W = c.larg * 2, D = c.fundo * 2, H = 3;
  const lado = async (n: number, f: number, px: (i: number) => [number, number, number], ry: number, frente: boolean) => {
    for (let i = 0; i < n; i++) {
      const [x, , z] = px(i), y = f * H, chao = f === 0;
      const tij = chao && (c.base ?? "tijolo") === "tijolo", fam = tij ? "UnevenBrick" : "Plaster";
      let nome = `Wall_${fam}_Straight`, jan: string | null = null;
      if (frente && chao && c.porta !== false && i === Math.floor(n / 2)) { nome = `Wall_${fam}_Door_Round`; }
      else if (!c.fechada && (frente || r() < 0.5) && (f > 0 || r() < 0.6)) { const tipo = r() < 0.5 ? "Wide_Round" : r() < 0.5 ? "Wide_Flat" : "Thin_Round"; nome = `Wall_${fam}_Window_${tipo}`; jan = tipo; }
      if (!tij && !jan && nome.endsWith("Straight") && r() < 0.35) nome = "Wall_Plaster_Straight_Base";
      const o = (await peca(nome)).clone(); o.position.set(x, y, z); o.rotation.y = ry; g.add(o);
      if (nome.includes("Door")) { const d = (await peca(r() < 0.5 ? "Door_1_Round" : "Door_2_Round")).clone(); d.position.set(x - 0.5 * Math.cos(ry), y, z + 0.5 * Math.sin(ry)); d.rotation.y = ry; d.position.add(new THREE.Vector3(Math.sin(ry), 0, Math.cos(ry)).multiplyScalar(-0.05)); g.add(d); }
      if (jan) { const w = (await peca(`Window_${jan}1`)).clone(); w.position.set(x, y, z); w.rotation.y = ry; g.add(w);
        if (jan.startsWith("Wide") && r() < 0.7) { const s = (await peca(`WindowShutters_${jan}_${r() < 0.6 ? "Open" : "Closed"}`)).clone(); s.position.set(x, y, z); s.rotation.y = ry; g.add(s); } }
      if (c.trepadeira && r() < 0.18 && f > 0) { const v = (await peca(`Prop_Vine${[1, 2, 4, 5][Math.floor(r() * 4)]}`)).clone(); v.position.set(x, y + 3, z); v.rotation.y = ry; v.position.add(new THREE.Vector3(Math.sin(ry), 0, Math.cos(ry)).multiplyScalar(0.12)); g.add(v); }
    }
  };
  for (let f = 0; f < c.andares; f++) {
    await lado(c.larg, f, (i) => [-W / 2 + 1 + i * 2, 0, D / 2], 0, true);
    await lado(c.larg, f, (i) => [W / 2 - 1 - i * 2, 0, -D / 2], Math.PI, false);
    await lado(c.fundo, f, (i) => [W / 2, 0, D / 2 - 1 - i * 2], Math.PI / 2, false);
    await lado(c.fundo, f, (i) => [-W / 2, 0, -D / 2 + 1 + i * 2], -Math.PI / 2, false);
    for (const [x, z] of [[-W / 2, D / 2], [W / 2, D / 2], [W / 2, -D / 2], [-W / 2, -D / 2]]) { const k = (await peca(f === 0 && (c.base ?? "tijolo") === "tijolo" ? "Corner_Exterior_Brick" : "Corner_Exterior_Wood")).clone(); k.position.set(x, f * H, z); k.rotation.y = Math.atan2(x, z) - Math.PI / 4; g.add(k); }
  }
  const topo = c.andares * H, tk = `${W}x${Math.min(14, D)}`;
  if (TELHADO[tk]) { const t = (await peca(TELHADO[tk])).clone(); t.position.set(0, topo, 0); if (D > 14) t.scale.z = D / 14; g.add(t); }
  for (const s of [1, -1]) { const fr = (await peca(`Roof_Front_Brick${W}`)).clone(); fr.position.set(0, topo, s * D / 2); fr.rotation.y = s > 0 ? 0 : Math.PI; g.add(fr); }
  if (c.sacada && c.andares > 1) for (let i = 0; i < c.larg; i++) { const b = (await peca("Balcony_Simple_Straight")).clone(); b.position.set(-W / 2 + 1 + i * 2, H, D / 2 - 0.9); g.add(b); }
  if (c.chamine !== false && r() < 0.7) { const ch = (await peca("Prop_Chimney")).clone(); ch.position.set(W * 0.22, topo + 1.0, -D * 0.2); g.add(ch); }
  return g;
};
const chao = async (g: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, tipo = "Floor_UnevenBrick") => { for (let x = x0 + 1; x < x1; x += 2) for (let z = z0 + 1; z < z1; z += 2) await por(g, tipo, x, 0, z); };
const plano = (g: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, cor: string, y = -0.02, ruido = 0.25) => {
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d")!; x.fillStyle = cor; x.fillRect(0, 0, 256, 256); const r = rnd(5);
  for (let i = 0; i < 2500; i++) { x.fillStyle = `rgba(${r() > 0.5 ? "255,255,220" : "20,30,10"},${ruido * r() * 0.5})`; x.fillRect(r() * 256, r() * 256, 2 + r() * 5, 2 + r() * 5); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set((x1 - x0) / 6, (z1 - z0) / 6); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 })); m.rotation.x = -Math.PI / 2; m.position.copy(W3((x0 + x1) / 2, y, (z0 + z1) / 2)); g.add(m); return m;
};
const arvore = async (g: THREE.Object3D, n: string, x: number, z: number, s = 1, ry = 0) => { const o = (await natureza(n)).clone(); o.position.copy(W3(x, 0, z)); o.scale.setScalar(s); o.rotation.y = ry; g.add(o); return o; };
// torre da catedral: tijolo empilhado, arcos, telhado de torre bem alto
const torre = async (g: THREE.Object3D, x: number, z: number, andares = 9, larg = 3, esc = 1) => {
  const t = new THREE.Group(); t.position.copy(W3(x, 0, z)); t.scale.setScalar(esc); g.add(t); const W = larg * 2;
  for (let f = 0; f < andares; f++) for (const [ry, px, pz, n] of [[0, 0, W / 2, larg], [Math.PI, 0, -W / 2, larg], [Math.PI / 2, W / 2, 0, larg], [-Math.PI / 2, -W / 2, 0, larg]] as [number, number, number, number][])
    for (let i = 0; i < n; i++) { const off = -W / 2 + 1 + i * 2, nome = f === 0 && i === 1 && ry === 0 ? "Wall_UnevenBrick_Door_Round" : f % 3 === 2 ? "Wall_UnevenBrick_Window_Thin_Round" : "Wall_UnevenBrick_Straight";
      const o = (await peca(nome)).clone(); o.rotation.y = ry; o.position.set(px + (ry === 0 ? off : ry === Math.PI ? -off : 0), f * 3, pz + (Math.abs(ry) === Math.PI / 2 ? (ry > 0 ? -off : off) : 0)); t.add(o); }
  const r = (await peca("Roof_Tower_RoundTiles")).clone(); r.position.set(0, andares * 3, 0); r.scale.set(W / 5.6, 2.6, W / 5.4); t.add(r);
};
const caixas = async (g: THREE.Object3D, x: number, z: number, n: number, seed: number) => { const r = rnd(seed); for (let i = 0; i < n; i++) await por(g, "Prop_Crate", x + (r() - 0.5) * 2, 0, z + (r() - 0.5) * 1.5, r() * 6, 0.7 + r() * 0.3); };

// ---------------- os cenários ----------------
export type Cenario = { grupo: THREE.Group; ceu: string; sol: [number, number, number]; corSol: string; forca: number; amb: number; neblina?: [string, number, number]; exposicao?: number; interior?: boolean };
const CACHE = new Map<string, Promise<Cenario>>();
export const cenario = (id: string) => { let p = CACHE.get(id); if (!p) { p = construir(id); CACHE.set(id, p); } return p; };
const construir = async (id: string): Promise<Cenario> => {
  const g = new THREE.Group(), [base, v = ""] = id.split(":");
  const noite = v === "noite", tarde = v === "tarde", nublado = v === "nublado";
  const luz = { ceu: noite ? "qwantani_night_puresky" : tarde ? "qwantani_dusk_2_puresky" : nublado ? "kloofendal_overcast_puresky" : v === "quente" ? "qwantani_late_afternoon_puresky" : "kloofendal_48d_partly_cloudy_puresky",
    sol: (tarde ? [-18, 6, 10] : noite ? [10, 20, 5] : [-12, 22, 8]) as [number, number, number], corSol: noite ? "#7a8ac8" : tarde ? "#ffb070" : v === "quente" ? "#ffe0a8" : "#fff1dc", forca: noite ? 0.6 : tarde ? 2.4 : nublado ? 1.0 : 3.0, amb: noite ? 0.25 : nublado ? 0.9 : 0.75 };
  const C: Cenario = { grupo: g, ...luz, neblina: noite ? ["#0a0e1c", 25, 120] : tarde ? ["#e8a878", 40, 220] : ["#c8d6e6", 50, 260] };
  switch (base) {
    case "rua": { // rua estreita de casas enxaimel; a casa da Troffea fecha a rua, de frente para a câmera
      await chao(g, -4, 4, -16, 24);
      for (let i = 0; i < 6; i++) { const z = -12 + i * 6.3; await casa(g, { x: -7, z, giro: Math.PI / 2, larg: 3, fundo: 4, andares: 2 + ((i * 7) % 3 === 0 ? 1 : 0) + (i === 4 ? 1 : 0), seed: i + 1, sacada: i % 2 === 0, trepadeira: true, base: i % 2 ? "reboco" : "tijolo" });
        await casa(g, { x: 7, z: z + 2.4, giro: -Math.PI / 2, larg: 3, fundo: 4, andares: 2 + (i % 2), seed: i + 11, sacada: i % 2 === 1, trepadeira: true, base: i % 2 ? "tijolo" : "reboco" }); }
      await casa(g, { x: 0, z: 21.5, larg: 3, fundo: 4, andares: 3, seed: 30, sacada: true, trepadeira: true, base: "tijolo" });
      await torre(g, 9, 60, 11, 3, 1.2); await caixas(g, -3, 8, 3, 4); await caixas(g, 3.2, 13, 2, 9);
      break; }
    case "praca": { // praça do mercado: casas em volta, torre da catedral ao fundo, bancas (caixotes); palco opcional
      await chao(g, -16, 16, -16, 30);
      for (let i = 0; i < 5; i++) await casa(g, { x: -12 + i * 6.2, z: 28, larg: 3, fundo: 4, andares: 2 + (i % 2), seed: 40 + i, sacada: i % 2 === 0, trepadeira: true, base: i % 2 ? "reboco" : "tijolo" });
      for (let i = 0; i < 3; i++) { await casa(g, { x: -19, z: 4 + i * 8.4, giro: Math.PI / 2, larg: 3, fundo: 4, andares: 2 + (i % 2), seed: 50 + i, trepadeira: true }); await casa(g, { x: 19, z: 4 + i * 8.4, giro: -Math.PI / 2, larg: 3, fundo: 4, andares: 3 - (i % 2), seed: 60 + i, trepadeira: true, sacada: true }); }
      await torre(g, -4, 52, 13, 3, 1.3);
      await caixas(g, -9, 18, 5, 3); await caixas(g, 10, 17, 4, 8); await caixas(g, -12, 9, 3, 12);
      if (v === "palco" || v === "palco_tarde") { for (let x = -4; x < 4; x += 2) for (let zz = 10; zz < 14; zz += 2) await por(g, "Floor_WoodDark", x + 1, 0.92, zz + 1);
        for (const x of [-4, 4]) for (const zz of [10, 14]) await por(g, "Prop_Support", x, -1.2, zz, x < 0 ? Math.PI / 2 : -Math.PI / 2, 0.9);
        const borda = new THREE.Mesh(new THREE.BoxGeometry(8.2, 0.92, 0.2), new THREE.MeshStandardMaterial({ color: "#6a4428", roughness: 0.9 })); borda.position.copy(W3(0, 0.46, 9.95)); g.add(borda); }
      if (v === "palco_tarde") Object.assign(C, { ceu: "qwantani_dusk_2_puresky", sol: [-18, 6, 10], corSol: "#ffb070", forca: 2.4 });
      break; }
    case "catedral": { await chao(g, -14, 14, -14, 26); await torre(g, 0, 22, 14, 4, 1.4);
      for (let i = 0; i < 2; i++) { await casa(g, { x: -12 - i * 7, z: 14, larg: 3, fundo: 4, andares: 3, seed: 70 + i, trepadeira: true }); await casa(g, { x: 12 + i * 7, z: 14, larg: 3, fundo: 4, andares: 2 + i, seed: 72 + i, sacada: true }); }
      break; }
    case "cidade": { // panorama: dezenas de casas, o rio na frente, a catedral no meio
      plano(g, -120, 120, -80, 6, "#4a6a34"); const agua = new THREE.Mesh(new THREE.PlaneGeometry(240, 10), new THREE.MeshStandardMaterial({ color: noite ? "#0a1020" : "#3a6a96", roughness: 0.08, metalness: 0.2 })); agua.rotation.x = -Math.PI / 2; agua.position.copy(W3(0, 0.02, 11)); g.add(agua);
      plano(g, -120, 120, 16, 140, "#6a6a5a", -0.02, 0.15); const r = rnd(3);
      for (let j = 0; j < 4; j++) for (let i = 0; i < 9; i++) { const x = -48 + i * 11 + (r() - 0.5) * 2, zz = 22 + j * 13; if (Math.abs(x) < 9 && j < 3) continue; await casa(g, { x, z: zz, giro: (r() - 0.5) * 0.3, larg: r() < 0.5 ? 3 : 4, fundo: 4, andares: 2 + Math.floor(r() * 2), seed: 100 + i + j * 10, chamine: true }); }
      await torre(g, -14, 46, 11, 4, 1.3);
      for (let i = 0; i < 16; i++) await por(g, "Wall_UnevenBrick_Straight", -16 + i * 2, 0, 17.5, 0, 1);
      break; }
    case "campo": { plano(g, -150, 150, -40, 200, nublado ? "#5a6a3e" : "#6a7a3e"); const r = rnd(7);
      for (let i = 0; i < 26; i++) await arvore(g, r() < 0.6 ? "fir_sapling_medium" : "fir_sapling", -60 + r() * 120, 30 + r() * 60, 3 + r() * 3, r() * 6);
      for (let i = 0; i < 8; i++) await arvore(g, "boulder_01", -20 + r() * 40, 8 + r() * 20, 0.6 + r() * 1.2, r() * 6);
      await arvore(g, "dead_tree_trunk", 6, 10, 1.4, 1); await casa(g, { x: -14, z: 34, giro: 0.4, larg: 3, fundo: 4, andares: 1, seed: 80, base: "reboco", chamine: true });
      for (let i = 0; i < 40; i++) await arvore(g, "fern_02", -10 + r() * 20, 4 + r() * 14, 0.8 + r() * 0.6, r() * 6);
      break; }
    case "estrada": { plano(g, -150, 150, -40, 220, "#4a5a34"); const r = rnd(11);
      const via = new THREE.Mesh(new THREE.PlaneGeometry(5, 220), new THREE.MeshStandardMaterial({ color: "#7a6448", roughness: 1 })); via.rotation.x = -Math.PI / 2; via.position.copy(W3(0, 0.01, 100)); g.add(via);
      for (let i = 0; i < 70; i++) { const s = r() < 0.5 ? -1 : 1; await arvore(g, r() < 0.7 ? "fir_sapling_medium" : "fir_sapling", s * (8 + r() * 30), 8 + r() * 110, 2.5 + r() * 2.5, r() * 6); }
      for (let i = 0; i < 10; i++) await arvore(g, "boulder_01", (r() < 0.5 ? -1 : 1) * (4 + r() * 10), 6 + r() * 40, 0.8 + r() * 1.5, r() * 6);
      await torre(g, 18, 120, 3, 2, 1.0); await casa(g, { x: 26, z: 118, giro: -0.5, larg: 2, fundo: 3, andares: 1, seed: 90, base: "tijolo", fechada: true });
      break; }
    case "rio": { // a ponte de madeira sobre o Mosa (Maastricht, 1278)
      plano(g, -150, 150, -30, 3, "#4a6a34"); plano(g, -150, 150, 17, 200, "#4a6a34");
      const agua = new THREE.Mesh(new THREE.PlaneGeometry(300, 14), new THREE.MeshStandardMaterial({ color: "#2a5a7a", roughness: 0.05, metalness: 0.3 })); agua.rotation.x = -Math.PI / 2; agua.position.copy(W3(0, -0.6, 10)); g.add(agua);
      for (let zz = 2; zz < 18; zz += 2) for (const x of [-1, 1]) await por(g, "Floor_WoodDark", x, 0.4, zz + 1);
      for (let zz = 3; zz < 18; zz += 4) for (const x of [-2, 2]) await por(g, "Prop_Support", x, -2.2, zz, x < 0 ? Math.PI / 2 : -Math.PI / 2, 1.1);
      for (let i = 0; i < 4; i++) await casa(g, { x: -16 + i * 9, z: 24, larg: 3, fundo: 3, andares: 2, seed: 120 + i, trepadeira: true }); await torre(g, 18, 40, 6, 2, 1.1);
      break; }
    case "conselho": case "casa": case "capela": case "medicos": { // interiores: parede do fundo com janelas, paredes laterais, piso
      const tij = base === "capela", fam = tij ? "UnevenBrick" : "Plaster", zf = base === "capela" ? 9 : 6, larg = base === "capela" ? 6 : 5;
      await chao(g, -larg * 2, larg * 2, -12, zf, base === "capela" ? "Floor_Brick" : "Floor_WoodDark");
      for (let i = 0; i < larg * 2; i++) { const x = -larg * 2 + 1 + i * 2; const jan = base === "capela" ? (i === larg - 1 || i === larg ? null : i % 2 ? "Thin_Round" : null) : i % 3 === 1 ? "Wide_Round" : null;
        for (let f = 0; f < (base === "capela" ? 3 : 2); f++) { const fam2 = base !== "capela" && base !== "medicos" && f === 0 && !jan ? "UnevenBrick" : fam; const nome = jan && f === (base === "capela" ? 1 : 0) ? `Wall_${fam}_Window_${jan}` : base === "capela" && f === 0 && (i === larg - 1 || i === larg) ? "Wall_Arch" : `Wall_${fam2}_Straight`; const o = await por(g, nome, x, f * 3, zf, Math.PI);
          if (nome.includes("Window")) await por(g, `Window_${jan}1`, x, f * 3, zf, Math.PI); } }
      for (const s of [-1, 1]) for (let i = 0; i < 7; i++) for (let f = 0; f < 2; f++) await por(g, `Wall_${fam}_Straight`, s * larg * 2, f * 3, zf - 1 - i * 2, s > 0 ? Math.PI / 2 : -Math.PI / 2);
      const teto = new THREE.Mesh(new THREE.PlaneGeometry(larg * 4, 20), new THREE.MeshStandardMaterial({ color: "#3a2a20", roughness: 1 })); teto.rotation.x = Math.PI / 2; teto.position.copy(W3(0, base === "capela" ? 9 : 6, zf - 8)); g.add(teto);
      for (let i = 0; i < 6; i++) { const viga = new THREE.Mesh(new THREE.BoxGeometry(larg * 4, 0.3, 0.3), new THREE.MeshStandardMaterial({ color: "#4a3020", roughness: 0.9 })); viga.position.copy(W3(0, (base === "capela" ? 9 : 6) - 0.2, zf - 1 - i * 2.4)); g.add(viga); }
      if (base === "medicos" || base === "casa") await caixas(g, larg * 2 - 2, zf - 1.5, 3, 21);
      if (base === "conselho") for (const x of [-6, -2.2, 2.2, 6]) { const c = document.createElement("canvas"); c.width = 128; c.height = 320; const k = c.getContext("2d")!; k.fillStyle = "#2a4a8a"; k.fillRect(0, 0, 128, 300); k.beginPath(); k.moveTo(0, 300); k.lineTo(64, 320); k.lineTo(128, 300); k.fill();
        k.fillStyle = "#f4efe6"; k.beginPath(); k.moveTo(24, 90); k.lineTo(104, 90); k.lineTo(104, 170); k.lineTo(64, 210); k.lineTo(24, 170); k.closePath(); k.fill(); k.strokeStyle = "#c02a2a"; k.lineWidth = 16; k.beginPath(); k.moveTo(28, 180); k.lineTo(100, 100); k.stroke(); k.fillStyle = "#c9a24a"; k.fillRect(0, 0, 128, 14);
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 3), new THREE.MeshStandardMaterial({ map: t, roughness: 0.9, side: THREE.DoubleSide })); m.position.copy(W3(x, 3.6, zf - 0.35)); g.add(m); }
      if (base === "casa") { const lar = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.6, 0.6), new THREE.MeshStandardMaterial({ color: "#6a5a50", roughness: 1 })); lar.position.copy(W3(-6, 0.8, zf - 0.5)); g.add(lar); const fogo = new THREE.PointLight("#ff8a30", 18, 8, 1.6); fogo.position.copy(W3(-6, 0.6, zf - 1.2)); g.add(fogo); }
      Object.assign(C, { interior: true, ceu: v === "noite" ? "qwantani_night_puresky" : "kloofendal_48d_partly_cloudy_puresky", sol: [-6, 8, 30], corSol: v === "noite" ? "#8090c0" : "#ffe6c0", forca: v === "noite" ? 0.4 : 2.0, amb: v === "noite" ? 0.15 : 0.35, neblina: undefined });
      break; }
    default: throw new Error("cenário " + id);
  }
  g.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return C;
};
