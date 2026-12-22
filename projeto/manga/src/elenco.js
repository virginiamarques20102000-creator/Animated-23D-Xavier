// ELENCO do vídeo "Manga com leite mata?" — SEU JURANDIR MANGUEIRA e DONA COTINHA (a vó).
// Corpo NOVO da equipe (projeto/equipe/corpo/corpo.js: membros retos estilo PS1, skinning) + rosto low poly v2. O filme só usa criaJurandir()/criaVo() e o rosto pela API
// do rostolowpoly (expressao/transicao/falar/olhar/nuvemNoNariz), então a troca fica só neste arquivo.
import * as THREE from "three";
import { tex, noise, rng } from "../../ps1b/src/motor.js";
import { criaCorpo } from "../../equipe/corpo/corpo.js";

export function criaJurandir() {
  // tiozão 67 anos: regata branca, bermuda, chinelo, barrigão, bigodão AMARELO de manga
  const bon = criaCorpo({ pele: [204, 150, 104], regata: true, camisa: 0xf2ede0, calca: 0x3a5a8a, bermuda: true, chinelo: 0x2a9a3a, barriga: 1, largura: 1.12, seed: 67,
    rosto: { pele: [214, 158, 104], cabelo: [235, 185, 60], sobrancelhaCor: [150, 130, 110], penteado: "calvo", bigode: "bigodao", barba: 0.35, idade: 1,
      iris: [90, 64, 30], seed: 67, nariz: 1.2, orelhudo: true, olheira: 0.7 } });
  bon.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  bon.userData.nome = "jurandir";
  return bon;
}

export function criaVo() {
  // Dona Cotinha: baixinha, coque, óculos fundo de garrafa, vestido florido (avental), chinelo na mão
  const bon = criaCorpo({ pele: [222, 176, 146], feminino: true, vestido: 0x8ab8d8, estampa: "florida", mangaLonga: false, chinelo: 0xd04a6a, barriga: 0.35, altura: 0.86, seed: 88,
    rosto: { pele: [222, 172, 140], cabelo: [222, 222, 228], penteado: "cuia", coque: true, oculos: "redondo", oculosCor: 0x3a2a20, barba: 0,
      batom: "rgba(190,70,90,1)", idade: 1, iris: [70, 50, 40], seed: 88, largura: 0.96, olheira: 0.8 } });
  bon.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  bon.userData.nome = "vo";
  return bon;
}

// chinelo de dedo (a arma da vó)
export function criaChinelo(cor = 0x2a7ad0) {
  const g = new THREE.Group();
  const sola = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.018, 0.25), new THREE.MeshLambertMaterial({ color: 0xf4f0e8 })); g.add(sola);
  const tira = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.008, 4, 10, Math.PI), new THREE.MeshLambertMaterial({ color: cor })); tira.rotation.x = -Math.PI / 2; tira.position.set(0, 0.01, 0.02); g.add(tira);
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return g;
}
