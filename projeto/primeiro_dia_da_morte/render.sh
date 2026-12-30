#!/bin/bash
# renderiza só o que falta em k47/f: primeiro a rua, depois o salão (4 processos)
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NT=1
for c in cidade salao; do rm -f k47/f/*.trava k47/f/*.tmp.jpg; for k in 0 1 2 3; do CJ=$c v/bin/python k47/filme.py r > k47/r$k.log 2>&1 & done; wait; cat k47/r?.log; done; echo "quadros: $(ls k47/f | grep -c jpg)"
