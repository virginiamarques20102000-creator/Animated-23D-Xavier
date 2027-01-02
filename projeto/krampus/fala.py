import sys;sys.path.append('/tmp/claude-0/s/651813703852/scratchpad')
from fala4 import tts
from concurrent.futures import ThreadPoolExecutor as T
H='4d72497e3ceb4c75a7c5563900975afd';E='c1d41f395b1b41158587c63e9ac285a0'
L=dict(
v0=(H,"[sussurrando, com medo] Tem um sino tocando dentro da minha casa. Só que eu moro sozinho... e eu não tenho sino."),
v1=(H,"[tenso, voz baixa] Toda vez que ele toca... uma luz apaga. Já foram três. Faltam duas."),
v2=(H,"[nervoso, voz baixa] E eu acho que eu sei... o que ele veio buscar."),
v3=(H,"[animado, contando vantagem] Hoje de tarde, eu era o Papai Noel da praça! Foto, abraço, ho ho ho!"),
v4=(H,"[malandro, voz baixa] O povo doou quarenta brinquedos pras crianças do orfanato. E quem ficou com a chave... fui eu."),
v5=(H,"[rindo baixinho, debochado] Ninguém viu. Amanhã eu vendo tudo."),
v6=(H,"[estranhando] Ué... neve? Aqui nunca nevou."),
v7=(H,"[sussurrando, apavorado] Quarta luz. Tem pegada na minha sala. Não é de sapato... é de casco."),
v8=(H,"[sussurrando, apavorado] Quinta."),
k0=(E,"[voz grave, calmo, ameaçador] Você vestiu a roupa dele."),
v9=(H,"[apavorado, gritando] É só uma fantasia!"),
k1=(E,"[voz grave, frio, devagar] Então tira."),
v10=(H,"[desesperado, fazendo força] Não sai... Por que que não sai?! Tá grudado em mim!"),
v11=(H,"[chorando, implorando, gritando] Eu devolvo! Eu devolvo tudo!"),
k2=(E,"[voz grave, devagar, satisfeito] Vai devolver. Casa por casa."),
v12=(H,"[calmo, voz baixa, misterioso] De manhã... quarenta presentes, em quarenta portas. Disseram que foi milagre."),
v13=(H,"[voz baixa, sério] Ninguém perguntou das pegadas."),
v14=(H,"[grave, calmo, sombrio] O Krampus não leva gente ruim embora. Ele contrata."),
v15=(H,"[sussurrando, sombrio, devagar] E esse sino que você tá ouvindo agora... não é do vídeo."))
if __name__=='__main__':
    with T(4) as x: list(x.map(lambda a:tts(*a),[(t,v,f'/tmp/claude-0/s/651813703852/scratchpad/k9/v/{n}_{k}.mp3') for n,(v,t) in L.items() for k in(0,1)]))
