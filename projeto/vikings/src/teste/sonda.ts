import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { FBXLoader } from "three/examples/jsm/loaders/FBXLoader.js";
(async () => {
  const out: any = {};
  for (const f of ["anim/AnimationLibrary_Godot_Standard.gltf", "anim/ual2.glb"]) {
    const g = await new GLTFLoader().loadAsync("assets/" + f); g.scene.updateMatrixWorld(true); const bones: any = {};
    g.scene.traverse((o: any) => { if (o.isBone) { const p = new THREE.Vector3(); o.getWorldPosition(p); bones[o.name] = p.toArray().map((v) => +v.toFixed(3)); } });
    out[f] = { clips: g.animations.map((a) => [a.name, +a.duration.toFixed(2)]), bones };
  }
  for (const f of ["anim/Horse.fbx", "anim/Sheep.fbx"]) { const m = await new FBXLoader().loadAsync("assets/" + f); const b = new THREE.Box3().setFromObject(m); out[f] = { clips: m.animations.map((a) => [a.name, +a.duration.toFixed(2)]), box: [b.min.toArray(), b.max.toArray()], scale: m.scale.toArray() }; }
  (window as any).SONDA = out;
})();
