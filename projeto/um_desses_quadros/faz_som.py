s=open('k29/som.py').read();L=s.split('\n')
s=s.replace("sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv/k29');import filme as Fm\nfrom filme import VOZ,w as pw,K_,FIM,CENAS,ww,SUS1,FALA_FIM,GT,AB,_ix","ARG=sys.argv[:];sys.argv=['x'];sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/nv/k30','/tmp/claude-0/s/651813703852/scratchpad/nv/k29'];import filme as Fm;sys.argv=ARG\nfrom filme import VOZ,K_,FIM,CENAS,ww,SUS0,SUS1,FALA,RAIOS")
s=s.replace("B='/tmp/claude-0/s/651813703852/scratchpad/nv/k29/'","B='/tmp/claude-0/s/651813703852/scratchpad/nv/k30/'").replace('atempo=1.12','atempo=1.10').replace("x=x+.35*f(x,[70,190])","x=x+.42*f(x,[70,190])")
i=s.index("# trilha contínua");j=s.index("def drone(");s=s[:i]+"""# trilha contínua
mus('GhostProcessional',30,0.,C['b1']+1.,.50,.05,1.4);mus('Ossuary6Air',100,0.,C['c1']+1.,.30,.05,1.5);mus('EchoesofTime',30,C['b1']-.3,C['c1']+1.,.42,1.,1.4)
mus('TheDread',30,C['c1']-.5,C['d1']+1.,.46,1.,1.4);mus('TheHouseofLeaves',40,C['d1']-.4,C['e1']+.8,.44,1.2,1.2);mus('NightmareMachine',28,C['e1']-.3,C['f4']+.2,.50,1.2,.4);mus('Anxiety',40,C['e2'],C['f4']+.1,.30,1.,.3)
"""+s[j:]
i=s.index("[zum(a,.065");j=s.index("def chuva(");s=s[:i]+s[j:]
i=s.index("END=SUS1-.42");j=s.index("k=int(.2*SR)\n# ---- mistura");meu=r"""
END=SUS1-.02
def trovao(a,g=1.,perto=1.):
    q=q_(3.2);z=f(G.normal(0,1,len(q)),[35,260+500*perto]);e=np.exp(-q*1.25)*(1+.8*np.sin(q*7.3)*np.sin(q*3.1))*(1-np.exp(-q*60));poe(E,z/z.std()*.36*e,a,g,.1,.3);c=q_(.35);z=f(G.normal(0,1,len(c)),[700,7500]);poe(E,z/z.std()*.26*np.exp(-c*13)*perto,a,g,-.2,.4);baque(a+.03,.6*g,34)
def chama(a,b,g=.04): fogo(a,b,g,.2)
[zum(a,.055,.3,.4*(-1)**i) for i,(a,fn) in enumerate(CENAS) if i and fn.__name__ in('a2','a4','b1','b4','c1','d2','r_avo','r_celia','r_primo1','r_primo2','r_padrinho','e1')]
# chuva e casa velha, o tempo todo
chuva(0.,END-.9,.040);chuva(END-.9,END,.016);chuva(C['c3'],C['c4'],.085);chuva(C['c5'],C['c6'],.050);vento(0.,END-.9,.030);vento(C['c1'],C['c4'],.085);amb(0.,END,45,160,.035);chuva(C['z1'],FIM,.05);amb(C['z1'],FIM,45,160,.04)
for a,b in((0.,C['a3']),(C['b1'],C['c1']),(C['d1'],C['f4'])): chama(a,b,.035)
[tique(C['b1']+k*.5+.1,.035,.45+.05*(k%2)) for k in range(int((C['c1']-C['b1'])*2))];[tique(C['d1']+k*.5+.1,.030,.45+.05*(k%2)) for k in range(int((C['d2']-C['d1'])*2))]
# gancho
trovao(.50,.75);poe(E,s(H1,.6),0.,.26,0,.5);baque(ww('n0','quadro',0,k=0),.4,36);baque(ww('n0','sem',0),.35,34);ranger(C['a3']+.4,.11,1,.4,.55);ranger(C['a4']+.9,.10,2,-.4,.5);baque(ww('n0','qual',0),.4,34);bafo(C['a4']+.5,1.4,.05,.3)
# susto pequeno
trovao(SUS0,1.25,1.4);poe(E,s(H2),SUS0,.55,0,.2);poe(E,s(H1,.9),SUS0,.55,0,.25);baque(SUS0,1.05,38);poe(E,s(RO,.62,1.1),SUS0+.05,.30,0,.4)
# a casa da avó
trovao(ww('n1','morreu',0),.40,.4);[ranger(C['b2']+x,.20,1+i%2,-.2,.42+.05*(i%2)) for i,x in enumerate((.02,.62))];poe(E,s(MW+'wood_hit_05.ogg',.9,.2),C['b3']+.35,.10,.2,.2);pano(C['b3']+.8,.6,.10,.2);poe(E,s(A1+'metal_08.ogg',1.6,.5),C['b4']+.2,.05,-.2,.6)
PA=[x/.9 for x in corpo.pisadas('08_04',30,200) if x/.9<C['c1']-C['b5']-.05];[passo(C['b5']+x,.17,i,.85) for i,x in enumerate(PA)];ranger(C['b5']+.9,.09,1,.2,.6)
# primeira noite: respiração
bafo(C['c2']-.35,2.3,.30,-.3,.62);bafo(C['c2']+1.3,1.3,.22,-.4,.55);ranger(C['c1']+.7,.13,2,-.3,.4);baque(C['c2'],.5,30);baque(C['c3'],.35,40);trovao(ww('n2','vento',0),.55,.7)
# segunda noite
x=C['c4']+.05;baque(x,.75,36);resp(x+.02,1.2,.14,1.1);pano(x,.6,.14,.1);cora(x,C['d1'],92,118,.30);ranger(C['c4']+1.4,.16,1,-.5,.38);bafo(C['c5']+.05,.9,.08,.2,1.2);baque(C['c6']+.05,1.,32);poe(E,s(H1,.6),C['c6']+.05,.36,0,.5);rasga(C['c6']+.6,.35,.05)
# ligação
bip(C['d1']+.05,.05);amb(C['d1'],C['d2'],1500,3200,.012);[baque(C['r_'+n]+.02,.38,38+i*2) for i,n in enumerate(('avo','celia','primo1','primo2','padrinho'))];baque(C['d8'],.55,34);resp(C['d8']+.5,.9,.07,.9)
# volta e conta
trovao(ww('n4','voltei',0),.5,.6);PC=[x/.95 for x in corpo.pisadas('08_04',30,200) if x/.95<C['e2']-C['e1']-.05];[passo(C['e1']+x,.17,i,.85) for i,x in enumerate(PC)]
de_=(C['e3']-C['e2'])/6;[(zum(C['e2']+i*de_+.05,.07,.18,.3*(-1)**i),baque(C['e2']+i*de_+.03,.30+.08*i,46-2*i)) for i in range(6)];x=C['e3'];baque(x,.9,30);poe(E,s(H1,.58),x,.36,0,.5);cora(x,C['f4']+.7,104,150,.40);resp(x+.1,1.1,.10,1.2)
# o último
PF=[C['f1']+.25,C['f1']+.95,C['f1']+1.6];[passo(x,.13,i,.8) for i,x in enumerate(PF)];ranger(C['f1']+1.,.13,2,.2,.42);baque(C['f2']+.1,.6,32);bafo(C['f2']+.3,1.4,.13,-.4,.5);sobe(C['f2'],C['f4']+.05,.10,140,800);baque(C['f3']+.1,.8,29);poe(E,s(H2,.6),C['f3']+.1,.20,0,.5)
bafo(C['f4']-.55,.5,.16,.1,1.7);baque(C['f4']+.42,.5,28);rasga(C['f4']+.45,.25,.10)
bote(SUS1,1.35);rasga(SUS1,.15,.5);poe(E,s(MW+'wood_hit_03.ogg',.6),SUS1+.02,.6,0,.2)
baque(C['z1'],.6,34);mus('GhostProcessional',30,C['z1']+.05,FIM,.46,.3,.12);bafo(C['z1']+.5,1.1,.10,-.5,.6)
"""
s=s[:i]+meu.lstrip()+s[j:]
s=s.replace("print(PASSOS)","0").replace("for z in(SUS1,)]","for z in(SUS1,)]")
open('k30/som.py','w').write(s)
