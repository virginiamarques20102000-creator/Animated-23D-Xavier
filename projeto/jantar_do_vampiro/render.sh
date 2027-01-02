#!/bin/bash
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1 GALHOS=4
for t in 1 2 3; do rm -f k49/f/*.trava k49/f/*.tmp.jpg; v/bin/python k49/filme.py r; [ $(ls k49/f | grep -vc tmp) -ge 4305 ] && break; done; echo ACABOU
