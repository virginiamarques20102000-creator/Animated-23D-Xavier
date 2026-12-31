#!/bin/bash
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1 GALHOS=4 RW=1440
for t in 1 2 3; do rm -f k70/f/*.trava k70/f/*.tmp.jpg; v/bin/python k70/filme.py r; [ $(ls k70/f | grep -vc tmp) -ge 4219 ] && break; done; echo ACABOU
