# uso: fotor.sh NOME t1..t12  (fotos em 1440x2560 -> grade)
cd /home/user/Animated-23D-Xavier/projeto/formiga; ./build.sh; P=$1; shift; L=$(echo "$@" | tr ' ' ,)
time node render.mjs cena out/$P --fotos $L --escala ${ESC:-0.5} 2>&1 | grep -v "GL Driver\|GPU stall" | tail -5
ins=""; fc=""; st=""; i=0; for t in "$@"; do f=$(printf "out/$P/foto_%.2f.png" $t); ins="$ins -i $f"; fc="$fc[$i]scale=360:-1[v$i];"; st="$st[v$i]"; i=$((i+1)); done
ffmpeg -v error -y $ins -filter_complex "${fc}${st}xstack=inputs=$i:grid=$((i<6?i:6))x$(( (i+5)/6 ))" out/$P.jpg
