#!/bin/bash
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1 GALHOS=4
for t in 1 2 3; do rm -f k60/f/*.trava k60/f/*.tmp.jpg; v/bin/python k60/filme.py r; [ $(ls k60/f | grep -vc tmp) -ge 5733 ] && break; done; echo ACABOU
