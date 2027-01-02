import sys;sys.path[:0]=['k100','.']
import canto as Cn;Cn.B='k110/'
for t,d in(('s2e_2',0),('s2a_1',0),('s2d_1',0),('s2e_0',0),('s2e_2',3),('s2d_0',0),('s2c_1',4)):
    n=f'c_{t}_{d}';print(n,*Cn.faz(t,f'k110/x/{n}.wav',d,co=.13))
