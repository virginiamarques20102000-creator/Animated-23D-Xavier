#!/bin/bash
# renderiza só os quadros que ainda não existem em k29/f (4 processos). Para refazer uma cena, apague os quadros dela antes.
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
n=$(v/bin/python -c "import sys;sys.path.insert(0,'k29');sys.argv=['x','t'];import filme as F;print(int(F.FIM*F.FPS))" | tail -1)
for k in 0 1 2 3; do v/bin/python k29/filme.py $k 4 0 $n > k29/r$k.log 2>&1 & done; wait; cat k29/r?.log; echo "quadros: $(ls k29/f | grep -vc tmp) de $n"
