"""texturas pintadas: cartazes, TV, placa, monitor, piso"""
import numpy as np,cv2,skia,math
T='k100/t/';r=np.random.default_rng(3)
def S(w,h,c): s=skia.Surface(w,h);k=s.getCanvas();k.clear(skia.ColorSetRGB(*c));return s,k
P=lambda c,st=0,w=0:skia.Paint(Color=skia.ColorSetRGB(*c),AntiAlias=True,Style=skia.Paint.kStroke_Style if st else skia.Paint.kFill_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)
def sal(s,n,gr=5): a=s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].astype(float);h,w=a.shape[:2];z=cv2.resize(r.normal(0,1,(h//24,w//24)),(w,h),interpolation=cv2.INTER_CUBIC)[...,None];cv2.imwrite(T+n+'.jpg',np.clip(a*(1+.035*z)+r.normal(0,gr,a.shape[:2]+(1,)),0,255),[1,93])
def cor(k,x,y,e,p): q=skia.Path();q.moveTo(x,y+.9*e);q.cubicTo(x-1.5*e,y-.1*e,x-.8*e,y-1.1*e,x,y-.35*e);q.cubicTo(x+.8*e,y-1.1*e,x+1.5*e,y-.1*e,x,y+.9*e);k.drawPath(q,p)
def gota(k,x,y,e,p): q=skia.Path();q.moveTo(x,y-1.25*e);q.cubicTo(x+.35*e,y-.5*e,x+.85*e,y-.1*e,x+.8*e,y+.35*e);q.cubicTo(x+.75*e,y+1.1*e,x-.75*e,y+1.1*e,x-.8*e,y+.35*e);q.cubicTo(x-.85*e,y-.1*e,x-.35*e,y-.5*e,x,y-1.25*e);k.drawPath(q,p)
# cartaz 1: gota sorrindo
s,k=S(768,1024,(247,226,180));k.drawRect(skia.Rect.MakeLTRB(34,34,734,990),P((196,52,42),1,16));k.drawCircle(384,520,300,P((250,178,70)));gota(k,384,560,210,P((205,30,38)))
for x in(-70,70): k.drawCircle(384+x,560,40,P((255,255,255)));k.drawCircle(384+x+8,566,19,P((20,15,20)))
q=skia.Path();q.moveTo(300,650);q.quadTo(384,740,468,650);k.drawPath(q,P((30,10,14),1,16));k.drawOval(skia.Rect.MakeXYWH(300,420,34,70),P((255,170,160)));sal(s,'cart1')
# cartaz 2: coração com braço forte
s,k=S(768,1024,(120,196,186));[k.drawLine(384,512,384+900*math.cos(a),512+900*math.sin(a),P((142,212,200),1,60)) for a in np.arange(0,6.28,.52)];cor(k,384,500,230,P((222,48,60)));cor(k,384,500,230,P((90,16,24),1,16))
for x in(-75,75): k.drawCircle(384+x,470,36,P((255,255,255)));k.drawCircle(384+x,476,18,P((20,15,20)))
q=skia.Path();q.moveTo(310,560);q.quadTo(384,630,458,560);k.drawPath(q,P((60,8,16),1,15));k.drawRect(skia.Rect.MakeLTRB(28,28,740,996),P((250,246,226),1,18));sal(s,'cart2')
# cartaz 3: silêncio (dedo na boca)
s,k=S(768,1024,(232,214,176));k.drawOval(skia.Rect.MakeXYWH(184,230,400,520),P((226,164,126)));q=skia.Path();q.moveTo(184,430);q.cubicTo(150,100,620,100,584,430);q.cubicTo(520,260,260,260,184,430);k.drawPath(q,P((96,46,30)));q=skia.Path();q.moveTo(210,250);q.lineTo(230,130);q.lineTo(538,130);q.lineTo(558,250);q.close();k.drawPath(q,P((250,250,246)));cor(k,384,195,34,P((210,40,46)))
for x in(-90,90): k.drawLine(384+x-36,470,384+x+36,470,P((40,20,20),1,12));k.drawArc(skia.Rect.MakeXYWH(384+x-34,450,68,50),0,180,False,P((40,20,20),1,9))
k.drawOval(skia.Rect.MakeXYWH(330,610,108,56),P((190,50,56)));k.drawRoundRect(skia.Rect.MakeXYWH(354,560,60,330),30,30,P((214,146,108)));k.drawRoundRect(skia.Rect.MakeXYWH(354,560,60,330),30,30,P((120,66,46),1,8));k.drawRect(skia.Rect.MakeLTRB(28,28,740,996),P((60,110,104),1,20));sal(s,'cart3')
# TV: desenho antigo passando (barras coloridas)
s,k=S(512,384,(10,10,12));C=[(200,200,196),(200,196,40),(40,196,196),(40,190,60),(196,40,190),(200,44,40),(40,50,200)]
for i,c in enumerate(C): k.drawRect(skia.Rect.MakeXYWH(i*512/7,0,74,270),P(c))
for i in range(7): k.drawRect(skia.Rect.MakeXYWH(i*512/7,270,74,114),P((20+i*34,)*3))
a=s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].astype(float);a[::3]*=.6;cv2.imwrite(T+'tv.jpg',a,[1,94])
# placa HOSPITAL
s,k=S(1600,300,(12,88,92));f=skia.Font(skia.Typeface('DejaVu Sans',skia.FontStyle.Bold()),190);t='HOSPITAL';w=f.measureText(t);k.drawString(t,(1600-w)/2+6,222,f,P((8,50,52)));k.drawString(t,(1600-w)/2,214,f,P((255,246,214)));k.drawRect(skia.Rect.MakeLTRB(14,14,1586,286),P((255,220,150),1,10));sal(s,'placa',2)
# piso de ladrilho quadriculado gasto
n=2048;a=np.zeros((n,n,3));q=n//4;yy,xx=np.mgrid[0:n,0:n];c=((xx//q+yy//q)%2)[...,None];nz=lambda g:cv2.resize(r.normal(0,1,(g,g)),(n,n),interpolation=cv2.INTER_CUBIC)
a=c*np.array([196,214,222.])+(1-c)*np.array([96,128,70.]);sp=r.random((n//3,n//3));sp=cv2.resize(sp,(n,n),interpolation=cv2.INTER_LINEAR);a*=1+.16*((sp>.80)*1.-(sp<.2)*1.)[...,None];a*=(1+.05*nz(9)+.05*nz(40))[...,None];tl=r.normal(0,.035,(4,4));a*=1+cv2.resize(tl,(n,n),interpolation=cv2.INTER_NEAREST)[...,None]
g=np.minimum(np.minimum(xx%q,q-xx%q),np.minimum(yy%q,q-yy%q));j=np.clip(1-g/5,0,1)[...,None];a=a*(1-j*.72);cv2.imwrite(T+'piso.jpg',np.clip(a,0,255),[1,94]);hgt=-np.clip(1-g/7,0,1)*5+nz(60)*.25;N=np.dstack([np.ones_like(hgt),cv2.Sobel(hgt,6,0,1)/8*1.,-cv2.Sobel(hgt,6,1,0)/8]);N/=np.linalg.norm(N,axis=2,keepdims=True);cv2.imwrite(T+'piso_n.jpg',N*127.5+127.5,[1,95]);ru=np.clip(60+26*nz(14)+34*np.clip(nz(50),0,2)+j[...,0]*130,18,255);cv2.imwrite(T+'piso_r.png',np.dstack([0*ru,ru,np.full_like(ru,255)]))
# azulejo antigo (branco, junta cinza)
n=1024;q=n//6;yy,xx=np.mgrid[0:n,0:n];g=np.minimum(np.minimum(xx%q,q-xx%q),np.minimum(yy%q,q-yy%q)).astype(float);nz=lambda g_:cv2.resize(r.normal(0,1,(g_,g_)),(n,n),interpolation=cv2.INTER_CUBIC);a=np.full((n,n),236.)*(1+.02*nz(7)+.012*nz(60))*(1+cv2.resize(r.normal(0,.03,(7,7)),(7*q,7*q),interpolation=cv2.INTER_NEAREST)[:n,:n]);j=np.clip(1.6-g/3,0,1);a=a*(1-j*.55);cv2.imwrite(T+'azu.jpg',np.clip(np.dstack([a*.985,a,a*.99]),0,255),[1,94]);h_=np.minimum(g,9)*.9;N=np.dstack([np.ones_like(h_),cv2.Sobel(h_,6,0,1)/8,-cv2.Sobel(h_,6,1,0)/8]);N/=np.linalg.norm(N,axis=2,keepdims=True);cv2.imwrite(T+'azu_n.jpg',N*127.5+127.5,[1,95]);ru=np.clip(34+14*nz(20)+j*170,10,255);cv2.imwrite(T+'azu_r.png',np.dstack([0*ru,ru,np.full_like(ru,255)]))
# pano de bolinha / xadrez do avental
s,k=S(512,512,(214,232,228));[k.drawCircle(x*64+32*(y%2),y*64,9,P((70,140,150))) for x in range(9) for y in range(9)];sal(s,'bol',3)
cv2.imwrite('k100/x/pint.jpg',np.hstack([cv2.resize(cv2.imread(T+f),(300,400)) for f in('cart1.jpg','cart2.jpg','cart3.jpg','tv.jpg','placa.jpg','piso.jpg','azu.jpg','bol.jpg')]))
