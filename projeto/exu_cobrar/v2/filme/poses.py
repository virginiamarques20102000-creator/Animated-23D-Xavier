"""poses.py — prepara as poses desenhadas inteiras: recorta, tira a cabeça original (entra a cabeça animada) e acerta a cor da roupa"""
import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/p6')
from quadro import *
S16=lambda P:np.array([(x*1.6,y*1.6) for x,y in P],np.int32)
D=dict(
 encolhe_1=dict(sem=[(10,10),(60,500),(300,60),(560,60),(700,300),(745,300),(700,900),(560,900),(100,900),(384,1000),(380,1250),(60,1250),(700,1250),(20,1090),(745,1130),(560,1110),(300,1110),(100,1100),(230,1000)],tol=20,cab=[(178,18),(292,18),(290,120),(262,186),(218,182),(192,130)]),
 pose_bebe=dict(sem=[(10,10),(750,60),(120,250),(8,1300),(30,900)],tol=13),
 pose_danca=dict(sem=[(10,10),(750,10),(10,700),(750,700),(10,1330),(750,1330),(368,1000),(368,1290),(200,600)],tol=16,cab=[(185,20),(325,20),(325,125),(292,178),(250,190),(222,160),(185,120)]),
 pose_implora=dict(sem=[(10,10),(750,10),(20,1330),(755,1330),(20,500)],tol=14,cab=[(155,45),(335,45),(330,215),(290,288),(212,288),(168,230)]),
 ajoelha_1=dict(sem=[(10,10),(750,10),(10,700),(750,700),(20,1300),(740,1300),(385,1000)],tol=26,cab=[(190,75),(292,75),(292,200),(272,232),(214,232),(190,200)]),
 corpo_f1=dict(sem=[(10,10),(100,200),(60,330),(330,30),(180,160),(560,60),(560,200),(740,200),(660,300),(740,700),(600,600),(600,900),(500,900),(150,700),(100,850),(60,1200),(300,1250),(600,1200),(250,850),(40,700),(530,1000),(30,1000),(700,1000)],tol=20,cab=[(190,20),(315,20),(312,130),(285,196),(252,200),(212,150)]))
FORA=dict(encolhe_1=[[(608,0),(767,0),(767,1343),(608,1343)],[(520,1000),(620,1000),(620,1130),(520,1100)],[(380,0),(440,0),(440,40),(380,40)],[(270,80),(312,80),(312,205),(270,205)],[(540,728),(526,728),(526,800),(545,840)]],pose_danca=[[(0,1200),(238,1200),(238,1238),(0,1238)],[(356,1200),(414,1200),(414,1238),(356,1238)]],
 ajoelha_1=[[(172,1106),(190,1062),(290,1050),(460,1048),(575,1056),(592,1106),(592,1130),(172,1130)]],
 corpo_f1=[[(146,412),(180,404),(245,398),(257,420),(262,440),(240,470),(205,494),(176,497),(186,560),(198,578),(200,640),(190,760),(150,900),(130,900)],[(512,528),(560,526),(580,545),(580,1010),(560,1010),(530,645)],[(556,396),(572,392),(592,430),(578,440)],[(700,190),(728,190),(722,470),(706,455)],[(704,562),(735,562),(735,1020),(704,1020)],[(196,606),(272,606),(284,650),(288,760),(200,760)]])
PESC=dict(encolhe_1=[(212,100),(248,100),(262,196),(208,184)],pose_implora=[(208,180),(292,180),(298,292),(202,292)],pose_danca=[(216,120),(258,120),(262,196),(222,186)],corpo_f1=[(226,100),(288,100),(300,200),(216,176)])   # pescoço por trás da gola
PELE=dict(encolhe_1=(210,790),pose_implora=(130,740),pose_danca=(70,220),corpo_f1=(60,540))
def faz(n):
    d=D[n];im=cv2.imread(A6+n+'.png')
    if n=='pose_bebe':   # tira o segundo bico da garrafa; camisa branca encardida
        cv2.fillPoly(im,[S16([(108,172),(158,172),(158,214),(146,222),(120,206),(108,206)])],tuple(int(v) for v in im[250,120]));cv2.line(im,(int(112*1.6),int(207*1.6)),(int(146*1.6),int(224*1.6)),(16,12,16),8,cv2.LINE_AA)
        h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int);m=((h[...,0]>50)&(h[...,0]<100)&(h[...,1]>12)&(h[...,1]<90)&(h[...,2]>110)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1)[...,None];im=np.clip(im*(1-m)+im.mean(2,keepdims=True)*np.array([1.05,1.12,1.16])*m,0,255).astype(np.uint8)
    if n=='pose_bebe': h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int);X=np.mgrid[:im.shape[0],:768][1];m=((h[...,0]<16)&(h[...,1]>75)&(h[...,2]>70)&(X<275)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1)[...,None];im=np.clip(im*(1-m)+im*np.array([.62,.64,.72])*m,0,255).astype(np.uint8)
    if n in('corpo_f1','encolhe_1'): h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int);m=((h[...,0]>80)&(h[...,0]<115)&(h[...,1]>45)&(h[...,2]>120)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1)[...,None];im=np.clip(im*(1-m)+im.max(2,keepdims=True)*np.array([.86,.92,.94])*m,0,255).astype(np.uint8)
    if n in('pose_danca','corpo_f1','encolhe_1'): h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int);m=((h[...,0]>10)&(h[...,0]<26)&(h[...,1]>45)&(h[...,1]<130)&(h[...,2]>120)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1)[...,None];im=np.clip(im*(1-m)+(im*.45+im.mean(2,keepdims=True)*np.array([.88,.98,1.06])*.55)*m,0,255).astype(np.uint8)
    al=recorta(cv2.imread(A6+n+'.png') if n!='pose_bebe' else im,d['sem'],d['tol'])
    if 'cab' in d: m=np.zeros(al.shape,np.uint8);cv2.fillPoly(m,[S16(d['cab'])],255);al=al*(1-cv2.GaussianBlur(m,(0,0),1).astype(np.float32)/255)
    if n in FORA:
        m=np.zeros(al.shape,np.uint8)
        for q in FORA[n]: cv2.fillPoly(m,[np.array(q,np.int32)],255)
        al=al*(1-cv2.GaussianBlur(m,(0,0),.8).astype(np.float32)/255)
    if n=='encolhe_1': m=np.zeros(al.shape,np.uint8);cv2.fillPoly(m,[np.array([(350,620),(470,620),(440,700),(405,664),(372,700)],np.int32)],255);al=np.maximum(al,cv2.GaussianBlur(m,(0,0),1).astype(np.float32)/255)
    if n in PESC:
        q,cor=S16(PESC[n]),np.array(im[PELE[n][1],PELE[n][0]],float)*.80;L=im.copy();m=np.zeros(al.shape,np.uint8);cv2.fillPoly(m,[q],255);cv2.fillPoly(L,[q],tuple(cor))
        for a_,b_ in((0,3),(1,2)): cv2.line(L,tuple(int(v) for v in q[a_]),tuple(int(v) for v in q[b_]),(16,12,16),7,cv2.LINE_AA);cv2.line(m,tuple(int(v) for v in q[a_]),tuple(int(v) for v in q[b_]),255,7,cv2.LINE_AA)
        m=cv2.GaussianBlur(m,(0,0),.7).astype(np.float32)/255;v=(m*(1-al))[...,None];im=(im*(1-v)+L*v).astype(np.uint8);al=np.maximum(al,m)
    np.savez_compressed(A6+f'../{n}.npz',a=(al*255).astype(np.uint8));cv2.imwrite(A6+f'{n}_p.png',im);x=A6+f'x_{n}_p.png';os.path.exists(x) and os.remove(x);return im,al
if __name__=='__main__':
    L=[]
    for n in (sys.argv[1:] or D): i,a=faz(n);a=a[...,None];L.append(cv2.resize(i*a+np.array([140,60,160])*(1-a),(480,840)))
    cv2.imwrite(B_+'/p6/m.jpg',np.hstack(L).astype(np.uint8))
