// Monta fonte/menu/tempo-fases.js a partir das candidatas escolhidas (rode dentro da pasta onde estão os .txt gerados).
// Depois: node ferramentas/teste/tempo_resolve.js --json e copie par/sol para o arquivo.
const fs=require('fs');const ex=require('./expr.js');
const rd=f=>fs.readFileSync(f,'utf8').trim().split('\n').filter(Boolean).map(JSON.parse);
const norm=r=>r.F?r:{F:{mapa:r.mapa,bips:r.bips,k:r.k,saida:r.saida},par:r.par,fim:r.fim,pl:r.pl,sol:r.sol};
const R=[...rd('r3.txt'),...rd('r4.txt'),...rd('r5.txt')].map(norm);
const area=x=>x.F.mapa.length*Math.max(...x.F.mapa.map(l=>l.length));
const usados=new Set();
function pegaSetas(par,n,comFixa){const c=R.filter(x=>x.par===par&&x.pl===1&&!usados.has(JSON.stringify(x.F.mapa))&&(comFixa==null||/[\^><v]/.test(x.F.mapa.join('').replace(/A/g,''))===comFixa)).sort((a,b)=>a.fim-b.fim||area(a)-area(b));
 const o=[];for(let i=0;i<c.length&&o.length<n;i+=Math.max(1,Math.floor(c.length/n))){o.push(c[i]);usados.add(JSON.stringify(c[i].F.mapa));}return o;}
const acha=(f,fn)=>{const L=rd(f).map(norm);const x=L.find(fn);if(!x)throw new Error('não achei em '+f);return x;};
const exprIs=(f,e,alvo)=>acha(f,r=>ex(r)===e&&(!alvo||r.F.saida.a==='='+alvo||r.F.saida.b==='='+alvo));
const exB=(f,e)=>acha(f,r=>ex(r).split(' | ')[1]===e);
const S=[];const add=(m,nome,ano,x,fala,extra)=>S.push(Object.assign({mundo:m,nome,ano,x,fala},extra||{}));
const P1={F:{mapa:["A..OO..","...#...","O..a#.O","...#...","...O..."],bips:{A:{d:1}}},par:1,fim:21,sol:[[18,2,1]]};
const P2={F:{mapa:["AOO....","..#^...",".O.. .#","..O.O#.",".#. .a."],bips:{A:{d:1}}},par:3,fim:11,sol:[[1,0,2],[3,2,1],[7,3,1]]};
// ---------- MUNDO 1 ----------
const s2=pegaSetas(2,3),s3=pegaSetas(3,3),s4=pegaSetas(4,2);
add(1,'Uma seta só','6º ano',P1,'As casas tracejadas recebem uma seta. Só <b>uma</b> delas leva o Bip até a saída. Agora a linha mostra só por onde ele <b>já passou</b>: imagine o resto antes de tocar ▶.');
add(1,'Duas setas','6º ano',s2[0],'Duas setas resolvem. Na parede, o Bip vira para a direita (se não der, para a esquerda). Desenhe o caminho na cabeça antes de testar.');
add(1,'Curva e contracurva','6º ano',s2[1],'Cada seta que você põe muda tudo o que vem depois. Pense na ordem: primeiro a seta mais perto do Bip.');
add(1,'Três setas, nenhuma sobra','6º ano',P2,'Agora são três setas, e o tempo é curto. Planeje a rota inteira antes de testar.');
add(1,'Setas cinzentas','6º ano',s2[2],'Setas cinzentas são fixas e mandam no Bip. Use as suas para fugir delas ou para aproveitá-las.');
add(1,'Atalho escondido','6º ano',s3[0],'Tem um caminho curto, mas ele não é o óbvio. O limite de turnos não deixa dar voltas.');
add(1,'Iscas','6º ano',s3[1],'Muitas casas vazias, mas a maioria é isca. Só três setas certas levam o Bip.');
add(1,'Labirinto da estação','6º ano',s3[2],'Três setas de novo, num labirinto maior. Conte os passos antes de tocar ▶.');
add(1,'Quatro curvas','6º ano',s4[0],'Quatro setas. Se travar, use ◀ para voltar turno a turno e ver onde o Bip se perde.');
add(1,'Prova: a rota completa','6º ano',s4[1]||s4[0],'A prova do mundo. Só existe um plano certo dentro do limite.');
// ---------- MUNDO 2 ----------
const V=rd('volta.txt').map(norm),EN=rd('entrada.txt').map(norm),SE=rd('serie.txt').map(norm),CS=rd('cruzsoma.txt').map(norm);
const P3={F:{mapa:[" vd<","A>.N.a"],bips:{A:{d:1,v:2}},k:{d:'+3'},saida:{a:'=11'}},par:1,fim:23,sol:[[21,0,-1]]};
const P4={F:{mapa:[" vd<","A>.N>.S.a","    ^e<"],bips:{A:{d:1,v:1}},k:{d:'+3',e:'+5'},saida:{a:'=20'}},par:2,fim:38,sol:[[21,0,-1],[36,1,-1]]};
add(2,'Quantas voltas?','6º ano',P3,'O Bip começa com 2 e a saída pede 11. Cada volta passa pelo +3. Quantas voltas ele precisa dar? Depois, descubra <b>em que turno</b> soltar o Bip.');
add(2,'Contagem regressiva','6º ano',V.find(r=>r.F.k.d==='-2'&&r.F.bips.A.v===20&&r.F.saida.a==='=14'),'Desta vez a volta tira 2. De 20 até 14: quantas voltas?');
add(2,'Primeiro o 5','6º ano',EN.find(r=>r.F.k.e==='+5'&&r.F.k.d==='+3'&&r.F.bips.A.v===0&&r.F.saida.a==='=14'),'Antes da volta, o Bip passa pelo +5 uma vez só. Faça a conta: 0 + 5 + 3 × ? = 14.');
add(2,'Abaixo de zero','6º ano',EN.find(r=>r.F.k.e==='-4'&&r.F.k.d==='+5'&&r.F.bips.A.v===3&&r.F.saida.a==='=9'),'3 − 4 dá um número negativo. Depois, cada volta soma 5. Quantas voltas até 9?');
add(2,'Duas voltas, uma conta','6º ano',P4,'Começa com 1 e precisa sair com 20. Uma volta soma 3, a outra soma 5. Monte a conta antes de mexer: 1 + 3 × ? + 5 × ? = 20.');
const se=(d,e,v,a)=>SE.find(r=>r.F.k.d===d&&r.F.k.e===e&&r.F.bips.A.v===v&&r.F.saida.a==='='+a);
add(2,'Três e cinco','6º ano',se('+3','+5',0,19)||SE[0],'Só existe um jeito de chegar no número com essas duas voltas dentro do tempo. Ache quantas voltas em cada uma.');
add(2,'Sobe e desce','6º ano',exprIs('cruzsoma.txt','0 + 7 + 7 + 7 − 2 − 2'),'A seta do meio escolhe: em cima soma, embaixo tira. Quantas de cada?');
add(2,'Seis e quatro','6º ano',exprIs('cruzsoma.txt','0 + 6 + 6 + 6 − 4 − 4'),'Some 6 e tire 4 até dar exatamente o número da saída. Escreva a conta antes.');
add(2,'Porta ímpar','6º ano',acha('cruzsoma.txt',r=>ex(r)==='0 + 5 + 5 + 5 − 3 − 3'&&r.F.k.f==='impar'),'Antes da saída tem uma porta que só abre para número <b>ímpar</b>.');
add(2,'Prova: a usina','6º ano',exprIs('cruzsoma.txt','10 + 7 + 7 + 7 − 2 − 2'),'A prova do mundo: subir, descer e chegar no número exato dentro do tempo.');
// ---------- MUNDO 3 ----------
const P5={F:{mapa:[" vd<","A>.N.a"," ^e<"],bips:{A:{d:1,v:1}},k:{d:'x2',e:'+3'},saida:{a:'=22'}},par:5,fim:29,sol:[[3,0,2],[9,0,0],[15,0,2],[21,0,0],[27,0,-1]]};
add(3,'Vezes três','6º ano',exprIs('cruz.txt','(2 + 1 + 1) × 3','12'),'Em cima o Bip multiplica, embaixo soma. A seta do meio escolhe a próxima conta a cada volta. Quando vale a pena multiplicar?');
add(3,'Dobra, dobra','6º ano',exprIs('cruz.txt','(1 + 3 + 3) × 2 × 2','28'),'Some primeiro ou dobre primeiro? A ordem muda o resultado.');
add(3,'Menos antes de vezes','6º ano',exprIs('cruz.txt','(3 − 1) × 2 × 2 × 2','16'),'Tirar 1 antes de multiplicar dá outro número do que tirar depois. Planeje a ordem.');
add(3,'Mais um no fim','6º ano',exprIs('cruz.txt','(1 + 1) × 3 × 3 + 1','19'),'Agora a última conta também importa. Escreva a expressão inteira antes.');
add(3,'O 23','6º ano',exprIs('cruz.txt','(2 + 3) × 2 × 2 + 3','23'),'Começa com 2 e precisa de 23. Quatro mudanças de seta, na hora certa.');
add(3,'Porta par','7º ano',acha('cruzporta.txt',r=>ex(r)==='(1 × 2 + 5) × 2 × 2'&&r.F.k.f==='par'),'Antes da saída tem uma porta que só deixa passar número <b>par</b>.');
add(3,'A ordem das contas','7º ano',P5,'Começa com 1 e precisa de 22. Qual a ordem das contas? Escreva com parênteses antes de mexer.');
add(3,'Tira dois','7º ano',exprIs('cruz.txt','((2 × 3 − 2) × 3 − 2) × 3','30'),'Vezes 3 e menos 2, em sequência. Cada volta muda o número de um jeito diferente.');
add(3,'Expressão longa','7º ano',exprIs('cruz.txt','((1 + 1) × 3 + 1) × 3 + 1','22'),'Seis giros. Trabalhe de trás para a frente: que número tinha antes do último +1?');
add(3,'Prova: a fábrica','7º ano',exprIs('cruz.txt','(((2 + 1) × 2 + 1) × 2 + 1) × 2','30'),'A prova do mundo: dica de professor, comece pelo fim e desfaça as contas (÷2, −1…).');
// ---------- MUNDO 4 ----------
const FI=rd('fila.txt').map(norm);const fi=(a,b)=>FI.find(r=>r.F.saida.a==='='+a&&r.F.saida.b==='='+b);
const P6={F:{mapa:["       >v  ","b.Bd.e..N.Aa"],bips:{A:{d:3},B:{d:1,v:1}},k:{d:'x2',e:'+3'},saida:{b:'=10'}},par:1,fim:9,sol:[[2,0,-1]]};
add(4,'Trombada','7º ano',exB('encontro.txt','2 + 3 + 2 + 3'),'O Bip azul só volta para casa se trombar com o amarelo. Na trombada, os dois voltam para trás. Solte o amarelo na hora certa.');
add(4,'Encontro marcado','7º ano',P6,'O azul precisa chegar em casa com 10. Onde os dois têm que se encontrar?');
add(4,'Ida e volta','7º ano',exB('encontro.txt','(1 + 4) × 2 + 4'),'Na volta, o azul passa de novo pelas mesmas contas, na ordem contrária.');
add(4,'Esperar a vez','7º ano',exB('encontro.txt','1 + 3 + 2 + 2 + 3 + 3'),'O amarelo precisa esperar dando voltas. Quantas, para o azul chegar com o número certo?');
add(4,'Esperar dobrando','7º ano',exB('encontro.txt','(1 × 2 + 3 + 3) × 2 × 2'),'O amarelo segura o azul até a hora certa. O azul precisa chegar com um número grande.');
add(4,'Fila no cruzamento','7º ano',fi(5,7),'Os dois Bips passam pela mesma seta, um logo atrás do outro. Cada um precisa sair com o seu número.');
add(4,'Um sobe, outro desce','7º ano',fi(8,10),'A seta precisa mandar cada Bip para um lado. Gire no turno exato em que cada um pisa nela.');
add(4,'Contas diferentes','7º ano',fi(5,10),'O amarelo precisa de 1 × 2 + 3 e o azul de (2 + 3) × 2. A mesma seta faz as duas contas.');
add(4,'Duas expressões','7º ano',fi(14,10),'Escreva a expressão de cada Bip antes de girar qualquer coisa.');
add(4,'Prova: a ponte','7º ano',fi(5,16),'A prova final: dois Bips, uma seta, duas expressões diferentes.');
// ---------- saída ----------
const DIR='^>v<';
let txt=`/* =====================================================================
   BIPUZZLE · LINHA DO TEMPO · FASES (dez/2026, versão exigente)
   Regras e legenda do mapa: veja tempo-motor.js. O = casa de seta vazia.
   Cada fase gira em torno de uma ideia: planejar a rota inteira (mundo 1),
   montar a conta com voltas (mundo 2), a ordem das operações (mundo 3) e
   coordenar dois Bips (mundo 4). Todas conferidas por
   node ferramentas/teste/tempo_resolve.js: "par" = menor número de giros e,
   dentro do limite de turnos T, quase sempre só existe um plano certo.
   max = limite de giros (par + 2). sol = solução de referência.
   ===================================================================== */
const TEMPO_MUNDOS=[
 {n:1,nome:'Estação das Setas',sub:'planejar a rota inteira',area:'Lógica e planejamento',cor:'#5ef0e0',num:false},
 {n:2,nome:'Usina das Somas',sub:'voltas que somam e tiram',area:'Adição, subtração e equações',cor:'#f2c230',num:true},
 {n:3,nome:'Fábrica das Contas',sub:'a ordem das operações',area:'Expressões numéricas',cor:'#ff8a3d',num:true},
 {n:4,nome:'Ponte dos Gêmeos',sub:'dois Bips, uma seta',area:'Expressões e planejamento',cor:'#ff4fd8',num:true},
];
const TEMPO_FASES=[
`;
const cont={};
for(const f of S){if(!f.x)throw new Error('faltou: '+f.nome);const F=f.x.F;cont[f.mundo]=(cont[f.mundo]||0)+1;const id='q'+f.mundo+'_'+cont[f.mundo];
 const bips='{'+Object.entries(F.bips).map(([k,b])=>`${k}:{d:'${typeof b.d==='string'?b.d:DIR[b.d]}'${b.v?`,v:${b.v}`:''}}`).join(',')+'}';
 const k=F.k&&Object.keys(F.k).length?',k:{'+Object.entries(F.k).map(([a,b])=>`${a}:'${b}'`).join(',')+'}':'';
 const sd=F.saida&&Object.keys(F.saida).length?',saida:{'+Object.entries(F.saida).map(([a,b])=>`${a}:'${b}'`).join(',')+'}':'';
 if(cont[f.mundo]===1)txt+=`/* ============================ MUNDO ${f.mundo} ============================ */\n`;
 txt+=`{id:'${id}',mundo:${f.mundo},nome:'${f.nome}',ano:'${f.ano}',\n mapa:[\n${F.mapa.map(l=>' "'+l.replace(/\s+$/,'')+'"').join(',\n')}],\n bips:${bips}${k}${sd},T:${f.x.fim+4},\n fala:'${f.fala}'},\n`;}
txt+='];\n';fs.writeFileSync(require('path').join(__dirname,'../../fonte/menu/tempo-fases.js'),txt);console.log(S.length,'fases',JSON.stringify(cont));
