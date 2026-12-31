#!/bin/bash
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1 GALHOS=4
for t in 1 2 3; do rm -f k61/f/*.trava k61/f/*.tmp.jpg; v/bin/python k61/filme.py r; [ $(ls k61/f | grep -vc tmp) -ge 3518 ] && break; done; echo ACABOU
