"""som_l.py — episódio longo: música contínua por cena, tema de romance próprio, efeitos e vozes"""
import re,os
PF=os.environ.get("PF","l_")
B_='/caminho/do/projeto/nv/k45/'
t=open(B_+'som.py').read().split('\n')
i0=next(i for i,l in enumerate(t) if l.startswith('q=None'));i1=next(i for i,l in enumerate(t) if l.startswith('def mus('));i2=next(i for i,l in enumerate(t) if l.startswith('for n in(') and 'zum(C[n]' in l)
exec('\n'.join(t[:i0]).replace('/nv/k41/','/nv/k45/').replace("tempo.json",PF+"tempo.json").replace("C=Q['C']","C=dict(Q['C'])"))
from scipy.ndimage import uniform_filter1d as uf
defs='\n'.join(t[i1:i2]);defs='\n'.join(l for l in defs.split('\n') if not re.match(r"(mus\('|BAT,)",l));exec(defs)
F=Q['F'];SH=[]
NM=[c for c in Q['C'] if c[0][-1]!='z']
import itertools
pos={}
for j,(n,a) in enumerate(NM):
    b=NM[j+1][1] if j+1<len(NM) else FIM;m=re.match(r'(\d+)([a-c])',n);p=F[int(m[1])]['pl']['abc'.index(m[2])]
    SH.append((p,a,b,int(m[1])));pos.setdefault(p,[]).append((a,b))
X_=lambda n,k=0:pos['x:'+n][k][0]
Z_=lambda n,k=0:pos['x:'+n][k][1]
def ini(sc): return next(f for f in F if f['sc']==sc)['a']
def fv(sc,q=None): return [f for f in F if f['sc']==sc and (not q or f['q']==q)]
def fk(k): return next(f for f in F if f['k']==k)
# ---- vozes
fala=np.zeros(N);AMB={'patio2':.13,'sala3':.24,'sala2':.16,'enfermaria':.12,'cozinha':.10,'jardim':.09,'lago':.13,'quarto2':.08,'ponte':.12,'passagem':.42,'relogio':.26,'patio':.10,'ponte2':.12,'corredor':.12,'sala':.10,'arena':.12,'baile':.30,'torre':.16,'noite':.12,'gancho':.14,'quarto':.10,'cantina':.09,'biblioteca':.10}
for h in F:
    x=f(le(B+f"v/{h['arq']}.mp3",1,f"atempo={h['tp']}"+(','+h['af'] if h['af'] else '')),75,'highpass');x=x+.22*f(x,[90,220])+.25*f(x,[2500,7000]);x=x*.18/rms(x);x=np.tanh(x*1.3)/1.3
    rv=.05 if h['q']=='n' else AMB[h['sc']];g=1.
    if h['q']=='r': rv=.30
    if h['q']=='a': rv=.75;g=1.12
    if 'x:bil0' in h['pl']: rv=.28
    poe(V,x,h['V'],g,{'m':.16,'d':.12,'s':.10,'c':-.08,'l':.12,'a':.05}.get(h['q'],0),rv);i=int(h['V']*SR);e=uf((abs(x)>.02).astype(float),4800)>.05;i=max(i,0);n=min(len(e),N-i);fala[i:i+n]=np.maximum(fala[i:i+n],e[:n])
fala=uf(fala,int(.14*SR))
# ---- tema de romance: caixinha + cordas, 4 acordes
AC=[(261.6,329.6,392.,493.9),(220.,261.6,329.6,392.),(174.6,220.,261.6,349.2),(196.,246.9,293.7,392.)];ME=[659.3,784.,880.,784.,659.3,523.3,587.3,493.9]
def tema(a,b,g=.30,ps=2.3,vivo=0,k0=0):
    i=0;t_=a
    while t_<b-.15:
        d=min(ps,b-t_);ac=AC[(i+k0)%4];q=q_(d+.25)
        for p in(-.7,.7):
            x=sum(np.sin(2*np.pi*fq*q*(1+p*.0018)+.5*np.sin(q*4.6+fq))+.35*np.sin(4*np.pi*fq*q)+.18*np.sin(np.pi*fq*q) for fq in ac)/5;poe(M,x*np.minimum(1,q/.35)*np.minimum(1,(d+.25-q)/.3),t_,g*.42,p,.25)
        nt=8 if vivo else 4
        for j in range(nt):
            tt=t_+j*ps/nt
            if tt>b-.1: break
            fq=ac[(0,2,1,3,2,3,1,2)[j]]*2;q=q_(1.5);poe(M,(np.sin(2*np.pi*fq*q)+.35*np.sin(4*np.pi*fq*q)*np.exp(-q*5)+.12*np.sin(8*np.pi*fq*q)*np.exp(-q*9))*np.exp(-q*3.1)*np.minimum(1,q/.004),tt,g*.30,.35*(-1)**j,.4)
        if i%2==0 or vivo:
            fq=ME[(i+k0)%8];q=q_(2.2);poe(M,(np.sin(2*np.pi*fq*q+.25*np.sin(2*np.pi*5.2*q)*np.minimum(1,q))+.25*np.sin(4*np.pi*fq*q))*np.minimum(1,q/.05)*np.exp(-q*1.3),t_+ps*.02,g*.32,.1,.5)
        if vivo:
            for j in range(4): baque(t_+j*ps/4,.16,66)
        t_+=ps;i+=1
def tens(p,a,b,g=.55,ss=20): mus(p,ss,a,b,g,.25,.3)
# ---- efeitos soltos usados sempre com moderação

KK=[f['k'].replace('N','L') for f in F]
def has(k): return k in KK
def ka(k): return F[KK.index(k)]['a']
P_=lambda n:pos.get('x:'+n,[])
CURTO=PF=='s_'
P_i=lambda n:next(i for p,a,b,i in SH if p=='x:'+n)
# ---- trilha: (fala em que entra, faixa, início na faixa, volume); T=tema de romance
TR=[('L000','mk_NightmareMachine',35,.62),('L003','mk_Anxiety',10,.58),('L005','T',0,.38),('L007','mk_EchoesofTime',24,.60),('L008','SneakySnitch',0,.48),('L009','mk_GhostProcessional',8,.55),
('L013','HiddenAgenda',8,.56),('L017','Investigations',0,.55),('L021','RunAmok',0,.52),('L023','FluffingaDuck',0,.52),('L027','mk_Ossuary6Air',6,.56),
('L029','SneakySnitch',14,.50),('S911','T',2,.40),('S912','SneakySnitch',20,.50),('L030','RunAmok',12,.52),('L034','HiddenAgenda',30,.55),('L036','mk_Ossuary6Air',30,.62),
('L039','mk_EchoesofTime',52,.54),('L040','T',0,.40),('L046','T',2,.32),('L049','mk_Ossuary6Air',50,.52),('L052','V',0,.40),('L055','mk_GhostProcessional',30,.55),
('L056','Hyperfun',0,.52),('L059','V',2,.46),('L062','mk_Anxiety',25,.58),('L066','RunAmok',0,.48),('L067','mk_Ossuary6Air',6,.62),
('L071','SneakySnitch',30,.50),('L073','FluffingaDuck',20,.46),('L075','Investigations',10,.55),('L077','mk_TheHouseofLeaves',15,.58),('L080','mk_UnseenHorrors',12,.58),('L085','mk_EchoesofTime',10,.60),
('L086','mk_Anxiety',10,.55),('L088','mk_EchoesofTime',24,.55),('L091','T',0,.40),('L093','V',0,.46),('L097','mk_Ossuary6Air',30,.56),('L099','mk_Anxiety',25,.60),
('L100','mk_NightmareMachine',35,.60),('L102','mk_GhostProcessional',30,.56),('L103','mk_Ossuary6Air',50,.62),('S900','RunAmok',0,.60)]
if CURTO: TR=[('L000','mk_NightmareMachine',35,.62),('L003','mk_Anxiety',10,.60),('L007','mk_EchoesofTime',24,.62),('L014','HiddenAgenda',8,.60),('L021','RunAmok',0,.55),('L032','SneakySnitch',14,.55),('L046','T',2,.42),('L066','RunAmok',12,.55),('L080','mk_UnseenHorrors',12,.62),('S900','mk_NightmareMachine',60,.62)]
SEG=[x for x in TR if has(x[0])]
for j,(k,m,ss,gg) in enumerate(SEG):
    a=ka(k);b=ka(SEG[j+1][0])+.12 if j+1<len(SEG) else FIM
    if P_('esc2') and a<P_('esc2')[0][0]+.1 and b>P_('esc2')[0][1]-.3: b=F[P_i('esc2')]['e']+.1
    if m in'TV': tema(a,b,gg,1.95 if m=='V' else 2.3,m=='V',ss)
    else: mus(m,ss,a,b,gg,.08 if a>0 else .01,.25)
for sc in dict.fromkeys(f_['sc'] for f_ in F):
    if ini(sc)>.1: zum(ini(sc)+.02,.16,.45)
for j,(p,a,b,i) in enumerate(SH):
    if j and j%3==0 and p[0]!='x': zum(a,.05,.25,.3)
# ---- efeitos ligados ao plano
SU=-1.
for p,a,b,i in SH:
    p=p[2:] if p[0]=='x' else '';d=b-a
    if p=='coz1': tique(a+.05,.05,.8);tique(a+.2,.04,1.)
    if p=='scal': harpa(a+.05,.08,12,1,.06);cora(a,b,92,104,.30)
    if p=='agar0': baque(a+.1,.5,42);vento(a,b,.08)
    if p=='quei0': bote(a+.28,.30);chia(a+.28,min(b,a+1.4),.07);cristal(a+.3,.10,1.3);cora(a,b,110,120,.30)
    if p=='sol1': harpa(a+.1,.07,14,0,.08);desce(a+.2,d*.7,.04,900,300);sino(a+.05,.06,.8)
    if p=='dif2': drone(a,b,48,.10)
    if p=='avi0': povo(a,b,.05)
    if p in('rim0','rim1','rim2','rim3','pat0','rid0','apo1'): risada(a,min(d,2.4),.30 if p!='apo1' else .14,11,.5);povo(a,b,.03)
    if p=='apo0': povo(a,b,.05);[passo(a+.1+k*.38,.14,k,1.) for k in range(int(d/.38))]
    if p=='enc0': baque(a+.05,.35,48)
    if p=='gelo0':
        portaE(a+.15,.6,.12);[poe(E,s(A1+'glass_02.ogg',1.5+.2*(k%4),.3),a+.62+k*.085,.055,(-1)**k*.4,.2) for k in range(int(min(d-.7,1.3)/.085))];baque(a+.9,.7,48);vento(a+.5,b,.12)
    if p in('gelo1','gelo2'): vento(a,b,.05);cristal(a+.1,.05,1.8);[tique(a+.2+k*.09,.04,1.5) for k in range(int((d-.3)/.09))]
    if p=='lunb': lobo(a+.05,1.2,.04);zum(a+.03,.2,.5)
    if p=='can0': povo(a,b,.05);[passo(a+.1+k*.42,.12,k,1.) for k in range(int(d/.42))]
    if p=='tomb0': x=a+max(.5,d-.75);desce(x,.5,.06,900,300);poe(E,s(A1+'metal_05.ogg',1.2,.5),x+.55,.22,0,.3);zum(x,.2,.5)
    if p=='tomb1': [poe(E,f(G.normal(0,1,int(.16*SR)),[250,1800])*np.exp(-q_(.16)*22)[:int(.16*SR)],a+.03+k*.045,.22,(-1)**k*.5,.15) for k in range(13)];coro('oh',a+.3,.12)
    if p in('tomb2','cos0'): pop(a+.05,.05)
    if p=='cos0': [poe(E,f(G.normal(0,1,int(.09*SR)),[2500,8000])*np.exp(-q_(.09)*30)[:int(.09*SR)],a+.15+k*.30,.08,.2,.1) for k in range(int(d/.30))]
    if p=='cos1': harpa(a+.1,.09,14,1,.06);cora(a,b,84,92,.36)
    if p=='cos2': cora(a,b,58,52,.34)
    if p=='sai0': [passo(a+.05+k*.36,.18,k,.9) for k in range(int(d/.36))]
    if p in('jar0','jar1'): grilos(a,b,.022)
    if p=='jar1': [passo(a+k*.17,.16,k,1.2) for k in range(5)]
    if p=='esp0d': poe(E,f(G.normal(0,1,int(.4*SR)),[1500,7000])*np.exp(-q_(.4)*7)[:int(.4*SR)],a+.05,.12,.3,.2);drone(a,b,50,.09)
    if p=='cvo0': sobe(a+.1,a+1.2,.08,300,1300);harpa(a+.4,.09,16,1,.05);[asab(a+.3+k*.3,.12,.3*(-1)**k) for k in range(int(d/.3)-1)]
    if p=='cvo1': vento(a,b,.12);harpa(a+.05,.06,10,1,.06)
    if p=='cvo2': vento(a,b,.08);cora(a,b,80,60,.36)
    if p=='cca0': desce(a+.05,d,.05,1000,240);vento(a,b,.12)
    if p=='jan5': poe(E,s(A1+'glass_02.ogg',.9),a+.02,.22,0,.4);chia(a+.03,a+.4,.08);desce(a+.1,d-.1,.05,1200,260);vento(a,b,.10)
    if p=='cha0': baque(a+.3,.9,46);poe(E,f(G.normal(0,1,int(.6*SR)),[900,6000])*np.exp(-q_(.6)*6)[:int(.6*SR)],a+.28,.30,0,.2);mola(a+.42,.10,200,.6);coro('oh',a+.45,.10)
    if p=='cha1': povo(a,b,.02)
    if p=='cha3': vento(a,b,.08);baque(a+d*.6,.3,44)
    if p=='dio0': tique(a+.3,.05,.8);tique(a+.9,.05,.9);drone(a,b,48,.08)
    if p in('ped0','ped1','ped2'): drone(a,b,46,.12);cristal(a+.05,.07,.7)
    if p=='ped2': cora(a,b,72,34,.46)
    if p=='che0': bote(a+.1,.35);vento(a,b,.08)
    if p in('che1','esp1p'): cora(a,b,96,108,.44)
    if p=='mud0': vento(a,b,.06)
    if p in('unm','unl','unp','unk'): pop(a+.08,.14);harpa(a+.1,.04,8,1,.05);cora(a,b,100,104,.16)
    if p=='uni0': harpa(a+.1,.06,18,1,.05);povo(a,b,.03);cora(a,b,96,104,.26)
    if p=='chg0': portaE(a+.03,.8,.14);baque(a+.05,.7,46)
    if p=='dir3': cora(a,b,70,66,.34);drone(a,b,48,.08)
    if p=='pel0': drone(a,b,44,.12);vento(a,b,.05)
    if p in('fim0','fimS'):
        x=a if p=='fimS' else F[i]['s']-.3;baque(x,.9,36);drone(x,b-(.8 if CURTO else 1.7),45,.12);z=b-(.75 if CURTO else 1.7)+.55
        baque(z,1.0,40);(0 if CURTO else baque(z+.30,.7,40))
    if p in('luz0','luz2'): vento(a,b,.10);cristal(a+.35,.06,.8)
    if p=='sin0': sino(a+.22,.17,.55);sino(a+.95,.12,.55);baque(a+.22,.5,42);[asab(a+.1+k*.18,.10,.5*(-1)**k) for k in range(int(d/.18))]
    if p=='coracao': cora(a,b,92,100,.50)
    if p=='corS': cora(a,b,80,104,.52);harpa(a+.1,.06,12,1,.06)
    if p=='doi0': cora(a,b,104,108,.34);cora(a+.27,b,104,108,.20);harpa(a+.1,.09,16,1,.05)
    if p=='port0': ranger(a+.05,.14,1,0,1.1);poe(E,s(A1+'slam_05.ogg',.7),a+.52,.42,0,.6);baque(a+.52,1.,42);povo(a,b,.05)
    if p=='pov0': sobe(a,b-.1,.09,200,1100);povo(a,b,.05);coro('oh',a+.5,.08)
    if p=='sta0': cristal(a+.25,.12,1.5)
    if p in('sta1','caca0','fre0'):
        x0=a if p=='sta1' else a+d*.5
        [cristal(x0+k*.115,.075,1.6+.12*(k%2)) for k in range(int((b-x0)/.115))]
        if p!='sta1': cora(a,b,100,130,.38)
    if p=='sta2': cristal(a+.05,.04,1.1);vento(a,b,.05)
    if p=='cruz0': bonk(a+.42,.35);mola(a+.45,.07,240,.4)
    if p=='bat0': [(baque(a+k*.21,.15,70+25*(k%3)),poe(E,s(MW+'wood_hit_03.ogg',1.1+.2*(k%2)),a+k*.21,.055,(-1)**k*.3,.05)) for k in range(int(d/.21))]
    if p=='dirl': [passo(a+.1+k*.36,.24,k,.7) for k in range(int(d/.36))];baque(a+.05,.4,50)
    if p=='arm0': [passo(a+k*.16,.16,k,1.1) for k in range(5)];ranger(a+.1,.10,1,.2,.8);portaE(b-.35,.7,.14)
    if p in('arm1','arm2','arm3'): cora(a,b,118,128,.36 if p!='arm3' else .52)
    if p=='arm3': harpa(a+.2,.07,12,1,.06)
    if p=='arm4': drone(a,b,50,.14);[passo(a+.1+k*.55,.22,k,.6) for k in range(int(d/.55))];cora(a,b,90,120,.30)
    if p=='arm5': x=max(a+.05,F[i]['s']-.12);drone(a,x,52,.14);ranger(x-.05,.16,1,0,.6);bote(x,.55);zum(x,.2,.5)
    if p in('fot0','fot1','fot2','fot3'): papel(a+.05,.16)
    if p=='fot2': papel(a+d*.45,.26);papel(a+d*.65,.20)
    if p=='fot3': baque(a+.05,.8,42);sino(a+.05,.07,1.2)
    if p=='par0': x=a+d*.42;cora(a,x,84,46,.52);poe(E,s(MW+'wood_hit_05.ogg',1.6),x,.18,0,.4);desce(x,.8,.06,600,120);baque(x,.6,38)
    if p=='ent0': vento(a,b,.05)
    if p=='esc0': [passo(a+.1+k*.33,.16,k,.85) for k in range(int(d/.33))];vento(a,b,.06)
    if p=='esc1': [(baque(a+.05+k*1.25,.35,40),sino(a+.05+k*1.25,.045,.5)) for k in range(int(d/1.25)+1)];drone(a,b,50,.12)
    if p=='esc2': SU=max(a+.4,F[i]['e']+.25);drone(a,SU,50,.20);cora(a,SU-.05,120,175,.42);sobe(max(a,SU-1.),SU-.1,.14,300,2300);bote(SU,.90);coro('ah',SU+.06,.12,2,0,.6)
    if p=='sno0': vento(a,b,.08);[(baque(a+.05+k*1.25,.5,38),sino(a+.05+k*1.25,.07,.5)) for k in range(int(d/1.25)+1)]
    if p=='sno1': [(baque(a+.02+k*1.25,.5,38),sino(a+.02+k*1.25,.07,.5)) for k in range(int(d/1.25)+1)]
    if p in('sna0','sna1'): cristal(a+.05,.045,1.6)
    if p=='dip0': baque(a+.05,.4,38);drone(a,b,49,.07)
    if p=='dip1': drone(a,b,47,.10)
    if p=='cas0': poe(E,s(A1+'glass_02.ogg',1.) if 0 else s(A1+'metal_05.ogg',1.7,.3),a+.02,.18,0,.4);chia(a+.03,a+.4,.10);vento(a,b,.14)
    if p=='cas1': vento(a,b,.09);desce(a+.05,d,.03,900,260)
    if p=='peg0': poe(E,s(MW+'wood_hit_03.ogg',.9),a+.32,.16,0,.3);baque(a+.32,.35,50);harpa(a+.4,.09,14,1,.05)
    if p=='tor0': sino(a+.05,.12,.9)
    if p=='ab00': cora(a,b,72,80,.40)
    if p=='tri1': povo(a,b,.05);drone(a,b,50,.08)
    if p=='fil0': [passo(a+.1+k*.42,.16,k,1.15) for k in range(int(d/.42))]
    if p=='olh0': cora(a,b,70,62,.36)
    if p=='sol0': sobe(a,b-.05,.08,200,900);harpa(a+.1,.05,10,1,.08)
    if p=='and0': [passo(a+.05+k*.33,.18,k,.95) for k in range(int(d/.33))];vento(a,b,.08)
    if p=='sil0': vento(a,b,.10)
    if p=='qua0': cora(a,b,90,98,.42)
    if p=='dif0': baque(a+.05,.6,38);drone(a,b,49,.07)
    if p=='dif1': x=F[i]['s'];drone(a,x,52,.12);trovao(x-.1,.05);drone(x,FIM-.9,46,.08);sobe(FIM-2.3,FIM-1.0,.12,200,1500);baque(FIM-1.,1.2,34);cora(FIM-1.,FIM-.2,125,130,.55)
    if p=='jans': vento(a,b,.12);[asab(a+.3+k*.5,.10,.5*(-1)**k) for k in range(3)];sino(a+.1,.10)
    if p=='jan2': vento(a,b,.06);cristal(a+.1,.06,1.2)
    if p=='jan0': [asab(a+.1+k*.30,.15,.4*(-1)**k) for k in range(int(d/.3))];vento(a,b,.12);sobe(a,b,.05,300,900)
    if p=='jan1': bonk(a+.42,.6);chia(a+1.0,a+1.5,.05);desce(a+1.05,.6,.09,1200,260)
    if p=='jan3': [poe(E,s(A1+'switch_01.ogg',.7+.1*k),a+z,.25,0,.6) for k,z in enumerate((.25,.42))];baque(a+.5,.5,42);drone(a+.5,b,49,.06);cora(a+.6,b,80,90,.26)
    if p=='jan4': vento(a,b,.12);trovao(a+.1,.08)
    if p=='dire0': baque(a+.1,.4,48);tique(a+.3,.04,.8)
    if p=='gav0': ranger(a+.1,.14,1,.2,1.);poe(E,s(MW+'wood_hit_03.ogg',.9),a+d*.72,.24,0,.2);poe(E,s(A1+'switch_01.ogg',1.),a+d*.72+.25,.2,.1,.2)
    if p=='chu0': sobe(a,a+.42,.08);poe(E,s(A1+'slam_05.ogg',.9),a+.44,.40,0,.5);baque(a+.44,.8,46);povo(a,b,.04);coro('oh',a+.6,.14)
    if p=='chu1': [passo(a+.1+k*.40,.10,k,1.0) for k in range(int(d/.4))];harpa(a+.1,.06,9,1,.06);povo(a,b,.03)
    if p=='lun0': pop(a+.1,.12)
    if p=='lun1': lobo(a+.1,1.6,.06);zum(a+.05,.2,.5)
    if p=='fareja': [poe(E,f(G.normal(0,1,int(.13*SR)),[1500,6000])*np.sin(np.pi*q_(.13)/.13)[:int(.13*SR)],a+.15+k*.2,.10,.1,.1) for k in range(4)]
    if p=='ciu0': zum(a+.05,.25,.6,.5);poe(E,s(A1+'metal_05.ogg',1.9,.25),a+.15,.09,-.2,.2)
    if p=='enf0': [passo(a+.1+k*.24,.12,k,1.2) for k in range(4)]
    if p in('mon0','mon1'):
        fr=880;dd=d-.05
        if p=='mon0': q=q_(dd);poe(E,np.sin(2*np.pi*fr*q)*np.minimum(1,q/.02),a+.02,.035,0,.1)
        else: [poe(E,np.sin(2*np.pi*1180*q_(.07))*np.sin(np.pi*q_(.07)/.07),a+k*.19,.10,0,.1) for k in range(int(dd/.19))];cora(a,b,160,190,.35);[pop(a+.2+k*.23,.05,700+90*(k%3),1500) for k in range(int(d/.23))]
    if p=='enf1': harpa(a+.05,.08,14);cora(a,b,96,120,.35)
    if p=='cora0': cora(a,b,96,100,.50)
    if p=='coz0': [tique(a+.2+k*.3,.04,.7) for k in range(3)]
    if p=='far0': pop(a+.45,.2,200,500);baque(a+.5,.6,60);poe(E,f(G.normal(0,1,SR),[600,5000])*np.exp(-q_(1.)*4),a+.5,.22,0,.3)
    if p=='far2': x=a+d*.62;zum(x-.25,.18,.4,.4);baque(x,.4,70);poe(E,f(G.normal(0,1,SR//2),[600,5000])*np.exp(-q_(.5)*7),x,.2,.2,.2);mola(x+.05,.07,240,.5)
    if p=='far3': harpa(a+.1,.06,9,1,.07);coro('ah',a+.2,.02,2,0,.4)
    if p=='ded0': cristal(a+.05,.07,.8);baque(a+.05,.4,50)
    if p=='ded1': cristal(a+d*.5,.10,1.4);cora(a,b,84,96,.30)
    if p in('oih','qua1'): cora(a,b,88,110,.32)
    if p=='pega': baque(a+.04,.7,50);poe(E,s(A1+'metal_05.ogg',.9,.5),a+.03,.22,0,.3);mola(a+.15,.09,190,.6)
    if p=='liv0': desce(a+.1,.5,.07,900,300);poe(E,s(MW+'wood_hit_03.ogg',.8),a+.65,.30,0,.2);baque(a+.65,.4,60)
    if p in('liv1','liv2'): papel(a+.05,.18);cristal(a+.6,.05,1.4)
    if p=='dan0': [passo(a+.05+k*.27,.14,k,.9) for k in range(3)];zum(a+.1,.2,.5)
    if p=='duv0': sobe(a,b-.1,.08,200,900);cora(a,b,110,140,.40);[asab(a+k*.4,.08,.5*(-1)**k) for k in range(int(d/.4))]
    if p=='lag0': harpa(a+.1,.07,14,1,.07);grilos(a,b,.03)
    if p in('lag1','lag2','lagc','lags','lagsl'): poe(E,f(G.normal(0,1,int(d*SR)),[250,900])*(.5+.5*np.sin(np.arange(int(d*SR))/SR*2.4)),a,.018,0,.2)
    if p=='pato': [poe(E,np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(430,300,int(.16*SR)))/SR))*np.sin(np.pi*q_(.16)/.16)[:int(.16*SR)]*.5,a+d*.45+k*.22,.10,.1,.15) for k in range(2)]
    if p=='maol': cristal(a+d*.6,.10,1.4);cora(a,b,82,104,.35)
    if p in('ref0','ref1'): cristal(a+.05,.07,.7);baque(a+.05,.35,44);poe(E,f(G.normal(0,1,SR//4),[500,2200])*np.exp(-q_(.25)*14),a+.1,.12,.3,.4)
    if p=='lag3': [asab(a+.05+k*.34,.15,.2+k*.1) for k in range(int(d/.34))];vento(a,b,.07)
    if p=='lag4': cora(a,a+d*.5,60,50,.42);desce(a+d*.45,.7,.06,700,220);poe(E,s(MW+'wood_hit_05.ogg',1.6),a+d*.5,.14,0,.3)
    if p=='lun2': mola(a+.05,.10,240,.5);pop(a+.1,.14)
    if p=='medal': cristal(a+.05,.12,1.3);harpa(a+.05,.06,9,1,.06)
    if p=='cor0': [passo(a+.05+k*.21,.18,k,1.15) for k in range(8)]
    if p=='abr0': harpa(a+.1,.10,16,1,.05)
    if p in('abr0','abr1'): cora(a,b,78,84,.40)
    if p=='chora': [pop(a+.3+k*.35,.06,900,500) for k in range(3)]
    if p in('pas0','pas1'): [passo(a+.1+k*.30,.10,k,.8+.1*(k%3)) for k in range(int(d/.30))];drone(a,b,55,.10)
    if p=='pas3': drone(a,b,50,.18);[passo(a+.35+k*.62,.30,k,.6) for k in range(int((d-.3)/.62))];cora(a,b,95,120,.35)
    if p=='pas4': SU=b-.75;drone(a,SU,50,.22);[passo(a+.3+k*.40,.30,k,.6) for k in range(int((SU-a-.3)/.40))];cora(a,SU-.05,120,175,.42);sobe(max(a,SU-1.3),SU-.1,.15,300,2300);bote(SU,.90);coro('ah',SU+.06,.12,2,0,.6)
    if p=='pas5': [passo(a+k*.17,.20,k,1.1) for k in range(int(d/.17))];vento(a,b,.10)
    if p=='por0': baque(a+.15,.6,55)
    if p=='por1': cristal(a+.1,.08,1.);cora(a,b,70,76,.40)
    if p=='por2': cora(a,a+d*.55,90,130,.45);poe(E,s(A1+'switch_01.ogg',.6),a+d*.52,.35,0,.6);ranger(a+d*.55,.20,1,0,.7);harpa(a+d*.6,.10,16,1,.05);baque(a+d*.55,.6,44)
    if p in('rel0','rel1'): [tique(a+k*.5,.09,.7+.25*(k%2)) for k in range(int(d/.5)+1)];sino(a+.1,.10,.8)
    if p in('mae0','mae1'): cristal(a+.05,.05,1.6)
    if p=='vid0': cristal(a+d*.5,.13,1.2);harpa(a+d*.5,.08,12,1,.06);cora(a+d*.4,b,72,80,.40)
    if p=='duv1': baque(a+.05,1.,38);sobe(a,b-.1,.08,150,600);cora(a,b,110,130,.4)
    if p=='vo0': portaE(a+.05,.6,.10);[asab(a+.2+k*.4,.09,.5*(-1)**k) for k in range(int(d/.4))];[passo(a+.3+k*.6,.16,k,.7) for k in range(3)];drone(a,b,49,.12)
    if p=='vo1': drone(a,b,49,.07)
    if p=='vo2': x=F[i]['s'];drone(a,x,52,.12);cora(a,x-.15,110,150,.32);baque(x-.15,.8,38);trovao(x-.1,.05);drone(x,FIM-.6,46,.08);sobe(FIM-2.2,FIM-.85,.12,200,1500);baque(FIM-.85,1.2,34);sino(FIM-.85,.2,.8)
# ---- mistura
ir=G.normal(0,1,(int(1.5*SR),2))*np.exp(-q_(1.5)*4.2)[:,None];ir=f(f(ir,6500,'lowpass'),180,'highpass');ir/=np.sqrt((ir**2).sum(0))
from scipy.signal import oaconvolve
RV=np.stack([oaconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
du=(1-.66*fala)[:,None];de=(1-.45*fala)[:,None];X=M*1.15*du+E*.95*de+V*1.35+RV*.40*de;X=f(X,30,'highpass')
for h in F:
    i=int(h['s']*SR);j=int(h['e']*SR);v=20*np.log10(np.sqrt((V[i:j]**2).mean())/np.sqrt(((X-V*1.35)[i:j]**2).mean())*1.35)
    if v<7: print('voz baixa',h['k'],round(v,1),h['pl'])
e=np.sqrt(uf((X**2).mean(1),4800));X*=np.minimum(1,(.25/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;gn=np.ones(N)*.84;
if SU>0: gn[int(SU*SR):int((SU+1.)*SR)]=1.1;gn[int((SU-.10)*SR):int((SU-.015)*SR)]=.06
X=np.clip(X*uf(gn,240)[:,None],-.97,.97);c_=int((FIM-.12)*SR);X[c_:]*=np.linspace(1,0,N-c_)[:,None]**2
wavfile.write(B+PF+'som.wav',SR,(X*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
