import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4';K='44226052eddf41019439acfc24849931'
L=dict(
n0=(N,"[sombrio, voz grave, ameaçador] Já comprou os fogos pra virada? [pausa] Então me escuta. Eles não são pra comemorar. São pra espantar... ele."),
n1=(N,"[arrependido, voz grave, devagar] Um homem me pagou o triplo pra eu trocar a pólvora... por areia. [pausa] Eu nunca vi o rosto dele. Só o dinheiro."),
n3=(N,"[tenso, devagar] E nada. Nenhum barulho. [pausa] Só silêncio."),
s0=(N,"[sussurrando, tremendo de medo, respiração ofegante] Calma... calma... é só o relógio. [voz falhando, quase chorando] Anda... por que ele não anda? Anda!"),
n4=(N,"[assustado, voz grave] Todo mundo congelou. Menos eu."),
n5=(N,"[suspense, devagar] Aí... a lua piscou. [pausa] Só que não era a lua. Era o olho dele."),
n6=(N,"[aterrorizado, voz grave] Ele come o último segundo do ano. E todo mundo que estiver... dentro dele."),
k0=(K,"[demoníaco, gutural, muito lento, ameaçador] Obrigado... pela areia."),
n7=(N,"[desesperado, ofegante, gritando] Era ele! O homem sem rosto... era ele! Só me restava um rojão de verdade!"),
s1=(N,"[sussurrando, desesperado, tremendo, chorando] Acende... acende, pelo amor de Deus... [voz falhando] por favor... acende!"),
g0=(N,"[chorando de pavor, voz tremendo, ofegante] Não... não, não, não... [gritando] não!"),
n9=(N,"[aliviado, depois triste, voz grave] O relógio andou. Meia-noite. Todo mundo se abraçou."),
s3=(N,"[voz baixa, tremendo, confuso, quase chorando] Ei... eu tô aqui. [pausa] Gente? [chorando] Por que ninguém me vê?"),
n10=(N,"[sombrio, voz grave, devagar] Eu fiquei preso no último segundo. Até ele me fazer uma proposta."),
k1=(K,"[demoníaco, gutural, muito lento, ameaçador] Venda... de novo."),
n11=(N,"[sombrio, frio, voz grave, devagar] Por isso eu voltei. [pausa] E esse ano... eu vendi na sua rua."),
s2=(N,"[sussurrando, ameaçador, bem devagar] Se o seu rojão falhar... [pausa] não olha pra lua."))
if __name__=='__main__':
    from fala4 import tts
    J=[(t,v,f'/tmp/claude-0/s/651813703852/scratchpad/k28/v/{n}_{k}.mp3') for n,(v,t) in L.items() for k in range(4 if n[0] in 'sgk' else 2)]
    with T(5) as x: list(x.map(lambda a:tts(*a),J))
