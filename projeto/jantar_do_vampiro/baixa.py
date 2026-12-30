"""baixa modelos e texturas livres (CC0) do Poly Haven para ph/ (dados, sem executar nada)"""
import json,os,sys,urllib.request,concurrent.futures as F
B='/caminho/do/projeto/nv/ph/'
def g(u,tent=3):
    for i in range(tent):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()
        except Exception as e: er=e
    raise er
def grava(u,p):
    assert os.path.realpath(p).startswith(B);os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p): open(p,'wb').write(g(u))
M=dict((x.split(':')+['1k'])[:2] for x in '''dining_chair_02:2k ornate_mirror_01 GothicCabinet_01:2k fancy_picture_frame_01:2k fancy_picture_frame_02:2k hanging_picture_frame_01 hanging_picture_frame_02 hanging_picture_frame_03 mantel_clock_01 marble_bust_01 horse_statue_01 wine_bottles_01 brass_goblets croissant vintage_cabinet_01 book_encyclopedia_set_01 potted_plant_01 potted_plant_02 potted_plant_04 industrial_wall_sconce Chandelier_03:2k outdoor_table_chair_set_01 planter_box_01 planter_box_02 brass_vase_01 GreenChair_01 ArmChair_01 wooden_candlestick strawberry_chocolate_cake side_table_01 vintage_oil_lamp chinese_screen_panels Ottoman_01 exterior_aircon_unit security_light tea_set_01'''.split())
T='''floral_jacquard crepe_satin rough_linen dark_paneled_wood rosewood_veneer1 marble_01 diagonal_parquet rectangular_facade_tiles rectangular_facade_tiles_02 exterior_wall_cladding concrete_wall_008 marble_mosaic_tiles brown_leather fabric_pattern_07 fabric_leather_02 leather_red_02 scuba_suede ribbed_corduroy concrete_panels brick_wall_006 plank_flooring_04 black_walnut_veneer_01 square_tiles_02 poly_wool_herringbone fabric_pattern_05 beige_wall_001 granite_tile'''.split()
J=[]
def mod(n):
    r=M[n];j=json.loads(g('https://api.polyhaven.com/files/'+n))['gltf'];q=j.get(r) or j['1k'];q=q['gltf'];R=[(q['url'],B+n+'/m.gltf')]
    return R+[(v['url'],B+n+'/'+k) for k,v in q['include'].items()]
def tx(n):
    j=json.loads(g('https://api.polyhaven.com/files/'+n));R=[]
    for ks,s in((('Diffuse','diff','col_01','col_1'),'d'),(('nor_gl',),'n'),(('arm',),'r')):
        k=[k for k in ks if k in j]
        if not k: print('sem',n,ks,list(j)[:14]);continue
        R.append((j[k[0]]['2k']['jpg']['url'],B+f'tx/{n}_{s}.jpg'))
    return R
with F.ThreadPoolExecutor(12) as e:
    fs={e.submit(mod if n in M else tx,n):n for n in [*M,*T]};L=[]
    for f in fs:
        try: L+=f.result()
        except Exception as x: print('falhou',fs[f],repr(x)[:120])
    print(len(L),'arquivos');r=[(e.submit(grava,*q),q) for q in L]
    for a,q in r:
        try: a.result()
        except Exception as x: print('falhou',q[1][-50:],repr(x)[:100])
