c=open('k80/lugar80.py').read();i=c.index("import gente3d as _g3;G3CON=_g3.CONV\nvila();_anc.clear()")
v=c[:i].replace('(CX0+.1,Z1-.1),(3.8,Z1-.1),(3.8,15.1)]','(CX0+.1,Z1-.1),(3.8,Z1-.1),(7.9,15.1)]');assert v!=c[:i]
open('k90/lugar90.py','w').write(v+open('k90/vila_extra.py').read()+"\nimport gente3d as _g3;G3CON=_g3.CONV\nvila();_anc.clear()\n"+open('k90/espaco90.py').read())
