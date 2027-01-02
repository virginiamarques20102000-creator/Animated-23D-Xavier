#!/bin/bash
# renderiza só o que falta em k30/f (4 processos, fila por pedaço)
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1; rm -f k30/f/*.trava k30/f/*.tmp.jpg
for k in 0 1 2 3; do v/bin/python k30/filme.py r > k30/r$k.log 2>&1 & done; wait; cat k30/r?.log; echo "quadros: $(ls k30/f | grep -c jpg)"
