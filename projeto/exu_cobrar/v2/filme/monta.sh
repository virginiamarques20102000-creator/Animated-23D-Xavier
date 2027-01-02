# render: cada processo pega a próxima cena livre
cd /tmp/claude-0/s/651813703852/scratchpad; cat $1 | xargs -P$2 -n1 nice -n 15 v/bin/python p6/filme.py c >> p6/render.log 2>&1
