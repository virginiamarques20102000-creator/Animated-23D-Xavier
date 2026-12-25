import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4';K='44226052eddf41019439acfc24849931'
L=dict(
n0=(N,"[sombrio, voz grave, ameaçador] Você acha que os fogos da virada são pra comemorar? [pausa] Não. São pra espantar... ele."),
n1=(N,"[arrependido, voz grave] Eu descobri isso porque fui eu que vendi os fogos da cidade. Todos falsos. Areia... no lugar da pólvora."),
c0=(N,"[gritando, animado, festa] Cinco! Quatro! Três! Dois! Um!"),
c1=(K,"[gritando, animado, festa] Cinco! Quatro! Três! Dois! Um!"),
n3=(N,"[tenso, devagar] E nada. Nenhum barulho. [pausa] Só silêncio."),
s0=(N,"[sussurrando, com muito medo, tremendo] O relógio parou... por que ele não anda? [quase chorando] Por que ele não anda?!"),
n4=(N,"[assustado, voz grave] Todo mundo congelou. Menos eu."),
n5=(N,"[suspense, devagar] Aí... o céu piscou. [pausa] Só que não era o céu. Era o olho dele."),
n6=(N,"[aterrorizado, voz grave] Ele come o último segundo do ano. E quem estiver acordado... dentro dele."),
k0=(K,"[ameaçador, gutural, lento] Esse ano... ninguém me espantou."),
n7=(N,"[desesperado, ofegante] Eu tinha guardado um rojão de verdade! Só um!"),
s1=(N,"[sussurrando, desesperado, tremendo, quase chorando] Acende... acende, pelo amor de Deus... acende!"),
g0=(N,"[gritando de pavor] Nããão! Nããão!"),
n9=(N,"[aliviado, depois triste, voz grave] O relógio andou. Meia-noite. Todo mundo se abraçou. [pausa] Só que ninguém me vê."),
n10=(N,"[sombrio, voz grave, devagar] Eu fiquei preso no último segundo do ano. [pausa] Com ele."),
s2=(N,"[sussurrando, ameaçador] Então... se na virada um rojão falhar perto de você... [pausa] não olha pro céu."))
if __name__=='__main__':
    from fala4 import tts
    with T(4) as x: list(x.map(lambda a:tts(*a),[(t,v,f'/tmp/claude-0/s/651813703852/scratchpad/k27/v/{n}_{k}.mp3') for n,(v,t) in L.items() for k in(0,1)]))
