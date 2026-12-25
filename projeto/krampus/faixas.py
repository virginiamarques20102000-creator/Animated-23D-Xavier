import sys;from filme import *
F=[i for a,b in((93,148),(232,301),(1078,1126),(1184,1233),(1418,1471),(1843,1906),(2252,2379)) for i in range(a,b)]
for i in F[int(sys.argv[1])::4]: cv2.imwrite(B+f'k9/f/{i:04d}.jpg',quadro(i/FPS,i),[1,96])
