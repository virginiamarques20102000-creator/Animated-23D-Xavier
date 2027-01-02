"""gente.py — elenco com o Caio menino (k=21: sem rugas, traço de criança)"""
import sys,re
_B='/tmp/claude-0/s/651813703852/scratchpad/nv/';s=open(_B+'k29/elenco.py').read()
s=s.replace("mul=est in(2,4);h=","mul=est in(2,4) or k==21;h=").replace("mul and forma(c,oval(s*14,58","mul and k!=21 and forma(c,oval(s*14,58").replace("'#b03a48' if mul else","'#b03a48' if mul and k!=21 else").replace("if mul: traco(c,[(x-s*30","if mul and k!=21: traco(c,[(x-s*30").replace("[12,16,5] if mul","[14,18,6] if k==21 else [12,16,5] if mul").replace("if k!=13 else '#2f9a55'","if k not in(13,21) else '#2f9a55'")
s=s.replace("(s*74,160+jw*.6)],48),S,","(s*74,160+jw*.6)],48),A if k==21 else S,");s=s.replace("(3,'#7c7880',1,'#3a68a0',1,1.03)]","(3,'#7c7880',1,'#3a68a0',1,1.03),(3,'#1a1014',6,'#e0982c',0,1.08)]")
exec(compile(s,'gente_elenco','exec'))
def menino(c,t,ab=.95,ox=0,oy=0,sorri=.3,maos=None,boca=0.,refl=None):
    pessoa(c,t,21,0,0,boca,ab,ox,oy,0,0,sorri,pernas=-1,maos=maos,refl=refl,treme=0);c.save();c.translate(6*noi(t*1.3,61),1500-1500+216);c.rotate(3*noi(t*.75,66));c.scale(1.34,1.34);c.translate(0,-216);cabecaG(c,t,21,.06*noi(t*1.1,81),0,boca,ab,ox,oy,0,0,sorri,0,0,refl);c.restore()
