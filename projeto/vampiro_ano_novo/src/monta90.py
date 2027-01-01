h=open('k80/cenas80.py').read().split('# ---- A: bate de cara')[0].split('\n')
aj='\n'.join(l for l in h if not l.startswith(('TB=','B0=','C0=','D0=','E0=','F0=','H0=','PLZ=')))+'\nbrilho8=None\n'+open('k80/cenas80.py').read().split('def brilho8')[1].split('# ---- H:')[0].join(['def brilho8',''])
c=open('k80/cab80.py').read();c=c[:c.index('\n_ST=(lambda')];open('k90/cab90.py','w').write(c+'\n'+open('k80/noite80.py').read()+'\n'+aj+'\n'+open('k90/noite90.py').read())
f=open('k80/filme_a.py').read().replace("_B+'k80',","_B+'k90',_B+'k80',").replace("from lugar80 import","from lugar90 import").replace("K='k80/'","K='k90/'").replace("fv('p03')+1.15","fv('v06')+2.6")
a=f.index("SEQ=[('n01'");b=f.index("\n",a);f=f[:a]+open('k90/seq.txt').read().strip()+f[b:]
open('k90/filme_a.py','w').write(f);open('k90/filme_z.py','w').write(open('k80/filme_z.py').read())
