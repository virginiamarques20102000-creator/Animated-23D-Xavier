cd /tmp/claude-0/s/651813703852/scratchpad; n=$#; k=$(( (n+3)/4 )); printf '%s\n' "$@" | xargs -P4 -n$k v/bin/python p6/filme.py q 2>&1 | grep -v "^[0-9.]* [a-z_]* [0-9.]*$"
v/bin/python - "$@" <<'P'
import cv2,sys,numpy as np
B='/tmp/claude-0/s/651813703852/scratchpad/p6/';L=[]
for v in sys.argv[1:]:
    a=cv2.imread(f'{B}f/{int(float(v)*24):05d}.png');a=np.zeros((1920,1080,3),np.uint8) if a is None else a
    a=cv2.resize(a,(324,576),interpolation=3);cv2.putText(a,v,(5,20),0,.6,(0,255,255),2);L.append(a)
c=6 if len(L)>5 else len(L)
while len(L)%c: L.append(L[0]*0)
cv2.imwrite(B+'m.jpg',np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)]))
P
