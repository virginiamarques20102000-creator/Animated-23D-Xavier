#!/bin/bash
# renderiza só o que falta em k36/f (4 processos, fila por pedaço)
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1; rm -f k36/f/*.trava k36/f/*.tmp.jpg
for k in 0 1 2 3; do v/bin/python k36/filme.py r > k36/r$k.log 2>&1 & done; wait; cat k36/r?.log; echo "quadros: $(ls k36/f | grep -c jpg)"
