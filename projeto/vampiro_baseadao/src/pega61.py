import json,os,urllib.request as U
from concurrent.futures import ThreadPoolExecutor as T
D='/caminho/do/projeto/nv/ph/tx/'
def op(u): return U.urlopen(U.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=80).read()
def g(n):
    try:
        j=json.loads(op('https://api.polyhaven.com/files/'+n))
        if 'hdri' in j: open(D+n+'.hdr','wb').write(op(j['hdri']['4k']['hdr']['url']));return n
        for k,s in(('Diffuse','d'),('nor_gl','n'),('Rough','r')):
            u=j[k]['2k' if s!='r' else '1k']['jpg']['url'];open(D+f'{n}_{s}.jpg','wb').write(op(u))
        return n
    except Exception as e: return n+' FALHA '+str(e)
L='concrete_floor_worn_001 cracked_concrete rusty_corrugated_iron corrugated_iron_02 red_brick_plaster_patch_02 rough_plasterbrick_05 worn_plaster_wall coast_sand_01 cliff_side aerial_grass_rock plastered_wall_04 grey_plaster_02 brick_wall_13 kloofendal_48d_partly_cloudy_puresky qwantani_noon_puresky'.split()
with T(8) as x: print(list(x.map(g,L)))
