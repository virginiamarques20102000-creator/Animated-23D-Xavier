import subprocess,numpy as np
from faster_whisper import WhisperModel
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','k31/som.wav','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
for s in WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=2).transcribe(x,language='pt',beam_size=3)[0]: print(round(s.start,1),round(s.end,1),s.text)
