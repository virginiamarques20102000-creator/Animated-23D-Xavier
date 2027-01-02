"""lugar33.py — a nave por fora (de lugares.py), por dentro e a sala da Central"""
from lugares import *
import cv2
def _telas():
    r=np.random.default_rng(5)
    for i in range(9):
        a=np.zeros((256,384,3),np.uint8);a[:]=(28,16,6)
        for x in range(0,384,32): a[:,x]=(60,40,18)
        for y in range(0,256,32): a[y]=(60,40,18)
        k=i%5;x=np.arange(384)
        if k==0: [cv2.polylines(a,[np.stack([x,128+h*np.sin(x*.03*(j+1)+j)*np.exp(-((x-190)/150)**2)],1).astype(np.int32)],False,c,3,cv2.LINE_AA) for j,(h,c) in enumerate(((70,(120,255,150)),(40,(60,200,255))))]
        if k==1: [cv2.circle(a,(192,128),q,(200,170,40),2,cv2.LINE_AA) for q in(30,60,90,118)];cv2.line(a,(192,128),(270,50),(120,255,160),3,cv2.LINE_AA);cv2.circle(a,(236,90),9,(50,60,255),-1,cv2.LINE_AA)
        if k==2: [cv2.rectangle(a,(20+j*36,236),(44+j*36,236-int(r.uniform(30,200))),((60,180,255),(120,255,140),(255,180,60))[j%3],-1) for j in range(10)]
        if k==3: b=cv2.resize(cv2.imread(B+'k31/terra/earth-blue-marble.jpg'),(384,256));a=np.clip(b*1.2,0,255).astype(np.uint8)
        if k==4: [cv2.line(a,(24,24+j*22),(24+int(r.uniform(60,330)),24+j*22),(140,255,170) if j%4 else (60,90,255),6) for j in range(10)]
        cv2.imwrite(B+f'k33/t/tela{i}.png',a)
if not os.path.exists(B+'k33/t/tela8.png'): _telas()
TEL=[mat(f'tela{i}',f'k33/t/tela{i}.png',None,c=(1,1,1),em=1.5,tipo=2) for i in range(9)]
BRA=mat('luzbranca',c=(.80,.92,1.),em=4.,tipo=2);PAR=ph('parbranca','metal_plate_02',c=(1.25,1.3,1.4),ru=.6,re=.5);ESTO=mat('estofo','ph/tx/leather_white_d.jpg','ph/tx/leather_white_n.jpg',c=(.75,.78,.84),ru=.85,nf=1.6);MAE_=ph('mesa','dark_wood',c=(1.,.9,.8),ru=.35,re=1.)
# ---------- dentro da nave: corredor x -1.1..1.1, y 0..2.3, z -3..3; janela no fundo
def dentro():
    rr=random.Random(4)
    for z in range(-3,3):
        for s in(-1,1):
            for y0,y1 in((.0,.62),(.66,1.42),(1.46,2.10)):
                m=rr.choice([PAR,PAR,ESTO,PL2]) if y0 else PL2;x=s*(1.10+rr.uniform(0,.03));caixa((min(x,x+s*.2),y0+.01,z+.02),(max(x,x+s*.2),y1-.01,z+.98),m)
            caixa((s*.70-.12,2.16,z+.10),(s*.70+.12,2.20,z+.90),BRA)
            if rr.random()<.7:
                y=rr.uniform(.8,1.2);caixa((s*1.02-.06,y,z+.2),(s*1.02+.06,y+.30,z+.66),PL2);x=s*.955
                for i in range(4): poe(roda(ESF,0,.014,(x,y+.22,z+.27+i*.09)),(LVM,LVD,LAM,AMA)[(i+z)%4])
                caixa((x-.008,y+.05,z+.26),(x+.008,y+.15,z+.58),ESC)
        caixa((-1.1,2.24,z+.0),(1.1,2.34,z+.98),PAR);caixa((-1.1,-.06,z+.02),(1.1,.0,z+.98),PL2)
        for s in(-1,1): poe(*tubo3(suave([(s*1.08,1.44,z+.1),(s*.98,1.44,z+.14),(s*.98,1.44,z+.86),(s*1.08,1.44,z+.9)],16),.016,AMA,10))
    for i,(x,y) in enumerate(((-.42,2.22),(-.30,2.23),(.30,2.22),(.44,2.21))): poe(*tubo3(suave([(x,y,-3),(x+.05,y-.05,-1.2),(x-.04,y-.03,.6),(x,y,3)],50),.022,(BOR,AMA,AZU,BOR)[i],8))
    # fundo com janela redonda e porta atrás
    n=48;P=[]
    for z,ri,ro,m in((3.0,.56,2.0,PAR),):
        a=np.linspace(0,2*math.pi,n+1)
        for p,q in zip(a,a[1:]): O=np.array([ri*math.sin(p),1.25+ri*math.cos(p),z]);quad(O,np.array([ri*math.sin(q),1.25+ri*math.cos(q),z])-O,np.array([(ro-ri)*math.sin(p),(ro-ri)*math.cos(p),0]),m,(p*.6,0,q*.6,1),(0,0,-1))
        poe(*tubo3([(ri*1.03*math.sin(p),1.25+ri*1.03*math.cos(p),z-.02) for p in a],.045,ANEL,12));[poe(roda(ESF[::2],0,.016,(.65*math.sin(p),1.25+.65*math.cos(p),z-.01)),ESC) for p in a[::4]]
    caixa((-1.2,-.1,-3.1),(1.2,2.4,-3.0),PAR);poe(roda(lat([(0,.80),(.06,.78),(.10,.6),(.12,.0)],40),0,1.,(0,1.1,-3.),pit=90),PL2);poe(*tubo3([(.82*math.sin(p),1.1+.82*math.cos(p),-2.96) for p in np.linspace(0,6.284,40)],.04,AMA,10))
    for i in range(4): a=i*math.pi/2+.4;poe(*tubo3([(0,1.1,-2.84),(.30*math.sin(a),1.1+.30*math.cos(a),-2.84)],.018,ANEL,8))
    poe(*tubo3([(.30*math.sin(p),1.1+.30*math.cos(p),-2.84) for p in np.linspace(0,6.284,30)],.022,LVM and AMA,10))
dentro();guarda('dentro')
# ---------- Central: parede de telas, mesa e luminária
def sala():
    caixa((-4,-.2,2.62),(4,4,2.8),ESC);caixa((-4,-.1,-3),(4,0,3),ESC);k=0
    for j in range(3):
        for i in range(-2,3): x,y=i*1.02,.72+j*.70;quad((x-.47,y-.31,2.50),(.94,0,0),(0,.62,0),TEL[(k*4+j)%9],(0,1,1,0),(0,0,-1));caixa((x-.50,y-.34,2.51),(x+.50,y+.34,2.6),BOR);k+=1
    caixa((-1.6,.66,-.10),(1.6,.72,.62),MAE_);caixa((-1.6,.0,.0),(1.6,.66,.05),MAE_)
    for i in range(18): caixa((.42+(i%6)*.075,.72,.10+(i//6)*.08),(.48+(i%6)*.075,.745,.16+(i//6)*.08),(LVM,AMA,LVD,AZU,LAM,ESC)[(i*5)%6])
    poe(*tubo3(suave([(-.95,.72,.42),(-.98,1.10,.46),(-.80,1.42,.40)],20),.014,AMA,8));v=roda(lat([(0,.05),(.05,.09),(.16,.15),(.155,.13),(.05,.06)],24),0,1.,(-.80,1.42,.40),pit=180,rol=-20);poe(v,AMA);poe(roda(ESF,0,.055,(-.79,1.31,.40)),LAM)
sala();obj('vintage_radio_transceiver',(-.55,.72,.34),yaw=20,esc=1.);guarda('sala')
SETS['ceu']=SETS['vazio'] if 'vazio' in SETS else [(np.zeros((0,3,8),np.float32),np.zeros(0,np.int32))]*2
SETS['vazio']=SETS['ceu']
