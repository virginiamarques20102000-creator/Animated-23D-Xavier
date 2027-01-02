import sys;_P='/caminho/do/projeto/nv/';sys.path.insert(0,_P)
from concurrent.futures import ThreadPoolExecutor as T
from tts import tts
VS=['e37d8a5b14e44e0bb2bd183ab8a4275a','e17ceb745a0c463a953ad4cf37a3c9d4','95cb1b526bca44299362f7a719cb0b65','5b5a485751824c1993e210602cee16cb','49d7c16de7d94ed8a37fe69f3ab43b14','acabca9b4f204727a35eb807442c4fb5','358721795d8648ab873fde562105529d']
J=[(t,v,_P+f'k40/v/{n}{i}.mp3') for i,v in enumerate(VS) for n,t in(('riso',"[gargalhando muito alto] Hahahahaha! Hahahaha! [rindo]"),('oh',"[surpreso, provocando] Ôôôôôôô!"),('ah',"[assustado] Ah!"))]
with T(7) as x: list(x.map(lambda a:tts(*a),J))
