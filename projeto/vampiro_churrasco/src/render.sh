#!/bin/bash
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1 GALHOS=4 RW=1440
for t in 1 2 3; do rm -f k80/f/*.trava k80/f/*.tmp.jpg; v/bin/python k80/filme.py r; [ $(ls k80/f | grep -vc tmp) -ge 4139 ] && break; done; echo ACABOU
