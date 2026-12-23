import sys,os,time;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from pessoa import *
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
t=time.time(); s=Sobrevivente(); s.veste().materiais(); C.scene.frame_set(46); C.view_layer.update()
dg=C.evaluated_depsgraph_get(); L=[s.jaq,s.calca]+s.pecas; z=9
for o in L:
    e=o.evaluated_get(dg); m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg); m.transform(e.matrix_world); n=bpy.data.objects.new('ok_'+o.name,m); C.collection.objects.link(n); z=min(z,min(v.co.z for v in m.vertices))
for o in list(bpy.data.objects):
    if o.name.startswith('ok_'): o.data.transform(Matrix.Translation((0,0,-z)))
    else: bpy.data.objects.remove(o)
print('T',time.time()-t,'base',z); bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT0']+'/pessoa.blend')
