exec(open('k80/canto80.py').read().split("if __name__=='__main__':")[0].split("Y=json.load")[0].replace('k80/','k90/'))
Y={}
for j in(0,1): Y.update(json.load(open(f'k90/x/w{j}.json')))
s=open('k80/canto80.py').read();a=s.index("bp=lambda");b=s.index("if __name__=='__main__':");exec(s[a:b])
T=dict(s1=[('s1b_2',[1,3,1,3],[C3,E3,G3,E3,D3,G3,E3,C3],1.15,.9,.06),('s1b_0',[1,1+1+1,1,3],[C3,E3,G3,E3,D3,G3,E3,C3],1.1,.9,.06),('s1x_2',[1,3,1,3],[C3,E3,G3,E3,D3,G3,A3,G3],1.15,.9,.06)],s2=[('s2c_1',None,None,1.7,.9,.06),('s2x_2',None,None,1.7,.9,.06),('s2x_0',None,None,1.55,.9,.06)])
if __name__=='__main__':
    for n,L in T.items():
        for i,(tk,ns,mel,l,tr,co) in enumerate(L):
            w=Y[tk]
            if ns is None:   # Lá e-le: três sílabas, a última comprida
                a,b=Y[tk+'_lim'];d=b-a;Y[tk]=[['lá',a,a+d*.36],['ele',a+d*.36,b]];ns=[1,2];mel=[E3,G3,(A3,E3)]
            if len(Y[tk])!=len(ns): print(tk,w);continue
            y,ws,m=faz(n,tk,ns,mel,l,tr,co);wavfile.write(f'k90/x/{n}_{i}.wav',SR,(y*32000).astype(np.int16));json.dump([ws,round(len(y)/SR,3)],open(f'k90/x/{n}_{i}.json','w'));print(n,i,tk,round(len(y)/SR,2),round(m),ws)
