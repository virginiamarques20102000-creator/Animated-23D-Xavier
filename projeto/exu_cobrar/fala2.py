import sys
sys.path.append('.')
from fala4 import tts
from concurrent.futures import ThreadPoolExecutor as T
v='dfe49f8dc6e145238ca87f97ab89f3a5'
J=[("[desesperado, implorando] Eu implorei: devolve as duas! E me leva no lugar delas.",v,f'p3/v/nar9_{k}.mp3') for k in range(3)]
with T(3) as e: list(e.map(lambda a:tts(*a),J))
