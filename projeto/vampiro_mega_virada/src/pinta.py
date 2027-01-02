import numpy as np,cv2,skia,math,sys
src=open('k100/pinta.py').read().split("# cartaz 1")[0].replace("k100/t/","k110/t/");exec(src)
TF=lambda z,b=1:skia.Font(skia.Typeface('DejaVu Sans',skia.FontStyle.Bold() if b else skia.FontStyle.Normal()),z)
def tx(k,t,x,y,z,c,cen=1,st=None):
    f=TF(z);w=f.measureText(t);x=x-w/2 if cen else x
    if st: k.drawString(t,x,y,f,P(st,1,z*.13))
    k.drawString(t,x,y,f,P(c))
SO=(7,13,21,33,40,42)
def morc(k,x,y,e,p):
    q=skia.Path();q.moveTo(x,y-.35*e);q.lineTo(x+.14*e,y-.55*e);q.lineTo(x+.2*e,y-.25*e);q.cubicTo(x+.6*e,y-.75*e,x+1.1*e,y-.5*e,x+1.4*e,y+.1*e);q.cubicTo(x+1.05*e,y-.12*e,x+.9*e,y+.05*e,x+.75*e,y+.3*e);q.cubicTo(x+.55*e,y+.05*e,x+.25*e,y+.2*e,x,y+.65*e)
    q.cubicTo(x-.25*e,y+.2*e,x-.55*e,y+.05*e,x-.75*e,y+.3*e);q.cubicTo(x-.9*e,y+.05*e,x-1.05*e,y-.12*e,x-1.4*e,y+.1*e);q.cubicTo(x-1.1*e,y-.5*e,x-.6*e,y-.75*e,x-.2*e,y-.25*e);q.lineTo(x-.14*e,y-.55*e);q.close();k.drawPath(q,p)
def trevo(k,x,y,e,c):
    for a in range(4): k.save();k.translate(x,y);k.rotate(45+a*90);cor(k,0,-.62*e,.52*e,P(c));k.restore()
    k.drawLine(x,y,x+.35*e,y+1.3*e,P(c,1,.13*e))
# bilhete (folha) 1200x800
def bil(k,w,h,tit=True):
    k.drawRect(skia.Rect.MakeWH(w,h),P((250,244,214)));k.drawRect(skia.Rect.MakeWH(w,150),P((16,128,74)));tx(k,'BILHETE DA VIRADA',w/2+40,104,66,(255,240,170));trevo(k,90,70,46,(190,240,120))
    for i in range(60):
        x=70+(i%10)*(w-140)/9;y=215+(i//10)*86
        if i+1 in SO: k.drawCircle(x,y-10,39,P((226,40,46)));tx(k,f'{i+1:02d}',x,y+6,42,(255,255,255))
        else: k.drawCircle(x,y-10,37,P((16,128,74),1,4));tx(k,f'{i+1:02d}',x,y+5,38,(30,70,54))
    for i in range(70): z=5+6*((i*7)%3);k.drawRect(skia.Rect.MakeXYWH(60+i*(w-120)/70,722,z,56),P((30,30,34)))
s,k=S(1200,800,(250,244,214));bil(k,1200,800);sal(s,'bil',3)
# papel do baseado: os números do bilhete impressos em volta
s,k=S(1024,1024,(252,240,200))
for a in range(8):
    for b in range(8):
        n=(a*9+b*13+7)%60+1;n=SO[(a*3+b)%6] if (a+b)%2==0 else n;x,y=64+128*a,64+128*b
        k.save();k.translate(x,y);k.rotate(90)
        if n in SO: k.drawCircle(0,0,55,P((222,26,36)));tx(k,f'{n:02d}',0,23,64,(255,255,255))
        else: k.drawCircle(0,0,52,P((10,120,66),1,7));tx(k,f'{n:02d}',0,21,58,(12,84,50))
        k.restore()
sal(s,'bilj',3)
# dinheiro do vampiro
s,k=S(1024,464,(226,196,96));k.drawRect(skia.Rect.MakeLTRB(18,18,1006,446),P((24,112,70),1,14));k.drawRect(skia.Rect.MakeLTRB(44,44,980,420),P((24,112,70),1,5))
for i in range(22): k.drawOval(skia.Rect.MakeLTRB(300-i*9,232-130-i*3,724+i*9,232+130+i*3),P((150,160,70),1,2))
k.drawOval(skia.Rect.MakeLTRB(352,76,672,388),P((244,226,150)));k.drawOval(skia.Rect.MakeLTRB(352,76,672,388),P((24,112,70),1,10));morc(k,512,226,104,P((160,24,30)))
for x,y in((160,140),(864,140),(160,392),(864,392)): tx(k,'100',x,y,90,(18,92,58))
sal(s,'nota',3)
# cheque
s,k=S(1200,540,(214,236,220))
for i in range(40): k.drawLine(0,i*14,1200,i*14+120*math.sin(i),P((196,224,206),1,3))
k.drawRect(skia.Rect.MakeLTRB(20,20,1180,520),P((18,92,70),1,12));trevo(k,110,110,50,(36,140,80));tx(k,'CHEQUE PREMIADO',200,112,58,(18,80,62),0);k.drawRoundRect(skia.Rect.MakeLTRB(560,150,1140,262),16,16,P((255,252,226)));tx(k,'300.000.000',850,232,78,(190,26,30));tx(k,'pague ao vampiro',70,330,46,(40,70,60),0);k.drawLine(70,352,1130,352,P((60,100,90),1,4));k.drawLine(640,460,1130,460,P((60,100,90),1,4))
q=skia.Path();q.moveTo(660,445);[q.cubicTo(690+i*62,350,700+i*62,500,735+i*62,410+10*(i%2)) for i in range(6)];k.drawPath(q,P((30,40,150),1,7));morc(k,190,440,60,P((160,24,30)));sal(s,'cheque',2)
# papel de parede anos 70 (emenda)
n=1024;s,k=S(n,n,(206,120,42))
for a in range(-1,5):
    for b in range(-1,5):
        x,y=a*256+(128 if b%2 else 0),b*256
        for R,c in((124,(118,52,22)),(104,(238,176,74)),(78,(178,66,28)),(50,(246,214,140)),(24,(118,52,22))): k.drawRoundRect(skia.Rect.MakeLTRB(x-R,y-R,x+R,y+R),R*.72,R*.72,P(c))
sal(s,'parede',4)
# calçadão de ondas (emenda nos dois sentidos)
n=2048;yy,xx=np.mgrid[0:n,0:n].astype(np.float32);f=np.sin(xx/n*2*np.pi*2)*.14;c=((yy/n*3+f*3)%1)<.5;q=34;r2=np.random.default_rng(2);jx=cv2.resize(r2.normal(0,1,(n//q,n//q)).astype(np.float32),(n,n),interpolation=cv2.INTER_NEAREST);a=np.where(c[...,None],np.float32([40,36,34]),np.float32([216,226,232]))*(1+.10*jx)[...,None]
g=np.minimum(np.minimum(xx%q,q-xx%q),np.minimum((yy+(xx//q%2)*q/2)%q,q-(yy+(xx//q%2)*q/2)%q));a*=(1-.45*np.clip(1-g/3.,0,1))[...,None];cv2.imwrite(T+'calca.jpg',np.clip(a,0,255),[1,94]);h_=np.minimum(g,7)*.5+jx*.7;N=np.dstack([np.ones_like(h_),cv2.Sobel(h_,5,0,1)/8,-cv2.Sobel(h_,5,1,0)/8]);N/=np.linalg.norm(N,axis=2,keepdims=True);cv2.imwrite(T+'calca_n.jpg',N*127.5+127.5,[1,95])
# placa e cartazes da lotérica
s,k=S(1600,300,(18,104,64));tx(k,'LOTÉRICA',860,214,190,(255,236,150),1,(10,60,38));trevo(k,190,130,86,(170,240,110));k.drawRect(skia.Rect.MakeLTRB(14,14,1586,286),P((255,214,90),1,12));sal(s,'placa',2)
s,k=S(768,1024,(255,214,70));[k.drawLine(384,560,384+900*math.cos(a),560+900*math.sin(a),P((255,232,130),1,64)) for a in np.arange(0,6.28,.42)];trevo(k,384,520,210,(22,142,76));tx(k,'300',384,210,170,(206,30,40),1,(255,255,240));tx(k,'MILHÕES',384,940,110,(206,30,40),1,(255,255,240));k.drawRect(skia.Rect.MakeLTRB(24,24,744,1000),P((22,142,76),1,18));sal(s,'car0')
s,k=S(768,1024,(236,96,150));k.drawOval(skia.Rect.MakeLTRB(150,380,620,760),P((255,178,196)));[k.drawRect(skia.Rect.MakeXYWH(x,720,62,110),P((255,178,196))) for x in(230,480)];k.drawOval(skia.Rect.MakeLTRB(540,500,680,640),P((246,140,168)));[k.drawCircle(x,570,13,P((120,40,70))) for x in(590,632)];k.drawCircle(540,480,17,P((40,20,30)));k.drawRect(skia.Rect.MakeLTRB(330,384,450,404),P((120,40,70)))
for x,y in((390,300),(330,200),(450,150)): k.drawCircle(x,y,54,P((255,206,60)));k.drawCircle(x,y,54,P((180,120,10),1,8));tx(k,'$',x,y+24,66,(180,120,10))
k.drawRect(skia.Rect.MakeLTRB(24,24,744,1000),P((255,240,220),1,18));sal(s,'car1')
# retrato da família: vampiro antigo
s,k=S(768,1024,(70,40,44));k.drawOval(skia.Rect.MakeLTRB(150,200,620,900),P((110,64,58)));k.drawPath((lambda q:(q.moveTo(120,1024),q.lineTo(250,640),q.lineTo(384,760),q.lineTo(518,640),q.lineTo(648,1024),q.close(),q)[-1])(skia.Path()),P((24,16,22)));k.drawOval(skia.Rect.MakeLTRB(254,290,514,690),P((214,198,206)));q=skia.Path();q.moveTo(244,440);q.cubicTo(230,220,540,220,524,440);q.lineTo(470,350);q.lineTo(384,420);q.lineTo(298,350);q.close();k.drawPath(q,P((16,12,16)))
for x in(-60,60): k.drawLine(384+x-34,486,384+x+34,490-x*.15,P((16,12,16),1,10));k.drawOval(skia.Rect.MakeXYWH(384+x-24,500,48,24),P((200,40,40)))
k.drawLine(340,620,428,614,P((120,30,40),1,9));[k.drawPath((lambda q,x:(q.moveTo(x-7,618),q.lineTo(x+7,618),q.lineTo(x,646),q.close(),q)[-1])(skia.Path(),x),P((250,250,240))) for x in(358,410)];sal(s,'retr',6)
# bolas do sorteio: número em disco branco, uma textura por número
for n_ in(33,42,7,13,21,40):
    s,k=S(512,256,(238,186,40));[(k.drawCircle(x,128,70,P((255,252,240))),k.drawCircle(x,128,70,P((120,60,10),1,5)),tx(k,f'{n_:02d}',x,158,82,(190,20,28))) for x in(128,384)];sal(s,f'bola{n_}',1)
# tela da TV: globo com bolas
s,k=S(512,384,(30,16,74));[k.drawLine(256,190,256+500*math.cos(a),190+500*math.sin(a),P((74,40,140),1,34)) for a in np.arange(0,6.28,.5)];k.drawCircle(256,180,128,P((210,230,255,),1,8))
for i in range(22): a=i*2.4;q=100*math.sqrt(i/22);k.drawCircle(256+q*math.cos(a),190+q*math.sin(a),21,P(((250,200,50),(230,50,60),(60,190,110),(80,140,240))[i%4]))
k.drawRect(skia.Rect.MakeLTRB(0,330,512,384),P((230,180,40)));a=s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].astype(float);a[::3]*=.6;cv2.imwrite(T+'tv.jpg',a,[1,94])
cv2.imwrite('k110/x/pint.jpg',np.vstack([np.hstack([cv2.resize(cv2.imread(T+f+'.jpg'),(330,330)) for f in z]) for z in(('bil','bilj','nota','cheque','parede'),('calca','placa','car0','car1','retr'))]))
