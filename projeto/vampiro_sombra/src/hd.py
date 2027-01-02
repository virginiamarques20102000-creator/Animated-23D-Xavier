"""hd.py T... : quadros de conferência em alta, k70/hd.jpg"""
import re
s=open('k70/folha2.py').read().replace("TS=np.arange(float(A[1]),float(A[2]),float(A[0]))","TS=np.array([float(a) for a in A])").replace("k70/q.jpg","k70/hd.jpg")
exec(s)
