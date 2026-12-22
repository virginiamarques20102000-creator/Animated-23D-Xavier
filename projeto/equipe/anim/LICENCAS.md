# Animações prontas: licenças

Todos os arquivos NOVOS desta pasta são **CC0 1.0 (domínio público)**. Pode usar em vídeo comercial e
monetizado, sem crédito obrigatório. O crédito abaixo é só cortesia.

| Arquivo | O que tem | Autor | Licença | Onde foi baixado |
|---|---|---|---|---|
| `UAL_Standard.glb` | 46 clipes (dança, morte, tapa/soco, sentar, nadar, dirigir, rolar, sprint, falar...) | Quaternius, *Universal Animation Library* (versão Standard grátis) | CC0 1.0 | https://github.com/J-Ponzo/gltf-universal-animation-library (espelho do itch.io https://quaternius.itch.io/universal-animation-library). O `.gltf` + `.bin` original foi só empacotado num `.glb`, sem nenhuma outra mudança |
| `GSK_Humanoid.glb` | 40 clipes (andar de malandro/strut, cansado, zumbi, tonto, cair pra trás, escorregar, comemorar, dança, reverência...) | Jaehyun Cho / GameShipKit, *Free 3D Game Animations* | CC0 1.0 | https://github.com/johnisking/free-3d-game-animations (`humanoid_all_motions.glb`) |
| `KayKit_General.glb` | Death_A/B, Hit_A/B, PickUp, Throw, Use_Item, Interact, Spawn | Kay Lousberg, *KayKit Character Animations 1.1* (Rig_Medium) | CC0 1.0 | https://github.com/GeorgeQLe/assets-kaykit-3d-characters (`assets/kaykit/character-animations-1.1/Animations/gltf/Rig_Medium/`); original em https://kaylousberg.itch.io |
| `KayKit_Simulation.glb` | Cheering, Waving, Lie_Down/Idle/StandUp, Sit_Chair_*, Sit_Floor_*, Push_Ups, Sit_Ups | idem | CC0 1.0 | idem |
| `KayKit_MovementBasic.glb` | Jump_*, Running_A/B, Walking_A/B/C | idem | CC0 1.0 | idem |
| `KayKit_MovementAdvanced.glb` | Crawling, Sneaking, Dodge_*, Walking_Backwards, Crouching | idem | CC0 1.0 | idem |
| `KayKit_Special.glb` | Skeletons_Taunt (provocar), Death_Resurrect, Awaken, Idle | idem | CC0 1.0 | idem |
| `KayKit_Tools.glb` | Digging, Hammering, Sawing, Fishing_*, Chopping, Lockpicking, Work_* | idem | CC0 1.0 | idem |
| `KQ_Bracos_Cruzados.glb` | Idle_arms_folded_waiting (braços cruzados esperando) | KinemIQ (retarget do UAL da Quaternius) | CC0 1.0 | https://github.com/Kinemiq/free-game-animations (release v1.0, `KinemIQ_Free_Animations_CC0_GLB.zip`) |

Gestos `mao:*` (tremer de frio, rir, farejar, vomitar, barriga doendo, apontar, susto, correr desesperado, fazer
força, passinho, esfregar as mãos) foram **escritos em código** no `anima.js` (obra nossa, sem arquivo de fora).

Crédito de cortesia (opcional): "Animações: Quaternius, Kay Lousberg (KayKit), GameShipKit, KinemIQ — CC0".

## Arquivos antigos (continuam em `projeto/xixi/cena/anim/`, não foram copiados pra cá)
- `RobotExpressive.glb`: Tomás Laulhé (Quaternius), CC0. Vem dos exemplos do three.js.
- `Xbot.glb`, `Michelle.glb`, `Soldier.glb`: vêm dos exemplos do three.js, mas as **animações são da Mixamo** (Adobe).
  Os termos da Mixamo deixam usar em vídeo, mas **não deixam redistribuir os arquivos**. Prefira os clipes CC0
  novos; `SambaDance`, `idle`, `agree` etc. podem ser trocados por `dancinha`, `parado`, `sim`.

## Ficaram de fora
- Mixamo (não deixa redistribuir os arquivos).
- CMU Motion Capture (licença própria, não é CC0/CC-BY; e o site é bloqueado aqui).
- `KQ_Levanta_Chao` (KinemIQ "get up from the ground"): o GLB não tem pose de descanso, e o boneco ficava torto.
  Em vez dele use `levantar_do_chao` (= `kk:Lie_StandUp`).
