import sys;sys.path.append('/tmp/claude-0/s/651813703852/scratchpad')
from fala4 import tts
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4';K='44226052eddf41019439acfc24849931'
L=dict(
n0=(N,"[voz grave, baixa, sombrio, devagar] Na noite de Natal, se um sino tocar dentro da sua casa... não se mexe. Ele só enxerga quem corre."),
n1=(N,"[amargo, arrependido] Eu descobri isso tarde demais."),
n2=(N,"[contando um segredo, voz baixa] Naquela tarde, eu era o Papai Noel da praça. Quarenta crianças me entregaram a cartinha... e eu roubei os quarenta presentes."),
n3=(N,"[tenso, devagar] Meia-noite. O sino tocou... do lado de dentro."),
s0=(N,"[sussurrando, com medo, voz trêmula] Eu... eu não tenho sino."),
n4=(N,"[tenso, sombrio] A luz morreu. Depois veio o cheiro... carne podre. E canela."),
n5=(N,"[sombrio, devagar, com pavor] Tinha pegadas no chão. Só que elas não vinham da porta... [pausa] elas desciam da parede."),
s1=(N,"[sussurrando, apavorado, voz trêmula, falando sozinho] Não se mexe... não se mexe... não se mexe..."),
n6=(N,"[voz baixa, horrorizado] Ele chegou tão perto... que eu senti a língua dele no meu rosto."),
n7=(N,"[tenso, seco] E aí... o meu celular tocou."),
n8=(N,"[ofegante, gritando, desesperado] Eu corri!"),
s2=(N,"[sussurrando, voz trêmula, quase chorando, falando sozinho, apavorado] Ela não sai... a roupa... ela não sai... por que ela não sai?!"),
n9=(N,"[horrorizado, voz baixa, devagar] Não tinha mais costura. Era pele."),
k0=(K,"[voz monstruosa, grave, rouca, devagar, ameaçador] Você vestiu a pele dele. Agora... ela é sua."),
g0=(N,"[gritando de terror, desesperado] Não! Não! Nããão!"),
n10=(N,"[voz baixa, sombrio, devagar] Dentro do saco dele... não é vazio. Tem outros. Todos vestidos de Papai Noel."),
n11=(N,"[sombrio, frio, devagar] Todo Natal, ele solta um de nós... pra buscar o próximo."),
n12=(N,"[calmo, frio, ameaçador] Este ano... sou eu."),
s3=(N,"[sussurrando no ouvido, ameaçador, devagar] Tá ouvindo o sino? ... Não se mexe."))
if __name__=='__main__':
    with T(4) as x: list(x.map(lambda a:tts(*a),[(t,v,f'/tmp/claude-0/s/651813703852/scratchpad/k25/v/{n}_{k}.mp3') for n,(v,t) in L.items() for k in(0,1)]))
