import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from pessoa import *
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s=Sobrevivente(sim=False); s.r.pose(("Swim_Idle_Loop",.3,1)); s.r.gira("DEF-head",(1,0,0),-.7); s.chave(46); C.scene.frame_set(46); C.view_layer.update(); dg=C.evaluated_depsgraph_get(); bm=bmesh.new()
for o in (s.corpo,s.jaq,s.calca):
    m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
    if o is s.jaq: # sem capuz
        pass
    bm.from_mesh(m)
for f in bm.faces: f.material_index=0
m=bpy.data.meshes.new('flut'); bm.to_mesh(m); o=bpy.data.objects.new('flut',m); C.collection.objects.link(o); liso(o); mt=bpy.data.materials.new('vulto'); mt.use_nodes=True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.02,.018,.03,1); m.materials.clear(); m.materials.append(mt)
bpy.data.libraries.write(os.environ['OUT0']+'/flut.blend',{o})
