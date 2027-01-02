l=open('k90/lugar90.py').read();i=l.index("import gente3d as _g3;G3CON=_g3.CONV\nvila();_anc.clear()")
l=l[:i]+"import gente3d as _g3;G3CON=_g3.CONV\n"+l[i:].split("vila();_anc.clear()\n",1)[1]
open('k100/lugar100.py','w').write(l+'\n'+open('k100/hosp100.py').read()+"\nsala();enferm();cirur();corredor();rua100();_anc.clear()\n")
f=open('k90/filme_a.py').read().replace("_B+'k90',","_B+'k100',_B+'k90',",1).replace("from lugar90 import","from lugar100 import").replace("K='k90/'","K='k100/'").replace("import c4 as C3","import c4 as C3;C3.NAO=set()")
a=f.index("SEQ=[('n01'");b=f.index("\n",a);f=f[:a]+open('k100/seq.txt').read().strip()+f[b:]
import re;f=f.replace("FIM=round(fv('v06')+2.6,3)","FIM=round(fv('v06')+2.1,3)");open('k100/filme_a.py','w').write(f)
open('k100/filme_z.py','w').write(open('k90/filme_z.py').read().replace('[1,92]','[1,90]'))
c=open('k90/cab90.py').read();open('k100/cab100.py','w').write(c+'\n'+open('k100/luz100.py').read()+'\n')
f=open('k100/filme_a.py').read();i=f.index("    if s.dof>0:\n        f0=");j=f.index("\n    cm=s.cm;q=_ant",i);f=f[:i]+"    if s.dof>0: O=foco100(O,Z,s)"+f[j:];open('k100/filme_a.py','w').write(f)
