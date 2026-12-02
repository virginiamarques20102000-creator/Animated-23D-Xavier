// Cenários da Inglaterra rural de 1348 em estilo PS1 (tudo low-poly, texturas 32x32, sem suavização)
import * as THREE from "three";
import { T, cor, mt, caixa, cil, chao, telhado, arvore, tex } from "./ps1";

export type Clima = "dia" | "manha" | "tarde" | "noite" | "chuva" | "nublado" | "interior";
const CEUS: Record<Clima, [string, string, string, number, number]> = { // topo, horizonte, névoa, perto, longe
  dia: ["#5a8ac8", "#c8dce8", "#b8c8d0", 25, 90], manha: ["#6a7ab8", "#e8c8a0", "#d0c0b0", 20, 80], tarde: ["#4a4a8a", "#e89a5a", "#c08a6a", 20, 80], noite: ["#05070f", "#1a2238", "#0c1020", 8, 40],
  chuva: ["#3a404a", "#6a7078", "#5a6068", 10, 50], nublado: ["#7a8088", "#b0b4b8", "#a0a4a8", 15, 70], interior: ["#000000", "#000000", "#0a0806", 6, 30] };
const ceuMesh = (c: Clima) => { const [a, b] = CEUS[c]; const t = tex("ceu" + c, 4, 64, (x) => { const gr = x.createLinearGradient(0, 0, 0, 64); gr.addColorStop(0, a); gr.addColorStop(1, b); x.fillStyle = gr; x.fillRect(0, 0, 4, 64); if (c === "noite") { x.fillStyle = "#c8d0e8"; for (let i = 0; i < 12; i++) x.fillRect(Math.floor(Math.random() * 4), Math.floor(Math.random() * 40), 1, 1); } });
  const m = new THREE.Mesh(new THREE.SphereGeometry(400, 12, 8), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false })); return m; };
export type Cenario = { grupo: THREE.Scene; luzes: THREE.Light[]; fogos: THREE.Vector3[]; anima?: (t: number) => void };
const CACHE = new Map<string, Cenario>();
const base = (clima: Clima, sol = 1.0, amb = 0.6) => { const s = new THREE.Scene(); const [, , nv, n0, n1] = CEUS[clima]; s.fog = new THREE.Fog(nv, n0, n1); s.background = new THREE.Color(nv); if (clima !== "interior") s.add(ceuMesh(clima));
  const hemi = new THREE.HemisphereLight(clima === "noite" ? "#6070b0" : "#fff4e0", "#7a6a50", clima === "noite" ? 1.9 : clima === "interior" ? 1.5 : amb * 3.2); s.add(hemi);
  const d = new THREE.DirectionalLight(clima === "tarde" ? "#ffb070" : clima === "noite" ? "#8090d0" : "#fff0d8", clima === "noite" ? 0.8 : clima === "interior" ? 0 : sol * 2.6); d.position.set(10, 20, 8); s.add(d); return s; };
const fogueira = (g: THREE.Object3D, x: number, z: number, C: Cenario, f = 3) => { for (let i = 0; i < 4; i++) { const l = caixa(g, 0.1, 0.1, 0.8, cor("#3a2414"), x, 0.02, z, (i / 4) * Math.PI); void l; } for (let i = 0; i < 7; i++) { const a = (i / 7) * 6.28; caixa(g, 0.2, 0.15, 0.2, mt(T.pedra()), x + Math.cos(a) * 0.5, 0, z + Math.sin(a) * 0.5); }
  const p = new THREE.PointLight("#ff8a30", f * 4, 12, 1.2); p.position.set(x, 0.8, z); g.add(p); C.luzes.push(p); C.fogos.push(new THREE.Vector3(x, 0.15, z)); };
/** casa comprida de camponês: taipa, palha, porta */
export const casa = (g: THREE.Object3D, x: number, z: number, ry = 0, comp = 7, larg = 4) => { const h = new THREE.Group(); h.position.set(x, 0, z); h.rotation.y = ry; g.add(h);
  caixa(h, comp, 2.0, larg, mt(T.taipa(comp / 3, 1)), 0, 0, 0); telhado(h, comp, larg, 2.2, mt(T.palha(3, 2)), 0, 2.0, 0); caixa(h, 0.9, 1.6, 0.1, cor("#2a1c10"), 0.6, 0, larg / 2 + 0.03); for (const sx of [-1, 1]) caixa(h, 0.16, 2.0, 0.16, cor("#3a2818"), sx * comp / 2, 0, larg / 2 + 0.05); return h; };
const cerca = (g: THREE.Object3D, x0: number, z0: number, x1: number, z1: number) => { const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 1.2); for (let i = 0; i <= n; i++) cil(g, 0.05, 0.05, 1, cor("#5a4028"), x0 + (x1 - x0) * i / n, 0, z0 + (z1 - z0) * i / n, 4);
  const L = Math.hypot(x1 - x0, z1 - z0); for (const y of [0.4, 0.8]) { const b = caixa(g, L, 0.06, 0.06, cor("#6a4a30"), (x0 + x1) / 2, y, (z0 + z1) / 2, -Math.atan2(z1 - z0, x1 - x0)); void b; } };
const igrejaExt = (g: THREE.Object3D, x: number, z: number) => { caixa(g, 10, 5, 6, mt(T.pedra(3, 2)), x, 0, z); telhado(g, 10, 6, 3, mt(T.pedra(2, 2), "#8a8a8a"), x, 5, z); caixa(g, 3, 10, 3, mt(T.pedra(1, 3)), x - 6, 0, z); const p = new THREE.Mesh(new THREE.ConeGeometry(2.3, 3, 4), cor("#4a4a50")); p.position.set(x - 6, 11.5, z); p.rotation.y = Math.PI / 4; g.add(p); };
export const cenario = (tipo: string, clima: Clima): Cenario => { const k = tipo + "@" + clima; let C = CACHE.get(k); if (C) return C; const s = base(tipo.startsWith("in_") ? "interior" : clima); C = { grupo: s, luzes: [], fogos: [] }; const g = s; const r = ((x: number) => () => ((x = (x * 16807) % 2147483647) / 2147483647))(tipo.length * 31 + clima.length);
  switch (tipo) {
    case "in_casa": { // dentro da casa comprida: fogo no chão, animais atrás da divisória, colchões de palha
      chao(g, 16, 8, T.junco(4, 2)); caixa(g, 16, 3, 0.2, mt(T.taipa(5, 1)), 0, 0, -4); caixa(g, 0.2, 3, 8, mt(T.taipa(2, 1)), -8, 0, 0); caixa(g, 0.2, 3, 8, mt(T.taipa(2, 1)), 8, 0, 0); caixa(g, 16, 0.2, 8, mt(T.palha(4, 2)), 0, 3, 0);
      for (let x = -7; x <= 7; x += 2.5) caixa(g, 0.2, 3, 0.2, cor("#3a2818"), x, 0, -3.8); for (let i = 0; i < 5; i++) caixa(g, 0.1, 1.3, 2, cor("#5a4028"), 3.5, 0, -2.8 + i * 0.02);
      caixa(g, 2, 0.2, 1, mt(T.palha()), -4.5, 0, -2.4); caixa(g, 2, 0.2, 1, mt(T.palha()), -6.5, 0, -2.4); fogueira(g, 0, 0, C, 4); cil(g, 0.3, 0.25, 0.4, cor("#1a1a1a"), 0, 0.35, 0, 8); caixa(g, 1, 0.6, 0.5, mt(T.madeira()), -2.5, 0, -3.2); break; }
    case "vila": { // a vila: casas de taipa e palha, lama, cercas, hortas, a igreja de pedra ao fundo
      chao(g, 200, 200, T.grama(40, 40)); chao(g, 4, 80, T.lama(1, 20), 0, 0, 0.06);
      for (let i = 0; i < 8; i++) { const sx = i % 2 ? 1 : -1; casa(g, sx * (6.5 + r() * 1.5), -20 + Math.floor(i / 2) * 11, sx * Math.PI / 2 + (r() - 0.5) * 0.2, 6 + r() * 2, 4); cerca(g, sx * 3, -24 + Math.floor(i / 2) * 11, sx * 3, -17 + Math.floor(i / 2) * 11); }
      igrejaExt(g, 4, -40); for (let i = 0; i < 20; i++) arvore(g, (r() < 0.5 ? -1 : 1) * (15 + r() * 30), -60 + r() * 80, 5 + r() * 4, r() < 0.5 ? 0 : 1); if (clima === "noite") fogueira(g, -2.5, 4, C, 2); break; }
    case "campos": { // campo aberto dividido em faixas longas, com feixes de trigo
      chao(g, 300, 300, T.grama(60, 60), 0, 0, -0.02); for (let i = -8; i <= 8; i++) { const o = chao(g, 3.6, 120, i % 3 === 0 ? T.sulco(1, 30) : T.trigo(1, 30), i * 3.8, -40, 0.05); void o; }
      for (let i = 0; i < 14; i++) { const x = (r() - 0.5) * 30, z = -r() * 40; const f = new THREE.Mesh(new THREE.ConeGeometry(0.35, 1.2, 5), mt(T.trigo())); f.position.set(x, 0.6, z); g.add(f); } casa(g, -30, -50, 0.3); igrejaExt(g, 25, -70); for (let i = 0; i < 10; i++) arvore(g, -45 + r() * 90, -90 - r() * 20, 7, 1); break; }
    case "riacho": { chao(g, 200, 200, T.grama(40, 40)); const a = chao(g, 6, 120, T.agua(1, 20), 0, -20, -0.15); void a; for (let i = 0; i < 18; i++) caixa(g, 0.5 + r(), 0.4, 0.5 + r(), mt(T.pedra()), (r() < 0.5 ? -1 : 1) * (3 + r()), -0.1, -r() * 40);
      for (let i = 0; i < 14; i++) arvore(g, (r() < 0.5 ? -1 : 1) * (7 + r() * 15), -r() * 50, 5 + r() * 3, 1); casa(g, -12, -14, 0.4); break; }
    case "in_igreja": { // nave de pedra, o Juízo Final pintado na parede, velas
      chao(g, 10, 20, T.chaoPedra(3, 6)); for (const sx of [-1, 1]) caixa(g, 0.4, 7, 20, mt(T.pedra(6, 2)), sx * 5, 0, -5); caixa(g, 10, 7, 0.4, mt(T.pedra(3, 2)), 0, 0, -15);
      const p = new THREE.Mesh(new THREE.PlaneGeometry(8, 6), cor("#ffffff") as any); (p.material as any) = new THREE.MeshLambertMaterial({ map: T.doom() }); p.position.set(0, 4, -14.7); g.add(p); caixa(g, 2.4, 1.1, 1, mt(T.pedra()), 0, 0, -12.5);
      for (const x of [-0.8, 0.8]) { cil(g, 0.05, 0.05, 0.35, cor("#f0e8d0"), x, 1.1, -12.5); const l = new THREE.PointLight("#ffb860", 6, 10, 1.2); l.position.set(x, 1.6, -12.3); g.add(l); C.luzes.push(l); C.fogos.push(new THREE.Vector3(x, 1.5, -12.5)); }
      const raio = new THREE.DirectionalLight("#e8e0d0", 1.6); raio.position.set(5, 8, 0); g.add(raio); for (let i = 0; i < 6; i++) caixa(g, 3, 0.45, 0.4, mt(T.madeira()), (i % 2 ? 1 : -1) * 2.2, 0, -2 - Math.floor(i / 2) * 2.2); break; }
    case "in_choupana": { // casa da curandeira / barbeiro: ervas penduradas, banco, tigela
      chao(g, 8, 8, T.junco(2, 2)); caixa(g, 8, 3, 0.2, mt(T.taipa(3, 1)), 0, 0, -3); caixa(g, 0.2, 3, 8, mt(T.taipa(3, 1)), -4, 0, 0); caixa(g, 0.2, 3, 8, mt(T.taipa(3, 1)), 4, 0, 0);
      caixa(g, 2, 0.8, 0.8, mt(T.madeira()), 0.5, 0, -1.8); cil(g, 0.25, 0.2, 0.15, cor("#8a7a5a"), 0.5, 0.8, -1.8, 8); for (let i = 0; i < 8; i++) { const e = caixa(g, 0.1, 0.5, 0.1, cor(["#4a6a2a", "#6a7a3a", "#8a5a2a"][i % 3]), -3 + i * 0.8, 2.3, -2.8); void e; } fogueira(g, -2.4, 0.6, C, 2.5); break; }
    case "moinho": { chao(g, 200, 200, T.grama(40, 40)); chao(g, 5, 120, T.agua(1, 20), 9, -20, -0.15); caixa(g, 7, 4, 6, mt(T.pedra(2, 1)), 4, 0, -10); telhado(g, 7, 6, 2.5, mt(T.palha(3, 2)), 4, 4, -10);
      const roda = new THREE.Group(); roda.position.set(7.8, 2, -10); roda.rotation.y = Math.PI / 2; g.add(roda); const aro = new THREE.Mesh(new THREE.TorusGeometry(2, 0.15, 4, 12), mt(T.madeira())); roda.add(aro); for (let i = 0; i < 8; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.15, 4, 0.6), mt(T.madeira())); p.rotation.z = (i / 8) * Math.PI; roda.add(p); }
      C.anima = (t) => { roda.rotation.z = -t * 0.8; }; for (let i = 0; i < 6; i++) caixa(g, 0.6, 0.7, 0.5, cor("#c8b080"), -2 + i * 0.7, 0, -5.5); for (let i = 0; i < 10; i++) arvore(g, -10 - r() * 20, -r() * 40, 6, 1); break; }
    case "in_salao": { // salão do solar: tribunal do senhor
      chao(g, 14, 16, T.chaoPedra(4, 5)); for (const sx of [-1, 1]) caixa(g, 0.4, 6, 16, mt(T.pedra(5, 2)), sx * 7, 0, -4); caixa(g, 14, 6, 0.4, mt(T.pedra(4, 2)), 0, 0, -10);
      caixa(g, 5, 0.9, 1.2, mt(T.madeira()), 0, 0, -6.5); for (const [x, c0] of [[-3, "#8a1a1a"], [3, "#1a3a8a"]] as [number, string][]) { const b = caixa(g, 1.4, 2.6, 0.05, cor(c0), x, 2.4, -9.7); void b; } caixa(g, 0.5, 0.04, 0.8, cor("#e8dcc0"), 0.6, 0.9, -6.4);
      const l = new THREE.PointLight("#ffc080", 10, 18, 1.2); l.position.set(0, 4, -4); g.add(l); C.luzes.push(l); for (const sx of [-1, 1]) { const t2 = new THREE.PointLight("#ff9a40", 5, 8, 1.2); t2.position.set(sx * 6.5, 2.5, -2); g.add(t2); C.fogos.push(new THREE.Vector3(sx * 6.5, 2.4, -2)); } break; }
    case "in_taverna": { chao(g, 10, 10, T.madeira(3, 3)); caixa(g, 10, 3, 0.2, mt(T.taipa(3, 1)), 0, 0, -4); caixa(g, 0.2, 3, 10, mt(T.taipa(3, 1)), -5, 0, 0); caixa(g, 0.2, 3, 10, mt(T.taipa(3, 1)), 5, 0, 0);
      caixa(g, 3, 0.75, 1, mt(T.madeira()), 0, 0, -0.5); for (const z of [-1.4, 0.4]) caixa(g, 3, 0.45, 0.35, mt(T.madeira()), 0, 0, z); for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 1.1, 8), mt(T.madeira())); b.rotation.z = Math.PI / 2; b.position.set(-3.5, 0.55 + i * 1.05 * (i === 2 ? 0.5 : 0), -3 + (i === 2 ? 0.5 : i * 1.05)); g.add(b); }
      fogueira(g, 3, -2.8, C, 3); for (let i = 0; i < 3; i++) cil(g, 0.08, 0.07, 0.18, cor("#8a7a5a"), -0.8 + i * 0.7, 0.75, -0.5); break; }
    case "estrada": { chao(g, 300, 300, T.grama(60, 60)); chao(g, 3.5, 300, T.lama(1, 80), 0, -100, 0.06); for (let i = 0; i < 70; i++) { const z = -r() * 150, x = (r() < 0.5 ? -1 : 1) * (3.5 + r() * 25); arvore(g, x, z, 6 + r() * 5, r() < 0.6 ? 0 : 1); } break; }
    case "cidade": { // cidade com feira: casas altas de madeira, barracas, igreja grande
      chao(g, 200, 200, T.lama(40, 40)); for (let i = 0; i < 12; i++) { const sx = i % 2 ? 1 : -1, z = -30 + Math.floor(i / 2) * 7; caixa(g, 6, 4, 6, mt(T.taipa(2, 1)), sx * 9, 0, z); caixa(g, 6.6, 3, 6.6, mt(T.madeira(2, 1)), sx * 9 - sx * 0.3, 4, z); telhado(g, 6.6, 6.6, 3, mt(T.palha(2, 2), "#a08a60"), sx * 9, 7, z, Math.PI / 2); }
      for (let i = 0; i < 6; i++) { const x = (i % 2 ? 1 : -1) * 3.6, z = -20 + Math.floor(i / 2) * 6; caixa(g, 2.4, 0.9, 1.2, mt(T.madeira()), x, 0, z); const tl = caixa(g, 2.8, 0.06, 1.6, cor(["#8a2a1a", "#2a5a8a", "#e8d8a0"][i % 3]), x, 2, z); void tl; for (const sx of [-1, 1]) cil(g, 0.04, 0.04, 2, cor("#4a3420"), x + sx * 1.2, 0, z + 0.6, 4); }
      igrejaExt(g, 0, -55); break; }
    case "abate": { chao(g, 200, 200, T.lama(40, 40)); casa(g, -6, -8, 0.2); casa(g, 7, -10, -0.3); cerca(g, -3, -2, 3, -2); cerca(g, -3, -2, -3, 3); cerca(g, 3, -2, 3, 3);
      const trave = caixa(g, 4, 0.15, 0.15, cor("#4a3420"), -5, 2.4, -3); void trave; for (const sx of [-1, 1]) cil(g, 0.08, 0.08, 2.5, cor("#4a3420"), -5 + sx * 2, 0, -3, 4); for (let i = 0; i < 4; i++) caixa(g, 0.3, 0.7, 0.2, cor("#8a3a2a"), -6.4 + i * 0.9, 1.6, -3); fogueira(g, 4, 2, C, 2); for (let i = 0; i < 8; i++) arvore(g, (r() - 0.5) * 60, -25 - r() * 20, 6, 1); break; }
    case "cemiterio": { // adro da igreja com a vala comum
      chao(g, 200, 200, T.grama(40, 40)); igrejaExt(g, 6, -16); const vala = new THREE.Mesh(new THREE.PlaneGeometry(8, 2.2), cor("#140e08")); vala.rotation.x = -Math.PI / 2; vala.position.set(-1, 0.06, -4); g.add(vala); caixa(g, 8.4, 0.5, 0.8, mt(T.lama()), -1, 0, -5.6); caixa(g, 8.4, 0.5, 0.8, mt(T.lama()), -1, 0, -2.4);
      for (let i = 0; i < 12; i++) { const x = -10 + r() * 20, z = -12 + r() * 10; if (Math.abs(z + 4) < 2.2) continue; const c0 = new THREE.Group(); c0.position.set(x, 0, z); c0.rotation.z = (r() - 0.5) * 0.3; g.add(c0); caixa(c0, 0.1, 1, 0.1, cor("#5a4028"), 0, 0, 0); caixa(c0, 0.5, 0.1, 0.1, cor("#5a4028"), 0, 0.6, 0); }
      for (let i = 0; i < 4; i++) { const b = caixa(g, 0.5, 0.3, 1.8, cor("#d8ccb0"), -3.6 + i * 1.6, -0.25, -4, 0.05); void b; } for (let i = 0; i < 8; i++) arvore(g, (r() - 0.5) * 50, -25 - r() * 20, 7, 0); break; }
    case "londres": { // 1381: a marcha dos camponeses, a Torre ao fundo
      chao(g, 300, 300, T.lama(60, 60)); for (let i = 0; i < 14; i++) { const sx = i % 2 ? 1 : -1; caixa(g, 5, 7, 6, mt(T.taipa(2, 2)), sx * 10, 0, -10 - Math.floor(i / 2) * 7); telhado(g, 6, 5, 3, mt(T.palha(2, 2), "#8a7a6a"), sx * 10, 7, -10 - Math.floor(i / 2) * 7, Math.PI / 2); }
      caixa(g, 14, 16, 14, mt(T.pedra(4, 4), "#d8d0c0"), 0, 0, -80); for (const [x, z] of [[-7, -73], [7, -73], [-7, -87], [7, -87]]) caixa(g, 3, 20, 3, mt(T.pedra(1, 4), "#d8d0c0"), x, 0, z); break; }
    default: throw new Error("cenário " + tipo);
  }
  CACHE.set(k, C); return C; };
