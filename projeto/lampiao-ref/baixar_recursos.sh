#!/bin/bash
# Baixa os recursos reais (Poly Haven, CC0) do espelho zuujis-cc0 no GitHub e os céus HDRI do three.js.
set -e; cd "$(dirname "$0")/cena/assets"
Z=https://raw.githubusercontent.com/zuujis-cc0
mkdir -p hdr; for f in quarry_01_1k.hdr spruit_sunrise_1k.hdr; do [ -f hdr/$f ] || curl -sf -o hdr/$f https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/equirectangular/$f; done
get(){ mkdir -p "ph/$(dirname "$2")"; [ -f "ph/$2" ] || curl -sf --retry 3 -o "ph/$2" "$Z/$1/main/$2"; }
for s in kloofendal_48d_partly_cloudy_puresky qwantani_dawn_puresky; do get polyhaven-hdris-pure-skies $s/${s}_2k.hdr; done
for m in boulder_01 dead_tree_trunk dry_branches_medium_01 dead_quiver_trunk didelta_spinosa; do
  get polyhaven-models-nature $m/1k/$m.bin; get polyhaven-models-nature $m/1k/${m}_1k.gltf
  for k in arm diff nor_gl; do get polyhaven-models-nature $m/1k/textures/${m}_${k}_1k.jpg; done; done
for t in dry_ground_rocks forrest_sand_01; do for k in arm diff nor_gl; do get polyhaven-textures-ground-and-terrain-2 $t/1k/${t}_${k}_1k.jpg; done; done
echo "recursos prontos"
