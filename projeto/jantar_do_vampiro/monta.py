"""monta.py — junta corpo, roupa, cabelo, dentes e olhos (dados CC0 do MakeHuman) num arquivo só por personagem. metros, y p/ cima, frente +z"""
import gzip,struct,json,numpy as np,cv2,os
SP='/caminho/do/projeto/';A=SP+'baixa_h/ara/package/assets/';OUT=SP+'nv/k49/g3/'
def pack(f):
    b=gzip.decompress(open(A+f,'rb').read());n=struct.unpack('<I',b[4:8])[0];j=json.loads(b[8:8+n]);o=b[8+n:];t=dict(Float32Array=np.float32,Uint32Array=np.uint32,Uint16Array=np.uint16,Int16Array=np.int16,Uint8Array=np.uint8);return j['meta'],{a['name']:np.frombuffer(o,t[a['type']],a['length'],a['offset']) for a in j['arrays']}
BM,BA=pack('base.pack');TM,TA=pack('targets.pack');NV=BM['vertexCount'];BO=[b['name'] for b in BM['bones']]
def alvo(n):
    o,c,q=TM['targets'][n];s=slice(o,o+c);d=np.zeros((NV,3),np.float32);k=np.cumsum(TA['idx'][s].astype(np.int64))&65535;X=[]
    for a in 'xyz': v=(TA[a+'lo'][s].astype(np.int64)|(TA[a+'hi'][s].astype(np.int64)<<8));v=np.cumsum(v)&65535;X.append(np.where(v>32767,v-65536,v))
    d[k]=np.stack(X,1)*q;return d
EXP={'pisE':'eye-left-closure','pisD':'eye-right-closure','abreE':'eye-left-opened-up','abreD':'eye-right-opened-up','semiE':'eye-left-slit','semiD':'eye-right-slit','sbE':'eyebrows-left-down','sbD':'eyebrows-right-down','stE':'eyebrows-left-extern-up','stD':'eyebrows-right-extern-up','siE':'eyebrows-left-inner-up','siD':'eyebrows-right-inner-up','A':'mouth-open','sorri':'mouth-corner-puller','triste':'mouth-depression','bico':'mouth-pursing','aperta':'mouth-compression','estica':'mouth-retraction','dentes':'mouth-part-later','prot':'mouth-protusion','narE':'nose-left-elevation','narD':'nose-right-elevation','ri':'mouth-upward-retraction'}
def W4(W): i=np.argsort(-W,1)[:,:4];v=np.take_along_axis(W,i,1);v/=v.sum(1,keepdims=True)+1e-9;return i.astype(np.int16),v.astype(np.float32)
W0=np.zeros((NV,len(BO)),np.float32);r=np.repeat(np.arange(NV),np.diff(BA['wOff'].astype(int)));np.add.at(W0,(r,BA['wBone'][:len(r)]),BA['wVal'][:len(r)])
def monta(nome,macros,partes,esc_olho):
    B=BA['positions'].reshape(-1,3).astype(np.float32).copy()
    for n,k in macros.items(): B+=k*alvo(n)
    D={k:alvo('expression/units/caucasian/'+n) for k,n in EXP.items()};R={};apaga=np.zeros(NV,bool);info=[]
    J=lambda h:B[BM['joints'][h]].mean(0)
    for id_,f,cab in partes:
        if f=='corpo': continue
        m,a=pack('proxies/'+f+'.pack');rf=a['refs'].reshape(-1,3).astype(int);w=a['weights'].reshape(-1,3);s=np.array([abs(B[q[0],i]-B[q[1],i])/q[2] if q else 1. for i,q in enumerate(m['scale'])]);comb=lambda X:np.einsum('ij,ij...->i...',w,X[rf])
        v=comb(B)+a['offsets'].reshape(-1,3)*s;W=np.maximum(comb(W0),0)
        if cab: W=np.zeros_like(W);W[:,BO.index('head')]=1
        ds=a.get('deleteVerts',[]);apaga[np.array(ds,int)]=1
        sz=a['faceSizes'].astype(int);o=np.concatenate([[0],np.cumsum(sz)[:-1]]);tr=np.concatenate([np.stack([o,o+1,o+2],1),np.stack([o,o+2,o+3],1)[sz==4]])
        R[id_]=(v,W,{k:comb(d) for k,d in D.items()} if id_ in('olho','dente','lingua','sobr','cilio') else {},a['faceVerts'].astype(int)[tr],a['faceUVs'].astype(int)[tr],a['uvs'].reshape(-1,2));info.append((id_,m.get('material',{}).get('diffuse')))
    y_pe=J('foot.L____head')[1]+.9
    fv=BA['faceVerts'].reshape(-1,4).astype(int);fu=BA['faceUVs'].reshape(-1,4).astype(int);ok=~apaga[fv].all(1);ok&=(B[fv][...,1].max(1)>y_pe) if nome=='moca' else True;fv,fu=fv[ok],fu[ok];R['corpo']=(B,W0,D,np.concatenate([fv[:,[0,1,2]],fv[:,[0,2,3]]]),np.concatenate([fu[:,[0,1,2]],fu[:,[0,2,3]]]),BA['uvs'].reshape(-1,2))
    y0=min(v[0][np.unique(v[3]),1].min() for v in R.values());olh=(J('eye.L____head')+J('eye.R____head'))/2;k=esc_olho/(olh[1]-y0);org=np.array([0,y0,0]);S={}
    print(nome,'altura',(B[:13380,1].max()-y0)*k,'escala',k,info)
    for id_,(v,W,dm,t,tu,uv) in R.items():
        if id_=='olho': c_=uv[tu].mean(1);ok=~((c_[:,0]>.86)&((c_[:,1]<.14)|(c_[:,1]>.86)));print('olho',ok.sum(),len(ok));t,tu=t[ok],tu[ok]
        u,iv=np.unique(t,return_inverse=True);t=iv.reshape(t.shape);S[id_+'_v']=((v[u]-org)*k).astype(np.float32);S[id_+'_wi'],S[id_+'_w']=W4(W[u]);S[id_+'_t']=t.astype(np.int32);S[id_+'_tu']=tu.astype(np.int32);S[id_+'_uv']=np.stack([uv[:,0],1-uv[:,1]],1).astype(np.float32)
        if dm: S[id_+'_m']=np.stack([dm[q][u]*k for q in EXP]).astype(np.float32)
        S[id_+'_reg']=u.astype(np.int32);print('  ',id_,len(u),len(t))
    S['heads']=np.stack([(J(b['head'])-org)*k for b in BM['bones']]);S['tails']=np.stack([(J(b['tail'])-org)*k for b in BM['bones']]);S['pai']=np.array([BO.index(b['parent']) if b['parent'] else -1 for b in BM['bones']]);S['bones']=np.array(BO);S['exp']=np.array(list(EXP));np.savez(OUT+nome+'.npz',**S)
C='macrodetails/';H=C+'height/';P=C+'proportions/'
def macro(g,mus,peso,alt,prop,**mod):
    o={C+f'caucasian-{g}-young':1.}
    for mn,mk in mus.items():
        for pn,pk in peso.items():
            k=mk*pk;q=f'{g}-young-{mn}muscle-{pn}weight'
            for n,f in((C+'universal-'+q,1.),(H+q+'-maxheight',alt),(P+q+'-idealproportions',prop)):
                if n in TM['targets']: o[n]=o.get(n,0)+k*f
                else: print('sem',n)
    for n,k in mod.items():
        n=n.replace('__','/').replace('_','-');assert n in TM['targets'],n;o[n]=k
    return o

vamp=macro('male',{'average':1.},{'average':.35,'min':.65},.35,.9,torso__torso_scale_horiz_decr=.25,head__head_oval=.0,nose__nose_scale_horiz_decr=.35,ears__l_ear_shape_pointed=1.,ears__r_ear_shape_pointed=1.,ears__l_ear_scale_incr=.55,ears__r_ear_scale_incr=.55,eyes__l_eye_scale_incr=.75,eyes__r_eye_scale_incr=.75,chin__chin_width_decr=.35,chin__chin_height_incr=.25)
moca=macro('female',{'average':.7,'max':.3},{'average':.6,'min':.4},.35,1.,eyes__l_eye_scale_incr=.8,eyes__r_eye_scale_incr=.8,mouth__mouth_upperlip_volume_incr=.5,mouth__mouth_lowerlip_volume_incr=.5,nose__nose_scale_horiz_decr=.4,chin__chin_width_decr=.3,breast__breast_point_decr=1.,head__head_oval=.4)
com=[('olho','eyes_high-poly',0),('dente','teeth_teeth_base',0),('lingua','tongue_tongue01',0),('corpo','corpo',0)]
monta('vampiro',vamp,com+[('roupa','outfit_toigo_suit_with_jacket_and_bowtie',0),('sapato','shoes_shoes04',0),('cabelo','hair_short04',1),('cilio','eyelashes_eyelashes01',0)],1.72)
monta('moca',moca,com+[('roupa','outfit_toigo_halter_dress_with_fluted_skirt',0),('cabelo','hair_long01',1),('cilio','eyelashes_eyelashes02',0)],1.64)
