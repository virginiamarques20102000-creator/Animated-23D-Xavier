#!/bin/bash
cd "$(dirname "$0")/cena/js" && cat src/a_mundo.js src/b_formigas.js src/c_camera.js src/d_quadro.js > cena.js
