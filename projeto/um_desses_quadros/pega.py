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
M='GothicBed_01 ClassicNightstand_01 ClassicConsole_01 GothicCommode_01 Sofa_01 Rockingchair_01 vintage_grandfather_clock_01 fancy_picture_frame_01 fancy_picture_frame_02 hanging_picture_frame_01 hanging_picture_frame_02 hanging_picture_frame_03 ornate_mirror_01 cardboard_box_01 Chandelier_02 marble_bust_01 wooden_candlestick brass_candleholders antique_ceramic_vase_01 mantel_clock_01 vintage_suitcase'.split()
X='decrepit_wallpaper peeling_painted_wall old_wooden_floor_02 herringbone_parquet dark_wood worn_planks quatrefoil_jacquard_fabric velour_velvet dirty_carpet damaged_plaster white_plaster_rough_01 plaster_brick_01'.split()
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
