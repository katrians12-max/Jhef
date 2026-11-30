/* =====================================================================
   BIPUZZLE · FASES. Cada fase é só dado: mapa + itens + ligações.
   Para criar uma fase nova de uma máquina que já existe, basta desenhar o mapa.

   LEGENDA DO MAPA
   #  parede              =  vidro (o laser atravessa, o Bip não)
   .  chão                S  início do Bip
   E  porta de saída      G  portão (abre com o sinal escrito em "liga")
   B  botão (qualquer peso ou o próprio Bip)
   Q  placa exata (só liga com o peso exato de "placas")
   L R T   balança 1: prato esquerdo, prato direito, coluna
   J K U   balança 2: prato esquerdo, prato direito, coluna
   Z  cofre (terminal onde o aluno digita o valor das incógnitas)
   e  emissor de laser    r  receptor (dados em "laser")
   1 2 3 4  bases com transferidor (o espelho pode ir em qualquer chão)
   _  ponte de luz (só existe com o sinal ligado)
   v  abismo              P  terminal de coordenadas    o  portal âmbar
   letras minúsculas = itens (cubos, caixas x, balões, espelhos, divisores)
   (não use e, o, r, v como item: são peças do mapa)

   SINAIS: B (botão), Q (placa), bal1/bal2 (balança reta), rec (todos os
   receptores acesos), cofre (valores certos). A porta E fica aberta para
   sempre depois de abrir; portão e ponte ficam abertos só com o sinal.
   {pegar} {soltar} {girar} viram a tecla certa (computador) ou o botão (celular).
   ===================================================================== */
const BPZ_MUNDOS=[
 {n:1,id:'eq',nome:'Fábrica de Equilíbrio',area:'Álgebra',sub:'balanças, igualdades e incógnitas',cor:'#f2c230'},
 {n:2,id:'luz',nome:'Laboratório de Luz',area:'Ângulos',sub:'laser, espelhos e reflexão',cor:'#5ef0e0'},
 {n:3,id:'abismo',nome:'Abismo das Coordenadas',area:'Plano cartesiano',sub:'pontos, figuras e simetrias',cor:'#ff4fd8'},
];
const BPZ_FASES=[
/* ============================ MUNDO 1 ============================ */
{id:'eq1',mundo:1,nome:'Primeiro equilíbrio',ano:'6º ano',
 mapa:[
 "#####E#####",
 "#.........#",
 "#..xLTRR..#",
 "#..LLTRR..#",
 "#.........#",
 "#.a.....b.#",
 "#....S..c.#",
 "###########"],
 itens:{x:{tipo:'fixo',peso:6,chao:'L'},a:{peso:2},b:{peso:4},c:{peso:5}},
 liga:{E:['bal1']},estrelas:{tipo:'cubos',min:2},
 fala:['Bem-vindo ao Bipuzzle. Eu sou a LUMA, a inteligência deste laboratório. Vou descobrir se você pensa ou só aperta botões.',
  'Chegue perto de um cubo e {pegar}. Depois solte no prato da direita. A porta abre quando a balança ficar reta.'],
 ajuda:`<p>Uma balança de pratos fica <b>reta</b> quando os dois lados têm o <b>mesmo peso</b>. O lado mais pesado desce.</p>
  <div class="ex">O prato da esquerda tem 6 kg. Do outro lado, qualquer soma que dê 6 serve: <b>2 + 4</b>, por exemplo.</div>
  <p>Olhe os números antes de carregar. Pensar primeiro economiza viagens.</p>`,
 solucao:{mover:[['a',6,2],['b',7,2]]}},

{id:'eq2',mundo:1,nome:'O portão',ano:'6º ano',
 mapa:[
 "######E######",
 "#.........h.#",
 "#.a.......b.#",
 "#...LLTRR...#",
 "#...xLTRR...#",
 "#...........#",
 "#.c.d.....f.#",
 "#=====G=====#",
 "#...........#",
 "#..B...S..g.#",
 "#...........#",
 "#############"],
 itens:{a:{peso:8},b:{peso:11},c:{peso:5},d:{peso:3},f:{peso:7},g:{peso:4},h:{peso:2},x:{tipo:'fixo',peso:23,chao:'L'}},
 liga:{G:['B'],E:['bal1']},estrelas:{tipo:'cubos',min:3},
 fala:['O botão no chão abre o portão de vidro, mas só enquanto tiver peso em cima.','Do outro lado, 23 kg esperam por você. E não, eu não vou fazer a conta.'],
 ajuda:`<p>O <b>botão</b> abre o portão enquanto tiver alguma coisa em cima. Se o Bip sair de cima, o portão fecha.</p>
  <p>Depois, equilibre o bloco de <b>23 kg</b>. Some os números dos cubos antes de carregar.</p>
  <div class="ex">Com 3 cubos dá. Quais três números somam 23?</div>`,
 solucao:{mover:[['g',3,9],['b',7,3],['f',8,3],['c',7,4]]}},

{id:'eq3',mundo:1,nome:'Dos dois lados',ano:'6º ano',
 mapa:[
 "#####E#######",
 "#...........#",
 "#.a..LLTRR..#",
 "#....xLTRR..#",
 "#...........#",
 "#.b..c..d..f#",
 "#...........#",
 "#.g...S.....#",
 "#############"],
 itens:{x:{tipo:'fixo',peso:28,chao:'L'},a:{peso:2},b:{peso:9},c:{peso:11},d:{peso:12},f:{peso:13},g:{peso:21}},
 liga:{E:['bal1']},estrelas:{tipo:'cubos',min:3},
 fala:['28 kg do lado esquerdo. Parece fácil. Não é.'],
 ajuda:`<p>Uma balança compara os <b>dois pratos inteiros</b>. Pôr um cubo do lado do bloco também vale: ele aumenta aquele lado.</p>
  <div class="ex">Esquerda com 10 kg e você só tem cubos de 7 e 5. Do outro lado, 7 + 5 = 12: passa 2. Mas se puser um cubo de 2 junto do bloco, fica <b>10 + 2 = 7 + 5</b>.</div>
  <p>Aqui, tente: nenhuma soma de cubos dá 28 sozinha. Que tal mudar o número da esquerda?</p>`,
 solucao:{mover:[['a',5,2],['b',8,2],['g',9,2]]}},

{id:'eq4',mundo:1,nome:'Pouco espaço',ano:'6º ano',
 mapa:[
 "####E########",
 "#...........#",
 "#..xLTRR....#",
 "#...........#",
 "#.a...b...c.#",
 "#...........#",
 "#.d...S...f.#",
 "#.........g.#",
 "#############"],
 itens:{x:{tipo:'fixo',peso:24,chao:'L'},a:{peso:4},b:{peso:8},c:{peso:11},d:{peso:17},f:{peso:22},g:{peso:23}},
 liga:{E:['bal1']},estrelas:{tipo:'cubos',min:3},
 fala:['Pratos menores. Cabem dois cubos de um lado e só um ao lado do bloco.'],
 ajuda:`<p>Os pratos agora são pequenos: <b>dois lugares</b> à direita e <b>um lugar</b> ao lado do bloco de 24 kg.</p>
  <p>Escreva a igualdade: <b>24 + ? = ? + ?</b>. Quais números completam?</p>
  <div class="ex">Dica de método: escolha o cubo da esquerda e veja quanto o lado esquerdo passa a pesar. Depois procure dois cubos que somem isso.</div>`,
 solucao:{mover:[['a',4,2],['c',6,2],['d',7,2]]}},

{id:'eq5',mundo:1,nome:'A placa exata',ano:'6º ano',
 mapa:[
 "######E######",
 "#...........#",
 "#...LLTRR...#",
 "#...xLTRR...#",
 "#...........#",
 "#...........#",
 "#=====G=====#",
 "#...........#",
 "#.a.b.c.d.f.#",
 "#...........#",
 "#.g.QQ.S..h.#",
 "#############"],
 itens:{x:{tipo:'fixo',peso:27,chao:'L'},a:{peso:2},b:{peso:6},c:{peso:7},d:{peso:10},f:{peso:11},g:{peso:12},h:{peso:13}},
 placas:{Q:13},liga:{G:['Q'],E:['bal1']},estrelas:{tipo:'cubos',min:3},
 fala:['Esta placa é exigente: só abre o portão com exatamente 13 kg.','Os mesmos cubos servem para a placa e para a balança. Escolha bem quem fica para trás.'],
 ajuda:`<p>A <b>placa exata</b> só liga com o peso certinho: nem mais, nem menos. Ela tem <b>dois lugares</b>.</p>
  <p>Os cubos que ficarem na placa <b>não podem ir</b> para a balança de 27 kg. Antes de carregar, planeje as duas contas juntas.</p>
  <div class="ex">Há dois pares que dão 13. Só um deles deixa sobrar cubos que somam 27.</div>`,
 solucao:{mover:[['b',4,10],['c',5,10],['a',7,2],['g',8,2],['h',7,3]]}},

{id:'eq6',mundo:1,nome:'A caixa x',ano:'6º ano',
 mapa:[
 "#####E#######",
 "#...........#",
 "#....LLTRR..#",
 "#....LLTRR..#",
 "#...........#",
 "#.a..b..c...#",
 "#...........#",
 "#.x..S..d..Z#",
 "#############"],
 itens:{a:{peso:1},b:{peso:2},c:{peso:4},d:{peso:8},x:{tipo:'x',nome:'x',peso:9}},
 cofre:{nomes:['x'],resp:[9],max:30},liga:{E:['cofre']},estrelas:{tipo:'cofre'},
 fala:['Esta caixa tem um peso secreto. Eu chamo de x, porque sou uma IA sem imaginação.','O cofre abre com o valor de x. A balança está aí. Use.'],
 ajuda:`<p>Uma <b>incógnita</b> é um número que a gente ainda não sabe. A caixa <b>x</b> tem um peso, mas ninguém contou qual.</p>
  <p>Para descobrir: ponha a caixa num prato e cubos no outro até a balança ficar reta. Aí <b>x = soma dos cubos</b>.</p>
  <div class="ex">Os cubos de 1, 2, 4 e 8 kg formam qualquer número de 1 a 15. Por exemplo, 11 = 8 + 2 + 1.</div>`,
 solucao:{cofre:[9]}},

{id:'eq7',mundo:1,nome:'Três caixas iguais',ano:'7º ano',
 mapa:[
 "#####E#######",
 "#...........#",
 "#....pqTRR..#",
 "#....swTRR..#",
 "#...........#",
 "#.a..b..c...#",
 "#...........#",
 "#.d..S..f..Z#",
 "#############"],
 itens:{p:{tipo:'x',nome:'x',peso:5,fixo:1,chao:'L'},q:{tipo:'x',nome:'x',peso:5,fixo:1,chao:'L'},s:{tipo:'x',nome:'x',peso:5,fixo:1,chao:'L'},w:{tipo:'fixo',peso:2,chao:'L'},
  a:{peso:9},b:{peso:8},c:{peso:6},d:{peso:2},f:{peso:4}},
 cofre:{nomes:['x'],resp:[5],max:30},liga:{E:['cofre']},estrelas:{tipo:'cofre'},
 fala:['Três caixas x, todas iguais, mais um bloco de 2 kg. Estão lacradas: você não consegue pesar uma sozinha.','Mas a balança ainda conta a verdade sobre o prato inteiro.'],
 ajuda:`<p>O prato da esquerda tem <b>x + x + x + 2</b>, que se escreve <b>3x + 2</b>.</p>
  <p>Equilibre com cubos do outro lado. Se a direita tiver, por exemplo, 20 kg, então <b>3x + 2 = 20</b>.</p>
  <div class="ex">Para achar x, desfaça as contas de trás para a frente: 20 − 2 = 18, e 18 ÷ 3 = 6. Então x = 6.</div>`,
 solucao:{cofre:[5]}},

{id:'eq8',mundo:1,nome:'Balões',ano:'7º ano',
 mapa:[
 "#####E#######",
 "#...........#",
 "#.a..LLTRR..#",
 "#....xLTRR..#",
 "#...........#",
 "#.b..c..d...#",
 "#...........#",
 "#.f...S.....#",
 "#############"],
 itens:{x:{tipo:'fixo',peso:12,chao:'L'},a:{peso:9},b:{peso:8},c:{peso:7},d:{tipo:'balao',peso:-2},f:{tipo:'balao',peso:-5}},
 liga:{E:['bal1']},estrelas:{tipo:'cubos',min:3},
 fala:['Novidade: cubos com balão. O balão puxa para cima, então o peso deles é negativo.','12 kg do lado esquerdo. Só com os cubos comuns não fecha. Faça as contas com os sinais.'],
 ajuda:`<p>Um cubo com balão de <b>−5</b> faz o prato ficar 5 kg mais leve. É uma soma com número negativo.</p>
  <div class="ex">Prato com 10, 6 e −3: 10 + 6 + (−3) = 16 − 3 = <b>13</b>.</div>
  <p>Aqui você precisa chegar a <b>12</b> do lado direito, usando no máximo quatro lugares.</p>`,
 solucao:{mover:[['a',8,2],['b',9,2],['f',8,3]]}},

{id:'eq9',mundo:1,nome:'Duas balanças',ano:'8º ano',
 mapa:[
 "#######E#######",
 "#.............#",
 "#.pqTRR..stUKK#",
 "#.LLTRR..uJUKK#",
 "#.............#",
 "#.............#",
 "#..a..b..c..d.#",
 "#.............#",
 "#......S.....Z#",
 "###############"],
 itens:{p:{tipo:'x',nome:'x',peso:4,fixo:1,chao:'L'},q:{tipo:'x',nome:'y',peso:7,fixo:1,chao:'L'},
  s:{tipo:'x',nome:'x',peso:4,fixo:1,chao:'J'},t:{tipo:'x',nome:'x',peso:4,fixo:1,chao:'J'},u:{tipo:'x',nome:'y',peso:7,fixo:1,chao:'J'},
  a:{peso:1},b:{peso:2},c:{peso:4},d:{peso:8}},
 cofre:{nomes:['x','y'],resp:[4,7],max:20},liga:{E:['cofre']},estrelas:{tipo:'cofre'},
 fala:['Duas incógnitas: x e y. Duas balanças. Coincidência? Eu não acredito em coincidências.','A primeira balança tem x + y. A segunda tem x + x + y. O cofre quer os dois valores.'],
 ajuda:`<p>Pese as duas balanças, uma de cada vez, e anote os resultados.</p>
  <div class="ex">Se <b>x + y = 10</b> e <b>2x + y = 13</b>, a segunda balança tem <b>um x a mais</b> que a primeira. Então esse x vale 13 − 10 = <b>3</b>. E y = 10 − 3 = <b>7</b>.</div>
  <p>Isso é um <b>sistema de equações</b>: duas informações para descobrir dois números.</p>`,
 solucao:{cofre:[4,7]}},

{id:'eq10',mundo:1,nome:'A grande equação',ano:'8º ano',
 mapa:[
 "#######E#######",
 "#.............#",
 "#....stUKK....#",
 "#....uJUKK....#",
 "#.............#",
 "#.a....b....c.#",
 "#.............#",
 "#======G======#",
 "#.............#",
 "#..LLTRR......#",
 "#..LLTRR..QQ..#",
 "#.............#",
 "#.d.f.g.h.k..x#",
 "#.....S.......#",
 "###############"],
 itens:{d:{peso:1},f:{peso:2},g:{peso:4},h:{peso:8},k:{peso:13},x:{tipo:'x',nome:'x',peso:7},
  s:{tipo:'x',nome:'x',peso:7,fixo:1,chao:'J'},t:{tipo:'x',nome:'x',peso:7,fixo:1,chao:'J'},u:{tipo:'fixo',peso:5,chao:'J'},
  a:{peso:12},b:{peso:11},c:{tipo:'balao',peso:-4}},
 placas:{Q:20},liga:{G:['Q'],E:['bal2']},estrelas:{tipo:'cubos',min:2,bal:'bal2'},
 fala:['Teste final da Fábrica. A placa pede 20 kg exatos, e a caixa x vai precisar ajudar.','Lá dentro, a balança tem 2x + 5. Tudo que você descobriu hoje vai ser usado.'],
 ajuda:`<p>Primeiro descubra quanto vale <b>x</b> usando a balança de baixo. Depois escolha o par de cubos que dá <b>exatamente 20</b> na placa.</p>
  <p>Do outro lado do portão, o prato tem <b>x + x + 5</b>. Se x = 3, por exemplo, seriam 3 + 3 + 5 = 11 kg.</p>
  <div class="ex">Lembre: cubos com balão contam como número negativo.</div>`,
 solucao:{mover:[['x',10,10],['k',11,10],['a',8,2],['b',9,2],['c',8,3]]}},

/* ============================ MUNDO 2 ============================ */
{id:'luz1',mundo:2,nome:'Um espelho',ano:'6º ano',
 mapa:[
 "###E####r##",
 "#.........#",
 "#.........#",
 "#.........#",
 "#.........#",
 "#.........#",
 "e.......1.#",
 "#.........#",
 "#..m..S...#",
 "###########"],
 itens:{m:{tipo:'espelho',yaw:0}},bases:{'1':{letra:'A'}},
 laser:{emissores:[{c:0,r:6,dir:0}],receptores:[{c:8,r:0}]},
 liga:{E:['rec']},estrelas:{tipo:'giros',par:3},
 fala:['Isto é um laser. Ele anda em linha reta até alguém atrapalhar. Hoje, esse alguém é você.','Leve o espelho até a base A e gire. Cada giro vale 15 graus.'],
 ajuda:`<p>O raio bate no espelho e sai fazendo <b>o mesmo ângulo</b> com ele, como uma bola quicando na parede.</p>
  <div class="ex">Truque: o espelho fica <b>no meio</b> entre a direção de chegada e a de saída. O raio anda para 0° e precisa ir para 90°? O meio é <b>45°</b>.</div>
  <p>No transferidor: <b>0°</b> aponta para a direita, <b>90°</b> para cima (a parede de trás), <b>180°</b> para a esquerda.</p>
  <p style="color:var(--muted);font-size:.85rem">Revisão na Academia: Mundo 1 · O giro do Bip e Tipos de ângulo.</p>`,
 solucao:{mover:[['m',8,6]],yaw:{m:45}}},

{id:'luz2',mundo:2,nome:'Dois espelhos',ano:'6º ano',
 mapa:[
 "#####E#######",
 "#...........#",
 "r.......2...#",
 "#...........#",
 "#..##.......#",
 "#..##....=..#",
 "#...........#",
 "e.......1...#",
 "#...........#",
 "#.m...S...n.#",
 "#############"],
 itens:{m:{tipo:'espelho',yaw:0},n:{tipo:'espelho',yaw:0}},bases:{'1':{letra:'A'},'2':{letra:'B'}},
 laser:{emissores:[{c:0,r:7,dir:0}],receptores:[{c:0,r:2}]},
 liga:{E:['rec']},estrelas:{tipo:'giros',par:6},
 fala:['Dois espelhos. O receptor está do mesmo lado do emissor, só que lá em cima.','Pense no caminho inteiro antes de girar: para onde o raio chega e para onde ele tem que ir em cada base.'],
 ajuda:`<p>Em cada espelho, descubra a <b>direção de chegada</b> e a <b>direção de saída</b>. O espelho fica no meio das duas.</p>
  <div class="ex">Chega indo para cima (90°) e precisa ir para a esquerda (180°)? O meio entre 90° e 180° é <b>135°</b>.</div>
  <p>Girar para trás também vale: no computador, Q gira ao contrário.</p>`,
 solucao:{mover:[['m',8,7],['n',8,2]],yaw:{m:45,n:135}}},

{id:'luz3',mundo:2,nome:'Através do vidro',ano:'6º ano',
 mapa:[
 "###E#########",
 "#.......=...#",
 "#.......=...#",
 "#....2..=...r",
 "#.......=...#",
 "#.......=...#",
 "#.......=...#",
 "#.......#####",
 "#....1......e",
 "#.m..S..n...#",
 "#############"],
 itens:{m:{tipo:'espelho',yaw:0},n:{tipo:'espelho',yaw:0}},bases:{'1':{letra:'A'},'2':{letra:'B'}},
 laser:{emissores:[{c:12,r:8,dir:180}],receptores:[{c:12,r:3}]},
 liga:{E:['rec']},estrelas:{tipo:'giros',par:6},
 fala:['O receptor está atrás do vidro. Você não passa. A luz passa.','Este emissor aponta para a esquerda. Isso muda os ângulos.'],
 ajuda:`<p>O <b>vidro</b> deixa a luz passar, mas o Bip não. Leve o raio até o receptor sem precisar entrar lá.</p>
  <div class="ex">Aqui o raio começa indo para a <b>esquerda (180°)</b>. Para virar para cima (90°), o espelho fica no meio de 180° e 90°: <b>135°</b>.</div>`,
 solucao:{mover:[['m',5,8],['n',5,3]],yaw:{m:135,n:45}}},

{id:'luz4',mundo:2,nome:'Trinta graus',ano:'6º ano',
 mapa:[
 "###E###r###",
 "#.........#",
 "#.........#",
 "#.........#",
 "#.........#",
 "#.........#",
 "#.........#",
 "e..m......#",
 "#....S....#",
 "###########"],
 itens:{m:{tipo:'espelho',yaw:0,preso:1,chao:'1'}},bases:{'1':{letra:'A',marcas:[60]}},
 laser:{emissores:[{c:0,r:7,dir:0}],receptores:[{c:7,r:0,desl:-.48}]},
 liga:{E:['rec']},estrelas:{tipo:'giros',par:2},
 fala:['Este espelho está preso na base. Só dá para girar.','O receptor está na direção de 60 graus, marcada no transferidor. Calcule antes de girar.'],
 ajuda:`<p>O raio chega indo para <b>0°</b> e precisa sair para <b>60°</b>, a linha tracejada no transferidor.</p>
  <div class="ex">O espelho fica no meio: (0° + 60°) ÷ 2 = <b>?</b></div>
  <p>Cada giro vale 15°. Quantos giros você precisa dar?</p>`,
 solucao:{yaw:{m:30}}},

{id:'luz5',mundo:2,nome:'O cubo no caminho',ano:'6º ano',
 mapa:[
 "###E#####r###",
 "#...........#",
 "#...........#",
 "#...........#",
 "#...........#",
 "e...B....1..#",
 "#...........#",
 "#.......#G###",
 "#.c.....#..m#",
 "#....S..#...#",
 "#############"],
 itens:{c:{peso:5},m:{tipo:'espelho',yaw:0}},bases:{'1':{letra:'A'}},
 laser:{emissores:[{c:0,r:5,dir:0}],receptores:[{c:9,r:0}]},
 liga:{G:['B'],E:['rec']},estrelas:{tipo:'giros',par:3},
 fala:['O espelho está trancado no depósito. O botão abre o depósito.','Detalhe: o botão fica bem no caminho do raio. Eu adoro detalhes.'],
 ajuda:`<p>Este é um quebra-cabeça de <b>ordem</b>: em que ordem fazer as coisas?</p>
  <p>O botão abre o depósito só enquanto tiver peso. Mas qualquer coisa em cima do botão também <b>bloqueia o raio</b>.</p>
  <div class="ex">Pense em quatro passos: abrir, pegar, liberar o caminho e mirar.</div>`,
 solucao:{mover:[['m',9,5]],yaw:{m:45}}},

{id:'luz6',mundo:2,nome:'O divisor',ano:'6º ano',
 mapa:[
 "##E###r######",
 "#...........#",
 "#...........#",
 "#...........#",
 "#...........#",
 "#...........#",
 "e.....1...2.#",
 "#...........#",
 "#...........#",
 "#.d..S..m...#",
 "##########r##"],
 itens:{d:{tipo:'divisor',yaw:0},m:{tipo:'espelho',yaw:0}},bases:{'1':{letra:'A'},'2':{letra:'B'}},
 laser:{emissores:[{c:0,r:6,dir:0}],receptores:[{c:6,r:0},{c:10,r:10}]},
 liga:{E:['rec']},estrelas:{tipo:'giros',par:6},
 fala:['Dois receptores e um raio só. Felizmente, inventei o divisor.','O divisor deixa metade da luz passar reto e reflete a outra metade.'],
 ajuda:`<p>O <b>divisor</b> faz duas coisas ao mesmo tempo: uma parte do raio <b>continua reto</b> e outra parte <b>reflete</b>, como num espelho.</p>
  <p>A porta só abre com <b>todos os receptores</b> acesos.</p>
  <div class="ex">Reflexão indo para baixo: chega indo para 0° e precisa ir para 270°. O meio entre 0° e −90° é −45°, que no transferidor é o mesmo que <b>135°</b>.</div>`,
 solucao:{mover:[['d',6,6],['m',10,6]],yaw:{d:45,m:135}}},

{id:'luz7',mundo:2,nome:'Ponte de luz',ano:'6º ano',
 mapa:[
 "##r#####E####",
 "#...........#",
 "#...........#",
 "#...........#",
 "#vvvvvv_vvvv#",
 "#vvvvvv_vvvv#",
 "#...........#",
 "#.2.......1.#",
 "#...........#",
 "#.m..S..n...#",
 "##########e##"],
 itens:{m:{tipo:'espelho',yaw:0},n:{tipo:'espelho',yaw:0}},bases:{'1':{letra:'A'},'2':{letra:'B'}},
 laser:{emissores:[{c:10,r:10,dir:90}],receptores:[{c:2,r:0}]},
 liga:{_:['rec'],E:['rec']},estrelas:{tipo:'giros',par:6},
 fala:['Um abismo. E uma ponte que só existe enquanto o receptor estiver aceso.','Se o raio apagar com você em cima da ponte, eu seguro. Provavelmente.'],
 ajuda:`<p>A <b>ponte de luz</b> aparece quando o receptor acende. Atravesse com o raio ligado.</p>
  <div class="ex">O emissor aponta para <b>cima (90°)</b>. Para o raio ir para a esquerda (180°): meio entre 90° e 180°. Depois, da esquerda para cima: meio entre 180° e 90°.</div>`,
 solucao:{mover:[['n',10,7],['m',2,7]],yaw:{n:135,m:135}}},

{id:'luz8',mundo:2,nome:'Espelhos travados',ano:'6º ano',
 mapa:[
 "#####E#######",
 "#...........#",
 "r...1....2..#",
 "#...#.......#",
 "#...#.......#",
 "#...#.......#",
 "#...#.......#",
 "#...........#",
 "e...3....4..#",
 "#.a...S...b.#",
 "#############"],
 itens:{a:{tipo:'espelho',yaw:45,travado:1},b:{tipo:'espelho',yaw:135,travado:1}},bases:{'1':{letra:'A'},'2':{letra:'B'},'3':{letra:'C'},'4':{letra:'D'}},
 laser:{emissores:[{c:0,r:8,dir:0}],receptores:[{c:0,r:2}]},
 liga:{E:['rec']},estrelas:{tipo:'pegadas',min:2},
 fala:['Estes espelhos não giram: um está travado em 45 graus e o outro em 135.','Desta vez, a pergunta não é o ângulo. É onde.'],
 ajuda:`<p>Cada espelho travado sempre manda o raio para o mesmo lado. Descubra <b>qual espelho</b> vai em <b>qual base</b>.</p>
  <div class="ex">Espelho de 45°: raio indo para a direita (0°) sai para cima (90°).<br>Espelho de 135°: raio indo para cima (90°) sai para a esquerda (180°).</div>
  <p>Repare na parede no meio do caminho.</p>`,
 solucao:{mover:[['a',9,8],['b',9,2]]}},

{id:'luz9',mundo:2,nome:'Duas cores',ano:'6º ano',
 mapa:[
 "###E#########",
 "#...........#",
 "e.........1.#",
 "#...........#",
 "#...........#",
 "#...........#",
 "r.....3.....#",
 "#...........#",
 "#.........2.r",
 "#.a..S..b..c#",
 "######e######"],
 itens:{a:{tipo:'espelho',yaw:0},b:{tipo:'espelho',yaw:0},c:{tipo:'espelho',yaw:0}},bases:{'1':{letra:'A'},'2':{letra:'B'},'3':{letra:'C'}},
 laser:{emissores:[{c:0,r:2,dir:0,cor:'c'},{c:6,r:10,dir:90,cor:'m'}],receptores:[{c:12,r:8,cor:'c'},{c:0,r:6,cor:'m'}]},
 liga:{E:['rec']},estrelas:{tipo:'giros',par:9},
 fala:['Dois lasers, duas cores. Cada receptor só aceita a luz da sua cor.','Três espelhos, três ângulos para calcular. Sem pressa. Eu tenho todo o tempo do mundo.'],
 ajuda:`<p>O receptor <b>ciano</b> só acende com luz ciano, e o <b>rosa</b> só com luz rosa.</p>
  <div class="ex">Raio indo para baixo (270°) que precisa ir para a direita (0° ou 360°): o meio entre 270° e 360° é 315°, que no espelho é o mesmo que <b>135°</b>.</div>
  <p>Um espelho a 135° desvia raios de qualquer cor.</p>`,
 solucao:{mover:[['a',10,2],['b',10,8],['c',6,6]],yaw:{a:135,b:135,c:135}}},

{id:'luz10',mundo:2,nome:'O grande laboratório',ano:'6º ano',
 mapa:[
 "####r#E##r###",
 "#.......=...#",
 "#.......=...#",
 "#.......#===#",
 "#vvvvvv_vvvv#",
 "#vvvvvv_vvvv#",
 "#...........#",
 "#...........#",
 "e...1....2..#",
 "#.d..S..m...#",
 "#############"],
 itens:{d:{tipo:'divisor',yaw:0},m:{tipo:'espelho',yaw:45,travado:1}},bases:{'1':{letra:'A'},'2':{letra:'B'}},
 laser:{emissores:[{c:0,r:8,dir:0}],receptores:[{c:4,r:0},{c:9,r:0}]},
 liga:{_:['rec'],E:['rec']},estrelas:{tipo:'giros',par:3},
 fala:['Teste final do Laboratório de Luz: um divisor, um espelho travado, vidro e uma ponte.','Os dois receptores precisam acender ao mesmo tempo para a ponte aparecer.'],
 ajuda:`<p>Use tudo o que aprendeu: o <b>divisor</b> manda o raio para dois lugares, o espelho <b>travado</b> está em 45° e a luz atravessa o <b>vidro</b>.</p>
  <div class="ex">Um receptor está à esquerda, outro atrás do vidro. Qual raio vai para cada um?</div>`,
 solucao:{mover:[['d',4,8],['m',9,8]],yaw:{d:45}}},

/* ============================ MUNDO 3 ============================ */
{id:'abi1',mundo:3,nome:'Onde está a estrela?',ano:'6º ano',
 mapa:[
 "###############",
 "#.............#",
 "#.............#",
 "#...vvvvvvvvv.#",
 "#.P.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.o.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.S.vvvvvvvvv.#",
 "#.............#",
 "###############"],
 plano:{c0:4,r0:8,xmin:0,xmax:8,ymin:0,ymax:5,titulo:'SAÍDA: a estrela',
  variantes:[{alvo:[5,3],estrela:1},{alvo:[2,4],estrela:1},{alvo:[7,1],estrela:1},{alvo:[3,2],estrela:1}]},
 liga:{},estrelas:{tipo:'portais'},
 fala:['Este abismo é um plano cartesiano. Aqui você não atira portais: você calcula onde eles abrem.','Abra o portal ciano na estrela, usando o terminal. Depois entre no portal âmbar.'],
 ajuda:`<p>Um ponto é escrito <b>(x, y)</b>: primeiro quanto anda para a <b>direita</b> (x), depois quanto <b>sobe</b> (y), sempre a partir do zero.</p>
  <div class="ex">O ponto (3, 2) fica 3 casas para a direita e 2 para cima. A ordem importa: (2, 3) é outro ponto!</div>
  <p style="color:var(--muted);font-size:.85rem">Revisão no Robô Programador: O ponto (2, 3) e Visite os pontos.</p>`,
 solucao:{portal:1}},

{id:'abi2',mundo:3,nome:'O quarto vértice',ano:'6º ano',
 mapa:[
 "###############",
 "#.............#",
 "#.............#",
 "#...vvvvvvvvv.#",
 "#.P.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.o.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.S.vvvvvvvvv.#",
 "#.............#",
 "###############"],
 plano:{c0:4,r0:8,xmin:0,xmax:8,ymin:0,ymax:5,titulo:'SAÍDA: o vértice D do retângulo ABCD',
  variantes:[{pts:{A:[1,1],B:[6,1],C:[6,4]},seg:[['A','B'],['B','C']],alvo:[1,4]},
   {pts:{A:[2,0],B:[2,3],C:[7,3]},seg:[['A','B'],['B','C']],alvo:[7,0]},
   {pts:{A:[7,4],B:[3,4],C:[3,1]},seg:[['A','B'],['B','C']],alvo:[7,1]},
   {pts:{A:[0,2],B:[5,2],C:[5,5]},seg:[['A','B'],['B','C']],alvo:[0,5]}]},
 liga:{},estrelas:{tipo:'portais'},
 fala:['A saída fica no vértice D do retângulo ABCD. Eu não desenhei o D. De propósito.'],
 ajuda:`<p>Num retângulo com lados paralelos aos eixos, o vértice que falta <b>repete o x de um vizinho</b> e <b>o y do outro vizinho</b>.</p>
  <div class="ex">A(1, 1), B(5, 1), C(5, 3). O D fica acima do A e na altura do C: <b>D = (1, 3)</b>.</div>`,
 solucao:{portal:1}},

{id:'abi3',mundo:3,nome:'O quadrado',ano:'6º ano',
 mapa:[
 "###############",
 "#.............#",
 "#.............#",
 "#...vvvvvvvvv.#",
 "#.P.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.o.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.S.vvvvvvvvv.#",
 "#.............#",
 "###############"],
 plano:{c0:4,r0:8,xmin:0,xmax:8,ymin:0,ymax:5,titulo:'SAÍDA: o vértice C do quadrado ABCD',
  variantes:[{pts:{A:[2,1],B:[5,1]},seg:[['A','B']],alvo:[5,4]},
   {pts:{A:[1,0],B:[4,0]},seg:[['A','B']],alvo:[4,3]},
   {pts:{A:[3,1],B:[7,1]},seg:[['A','B']],alvo:[7,5]},
   {pts:{A:[0,2],B:[2,2]},seg:[['A','B']],alvo:[2,4]}]},
 liga:{},estrelas:{tipo:'portais'},
 fala:['Um quadrado ABCD. Só sobrou o lado de baixo, AB. O vértice C fica bem acima do B.'],
 ajuda:`<p>No <b>quadrado</b>, os quatro lados têm o mesmo tamanho. Se o lado AB mede 4, o lado BC também mede 4.</p>
  <div class="ex">A(1, 1) e B(5, 1): AB mede 5 − 1 = 4. O C fica 4 casas acima do B: <b>C = (5, 5)</b>.</div>`,
 solucao:{portal:1}},

{id:'abi4',mundo:3,nome:'No meio do caminho',ano:'6º ano',
 mapa:[
 "###############",
 "#P#...........#",
 "#G#...........#",
 "#...vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.B.vvvvvvvvv.#",
 "#.o.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.S.vvvvvvvvv.#",
 "#.c...........#",
 "###############"],
 itens:{c:{peso:3}},
 plano:{c0:4,r0:8,xmin:0,xmax:8,ymin:0,ymax:5,titulo:'SAÍDA: o ponto M, no meio de A e B',
  variantes:[{pts:{A:[1,1],B:[7,5]},seg:[['A','B']],alvo:[4,3]},
   {pts:{A:[2,0],B:[6,4]},seg:[['A','B']],alvo:[4,2]},
   {pts:{A:[1,4],B:[7,0]},seg:[['A','B']],alvo:[4,2]},
   {pts:{A:[0,1],B:[8,5]},seg:[['A','B']],alvo:[4,3]}]},
 liga:{G:['B']},estrelas:{tipo:'portais'},
 fala:['O terminal está atrás de um portão. O portão gosta de peso no botão.','A saída é o ponto M, exatamente no meio do segmento AB.'],
 ajuda:`<p>O <b>ponto médio</b> fica na metade do caminho, tanto no x quanto no y.</p>
  <div class="ex">A(2, 1) e B(8, 5). No x: de 2 até 8 são 6 casas; a metade é 3, então 2 + 3 = 5. No y: de 1 até 5 são 4; a metade é 2, então 1 + 2 = 3. <b>M = (5, 3)</b>.</div>
  <p>Atalho: some e divida por 2. (2 + 8) ÷ 2 = 5 e (1 + 5) ÷ 2 = 3.</p>`,
 solucao:{mover:[['c',2,5]],portal:1}},

{id:'abi5',mundo:3,nome:'Espelho no eixo y',ano:'7º ano',
 mapa:[
 "###############",
 "#.............#",
 "#...vvvvvvvvv.#",
 "#.P.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.o.vvvvvvvvv.#",
 "#.S.vvvvvvvvv.#",
 "#.............#",
 "###############"],
 plano:{c0:8,r0:6,xmin:-4,xmax:4,ymin:0,ymax:4,titulo:"SAÍDA: P', o simétrico de P pelo eixo y",
  variantes:[{pts:{P:[3,2]},eixo:'y',alvo:[-3,2]},{pts:{P:[2,4]},eixo:'y',alvo:[-2,4]},{pts:{P:[4,1]},eixo:'y',alvo:[-4,1]},{pts:{P:[-1,3]},eixo:'y',alvo:[1,3]}]},
 liga:{},estrelas:{tipo:'portais'},
 fala:['Agora o plano tem números negativos à esquerda do zero.','A saída é o reflexo do ponto P no eixo y, como se o eixo fosse um espelho.'],
 ajuda:`<p>À esquerda do zero, o x é <b>negativo</b>: −1, −2, −3…</p>
  <p>Refletir no <b>eixo y</b> é virar a figura para o outro lado do eixo, mantendo a altura. O <b>y não muda</b> e o <b>x troca de sinal</b>.</p>
  <div class="ex">P(2, 3) refletido no eixo y vira <b>P'(−2, 3)</b>.</div>`,
 solucao:{portal:1}},

{id:'abi6',mundo:3,nome:'Abaixo de zero',ano:'7º ano',
 mapa:[
 "###############",
 "#.............#",
 "#...vvvvvvvvv.#",
 "#.P.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.o.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.S.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.............#",
 "###############"],
 plano:{c0:8,r0:5,xmin:-4,xmax:4,ymin:-3,ymax:3,titulo:"SAÍDA: P', o simétrico de P pelo eixo x",
  variantes:[{pts:{P:[2,3]},eixo:'x',alvo:[2,-3]},{pts:{P:[-3,1]},eixo:'x',alvo:[-3,-1]},{pts:{P:[4,2]},eixo:'x',alvo:[4,-2]},{pts:{P:[-1,-2]},eixo:'x',alvo:[-1,2]}]},
 liga:{},estrelas:{tipo:'portais'},
 fala:['Quatro quadrantes. Abaixo do zero, o y também fica negativo.','Desta vez o espelho é o eixo x.'],
 ajuda:`<p>Abaixo do zero, o y é <b>negativo</b>.</p>
  <p>Refletir no <b>eixo x</b> é virar de cima para baixo: o <b>x não muda</b> e o <b>y troca de sinal</b>.</p>
  <div class="ex">P(3, 2) refletido no eixo x vira <b>P'(3, −2)</b>.</div>`,
 solucao:{portal:1}},

{id:'abi7',mundo:3,nome:'Pela origem',ano:'7º ano',
 mapa:[
 "###############",
 "#.............#",
 "#...vvvvvvvvv.#",
 "#.P.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.o.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.S.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.............#",
 "###############"],
 plano:{c0:8,r0:5,xmin:-4,xmax:4,ymin:-3,ymax:3,titulo:"SAÍDA: C', o simétrico de C pela origem",
  variantes:[{pts:{A:[1,1],B:[3,1],C:[1,3]},poli:['A','B','C'],origem:1,alvo:[-1,-3]},
   {pts:{A:[2,1],B:[4,2],C:[2,3]},poli:['A','B','C'],origem:1,alvo:[-2,-3]},
   {pts:{A:[1,2],B:[3,3],C:[4,1]},poli:['A','B','C'],origem:1,alvo:[-4,-1]},
   {pts:{A:[-1,1],B:[-3,1],C:[-2,3]},poli:['A','B','C'],origem:1,alvo:[2,-3]}]},
 liga:{},estrelas:{tipo:'portais'},
 fala:['O triângulo ABC vai dar meia-volta em torno da origem, o ponto (0, 0).','A saída é onde o vértice C vai parar.'],
 ajuda:`<p>A <b>simetria pela origem</b> é como girar a figura meia-volta em torno do ponto (0, 0).</p>
  <p>Os <b>dois números trocam de sinal</b>.</p>
  <div class="ex">C(2, 3) vira <b>C'(−2, −3)</b>. E (−4, 1) vira (4, −1).</div>`,
 solucao:{portal:1}},

{id:'abi8',mundo:3,nome:'Translação',ano:'7º ano',
 mapa:[
 "###############",
 "#.............#",
 "#.............#",
 "#...vvvvvvvvv.#",
 "#.P.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.o.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.S.vvvvvvvvv.#",
 "#.............#",
 "###############"],
 plano:{c0:4,r0:8,xmin:0,xmax:8,ymin:0,ymax:5,titulo:"SAÍDA: C', no triângulo A'B'C'",
  variantes:[{pts:{A:[1,1],B:[3,1],C:[1,3],"A'":[5,2]},poli:['A','B','C'],seta:[['A',"A'"]],alvo:[5,4]},
   {pts:{A:[0,2],B:[2,2],C:[2,4],"A'":[5,0]},poli:['A','B','C'],seta:[['A',"A'"]],alvo:[7,2]},
   {pts:{A:[1,0],B:[3,2],C:[1,2],"A'":[4,3]},poli:['A','B','C'],seta:[['A',"A'"]],alvo:[4,5]},
   {pts:{A:[0,0],B:[2,1],C:[1,3],"A'":[6,1]},poli:['A','B','C'],seta:[['A',"A'"]],alvo:[7,4]}]},
 liga:{},estrelas:{tipo:'portais'},
 fala:["O triângulo ABC escorregou pelo plano até virar A'B'C'. Só sobrou a seta que mostra para onde o A foi.",'Na translação, todos os pontos andam igual.'],
 ajuda:`<p>Na <b>translação</b>, a figura desliza sem girar: <b>todos os pontos andam o mesmo tanto</b>.</p>
  <div class="ex">Se A(1, 1) foi para A'(4, 3), o A andou +3 no x e +2 no y. Então C(2, 2) vai para (2 + 3, 2 + 2) = <b>C'(5, 4)</b>.</div>`,
 solucao:{portal:1}},

{id:'abi9',mundo:3,nome:'Ampliação',ano:'7º ano',
 mapa:[
 "###############",
 "#.............#",
 "#.............#",
 "#...vvvvvvvvv.#",
 "#.P.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.o.vvvvvvvvv.#",
 "#...vvvvvvvvv.#",
 "#.S.vvvvvvvvv.#",
 "#.............#",
 "###############"],
 plano:{c0:4,r0:8,xmin:0,xmax:8,ymin:0,ymax:5,titulo:'SAÍDA: o vértice do triângulo ampliado',
  variantes:[{pts:{A:[1,1],B:[3,1],C:[1,2]},poli:['A','B','C'],titulo:"SAÍDA: B', com as coordenadas de B × 2",alvo:[6,2]},
   {pts:{A:[1,1],B:[2,2],C:[4,1]},poli:['A','B','C'],titulo:"SAÍDA: C', com as coordenadas de C × 2",alvo:[8,2]},
   {pts:{A:[2,1],B:[1,2],C:[3,2]},poli:['A','B','C'],titulo:"SAÍDA: C', com as coordenadas de C × 2",alvo:[6,4]},
   {pts:{A:[1,1],B:[4,1],C:[2,2]},poli:['A','B','C'],titulo:"SAÍDA: C', com as coordenadas de C × 2",alvo:[4,4]}]},
 liga:{},estrelas:{tipo:'portais'},
 fala:['Vamos ampliar o triângulo. Para isso, multiplique as coordenadas por 2.','O título no plano diz qual vértice é a saída.'],
 ajuda:`<p>Multiplicar <b>as duas coordenadas por 2</b> amplia a figura: ela fica com o dobro do tamanho e a mesma forma.</p>
  <div class="ex">B(3, 1) × 2 = <b>B'(6, 2)</b>. Cada vértice se afasta do zero o dobro.</div>`,
 solucao:{portal:1}},

{id:'abi10',mundo:3,nome:'O grande abismo',ano:'7º ano',
 mapa:[
 "####r#############",
 "#P#..............#",
 "#G.....vvvvvvvvv.#",
 "#......vvvvvvvvv.#",
 "#.o....vvvvvvvvv.#",
 "#......vvvvvvvvv.#",
 "e...1..vvvvvvvvv.#",
 "#......vvvvvvvvv.#",
 "#.S....vvvvvvvvv.#",
 "#..m.............#",
 "##################"],
 itens:{m:{tipo:'espelho',yaw:0}},bases:{'1':{letra:'A'}},
 laser:{emissores:[{c:0,r:6,dir:0}],receptores:[{c:4,r:0}]},
 plano:{c0:11,r0:5,xmin:-4,xmax:4,ymin:-3,ymax:3,titulo:'SAÍDA: o ponto final do caminho de P',
  variantes:[{pts:{P:[2,3]},titulo:'SAÍDA: P vai pelo espelho do eixo y e depois desce 4',alvo:[-2,-1]},
   {pts:{P:[3,1]},titulo:'SAÍDA: P vai pelo espelho do eixo x e depois anda 2 para a esquerda',alvo:[1,-1]},
   {pts:{P:[-3,2]},titulo:'SAÍDA: P dá meia-volta pela origem e depois sobe 1',alvo:[3,-1]},
   {pts:{P:[1,-2]},titulo:'SAÍDA: P vai pelo espelho do eixo y e depois sobe 4',alvo:[-1,2]}]},
 liga:{G:['rec']},estrelas:{tipo:'portais'},
 fala:['Teste final do Abismo. O terminal está trancado, e quem tem a chave é um laser.','Depois, o ponto P faz duas viagens seguidas. Siga o caminho dele, uma etapa de cada vez.'],
 ajuda:`<p>Primeiro, abra o portão: leve o raio até o receptor com o espelho.</p>
  <p>Depois, siga o ponto P em <b>duas etapas</b>, escrevendo a coordenada depois de cada uma.</p>
  <div class="ex">P(1, 2) pelo espelho do eixo y: (−1, 2). Depois desce 3: (−1, 2 − 3) = <b>(−1, −1)</b>.</div>`,
 solucao:{mover:[['m',4,6]],yaw:{m:45},portal:1}},
];
