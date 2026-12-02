import * as THREE from "three"; import { FBXLoader } from "three/examples/jsm/loaders/FBXLoader.js";
(async () => { const out: any = {}; for (const n of ["Cow", "Pig", "Horse", "Dog"]) { const m = await new FBXLoader().loadAsync(`assets/anim/${n}.fbx`); const b = new THREE.Box3().setFromObject(m); const s = new THREE.Vector3(); b.getSize(s);
  out[n] = { clips: m.animations.map((c) => c.name + ":" + c.duration.toFixed(2)), size: [s.x, s.y, s.z].map((v) => +v.toFixed(1)), mats: [] as string[] }; m.traverse((o: any) => { if (o.isMesh) (Array.isArray(o.material) ? o.material : [o.material]).forEach((mm: any) => out[n].mats.push(mm.name + "#" + mm.color?.getHexString())); }); }
  (window as any).R = out; })();
