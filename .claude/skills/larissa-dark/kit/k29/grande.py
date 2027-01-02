import sys;A=sys.argv[2:];o=sys.argv[1];sys.argv=['x','t']
from filme import *
r=[]
for x in A:
    i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);r.append(cv2.resize(quadro(CENAS[i][0]+(CENAS[i+1][0]-CENAS[i][0])*float(x.split(':')[1])),(540,960),interpolation=cv2.INTER_AREA))
cv2.imwrite(o,np.hstack(r))
