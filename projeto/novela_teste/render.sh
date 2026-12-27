cd "$1"; for k in 0 1 2; do v/bin/python filme.py r 3 $k 1 > r$k.log 2>&1 & done; wait; ls f/0*.jpg | wc -l; grep -l Error r?.log
