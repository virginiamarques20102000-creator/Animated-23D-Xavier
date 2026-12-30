#!/bin/bash
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1 GALHOS=4
for t in 1 2 3; do rm -f k52/f/*.trava k52/f/*.tmp.jpg; v/bin/python k52/filme.py r; [ $(ls k52/f | grep -vc tmp) -ge 3321 ] && break; done; echo ACABOU
