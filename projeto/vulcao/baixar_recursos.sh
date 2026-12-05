#!/bin/bash
# Baixa os recursos livres (CC0) do vídeo do vulcão: rochas, falésias e árvores fotogramétricas do Poly Haven
# (espelho zuujis-cc0 no GitHub), céus HDRI, Universal Animation Library 1/2 e Farm Animals (Quaternius, opengameart.org).
set -e; cd "$(dirname "$0")/cena"; mkdir -p assets/{ph,hdr,anim}; cd assets
Z=https://raw.githubusercontent.com/zuujis-cc0; T=$(mktemp -d)
manif(){ [ -f $T/$1.tsv ] || curl -sf --retry 3 -o $T/$1.tsv $Z/$1/main/MANIFEST.tsv; }
# modelo <repo> <nome> [res]: baixa o gltf (1k ou 2k) e as texturas; o nome do arquivo fica sempre <nome>_1k.gltf para o carregador
modelo(){ R=${3:-1k}; manif $1; for f in $(grep "^$2/$R/" $T/$1.tsv | cut -f1); do d="ph/$(dirname ${f/\/$R\//\/1k\/})"; mkdir -p "$d"; o="$d/$(basename $f)"; o=${o/_${R}.gltf/_1k.gltf}; [ -s "$o" ] || curl -sf --retry 3 -o "$o" "$Z/$1/main/$f"; done; }
N=polyhaven-models-nature
for m in rock_face_01 rock_face_02 mountainside namaqualand_cliff_01 namaqualand_cliff_02 coastal_cliff_01; do for r in $N $N-2 $N-3 $N-4 $N-5; do manif $r; grep -q "^$m/2k/" $T/$r.tsv && { modelo $r $m 2k; break; }; done; done
for m in moon_rock_01 moon_rock_02 moon_rock_03 moon_rock_04 moon_rock_05 moon_rock_06 moon_rock_07 boulder_01 rock_07 rock_09 stone_01 namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_04 namaqualand_boulder_05 namaqualand_boulder_06 namaqualand_stones_01 namaqualand_rocks_01 coast_rocks_01 coast_rocks_02 dead_tree_trunk dead_tree_trunk_02 tree_stump_01 tree_stump_02 island_tree_01 island_tree_02 island_tree_03 tree_small_02 shrub_01 shrub_02 shrub_04 fern_02 grass_medium_01 dry_branches_medium_01 root_cluster_01 root_cluster_02 bark_debris_01 dead_quiver_trunk sand_rocks_small_01; do
  for r in $N $N-2 $N-3 $N-4 $N-5; do manif $r; grep -q "^$m/1k/" $T/$r.tsv && { modelo $r $m; break; }; done; done
for s in industrial_sunset industrial_sunset_02 wasteland_clouds belfast_sunset qwantani_dusk_2 qwantani_sunset kloppenheim_06 kloppenheim_02 qwantani_night qwantani_moonrise kloofendal_overcast overcast_soil scythian_tombs rocky_ridge evening_road_01 qwantani_dawn kloofendal_misty_morning drakensberg_solitary_mountain; do
  [ -s hdr/${s}_puresky.hdr ] || curl -sf --retry 3 -o hdr/${s}_puresky.hdr $Z/polyhaven-hdris-pure-skies/main/${s}_puresky/${s}_puresky_2k.hdr || echo "sem $s"; done
O=https://opengameart.org/sites/default/files
[ -f anim/AnimationLibrary_Godot_Standard.gltf ] || { curl -sfL -o $T/u1.zip $O/universal_animation_librarystandard.zip && unzip -qo $T/u1.zip -d $T/u1 && find $T/u1 -name "AnimationLibrary_Godot_Standard.*" -exec cp {} anim/ \; ; }
[ -f anim/ual2.glb ] || { curl -sfL -o $T/u2.zip $O/universal_animation_library_2standard.zip && unzip -qo $T/u2.zip -d $T/u2 && cp "$(find $T/u2 -name UAL2_Standard.glb | grep Unreal | head -1)" anim/ual2.glb; }
[ -f anim/Pig.fbx ] || { curl -sfL -o $T/fa.zip "$O/Farm%20Animals%20by%20%40Quaternius.zip" && unzip -qo $T/fa.zip -d $T/fa && for a in Horse Sheep Cow Pig; do cp "$(find $T/fa -name "$a.fbx" | head -1)" anim/ 2>/dev/null || true; done; }
rm -rf $T; echo "recursos prontos"
