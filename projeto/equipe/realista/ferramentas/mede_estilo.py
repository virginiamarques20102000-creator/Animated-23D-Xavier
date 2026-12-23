"""Mede o estilo de um video ou de imagens em numeros.
uso: mede_estilo.py video.mp4 [--ate 62] [--json saida.json]   |   mede_estilo.py a.png b.png ...
As marcas/legendas do TikTok entram na conta (area pequena)."""
import sys, json, cv2, numpy as np
W,H=288,512
def quadro(f):
    f=cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA)
    rgb=f[:,:,::-1].astype(np.float32)/255
    y=rgb@np.array([.2126,.7152,.0722],np.float32)
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); s=hsv[:,:,1]/255.
    p=np.percentile(y,[5,50,95])
    yy,xx=np.mgrid[0:H,0:W]; r=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))/2**.5
    m=y>=np.percentile(y,75); b=y<=np.percentile(y,25)
    rb=lambda k:float((rgb[k][:,0]-rgb[k][:,2]).mean())
    return dict(brilho=float(y.mean()),preto_p5=float(p[0]),meio_p50=float(p[1]),branco_p95=float(p[2]),
      contraste=float(y.std()),saturacao=float(s.mean()),area_escura=float((y<.1).mean()),area_estourada=float((y>.95).mean()),
      calor_luz=rb(m),calor_sombra=rb(b),cantos_sobre_centro=float(y[r>.8].mean()/max(y[r<.35].mean(),1e-3)),
      detalhe=float(cv2.Laplacian((y*255).astype(np.float32),cv2.CV_32F).std()))
def resumo(L): return {k:dict(mediana=round(float(np.median([q[k] for q in L])),3),de=round(float(np.percentile([q[k] for q in L],10)),3),ate=round(float(np.percentile([q[k] for q in L],90)),3)) for k in L[0]}
def video(arq,ate):
    c=cv2.VideoCapture(arq); fps=c.get(5); n=0; Q=[];G=None;hp=None;cortes=[0.];cam=[];corpo=[];zoom=[]
    while True:
        ok,f=c.read()
        if not ok or n/fps>ate: break
        t=n/fps; g=cv2.cvtColor(cv2.resize(f,(W,H)),cv2.COLOR_BGR2GRAY)
        h=cv2.calcHist([cv2.resize(f,(W,H))],[0,1,2],None,[8]*3,[0,256]*3); h=cv2.normalize(h,None).flatten()
        corte=False
        if G is not None:
            d=cv2.compareHist(hp,h,cv2.HISTCMP_BHATTACHARYYA); dif=float(cv2.absdiff(g,G).mean())
            if (d>.38 or dif>38) and dif>14 and t-cortes[-1]>.35: cortes.append(round(t,2)); corte=True
            if not corte:
                p=cv2.goodFeaturesToTrack(G,250,.01,7)
                if p is not None and len(p)>20:
                    q,st,_=cv2.calcOpticalFlowPyrLK(G,g,p,None); k=st[:,0]==1; p,q=p[k],q[k]
                    M,inl=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=1.) if len(p)>10 else (None,None)
                    if M is not None:
                        ce=M@np.array([W/2,H/2,1.])-[W/2,H/2]
                        cam.append(float(np.hypot(*ce)/W*100*fps)); zoom.append(float((np.hypot(M[0,0],M[1,0])-1)*100*fps))
                        res=np.linalg.norm(q[:,0]-(p[:,0]@M[:,:2].T+M[:,2]),axis=1); corpo.append(float(np.percentile(res,95)/W*100*fps))
        if n%max(1,round(fps/4))==0: Q.append(quadro(f))
        G,hp=g,h; n+=1
    fim=n/fps; d=np.diff(cortes+[fim]); a=lambda v:dict(mediana=round(float(np.median(v)),2),p25=round(float(np.percentile(v,25)),2),p75=round(float(np.percentile(v,75)),2),p95=round(float(np.percentile(v,95)),2))
    return dict(fps=fps,segundos=round(fim,1),planos=len(d),plano_s=a(d),cortes=cortes,camera_pct_largura_s=a(cam),zoom_abs_pct_s=a(np.abs(zoom)),camera_quase_parada=round(float(np.mean((np.array(cam)<1)&(np.abs(zoom)<1))),2),movimento_pct_largura_s=a(corpo),imagem=resumo(Q))
if __name__=="__main__":
    a=sys.argv[1:]; ate=1e9; out=None
    if "--ate" in a: i=a.index("--ate"); ate=float(a[i+1]); del a[i:i+2]
    if "--json" in a: i=a.index("--json"); out=a[i+1]; del a[i:i+2]
    R=video(a[0],ate) if a[0].endswith(".mp4") else dict(imagem=resumo([quadro(cv2.imread(x)) for x in a]))
    s=json.dumps(R,indent=1,ensure_ascii=False); 
    if out: open(out,"w").write(s)
    print(json.dumps({k:v for k,v in R.items() if k!="imagem"},ensure_ascii=False))
    for k,v in R["imagem"].items(): print(f"{k:20s} {v['mediana']:7.3f}  ({v['de']:.3f} a {v['ate']:.3f})")
