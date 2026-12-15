/* =====================================================================
   BIPUZZLE · LINHA DO TEMPO · FASES (PROTÓTIPO, dez/2026)
   Regras e legenda do mapa: veja tempo-motor.js. O = casa de seta vazia.
   Cada fase: id, mundo, nome, ano, mapa, bips {A:{d:'>',v:0}}, k (casas),
   saida (número que a saída pede), T (limite de turnos), par (giros para
   3 estrelas), max (limite de giros; padrão par+2), sol (solução de
   referência: [turno, seta, direção; -1 = sem seta]), fala (missão).
   Conferidas por: node ferramentas/teste/tempo_resolve.js
   ===================================================================== */
const TEMPO_MUNDOS=[
 {n:1,nome:'Protótipo',sub:'6 fases para testar o jeito novo',area:'Setas, voltas e contas',cor:'#5ef0e0',num:true},
];
const TEMPO_FASES=[
{id:'p1',mundo:1,nome:'Uma seta só',ano:'6º ano',num:false,
 mapa:[
 "A..OO..",
 "...#...",
 "O..a#.O",
 "...#...",
 "...O..."],
 bips:{A:{d:'>'}},T:24,par:1,sol:[[18,2,1]],
 fala:'As casas tracejadas recebem uma seta. Só <b>uma</b> delas leva o Bip até a saída. Pense no caminho dele antes de tocar ▶: agora a linha mostra só por onde ele <b>já passou</b>.'},

{id:'p2',mundo:1,nome:'Três setas, nenhuma sobra',ano:'6º ano',num:false,
 mapa:[
 "AOO....",
 "..#^...",
 ".O.. .#",
 "..O.O#.",
 ".#. .a."],
 bips:{A:{d:'>'}},T:15,par:3,sol:[[1,0,2],[3,2,1],[7,3,1]],
 fala:'Agora são três setas, e o tempo é curto. Na parede o Bip vira para a direita (se não der, para a esquerda). Planeje a rota inteira antes de testar.'},

{id:'p3',mundo:1,nome:'Quantas voltas?',ano:'6º ano',
 mapa:[
 " vd<",
 "A>.N.a"],
 bips:{A:{d:'>',v:2}},k:{d:'+3'},saida:{a:'=11'},T:28,par:1,sol:[[21,0,-1]],
 fala:'O Bip começa com 2 e a saída pede 11. Cada volta passa pelo +3. Quantas voltas ele precisa dar? Depois, descubra <b>em que turno</b> mudar a seta para ele sair.'},

{id:'p4',mundo:1,nome:'Duas voltas, uma conta',ano:'6º ano',
 mapa:[
 " vd<",
 "A>.N>.S.a",
 "    ^e<"],
 bips:{A:{d:'>',v:1}},k:{d:'+3',e:'+5'},saida:{a:'=20'},T:44,par:2,sol:[[21,0,-1],[36,1,-1]],
 fala:'Começa com 1 e precisa sair com 20. Uma volta soma 3, a outra soma 5. Quantas voltas em cada uma? Monte a conta antes de mexer: 1 + 3 × ? + 5 × ? = 20.'},

{id:'p5',mundo:1,nome:'A ordem das contas',ano:'7º ano',
 mapa:[
 " vd<",
 "A>.N.a",
 " ^e<"],
 bips:{A:{d:'>',v:1}},k:{d:'x2',e:'+3'},saida:{a:'=22'},T:34,par:5,sol:[[3,0,2],[9,0,0],[15,0,2],[21,0,0],[27,0,-1]],
 fala:'Começa com 1 e precisa sair com 22. Em cima ele dobra (×2), embaixo soma 3. A seta do meio escolhe a próxima conta a cada volta. Escreva a expressão antes: em que ordem as contas chegam em 22?'},

{id:'p6',mundo:1,nome:'Encontro marcado',ano:'7º ano',
 mapa:[
 "       >v  ",
 "b.Bd.e..N.Aa"],
 bips:{A:{d:'<'},B:{d:'>',v:1}},k:{d:'x2',e:'+3'},saida:{b:'=10'},T:14,par:1,sol:[[2,0,-1]],
 fala:'O Bip azul só volta para casa se trombar com o amarelo. Ele precisa chegar em casa com 10. Onde os dois têm que se encontrar? Solte o amarelo na hora certa.'},
];
