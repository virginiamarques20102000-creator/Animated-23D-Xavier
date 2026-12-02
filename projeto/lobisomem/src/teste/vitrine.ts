import * as THREE from "three"; import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js"; import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js"; import { ColladaLoader } from "three/examples/jsm/loaders/ColladaLoader.js";
(window as any).vitrine = async (lista: string[], cols: number) => {
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(1600, 900); document.body.appendChild(R.domElement); R.outputColorSpace = THREE.SRGBColorSpace;
  const cena = new THREE.Scene(); cena.background = new THREE.Color("#8aa0b8"); cena.add(new THREE.HemisphereLight("#fff", "#554", 1.6)); const d = new THREE.DirectionalLight("#fff", 2.5); d.position.set(5, 10, 7); cena.add(d);
  const info: string[] = []; let i = 0;
  for (const f of lista) { let o: THREE.Object3D; let anims: any[] = [];
    if (f.endsWith(".dae")) { const c = await new ColladaLoader().loadAsync(f); o = c.scene; anims = (c.scene as any).animations ?? []; (window as any).LOBO = c.scene; for (const a of anims) { const m = new THREE.AnimationMixer(c.scene); } } else { const g = await new GLTFLoader().loadAsync(f); o = g.scene; anims = g.animations; }
    if ((window as any).CLONA) { const ids = new Map<string, string>(); o.traverse((q: any) => { if (!q.name) q.name = 'n' + q.id; ids.set(q.uuid, q.name); }); for (const a of anims) for (const tr of a.tracks) { const i = tr.name.indexOf('.'), al = tr.name.slice(0, i); if (ids.has(al)) tr.name = ids.get(al) + tr.name.slice(i); } o = skClone(o); } if (anims.length) { const mx = new THREE.AnimationMixer(o); const cl = anims.find((a: any) => a.name === ((window as any).CLIP ?? 'idle-loop')) ?? anims[0]; mx.clipAction(cl).play(); mx.update(0.3); o.updateMatrixWorld(true); }
    const b = new THREE.Box3().setFromObject(o), s = new THREE.Vector3(), c0 = new THREE.Vector3(); b.getSize(s); b.getCenter(c0); const k = 8 / Math.max(s.x, s.y, s.z, 0.001);
    const gr = new THREE.Group(); o.position.sub(c0); o.position.y += s.y / 2; gr.add(o); gr.scale.setScalar(k); gr.position.set((i % cols - (cols - 1) / 2) * 11, -Math.floor(i / cols) * 11, 0); gr.rotation.y = 0.6; cena.add(gr);
    info.push(`${f.split("/").pop()} ${s.x.toFixed(1)}x${s.y.toFixed(1)}x${s.z.toFixed(1)} anims:${anims.map((a: any) => a.name).join(",")}`); i++; }
  const rows = Math.ceil(lista.length / cols), cam = new THREE.PerspectiveCamera(35, 16 / 9, 0.1, 1000); cam.position.set(0, -(rows - 1) * 5.5 + 4, cols * 9 + rows * 4); cam.lookAt(0, -(rows - 1) * 5.5 + 4, 0); R.render(cena, cam);
  return { img: R.domElement.toDataURL("image/jpeg", 0.85), info }; };
(window as any).__ok = true;
