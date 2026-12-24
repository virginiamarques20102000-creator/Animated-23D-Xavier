"""luz.py — render dos personagens com luz de verdade (sol/lua, lanterna e contraluz sem ruído) e acabamento de pintura"""
from heroi import *
import tela3 as T3,cv2
S=T3.S;LZ={}
def prepara(w=1080,h=1920,am=8):
    T3.prepara(w,h,am);S.cycles.max_bounces=0;S.cycles.transparent_max_bounces=12;S.cycles.transmission_bounces=0;S.cycles.glossy_bounces=0;S.view_settings.view_transform='Standard'
    T3.sol.data.energy=0
    for n,t in(('chave','SUN'),('contra','SUN'),('lanterna','POINT'),('cheia','SUN')):
        L=bpy.data.lights.new(n,t);L.energy=0;o=bpy.data.objects.new(n,L);C.collection.objects.link(o);o.rotation_mode='QUATERNION';LZ[n]=o
        if t=='POINT': L.shadow_soft_size=0
        else: L.angle=0
    LZ['cheia'].data.use_shadow=False
def luz(chave=None,contra=None,cheia=None,lanterna=None):
    """cada uma: (direção de onde vem | posição, cor rgb, força)"""
    global DEF;DEF=[(v,e) for v,e in((cheia,0.),(contra,1.)) if v]   # estas duas entram depois, sem ruído
    for n,v in dict(chave=chave,lanterna=lanterna).items():
        o=LZ[n]
        if v is None: o.data.energy=0;continue
        d,c,f=v;o.data.color=c;o.data.energy=f
        if n=='lanterna': o.location=d
        else: o.rotation_quaternion=Vector(d).to_track_quat('Z','Y')
def recorta(mar=.02):
    """só calcula o retângulo onde há personagem"""
    bpy.context.view_layer.update();c=T3.cam;W_,H_=S.render.resolution_x,S.render.resolution_y;f=c.data.lens/36;M=np.array(c.matrix_world.inverted());lo=np.array([9.,9.]);hi=-lo
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render: continue
        n=len(o.data.vertices);X=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',X);A=M@np.array(o.matrix_world);Q=X.reshape(-1,3)@A[:3,:3].T+A[:3,3];z=-Q[:,2]
        if (z<.05).any(): lo[:]=0;hi[:]=1;break
        u=np.stack([.5+(Q[:,0]/z*f*H_/W_),.5+Q[:,1]/z*f-c.data.shift_y],1);u[:,0]-=c.data.shift_x*H_/W_;lo=np.minimum(lo,u.min(0));hi=np.maximum(hi,u.max(0))
    lo=np.clip(lo-mar,0,.98);hi=np.clip(hi+mar,lo+.02,1);R_=S.render;R_.use_border=True;R_.use_crop_to_border=False;R_.border_min_x,R_.border_min_y=map(float,lo);R_.border_max_x,R_.border_max_y=map(float,hi)
def quadro3(arq,linha=.55,k=1.):
    """devolve (BGR 0..255+, alfa) com contorno fino de tinta"""
    T3.fo.directory=os.path.dirname(arq);T3.fo.file_name=os.path.basename(arq)[:-4];recorta();bpy.ops.render.render();import glob,OpenEXR
    p=sorted(glob.glob(arq[:-4]+'*.exr'),key=os.path.getmtime)[-1]
    with OpenEXR.File(p,separate_channels=True) as f:
        ch={f'{(q.header.get("name") or "")}|{n}':x for q in f.parts for n,x in q.channels.items()};G=lambda *ps:next(c.pixels.astype(np.float32) for n,c in ch.items() for q in ps if n.endswith(q))
        im=np.dstack([G('Image.'+q) for q in 'BGR']);a=np.clip(G('Image.A'),0,1);z=G('Depth.V','Depth');nm=np.dstack([G('Normal.'+q) for q in 'XYZ'])
        al=np.dstack([G('Diffuse Color.'+q) for q in 'BGR'])
    A=np.maximum(a,1e-3)[...,None];im=np.maximum(im/A,0);al=np.clip(al/A,0,1);nm=nm/A;nm/=np.maximum(np.linalg.norm(nm,axis=2,keepdims=True),1e-3)
    d_=al+.03;ir=np.minimum(im/d_,40).astype(np.float32);L_=np.log1p(ir);m_=cv2.medianBlur(L_,5);b_=cv2.bilateralFilter(m_,7,.35,2.6);im=np.expm1(b_)*d_   # limpa só a luz; a textura fica intacta
    vd=np.array(T3.cam.matrix_world.to_3x3()@Vector((0,0,1)),np.float32);fr=np.clip(1-nm@vd,0,1)
    for (dr,co,f),rim in DEF:
        l=np.array(Vector(dr).normalized(),np.float32);nl=nm@l
        w=np.clip(nl,0,1)*(np.clip((fr-.25)/.5,0,1) if rim else 1) if rim else np.clip(nl*.6+.4,0,1);cor_=np.array(co[::-1],np.float32)*f/math.pi;im=im+(al*w[...,None]+(.10*np.clip(nl,0,1)*fr**3)[...,None]*rim)*cor_
    im=im.astype(np.float32);im=np.where(im<=.6,im,.6+.4*(1-np.exp(-(im-.6)/.55)));im=np.clip(im,0,1.2)**(1/2.2)*255   # ombro suave nos claros
    if linha:
        z=np.where(a>.5,z,50.);dz=np.zeros_like(z)
        for dy,dx in((0,1),(1,0),(1,1),(1,-1)): q=np.roll(z,(dy,dx),(0,1));dz=np.maximum(dz,np.abs(z-q)/np.minimum(z,q))
        dz[:2]=0;dz[:,:2]=0;dz[-2:]=0;dz[:,-2:]=0;e=np.clip((dz-.02)/.04,0,1);e=np.clip(cv2.GaussianBlur(e,(0,0),.9*k)*1.8,0,1)[...,None]*linha;im=im*(1-e)+np.array([26,16,18],np.float32)*e
    return im.astype(np.float32),a
