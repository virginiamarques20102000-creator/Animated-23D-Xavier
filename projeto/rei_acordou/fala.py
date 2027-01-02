import sys;sys.path.insert(0,'.')
from fala4 import tts
from concurrent.futures import ThreadPoolExecutor as T
F=["[voz de homem velho, assustado, baixo] Eu acordei. [pausa] E o meu reino começou a sumir.",
"[voz de homem velho, triste, devagar] Primeiro, as casas. Depois, as pessoas. Por último... a lua.",
"[voz de homem velho, percebendo algo terrível] Foi aí que eu entendi. O samurai, os ninjas, o palácio... eu sonhei tudo.",
"[voz de homem velho, intrigado] Só uma pessoa não sumiu. Uma moça, parada no meio da rua, de olhos fechados.",
"[voz de homem velho, com medo] Por que você ainda está aqui?",
"[voz de homem velho, baixo] Ela não respondeu. Só me deu a mão.",
"[voz de homem velho, tenso, ofegante] E nós corremos. Atrás da gente, o chão virava cinza.",
"[voz de homem velho, tenso] A ponte caiu. Eu ia cair junto. E quem me segurou... foi o samurai.",
"[voz de homem velho, sussurrando, desconfiado] Mas ele tinha sumido com o meu sonho. [pausa] Então... quem estava sonhando com ele?",
"[voz de homem velho, sussurrando] E ela... abriu os olhos."]
M="[sussurrando, calma, misteriosa] Majestade... o sonho nunca foi seu."
R=dict(ido='de72130f01c24ecabc1e1bf378fe207d',esc='d12ebcb1df27474f81e2623329187c61',ter='4d72497e3ceb4c75a7c5563900975afd');Q=dict(sop='c0b36b20117f4ae9ad4c8eef523fa3da',tri='ca0326921a254a7295650b2cf85fe098')
if __name__=='__main__':
    J=[(F[i],v,f'p2/v/{n}{i}_{k}.mp3') for n,v in R.items() for i in range(10) for k in(0,1)]+[(M,v,f'p2/v/{n}_{k}.mp3') for n,v in Q.items() for k in(0,1,2)]
    with T(5) as e: list(e.map(lambda a:tts(*a),J))
