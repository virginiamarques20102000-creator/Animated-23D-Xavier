import re,subprocess,os,sys,zipfile,io
from concurrent.futures import ThreadPoolExecutor as T
S="horror-hit-soundpack-1 monster-sound-pack-volume-1 cc0-deep-monster-roar 80-cc0-creature-sfx heartbeat-sounds horror-breathing breathing-tired 100-cc0-metal-and-wood-sfx door-open-door-close-set jumpscare-sound ghost-breath horror-scream1 8-wet-squish-slurp-impacts footsteps-0 ambient-horror 16-monster-growls evil-creature excited-horror-sound 100-cc0-sfx fantozzis-footsteps-grasssand-stone".split()
g=lambda u:subprocess.run(['curl','-sL','-m','90',u],capture_output=True).stdout
def f(s):
    h=g('https://opengameart.org/content/'+s).decode('utf8','ignore');lic=re.findall(r"license-name'?\"?>([^<]+)<",h);fs=sorted(set(re.findall(r'https://opengameart.org/sites/default/files/[^"\']+\.(?:zip|wav|ogg|mp3|flac)',h)));fs=[x for x in fs if '/audio_preview/' not in x][:14]
    if lic!=['CC0']: return s,lic,'PULADO'
    d=s;os.makedirs(d,exist_ok=True);n=0
    for u in fs:
        b=g(u);m=os.path.basename(u).replace('%20','_')
        if u.endswith('.zip'):
            try:
                z=zipfile.ZipFile(io.BytesIO(b))
                for i in z.infolist():
                    if i.filename.lower().endswith(('.wav','.ogg','.mp3','.flac')) and i.file_size<3e7 and '__MACOSX' not in i.filename: open(os.path.join(d,re.sub(r'[^\w.\-]','_',os.path.basename(i.filename))),'wb').write(z.read(i));n+=1
            except Exception as e: return s,lic,str(e)
        else: open(os.path.join(d,re.sub(r'[^\w.\-]','_',m)),'wb').write(b);n+=1
    return s,lic,n
with T(5) as e:
    for r in e.map(f,S): print(*r)
