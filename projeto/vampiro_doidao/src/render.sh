#!/bin/bash
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1 GALHOS=4
for t in 1 2 3; do rm -f k51/f/*.trava k51/f/*.tmp.jpg; v/bin/python k51/filme.py r; [ $(ls k51/f | grep -vc tmp) -ge 3127 ] && break; done; echo ACABOU
