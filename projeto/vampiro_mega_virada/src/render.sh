#!/bin/bash
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1 GALHOS=4 RW=1440
for t in 1 2 3; do rm -f k110/f/*.trava k110/f/*.tmp.jpg; v/bin/python k110/filme.py r; [ $(ls k110/f | grep -vc tmp) -ge 3900 ] && break; done; echo ACABOU
