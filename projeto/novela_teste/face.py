import sys,yaml,torch,numpy as np,cv2,time
sys.path.insert(0,'lp')
from src.utils.helper import load_model
from src.utils.camera import headpose_pred_to_degree as hd,get_rotation_matrix as R
cfg=yaml.safe_load(open('lp/src/config/models.yaml'));W='lpw/liveportrait/base_models/'
torch.set_num_threads(2)
F,M,G,S=[load_model(W+n+'.pth',cfg,'cpu',t) for n,t in(('appearance_feature_extractor','appearance_feature_extractor'),('motion_extractor','motion_extractor'),('warping_module','warping_module'),('spade_generator','spade_generator'))]
ST=load_model('lpw/liveportrait/retargeting_models/stitching_retargeting_module.pth',cfg,'cpu','stitching_retargeting_module')
class Face:
    def __init__(s,img):   # quadrado BGR
        x=torch.from_numpy(cv2.resize(img,(256,256),interpolation=cv2.INTER_AREA)[...,::-1].copy()).permute(2,0,1)[None].float()/255
        with torch.inference_mode():
            s.f=F(x);k=M(x);s.p,s.y,s.r=[hd(k[n])[:,None] if k[n].ndim>1 and k[n].shape[1]>1 else k[n] for n in('pitch','yaw','roll')]
            s.p,s.y,s.r=[v.reshape(1,1) for v in(s.p,s.y,s.r)];s.kp=k['kp'].reshape(1,-1,3);s.e=k['exp'].reshape(1,-1,3);s.t=k['t'].clone();s.t[:,2]=0;s.s=k['scale'].reshape(1,1)
            s.xs=s.go(s.e,0,0,0)
    def go(s,e,p,y,r): 
        x=s.s[...,None]*(s.kp@R(s.p+p,s.y+y,s.r+r)+e);x[:,:,:2]+=s.t[:,None,:2];return x
    def __call__(s,p=0,y=0,r=0,olho=0,px=0,py=0,sob=0,aaa=0,eee=0,woo=0,sorri=0,cru=False):
        e=s.e.clone();E=e[0]
        for i,j,v in((20,1,-.01),(14,1,-.02),(17,1,.0065),(17,2,.003),(13,1,-.00275),(16,1,-.00275),(3,1,-.0035),(7,1,-.0035)): E[i,j]+=sorri*v
        for i,j,v in((19,1,.001),(19,2,.0001),(17,1,-.0001)): E[i,j]+=aaa*v
        for i,j,v in((20,2,-.001),(20,1,-.001),(14,1,-.001)): E[i,j]+=eee*v
        for i,j,v in((14,1,.001),(3,1,-.0005),(7,1,-.0005),(17,2,-.0005)): E[i,j]+=woo*v
        E[11,0]+=px*(.0007 if px>0 else .001);E[15,0]+=px*(.001 if px>0 else .0007);E[11,1]-=py*.001;E[15,1]-=py*.001
        o=olho-py/2
        for i,v in((11,-.001),(13,.0003),(15,-.001),(16,.0003)): E[i,1]+=o*v
        if sob>0: E[1,1]+=sob*.001;E[2,1]-=sob*.001
        else: E[1,0]-=sob*.001;E[2,0]+=sob*.001;E[1,1]+=sob*.0003;E[2,1]-=sob*.0003
        with torch.inference_mode():
            xd=s.go(e,p-aaa*.05,y,r)
            if not cru:
                d=ST['stitching'](torch.cat([s.xs.reshape(1,-1),xd.reshape(1,-1)],1));xd=xd+d[:,:63].reshape(1,21,3);xd[:,:,:2]+=d[:,63:65][:,None]
            o=G(s.f,kp_source=s.xs,kp_driving=xd);im=S(feature=o['out'])
        return (im[0].float().clamp(0,1).permute(1,2,0).numpy()[...,::-1]*255).astype(np.uint8)
