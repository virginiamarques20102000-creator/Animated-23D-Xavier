// gerado por gerar_planos.py — um plano por frase (dois nas longas), do gancho ao dia 30
const GERADOS: Plano[] = [
  // Imagine acordar em um reino medieval onde os mortos não permanecem mortos.
  Q(0, "aldeia", "nevoa", "medio", "in", "acorda", 0, 9, {"dia": 1, "ox": 0.95, "k": "reino"}),
  // As cidades estão abandonadas,
  Q(1, "cidadePano", "crepusculo", "drone", "voa", "vista", 0, 10, {"dia": 1, "ox": -3.0, "ate": "os", "d": 16, "cy": 4}),
  // os castelos foram tomados e milhares de pessoas estão vagando pelas ruas...
  Q(1, "cidadePano", "dusk1", "geral", "dir", "horda", 0, 10, {"dia": 1, "ox": 1.8, "w": "os", "k": "pessoas"}),
  // mas elas não estão procurando comida como pessoas normais.
  Q(2, "cidadePano", "belfast", "medio", "dir", "horda", 0, 10, {"dia": 1, "ox": 0.95, "k": "pessoas"}),
  // Elas querem você.
  Q(3, "cidadeM", "noite", "medio", "esq", "ataca", 0, 8, {"dia": 1, "ox": -0.95, "k": "voce"}),
  // E o pior?
  Q(4, "estradaZ", "nublado", "rosto", "in", "pensa", 0, 9, {"dia": 1, "ox": -0.5}),
  // Eu não tenho um exército, não tenho uma fortaleza e muito menos equipamentos para enfrentar essas criaturas.
  Q(5, "estradaZ", "cinza", "geral", "esq", "anda", 0, 9, {"dia": 1, "ox": -1.8}),
  // Minha única chance é sobreviver durante trinta dias,
  Q(6, "colina", "por", "alto", "dir", "vista", 0, 9.5, {"dia": 1, "ox": 2.4, "ate": "construir", "d": 16, "cy": 4}),
  // construir um lugar seguro e descobrir se ainda existe alguma esperança nesse reino.
  Q(6, "colina", "entardecer", "geral", "in", "vista", 0, 9.5, {"dia": 1, "ox": 1.8, "w": "construir"}),
  // Mas existe um pequeno problema...
  Q(7, "floresta", "lua", "geral", "dir", "espreita", 0, 9, {"dia": 1, "ox": 1.8}),
  // Os zumbis não são a única coisa tentando me matar.
  Q(8, "floresta", "noite", "alto", "esq", "horda", 0, 9, {"dia": 1, "ox": -2.4, "k": "zumbis"}),
  // Dia um.
  Q(9, "aldeia", "tempestade", "drone", "in", "dia", 0, 9, {"dia": 1, "ox": -3.0, "tr": "escuro"}),
  // O fim do reino.
  Q(10, "aldeia", "nevoa", "geral", "esq", "titulo", 0, 9, {"dia": 1, "ox": -1.8, "txt": "O FIM DO REINO"}),
  // Tudo começou quando percebi que alguma coisa estava terrivelmente errada.
  Q(11, "aldeia", "misto", "medio", "dir", "anda", 0, 9, {"dia": 1, "ox": 0.95}),
  // As ruas estavam vazias, as casas abandonadas e havia sinais de destruição por todos os lados.
  Q(12, "praca", "lama", "geral", "dir", "explora", 0, 9, {"dia": 1, "ox": 1.8}),
  // Eu não sabia exatamente o que havia acontecido, mas uma coisa era evidente: aquele reino havia caído.
  Q(13, "praca", "kl6", "geral", "esq", "olha", 0, 9, {"dia": 1, "ox": -1.8}),
  // E eu provavelmente era uma das últimas pessoas vivas por ali.
  Q(14, "praca", "kl7", "close", "in", "pensa", 0, 9, {"dia": 1, "ox": 0.6}),
  // Minha primeira missão era simples: encontrar recursos antes que anoitecesse.
  Q(15, "praca", "tumulos", "medio", "in", "recolhe", 0, 9, {"dia": 1, "ox": -0.95}),
  // Afinal, enfrentar criaturas desconhecidas sem comida,
  Q(16, "praca", "kl3", "alto", "esq", "anda", 0, 9, {"dia": 1, "ox": -2.4, "ate": "equipamentos"}),
  // equipamentos ou abrigo parecia uma péssima ideia.
  Q(16, "praca", "nublado", "geral", "dir", "anda", 0, 9, {"dia": 1, "ox": 1.8, "w": "equipamentos"}),
  // Encontrei alguns materiais espalhados e comecei a procurar um lugar onde pudesse passar a primeira noite.
  Q(17, "casebre", "cinza", "geral", "voa", "recolhe", 0, 8, {"dia": 1, "ox": 1.8}),
  // Mas, enquanto explorava, ouvi um barulho atrás de mim.
  Q(18, "estradaZ", "rosendal", "medio", "dir", "susto", 0, 9, {"dia": 1, "ox": 0.95, "k": "ouvi"}),
  // Quando me virei, havia uma criatura caminhando lentamente na minha direção.
  Q(19, "estradaZ", "crepusculo", "medio", "esq", "zumbiVem", 0, 9, {"dia": 1, "ox": -0.95, "k": "criatura"}),
  // Era um zumbi.
  Q(20, "estradaZ", "dusk1", "rosto", "out", "rostoZ", 0, 9, {"dia": 1, "ox": -0.5, "k": "zumbi"}),
  // E ele não estava sozinho.
  Q(21, "estradaZ", "belfast", "geral", "out", "horda", 0, 9, {"dia": 1, "ox": 1.8, "k": "sozinho"}),
  // Dia dois.
  Q(22, "campos", "tempestade", "alto", "dir", "dia", 0, 8, {"dia": 2, "ox": 2.4, "tr": "escuro"}),
  // Eles estão por toda parte.
  Q(23, "campos", "nevoa", "medio", "out", "horda", 0, 8, {"dia": 2, "ox": 0.95, "k": "toda"}),
  // Depois do primeiro encontro, percebi que não poderia simplesmente andar pelo reino como se nada estivesse acon
  Q(24, "campos", "misto", "medio", "in", "pensa", 0, 8, {"dia": 2, "ox": -0.95}),
  // Os zumbis estavam espalhados pelas estradas e qualquer barulho poderia chamar a atenção deles.
  Q(25, "estradaZ", "lama", "medio", "dir", "espreita", 0, 9, {"dia": 2, "ox": 0.95}),
  // Passei o dia procurando materiais e tentando conseguir minha primeira arma decente.
  Q(26, "ruinasZ", "kl6", "close", "esq", "recolhe", 0, 9, {"dia": 2, "ox": -0.6}),
  // Não era exatamente o equipamento de um grande cavaleiro medieval,
  Q(27, "ruinasZ", "kl7", "medio", "esq", "luta", 0, 9, {"dia": 2, "ox": -0.95, "ate": "mas"}),
  // mas naquele momento qualquer coisa que pudesse manter aquelas criaturas longe já era suficiente.
  Q(27, "ruinasZ", "tumulos", "geral", "dir", "luta", 0, 9, {"dia": 2, "ox": 1.8, "w": "mas"}),
  // Também encontrei uma pequena construção abandonada.
  Q(28, "casebre", "kl3", "medio", "esq", "anda", 0, 8, {"dia": 2, "ox": -0.95}),
  // Ela não era bonita, não era confortável e provavelmente tinha mais problemas do que uma casa deveria ter.
  Q(29, "casebre", "nublado", "medio", "in", "olha", 0, 8, {"dia": 2, "ox": -0.95}),
  // Mas tinha paredes.
  Q(30, "cabana", "cinza", "rosto", "in", "olha", 0, 4.2, {"dia": 2, "ox": 0.5}),
  // E, naquele momento, paredes eram praticamente um luxo.
  Q(31, "cabana", "tempestade", "rosto", "out", "pensa", 0, 4.2, {"dia": 2, "ox": -0.5}),
  // Dia três.
  Q(32, "aldeia", "nevoa", "geral", "esq", "dia", 0, 9, {"dia": 3, "ox": -1.8, "tr": "escuro"}),
  // Encontrei um refúgio.
  Q(33, "aldeia", "misto", "alto", "esq", "titulo", 0, 9, {"dia": 3, "ox": -2.4, "txt": "ENCONTREI UM REFÚGIO"}),
  // Depois de passar duas noites praticamente sem segurança, encontrei um abrigo abandonado.
  Q(34, "aldeia", "lama", "alto", "dir", "anda", 0, 9, {"dia": 3, "ox": 2.4}),
  // O lugar estava destruído, mas ainda poderia ser aproveitado.
  Q(35, "refugio", "kl6", "geral", "in", "olha", 0, 5.4, {"dia": 3, "ox": -0.6}),
  // Comecei a limpar a área, organizar os recursos e reforçar as entradas.
  Q(36, "refugio", "kl7", "medio", "dir", "constroi", 0, 5.4, {"dia": 3, "ox": 0.6, "cy": 1.0}),
  // Pela primeira vez desde o início do apocalipse, tive a sensação de que poderia sobreviver.
  Q(37, "refugio", "tumulos", "medio", "esq", "descansa", 0, 5.4, {"dia": 3, "ox": -0.6, "cy": 1.0}),
  // Até perceber uma coisa.
  Q(38, "refugio", "kl3", "close", "dir", "pensa", 0, 5.4, {"dia": 3, "ox": 0.6}),
  // Havia marcas de sangue nas paredes.
  Q(39, "refugio", "nublado", "close", "in", "sangue", 0, 5.4, {"dia": 3, "ox": -0.6, "k": "sangue"}),
  // E algumas delas pareciam bastante recentes.
  Q(40, "refugio", "cinza", "medio", "out", "sangue", 0, 5.4, {"dia": 3, "ox": 0.6, "k": "recentes"}),
  // Dia quatro.
  Q(41, "refugio", "tempestade", "geral", "voa", "dia", 0, 5.4, {"dia": 4, "ox": -0.6, "tr": "escuro"}),
  // A primeira noite de verdade.
  Q(42, "refugio", "nevoa", "medio", "esq", "titulo", 0, 5.4, {"dia": 4, "ox": -0.6, "txt": "A PRIMEIRA NOITE DE VERDADE"}),
  // Decidi transformar aquele abrigo em minha primeira base.
  Q(43, "refugio", "misto", "medio", "dir", "pensa", 0, 5.4, {"dia": 4, "ox": 0.6}),
  // Passei o dia reforçando as defesas e preparando tudo para a noite.
  Q(44, "refugio", "lama", "medio", "esq", "barricada", 0, 5.4, {"dia": 4, "ox": -0.6, "cy": 1.0}),
  // Mas, quando escureceu, ouvi passos do lado de fora.
  Q(45, "refugio", "lua", "medio", "out", "gemidos", 0, 5.4, {"dia": 4, "ox": -0.6}),
  // Depois vieram os gemidos.
  Q(46, "refugio", "noite", "close", "esq", "gemidos", 0, 5.4, {"dia": 4, "ox": -0.6}),
  // E então começaram as batidas na porta.
  Q(47, "refugio", "lua", "medio", "in", "porta", 0, 5.4, {"dia": 4, "ox": -0.6, "k": "batidas"}),
  // Eu não conseguia enxergar quantos eram, mas sabia que havia alguma coisa tentando entrar.
  Q(48, "refugio", "noite", "geral", "out", "porta", 0, 5.4, {"dia": 4, "ox": 0.6, "k": "entrar"}),
  // Fiquei esperando, segurando minha arma e torcendo para que aquelas paredes aguentassem.
  Q(49, "refugio", "lua", "medio", "dir", "porta", 0, 5.4, {"dia": 4, "ox": 0.6, "k": "arma"}),
  // Naquela noite, descobri que sobreviver durante o dia era fácil.
  Q(50, "refugio", "noite", "rosto", "in", "pensa", 0, 5.4, {"dia": 4, "ox": 0.5}),
  // O verdadeiro problema começava quando o sol desaparecia.
  Q(51, "aldeia", "lua", "drone", "voa", "vista", 0, 9, {"dia": 4, "ox": -3.0}),
  // Dia cinco.
  Q(52, "acampamento2", "kl6", "alto", "dir", "dia", 0, 8, {"dia": 5, "ox": 2.4, "tr": "escuro"}),
  // Preciso de armas melhores.
  Q(53, "acampamento2", "kl7", "geral", "dir", "titulo", 0, 8, {"dia": 5, "ox": 1.8, "txt": "PRECISO DE ARMAS MELHORES"}),
  // Minha pequena arma já não parecia suficiente.
  Q(54, "acampamento2", "tumulos", "close", "dir", "pensa", 0, 8, {"dia": 5, "ox": 0.6}),
  // Se eu quisesse sobreviver por mais tempo, precisaria encontrar equipamentos melhores.
  Q(55, "acampamento2", "kl3", "geral", "esq", "anda", 0, 8, {"dia": 5, "ox": -1.8}),
  // Saí em busca de materiais e encontrei uma área que parecia ter sido abandonada às pressas.
  Q(56, "acampamento2", "nublado", "medio", "esq", "explora", 0, 8, {"dia": 5, "ox": -0.95}),
  // Havia recursos espalhados e alguns equipamentos que poderiam ser úteis.
  Q(57, "acampamento2", "cinza", "medio", "out", "recolhe", 0, 8, {"dia": 5, "ox": -0.95}),
  // O problema era que vários zumbis estavam protegendo o local.
  Q(58, "acampamento2", "tempestade", "alto", "esq", "horda", 0, 8, {"dia": 5, "ox": -2.4, "k": "zumbis"}),
  // Tive que escolher entre abandonar tudo ou arriscar minha vida para conseguir aqueles materiais.
  Q(59, "acampamento2", "nevoa", "medio", "in", "pensa", 0, 8, {"dia": 5, "ox": -0.95}),
  // E, obviamente, escolhi a opção que poderia acabar comigo.
  Q(60, "acampamento2", "misto", "medio", "dir", "luta", 0, 8, {"dia": 5, "ox": 0.95}),
  // Dia seis.
  Q(61, "ruinasZ", "lama", "geral", "in", "dia", 0, 9, {"dia": 6, "ox": -1.8, "tr": "escuro"}),
  // Uma descoberta terrível.
  Q(62, "ruinasZ", "kl6", "alto", "dir", "titulo", 0, 9, {"dia": 6, "ox": 2.4, "txt": "UMA DESCOBERTA TERRÍVEL"}),
  // Enquanto explorava uma região próxima,
  Q(63, "ruinasZ", "kl7", "geral", "esq", "explora", 0, 9, {"dia": 6, "ox": -1.8, "ate": "encontrei"}),
  // encontrei uma construção que parecia ter sido utilizada como esconderijo.
  Q(63, "ruinasZ", "tumulos", "medio", "esq", "explora", 0, 9, {"dia": 6, "ox": -0.95, "w": "encontrei"}),
  // Mas havia algo estranho.
  Q(64, "esconderijo", "kl3", "medio", "out", "olha", 0, 6, {"dia": 6, "ox": -0.95}),
  // Os corpos estavam espalhados pelo chão e as portas tinham sido destruídas por dentro.
  Q(65, "esconderijo", "nublado", "geral", "out", "corpos", 0, 6, {"dia": 6, "ox": 1.8}),
  // Aquilo não parecia um ataque comum.
  Q(66, "esconderijo", "cinza", "rosto", "out", "pensa", 0, 6, {"dia": 6, "ox": -0.5}),
  // Comecei a investigar e encontrei sinais de que alguém havia tentado se proteger ali.
  Q(67, "esconderijo", "tempestade", "geral", "dir", "explora", 0, 6, {"dia": 6, "ox": 1.8}),
  // Mas não conseguiu.
  Q(68, "esconderijo", "nevoa", "close", "in", "sangue", 0, 6, {"dia": 6, "ox": -0.6}),
  // Peguei tudo que ainda poderia aproveitar e saí rapidamente.
  Q(69, "esconderijo", "misto", "geral", "esq", "recolhe", 0, 6, {"dia": 6, "ox": -1.8}),
  // Não queria descobrir o que havia acontecido com aquelas pessoas.
  Q(70, "ruinasZ", "lama", "medio", "dir", "anda", 0, 9, {"dia": 6, "ox": 0.95}),
  // Dia sete.
  Q(71, "cabana", "kl6", "geral", "in", "dia", 0, 4.2, {"dia": 7, "ox": 0.6, "tr": "escuro"}),
  // Uma semana no inferno.
  Q(72, "cabana", "kl7", "medio", "dir", "titulo", 0, 4.2, {"dia": 7, "ox": 0.6, "txt": "UMA SEMANA NO INFERNO"}),
  // Já havia sobrevivido durante sete dias.
  Q(73, "cabana", "tumulos", "close", "esq", "pensa", 0, 4.2, {"dia": 7, "ox": -0.6}),
  // Não era exatamente uma conquista impressionante, considerando que ainda estava vivendo em um abrigo improvisad
  Q(74, "cabana", "kl3", "geral", "voa", "descansa", 0, 4.2, {"dia": 7, "ox": -0.6}),
  // Mas pelo menos continuava vivo.
  Q(75, "cabana", "nublado", "medio", "esq", "come", 0, 4.2, {"dia": 7, "ox": -0.6, "cy": 1.0}),
  // Decidi que estava na hora de pensar maior.
  Q(76, "cabana", "cinza", "medio", "out", "pensa", 0, 4.2, {"dia": 7, "ox": -0.6}),
  // Não queria passar o restante do apocalipse escondido atrás de uma porta.
  Q(77, "cabana", "tempestade", "rosto", "in", "olha", 0, 4.2, {"dia": 7, "ox": 0.5}),
  // Precisava de uma fortaleza.
  Q(78, "colina", "por", "alto", "dir", "vista", 0, 9.5, {"dia": 7, "ox": 2.4, "d": 16, "cy": 4}),
  // Um lugar com muros, defesas e espaço suficiente para resistir a uma grande invasão.
  Q(79, "colina", "entardecer", "geral", "out", "vista", 0, 9.5, {"dia": 7, "ox": 1.8}),
  // E eu sabia exatamente onde começar a procurar.
  Q(80, "colina", "rosendal", "alto", "esq", "anda", 0, 9.5, {"dia": 7, "ox": -2.4, "d": 16, "cy": 4}),
  // Dia oito.
  Q(81, "fortExt", "nevoa", "alto", "desce", "dia", 0, 12, {"dia": 8, "ox": 2.4, "tr": "escuro"}),
  // A fortaleza abandonada.
  Q(82, "fortExt", "misto", "geral", "dir", "titulo", 0, 12, {"dia": 8, "ox": 1.8, "txt": "A FORTALEZA ABANDONADA"}),
  // Encontrei uma antiga construção medieval que poderia servir como base.
  Q(83, "fortExt", "lama", "geral", "esq", "anda", 0, 12, {"dia": 8, "ox": -1.8}),
  // O lugar tinha muros, torres e uma localização muito melhor que meu esconderijo anterior.
  Q(84, "fortExt", "kl6", "drone", "in", "vista", 0, 12, {"dia": 8, "ox": -3.0}),
  // Mas estava completamente abandonado.
  Q(85, "fortExt", "kl7", "medio", "esq", "explora", 0, 12, {"dia": 8, "ox": -0.95}),
  // Comecei a explorar cada parte da construção e encontrei
  Q(86, "patio", "tumulos", "close", "dir", "recolhe", 0, 9, {"dia": 8, "ox": 0.6, "ate": "materiais"}),
  // materiais que poderiam ser utilizados na reconstrução.
  Q(86, "patio", "kl3", "medio", "dir", "recolhe", 0, 9, {"dia": 8, "ox": 0.95, "w": "materiais"}),
  // Porém, havia um detalhe que eu não tinha percebido.
  Q(87, "patio", "nublado", "geral", "in", "olha", 0, 9, {"dia": 8, "ox": -1.8}),
  // A fortaleza já estava ocupada.
  Q(88, "patio", "cinza", "geral", "voa", "horda", 0, 9, {"dia": 8, "ox": 1.8}),
  // E seus habitantes não eram exatamente amigáveis.
  Q(89, "patio", "tempestade", "geral", "out", "zumbiVem", 0, 9, {"dia": 8, "ox": -1.8}),
  // Dia nove.
  Q(90, "corredor", "nevoa", "geral", "dir", "dia", 0, 8, {"dia": 9, "ox": 0.6, "tr": "escuro"}),
  // Preciso limpar o local.
  Q(91, "corredor", "misto", "geral", "esq", "titulo", 0, 8, {"dia": 9, "ox": -0.6, "txt": "PRECISO LIMPAR O LOCAL"}),
  // Não havia como construir uma base naquele lugar
  Q(92, "corredor", "lama", "rosto", "out", "pensa", 0, 8, {"dia": 9, "ox": 0.5, "ate": "enquanto"}),
  // enquanto os zumbis continuassem circulando livremente.
  Q(92, "corredor", "kl6", "close", "in", "pensa", 0, 8, {"dia": 9, "ox": -0.6, "w": "enquanto"}),
  // Então comecei a eliminar as criaturas que estavam dentro da fortaleza.
  Q(93, "corredor", "kl7", "geral", "in", "luta", 0, 8, {"dia": 9, "ox": 0.6}),
  // Cada corredor era uma surpresa desagradável.
  Q(94, "corredor", "tumulos", "medio", "esq", "emboscada", 0, 8, {"dia": 9, "ox": -0.6, "k": "surpresa"}),
  // Alguns zumbis estavam escondidos nos cômodos,
  Q(95, "comodo", "kl3", "geral", "voa", "emboscada", 0, 5.2, {"dia": 9, "ox": 0.6, "ate": "enquanto", "k": "escondidos"}),
  // enquanto outros apareceram quando comecei a fazer barulho.
  Q(95, "comodo", "nublado", "medio", "out", "emboscada", 0, 5.2, {"dia": 9, "ox": -0.6, "w": "enquanto", "k": "apareceram"}),
  // Foi uma batalha muito mais difícil do que imaginei.
  Q(96, "corredor", "cinza", "medio", "in", "luta", 0, 8, {"dia": 9, "ox": 0.6}),
  // Mas, depois de muito esforço, consegui recuperar uma parte da construção.
  Q(97, "patio", "tempestade", "medio", "dir", "corpos", 0, 9, {"dia": 9, "ox": 0.95}),
  // Pela primeira vez, tinha um lugar que realmente poderia chamar de meu.
  Q(98, "patio", "nevoa", "medio", "esq", "vitoria", 0, 9, {"dia": 9, "ox": -0.95}),
  // Dia dez.
  Q(99, "patio", "misto", "drone", "voa", "dia", 0, 9, {"dia": 10, "ox": -3.0, "tr": "escuro"}),
  // Minha primeira fortaleza.
  Q(100, "patio", "lama", "medio", "dir", "titulo", 0, 9, {"dia": 10, "ox": 0.95, "txt": "MINHA PRIMEIRA FORTALEZA"}),
  // Dez dias.
  Q(101, "adarve", "kl6", "alto", "dir", "vista", 0, 9.4, {"dia": 10, "ox": 2.4}),
  // Foi o tempo necessário para sair de um sobrevivente indefeso e conseguir minha primeira fortaleza.
  Q(102, "patio", "kl7", "medio", "in", "pensa", 0, 9, {"dia": 10, "ox": 0.95}),
  // Comecei a reforçar os muros, organizar os materiais e preparar os pontos de defesa.
  Q(103, "patio", "tumulos", "geral", "out", "constroi", 0, 9, {"dia": 10, "ox": -1.8}),
  // Também percebi que precisava armazenar comida
  Q(104, "despensa", "kl3", "medio", "dir", "bau", 0, 4.4, {"dia": 10, "ox": 0.6, "ate": "suficiente"}),
  // suficiente para não depender de expedições constantes.
  Q(104, "despensa", "nublado", "geral", "dir", "bau", 0, 4.4, {"dia": 10, "ox": 0.6, "w": "suficiente"}),
  // Mas enquanto trabalhava, observei algo preocupante no horizonte.
  Q(105, "adarve", "cinza", "medio", "esq", "vigia", 0, 9.4, {"dia": 10, "ox": -0.95}),
  // Havia uma quantidade enorme de zumbis caminhando na direção da região.
  Q(106, "adarve", "tempestade", "geral", "esq", "hordaLonge", 0, 9.4, {"dia": 10, "ox": -1.8, "cy": 0.2}),
  // Eu ainda não sabia, mas aquela fortaleza estava prestes a se tornar um alvo.
  Q(107, "adarve", "nevoa", "rosto", "in", "pensa", 0, 9.4, {"dia": 10, "ox": 0.5}),
  // Dia onze.
  Q(108, "fortExt", "misto", "alto", "esq", "dia", 0, 12, {"dia": 11, "ox": -2.4, "tr": "escuro"}),
  // A expedição mais perigosa.
  Q(109, "fortExt", "lama", "geral", "esq", "titulo", 0, 12, {"dia": 11, "ox": -1.8, "txt": "A EXPEDIÇÃO MAIS PERIGOSA"}),
  // Precisava encontrar mais recursos antes que a situação piorasse.
  Q(110, "fortExt", "kl6", "close", "esq", "pensa", 0, 12, {"dia": 11, "ox": -0.6}),
  // Saí da fortaleza e fui explorar uma região distante.
  Q(111, "estradaZ", "kl7", "medio", "dir", "anda", 0, 9, {"dia": 11, "ox": 0.95}),
  // O plano era entrar, conseguir o máximo de materiais possível e voltar antes do anoitecer.
  Q(112, "estradaZ", "tumulos", "alto", "esq", "anda", 0, 9, {"dia": 11, "ox": -2.4}),
  // Mas encontrei uma quantidade muito maior de zumbis do que esperava.
  Q(113, "aldeia", "kl3", "medio", "in", "horda", 0, 9, {"dia": 11, "ox": 0.95, "k": "quantidade"}),
  // Fui obrigado a mudar minha rota e procurar outro caminho.
  Q(114, "aldeia", "nublado", "geral", "dir", "espreita", 0, 9, {"dia": 11, "ox": 1.8}),
  // O problema é que, quanto mais eu avançava, mais difícil ficava encontrar uma saída.
  Q(115, "floresta", "crepusculo", "geral", "esq", "explora", 0, 9, {"dia": 11, "ox": -1.8}),
  // E estava começando a escurecer.
  Q(116, "floresta", "dusk1", "medio", "dir", "olha", 0, 9, {"dia": 11, "ox": 0.95}),
  // Dia doze.
  Q(117, "floresta", "noite", "geral", "dir", "dia", 0, 9, {"dia": 12, "ox": 1.8, "tr": "escuro"}),
  // Quase não voltei.
  Q(118, "floresta", "lua", "alto", "dir", "titulo", 0, 9, {"dia": 12, "ox": 2.4, "txt": "QUASE NÃO VOLTEI"}),
  // A expedição havia se transformado em uma armadilha.
  Q(119, "aldeia", "noite", "alto", "esq", "horda", 0, 9, {"dia": 12, "ox": -2.4}),
  // Eu estava cercado e precisava encontrar uma maneira de escapar.
  Q(120, "aldeia", "lua", "geral", "esq", "cercado", 0, 9, {"dia": 12, "ox": -1.8}),
  // Tentei enfrentar algumas criaturas, mas percebi que continuar lutando seria um erro.
  Q(121, "aldeia", "noite", "geral", "in", "luta", 0, 9, {"dia": 12, "ox": 1.8}),
  // Então comecei a correr.
  Q(122, "floresta", "lua", "geral", "dir", "foge", 0, 9, {"dia": 12, "ox": 1.8}),
  // Abandonei parte dos materiais que havia conseguido e concentrei
  Q(123, "floresta", "noite", "geral", "esq", "corre", 0, 9, {"dia": 12, "ox": -1.8, "ate": "todos"}),
  // todos os meus esforços em voltar para a fortaleza.
  Q(123, "floresta", "lua", "geral", "dir", "corre", 0, 9, {"dia": 12, "ox": 1.8, "w": "todos"}),
  // Quando finalmente cheguei, estava exausto.
  Q(124, "portaoInt", "noite", "medio", "esq", "cansado", 0, 16.2, {"dia": 12, "ox": -0.95, "cy": 1.0}),
  // Mas pelo menos estava vivo.
  Q(125, "portaoInt", "lua", "medio", "out", "pensa", 0, 16.2, {"dia": 12, "ox": -0.95}),
  // E isso já era mais do que eu poderia garantir alguns minutos antes.
  Q(126, "portaoInt", "noite", "rosto", "out", "pensa", 0, 16.2, {"dia": 12, "ox": 0.5}),
  // Dia treze.
  Q(127, "acampamento2", "cinza", "drone", "in", "dia", 0, 8, {"dia": 13, "ox": -3.0, "tr": "escuro"}),
  // Alguém está vivo?
  Q(128, "acampamento2", "tempestade", "medio", "dir", "titulo", 0, 8, {"dia": 13, "ox": 0.95, "txt": "ALGUÉM ESTÁ VIVO"}),
  // Enquanto procurava recursos nas proximidades,
  Q(129, "acampamento2", "nevoa", "medio", "dir", "explora", 0, 8, {"dia": 13, "ox": 0.95, "ate": "encontrei"}),
  // encontrei sinais de que outra pessoa poderia estar sobrevivendo naquela região.
  Q(129, "acampamento2", "misto", "geral", "esq", "explora", 0, 8, {"dia": 13, "ox": -1.8, "w": "encontrei"}),
  // Havia uma fogueira recente e alguns objetos deixados para trás.
  Q(130, "acampamento2", "lama", "medio", "esq", "rastro", 0, 8, {"dia": 13, "ox": -0.95, "cy": 1.0}),
  // Não sabia se era uma armadilha ou se realmente existiam outros sobreviventes.
  Q(131, "acampamento2", "kl6", "close", "dir", "pensa", 0, 8, {"dia": 13, "ox": 0.6}),
  // Mas, se houvesse alguém vivo, talvez pudéssemos ajudar uns aos outros.
  Q(132, "acampamento2", "kl7", "rosto", "in", "olha", 0, 8, {"dia": 13, "ox": -0.5}),
  // Decidi investigar.
  Q(133, "floresta", "tumulos", "medio", "esq", "explora", 0, 9, {"dia": 13, "ox": -0.95}),
  // E o que encontrei poderia mudar completamente meus planos.
  Q(134, "floresta", "kl3", "geral", "in", "olha", 0, 9, {"dia": 13, "ox": -1.8}),
  // Dia catorze.
  Q(135, "floresta", "nublado", "alto", "desce", "dia", 0, 9, {"dia": 14, "ox": 2.4, "tr": "escuro"}),
  // Um sobrevivente.
  Q(136, "floresta", "cinza", "geral", "dir", "titulo", 0, 9, {"dia": 14, "ox": 1.8, "txt": "UM SOBREVIVENTE"}),
  // Depois de procurar durante algum tempo, encontrei outro sobrevivente.
  Q(137, "floresta", "tempestade", "medio", "in", "encontro", 0, 9, {"dia": 14, "ox": 0.95, "k": "encontrei"}),
  // Ele também estava tentando escapar dos zumbis e parecia conhecer melhor aquela região.
  Q(138, "floresta", "nevoa", "geral", "esq", "anda", 0, 9, {"dia": 14, "ox": -1.8}),
  // Pela primeira vez, não estava completamente sozinho.
  Q(139, "floresta", "misto", "medio", "dir", "pensa", 0, 9, {"dia": 14, "ox": 0.95}),
  // Mas não poderia confiar em qualquer pessoa tão facilmente.
  Q(140, "floresta", "lama", "medio", "esq", "olha", 0, 9, {"dia": 14, "ox": -0.95}),
  // Afinal, naquele mundo, os vivos também poderiam ser perigosos.
  Q(141, "floresta", "kl6", "rosto", "out", "pensa", 0, 9, {"dia": 14, "ox": 0.5}),
  // Mesmo assim, decidi ajudá-lo e oferecer abrigo na fortaleza.
  Q(142, "patio", "kl7", "medio", "out", "grupo", 0, 9, {"dia": 14, "ox": -0.95}),
  // Agora tínhamos mais uma pessoa para ajudar na reconstrução.
  Q(143, "patio", "tumulos", "medio", "in", "constroi", 0, 9, {"dia": 14, "ox": 0.95, "cy": 1.0}),
  // E também mais uma boca para alimentar.
  Q(144, "salaoF", "kl3", "close", "in", "come", 0, 8, {"dia": 14, "ox": -0.6, "cy": 1.0}),
  // Dia quinze.
  Q(145, "patio", "nublado", "geral", "dir", "dia", 0, 9, {"dia": 15, "ox": 1.8, "tr": "escuro"}),
  // A horda encontrou minha fortaleza.
  Q(146, "patio", "cinza", "alto", "dir", "titulo", 0, 9, {"dia": 15, "ox": 2.4, "txt": "A HORDA ENCONTROU MINHA FORTALEZA"}),
  // Eu sabia que esse momento chegaria.
  Q(147, "patio", "tempestade", "close", "esq", "pensa", 0, 9, {"dia": 15, "ox": -0.6}),
  // Mas não esperava que fosse tão cedo.
  Q(148, "patio", "nevoa", "medio", "dir", "pensa", 0, 9, {"dia": 15, "ox": 0.95}),
  // Enquanto organizava os materiais, ouvi um barulho vindo dos arredores.
  Q(149, "patio", "misto", "close", "dir", "susto", 0, 9, {"dia": 15, "ox": 0.6, "k": "ouvi"}),
  // Quando subi na muralha, vi uma multidão de zumbis se aproximando.
  Q(150, "adarve", "lama", "alto", "esq", "hordaLonge", 0, 9.4, {"dia": 15, "ox": -2.4, "cy": 0.2}),
  // Eram muitos.
  Q(151, "adarve", "kl6", "geral", "esq", "hordaLonge", 0, 9.4, {"dia": 15, "ox": -1.8, "cy": 0.2}),
  // Muito mais do que havíamos enfrentado anteriormente.
  Q(152, "adarve", "kl7", "geral", "in", "vista", 0, 9.4, {"dia": 15, "ox": -1.8}),
  // Comecei a preparar as defesas imediatamente.
  Q(153, "patio", "tumulos", "geral", "dir", "carrega", 0, 9, {"dia": 15, "ox": 1.8}),
  // Reforcei as entradas,
  Q(154, "portaoInt", "kl3", "geral", "out", "barricada", 0, 16.2, {"dia": 15, "ox": -1.8, "ate": "organizei"}),
  // organizei os equipamentos e tentei encontrar uma posição onde pudesse enfrentar as criaturas.
  Q(154, "portaoInt", "nublado", "medio", "esq", "barricada", 0, 16.2, {"dia": 15, "ox": -0.95, "w": "organizei", "cy": 1.0}),
  // Mas aquela não seria uma noite comum.
  Q(155, "adarve", "belfast", "close", "in", "vigia", 0, 9.4, {"dia": 15, "ox": -0.6}),
  // A horda havia encontrado nossa fortaleza.
  Q(156, "adarve", "lua", "alto", "desce", "hordaLonge", 0, 9.4, {"dia": 15, "ox": 2.4, "cy": 0.2}),
  // Dia dezesseis.
  Q(157, "adarve", "noite", "drone", "voa", "dia", 0, 9.4, {"dia": 16, "ox": -3.0, "tr": "escuro"}),
  // O primeiro grande ataque.
  Q(158, "adarve", "lua", "medio", "esq", "titulo", 0, 9.4, {"dia": 16, "ox": -0.95, "txt": "O PRIMEIRO GRANDE ATAQUE"}),
  // Os zumbis começaram a atacar as defesas.
  Q(159, "adarve", "noite", "geral", "dir", "defesa", 0, 9.4, {"dia": 16, "ox": 1.8, "cy": 0.2}),
  // Alguns tentavam atravessar as entradas, enquanto outros se acumulavam perto dos muros.
  Q(160, "portaoInt", "lua", "medio", "in", "cerco", 0, 16.2, {"dia": 16, "ox": 0.95}),
  // Eu precisava impedir que chegassem ao interior da fortaleza.
  Q(161, "portaoInt", "noite", "geral", "esq", "cerco", 0, 16.2, {"dia": 16, "ox": -1.8}),
  // A batalha foi caótica.
  Q(162, "patio", "lua", "medio", "dir", "luta", 0, 9, {"dia": 16, "ox": 0.95}),
  // Tive que abandonar algumas posições e procurar maneiras de conter o avanço.
  Q(163, "patio", "noite", "geral", "in", "luta", 0, 9, {"dia": 16, "ox": -1.8}),
  // Por sorte, conseguimos resistir.
  Q(164, "patio", "lua", "geral", "voa", "silencio", 0, 9, {"dia": 16, "ox": 1.8}),
  // Mas, quando tudo terminou, percebi que nossas defesas estavam muito danificadas.
  Q(165, "portaoInt", "cinza", "rosto", "in", "olha", 0, 16.2, {"dia": 16, "ox": -0.5}),
  // E não tínhamos recursos suficientes para reconstruir tudo imediatamente.
  Q(166, "portaoInt", "tempestade", "rosto", "out", "pensa", 0, 16.2, {"dia": 16, "ox": 0.5}),
  // Dia dezessete.
  Q(167, "despensa", "nevoa", "geral", "out", "dia", 0, 4.4, {"dia": 17, "ox": -0.6, "tr": "escuro"}),
  // Precisamos de mais comida.
  Q(168, "despensa", "misto", "geral", "dir", "titulo", 0, 4.4, {"dia": 17, "ox": 0.6, "txt": "PRECISAMOS DE MAIS COMIDA"}),
  // Depois do ataque, nossos suprimentos começaram a preocupar.
  Q(169, "despensa", "lama", "close", "esq", "pensa", 0, 4.4, {"dia": 17, "ox": -0.6}),
  // Com mais pessoas na fortaleza, a comida estava acabando muito mais rápido.
  Q(170, "salaoF", "kl6", "medio", "esq", "come", 0, 8, {"dia": 17, "ox": -0.95, "cy": 1.0}),
  // Não poderíamos continuar dependendo dos poucos recursos que tínhamos armazenado.
  Q(171, "despensa", "kl7", "medio", "out", "bau", 0, 4.4, {"dia": 17, "ox": -0.6}),
  // Decidi organizar uma expedição para encontrar alimentos.
  Q(172, "salaoF", "tumulos", "geral", "esq", "grupo", 0, 8, {"dia": 17, "ox": -1.8}),
  // Mas sair da fortaleza depois do ataque era extremamente arriscado.
  Q(173, "portaoInt", "kl3", "geral", "in", "olha", 0, 16.2, {"dia": 17, "ox": -1.8}),
  // Os zumbis ainda estavam espalhados pela região.
  Q(174, "estradaZ", "nublado", "medio", "dir", "espreita", 0, 9, {"dia": 17, "ox": 0.95}),
  // Mesmo assim, não tínhamos escolha.
  Q(175, "estradaZ", "cinza", "medio", "dir", "anda", 0, 9, {"dia": 17, "ox": 0.95}),
  // Se não encontrássemos comida, morreríamos de fome antes mesmo de sermos atacados novamente.
  Q(176, "estradaZ", "tempestade", "medio", "esq", "pensa", 0, 9, {"dia": 17, "ox": -0.95}),
  // Dia dezoito.
  Q(177, "campos", "nevoa", "geral", "voa", "dia", 0, 8, {"dia": 18, "ox": -1.8, "tr": "escuro"}),
  // O preço da sobrevivência.
  Q(178, "campos", "misto", "alto", "dir", "titulo", 0, 8, {"dia": 18, "ox": 2.4, "txt": "O PREÇO DA SOBREVIVÊNCIA"}),
  // Durante a busca por alimentos, encontrei uma região que ainda parecia ter alguns suprimentos.
  Q(179, "campos", "lama", "geral", "esq", "explora", 0, 8, {"dia": 18, "ox": -1.8}),
  // Mas estava infestada.
  Q(180, "campos", "kl6", "geral", "dir", "horda", 0, 8, {"dia": 18, "ox": 1.8}),
  // Precisava escolher cuidadosamente onde entrar e como sair.
  Q(181, "campos", "kl7", "geral", "esq", "espreita", 0, 8, {"dia": 18, "ox": -1.8}),
  // Consegui encontrar alguns recursos, mas a expedição custou caro.
  Q(182, "campos", "tumulos", "geral", "in", "recolhe", 0, 8, {"dia": 18, "ox": 1.8}),
  // Perdemos parte dos materiais e fomos obrigados a abandonar alguns equipamentos para conseguir escapar.
  Q(183, "campos", "kl3", "geral", "dir", "corre", 0, 8, {"dia": 18, "ox": 1.8}),
  // Quando voltei, percebi que sobreviver naquele mundo significava fazer escolhas difíceis.
  Q(184, "salaoF", "por", "rosto", "in", "pensa", 0, 8, {"dia": 18, "ox": 0.5}),
  // Nem sempre seria possível salvar tudo.
  Q(185, "salaoF", "entardecer", "close", "dir", "pensa", 0, 8, {"dia": 18, "ox": 0.6}),
  // Dia dezenove.
  Q(186, "ruinasZ", "nublado", "drone", "in", "dia", 0, 9, {"dia": 19, "ox": 3.0, "tr": "escuro"}),
  // Uma ameaça diferente.
  Q(187, "ruinasZ", "cinza", "medio", "esq", "titulo", 0, 9, {"dia": 19, "ox": -0.95, "txt": "UMA AMEAÇA DIFERENTE"}),
  // Até aquele momento, os zumbis comuns já eram um problema enorme.
  Q(188, "ruinasZ", "tempestade", "medio", "in", "luta", 0, 9, {"dia": 19, "ox": 0.95}),
  // Mas comecei a perceber que algumas criaturas pareciam diferentes.
  Q(189, "ruinasZ", "nevoa", "geral", "out", "mutante", 0, 9, {"dia": 19, "ox": -1.8, "k": "diferentes"}),
  // Algumas eram mais resistentes e outras se movimentavam de maneira muito mais agressiva.
  Q(190, "ruinasZ", "misto", "medio", "dir", "mutante", 0, 9, {"dia": 19, "ox": 0.95, "k": "resistentes"}),
  // Não sabia exatamente o que estava acontecendo.
  Q(191, "ruinasZ", "lama", "medio", "esq", "pensa", 0, 9, {"dia": 19, "ox": -0.95}),
  // Mas uma coisa era certa: não poderíamos enfrentar
  Q(192, "ruinasZ", "kl6", "geral", "dir", "luta", 0, 9, {"dia": 19, "ox": 1.8, "ate": "essas"}),
  // essas criaturas da mesma maneira que enfrentávamos as outras.
  Q(192, "ruinasZ", "kl7", "medio", "out", "luta", 0, 9, {"dia": 19, "ox": -0.95, "w": "essas"}),
  // Precisávamos melhorar nossas armas e nossas defesas.
  Q(193, "arsenal", "tumulos", "medio", "in", "forja", 0, 6, {"dia": 19, "ox": 0.95}),
  // Porque o pior ainda poderia estar por vir.
  Q(194, "arsenal", "kl3", "rosto", "out", "pensa", 0, 6, {"dia": 19, "ox": -0.5}),
  // Dia vinte.
  Q(195, "patio", "nublado", "alto", "esq", "dia", 0, 9, {"dia": 20, "ox": -2.4, "tr": "escuro"}),
  // Vinte dias no apocalipse.
  Q(196, "patio", "cinza", "geral", "esq", "titulo", 0, 9, {"dia": 20, "ox": -1.8, "txt": "VINTE DIAS NO APOCALIPSE"}),
  // Vinte dias.
  Q(197, "adarve", "tempestade", "alto", "desce", "vista", 0, 9.4, {"dia": 20, "ox": 2.4}),
  // Quando tudo começou, eu mal conseguia sobreviver durante uma noite.
  Q(198, "adarve", "nevoa", "close", "in", "pensa", 0, 9.4, {"dia": 20, "ox": -0.6}),
  // Agora tinha uma fortaleza, equipamentos melhores e outros sobreviventes ao meu lado.
  Q(199, "patio", "misto", "medio", "dir", "grupo", 0, 9, {"dia": 20, "ox": 0.95}),
  // Mas ainda estávamos longe de estar seguros.
  Q(200, "patio", "lama", "medio", "esq", "pensa", 0, 9, {"dia": 20, "ox": -0.95}),
  // Decidi que precisava transformar aquele lugar em uma verdadeira fortificação.
  Q(201, "patio", "kl6", "medio", "out", "olha", 0, 9, {"dia": 20, "ox": 0.95}),
  // Comecei a melhorar as defesas,
  Q(202, "patio", "kl7", "geral", "in", "constroi", 0, 9, {"dia": 20, "ox": -1.8, "ate": "organizar"}),
  // organizar os recursos e preparar uma área para resistir a ataques maiores.
  Q(202, "patio", "tumulos", "medio", "in", "constroi", 0, 9, {"dia": 20, "ox": 0.95, "w": "organizar", "cy": 1.0}),
  // Só que havia um problema.
  Q(203, "adarve", "kl3", "rosto", "in", "olha", 0, 9.4, {"dia": 20, "ox": -0.5}),
  // As criaturas estavam ficando cada vez mais numerosas.
  Q(204, "adarve", "nublado", "geral", "voa", "hordaLonge", 0, 9.4, {"dia": 20, "ox": 1.8, "cy": 0.2}),
  // E nossa fortaleza talvez não fosse suficiente.
  Q(205, "adarve", "cinza", "rosto", "out", "pensa", 0, 9.4, {"dia": 20, "ox": -0.5}),
  // Dia vinte e um.
  Q(206, "salaoF", "tempestade", "geral", "out", "dia", 0, 8, {"dia": 21, "ox": 1.8, "tr": "escuro"}),
  // A expedição proibida.
  Q(207, "salaoF", "nevoa", "geral", "dir", "titulo", 0, 8, {"dia": 21, "ox": 1.8, "txt": "A EXPEDIÇÃO PROIBIDA"}),
  // Descobri que havia uma região onde poderíamos encontrar equipamentos muito melhores.
  Q(208, "salaoF", "misto", "geral", "esq", "grupo", 0, 8, {"dia": 21, "ox": -1.8}),
  // O problema era que aquele lugar ficava próximo de uma cidade completamente infestada.
  Q(209, "cidadePano", "lama", "alto", "dir", "vista", 0, 10, {"dia": 21, "ox": 2.4, "d": 16, "cy": 4}),
  // Era uma missão extremamente perigosa.
  Q(210, "salaoF", "kl6", "close", "esq", "pensa", 0, 8, {"dia": 21, "ox": -0.6}),
  // Mas, se conseguíssemos os materiais, teríamos uma chance muito maior de resistir ao próximo ataque.
  Q(211, "salaoF", "kl7", "medio", "dir", "grupo", 0, 8, {"dia": 21, "ox": 0.95}),
  // Decidi partir.
  Q(212, "portaoInt", "tumulos", "alto", "esq", "anda", 0, 16.2, {"dia": 21, "ox": -2.4}),
  // Não sabia se conseguiria voltar.
  Q(213, "estradaZ", "rosendal", "geral", "dir", "anda", 0, 9, {"dia": 21, "ox": 1.8}),
  // Mas ficar parado também significava esperar pela morte.
  Q(214, "estradaZ", "crepusculo", "medio", "esq", "pensa", 0, 9, {"dia": 21, "ox": -0.95}),
  // Dia vinte e dois.
  Q(215, "cidadePano", "kl3", "drone", "voa", "dia", 0, 10, {"dia": 22, "ox": -3.0, "tr": "escuro", "d": 16, "cy": 4}),
  // A cidade dos mortos.
  Q(216, "cidadePano", "nublado", "medio", "esq", "titulo", 0, 10, {"dia": 22, "ox": -0.95, "txt": "A CIDADE DOS MORTOS"}),
  // Cheguei à cidade.
  Q(217, "cidadePano", "cinza", "geral", "voa", "vista", 0, 10, {"dia": 22, "ox": -1.8}),
  // E aquilo era muito pior do que imaginava.
  Q(218, "cidadeM", "tempestade", "geral", "out", "olha", 0, 8, {"dia": 22, "ox": 1.8}),
  // As ruas estavam completamente tomadas por zumbis.
  Q(219, "cidadeM", "nevoa", "geral", "dir", "cidade", 0, 8, {"dia": 22, "ox": 1.8}),
  // Havia criaturas dentro das casas, nos corredores e até nos telhados.
  Q(220, "cidadeM", "misto", "alto", "desce", "cidade", 0, 8, {"dia": 22, "ox": 2.4}),
  // Precisava avançar com cuidado e evitar chamar atenção.
  Q(221, "cidadeM", "lama", "medio", "dir", "espreita", 0, 8, {"dia": 22, "ox": 0.95}),
  // Consegui encontrar alguns equipamentos e materiais importantes.
  Q(222, "cidadeM", "kl6", "close", "dir", "recolhe", 0, 8, {"dia": 22, "ox": 0.6}),
  // Mas, quando estava prestes a sair, cometi um erro.
  Q(223, "cidadeM", "kl7", "rosto", "in", "pensa", 0, 8, {"dia": 22, "ox": -0.5}),
  // Um zumbi percebeu minha presença.
  Q(224, "cidadeM", "tumulos", "medio", "dir", "alerta", 0, 8, {"dia": 22, "ox": 0.95, "k": "percebeu"}),
  // E, em poucos segundos, a cidade inteira parecia saber onde eu estava.
  Q(225, "cidadeM", "kl3", "medio", "esq", "horda", 0, 8, {"dia": 22, "ox": -0.95, "k": "cidade"}),
  // Dia vinte e três.
  Q(226, "cidadeM", "nublado", "alto", "dir", "dia", 0, 8, {"dia": 23, "ox": 2.4, "tr": "escuro"}),
  // A fuga.
  Q(227, "cidadeM", "cinza", "geral", "esq", "titulo", 0, 8, {"dia": 23, "ox": -1.8, "txt": "A FUGA"}),
  // A cidade havia se transformado em uma armadilha.
  Q(228, "cidadeM", "tempestade", "alto", "esq", "horda", 0, 8, {"dia": 23, "ox": -2.4, "k": "cidade"}),
  // Os zumbis começaram a me perseguir e não havia como enfrentar todos eles.
  Q(229, "cidadeM", "nevoa", "geral", "esq", "foge", 0, 8, {"dia": 23, "ox": -1.8}),
  // Corri pelas ruas, tentei encontrar uma passagem e precisei abandonar parte do que havia conseguido.
  Q(230, "cidadeM", "misto", "geral", "dir", "corre", 0, 8, {"dia": 23, "ox": 1.8}),
  // Por alguns instantes, achei que não conseguiria escapar.
  Q(231, "cidadeM", "lama", "alto", "desce", "cercado", 0, 8, {"dia": 23, "ox": -2.4}),
  // Mas encontrei uma saída e finalmente consegui deixar a cidade.
  Q(232, "estradaZ", "kl6", "geral", "esq", "corre", 0, 9, {"dia": 23, "ox": -1.8}),
  // Voltei para a fortaleza com equipamentos importantes.
  Q(233, "fortExt", "dusk1", "medio", "dir", "anda", 0, 12, {"dia": 23, "ox": 0.95}),
  // E com uma certeza: nunca mais queria entrar naquele lugar.
  Q(234, "fortExt", "belfast", "close", "in", "pensa", 0, 12, {"dia": 23, "ox": 0.6}),
  // Dia vinte e quatro.
  Q(235, "arsenal", "kl7", "geral", "dir", "dia", 0, 6, {"dia": 24, "ox": 1.8, "tr": "escuro"}),
  // A última preparação.
  Q(236, "arsenal", "tumulos", "geral", "esq", "titulo", 0, 6, {"dia": 24, "ox": -1.8, "txt": "A ÚLTIMA PREPARAÇÃO"}),
  // Faltavam poucos dias para completar nosso objetivo.
  Q(237, "arsenal", "kl3", "medio", "in", "pensa", 0, 6, {"dia": 24, "ox": -0.95}),
  // Mas a situação estava ficando cada vez mais perigosa.
  Q(238, "adarve", "nublado", "medio", "dir", "olha", 0, 9.4, {"dia": 24, "ox": 0.95}),
  // Os zumbis continuavam se aproximando e nossas defesas ainda precisavam de melhorias.
  Q(239, "adarve", "cinza", "alto", "dir", "hordaLonge", 0, 9.4, {"dia": 24, "ox": 2.4, "cy": 0.2}),
  // Decidi usar todo o tempo disponível para preparar a fortaleza.
  Q(240, "patio", "tempestade", "rosto", "out", "pensa", 0, 9, {"dia": 24, "ox": 0.5}),
  // Reforcei os pontos mais vulneráveis,
  Q(241, "patio", "nevoa", "geral", "in", "constroi", 0, 9, {"dia": 24, "ox": -1.8, "ate": "organizei"}),
  // organizei os equipamentos e deixei os recursos essenciais próximos das áreas de defesa.
  Q(241, "patio", "misto", "medio", "esq", "constroi", 0, 9, {"dia": 24, "ox": -0.95, "w": "organizei", "cy": 1.0}),
  // Não queria ser surpreendido novamente.
  Q(242, "arsenal", "lama", "close", "esq", "forja", 0, 6, {"dia": 24, "ox": -0.6}),
  // Dessa vez, se uma horda aparecesse, estaríamos preparados.
  Q(243, "adarve", "kl6", "geral", "voa", "vigia", 0, 9.4, {"dia": 24, "ox": 1.8}),
  // Pelo menos era o que eu esperava.
  Q(244, "adarve", "kl7", "close", "dir", "pensa", 0, 9.4, {"dia": 24, "ox": 0.6}),
  // Dia vinte e cinco.
  Q(245, "adarve", "sangue", "drone", "in", "dia", 0, 9.4, {"dia": 25, "ox": 3.0, "tr": "escuro"}),
  // A fortaleza está sob ataque.
  Q(246, "adarve", "sangue2", "medio", "esq", "titulo", 0, 9.4, {"dia": 25, "ox": -0.95, "txt": "A FORTALEZA ESTÁ SOB ATAQUE"}),
  // O pior aconteceu.
  Q(247, "adarve", "crepusculo", "geral", "out", "hordaLonge", 0, 9.4, {"dia": 25, "ox": 1.8, "cy": 0.2}),
  // Uma enorme horda apareceu diante dos nossos muros.
  Q(248, "adarve", "dusk1", "alto", "esq", "hordaLonge", 0, 9.4, {"dia": 25, "ox": -2.4, "cy": 0.2}),
  // Não eram apenas alguns zumbis vagando pela região.
  Q(249, "adarve", "sangue", "alto", "desce", "vista", 0, 9.4, {"dia": 25, "ox": 2.4}),
  // Era uma verdadeira invasão.
  Q(250, "adarve", "sangue2", "medio", "in", "defesa", 0, 9.4, {"dia": 25, "ox": -0.95, "cy": 0.2}),
  // As criaturas começaram a avançar contra a fortaleza e rapidamente
  Q(251, "adarve", "crepusculo", "geral", "dir", "defesa", 0, 9.4, {"dia": 25, "ox": 1.8, "ate": "percebemos", "cy": 0.2}),
  // percebemos que aquele ataque seria diferente dos anteriores.
  Q(251, "adarve", "dusk1", "medio", "dir", "defesa", 0, 9.4, {"dia": 25, "ox": 0.95, "w": "percebemos", "cy": 0.2}),
  // As defesas começaram a ceder.
  Q(252, "portaoInt", "sangue", "geral", "esq", "cede", 0, 16.2, {"dia": 25, "ox": -1.8, "k": "ceder"}),
  // Tive que abandonar algumas posições e lutar para impedir que os zumbis chegassem ao interior.
  Q(253, "patio", "sangue2", "geral", "in", "luta", 0, 9, {"dia": 25, "ox": -1.8}),
  // Naquele momento, percebi que poderíamos perder tudo o que havíamos construído.
  Q(254, "patio", "crepusculo", "medio", "esq", "pensa", 0, 9, {"dia": 25, "ox": -0.95}),
  // Dia vinte e seis.
  Q(255, "patio", "tumulos", "alto", "dir", "dia", 0, 9, {"dia": 26, "ox": 2.4, "tr": "escuro"}),
  // Perdemos o controle.
  Q(256, "patio", "kl3", "geral", "dir", "titulo", 0, 9, {"dia": 26, "ox": 1.8, "txt": "PERDEMOS O CONTROLE"}),
  // Depois do ataque, a fortaleza estava completamente destruída em algumas áreas.
  Q(257, "patio", "nublado", "alto", "esq", "silencio", 0, 9, {"dia": 26, "ox": -2.4}),
  // Parte das defesas havia sido comprometida e nossos recursos estavam diminuindo rapidamente.
  Q(258, "patio", "cinza", "rosto", "in", "olha", 0, 9, {"dia": 26, "ox": 0.5}),
  // Precisávamos reconstruir tudo, mas não tínhamos tempo suficiente.
  Q(259, "patio", "tempestade", "geral", "out", "constroi", 0, 9, {"dia": 26, "ox": -1.8}),
  // Então tomei uma decisão arriscada.
  Q(260, "salaoF", "nevoa", "rosto", "out", "pensa", 0, 8, {"dia": 26, "ox": 0.5}),
  // Em vez de tentar recuperar todas as estruturas,
  Q(261, "salaoF", "misto", "geral", "dir", "grupo", 0, 8, {"dia": 26, "ox": 1.8, "ate": "decidi"}),
  // decidi concentrar nossos esforços nas áreas mais importantes.
  Q(261, "salaoF", "lama", "medio", "out", "grupo", 0, 8, {"dia": 26, "ox": 0.95, "w": "decidi"}),
  // Era melhor ter uma pequena fortaleza funcional do que um castelo enorme que não conseguiríamos defender.
  Q(262, "salaoF", "kl6", "close", "in", "pensa", 0, 8, {"dia": 26, "ox": -0.6}),
  // Dia vinte e sete.
  Q(263, "estradaZ", "kl7", "geral", "esq", "dia", 0, 9, {"dia": 27, "ox": -1.8, "tr": "escuro"}),
  // A última expedição.
  Q(264, "estradaZ", "tumulos", "alto", "esq", "titulo", 0, 9, {"dia": 27, "ox": -2.4, "txt": "A ÚLTIMA EXPEDIÇÃO"}),
  // Precisávamos de materiais para terminar os reparos.
  Q(265, "estradaZ", "kl3", "medio", "in", "pensa", 0, 9, {"dia": 27, "ox": 0.95}),
  // Então organizei uma última expedição.
  Q(266, "portaoInt", "nublado", "alto", "dir", "anda", 0, 16.2, {"dia": 27, "ox": 2.4}),
  // Não havia espaço para erros.
  Q(267, "portaoInt", "cinza", "rosto", "in", "pensa", 0, 16.2, {"dia": 27, "ox": 0.5}),
  // Saímos em busca dos recursos necessários e encontramos mais resistência do que esperávamos.
  Q(268, "aldeia", "tempestade", "medio", "dir", "luta", 0, 9, {"dia": 27, "ox": 0.95}),
  // Mas dessa vez eu não estava disposto a voltar de mãos vazias.
  Q(269, "aldeia", "nevoa", "geral", "in", "luta", 0, 9, {"dia": 27, "ox": 1.8}),
  // Depois de muito esforço, conseguimos encontrar o que precisávamos.
  Q(270, "aldeia", "misto", "medio", "esq", "recolhe", 0, 9, {"dia": 27, "ox": -0.95}),
  // Agora só faltava voltar e preparar a fortaleza para o confronto final.
  Q(271, "estradaZ", "por", "medio", "dir", "carrega", 0, 9, {"dia": 27, "ox": 0.95}),
  // Dia vinte e oito.
  Q(272, "adarve", "lama", "drone", "voa", "dia", 0, 9.4, {"dia": 28, "ox": -3.0, "tr": "escuro"}),
  // Algo está se aproximando.
  Q(273, "adarve", "kl6", "medio", "esq", "titulo", 0, 9.4, {"dia": 28, "ox": -0.95, "txt": "ALGO ESTÁ SE APROXIMANDO"}),
  // Enquanto trabalhava nas últimas melhorias, percebi uma movimentação estranha ao longe.
  Q(274, "adarve", "kl7", "medio", "dir", "vigia", 0, 9.4, {"dia": 28, "ox": 0.95}),
  // Havia muito mais zumbis do que nos ataques anteriores.
  Q(275, "adarve", "tumulos", "geral", "voa", "hordaLonge", 0, 9.4, {"dia": 28, "ox": 1.8, "cy": 0.2}),
  // Eles estavam se reunindo.
  Q(276, "colina", "kl3", "alto", "esq", "vista", 0, 9.5, {"dia": 28, "ox": -2.4, "d": 16, "cy": 4}),
  // E pareciam estar vindo diretamente na nossa direção.
  Q(277, "colina", "nublado", "alto", "desce", "hordaLonge", 0, 9.5, {"dia": 28, "ox": 2.4, "d": 16, "cy": 4}),
  // Comecei a preparar tudo imediatamente.
  Q(278, "patio", "cinza", "geral", "dir", "carrega", 0, 9, {"dia": 28, "ox": 1.8}),
  // Organizei os equipamentos, verifiquei as entradas e deixei nossas melhores armas prontas.
  Q(279, "arsenal", "tempestade", "geral", "dir", "bau", 0, 6, {"dia": 28, "ox": 1.8}),
  // Não sabíamos quando o ataque aconteceria.
  Q(280, "adarve", "entardecer", "close", "esq", "vigia", 0, 9.4, {"dia": 28, "ox": -0.6}),
  // Mas sabíamos que estava chegando.
  Q(281, "adarve", "rosendal", "close", "dir", "pensa", 0, 9.4, {"dia": 28, "ox": 0.6}),
  // Dia vinte e nove.
  Q(282, "adarve", "noite", "alto", "dir", "dia", 0, 9.4, {"dia": 29, "ox": 2.4, "tr": "escuro"}),
  // A última noite.
  Q(283, "adarve", "lua", "geral", "esq", "titulo", 0, 9.4, {"dia": 29, "ox": -1.8, "txt": "A ÚLTIMA NOITE"}),
  // Chegamos ao vigésimo nono dia.
  Q(284, "adarve", "noite", "medio", "esq", "pensa", 0, 9.4, {"dia": 29, "ox": -0.95}),
  // Só faltava mais um.
  Q(285, "adarve", "lua", "rosto", "out", "pensa", 0, 9.4, {"dia": 29, "ox": 0.5}),
  // Depois de tudo que havia acontecido, eu finalmente estava perto de completar meu objetivo.
  Q(286, "patio", "noite", "close", "in", "pensa", 0, 9, {"dia": 29, "ox": -0.6}),
  // Mas não poderia comemorar ainda.
  Q(287, "patio", "lua", "geral", "in", "olha", 0, 9, {"dia": 29, "ox": 1.8}),
  // A horda estava cada vez mais próxima.
  Q(288, "adarve", "noite", "geral", "voa", "hordaLonge", 0, 9.4, {"dia": 29, "ox": -1.8, "cy": 0.2}),
  // Passei a noite verificando as defesas e tentando descansar o máximo possível.
  Q(289, "adarve", "lua", "geral", "out", "vigia", 0, 9.4, {"dia": 29, "ox": 1.8}),
  // Olhei para a fortaleza e lembrei de como tudo havia começado.
  Q(290, "patio", "noite", "medio", "out", "olha", 0, 9, {"dia": 29, "ox": -0.95}),
  // No primeiro dia, eu não tinha absolutamente nada.
  Q(291, "patio", "lua", "medio", "in", "pensa", 0, 9, {"dia": 29, "ox": 0.95}),
  // Agora tinha um lugar para defender.
  Q(292, "patio", "noite", "rosto", "in", "pensa", 0, 9, {"dia": 29, "ox": -0.5}),
  // E amanhã descobriria se tudo aquilo havia valido a pena.
  Q(293, "salaoF", "lua", "medio", "dir", "descansa", 0, 8, {"dia": 29, "ox": 0.95, "cy": 1.0}),
  // Dia trinta.
  Q(294, "adarve", "dusk1", "geral", "dir", "dia", 0, 9.4, {"dia": 30, "ox": 1.8, "tr": "escuro"}),
  // A batalha final.
  Q(295, "adarve", "sangue", "alto", "esq", "titulo", 0, 9.4, {"dia": 30, "ox": -2.4, "txt": "A BATALHA FINAL"}),
  // Finalmente chegamos ao último dia.
  Q(296, "adarve", "sangue2", "close", "esq", "pensa", 0, 9.4, {"dia": 30, "ox": -0.6}),
  // Trinta dias atrás, aquele reino era um lugar completamente diferente.
  Q(297, "colina", "crepusculo", "geral", "esq", "vista", 0, 9.5, {"dia": 30, "ox": -1.8}),
  // Agora estava destruído, tomado pelos mortos e praticamente sem esperança.
  Q(298, "colina", "dusk1", "drone", "in", "vista", 0, 9.5, {"dia": 30, "ox": -3.0, "d": 16, "cy": 4}),
  // Mas eu ainda estava vivo.
  Q(299, "adarve", "sangue", "medio", "esq", "pensa", 0, 9.4, {"dia": 30, "ox": -0.95}),
  // E não pretendia deixar tudo terminar ali.
  Q(300, "adarve", "sangue2", "rosto", "out", "pensa", 0, 9.4, {"dia": 30, "ox": -0.5}),
  // Quando os primeiros zumbis apareceram, percebi que aquela seria a maior batalha de toda a jornada.
  Q(301, "adarve", "crepusculo", "alto", "desce", "hordaLonge", 0, 9.4, {"dia": 30, "ox": 2.4, "cy": 0.2}),
  // A horda avançou contra a fortaleza.
  Q(302, "adarve", "dusk1", "geral", "in", "defesa", 0, 9.4, {"dia": 30, "ox": -1.8, "cy": 0.2}),
  // Comecei a enfrentar as criaturas, tentando impedir que atravessassem nossas defesas.
  Q(303, "portaoInt", "sangue", "medio", "out", "cerco", 0, 16.2, {"dia": 30, "ox": 0.95}),
  // Mas eram muitos.
  Q(304, "adarve", "sangue2", "geral", "voa", "hordaLonge", 0, 9.4, {"dia": 30, "ox": -1.8, "cy": 0.2}),
  // Cada vez que eliminava alguns, outros apareciam.
  Q(305, "patio", "crepusculo", "medio", "in", "luta", 0, 9, {"dia": 30, "ox": 0.95}),
  // As defesas começaram a ceder e a situação ficou completamente fora de controle.
  Q(306, "portaoInt", "dusk1", "geral", "out", "cede", 0, 16.2, {"dia": 30, "ox": -1.8, "k": "ceder"}),
  // Então chegou o momento de tomar a decisão mais importante de todos os trinta dias.
  Q(307, "patio", "sangue", "close", "dir", "pensa", 0, 9, {"dia": 30, "ox": 0.6}),
  // Eu poderia tentar fugir e abandonar tudo o que havia construído...
  Q(308, "patio", "sangue2", "medio", "dir", "pensa", 0, 9, {"dia": 30, "ox": 0.95}),
  // Ou poderia enfrentar aquela horda e lutar até o fim.
  Q(309, "patio", "crepusculo", "rosto", "in", "olha", 0, 9, {"dia": 30, "ox": 0.5}),
  // Depois de tudo que passei, não havia como simplesmente desistir.
  Q(310, "patio", "dusk1", "rosto", "out", "pensa", 0, 9, {"dia": 30, "ox": -0.5}),
  // Levantei minha espada e fui para cima das criaturas.
  Q(311, "patio", "sangue", "geral", "dir", "carga", 0, 9, {"dia": 30, "ox": 1.8, "k": "espada"}),
  // A batalha foi brutal.
  Q(312, "patio", "sangue2", "geral", "esq", "luta", 0, 9, {"dia": 30, "ox": -1.8}),
  // Mas, depois de muito esforço, finalmente conseguimos resistir.
  Q(313, "patio", "crepusculo", "medio", "esq", "luta", 0, 9, {"dia": 30, "ox": -0.95}),
  // E quando o silêncio voltou, percebi que havia sobrevivido.
  Q(314, "patio", "alvorada", "geral", "in", "silencio", 0, 9, {"dia": 30, "ox": -1.8}),
  // Trinta dias em um reino dominado pelos mortos.
  Q(315, "colina", "alvorada", "alto", "dir", "vista", 0, 9.5, {"dia": 30, "ox": 2.4, "d": 16, "cy": 4}),
  // Trinta dias de medo, perdas, descobertas e batalhas.
  Q(316, "adarve", "crepusculo", "close", "in", "pensa", 0, 9.4, {"dia": 30, "ox": -0.6}),
  // Eu comecei essa jornada sem nada.
  Q(317, "patio", "dusk1", "geral", "voa", "olha", 0, 9, {"dia": 30, "ox": 1.8}),
  // E terminei com uma fortaleza que representava tudo pelo que lutei.
  Q(318, "fortExt", "belfast", "geral", "out", "vitoria", 0, 12, {"dia": 30, "ox": -1.8, "k": "fortaleza"}),
  // Mas uma coisa ainda me preocupava...
  Q(319, "adarve", "noite", "medio", "out", "vigia", 0, 9.4, {"dia": 30, "ox": 0.95}),
  // Se aquele reino inteiro havia sido infectado, será que realmente estávamos seguros?
  Q(320, "adarve", "lua", "rosto", "in", "rostoZ", 0, 9.4, {"dia": 30, "ox": -0.5, "k": "realmente"}),
];
SH.push(...GERADOS);
