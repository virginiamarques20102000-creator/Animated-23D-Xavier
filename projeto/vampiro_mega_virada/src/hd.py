"""hd.py T... : quadros de conferência em alta, k110/hd.jpg"""
import re
s=open('k110/folha2.py').read().replace("TS=np.arange(float(A[1]),float(A[2]),float(A[0]))","TS=np.array([float(a) for a in A])").replace("k110/q.jpg","k110/hd.jpg")
exec(s)
