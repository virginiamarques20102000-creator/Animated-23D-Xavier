import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
p,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('/caminho/do/projeto/nv/wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=2)
for s in m.transcribe(x,language='pt',beam_size=2,initial_prompt='Caio, Scarlet, Mosca, Dante, vampiro.')[0]: print(f'{a+s.start:.1f} {s.text}')
