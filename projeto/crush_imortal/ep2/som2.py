"""som_l.py — episódio longo: música contínua por cena, tema de romance próprio, efeitos e vozes"""
import re,os
PF=os.environ.get("PF","l_")
B_='/caminho/do/projeto/k42/'
t=open(B_+'som.py').read().split('\n')
i0=next(i for i,l in enumerate(t) if l.startswith('q=None'));i1=next(i for i,l in enumerate(t) if l.startswith('def mus('));i2=next(i for i,l in enumerate(t) if l.startswith('for n in(') and 'zum(C[n]' in l)
exec('\n'.join(t[:i0]).replace('/nv/k41/','/nv/k42/').replace("tempo.json",PF+"tempo.json").replace("C=Q['C']","C=dict(Q['C'])"))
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
fala=np.zeros(N);AMB={'sala2':.16,'enfermaria':.12,'cozinha':.10,'jardim':.09,'lago':.13,'quarto2':.08,'ponte':.12,'passagem':.42,'relogio':.26,'patio':.10,'corredor':.12,'sala':.10,'arena':.12,'baile':.14,'torre':.16,'noite':.12,'gancho':.14,'quarto':.10,'cantina':.09,'biblioteca':.10}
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
# ---- trilha: (fala em que entra, faixa, início na faixa, volume); T=tema de romance
TR=[('L000','mk_EchoesofTime',8,.62),('L003','RunAmok',0,.55),('L005','mk_NightmareMachine',40,.62),
('L008','SneakySnitch',0,.52),('L011','mk_GhostProcessional',8,.55),('L015','SchemingWeaselfaster',0,.50),('L017','T',0,.32),
('L018','SneakySnitch',14,.48),('L023','FluffingaDuck',0,.55),('L027','T',0,.30),('L028','Investigations',0,.55),('L031','HiddenAgenda',8,.60),('L036','T',1,.34),
('L037','DooblyDoo',0,.48),('L041','T',0,.36),('L042','Hyperfun',0,.52),('L048','T',2,.36),('L050','mk_Ossuary6Air',6,.62),
('L051','MonkeysSpinningMonkeys',0,.50),('L055','MerryGo',0,.50),('L058','T',0,.38),('L059','LocalForecastElevator',0,.45),('L061','mk_EchoesofTime',24,.52),('L063','T',1,.40),('L066','RunAmok',12,.50),('L068','mk_Ossuary6Air',30,.62),
('L072','HiddenAgenda',30,.62),('L075','mk_GhostProcessional',30,.58),('L077','mk_Anxiety',25,.55),('L079','HiddenAgenda',50,.55),
('L082','T',0,.38),('L085','Carefree',0,.45),('L091','T',2,.40),('L092','mk_EchoesofTime',10,.62),('L096','T',1,.34),('L098','mk_GhostProcessional',50,.50),('L101','T',3,.36),
('L103','SchemingWeaselfaster',20,.45),('L107','FluffingaDuck',20,.50),('L112','RunAmok',0,.45),
('L113','Carefree',30,.40),('L115','T',0,.36),('L121','V',0,.44),('L122','FluffingaDuck',40,.45),
('L124','mk_UnseenHorrors',12,.55),('L126','SneakySnitch',30,.42),('L129','mk_UnseenHorrors',30,.55),('L131','RunAmok',0,.60),('L133','mk_EchoesofTime',30,.62),
('L135','mk_EchoesofTime',52,.60),('L137','T',0,.36),('L144','V',2,.40),('L145','mk_TheHouseofLeaves',15,.55),('L148','mk_NightmareMachine',30,.70),('L149','mk_TheHouseofLeaves',40,.42),('L152','mk_NightmareMachine',60,.48),('S900','mk_NightmareMachine',35,.70)]
if CURTO: TR=[('L000','mk_EchoesofTime',8,.62),('L005','mk_NightmareMachine',40,.62),('L022','SneakySnitch',14,.50),('L023','FluffingaDuck',0,.58),('L031','HiddenAgenda',8,.62),('L041','T',0,.38),('L042','Hyperfun',0,.52),('L062','mk_EchoesofTime',24,.60),('L077','mk_Anxiety',25,.58),('L093','mk_EchoesofTime',10,.64),('L130','mk_UnseenHorrors',30,.58),('L131','RunAmok',0,.60),('L145','mk_TheHouseofLeaves',15,.6),('S900','mk_NightmareMachine',35,.70)]
SEG=[x for x in TR if has(x[0])]
for j,(k,m,ss,gg) in enumerate(SEG):
    a=ka(k);b=ka(SEG[j+1][0])+.12 if j+1<len(SEG) else FIM
    if P_('pas4') and a<P_('pas4')[0][1]<=b+.2: b=P_('pas4')[0][1]-.85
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
if CURTO: x=FIM-.62;baque(x,1.0,38);sino(x,.16,.8)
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
