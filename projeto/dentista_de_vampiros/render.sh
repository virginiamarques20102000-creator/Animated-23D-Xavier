#!/bin/bash
# renderiza só o que falta em k35/f (4 processos, fila por pedaço)
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1; rm -f k35/f/*.trava k35/f/*.tmp.jpg
for k in 0 1 2 3; do v/bin/python k35/filme.py r > k35/r$k.log 2>&1 & done; wait; cat k35/r?.log; echo "quadros: $(ls k35/f | grep -c jpg)"
