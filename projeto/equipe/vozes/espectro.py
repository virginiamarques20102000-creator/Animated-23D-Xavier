# Espectrograma com régua de tempo para marcar as sílabas do canto à mão: python3 espectro.py saida.png a.mp3 b.mp3 ...
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw
P=520; ims=[]
for f in sys.argv[2:]:
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16)/32768.
    D=len(x)/16000; n=int(np.ceil(D/3.2))
    for q in range(n):
        l,h=q*3.2,min(D,q*3.2+3.2); W=int((h-l)*P); im=np.zeros((400,W)); en=[]
        for i in range(W):
            c=int((l+i/P)*16000); g=x[max(0,c-128):c+128]; g=np.pad(g,(0,256-len(g))); im[:,i]=20*np.log10(np.abs(np.fft.rfft(g*np.hanning(256),1024))[:400][::-1]+1e-5); en.append(np.sqrt((x[max(0,c-240):c+240]**2).mean()) if c<len(x) else 0)
        a=np.clip((im-im.max()+65)/65,0,1)*255; I=Image.fromarray(a.astype(np.uint8)).convert("RGB"); d=ImageDraw.Draw(I); en=np.array(en)/max(en); d.line([(i,399-en[i]*170) for i in range(W)],fill=(255,255,0),width=2)
        for k in range(int(np.ceil(l*10-1e-6)),int(h*10)+1): X=(k/10-l)*P; d.line([(X,0),(X,399)],fill=(0,140,220)); d.text((X+2,2),f"{k/10:.1f}",fill=(0,255,120))
        ims.append(I)
O=Image.new("RGB",(max(i.width for i in ims),410*len(ims))); [O.paste(i,(0,n*410)) for n,i in enumerate(ims)]; O.save(sys.argv[1])
