#!/bin/bash
# renderiza só o que falta em k46/f (4 processos, fila por pedaço)
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1; rm -f k46/f/*.trava k46/f/*.tmp.jpg
for k in 0 1 2 3; do v/bin/python k46/filme.py r > k46/r$k.log 2>&1 & done; wait; cat k46/r?.log; echo "quadros: $(ls k46/f | grep -c jpg)"
