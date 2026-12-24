import sys;sys.path.append('.')
from fala4 import tts
from concurrent.futures import ThreadPoolExecutor as T
N='dfe49f8dc6e145238ca87f97ab89f3a5';E='c1d41f395b1b41158587c63e9ac285a0';H='4d72497e3ceb4c75a7c5563900975afd';C='635ad7702b6e48b5aaa56e21d4c06cec'
L=dict(
e0=(E,"[voz grave, calmo, ameaçador] Tião... eu vim buscar o que é meu."),
n0=(N,"[voz baixa, tenso] Ele ficou rico numa noite só. Mas não lembrava... o que tinha dado em troca."),
n1=(N,"[sério, contando uma história] Sete anos antes, Tião não tinha nada. Devia no bar. Devia o aluguel. Devia até o pão."),
n2=(N,"[triste, voz baixa] A mulher chorava escondida. E a filha... dormia com fome."),
n3=(N,"[sério, devagar] Naquela noite, ele bebeu tudo o que tinha. E foi parar na encruzilhada."),
h0=(H,"[gritando, bêbado, desesperado] Alguém me tira dessa vida!"),
e1=(E,"[voz grave, calmo] Eu tiro. Mas palavra dada comigo... não volta. O que você me dá?"),
n4=(N,"[mistério, voz baixa] Tião riu. Falou alguma coisa. E apertou a mão dele."),
n5=(N,"[surpreso, animado] Acordou outro homem! Magro. Bonito. E rico."),
n6=(N,"[animado, rápido] Era carro, bebida, festa, mulher. Todo dia. A noite toda."),
n7=(N,"[triste, sério] A mulher ligava. A filha ligava. Ele nunca mais atendeu."),
n8=(N,"[tenso, voz baixa] Até que, sete anos depois... a música parou sozinha."),
n9=(N,"[sussurrando, com medo, devagar] Na primeira noite, ele ouviu passos. Na segunda, o cheiro de charuto. Na terceira... bateram na porta."),
h1=(H,"[desesperado, chorando, implorando] Leva o carro! Leva a casa! Leva tudo!"),
e2=(E,"[voz grave, frio, calmo] Isso já era meu."),
h2=(H,"[apavorado, chorando, gritando] Então o que foi que eu te dei?!"),
e3=(E,"[voz grave, devagar] O seu nome."),
h3=(H,"[bêbado, rindo, debochado] Leva o meu nome! Ninguém chama por ele mesmo!"),
n10=(N,"[emocionado, voz baixa] Ele correu pra única casa que ainda podia chamar por ele."),
c0=(C,"[criança, confusa, voz baixa] Mãe... tem um moço na porta."),
n11=(N,"[grave, sério, devagar] O Exu não roubou nada. Só cobrou... a palavra."))
if __name__=='__main__':
    with T(4) as x: list(x.map(lambda a:tts(*a),[(t,v,f'p6/v/{n}_{k}.mp3') for n,(v,t) in L.items() for k in(0,1)]))
