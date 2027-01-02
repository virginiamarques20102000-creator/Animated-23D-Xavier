import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv')
from tts import tts
from concurrent.futures import ThreadPoolExecutor as T
P='/tmp/claude-0/s/651813703852/scratchpad/nv/k31/v/'
V=dict(a='c68381100e5e4d448fd868cb1c18f98b',b='7e',)
X="[voz de pai, muito carinhoso, calmo, chamando o filho pequeno de longe] Caio, vem pra dentro, filho. Já tá tarde."
import subprocess,numpy as np,json
J=[(X,V['a'],P+f'pa_{k}.mp3') for k in range(4)]
with T(4) as x: list(x.map(lambda a:tts(*a),J))
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=1)
for _,_,p in J:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    print(p[-8:],round(len(x)/16000,2),[(z.word,round(float(z.start),2),round(float(z.end),2)) for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words])
print([w for w in json.load(open(P+'../w.json'))['p0_1']])
