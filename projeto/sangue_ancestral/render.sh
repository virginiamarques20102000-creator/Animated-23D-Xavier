#!/bin/bash
# renderiza só o que falta em k37/f (4 processos, fila por pedaço)
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1; rm -f k37/f/*.trava k37/f/*.tmp.jpg
for k in 0 1 2 3; do v/bin/python k37/filme.py r > k37/r$k.log 2>&1 & done; wait; cat k37/r?.log; echo "quadros: $(ls k37/f | grep -c jpg)"
