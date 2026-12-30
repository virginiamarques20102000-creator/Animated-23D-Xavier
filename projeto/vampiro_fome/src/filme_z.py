if __name__=='__main__':
    import traceback
    if sys.argv[1]=='t': print({n:round(v,2) for n,v in VOZ.items()});print([(round(a,2),f.__name__) for a,f in CENAS],'fim',round(FIM,2))
    elif sys.argv[1]=='c':
        r=[]
        for x in sys.argv[3:]:
            i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);u=float(x.split(':')[1]) if ':' in x else .55;b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;T0=CENAS[i][0]+(b-CENAS[i][0])*u;n=int(os.environ.get('SUB','6'));_q=int(os.environ.get('CEL','360'))
            try:
                for j in range(n): I=quadro(T0+(j-n+1)/600.,j,zera=j==0)
                _q=int(os.environ.get('CEL','360'));r.append(cv2.resize(I,(_q,_q*16//9),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((_q*16//9,_q,3),np.uint8))
        cv2.imwrite(B+K+f'{sys.argv[2]}.jpg',np.hstack(r))
    else:
        if os.environ.get('GALHOS'):   # carrega tudo uma vez e divide em processos que compartilham a memória
            cv2.setNumThreads(1);gc.freeze();n_=int(os.environ['GALHOS']);pids={}
            nasce=lambda: os.fork();vivos=n_;filho=False;quedas=0
            while vivos:
                if len(pids)<vivos:
                    q=nasce()
                    if q==0: filho=True;break
                    pids[q]=1;time.sleep(1.5);continue
                q,st=os.wait();pids.pop(q,None)
                if st==0: vivos-=1
                else: quedas+=1;print('queda',st,flush=True);vivos=vivos if quedas<8 else vivos-1
            if not filho: print('FIM',flush=True);os._exit(0)
        N=int(FIM*FPS);PD_=[]
        for j,(a,_) in enumerate(CENAS):
            if os.environ.get('CJ') and _.__name__ not in os.environ['CJ'].split(','): continue
            i0=math.ceil(a*FPS-1e-6);i1=min(N,math.ceil((CENAS[j+1][0] if j+1<len(CENAS) else FIM)*FPS-1e-6));n=max(1,round((i1-i0)/75));PD_+=[(i0+(i1-i0)*q//n,i0+(i1-i0)*(q+1)//n) for q in range(n)]
        for a,b in PD_:
            fs=[i for i in range(a,b) if not os.path.exists(B+K+f'f/{i:05d}.jpg')]
            if not fs: continue
            try: os.close(os.open(B+K+f'f/{a:05d}.trava',os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            ult=-9
            for i in fs:
                o=B+K+f'f/{i:05d}.jpg'
                try:
                    if ult!=i-1:
                        for j in range(5,0,-1):
                            if i>=j and (i-j)/FPS>=corte0(i/FPS)-1e-4: quadro((i-j)/FPS,i-j,zera=j==5)
                    cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,92]);os.rename(o[:-4]+'.tmp.jpg',o);ult=i
                except Exception: print(i,traceback.format_exc()[-400:],flush=True)
