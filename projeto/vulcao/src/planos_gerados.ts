// gerado por gerar_planos.py — um plano por frase (dois nas longas), do dia 1 ao dia 30
const GERADOS: Plano[] = [
  // E o meu primeiro problema era simples: eu estava preso dentro de um vulcão,
  Q(6, "fundo", "brasa", "geral", "dir", "anda", 0.2, 8.4, {"dia": 1, "ox": 1.8, "ate": "sem"}),
  // sem abrigo, sem comida e cercado por lava.
  Q(6, "fundo", "brasa2", "medio", "dir", "anda", 0.2, 8.4, {"dia": 1, "ox": 0.95, "w": "sem"}),
  // A primeira coisa que fiz foi procurar madeira e pedra.
  Q(7, "bosque", "poente", "medio", "dir", "corta", 0, 9.0, {"dia": 1, "ox": 0.95}),
  // Eu precisava fabricar ferramentas antes que a temperatura e os perigos daquele lugar acabassem comigo.
  Q(8, "bosque", "belfast", "medio", "esq", "fabrica", 0, 9.0, {"dia": 1, "ox": -0.95}),
  // Encontrei algumas árvores crescendo em uma pequena área de terra entre as rochas.
  Q(9, "bosque", "crepusculo", "geral", "esq", "corta", 0, 9.0, {"dia": 1, "ox": -1.8}),
  // Parecia pouco, mas era o suficiente para começar.
  Q(10, "bosque", "cinza", "rosto", "in", "pensa", 0, 9.0, {"dia": 1, "ox": -0.5}),
  // Consegui fazer minhas primeiras ferramentas e encontrei uma pequena abertura na parede do vulcão.
  Q(11, "abrigo", "fumaca", "geral", "in", "olha", 1.2, 11.4, {"dia": 1, "ox": 1.8}),
  // Decidi transformar aquele buraco no meu primeiro abrigo.
  Q(12, "abrigo", "rocha", "close", "in", "pensa", 1.2, 11.4, {"dia": 1, "ox": -0.6}),
  // Não era bonito.
  Q(13, "dentro1", "tumulos", "medio", "out", "pensa", 0, 9.2, {"dia": 1, "ox": 0.95}),
  // Não era confortável.
  Q(14, "dentro1", "estrada", "rosto", "out", "pensa", 0, 9.2, {"dia": 1, "ox": -0.5}),
  // Mas, pelo menos, tinha paredes entre mim e a lava.
  Q(15, "dentro1", "kl2", "medio", "in", "olha", 0, 9.2, {"dia": 1, "ox": 0.95}),
  // E eu ainda nem sabia o que estava vivendo ali dentro.
  Q(16, "dentro1", "kl6", "close", "esq", "pensa", 0, 9.2, {"dia": 1, "ox": -0.6}),
  // Dia dois.
  Q(17, "base1", "madrugada", "alto", "dir", "dia", 0.5, 10, {"dia": 2, "ox": 2.4, "tr": "escuro"}),
  // Acordei com um barulho estranho.
  Q(18, "dentro1", "nublado", "medio", "dir", "acorda", 0, 9.2, {"dia": 2, "ox": 0.95}),
  // Parecia que alguma coisa estava se quebrando do outro lado da parede.
  Q(19, "dentro1", "brasa", "medio", "esq", "pensa", 0, 9.2, {"dia": 2, "ox": -0.95}),
  // Quando saí do abrigo, percebi que uma pequena parte do terreno havia desabado durante a noite.
  Q(20, "base1", "noite", "geral", "voa", "desaba", 0.5, 10, {"dia": 2, "ox": -1.8, "k": "desabado"}),
  // A lava estava muito mais próxima do que antes.
  Q(21, "base1", "brasa2", "geral", "out", "lava", 0.5, 10, {"dia": 2, "ox": 1.8, "k": "lava"}),
  // Eu precisava de recursos para construir uma proteção melhor.
  Q(22, "base1", "poente", "rosto", "in", "pensa", 0.5, 10, {"dia": 2, "ox": -0.5}),
  // Passei o dia minerando pedra e procurando ferro.
  Q(23, "caverna", "belfast", "medio", "out", "minera", 0, 8, {"dia": 2, "ox": 0.95}),
  // Depois de muito procurar, finalmente encontrei algumas unidades do minério.
  Q(24, "caverna", "crepusculo", "geral", "dir", "minera", 0, 8, {"dia": 2, "ox": 1.8}),
  // Era uma pequena vitória,
  Q(25, "caverna", "cinza", "medio", "in", "vitoria", 0, 8, {"dia": 2, "ox": 0.95, "ate": "mas", "k": "vitoria"}),
  // mas naquele lugar qualquer recurso poderia fazer a diferença entre continuar vivo ou virar churrasco.
  Q(25, "caverna", "fumaca", "close", "dir", "vitoria", 0, 8, {"dia": 2, "ox": 0.6, "w": "mas", "k": "vivo"}),
  // Antes de anoitecer, construí uma barreira de pedra na entrada do abrigo.
  Q(26, "base1", "noite", "geral", "esq", "constroi", 0.5, 10, {"dia": 2, "ox": -1.8}),
  // Pela primeira vez, comecei a sentir que talvez fosse possível sobreviver ali.
  Q(27, "base1", "rocha", "alto", "esq", "anda", 0.5, 10, {"dia": 2, "ox": -2.4}),
  // Dia três.
  Q(28, "borda", "tumulos", "alto", "desce", "dia", 0.4, 9, {"dia": 3, "ox": 2.4, "tr": "escuro"}),
  // Eu precisava de comida.
  Q(29, "dentro1", "estrada", "close", "in", "pensa", 0, 9.2, {"dia": 3, "ox": -0.6}),
  // Até aquele momento, estava vivendo com o pouco que havia encontrado, e isso não duraria muito.
  Q(30, "dentro1", "kl2", "medio", "dir", "come", 0, 9.2, {"dia": 3, "ox": 0.95}),
  // Decidi explorar uma região mais baixa do vulcão, onde havia pequenas áreas de terra e alguns animais.
  Q(31, "borda", "kl6", "geral", "esq", "explora", 0.4, 9, {"dia": 3, "ox": -1.8}),
  // O problema era que o caminho até lá passava por uma ponte natural de pedra, suspensa sobre um rio de lava.
  Q(32, "ponte", "madrugada", "alto", "dir", "atravessa", 5.0, 16.3, {"dia": 3, "ox": 0, "d": 22, "cy": 3}),
  // Atravessei com muito cuidado.
  Q(33, "ponte", "nublado", "alto", "esq", "atravessa", 5.0, 16.3, {"dia": 3, "ox": 0, "d": 22, "cy": 3}),
  // Encontrei alguns animais e consegui comida suficiente para não morrer de fome nos próximos dias.
  Q(34, "bosque", "brasa", "geral", "dir", "animais", 0, 9.0, {"dia": 3, "ox": 1.8}),
  // Mas, quando estava voltando, ouvi um estrondo.
  Q(35, "bosque", "brasa2", "geral", "out", "tremor", 0, 9.0, {"dia": 3, "ox": -1.8, "k": "estrondo"}),
  // Olhei para trás e vi uma parte da ponte desmoronar.
  Q(36, "ponte", "poente", "alto", "desce", "ponteCai", 5.0, 16.3, {"dia": 3, "ox": -5.0, "k": "desmoronar", "d": 22, "cy": 3}),
  // Eu tinha acabado de perder o caminho mais fácil para chegar até aquela região.
  Q(37, "borda", "belfast", "geral", "dir", "anda", 0.4, 9, {"dia": 3, "ox": 1.8}),
  // E agora precisava encontrar outra rota.
  Q(38, "borda", "crepusculo", "medio", "esq", "pensa", 0.4, 9, {"dia": 3, "ox": -0.95}),
  // Dia quatro.
  Q(39, "ponte", "cinza", "alto", "dir", "dia", 5.0, 16.3, {"dia": 4, "ox": -5.0, "tr": "escuro", "d": 22, "cy": 3}),
  // Passei boa parte do dia tentando construir uma nova passagem.
  Q(40, "ponte", "fumaca", "alto", "esq", "constroi", 5.0, 16.3, {"dia": 4, "ox": -5.0, "d": 22, "cy": 3}),
  // Usei blocos de pedra para criar uma pequena ponte, colocando cada bloco com cuidado.
  Q(41, "ponte", "rocha", "alto", "desce", "coloca", 5.0, 16.3, {"dia": 4, "ox": -5.0, "d": 22, "cy": 3}),
  // Um erro e eu cairia diretamente na lava.
  Q(42, "ponte", "tumulos", "alto", "dir", "coloca", 5.0, 16.3, {"dia": 4, "ox": -5.0, "d": 22, "cy": 3}),
  // Quando terminei, percebi que a ponte estava longe de ser perfeita, mas pelo menos funcionava.
  Q(43, "ponte", "estrada", "alto", "esq", "atravessa", 5.0, 16.3, {"dia": 4, "ox": 0, "d": 22, "cy": 3}),
  // Aproveitei para reforçar a entrada do meu abrigo e construir um pequeno espaço para guardar meus recursos.
  Q(44, "base2", "kl2", "geral", "esq", "constroi", 0.5, 10, {"dia": 4, "ox": -1.8}),
  // Eu estava começando a organizar minha sobrevivência.
  Q(45, "dentro2", "kl6", "medio", "out", "bau", 0, 9.2, {"dia": 4, "ox": -0.95}),
  // Mas ainda faltava uma coisa muito importante: descobrir o que existia nas profundezas daquele vulcão.
  Q(46, "borda", "madrugada", "rosto", "out", "olha", 0.4, 9, {"dia": 4, "ox": 0.5}),
  // Dia cinco.
  Q(47, "base2", "nublado", "alto", "desce", "dia", 0.5, 10, {"dia": 5, "ox": -2.4, "tr": "escuro"}),
  // Hoje decidi explorar uma caverna que havia encontrado perto da minha base.
  Q(48, "caverna", "brasa", "medio", "esq", "explora", 0, 8, {"dia": 5, "ox": -0.95}),
  // A entrada era estreita, escura e parecia não ter fim.
  Q(49, "caverna", "brasa2", "rosto", "in", "pensa", 0, 8, {"dia": 5, "ox": -0.5}),
  // Levei tochas, ferramentas e comida.
  Q(50, "caverna", "poente", "geral", "dir", "carrega", 0, 8, {"dia": 5, "ox": 1.8}),
  // No começo, encontrei apenas pedra e carvão.
  Q(51, "caverna", "belfast", "close", "esq", "minera", 0, 8, {"dia": 5, "ox": -0.6}),
  // Mas, quanto mais descia, mais quente o ambiente ficava.
  Q(52, "caverna", "crepusculo", "medio", "dir", "anda", 0, 8, {"dia": 5, "ox": 0.95}),
  // Até que encontrei uma enorme câmara subterrânea.
  Q(53, "camara", "cinza", "geral", "voa", "olha", 0, 8.5, {"dia": 5, "ox": -1.8}),
  // No meio dela havia uma quantidade absurda de lava, além de pequenas plataformas de pedra espalhadas pelo local
  Q(54, "camara", "fumaca", "geral", "esq", "anda", 0, 8.5, {"dia": 5, "ox": -1.8}),
  // E foi ali que encontrei uma coisa que poderia mudar completamente minha sobrevivência: ferro.
  Q(55, "camara", "rocha", "medio", "esq", "minera", 0, 8.5, {"dia": 5, "ox": -0.95}),
  // Consegui minerar bastante minério antes de decidir voltar.
  Q(56, "caverna", "tumulos", "geral", "dir", "minera", 0, 8, {"dia": 5, "ox": 1.8}),
  // Agora eu poderia fabricar equipamentos melhores e parar de depender apenas de ferramentas básicas.
  Q(57, "dentro2", "estrada", "close", "dir", "fabrica", 0, 9.2, {"dia": 5, "ox": 0.6}),
  // Mas aquela caverna tinha alguma coisa estranha.
  Q(58, "caverna", "kl2", "geral", "esq", "explora", 0, 8, {"dia": 5, "ox": -1.8}),
  // O chão tremia de vez em quando, como se o vulcão estivesse respirando.
  Q(59, "caverna", "kl6", "medio", "out", "tremor", 0, 8, {"dia": 5, "ox": -0.95, "k": "tremia"}),
  // Dia seis.
  Q(60, "dentro2", "madrugada", "geral", "in", "dia", 0, 9.2, {"dia": 6, "ox": 1.8, "tr": "escuro"}),
  // Com o ferro que consegui encontrar, fabriquei uma armadura e ferramentas melhores.
  Q(61, "dentro2", "nublado", "medio", "in", "fabrica", 0, 9.2, {"dia": 6, "ox": -0.95}),
  // Isso me deixou muito mais confiante para explorar.
  Q(62, "base2", "brasa", "medio", "dir", "explora", 0.5, 10, {"dia": 6, "ox": 0.95}),
  // Decidi voltar à caverna e procurar uma passagem que havia visto no fundo da câmara.
  Q(63, "camara", "brasa2", "geral", "dir", "explora", 0, 8.5, {"dia": 6, "ox": 1.8}),
  // Depois de quebrar alguns blocos, encontrei um corredor estreito que levava a uma área completamente diferente.
  Q(64, "caverna", "poente", "close", "in", "minera", 0, 8, {"dia": 6, "ox": 0.6}),
  // Havia minerais espalhados pelas paredes e uma grande quantidade de pedra.
  Q(65, "minas", "belfast", "medio", "esq", "minera", 0, 8, {"dia": 6, "ox": -0.95}),
  // Mas o verdadeiro problema apareceu quando ouvi um barulho atrás de mim.
  Q(66, "caverna", "crepusculo", "medio", "out", "susto", 0, 8, {"dia": 6, "ox": 0.95, "k": "barulho"}),
  // Um grupo de monstros havia surgido na escuridão.
  Q(67, "caverna", "cinza", "geral", "out", "monstros", 0, 8, {"dia": 6, "ox": -1.8, "k": "monstros"}),
  // Tentei lutar, mas o espaço era apertado e eu estava cercado.
  Q(68, "caverna", "fumaca", "medio", "in", "luta", 0, 8, {"dia": 6, "ox": 0.95}),
  // Consegui escapar por pouco, levando alguns recursos comigo.
  Q(69, "caverna", "rocha", "geral", "dir", "foge", 0, 8, {"dia": 6, "ox": 1.8}),
  // Aquela exploração me ensinou uma coisa: dentro daquele vulcão, nem sempre o perigo estava na lava.
  Q(70, "borda", "tumulos", "close", "esq", "pensa", 0.4, 9, {"dia": 6, "ox": -0.6}),
  // Dia sete.
  Q(71, "base2", "estrada", "geral", "esq", "dia", 0.5, 10, {"dia": 7, "ox": -1.8, "tr": "escuro"}),
  // Eu precisava transformar meu pequeno abrigo em uma base de verdade.
  Q(72, "dentro2", "kl2", "medio", "dir", "pensa", 0, 9.2, {"dia": 7, "ox": 0.95}),
  // Passei o dia expandindo o espaço,
  Q(73, "dentro2", "kl6", "medio", "esq", "constroi", 0, 9.2, {"dia": 7, "ox": -0.95, "ate": "construindo", "cy": 1.0}),
  // construindo paredes mais resistentes e criando uma área para guardar comida, minérios e ferramentas.
  Q(73, "dentro2", "madrugada", "geral", "in", "constroi", 0, 9.2, {"dia": 7, "ox": 1.8, "w": "construindo"}),
  // Também construí uma fornalha e organizei meus recursos.
  Q(74, "dentro2", "nublado", "close", "dir", "fabrica", 0, 9.2, {"dia": 7, "ox": 0.6}),
  // Pela primeira vez, minha base parecia um lugar onde eu poderia realmente viver.
  Q(75, "dentro3", "brasa", "rosto", "out", "pensa", 0, 9.2, {"dia": 7, "ox": 0.5}),
  // Mas, durante a construção, aconteceu algo assustador.
  Q(76, "dentro3", "brasa2", "medio", "out", "constroi", 0, 9.2, {"dia": 7, "ox": -0.95, "cy": 1.0}),
  // Um tremor fez vários blocos caírem do teto.
  Q(77, "dentro3", "poente", "geral", "voa", "desaba", 0, 9.2, {"dia": 7, "ox": 1.8, "k": "blocos"}),
  // Uma pequena rachadura apareceu perto da entrada.
  Q(78, "dentro3", "belfast", "geral", "out", "racha", 0, 9.2, {"dia": 7, "ox": -1.8, "k": "rachadura"}),
  // Não parecia grave, mas era a primeira vez que eu percebia que o próprio vulcão poderia destruir meu abrigo.
  Q(79, "dentro3", "crepusculo", "close", "in", "pensa", 0, 9.2, {"dia": 7, "ox": 0.6}),
  // Dia oito.
  Q(80, "base3", "cinza", "alto", "dir", "dia", 0.5, 10, {"dia": 8, "ox": 2.4, "tr": "escuro"}),
  // Decidi que precisava encontrar uma saída alternativa.
  Q(81, "dentro3", "fumaca", "medio", "in", "pensa", 0, 9.2, {"dia": 8, "ox": 0.95}),
  // Se a entrada principal fosse bloqueada por um deslizamento, eu poderia ficar preso ali dentro.
  Q(82, "dentro3", "rocha", "geral", "dir", "anda", 0, 9.2, {"dia": 8, "ox": 1.8}),
  // Comecei a escavar um túnel atrás da minha base.
  Q(83, "tunel", "tumulos", "geral", "esq", "minera", 0, 7.5, {"dia": 8, "ox": -0.3}),
  // O trabalho foi demorado,
  Q(84, "tunel", "estrada", "close", "esq", "minera", 0, 7.5, {"dia": 8, "ox": -0.3, "ate": "porque"}),
  // porque encontrei várias camadas de pedra e precisei tomar cuidado para não abrir caminho diretamente para a la
  Q(84, "tunel", "kl2", "medio", "dir", "minera", 0, 7.5, {"dia": 8, "ox": 0.3, "w": "porque"}),
  // Depois de algumas horas, consegui criar uma passagem que levava até uma pequena área externa.
  Q(85, "subida", "kl6", "medio", "esq", "explora", 0, 8.6, {"dia": 8, "ox": -0.95}),
  // Era perfeita como rota de emergência.
  Q(86, "subida", "madrugada", "medio", "esq", "anda", 0, 8.6, {"dia": 8, "ox": -0.95}),
  // Também aproveitei para esconder alguns recursos naquele caminho.
  Q(87, "tunel", "nublado", "geral", "in", "bau", 0, 7.5, {"dia": 8, "ox": -0.3}),
  // Agora eu tinha uma segunda saída.
  Q(88, "subida", "brasa", "alto", "esq", "anda", 0, 8.6, {"dia": 8, "ox": -2.4}),
  // E, pela primeira vez, comecei a pensar que talvez pudesse me preparar para qualquer coisa.
  Q(89, "subida", "brasa2", "rosto", "in", "pensa", 0, 8.6, {"dia": 8, "ox": -0.5}),
  // Dia nove.
  Q(90, "plantacao", "poente", "alto", "desce", "dia", 0, 8.4, {"dia": 9, "ox": 2.4, "tr": "escuro"}),
  // Hoje eu precisava conseguir mais comida.
  Q(91, "bosque", "belfast", "close", "dir", "pensa", 0, 9.0, {"dia": 9, "ox": 0.6}),
  // A região onde havia encontrado os animais estava ficando cada vez mais difícil de acessar.
  Q(92, "bosque", "crepusculo", "geral", "dir", "animais", 0, 9.0, {"dia": 9, "ox": 1.8}),
  // Então decidi montar uma pequena plantação perto da minha base.
  Q(93, "plantacao", "cinza", "medio", "in", "planta", 0, 8.4, {"dia": 9, "ox": -0.95, "cy": 1.0}),
  // Preparei a terra, plantei sementes e organizei um sistema simples para produzir alimentos.
  Q(94, "plantacao", "fumaca", "geral", "out", "planta", 0, 8.4, {"dia": 9, "ox": 1.8}),
  // Não era muita coisa, mas significava que eu não precisaria sair para procurar comida o tempo todo.
  Q(95, "plantacao", "rocha", "medio", "dir", "rega", 0, 8.4, {"dia": 9, "ox": 0.95}),
  // Enquanto trabalhava, percebi que a temperatura estava aumentando.
  Q(96, "plantacao", "tumulos", "medio", "esq", "olha", 0, 8.4, {"dia": 9, "ox": -0.95}),
  // Alguns blocos próximos à plantação pareciam estar muito mais quentes.
  Q(97, "plantacao", "estrada", "rosto", "out", "olha", 0, 8.4, {"dia": 9, "ox": -0.5}),
  // Eu não sabia se era impressão minha.
  Q(98, "plantacao", "kl2", "medio", "out", "pensa", 0, 8.4, {"dia": 9, "ox": 0.95}),
  // Mas alguma coisa estava mudando.
  Q(99, "plantacao", "kl6", "geral", "dir", "anda", 0, 8.4, {"dia": 9, "ox": 1.8}),
  // Dia dez.
  Q(100, "cratera", "madrugada", "drone", "voa", "dia", 0, 20, {"dia": 10, "ox": 3.0, "tr": "escuro", "d": 16, "cy": 5}),
  // Dez dias.
  Q(101, "cratera", "nublado", "drone", "in", "vista", 0, 20, {"dia": 10, "ox": -3.0, "d": 16, "cy": 5}),
  // Eu havia começado praticamente sem nada e agora tinha uma base,
  Q(102, "dentro3", "brasa", "medio", "in", "bau", 0, 9.2, {"dia": 10, "ox": 0.95, "ate": "armadura"}),
  // armadura, ferramentas de ferro, comida e até uma rota de emergência.
  Q(102, "dentro3", "brasa2", "geral", "esq", "bau", 0, 9.2, {"dia": 10, "ox": -1.8, "w": "armadura"}),
  // Mas ainda estava longe de estar seguro.
  Q(103, "base3", "poente", "medio", "dir", "anda", 0.5, 10, {"dia": 10, "ox": 0.95}),
  // Decidi fazer uma expedição maior para encontrar diamantes.
  Q(104, "dentro3", "belfast", "rosto", "in", "pensa", 0, 9.2, {"dia": 10, "ox": -0.5}),
  // Levei comida, tochas, equipamentos e vários blocos de construção.
  Q(105, "dentro3", "crepusculo", "medio", "esq", "carrega", 0, 9.2, {"dia": 10, "ox": -0.95}),
  // Desci por uma passagem que ainda não havia explorado.
  Q(106, "caverna", "cinza", "geral", "esq", "explora", 0, 8, {"dia": 10, "ox": -1.8}),
  // Depois de muito minerar, finalmente encontrei diamantes.
  Q(107, "minas", "fumaca", "medio", "out", "diamante", 0, 8, {"dia": 10, "ox": 0.95, "k": "diamantes"}),
  // Consegui pegar alguns antes de ouvir um barulho gigantesco.
  Q(108, "minas", "rocha", "geral", "voa", "tremor", 0, 8, {"dia": 10, "ox": -1.8, "k": "barulho"}),
  // O chão tremeu tão forte que várias pedras começaram a cair.
  Q(109, "minas", "tumulos", "medio", "in", "tremor", 0, 8, {"dia": 10, "ox": 0.95, "k": "tremeu"}),
  // Uma parte do caminho que eu havia usado para entrar ficou completamente bloqueada.
  Q(110, "minas", "estrada", "geral", "out", "olha", 0, 8, {"dia": 10, "ox": -1.8}),
  // Fiquei preso na caverna.
  Q(111, "minas", "kl2", "medio", "dir", "cansado", 0, 8, {"dia": 10, "ox": 0.95}),
  // E agora precisava encontrar outro caminho para voltar à superfície.
  Q(112, "minas", "kl6", "close", "in", "pensa", 0, 8, {"dia": 10, "ox": -0.6}),
  // Dia onze.
  Q(113, "minas", "madrugada", "geral", "dir", "dia", 0, 8, {"dia": 11, "ox": 1.8, "tr": "escuro"}),
  // Passei o dia tentando sair daquela caverna.
  Q(114, "caverna", "nublado", "medio", "esq", "explora", 0, 8, {"dia": 11, "ox": -0.95}),
  // Comecei a escavar uma passagem lateral, mas encontrei uma parede de rocha muito resistente.
  Q(115, "caverna", "brasa", "geral", "esq", "minera", 0, 8, {"dia": 11, "ox": -1.8}),
  // Continuei quebrando blocos até encontrar uma pequena abertura.
  Q(116, "caverna", "brasa2", "close", "esq", "minera", 0, 8, {"dia": 11, "ox": -0.6}),
  // Quando finalmente consegui sair, percebi que havia voltado para uma região que eu nunca tinha visto.
  Q(117, "camara", "poente", "medio", "out", "olha", 0, 8.5, {"dia": 11, "ox": 0.95}),
  // Era uma enorme área subterrânea, com várias colunas de pedra e rios de lava.
  Q(118, "camara", "belfast", "geral", "dir", "anda", 0, 8.5, {"dia": 11, "ox": 1.8}),
  // E, no meio daquele lugar, encontrei uma estrutura natural que parecia uma ponte.
  Q(119, "ponte", "crepusculo", "alto", "dir", "atravessa", 5.0, 16.3, {"dia": 11, "ox": 0, "d": 22, "cy": 3}),
  // Atravessei e encontrei mais diamantes.
  Q(120, "ponte", "cinza", "alto", "esq", "atravessa", 5.0, 16.3, {"dia": 11, "ox": 0, "d": 22, "cy": 3}),
  // A exploração havia sido perigosa, mas pelo menos não tinha sido em vão.
  Q(121, "camara", "fumaca", "medio", "in", "vitoria", 0, 8.5, {"dia": 11, "ox": 0.95, "k": "vao"}),
  // Agora eu tinha recursos suficientes para começar a fabricar equipamentos muito melhores.
  Q(122, "camara", "rocha", "medio", "dir", "pensa", 0, 8.5, {"dia": 11, "ox": 0.95}),
  // Dia doze.
  Q(123, "base3", "tumulos", "alto", "desce", "dia", 0.5, 10, {"dia": 12, "ox": 2.4, "tr": "escuro"}),
  // Voltei para a base e usei os diamantes para melhorar meu equipamento.
  Q(124, "dentro3", "estrada", "medio", "esq", "fabrica", 0, 9.2, {"dia": 12, "ox": -0.95}),
  // Também comecei a construir uma sala protegida para guardar os itens mais importantes.
  Q(125, "dentro3", "kl2", "geral", "voa", "constroi", 0, 9.2, {"dia": 12, "ox": 1.8}),
  // Não queria perder tudo caso alguma coisa acontecesse.
  Q(126, "dentro3", "kl6", "rosto", "out", "pensa", 0, 9.2, {"dia": 12, "ox": -0.5}),
  // Reforcei as paredes com pedra e criei uma entrada mais estreita, que seria mais fácil de defender.
  Q(127, "dentro3", "madrugada", "medio", "out", "constroi", 0, 9.2, {"dia": 12, "ox": 0.95, "cy": 1.0}),
  // Mas, quando terminei, percebi que a pequena plantação estava começando a morrer.
  Q(128, "plantaseca", "nublado", "rosto", "in", "olha", 0, 8.4, {"dia": 12, "ox": -0.5}),
  // Algumas partes da terra estavam secas e a temperatura parecia estar afetando o crescimento das plantas.
  Q(129, "plantaseca", "brasa", "close", "dir", "pensa", 0, 8.4, {"dia": 12, "ox": 0.6}),
  // Minha fonte de comida estava ameaçada.
  Q(130, "plantaseca", "brasa2", "geral", "esq", "anda", 0, 8.4, {"dia": 12, "ox": -1.8}),
  // Eu precisava encontrar uma maneira de produzir alimentos em outro lugar.
  Q(131, "plantaseca", "poente", "medio", "in", "pensa", 0, 8.4, {"dia": 12, "ox": 0.95}),
  // Dia treze.
  Q(132, "plantasub", "belfast", "geral", "dir", "dia", 0, 8.4, {"dia": 13, "ox": 1.8, "tr": "escuro"}),
  // Decidi construir uma plantação subterrânea.
  Q(133, "plantasub", "crepusculo", "geral", "esq", "constroi", 0, 8.4, {"dia": 13, "ox": -1.8}),
  // Escolhi uma área próxima à base, mas longe das regiões mais quentes.
  Q(134, "plantasub", "cinza", "medio", "dir", "anda", 0, 8.4, {"dia": 13, "ox": 0.95}),
  // Iluminei o espaço, preparei a terra e comecei a plantar novamente.
  Q(135, "plantasub", "fumaca", "medio", "esq", "planta", 0, 8.4, {"dia": 13, "ox": -0.95, "cy": 1.0}),
  // Também construí um pequeno reservatório de água.
  Q(136, "plantasub", "rocha", "medio", "out", "constroi", 0, 8.4, {"dia": 13, "ox": -0.95, "cy": 1.0}),
  // Depois de algumas tentativas, consegui deixar tudo funcionando.
  Q(137, "plantasub", "tumulos", "medio", "in", "rega", 0, 8.4, {"dia": 13, "ox": 0.95}),
  // Era uma solução simples, mas muito importante.
  Q(138, "plantasub", "estrada", "geral", "in", "planta", 0, 8.4, {"dia": 13, "ox": -1.8}),
  // Agora eu tinha uma fonte de comida protegida dentro da própria base.
  Q(139, "plantasub", "kl2", "close", "in", "come", 0, 8.4, {"dia": 13, "ox": 0.6}),
  // Só que, enquanto trabalhava, ouvi um estrondo vindo do lado de fora.
  Q(140, "base3", "kl6", "geral", "voa", "tremor", 0.5, 10, {"dia": 13, "ox": -1.8, "k": "estrondo"}),
  // Quando fui olhar, encontrei uma nova rachadura atravessando o terreno.
  Q(141, "base3", "madrugada", "medio", "dir", "racha", 0.5, 10, {"dia": 13, "ox": 0.95, "k": "rachadura"}),
  // E havia lava aparecendo entre as pedras.
  Q(142, "base3", "nublado", "geral", "out", "lava", 0.5, 10, {"dia": 13, "ox": -1.8, "k": "lava"}),
  // Dia catorze.
  Q(143, "fundo", "brasa", "alto", "dir", "dia", 0.2, 8.4, {"dia": 14, "ox": 2.4, "tr": "escuro"}),
  // A lava estava começando a alcançar regiões que antes eram seguras.
  Q(144, "lagoa", "brasa2", "geral", "dir", "lava", -0.8, 6.6, {"dia": 14, "ox": 1.8, "k": "lava"}),
  // Precisava descobrir de onde ela estava vindo.
  Q(145, "lagoa", "poente", "rosto", "out", "pensa", -0.8, 6.6, {"dia": 14, "ox": 0.5}),
  // Segui a rachadura pelo terreno até encontrar uma abertura no chão.
  Q(146, "lagoa", "belfast", "geral", "esq", "racha", -0.8, 6.6, {"dia": 14, "ox": -1.8, "k": "rachadura"}),
  // Era uma passagem que levava a uma área muito mais profunda do vulcão.
  Q(147, "borda", "crepusculo", "geral", "dir", "explora", 0.4, 9, {"dia": 14, "ox": 1.8}),
  // De lá, consegui enxergar um enorme lago de lava.
  Q(148, "borda", "cinza", "geral", "voa", "olha", 0.4, 9, {"dia": 14, "ox": -1.8}),
  // A quantidade era assustadora.
  Q(149, "borda", "fumaca", "medio", "esq", "olha", 0.4, 9, {"dia": 14, "ox": -0.95}),
  // E o pior: parecia que o nível estava subindo.
  Q(150, "borda", "rocha", "geral", "out", "lava", 0.4, 9, {"dia": 14, "ox": -1.8, "k": "subindo"}),
  // Voltei para a base e comecei a construir uma barreira ao redor da região mais vulnerável.
  Q(151, "base3", "tumulos", "geral", "dir", "constroi", 0.5, 10, {"dia": 14, "ox": 1.8}),
  // Mas eu sabia que não conseguiria impedir o avanço da lava para sempre.
  Q(152, "base3", "estrada", "close", "esq", "pensa", 0.5, 10, {"dia": 14, "ox": -0.6}),
  // Dia quinze.
  Q(153, "cratera", "kl2", "drone", "voa", "dia", 0, 20, {"dia": 15, "ox": 3.0, "tr": "escuro", "d": 16, "cy": 5}),
  // Metade do desafio havia passado.
  Q(154, "base3", "kl6", "alto", "esq", "anda", 0.5, 10, {"dia": 15, "ox": -2.4}),
  // Eu tinha uma base razoavelmente protegida, comida, equipamentos e recursos.
  Q(155, "base3", "madrugada", "medio", "out", "pensa", 0.5, 10, {"dia": 15, "ox": 0.95}),
  // Mas o vulcão estava ficando cada vez mais instável.
  Q(156, "base3", "nublado", "rosto", "in", "olha", 0.5, 10, {"dia": 15, "ox": -0.5}),
  // Decidi que precisava construir um abrigo de emergência em uma região mais alta.
  Q(157, "subida", "brasa", "medio", "in", "constroi", 0, 8.6, {"dia": 15, "ox": 0.95, "cy": 1.0}),
  // Comecei a procurar um local seguro e encontrei uma plataforma de pedra distante da área principal de lava.
  Q(158, "subida", "brasa2", "medio", "dir", "explora", 0, 8.6, {"dia": 15, "ox": 0.95}),
  // Passei o dia construindo uma pequena estrutura reforçada.
  Q(159, "alto", "poente", "geral", "esq", "constroi", 0, 10.4, {"dia": 15, "ox": -1.8}),
  // Coloquei baús, uma fornalha, camas e alguns recursos básicos.
  Q(160, "alto", "belfast", "medio", "esq", "bau", 0, 10.4, {"dia": 15, "ox": -0.95}),
  // Não seria minha casa principal.
  Q(161, "alto", "crepusculo", "rosto", "out", "pensa", 0, 10.4, {"dia": 15, "ox": 0.5}),
  // Seria meu último refúgio caso tudo desse errado.
  Q(162, "alto", "cinza", "geral", "esq", "anda", 0, 10.4, {"dia": 15, "ox": -1.8}),
  // E eu tinha a sensação de que precisaria dele.
  Q(163, "alto", "fumaca", "close", "dir", "pensa", 0, 10.4, {"dia": 15, "ox": 0.6}),
  // Dia dezesseis.
  Q(164, "caverna", "rocha", "geral", "voa", "dia", 0, 8, {"dia": 16, "ox": -1.8, "tr": "escuro"}),
  // Hoje voltei à caverna dos diamantes para procurar mais recursos.
  Q(165, "minas", "tumulos", "geral", "dir", "explora", 0, 8, {"dia": 16, "ox": 1.8}),
  // Eu queria fabricar equipamentos melhores antes que fosse tarde demais.
  Q(166, "minas", "estrada", "medio", "out", "minera", 0, 8, {"dia": 16, "ox": -0.95}),
  // A exploração começou bem, mas logo encontrei uma passagem que estava completamente diferente.
  Q(167, "minas", "kl2", "medio", "esq", "explora", 0, 8, {"dia": 16, "ox": -0.95}),
  // Vários blocos haviam desabado.
  Q(168, "minas", "kl6", "geral", "dir", "desaba", 0, 8, {"dia": 16, "ox": 1.8, "k": "blocos"}),
  // O caminho estava bloqueado e o chão tinha novas rachaduras.
  Q(169, "minas", "madrugada", "medio", "dir", "racha", 0, 8, {"dia": 16, "ox": 0.95, "k": "rachaduras"}),
  // Tentei contornar o desabamento e encontrei uma pequena sala natural cheia de minério.
  Q(170, "minas", "nublado", "geral", "esq", "desaba", 0, 8, {"dia": 16, "ox": -1.8, "k": "desabamento"}),
  // Consegui pegar alguns recursos, mas ouvi um som muito alto vindo de baixo.
  Q(171, "camara", "brasa", "medio", "esq", "tremor", 0, 8.5, {"dia": 16, "ox": -0.95, "k": "som"}),
  // Uma explosão de lava lançou partículas pelo corredor.
  Q(172, "camara", "brasa2", "geral", "in", "explosao", 0, 8.5, {"dia": 16, "ox": -1.8, "k": "explosao"}),
  // Saí correndo.
  Q(173, "caverna", "poente", "geral", "dir", "corre", 0, 8, {"dia": 16, "ox": 1.8}),
  // Não queria descobrir o que aconteceria se aquela passagem inteira desabasse.
  Q(174, "caverna", "belfast", "geral", "out", "desaba", 0, 8, {"dia": 16, "ox": -1.8, "k": "desabasse"}),
  // Dia dezessete.
  Q(175, "base4", "crepusculo", "alto", "desce", "dia", 0.5, 9.6, {"dia": 17, "ox": 2.4, "tr": "escuro"}),
  // Quando voltei para a base, encontrei uma surpresa terrível.
  Q(176, "base4", "cinza", "geral", "dir", "olha", 0.5, 9.6, {"dia": 17, "ox": 1.8}),
  // Parte da minha parede havia sido destruída.
  Q(177, "dentro4", "fumaca", "medio", "out", "olha", 0, 9.0, {"dia": 17, "ox": 0.95}),
  // Alguns blocos estavam espalhados pelo chão e um dos baús havia sido atingido.
  Q(178, "dentro4", "rocha", "geral", "esq", "bau", 0, 9.0, {"dia": 17, "ox": -1.8}),
  // Felizmente, consegui salvar meus itens mais importantes.
  Q(179, "dentro4", "tumulos", "medio", "in", "bau", 0, 9.0, {"dia": 17, "ox": 0.95}),
  // Mas aquilo significava que minha base não era tão segura quanto eu imaginava.
  Q(180, "dentro3", "estrada", "medio", "dir", "pensa", 0, 9.2, {"dia": 17, "ox": 0.95}),
  // Passei o dia reconstruindo a área danificada e reforçando o teto.
  Q(181, "dentro3", "kl2", "medio", "esq", "constroi", 0, 9.2, {"dia": 17, "ox": -0.95, "cy": 1.0}),
  // Também criei uma segunda camada de proteção.
  Q(182, "dentro3", "kl6", "geral", "in", "constroi", 0, 9.2, {"dia": 17, "ox": -1.8}),
  // Agora minha base estava muito mais resistente.
  Q(183, "dentro3", "madrugada", "medio", "esq", "anda", 0, 9.2, {"dia": 17, "ox": -0.95}),
  // Mas eu precisava aceitar uma realidade: o vulcão estava ficando cada vez mais perigoso.
  Q(184, "dentro3", "nublado", "rosto", "in", "pensa", 0, 9.2, {"dia": 17, "ox": -0.5}),
  // Dia dezoito.
  Q(185, "camara", "brasa", "geral", "voa", "dia", 0, 8.5, {"dia": 18, "ox": 1.8, "tr": "escuro"}),
  // Hoje decidi investigar uma região que ficava atrás da grande câmara de lava.
  Q(186, "camara", "brasa2", "geral", "dir", "explora", 0, 8.5, {"dia": 18, "ox": 1.8}),
  // Eu ainda não sabia até onde aquele lugar se estendia.
  Q(187, "camara", "poente", "close", "in", "pensa", 0, 8.5, {"dia": 18, "ox": 0.6}),
  // Preparei equipamentos e comecei a atravessar uma série de plataformas naturais.
  Q(188, "camara", "belfast", "medio", "esq", "explora", 0, 8.5, {"dia": 18, "ox": -0.95}),
  // Depois de muito caminhar, encontrei uma passagem enorme.
  Q(189, "camara", "crepusculo", "geral", "dir", "explora", 0, 8.5, {"dia": 18, "ox": 1.8}),
  // Ela levava a uma caverna com várias formações de pedra e uma quantidade impressionante de lava.
  Q(190, "camara", "cinza", "medio", "dir", "explora", 0, 8.5, {"dia": 18, "ox": 0.95}),
  // Mas havia algo ainda mais estranho.
  Q(191, "fundo", "fumaca", "alto", "dir", "anda", 0.2, 8.4, {"dia": 18, "ox": 2.4}),
  // O chão estava coberto por blocos diferentes,
  Q(192, "fundo", "rocha", "rosto", "out", "olha", 0.2, 8.4, {"dia": 18, "ox": -0.5, "ate": "como"}),
  // como se aquela região tivesse sido completamente modificada por uma erupção antiga.
  Q(192, "fundo", "tumulos", "geral", "esq", "olha", 0.2, 8.4, {"dia": 18, "ox": -1.8, "w": "como"}),
  // Talvez aquele lugar já tivesse passado por algo parecido antes.
  Q(193, "fundo", "estrada", "geral", "dir", "anda", 0.2, 8.4, {"dia": 18, "ox": 1.8}),
  // Continuei explorando e encontrei uma saída que levava para uma parte mais alta do vulcão.
  Q(194, "subida", "kl2", "geral", "esq", "explora", 0, 8.6, {"dia": 18, "ox": -1.8}),
  // Era uma descoberta importante.
  Q(195, "subida", "kl6", "medio", "esq", "anda", 0, 8.6, {"dia": 18, "ox": -0.95}),
  // Eu finalmente tinha encontrado um caminho alternativo para atravessar aquela região.
  Q(196, "subida", "madrugada", "medio", "dir", "explora", 0, 8.6, {"dia": 18, "ox": 0.95}),
  // Dia dezenove.
  Q(197, "corredor", "nublado", "geral", "out", "dia", 0, 9, {"dia": 19, "ox": -1.8, "tr": "escuro"}),
  // Decidi usar a nova passagem para transportar alguns recursos até meu abrigo de emergência.
  Q(198, "corredor", "brasa", "geral", "dir", "carrega", 0, 9, {"dia": 19, "ox": 1.8}),
  // A ideia era deixar comida, ferramentas e materiais de construção nos dois lugares.
  Q(199, "corredor", "brasa2", "geral", "esq", "bau", 0, 9, {"dia": 19, "ox": -1.8}),
  // Assim, se minha base principal fosse destruída, eu não perderia tudo.
  Q(200, "corredor", "poente", "medio", "in", "pensa", 0, 9, {"dia": 19, "ox": 0.95}),
  // Passei boa parte do dia fazendo viagens entre os abrigos.
  Q(201, "corredor", "belfast", "medio", "dir", "carrega", 0, 9, {"dia": 19, "ox": 0.95}),
  // Mas, durante uma delas, aconteceu algo que me deixou desesperado.
  Q(202, "corredor", "crepusculo", "medio", "esq", "olha", 0, 9, {"dia": 19, "ox": -0.95}),
  // Uma parte da passagem desabou bem na minha frente.
  Q(203, "corredor", "cinza", "geral", "in", "desaba", 0, 9, {"dia": 19, "ox": -1.8, "k": "desabou"}),
  // Fiquei preso do outro lado com poucos blocos e quase nenhuma comida.
  Q(204, "corredor", "fumaca", "close", "esq", "cansado", 0, 9, {"dia": 19, "ox": -0.6}),
  // Tive que improvisar uma escada de pedra para conseguir subir por uma abertura.
  Q(205, "subida", "rocha", "geral", "voa", "escala", 0, 8.6, {"dia": 19, "ox": -1.8}),
  // Demorei muito, mas consegui voltar.
  Q(206, "subida", "tumulos", "alto", "esq", "anda", 0, 8.6, {"dia": 19, "ox": -2.4}),
  // Aquela rota já não era tão confiável quanto parecia.
  Q(207, "corredor", "estrada", "rosto", "in", "pensa", 0, 9, {"dia": 19, "ox": -0.5}),
  // Dia vinte.
  Q(208, "cratera", "kl2", "drone", "in", "dia", 0, 20, {"dia": 20, "ox": 3.0, "tr": "escuro", "d": 16, "cy": 5}),
  // Vinte dias.
  Q(209, "cratera", "kl6", "drone", "voa", "vista", 0, 20, {"dia": 20, "ox": -3.0, "d": 16, "cy": 5}),
  // Faltavam apenas dez dias para terminar o desafio.
  Q(210, "base3", "madrugada", "close", "dir", "pensa", 0.5, 10, {"dia": 20, "ox": 0.6}),
  // Eu estava muito mais preparado do que no começo,
  Q(211, "dentro3", "nublado", "geral", "out", "vista", 0, 9.2, {"dia": 20, "ox": -1.8, "ate": "mas"}),
  // mas também estava cercado por sinais de que o vulcão poderia entrar em erupção.
  Q(211, "dentro3", "brasa", "geral", "dir", "vista", 0, 9.2, {"dia": 20, "ox": 1.8, "w": "mas"}),
  // Hoje decidi fazer uma última grande preparação.
  Q(212, "dentro3", "brasa2", "medio", "out", "pensa", 0, 9.2, {"dia": 20, "ox": -0.95}),
  // Reforcei a base principal, organizei os baús e separei os equipamentos que levaria caso precisasse fugir.
  Q(213, "dentro3", "poente", "medio", "in", "bau", 0, 9.2, {"dia": 20, "ox": 0.95}),
  // Também construí uma passagem mais larga entre o abrigo e a saída de emergência.
  Q(214, "tunel", "belfast", "medio", "dir", "constroi", 0, 7.5, {"dia": 20, "ox": 0.3, "cy": 1.0}),
  // Queria conseguir atravessá-la rapidamente, mesmo carregando meus itens.
  Q(215, "tunel", "crepusculo", "geral", "esq", "carrega", 0, 7.5, {"dia": 20, "ox": -0.3}),
  // Quando terminei, ouvi um rugido vindo das profundezas.
  Q(216, "base3", "cinza", "geral", "in", "tremor", 0.5, 10, {"dia": 20, "ox": -1.8, "k": "rugido"}),
  // Não parecia um simples tremor.
  Q(217, "base3", "fumaca", "medio", "esq", "tremor", 0.5, 10, {"dia": 20, "ox": -0.95, "k": "tremor"}),
  // Era um som contínuo, como se alguma coisa gigantesca estivesse se movendo lá embaixo.
  Q(218, "base3", "rocha", "rosto", "out", "olha", 0.5, 10, {"dia": 20, "ox": -0.5}),
  // E eu estava começando a ficar sem tempo.
  Q(219, "base3", "tumulos", "rosto", "in", "pensa", 0.5, 10, {"dia": 20, "ox": 0.5}),
  // Dia vinte e um.
  Q(220, "plantaseca", "estrada", "alto", "desce", "dia", 0, 8.4, {"dia": 21, "ox": -2.4, "tr": "escuro"}),
  // Acordei e encontrei uma parte da minha plantação destruída.
  Q(221, "plantaseca", "kl2", "geral", "voa", "olha", 0, 8.4, {"dia": 21, "ox": 1.8}),
  // Alguns blocos haviam sido quebrados e a água tinha desaparecido.
  Q(222, "plantaseca", "kl6", "medio", "out", "olha", 0, 8.4, {"dia": 21, "ox": -0.95}),
  // A temperatura estava tão alta que manter aquela área funcionando estava se tornando impossível.
  Q(223, "plantaseca", "madrugada", "close", "in", "pensa", 0, 8.4, {"dia": 21, "ox": 0.6}),
  // Tentei reconstruir tudo, mas percebi que não valia mais a pena.
  Q(224, "plantaseca", "nublado", "medio", "in", "pensa", 0, 8.4, {"dia": 21, "ox": -0.95}),
  // Decidi recolher o que ainda restava e guardar toda a comida nos baús.
  Q(225, "plantaseca", "brasa", "geral", "out", "bau", 0, 8.4, {"dia": 21, "ox": 1.8}),
  // A partir daquele momento, minha prioridade seria economizar recursos.
  Q(226, "alto", "brasa2", "rosto", "out", "pensa", 0, 10.4, {"dia": 21, "ox": -0.5}),
  // Também comecei a transportar materiais para o abrigo de emergência.
  Q(227, "alto", "poente", "medio", "dir", "carrega", 0, 10.4, {"dia": 21, "ox": 0.95}),
  // Eu não queria esperar o vulcão destruir minha casa para começar a fugir.
  Q(228, "alto", "belfast", "rosto", "in", "olha", 0, 10.4, {"dia": 21, "ox": -0.5}),
  // Dia vinte e dois.
  Q(229, "base4", "crepusculo", "geral", "dir", "dia", 0.5, 9.6, {"dia": 22, "ox": 1.8, "tr": "escuro"}),
  // Hoje aconteceu algo que eu não esperava.
  Q(230, "base4", "cinza", "close", "esq", "pensa", 0.5, 9.6, {"dia": 22, "ox": -0.6}),
  // Uma grande parte do terreno perto da entrada principal simplesmente desabou.
  Q(231, "base4", "fumaca", "geral", "esq", "desaba", 0.5, 9.6, {"dia": 22, "ox": -1.8, "k": "desabou"}),
  // Quando a poeira baixou, encontrei uma enorme abertura no chão.
  Q(232, "base4", "rocha", "geral", "in", "olha", 0.5, 9.6, {"dia": 22, "ox": -1.8}),
  // Era possível enxergar a lava muito mais perto da superfície.
  Q(233, "base4", "tumulos", "medio", "esq", "olha", 0.5, 9.6, {"dia": 22, "ox": -0.95}),
  // A passagem que eu usava para sair da base estava quase destruída.
  Q(234, "base4", "estrada", "rosto", "out", "olha", 0.5, 9.6, {"dia": 22, "ox": -0.5}),
  // Tentei construir uma ponte improvisada, mas o terreno continuava desmoronando.
  Q(235, "base4", "kl2", "geral", "voa", "desaba", 0.5, 9.6, {"dia": 22, "ox": 1.8, "k": "desmoronando"}),
  // Então tomei uma decisão: abandonaria aquela saída.
  Q(236, "tunel", "kl6", "medio", "out", "pensa", 0, 7.5, {"dia": 22, "ox": -0.3}),
  // Passei o resto do dia reforçando o túnel de emergência.
  Q(237, "tunel", "madrugada", "geral", "out", "constroi", 0, 7.5, {"dia": 22, "ox": 0.3}),
  // A partir de agora, ele seria minha principal rota de fuga.
  Q(238, "tunel", "nublado", "geral", "dir", "anda", 0, 7.5, {"dia": 22, "ox": 0.3}),
  // Dia vinte e três.
  Q(239, "alto", "brasa", "alto", "dir", "dia", 0, 10.4, {"dia": 23, "ox": 2.4, "tr": "escuro"}),
  // Eu precisava descobrir se o abrigo de emergência realmente conseguiria me proteger.
  Q(240, "alto", "brasa2", "rosto", "in", "pensa", 0, 10.4, {"dia": 23, "ox": -0.5}),
  // Levei alguns recursos até lá e comecei a reforçar a estrutura.
  Q(241, "alto", "poente", "medio", "in", "constroi", 0, 10.4, {"dia": 23, "ox": 0.95, "cy": 1.0}),
  // Construí paredes mais grossas, protegi a entrada e criei um pequeno espaço para guardar comida.
  Q(242, "alto", "belfast", "geral", "esq", "constroi", 0, 10.4, {"dia": 23, "ox": -1.8}),
  // Também deixei uma cama e uma fornalha.
  Q(243, "alto", "crepusculo", "medio", "dir", "bau", 0, 10.4, {"dia": 23, "ox": 0.95}),
  // Mas, enquanto terminava a construção, um tremor fez parte do teto cair.
  Q(244, "alto2", "cinza", "geral", "in", "tremor", 0, 10.4, {"dia": 23, "ox": -1.8, "k": "tremor"}),
  // Um bloco enorme atingiu a entrada e quase me deixou preso.
  Q(245, "alto2", "fumaca", "geral", "voa", "desaba", 0, 10.4, {"dia": 23, "ox": 1.8, "k": "bloco"}),
  // Consegui remover os escombros, mas percebi que até aquele lugar poderia ser destruído.
  Q(246, "alto2", "rocha", "medio", "esq", "constroi", 0, 10.4, {"dia": 23, "ox": -0.95, "cy": 1.0}),
  // Eu precisava de um plano ainda melhor.
  Q(247, "alto2", "tumulos", "close", "dir", "pensa", 0, 10.4, {"dia": 23, "ox": 0.6}),
  // Dia vinte e quatro.
  Q(248, "subida", "estrada", "alto", "esq", "dia", 0, 8.6, {"dia": 24, "ox": -2.4, "tr": "escuro"}),
  // Passei o dia procurando uma rota que levasse para fora da região mais perigosa do vulcão.
  Q(249, "subida", "kl2", "geral", "esq", "explora", 0, 8.6, {"dia": 24, "ox": -1.8}),
  // Voltei à passagem que havia descoberto no dia dezoito e comecei a explorar o caminho além dela.
  Q(250, "subida", "kl6", "medio", "dir", "explora", 0, 8.6, {"dia": 24, "ox": 0.95}),
  // Encontrei uma subida estreita que levava até uma área externa.
  Q(251, "subida", "madrugada", "geral", "dir", "olha", 0, 8.6, {"dia": 24, "ox": 1.8}),
  // Era difícil de atravessar, mas parecia ser a melhor chance de escapar caso o vulcão entrasse em erupção.
  Q(252, "subida", "nublado", "medio", "in", "olha", 0, 8.6, {"dia": 24, "ox": -0.95}),
  // Marquei o caminho com tochas e coloquei blocos para facilitar a subida.
  Q(253, "subida", "brasa", "geral", "esq", "constroi", 0, 8.6, {"dia": 24, "ox": -1.8}),
  // Depois voltei para a base e comecei a separar meus equipamentos.
  Q(254, "dentro3", "brasa2", "geral", "in", "bau", 0, 9.2, {"dia": 24, "ox": -1.8}),
  // Eu já não estava construindo para viver confortavelmente.
  Q(255, "dentro3", "poente", "medio", "dir", "constroi", 0, 9.2, {"dia": 24, "ox": 0.95, "cy": 1.0}),
  // Estava construindo para conseguir fugir.
  Q(256, "dentro3", "belfast", "medio", "esq", "pensa", 0, 9.2, {"dia": 24, "ox": -0.95}),
  // Dia vinte e cinco.
  Q(257, "base5", "crepusculo", "geral", "voa", "dia", 0.5, 9.4, {"dia": 25, "ox": 1.8, "tr": "escuro"}),
  // Hoje o vulcão finalmente mostrou que alguma coisa muito séria estava acontecendo.
  Q(258, "dentro4", "cinza", "rosto", "out", "olha", 0, 9.0, {"dia": 25, "ox": -0.5}),
  // Um tremor gigantesco sacudiu toda a região.
  Q(259, "dentro4", "fumaca", "medio", "out", "tremor", 0, 9.0, {"dia": 25, "ox": 0.95, "k": "tremor"}),
  // O teto da base rachou e vários blocos caíram.
  Q(260, "dentro4", "rocha", "geral", "out", "desaba", 0, 9.0, {"dia": 25, "ox": -1.8, "k": "blocos"}),
  // A lava começou a invadir uma das passagens que levavam até minha casa.
  Q(261, "dentro4", "tumulos", "geral", "dir", "lava", 0, 9.0, {"dia": 25, "ox": 1.8, "k": "lava"}),
  // Corri para retirar os recursos mais importantes.
  Q(262, "base5", "estrada", "geral", "esq", "corre", 0.5, 9.4, {"dia": 25, "ox": -1.8}),
  // Consegui salvar comida, ferramentas, armadura e os diamantes.
  Q(263, "base5", "kl2", "medio", "in", "bau", 0.5, 9.4, {"dia": 25, "ox": 0.95}),
  // Mas perdi boa parte dos materiais que havia armazenado.
  Q(264, "base5", "kl6", "rosto", "in", "pensa", 0.5, 9.4, {"dia": 25, "ox": -0.5}),
  // Minha base estava praticamente condenada.
  Q(265, "base5", "madrugada", "geral", "in", "olha", 0.5, 9.4, {"dia": 25, "ox": 1.8}),
  // Não havia mais sentido em tentar reconstruí-la.
  Q(266, "base5", "nublado", "close", "in", "pensa", 0.5, 9.4, {"dia": 25, "ox": -0.6}),
  // Eu precisava aceitar que aquele lugar deixaria de ser minha casa.
  Q(267, "base5", "brasa", "medio", "dir", "pensa", 0.5, 9.4, {"dia": 25, "ox": 0.95}),
  // Dia vinte e seis.
  Q(268, "corredor", "brasa2", "alto", "desce", "dia", 0, 9, {"dia": 26, "ox": -2.4, "tr": "escuro"}),
  // Abandonei a base principal.
  Q(269, "corredor", "poente", "medio", "esq", "anda", 0, 9, {"dia": 26, "ox": -0.95}),
  // Levei tudo o que consegui salvar até o abrigo de emergência.
  Q(270, "corredor", "belfast", "geral", "esq", "carrega", 0, 9, {"dia": 26, "ox": -1.8}),
  // Foi uma viagem complicada, porque algumas partes do caminho já estavam cobertas por lava.
  Q(271, "corredor", "crepusculo", "geral", "out", "lava", 0, 9, {"dia": 26, "ox": 1.8, "k": "lava"}),
  // Tive que construir pequenas pontes e improvisar passagens para conseguir atravessar.
  Q(272, "corredor", "cinza", "geral", "dir", "coloca", 0, 9, {"dia": 26, "ox": 1.8}),
  // Quando finalmente cheguei, organizei meus recursos e preparei os equipamentos.
  Q(273, "alto2", "fumaca", "geral", "esq", "bau", 0, 10.4, {"dia": 26, "ox": -1.8}),
  // Ainda faltavam quatro dias.
  Q(274, "alto2", "rocha", "rosto", "out", "pensa", 0, 10.4, {"dia": 26, "ox": -0.5}),
  // Eu estava cansado, com poucos recursos e sem uma casa de verdade.
  Q(275, "alto2", "tumulos", "medio", "out", "cansado", 0, 10.4, {"dia": 26, "ox": 0.95}),
  // Mas pelo menos ainda estava vivo.
  Q(276, "alto2", "estrada", "close", "esq", "vitoria", 0, 10.4, {"dia": 26, "ox": -0.6, "k": "vivo"}),
  // E agora só precisava resistir até o final.
  Q(277, "alto2", "kl2", "close", "dir", "pensa", 0, 10.4, {"dia": 26, "ox": 0.6}),
  // Dia vinte e sete.
  Q(278, "alto2", "kl6", "alto", "dir", "dia", 0, 10.4, {"dia": 27, "ox": 2.4, "tr": "escuro"}),
  // A situação ficou ainda pior.
  Q(279, "alto2", "madrugada", "medio", "in", "olha", 0, 10.4, {"dia": 27, "ox": 0.95}),
  // Durante a noite, um tremor abriu uma rachadura perto do abrigo de emergência.
  Q(280, "alto2", "noite", "geral", "in", "tremor", 0, 10.4, {"dia": 27, "ox": -1.8, "k": "tremor"}),
  // A entrada ficou parcialmente bloqueada e algumas pedras começaram a cair do teto.
  Q(281, "alto2", "nublado", "geral", "voa", "desaba", 0, 10.4, {"dia": 27, "ox": 1.8, "k": "cair"}),
  // Tentei reforçar a estrutura, mas percebi que não seria seguro permanecer ali por muito tempo.
  Q(282, "alto2", "brasa", "geral", "out", "constroi", 0, 10.4, {"dia": 27, "ox": -1.8}),
  // Então decidi levar parte dos meus recursos até a saída externa.
  Q(283, "subida", "brasa2", "medio", "dir", "carrega", 0, 8.6, {"dia": 27, "ox": 0.95}),
  // Construí um pequeno esconderijo perto da subida e deixei comida, ferramentas e blocos de construção.
  Q(284, "subida", "poente", "medio", "esq", "constroi", 0, 8.6, {"dia": 27, "ox": -0.95, "cy": 1.0}),
  // Se precisasse fugir, não teria que carregar tudo de uma vez.
  Q(285, "subida", "belfast", "medio", "out", "pensa", 0, 8.6, {"dia": 27, "ox": 0.95}),
  // Eu estava praticamente vivendo com uma mochila pronta para escapar.
  Q(286, "subida", "crepusculo", "geral", "dir", "carrega", 0, 8.6, {"dia": 27, "ox": 1.8}),
  // Dia vinte e oito.
  Q(287, "borda", "cinza", "geral", "esq", "dia", 0.4, 9, {"dia": 28, "ox": -1.8, "tr": "escuro"}),
  // Hoje decidi fazer uma última exploração antes do final.
  Q(288, "camara", "fumaca", "geral", "dir", "explora", 0, 8.5, {"dia": 28, "ox": 1.8}),
  // Queria encontrar mais recursos e verificar se a rota de fuga ainda estava aberta.
  Q(289, "camara", "rocha", "rosto", "in", "pensa", 0, 8.5, {"dia": 28, "ox": 0.5}),
  // Atravessei a passagem externa e cheguei a uma região com várias plataformas de pedra.
  Q(290, "camara", "tumulos", "medio", "esq", "explora", 0, 8.5, {"dia": 28, "ox": -0.95}),
  // O cenário estava completamente diferente.
  Q(291, "camara", "estrada", "rosto", "out", "olha", 0, 8.5, {"dia": 28, "ox": 0.5}),
  // Havia fumaça, rachaduras e lava escorrendo por lugares onde antes existia apenas pedra.
  Q(292, "camara", "kl2", "geral", "voa", "racha", 0, 8.5, {"dia": 28, "ox": -1.8, "k": "rachaduras"}),
  // Encontrei alguns minérios e consegui recolher materiais suficientes para construir uma última ponte.
  Q(293, "borda", "kl6", "geral", "out", "minera", 0.4, 9, {"dia": 28, "ox": 1.8}),
  // Mas, quando estava voltando, uma explosão aconteceu perto de mim.
  Q(294, "borda", "madrugada", "geral", "dir", "explosao", 0.4, 9, {"dia": 28, "ox": 1.8, "k": "explosao"}),
  // Fui lançado contra a parede e perdi parte da minha vida.
  Q(295, "borda", "nublado", "geral", "esq", "lancado", 0.4, 9, {"dia": 28, "ox": -1.8, "k": "lancado"}),
  // Consegui escapar, mas não havia mais dúvidas.
  Q(296, "borda", "brasa", "close", "in", "pensa", 0.4, 9, {"dia": 28, "ox": -0.6}),
  // O vulcão estava prestes a entrar em erupção.
  Q(297, "borda", "brasa2", "alto", "esq", "vista", 0.4, 9, {"dia": 28, "ox": -2.4}),
  // Dia vinte e nove.
  Q(298, "alto2", "poente", "alto", "desce", "dia", 0, 10.4, {"dia": 29, "ox": -2.4, "tr": "escuro"}),
  // Esse era o último dia antes de completar o desafio.
  Q(299, "alto2", "belfast", "medio", "dir", "pensa", 0, 10.4, {"dia": 29, "ox": 0.95}),
  // Passei o dia inteiro preparando minha fuga.
  Q(300, "alto2", "crepusculo", "medio", "esq", "bau", 0, 10.4, {"dia": 29, "ox": -0.95}),
  // Organizei a comida, coloquei minha melhor armadura e separei as ferramentas mais importantes.
  Q(301, "alto2", "cinza", "close", "esq", "fabrica", 0, 10.4, {"dia": 29, "ox": -0.6}),
  // Também fui até a entrada da rota externa para verificar se ainda conseguia atravessar.
  Q(302, "subida", "fumaca", "geral", "dir", "explora", 0, 8.6, {"dia": 29, "ox": 1.8}),
  // A passagem estava parcialmente destruída, mas ainda era possível passar.
  Q(303, "subida", "rocha", "medio", "esq", "explora", 0, 8.6, {"dia": 29, "ox": -0.95}),
  // Voltei ao abrigo e esperei.
  Q(304, "alto2", "tumulos", "close", "dir", "cansado", 0, 10.4, {"dia": 29, "ox": 0.6}),
  // Então aconteceu.
  Q(305, "corredor", "estrada", "geral", "voa", "olha", 0, 9, {"dia": 29, "ox": 1.8}),
  // Um estrondo gigantesco fez tudo tremer.
  Q(306, "corredor", "kl2", "medio", "in", "tremor", 0, 9, {"dia": 29, "ox": -0.95, "k": "estrondo"}),
  // Olhei para a entrada e vi uma enorme quantidade de lava avançando pelo corredor.
  Q(307, "corredor", "kl6", "geral", "out", "lava", 0, 9, {"dia": 29, "ox": 1.8, "k": "lava"}),
  // A fumaça começou a tomar conta do ambiente.
  Q(308, "corredor", "madrugada", "geral", "dir", "fumaca", 0, 9, {"dia": 29, "ox": 1.8}),
  // O teto estava rachando.
  Q(309, "corredor", "nublado", "medio", "dir", "racha", 0, 9, {"dia": 29, "ox": 0.95, "k": "rachando"}),
  // Eu tinha passado vinte e nove dias tentando sobreviver naquele vulcão.
  Q(310, "corredor", "brasa", "rosto", "in", "pensa", 0, 9, {"dia": 29, "ox": -0.5}),
  // E agora precisava enfrentar o pior momento de todos.
  Q(311, "corredor", "brasa2", "close", "in", "pensa", 0, 9, {"dia": 29, "ox": 0.6}),
  // Dia trinta.
  Q(312, "cratera", "poente", "drone", "in", "dia", 0, 20, {"dia": 30, "ox": -3.0, "tr": "escuro", "d": 16, "cy": 5}),
  // O vulcão entrou em erupção.
  Q(313, "corredor", "belfast", "geral", "esq", "erupcao", 0, 9, {"dia": 30, "ox": -1.8, "k": "erupcao"}),
  // Não era mais um tremor isolado ou uma pequena rachadura.
  Q(314, "corredor", "crepusculo", "geral", "in", "tremor", 0, 9, {"dia": 30, "ox": -1.8, "k": "tremor"}),
  // O chão inteiro estava desabando.
  Q(315, "corredor", "cinza", "geral", "voa", "desaba", 0, 9, {"dia": 30, "ox": 1.8, "k": "desabando"}),
  // A lava começou a invadir o abrigo e eu tive que abandonar tudo.
  Q(316, "alto2", "fumaca", "geral", "out", "lava", 0, 10.4, {"dia": 30, "ox": -1.8, "k": "lava"}),
  // Peguei apenas meus equipamentos, comida e alguns recursos.
  Q(317, "alto2", "rocha", "geral", "dir", "bau", 0, 10.4, {"dia": 30, "ox": 1.8}),
  // Corri em direção à passagem de emergência.
  Q(318, "corredor", "tumulos", "geral", "esq", "corre", 0, 9, {"dia": 30, "ox": -1.8}),
  // Mas o caminho que eu havia preparado estava parcialmente destruído.
  Q(319, "corredor", "estrada", "medio", "esq", "olha", 0, 9, {"dia": 30, "ox": -0.95}),
  // Tentei atravessar os escombros enquanto pedras caíam ao meu redor.
  Q(320, "corredor", "kl2", "geral", "in", "desaba", 0, 9, {"dia": 30, "ox": -1.8, "k": "escombros"}),
  // Em determinado momento, a passagem ficou completamente bloqueada.
  Q(321, "corredor", "kl6", "rosto", "out", "olha", 0, 9, {"dia": 30, "ox": 0.5}),
  // Eu estava preso.
  Q(322, "corredor", "madrugada", "geral", "voa", "olha", 0, 9, {"dia": 30, "ox": -1.8}),
  // A lava continuava avançando e não havia tempo para voltar.
  Q(323, "corredor", "nublado", "geral", "out", "lava", 0, 9, {"dia": 30, "ox": 1.8, "k": "lava"}),
  // Comecei a quebrar os blocos que estavam na minha frente, abrindo uma pequena passagem entre as rochas.
  Q(324, "subida", "brasa", "medio", "out", "quebra", 0, 8.6, {"dia": 30, "ox": -0.95}),
  // Consegui atravessar, mas havia outro problema.
  Q(325, "subida", "brasa2", "alto", "dir", "anda", 0, 8.6, {"dia": 30, "ox": 2.4}),
  // A subida até a saída estava desmoronando.
  Q(326, "subida", "poente", "geral", "dir", "desaba", 0, 8.6, {"dia": 30, "ox": 1.8, "k": "desmoronando"}),
  // Coloquei blocos rapidamente para criar uma escada improvisada e comecei a subir.
  Q(327, "subida", "belfast", "medio", "in", "escala", 0, 8.6, {"dia": 30, "ox": 0.95}),
  // A lava estava logo atrás de mim.
  Q(328, "subida", "crepusculo", "geral", "esq", "lava", 0, 8.6, {"dia": 30, "ox": -1.8, "k": "lava"}),
  // Quando finalmente alcancei a parte externa, uma explosão gigantesca aconteceu dentro do vulcão.
  Q(329, "externo", "cinza", "geral", "in", "explosao", 0, 10, {"dia": 30, "ox": 1.8, "k": "explosao"}),
  // Olhei para trás e vi a região onde eu havia construído minha primeira base desaparecer em meio à fumaça e à la
  Q(330, "externo", "fumaca", "alto", "esq", "vista", 0, 10, {"dia": 30, "ox": -2.4}),
  // Eu tinha perdido praticamente tudo.
  Q(331, "externo", "rocha", "geral", "dir", "anda", 0, 10, {"dia": 30, "ox": 1.8}),
  // Minha casa, meus baús, minhas construções e todos aqueles dias de trabalho.
  Q(332, "externo", "tumulos", "medio", "dir", "pensa", 0, 10, {"dia": 30, "ox": 0.95}),
  // Mas eu estava vivo.
  Q(333, "externo", "estrada", "medio", "esq", "vitoria", 0, 10, {"dia": 30, "ox": -0.95, "k": "vivo"}),
  // Depois de trinta dias sobrevivendo dentro de um vulcão, finalmente consegui escapar.
  Q(334, "externo", "kl2", "close", "esq", "vitoria", 0, 10, {"dia": 30, "ox": -0.6, "k": "consegui"}),
  // E, sinceramente, nunca mais quero chegar perto de um lugar desses.
  Q(335, "externo", "kl6", "alto", "desce", "vista", 0, 10, {"dia": 30, "ox": 2.4}),
];
SH.push(...GERADOS);
