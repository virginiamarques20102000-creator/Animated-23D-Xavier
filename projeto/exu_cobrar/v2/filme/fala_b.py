import sys;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/p6'];sys.path.append('.')
from fala import *
J=[(f"[grave, sério, devagar] O {x} não roubou nada. Só cobrou... a palavra.",N,f'p6/v/n11_{k}.mp3') for k,x in enumerate(('Echú','Êchu','E-xu','Exú'),2)]
with T(4) as x: list(x.map(lambda a:tts(*a),J))
