#!/bin/bash
# renderiza só o que falta em k48/f: primeiro a rua, depois o salão (4 processos)
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1
for c in QU,Q2,PI PO,FI ME,PR,NO,SO; do rm -f k48/f/*.trava k48/f/*.tmp.jpg; for k in 0 1 2 3; do CJ=$c v/bin/python k48/filme.py r > k48/r$k.log 2>&1 & done; wait; cat k48/r?.log; done; echo "quadros: $(ls k48/f | grep -c jpg)"
