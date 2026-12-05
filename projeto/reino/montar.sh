#!/bin/bash
# junta as partes do filme num arquivo só (mesmo escopo) e empacota as duas páginas
set -e; cd "$(dirname "$0")"
cat src/cabeca.ts src/elenco.ts src/mapa.ts src/corpo.ts src/acoes.ts src/planos.ts src/planos_gerados.ts src/fim.ts > src/filme.ts
E=../node_modules/.bin/esbuild
$E src/entrada.ts --bundle --format=esm --outfile=cena/video.js --log-level=warning
$E src/entrada_placas.ts --bundle --format=esm --outfile=cena/placas.js --log-level=warning
echo montado
