"""câmera + render em camadas + traço de nanquim"""
from gente import *
import OpenEXR,cv2
S=C.scene
def prepara(w=1080,h=1920,am=6):
    S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=am;S.cycles.use_adaptive_sampling=False;S.cycles.use_denoising=False;S.cycles.max_bounces=0;S.cycles.diffuse_bounces=0;S.render.film_transparent=True;S.render.resolution_x=w;S.render.resolution_y=h;S.render.use_persistent_data=False;S.cycles.pixel_filter_type='BLACKMAN_HARRIS';S.cycles.filter_width=1.5
    v=C.view_layer
    for q in('use_pass_z','use_pass_normal','use_pass_diffuse_color','use_pass_diffuse_direct','use_pass_object_index','use_pass_material_index'): setattr(v,q,True)
    v.update_render_passes();v.update();ng=bpy.data.node_groups.new('cmp','CompositorNodeTree');S.compositing_node_group=ng;S.render.use_compositing=True;S.render.compositor_device='CPU';rl=ng.nodes.new('CompositorNodeRLayers');global fo;fo=ng.nodes.new('CompositorNodeOutputFile')
    try: fo.format.media_type='MULTI_LAYER_IMAGE'
    except Exception as e: print(e)
    fo.format.file_format='OPEN_EXR_MULTILAYER';fo.format.color_depth='16';fo.format.exr_codec='ZIPS'
    for n,t in(('Image','RGBA'),('Depth','FLOAT'),('Normal','VECTOR'),('Material Index','FLOAT'),('Diffuse Direct','RGBA'),('Diffuse Color','RGBA')): fo.file_output_items.new(t,n);ng.links.new(rl.outputs[n],fo.inputs[n])
    w_=bpy.data.worlds.new('w');S.world=w_
    global cam,sol;cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));C.collection.objects.link(cam);S.camera=cam;cam.data.clip_start=.02;L=bpy.data.lights.new('sol','SUN');L.angle=0;L.energy=math.pi;sol=bpy.data.objects.new('sol',L);C.collection.objects.link(sol)
def camera(p,a,lente=35,rol=0.,luz=(-.6,-.8,.9)):
    q=(Vector(a)-Vector(p)).to_track_quat('-Z','Y')@Quaternion((0,0,1),rol);cam.rotation_mode='QUATERNION';cam.location=p;cam.rotation_quaternion=q;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.lens=lente;sol.rotation_mode='QUATERNION';sol.rotation_quaternion=Vector(luz).to_track_quat('Z','Y')
def camadas(arq='/dev/shm/k3.exr'):
    fo.directory=os.path.dirname(arq);fo.file_name=os.path.basename(arq)[:-4];bpy.ops.render.render()
    import glob;arq=sorted(glob.glob(arq[:-4]+'*.exr'),key=os.path.getmtime)[-1]
    with OpenEXR.File(arq,separate_channels=True) as f:
        ch={f'{(q.header.get("name") or "")}|{n}':x for q in f.parts for n,x in q.channels.items()}
        def g(*ps):
            for p in ps:
                for n,c in ch.items():
                    if n.endswith(p): return c.pixels.astype(np.float32)
            raise KeyError(ps,list(ch))
        r=dict(a=g('Image.A'),z=g('Depth.V','Depth'),n=np.dstack([g('Normal.'+q) for q in 'XYZ']),c=np.dstack([g('Diffuse Color.'+q) for q in 'BGR']),d=g('Diffuse Direct.R'),m=g('Material Index.V','Material Index'))
    return r
def borda(x,t0,t1):
    d=np.zeros(x.shape[:2],np.float32)
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        q=np.abs(x-np.roll(x,(dy,dx),(0,1)));q=q.sum(2) if q.ndim==3 else q;d=np.maximum(d,q)
    return np.clip((d-t0)/(t1-t0),0,1)
def tinta(r,k=1.,sombra=(.60,.56,.66),preto=.55):
    """vira desenho: cor chapada, sombra dura, manchas de preto e contorno"""
    a=np.clip(r['a'],0,1);A=np.maximum(a,1e-3)[...,None];alb=np.clip(r['c']/A,0,1)**(1/2.2)*255;d=np.clip(r['d']/np.maximum(a,1e-3),0,2)/1.0;z=np.where(a>.5,r['z'],50.);nm=r['n']/A
    lz=np.clip((cv2.GaussianBlur(d,(0,0),1.3)-.16)/.05,0,1)[...,None];luz=np.clip((cv2.GaussianBlur(d,(0,0),1.6)-.80)/.06,0,1)[...,None];im=alb*(np.array(sombra,np.float32)*(1-lz)+lz)*(1+.10*luz)
    zr=z/np.maximum(np.minimum(z,20),.2);dz=np.zeros_like(z)
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)): dz=np.maximum(dz,np.abs(z-np.roll(z,(dy,dx),(0,1)))/np.minimum(z,np.roll(z,(dy,dx),(0,1))))
    e1=np.maximum(np.clip((dz-.012)/.02,0,1),borda(r['m'],.2,.6));e2=np.maximum(borda(nm,.55,.95)*.9,0);ext=borda((a>.5).astype(np.float32),.2,.8)
    G=lambda e,s,g:np.clip(cv2.GaussianBlur(e.astype(np.float32),(0,0),s)*g,0,1);lin=np.maximum(np.maximum(G(e1,1.15*k,2.6),G(e2,.75*k,1.7)),G(ext,1.7*k,3.4))
    # preto de nanquim nas dobras mais fundas
    f=np.clip((.02-cv2.GaussianBlur(d,(0,0),3))/.02,0,1)*np.clip((borda(cv2.GaussianBlur(nm,(0,0),2.5),.05,.16)),0,1);f=cv2.GaussianBlur(f,(0,0),1.2)*preto;lin=np.maximum(lin,f)[...,None]
    im=im*(1-lin)+np.array([24,17,21],np.float32)*lin;al=np.maximum(a,G(ext,1.7*k,3.4));return im,al
