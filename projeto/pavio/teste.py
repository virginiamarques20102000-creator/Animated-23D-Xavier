import sys; from base import *; import gente, mundo
materiais(); 
which=sys.argv[1]
S=C.scene; S.render.engine="CYCLES"; S.cycles.samples=16; S.cycles.use_denoising=True; S.render.resolution_x=540; S.render.resolution_y=800; S.view_settings.view_transform="Standard"
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); C.collection.objects.link(cam); S.camera=cam
def olha(a,b,l=50): cam.location=a; cam.rotation_euler=(Vector(b)-Vector(a)).to_track_quat("-Z","Y").to_euler(); cam.data.lens=l
def lz(p,e,c=(1,1,1)): l=bpy.data.lights.new("k","AREA"); l.energy=e; l.size=2; l.color=c; o=bpy.data.objects.new("k",l); C.collection.objects.link(o); o.location=p; o.rotation_euler=(-Vector(p)).to_track_quat("-Z","Y").to_euler()
for o in list(bpy.data.objects):
  if o.type!="CAMERA": bpy.data.objects.remove(o)
OUT=os.environ["OUT"]
if which=="p":
  p=gente.Pavio(); lz((-3,-3,4),60,(.6,.7,1))
  bm=bmesh.new(); bmesh.ops.create_grid(bm,size=6); obj("g",bm,"piso")
  p.r.pose(("Idle_Torch_Loop",.2,1)); p.poe(1,(0,0,0),-.35,0,1); olha((0,-3.6,.9),(0,0,.52),75); S.render.filepath=OUT+"/p1.png"; bpy.ops.render.render(write_still=True)
  p.r.pose(("Crouch_Fwd_Loop",.3,1)); p.poe(2,(0,0,0),1.4,.8,1,medo=1); S.render.filepath=OUT+"/p2.png"; bpy.ops.render.render(write_still=True)
else:
  b=gente.Bruxa(); lz((-7,-8,9),900,(.7,.8,1)); lz((6,-5,2),200,(1,.6,.3))
  bm=bmesh.new(); bmesh.ops.create_grid(bm,size=16); obj("g",bm,"piso")
  b.r.pose(("Idle_Loop",.2,1)); b.r.gira("DEF-spine.002",(1,0,0),.3); b.r.gira("DEF-spine.003",(1,0,0),.3); b.r.gira("DEF-neck",(1,0,0),-.2); b.r.o.rotation_euler=(0,0,.5)
  b.ik("L",(2.2,-2.2,.35),(1,0,1),(.3,-1,-.1),garra=.3); b.ik("R",(-1.3,-2,2),(-1,0,.4),(0,-1,.2),garra=.5)
  olha((0,-15,3.0),(0,0,2.5),62); S.render.filepath=OUT+"/b1.png"; bpy.ops.render.render(write_still=True)
  h=b.r.o.matrix_world@b.r.pb["DEF-head"].matrix.translation; olha(h+Vector((1.5,-5.5,.4)),h+Vector((0,-.3,.6)),62); S.render.filepath=OUT+"/b2.png"; bpy.ops.render.render(write_still=True)
