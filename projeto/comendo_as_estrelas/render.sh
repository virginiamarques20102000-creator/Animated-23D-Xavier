#!/bin/bash
# renderiza só o que falta em k31/f (4 processos, fila por pedaço)
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1; rm -f k31/f/*.trava k31/f/*.tmp.jpg
for k in 0 1 2 3; do v/bin/python k31/filme.py r > k31/r$k.log 2>&1 & done; wait; cat k31/r?.log; echo "quadros: $(ls k31/f | grep -c jpg)"
