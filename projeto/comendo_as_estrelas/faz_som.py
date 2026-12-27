s=open('k30/som.py').read()
s=s.replace("Tem alguém neste quarto: trilha","Tem alguma coisa comendo as estrelas: trilha").replace("nv/k30'","nv/k31'").replace("nv/k30/'","nv/k31/'").replace("SUS0,SUS1,FALA,RAIOS","X0,SUS,PISCA,FALA,v0,fv").replace("import corpo;PASSOS=[x for x in corpo.pisadas('08_04',20,220) if x<3.2];0;","SUS1=SUS;")
s=s.replace('atempo=1.10','atempo=1.06').replace("C_={f.__name__:a for a,f in CENAS}","C_={f.__name__:a for a,f in CENAS[::-1]}")
s=s.replace("for n,a in VOZ.items():\n    w=n[0];p=B+f'v/{n}.mp3'","for n,a in VOZ.items():\n    w=n[0];p=B+f'v/{n}.mp3'\n    if w=='p': p=B+'v/pa_3.mp3'")
s=s.replace("    elif w=='f': x=f(le(p),130","""    elif w=='p':   # o pai, pelo rádio: faixa estreita, chiado e falhas, eco largo
        x=le(p,1,'rubberband=pitch=.96:formant=preserved');x=f(f(x,[330,3100],o=3),[250,3400]);x=np.tanh(x/rms(x)*.75);q=np.arange(len(x))/SR;x*=1-.35*(np.sin(2*np.pi*7.3*q)*np.sin(2*np.pi*2.1*q)>.55);x=x+.055*f(G.normal(0,1,len(x)),[900,4200]);al,rv=.165,.34;poe(V,f(x,[300,2500])*al*.22/rms(x),a+.17,1.,.6,.6)
    elif w=='f': x=f(le(p),130""")
i=s.index("# trilha contínua");j=s.index("def drone(");s=s[:i]+"""# trilha contínua
mus('Ossuary6Air',100,0.,C['b1']+.9,.46,.05,1.);mus('DarkestChild',20,0.,C['x0']+.3,.20,.6,.4);mus('EchoesofTime',30,C['b1']-.25,C['c1']+.9,.50,.8,1.1)
mus('TheDread',30,C['c1']-.4,C['d1']+.9,.48,.8,1.2);mus('TheHouseofLeaves',40,C['d1']-.4,C['e1']+.9,.46,1.,1.2);mus('NightmareMachine',28,C['e1']-.4,C['f4']-.02,.46,1.2,.10);mus('LongNoteTwo',20,C['d2'],C['f4']-.02,.24,1.5,.10)
"""+s[j:]
i=s.index("END=SUS1-.02");j=s.index("k=int(.2*SR)\n# ---- mistura")
s=s[:i]+r'''END=C['f4']
def trovao(a,g=1.,perto=1.):
    q=q_(3.2);z=f(G.normal(0,1,len(q)),[30,200+300*perto]);e=np.exp(-q*1.1)*(1+.8*np.sin(q*7.3)*np.sin(q*3.1))*(1-np.exp(-q*40));poe(E,z/z.std()*.36*e,a,g,.1,.35);baque(a+.03,.6*g,32)
def estatica(a,b,g=.05): q=q_(b-a);z=f(G.normal(0,1,len(q)),[700,5200]);z=z/z.std()*(.35+.65*(np.interp(q,np.arange(0,b-a+.2,.06),G.random(len(np.arange(0,b-a+.2,.06))))>.35))*.4+.10*np.sin(2*np.pi*(1200+500*np.sin(q*5))*q)*(np.sin(q*9)>.6);poe(E,z*np.minimum(1,q/.03)*np.minimum(1,(b-a-q)/.05),a,g,.1,.10)
def capac(a,b,g=.05):   # respirar dentro do capacete: ar que entra e sai, abafado
    x=a;i=0
    while x<b-.3:
        d=(1.05,1.30)[i%2]*G.uniform(.92,1.08);d=min(d,b-x);q=q_(d);u=q/d;z=f(G.normal(0,1,len(q)),([420,1700],[260,1050])[i%2]);poe(E,z/z.std()*.35*np.sin(np.pi*u**(.7,.55)[i%2])**1.4,x,g*(1.,1.25)[i%2],0,.06);x+=d+(.10,.42)[i%2];i+=1
espaco=[(0.,C['b1']),(C['c1'],C['d1']),(C['d2'],END)]
for a,b in espaco: capac(a+.05,b,.075);amb(a,b,38,120,.05,.3,.10,.10,.3);amb(a,b,1500,2600,.0045,.5,.1,.1,.4)
[zum(a,.06,.32,.4*(-1)**i) for i,(a,fn) in enumerate(CENAS) if i and fn.__name__ in('a2','b1','c1','d2','d3')]
# gancho: as estrelas somem
poe(E,s(H1,.6),0.,.30,0,.5);baque(.03,.7,32);baque(ww('n0','sumiram',0),.35,36);x=C['a1b'];baque(x+.05,.55,30);bafo(x+.3,1.5,.09,-.3,.45);x=ww('n0','marte',0);baque(x+.25,.9,27);poe(E,s(RO,.42,1.6),x+.2,.13,.3,.6)
# cabo, chave e faísca
pano(C['a2']+.3,.8,.10,.3);[poe(E,s(A1+'metal_08.ogg',1.5+.2*(k%2),.16),C['a3']+.25+k*.42,.085,.2*(-1)**k,.12) for k in range(5)];[piscaL(C['a3']+x,.10) for x in(.55,1.3,1.75)];cano(C['a3']+.05,.06,.7)
# susto pequeno: o sol apagado
x=X0+.12;trovao(x,1.2,1.4);poe(E,s(H2),x,.50,0,.25);poe(E,s(H1,.8),x,.60,0,.3);baque(x,1.1,34);poe(E,s(RO,.5,1.2),x+.05,.36,0,.5)
# quintal: grilo, vento manso, pano no varal
for a,b in((C['b1'],C['c1']),(C['z1'],FIM)): grilo(a,b,.030);vento(a,b,.022)
pano(C['b2']+.4,1.,.08,.5);pano(C['b3']+.2,.9,.07,-.4);poe(E,s(MW+'wood_squeak_01.ogg',.7),C['b3']+.1,.07,.1,.3)
# a mão no planeta
x=C['c1'];baque(x+.05,.9,28);bafo(x+.2,2.2,.14,.2,.4);sobe(x+.6,x+(C['c2']-x)*.80,.10,110,520);[poe(E,s(MW+'wood_squeak_02.ogg',.28,.5),x+(C['c2']-x)*u,.20+.1*u,.3*(-1)**i,.4) for i,u in enumerate((.55,.68,.80))];trovao(x+(C['c2']-x)*.82,1.,.9);poe(E,s(A1+'slam_05.ogg',.42),x+(C['c2']-x)*.82,.34,0,.5)
# rádio
x=C['c2']+(C['c3']-C['c2'])*.42;piscaL(x,.16);bip(x+.03,.07);estatica(x,VOZ[K_['p0']]+.02,.10);estatica(VOZ[K_['p0']],fv('p0')+.15,.030);baque(x,.4,40);x=C['b5'];baque(x,1.,30);poe(E,s(H1,.55),x,.40,0,.5);desliga(fv('p0')+.12,.16)
# a luz da cozinha
x=C['d1'];d_=C['d2']-C['d1'];vento(x,x+d_,.075);[piscaL(x+d_*u,.13) for u in(.52,.58,.63)];baque(x+d_*.63,.75,30);poe(E,s('switch_02.ogg' if 0 else A1+'switch_02.ogg',.8),x+d_*.63,.20,.2,.3)
# cidades apagando
x=C['d2'];[baque(x+.7+k*.62,.28+.09*k,40-2*k) for k in range(5)];[desliga(x+.7+k*.62,.05+.012*k,.3*(-1)**k) for k in range(5)];cora(x+1.5,C['e1'],92,128,.26)
x=C['d3'];pano(x+.15,.4,.16,.2);pano(x+.7,.5,.16,-.2);zum(x+1.2,.10,.6,.2);baque(ww('n6','solto',0),.8,30);poe(E,s(H1,.6),ww('n6','solto',0),.26,0,.5)
# as duas luzes
x=C['e1'];d_=C['e2']-x
for u,g in((.51,.20),(.61,.22)): baque(x+d_*u,.85,28);sino(x+d_*u,g*.5,.8)
cora(x+.5,END,86,142,.34);bafo(C['e2']+.1,2.,.14,0,.38);sobe(C['e2'],END-.02,.11,130,760)
poe(E,s(H1,.5),PISCA,.45,0,.4);baque(PISCA+.05,1.,26);baque(PISCA+.5,.7,26)
# silêncio total; só um ar bem longe
bafo(END+.55,.45,.06,.1,.6)
bote(SUS1,1.35);poe(E,s(RO,.55,1.4),SUS1+.02,.75,0,.2);x=SUS1+.70;poe(E,s(A1+'slam_05.ogg',.55),x+.38,.8,0,.2);baque(x+.38,1.2,30)
bafo(C['z1']-.05,.6,.10,0,1.2);mus('EchoesofTime',30,C['z1']+.02,FIM,.52,.25,.35);x=C['z2'];baque(x+.55,.7,28);bafo(x+.5,.75,.10,-.3,.45)
'''+s[j:]
open('k31/som.py','w').write(s)
