"""som_l.py — episódio longo: música contínua por cena, tema de romance próprio, efeitos e vozes"""
import re
B_='/caminho/do/projeto/nv/k41/'
t=open(B_+'som.py').read().split('\n')
i0=next(i for i,l in enumerate(t) if l.startswith('q=None'));i1=next(i for i,l in enumerate(t) if l.startswith('def mus('));i2=next(i for i,l in enumerate(t) if l.startswith('for n in(') and 'zum(C[n]' in l)
exec('\n'.join(t[:i0]).replace("tempo.json","tempo_l.json").replace("C=Q['C']","C=dict(Q['C'])"))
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
fala=np.zeros(N);AMB={'patio':.10,'corredor':.12,'sala':.10,'arena':.12,'baile':.14,'torre':.16,'noite':.12,'gancho':.14,'quarto':.10,'cantina':.09,'biblioteca':.10}
for h in F:
    x=f(le(B+f"v/{h['arq']}.mp3",1,f"atempo={h['tp']}"+(','+h['af'] if h['af'] else '')),75,'highpass');x=x+.22*f(x,[90,220])+.25*f(x,[2500,7000]);x=x*.18/rms(x);x=np.tanh(x*1.3)/1.3
    rv=.05 if h['q']=='n' else AMB[h['sc']];g=1.
    if h['q']=='r': rv=.30
    if h['q']=='v2': rv=1.1;g=1.15
    if 'x:bil0' in h['pl']: rv=.28
    poe(V,x,h['V'],g,{'m':.16,'d':.12,'s':.10,'c':-.08}.get(h['q'],0),rv);i=int(h['V']*SR);e=uf((abs(x)>.02).astype(float),4800)>.05;i=max(i,0);n=min(len(e),N-i);fala[i:i+n]=np.maximum(fala[i:i+n],e[:n])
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
for sc in dict.fromkeys(f_['sc'] for f_ in F):
    if sc!='gancho': zum(ini(sc)+.02,.16,.45)
for j,(p,a,b,i) in enumerate(SH):
    if j and j%3==0 and p[0]!='x': zum(a,.05,.25,.3)
# 0 gancho
a=0;b=X_('volta');tens('mk_NightmareMachine',0,b,.75,30);vento(0,b,.12);cora(.2,X_('cai0'),110,135,.30);[asab(.3+k*.5,.13,.5*(-1)**k) for k in range(int(X_('cai0')/.5))];sobe(X_('cai0')-1.0,X_('cai0'),.12);vento(X_('cai0'),b,.20);baque(X_('cai0'),.7,50)
for k in range(12): tique(b+k*.10,.10,1.2+.05*k)
desce(b,1.0,.10,300,1500);zum(b+.1,.25,.8)
# 1 quarto
a=ini('quarto');mm=X_('medal')-.1;fim=ini('patio');mus('Carefree',0,a,mm,.62,.05,.4)
x=X_('caixao0');ronco(x+.1,1.5,.05);x=X_('caixao1');ranger(x,.18,1,.2,1.);pop(x+.1,.14);x,y=X_('espirra'),Z_('espirra');coro('ah',y-1.0,.05,2,0,.4);poe(E,f(G.normal(0,1,SR//3),[1200,9000])*np.exp(-q_(1/3)*13),y-.75,.34,0,.3);[asab(y-.7+k*.12,.14,.4) for k in range(5)];mola(y-.6,.08,260,.5)
harpa(mm+.1,.06,9,1,.08);cristal(mm+.3,.10,1.3);tens('mk_EchoesofTime',mm,fk('X02')['a'],.55,10);tema(fk('X02')['a'],fim+.05,.26)
# 2 pátio
a=ini('patio');BA=X_('bate0')+.22;mus('RunAmok',0,a,BA,.62,.05,.02);povo(a,BA,.05);vento(a,BA,.07);[asab(a+.2+k*.4,.10,.5*(-1)**k) for k in range(12)];desce(BA-.6,.55,.09,1700,420);bonk(BA,.6);mola(BA+.10,.12,190,.7)
x=X_('riem');risada(x-.1,2.3,.60,14,.9);D0=X_('dir0');mus('MonkeysSpinningMonkeys',0,x-.1,D0-.05,.55,.1,.05);povo(x,D0,.03)
baque(D0+.2,.35,48);trovao(D0+.1,.09);y=ini('corredor');TL=X_('torrelonge');mus('SchemingWeaselfaster',0,D0+.9,TL,.55,.3,.2);tens('mk_GhostProcessional',TL,y+.05,.60,8);sino(TL+.2,.14);lobo(TL+.4,2.2,.05)
# 3 corredor
a=y;EN=X_('entra0');mus('SneakySnitch',0,a,EN+.1,.55,.1,.25);povo(a,EN,.04);[passo(a+.15+k*.435,.08,k,1.05) for k in range(int((Z_('anda1')-a)/.435))]
x=X_('freezer');cristal(x,.10,1.5);vento(x,Z_('freezer'),.10);[tique(x+.1+k*.075,.035,.8+.1*(k%3)) for k in range(18)]
portaE(EN+.1,.5,.08);PR=X_('presas');tema(EN+.1,PR,.34);harpa(EN+.35,.09,16);harpa(X_('scar'),.06,9,1,.08);cora(X_('coracao'),Z_('coracao')+.5,96,100,.55)
pop(PR+.1,.13);poe(E,s(A1+'metal_05.ogg',1.9,.25),PR+.12,.08,-.2,.2);DZ=X_('dante0');mus('FluffingaDuck',0,PR+.05,DZ,.52,.1,.2);mus('Investigations',0,DZ,ini('sala')+.05,.60,.1,.2);cristal(X_('dante1')+.7,.07,1.6)
# 4 sala
a=ini('sala');ding(a,.10);M0=X_('mesa0');poe(E,s(MW+'wood_hit_03.ogg',1.35),fk('L041')['s']-.05,.22,0,.25);mus('DooblyDoo',0,a,M0-.05,.48,.1,.1);AL=X_('alho');tema(M0-.05,AL-.35,.32);cora(M0,AL-.4,96,112,.28);grilos(AL-.3,AL+.6,.05);pop(AL+1.15,.15,350,800)
TR=X_('turmari');risada(TR,2.0,.60,14,.9);M1=X_('mesa1');mus('LocalForecastElevator',0,TR-.05,X_('morri'),.52,.1,.2);MO=X_('morri');tema(MO-.05,X_('dantesala'),.32);desce(MO+.35,.55,.08,900,260);baque(MO+.95,.4,70);mus('HiddenAgenda',8,X_('dantesala'),fk('X10')['a']+.1,.62,.1,.2);tema(fk('X10')['a'],ini('arena')+.05,.28,k0=1)
# 5 arena
a=ini('arena');SB=X_('sobe0');mus('Hyperfun',0,a,X_('cai3')+.5,.50,.1,.05);vento(a,SB,.05);x=X_('dantevoa0');[asab(x+k*.28,.12,-.4+k*.15) for k in range(6)];x=X_('dantevoa1');baque(x+.25,.5,60);x=SB;[asab(x+.2+k*.21,.09,.3*(-1)**k) for k in range(int((Z_('sobe0')-x)/.21))];x=X_('cai3');desce(x,.5,.10,1300,300);baque(x+.55,.8,56);poe(E,s(MW+'wood_hit_05.ogg',.9),x+.55,.25,0,.2);mola(x+.65,.07,170,.6)
MA_=X_('mao0');DV=fk('L065')['a'];tema(MA_-.35,DV+.05,.38);harpa(X_('mao1')+.4,.10,16,1,.05);cristal(X_('mao1')+.42,.13,1.4);cora(X_('mao1')+.4,Z_('mao1'),82,100,.32);baque(DV+.05,.4,48);mus('Carefree',30,DV+.5,ini('cantina')+.05,.52,.3,.2)
# 6 cantina
a=ini('cantina');O0=X_('oi0');O1=X_('oi1');povo(a,X_('dcan0'),.045);mus('SchemingWeaselfaster',0,a,O1,.52,.1,.03);[tique(a+k*.17,.02,1.3) for k in range(8)]
for k in(0,1): x=X_('oi1',k);mola(x,.07,240,.5);[pop(x+.12+j*.26,.05,700+90*(j%3),1500) for j in range(5)];cora(x,Z_('oi1',k),140,160,.24)
risada(X_('oi1')+.2,1.4,.30,8,.6);DC=X_('dcan0');mus('LifeofRiley',0,X_('oi2'),DC,.45,.1,.05);zum(DC,.28,.4,.6);baque(DC+.05,.5,52);mus('HiddenAgenda',30,DC+.1,X_('lenda0'),.60,.1,.25);coro('oh',X_('dcan1'),.20)
tema(X_('lenda0'),fk('X16')['a'] if any(z['k']=='X16' for z in F) else ini('biblioteca'),.36);x=X_('lenda1');[sino(x+.5+k*.9,.10) for k in range(2)]
mus('LifeofRiley',14,fk('X16')['a'],ini('biblioteca')+.05,.45,.2,.2)
# 7 biblioteca
a=ini('biblioteca');FT=X_('foto0');mus('SneakySnitch',14,a,FT,.45,.2,.2);papel(a+1.2,.12);papel(FT-.1,.18);tens('mk_Ossuary6Air',FT-.1,X_('bil0')-.4,.62,6);baque(X_('foto2')+.6,.6,46);sobe(X_('foto2')-.4,X_('foto2')+.6,.09)
x=X_('bil0');papel(x,.18);tema(x-.35,Z_('bil1')+.05,.32,k0=2);mus('SneakySnitch',30,Z_('bil1'),X_('esp0'),.42,.2,.2)
x=X_('esp0');harpa(x,.05,8,1,.07);y=X_('esp1');E2=Z_('esp2');VA=X_('esp2');SU=E2-.55;tens('mk_UnseenHorrors',x,SU-.12,.55,12);drone(y,SU-.1,55,.22);[passo(y+.30+k*.42,.30,k,.6) for k in range(3)];cora(y,SU-.08,95,175,.44);sobe(VA+.1,SU-.12,.18,300,2300);bote(SU,.90);coro('ah',SU+.06,.12,2,0,.6)
# 8 baile
a=ini('baile');ES=X_('escada');mus('MerryGo',0,a,ES,.55,.1,.3);povo(a,ini('torre'),.035);tema(ES,Z_('escada')+.3,.36);harpa(ES,.09,14,1,.06);D0_=X_('danca0');mus('HiddenAgenda',20,Z_('escada')+.3,fk('L097')['a'],.55,.15,.3);tema(fk('L097')['a'],D0_,.30);MD=X_('medal2')
S1=fk('X24')['a'];mus('MerryGo',0,D0_,S1,.66,.1,.4);tema(S1-.1,fk('L101')['a'],.40);tens('mk_GhostProcessional',fk('L101')['a'],MD,.55,8);sobe(MD,Z_('medal2')-.1,.12);chia(MD+.2,Z_('medal2'),.05);cora(MD,Z_('medal2'),110,140,.40);[sino(MD+.6+k*1.1,.13) for k in range(2)]
# 9 torre
a=ini('torre');DT=X_('dtor0');[passo(a+.2+k*.38,.07,k,1.2) for k in range(int((Z_('torre0')-a)/.38))];vento(a,DT,.045);tema(a,DT-.55,.36,2.5);harpa(X_('torre1')+.4,.07,10,1,.06);x=fk('L109')['a'];cora(x-.5,DT-.5,78,104,.52);cora_=0
tens('mk_Anxiety',DT-.1,X_('quebra0'),.75,25);[poe(E,f(G.normal(0,1,2400),[700,3500])*np.exp(-q_(.05)*60),DT+.1+k*.32,.30,.3,.6) for k in range(3)];lobo(X_('dtor1')+.2,2.4,.06);baque(DT,.6,46)
x=X_('quebra0');[poe(E,s(MW+'wood_hit_05.ogg',.6+.1*k),x+.45+k*.12,.18,0,.3) for k in range(4)];baque(x+.55,.5,40);estouro(x+.55,.10);coro('ah',x+.7,.06,2,0,.6)
y=X_('pend2',-1);cz=X_('cai0',-1);tens('mk_NightmareMachine',x+.3,y+.05,.70,50);vento(y,cz,.13);cora(y,cz,100,120,.34);tema(X_('pend4')-.2,X_('fecha'),.34,2.6,k0=1);baque(cz,.6,48);vento(cz,X_('voa0'),.20)
VO_=X_('voa0');x=X_('fecha');sobe(VO_-1.3,VO_,.12);cora(x,VO_,70,120,.45);baque(VO_,.9,52);harpa(VO_,.13,20,1,.045);cristal(VO_,.16,1.2);tema(VO_,ini('noite')+.2,.55,1.9,1);[asab(VO_+k*.5,.12,.4*(-1)**k) for k in range(8)]
# 10 noite
a=ini('noite');x=X_('pousa');baque(x+.8,.6,60);coro('oh',x+1.0,.20);DR=fk('L125')['a'];mus('LifeofRiley',0,a+.1,DR,.52,.2,.03);baque(DR+.1,.35,46);MM=fk('L128')['a'];mus('SchemingWeaselfaster',20,DR+.4,X_('maosdadas',0) if 0 else MM,.40,.2,.2);tens('mk_EchoesofTime',MM,X_('luz0'),.70,10);chia(X_('medal3'),Z_('medal3'),.04)
x=X_('luz0');y=X_('luz2');tens('mk_TheHouseofLeaves',x,FIM,.45,15);vento(x,FIM,.07);z=x+(Z_('luz0')-x)*.65;poe(E,s(A1+'switch_01.ogg',.6),z,.35,0,.8);baque(z,.8,42);drone(x,FIM-.8,49,.13);cora(X_('luz1'),FIM-1.0,70,60,.42);bafo(y-.6,1.0,.07,0,.6);baque(FIM-.95,1.1,36);sino(FIM-.95,.20,.8)
# ---- mistura
ir=G.normal(0,1,(int(1.5*SR),2))*np.exp(-q_(1.5)*4.2)[:,None];ir=f(f(ir,6500,'lowpass'),180,'highpass');ir/=np.sqrt((ir**2).sum(0))
from scipy.signal import oaconvolve
RV=np.stack([oaconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
du=(1-.66*fala)[:,None];de=(1-.45*fala)[:,None];X=M*1.15*du+E*.95*de+V*1.35+RV*.40*de;X=f(X,30,'highpass')
for h in F:
    i=int(h['s']*SR);j=int(h['e']*SR);v=20*np.log10(np.sqrt((V[i:j]**2).mean())/np.sqrt(((X-V*1.35)[i:j]**2).mean())*1.35)
    if v<7: print('voz baixa',h['k'],round(v,1),h['pl'])
e=np.sqrt(uf((X**2).mean(1),4800));X*=np.minimum(1,(.25/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;gn=np.ones(N)*.84;gn[int(SU*SR):int((SU+1.)*SR)]=1.1;gn[int((SU-.20)*SR):int((SU-.015)*SR)]=.06;X=np.clip(X*uf(gn,240)[:,None],-.97,.97);c_=int((FIM-.25)*SR);X[c_:]*=np.linspace(1,0,N-c_)[:,None]**2
wavfile.write(B+'som_l.wav',SR,(X*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
