"""brilho.py — liga o motor ao C++ (cpp/brilho.cpp)"""
import ctypes as C,numpy as np,os
L=C.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cpp/brilho.so'));F=lambda a:np.ascontiguousarray(np.array(a,np.float32))
P=lambda a:a.ctypes.data_as(C.c_void_p)
JAN=dict(x0=-330,x1=430,y0=-2480,y1=-1620,z=2890,d=(-.22,.60,-.77),per=106,cor=(1.,.74,.50))   # cor em BGR
def cam(c): return F([*c.o,*c.R.ravel(),c.f])
def aplica(I,D,c,ant=None,vol=1.,sup=1.,halo=1.,T=0.,ob=.55,jan=JAN):
    I=np.ascontiguousarray(I);D=np.ascontiguousarray(D.astype(np.float32));H,W=I.shape[:2];h,w=D.shape;k=cam(c);j=F([jan['x0'],jan['x1'],jan['y0'],jan['y1'],jan['z'],*jan['d'],jan['per'],*jan['cor'],vol,sup,T])
    L.luz(P(I),W,H,P(D),w,h,P(k),P(j),C.c_float(halo))
    if ant is not None: a=cam(ant);L.move(P(I),W,H,P(D),w,h,P(k),P(a),C.c_float(ob))
    return I
