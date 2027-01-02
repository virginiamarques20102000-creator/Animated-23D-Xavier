"""hd.py T... : quadros de conferência em alta, k100/hd.jpg"""
import re
s=open('k100/folha2.py').read().replace("TS=np.arange(float(A[1]),float(A[2]),float(A[0]))","TS=np.array([float(a) for a in A])").replace("k100/q.jpg","k100/hd.jpg")
exec(s)
