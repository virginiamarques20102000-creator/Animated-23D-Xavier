#!/bin/bash
# renderiza só o que falta em k34/f (4 processos, fila por pedaço)
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1; rm -f k34/f/*.trava k34/f/*.tmp.jpg
for k in 0 1 2 3; do v/bin/python k34/filme.py r > k34/r$k.log 2>&1 & done; wait; cat k34/r?.log; echo "quadros: $(ls k34/f | grep -c jpg)"
