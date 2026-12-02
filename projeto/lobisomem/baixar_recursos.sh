#!/bin/bash
# Baixa os recursos livres (CC0) usados em "The Cadaver Synod" e "Werewolves": Poly Haven (espelho zuujis-cc0 no GitHub), céus HDRI,
# Medieval Village MegaKit e Universal Animation Library 1/2 + Farm Animals (Quaternius, opengameart.org).
set -e; cd "$(dirname "$0")/cena"; mkdir -p assets/{ph,hdr,anim,mvk}; cd assets
Z=https://raw.githubusercontent.com/zuujis-cc0; T=$(mktemp -d)
manif(){ [ -f $T/$1.tsv ] || curl -sf --retry 3 -o $T/$1.tsv $Z/$1/main/MANIFEST.tsv; }
modelo(){ manif $1; for f in $(grep "^$2/1k/" $T/$1.tsv | cut -f1); do mkdir -p "ph/$(dirname $f)"; [ -s "ph/$f" ] || curl -sf --retry 3 -o "ph/$f" "$Z/$1/main/$f"; done; }
for m in large_castle_door large_iron_gate modular_wooden_pier stone_fire_pit; do modelo polyhaven-models-architecture $m; done
for m in Chandelier_02 brass_candleholders wooden_candlestick Lantern_01 wooden_lantern_01 vintage_oil_lamp; do modelo polyhaven-models-lighting $m; done
for m in GothicCabinet_01 gothic_coffee_table wooden_bookshelf_worn old_bed_frame painted_wooden_bench GothicCommode_01 folding_wooden_stool; do modelo polyhaven-models-furniture $m; done
for m in ornate_medieval_mace kite_shield antique_estoc ornate_medieval_dagger; do modelo polyhaven-models-weapons $m; done
for m in dead_tree_trunk dead_tree_trunk_02 boulder_01 fern_02 dry_branches_medium_01 dead_quiver_branch_01; do modelo polyhaven-models-nature $m; done
for m in fir_tree_01 island_tree_01 island_tree_02 island_tree_03 grass_medium_01 grass_medium_02; do modelo polyhaven-models-nature-2 $m; done
for m in namaqualand_boulder_02 namaqualand_boulder_05 moss_01 pine_roots nettle_plant; do modelo polyhaven-models-nature-3 $m; done
modelo polyhaven-models-nature-4 pine_tree_01
for m in rock_07 rock_09 rock_moss_set_01 rock_moss_set_02 root_cluster_01 shrub_01 shrub_02 shrub_04 stone_01 street_rat tree_stump_01 tree_small_02; do modelo polyhaven-models-nature-5 $m; done
for s in kloofendal_overcast overcast_soil wasteland_clouds kloofendal_misty_morning kloofendal_28d_misty qwantani_night qwantani_moonrise qwantani_dusk_2 qwantani_dusk_1 industrial_sunset industrial_sunset_02 belfast_sunset qwantani_sunset evening_road_01 rosendal_park_sunset kloppenheim_01 kloppenheim_02 kloppenheim_03 kloppenheim_05 kloppenheim_06 kloppenheim_07 kloofendal_48d_partly_cloudy kloofendal_38d_partly_cloudy pizzo_pernice drakensberg_solitary_mountain hilly_terrain_01 autumn_field farm_field mud_road qwantani_dawn qwantani_morning qwantani_late_afternoon snow_field snow_field_2 scythian_tombs rocky_ridge; do
  [ -s hdr/${s}_puresky.hdr ] || curl -sf --retry 3 -o hdr/${s}_puresky.hdr $Z/polyhaven-hdris-pure-skies/main/${s}_puresky/${s}_puresky_2k.hdr; done
[ -d mvk/glTF ] || { git clone -q --depth 1 https://github.com/J-Ponzo/gltf-medieval-village-megakit $T/mvk && cp -r $T/mvk/glTF/* mvk/ && touch mvk/glTF; }
O=https://opengameart.org/sites/default/files
[ -f anim/AnimationLibrary_Godot_Standard.gltf ] || { curl -sfL -o $T/u1.zip $O/universal_animation_librarystandard.zip && unzip -qo $T/u1.zip -d $T/u1 && find $T/u1 -name "AnimationLibrary_Godot_Standard.*" -exec cp {} anim/ \; ; }
[ -f anim/ual2.glb ] || { curl -sfL -o $T/u2.zip $O/universal_animation_library_2standard.zip && unzip -qo $T/u2.zip -d $T/u2 && cp "$(find $T/u2 -name UAL2_Standard.glb | grep Unreal | head -1)" anim/ual2.glb; }
[ -f anim/Horse.fbx ] || { curl -sfL -o $T/fa.zip "$O/Farm%20Animals%20by%20%40Quaternius.zip" && unzip -qo $T/fa.zip -d $T/fa && for a in Horse Sheep Cow Pig; do cp "$(find $T/fa -name "$a.fbx" | head -1)" anim/ 2>/dev/null || true; done; }
# --- novos em "Werewolves" ---
for m in dead_quiver_trunk dead_quiver_branch_02 bark_debris_01 fir_sapling fir_sapling_medium coastal_cliff_01 coast_rocks_01; do modelo polyhaven-models-nature $m; done
for m in pine_sapling_medium pine_sapling_small mountainside namaqualand_cliff_01 namaqualand_boulders_01; do modelo polyhaven-models-nature-3 $m; done
for m in rock_face_01 rock_face_02 root_cluster_02 single_root tree_stump_02 shrub_03; do modelo polyhaven-models-nature-5 $m; done
for m in GothicBed_01 WoodenTable_01 WoodenTable_02 wooden_stool_01 vintage_cabinet_01 gallinera_table; do modelo polyhaven-models-furniture $m; done
for m in Chandelier_01 Chandelier_03 lantern_chandelier_01; do modelo polyhaven-models-lighting $m; done
modelo polyhaven-models-weapons ornate_war_hammer; for m in modular_fort_01 gate_latch_01; do modelo polyhaven-models-architecture $m; done
for s in aristea_wreck citrus_orchard citrus_orchard_road drackenstein_quarry kloofendal_43d_clear lonely_road_afternoon mpumalanga_veld quarry_01 quarry_04 qwantani_afternoon qwantani_mid_morning qwantani_moon_noon qwantani_noon qwantani qwantani_sunrise rustig_koppie sunflowers syferfontein_0d_clear syferfontein_18d_clear syferfontein_1d_clear syferfontein_6d_clear table_mountain_1 table_mountain_2; do
  [ -s hdr/${s}_puresky.hdr ] || curl -sf --retry 3 -o hdr/${s}_puresky.hdr $Z/polyhaven-hdris-pure-skies/main/${s}_puresky/${s}_puresky_2k.hdr; done
# lobo, cão e águia animados (Quaternius Animal Pack Vol.2, CC0)
[ -f anim/Wolf.fbx ] || { curl -sfL -o $T/ap2.zip "$O/Animal%20Pack%20Vol.2%20by%20%40Quaternius.zip" && unzip -qo $T/ap2.zip -d $T/ap2 && for a in Wolf Dog Eagle; do cp "$(find $T/ap2 -name "$a.fbx" | head -1)" anim/; done; }
rm -rf $T; echo "recursos prontos"
