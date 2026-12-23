import sys,time;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from cidade import *
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
t=time.time(); monta(); ceu(); sol(); print('T',time.time()-t, len(bpy.data.objects))
bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT0']+'/cidade.blend'); print('T salvo',time.time()-t)
