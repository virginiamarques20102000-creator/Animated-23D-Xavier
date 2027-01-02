c=open('k61/lugar61.py').read()
c=c.replace("SEA=-46.","SEA=-2.4").replace("SOLD=np.array((-.30,.60,.74))","SOLD=np.array((-.27,.84,.47))").replace("HC=95.","HC=60.")
i=c.rindex("laje(0);laje(1)");c=c[:i]
r=open('k70/rua70.py').read();r=r[:r.index("import gente3d as _g3;G3CON")]
open('k80/lugar80.py','w').write(c+r+open('k80/vila80.py').read())
