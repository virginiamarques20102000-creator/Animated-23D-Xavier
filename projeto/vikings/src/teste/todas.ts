import { carregarMocap, desenhaBoneco, duracao } from "../mocap";
import type { Outfit } from "../../../medieval2d/src/toon";
const EN: Outfit = { jacket: "#3e5a44", pants: "#3a3028", boots: "#2a2018", hat: "hair", hair: "#6a4a2a", shield: "#2a3a7a", shieldB: "#e8c040" } as Outfit;
(window as any).foto = async (pagina: number) => {
  await carregarMocap();
  const L = ["Crouch_Fwd_Loop","Crouch_Idle_Loop","Dance_Loop","Death01","Driving_Loop","Fixing_Kneeling","Hit_Chest","Hit_Head","Idle_Loop","Idle_Talking_Loop","Idle_Torch_Loop","Interact","Jog_Fwd_Loop","Jump_Land","PickUp_Table","Pistol_Aim_Neutral","Punch_Cross","Punch_Jab","Push_Loop","Roll","Sitting_Idle_Loop","Sitting_Talking_Loop","Spell_Simple_Idle_Loop","Spell_Simple_Shoot","Sprint_Loop","Sword_Attack","Sword_Idle","Walk_Formal_Loop","Walk_Loop","Chest_Open","Consume","Farm_Harvest","Farm_PlantSeed","Farm_Watering","Hit_Knockback","Idle_FoldArms_Loop","Idle_Lantern_Loop","Idle_No_Loop","Idle_Rail_Call","Idle_Shield_Break","Idle_Shield_Loop","LayToIdle","Melee_Hook","OverhandThrow","Shield_OneShot","Sword_Block","Sword_Regular_A","Sword_Regular_C","Sword_Regular_Combo","TreeChopping_Loop","Walk_Carry_Loop","Yes","Zombie_Scratch"];
  const cv = document.getElementById("c") as HTMLCanvasElement, g = cv.getContext("2d")!; g.fillStyle = "#b8c4c8"; g.fillRect(0, 0, 1920, 1080); g.font = "16px sans-serif";
  const cam = { x: 0, y: 1.0, z: -9, fov: 60, shift: 0 };
  L.slice(pagina * 27, pagina * 27 + 27).forEach((c, i) => { const col = i % 9, row = Math.floor(i / 9), x = -6.6 + col * 1.65, z = -1 + row * 0;
    for (const [k, fr] of [[0, 0.25], [1, 0.6]] as [number, number][]) { const cy = row * 360; g.save(); g.beginPath(); g.rect(col * 213, cy, 213, 360); g.clip(); g.translate(0, cy - 300 + k * 0); desenhaBoneco(g, cam, { o: EN, id: 5, x: x + k * 0.7 - 0.35, z, giro: 0.6, clip: c, t: duracao(c) * fr, loop: false, arma: "sword", escudo: true }); g.restore(); }
    g.fillStyle = "#000"; g.fillText(c, col * 213 + 4, row * 360 + 18); });
  return true;
};
