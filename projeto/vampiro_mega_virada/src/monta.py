import re
K='k110'
l=open('k90/lugar90.py').read();i=l.index("import gente3d as _g3;G3CON=_g3.CONV\nvila();_anc.clear()")
l=l[:i]+"import gente3d as _g3;G3CON=_g3.CONV\n"+l[i:].split("vila();_anc.clear()\n",1)[1]
h=open('k100/hosp100.py').read();h=re.sub(r"^HOSP[VR]=pega.*$","",h,flags=re.M)
open('k110/lugar110.py','w').write(l+'\n'+h+'\n'+open('k110/mega110.py').read())
f=open('k90/filme_a.py').read().replace("_B+'k90',","_B+'k110',_B+'k90',",1).replace("from lugar90 import","from lugar110 import").replace("K='k90/'","K='k110/'").replace("import c4 as C3","import c4 as C3;C3.NAO=set()")
a=f.index("SEQ=[('n01'");b=f.index("\n",a);f=f[:a]+open('k110/seq.txt').read().strip()+f[b:]
f=f.replace("FIM=round(fv('v06')+2.6,3)","FIM=65.")
i=f.index("    if s.dof>0:\n        f0=");j=f.index("\n    cm=s.cm;q=_ant",i);f=f[:i]+"    if s.dof>0: O=foco100(O,Z,s)"+f[j:];open('k110/filme_a.py','w').write(f)
open('k110/filme_z.py','w').write(open('k90/filme_z.py').read().replace('[1,92]','[1,90]').replace("k90/","k110/"))
c=open('k90/cab90.py').read();open('k110/cab110.py','w').write(c+'\n'+open('k110/luz110.py').read()+'\n'+open('k110/fila110.py').read()+'\n'+open('k110/luzm.py').read()+'\n')
