import json,os,sys,urllib.request as U
from concurrent.futures import ThreadPoolExecutor as T
D='/tmp/claude-0/s/651813703852/scratchpad/nv/ph/'
def g(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(3):
        try: b=U.urlopen(U.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read();open(p,'wb').write(b);return
        except Exception as e: er=e
    print('falha',u,er)
M='plastic_monobloc_chair_01 vintage_radio_transceiver vintage_spacecraft_instrument grass_medium_01 football boulder_01 moon_rock_01 moon_rock_03 potted_plant_01 dead_tree_trunk security_light modular_industrial_pipes_01 ratchet_wrench industrial_wall_lamp grass_bermuda_01'.split()
X='leafy_grass white_stucco moon_01 rock_face_03 metal_plate metal_plate_02 leather_white denim_fabric_03 dark_rock blue_metal_plate rock_boulder_cracked box_profile_metal_sheet rusty_metal_02'.split()
def mo(n):
    try: j=json.load(U.urlopen(U.Request('https://api.polyhaven.com/files/'+n,headers={'User-Agent':'Mozilla/5.0'}),timeout=60))
    except Exception as e: return print(n,e)
    if n in M:
        f=j['gltf']['1k']['gltf'];g(f['url'],D+n+'/m.gltf')
        for k,v in f['include'].items():
            if '..' in k or k.startswith('/'): continue
            g(v['url'],D+n+'/'+k)
    else:
        for a,b in(('Diffuse','d'),('nor_gl','n'),('Rough','r')):
            if a in j: g(j[a]['2k']['jpg']['url'],D+'tx/'+n+'_'+b+'.jpg')
with T(12) as p: list(p.map(mo,M+X))
