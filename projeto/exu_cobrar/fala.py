import sys,glob,os
for d in ('.','ia','p2','novo','k3'): sys.path.append(d)
from fala4 import tts
from concurrent.futures import ThreadPoolExecutor as T
N=["[baixo, com medo, devagar] Eu moro sozinho. [pausa] Mas na minha casa... tem um quarto de criança.",
"[baixo, lembrando] Sete anos atrás, eu devia até a roupa do corpo. Então fui na encruzilhada.",
"[sussurrando, com medo] Ele já estava me esperando.",
"[desesperado, seco] Leva o que eu não sentir falta.",
"[orgulhoso, rápido] Fiquei rico. Casa, carro, dinheiro. Tudo.",
"[confuso, assustado, devagar] Até eu achar essa foto. Eu... abraçado com uma mulher e uma menina. Sem rosto.",
"[sussurrando, com medo] Naquela noite, ele veio cobrar.",
"[desesperado, chorando] Eu implorei: devolve elas. E me leva no lugar.",
"[baixo, triste] Ele cumpriu."]
X=["[grave, calmo, ameaçador, devagar] O que você me dá em troca?","[risada grave e lenta] Tá fechado.","[grave, calmo, frio, devagar] Eu só levei... o que você não sentiu falta."]
M="[calma, carinhosa] Que homem na janela, filha? [pausa] Não tem ninguém. [pausa] A gente mora sozinha."
V=dict(nar='dfe49f8dc6e145238ca87f97ab89f3a5',ter='4d72497e3ceb4c75a7c5563900975afd');E=dict(exa='c1d41f395b1b41158587c63e9ac285a0',exb='bb27d655555e49ff92fec40f478066d4')
J=[(N[i],v,f'p3/v/{n}{i}_{k}.mp3') for n,v in V.items() for i in range(9) for k in(0,1)]+[(X[i],v,f'p3/v/{n}{i}_{k}.mp3') for n,v in E.items() for i in range(3) for k in(0,1,2)]+[(M,'ca0326921a254a7295650b2cf85fe098',f'p3/v/mul_{k}.mp3') for k in(0,1,2)]
with T(5) as e: list(e.map(lambda a:tts(*a),[j for j in J if not os.path.exists(j[2])]))
