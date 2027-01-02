import json,re,math
B='/caminho/do/projeto/nv/';K='k110/';VELS=dict(p=1.,n=1.,v=1.)
L=open(B+K+'filme_a.py').read().split('\n');i=[k for k,l in enumerate(L) if l.startswith('SEQ=[(')][0];j=[k for k,l in enumerate(L) if l.startswith('FIM=')][0]
W_=json.load(open(B+K+'w.json'));exec('\n'.join(L[i:j+1]))
C=open(B+K+'cenas110.py').read().split('\n');exec('\n'.join(C[1:11]))
nm=[n for n in re.findall(r'(\w+)=',' '.join('\n'.join(C[2:11]).split(';')).replace('\n',' ')) if isinstance(globals().get(n),float)]
print('FALA',round(FALA,2));d=dict(VOZ=VOZ,K_=K_,DUR=DUR,FIM=FIM,**{k:globals()[k] for k in nm});json.dump(d,open(B+K+'x/tempo.json','w'))
print({k:round(v,2) for k,v in d.items() if isinstance(v,float)});print({k:round(v,2) for k,v in VOZ.items()})
