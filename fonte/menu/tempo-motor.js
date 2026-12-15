/* =====================================================================
   BIPUZZLE · LINHA DO TEMPO · MOTOR (sem tela: só regras)
   O mesmo arquivo roda no jogo e no verificador de fases (node).

   REGRAS
   - Cada Bip anda sozinho uma casa por turno.
   - Em cima de uma seta, ele sai na direção da seta.
   - Na frente bloqueada (sem chão, pedra, porta fechada), ele tenta virar
     para a direita; se não der, para a esquerda; se não der, volta.
   - Dois Bips que vão para a mesma casa, ou que trocariam de lugar,
     batem e os dois voltam (ficam na casa e invertem a direção).
   - Casa de conta (+3, −2, ×2, ÷3) muda o número do Bip quando ele entra.
     A casa ÷ só deixa passar se a divisão for exata.
   - Porta (=7, par, ímpar, m3, >20, <0) só deixa passar se o número
     do Bip combinar.
   - Saída da cor do Bip: ele entra e está salvo (se a saída pedir um
     número, só entra com o número certo). Saída de outra cor é chão.
   - O jogador escolhe a direção das setas giratórias (ou deixa a casa O vazia:
     o Bip passa reto). Cada giro fica gravado
     no turno em que foi feito; voltar no tempo e girar apaga os giros
     posteriores daquela seta.

   MAPA: ' ' vazio · '.' chão · '#' pedra · A B C início dos Bips
   a b c saídas · ^ > v < setas fixas · N E S W setas giratórias · O casa de seta vazia
   0-9 e letras minúsculas (menos a b c v) = casas descritas em "k"
   ===================================================================== */
(function(raiz){
"use strict";
const DR=[-1,0,1,0],DC=[0,1,0,-1];
const SETA_FIXA={'^':0,'>':1,'v':2,'<':3},SETA_GIRA={N:0,E:1,S:2,W:3,O:-1};
const CORES=['A','B','C'];

/* lê um texto de casa: conta ou porta */
function leCasa(s){
 s=String(s).trim();let m;
 if((m=s.match(/^([+\-x\/])\s*(-?\d+)$/)))return {t:'op',op:m[1],n:+m[2],txt:({'+':'+','-':'−','x':'×','/':'÷'})[m[1]]+m[2]};
 if((m=s.match(/^=\s*(-?\d+)$/)))return {t:'porta',ok:v=>v===+m[1],txt:'= '+m[1],n:+m[1]};
 if((m=s.match(/^>\s*(-?\d+)$/)))return {t:'porta',ok:v=>v>+m[1],txt:'> '+m[1]};
 if((m=s.match(/^<\s*(-?\d+)$/)))return {t:'porta',ok:v=>v<+m[1],txt:'< '+m[1]};
 if((m=s.match(/^m(\d+)$/)))return {t:'porta',ok:v=>v%+m[1]===0,txt:'mult. '+m[1],m:+m[1]};
 if(s==='par')return {t:'porta',ok:v=>v%2===0,txt:'par'};
 if(s==='impar')return {t:'porta',ok:v=>Math.abs(v%2)===1,txt:'ímpar'};
 throw new Error('casa desconhecida: '+s);
}
function aplica(c,v){
 if(c.op==='+')return v+c.n;if(c.op==='-')return v-c.n;if(c.op==='x')return v*c.n;return v/c.n;}

/* prepara a fase */
function prepara(F){
 const H=F.mapa.length,W=Math.max(...F.mapa.map(l=>l.length));
 const cel=[],bips=[],setas=[],saidas={};
 for(let r=0;r<H;r++){const lin=[];for(let c=0;c<W;c++){
  const ch=F.mapa[r][c]||' ';let o={t:'chao'};
  if(ch===' ')o={t:'vazio'};else if(ch==='#')o={t:'pedra'};else if(ch==='.')o={t:'chao'};
  else if(CORES.includes(ch)){const def=(F.bips&&F.bips[ch])||{};
   bips.push({id:ch,cor:CORES.indexOf(ch),r,c,d:def.d!=null?(typeof def.d==='string'?SETA_FIXA[def.d]:def.d):1,v:def.v||0});}
  else if('abc'.includes(ch)){const cond=F.saida&&F.saida[ch]?leCasa(F.saida[ch]):null;o={t:'saida',cor:'abc'.indexOf(ch),cond};saidas[ch]=[r,c];}
  else if(ch in SETA_FIXA)o={t:'seta',fixa:true,d:SETA_FIXA[ch]};
  else if(ch in SETA_GIRA){o={t:'seta',fixa:false,d:SETA_GIRA[ch],i:setas.length};setas.push({r,c,d0:SETA_GIRA[ch]});}
  else if(F.k&&F.k[ch]!=null){o=leCasa(F.k[ch]);}
  else throw new Error(F.id+': símbolo sem significado "'+ch+'"');
  lin.push(o);}cel.push(lin);}
 bips.sort((a,b)=>a.cor-b.cor);
 return {F,W,H,cel,bips,setas,saidas,T:F.T||40};
}

/* direção de cada seta giratória num turno, dada a lista de giros {t,s,d} */
function dirSeta(P,ev,s,t){let d=P.setas[s].d0,tt=-1;for(const e of ev)if(e.s===s&&e.t<=t&&e.t>=tt){d=e.d;tt=e.t;}return d;}

function livre(P,b,r,c){
 if(r<0||c<0||r>=P.H||c>=P.W)return false;const o=P.cel[r][c];
 if(o.t==='vazio'||o.t==='pedra')return false;
 if(o.t==='porta')return o.ok(b.v);
 if(o.t==='op'&&o.op==='/')return b.v%o.n===0;
 if(o.t==='saida'&&o.cor===b.cor&&o.cond)return o.cond.ok(b.v);
 return true;
}

/* um turno. dirs(i) = direção da seta giratória i neste turno */
function passo(P,est,dirs){
 const bs=est.map(b=>Object.assign({},b,{ev:null}));
 const ativos=bs.filter(b=>!b.salvo);
 for(const b of ativos){
  const o=P.cel[b.r][b.c];let d=b.d;
  if(o.t==='seta'){const sd=o.fixa?o.d:dirs(o.i);if(sd>=0)d=sd;}
  let m=-1;for(const k of [0,1,3,2]){const dd=(d+k)%4;if(livre(P,b,b.r+DR[dd],b.c+DC[dd])){m=dd;break;}}
  if(m<0){b.d=d;b.tr=b.r;b.tc=b.c;b.mv=false;}
  else{b.d=m;b.tr=b.r+DR[m];b.tc=b.c+DC[m];b.mv=true;if(m!==d)b.vira=1;}
 }
 /* batidas */
 const bate=b=>{b.mv=false;b.tr=b.r;b.tc=b.c;b.d=(b.d+2)%4;b.ev='bate';};
 let mudou=true,guarda=0;
 while(mudou&&guarda++<20){mudou=false;
  for(let i=0;i<ativos.length;i++)for(let j=i+1;j<ativos.length;j++){const a=ativos[i],b=ativos[j];
   if(!a.mv&&!b.mv)continue;
   const mesma=a.tr===b.tr&&a.tc===b.tc;
   const troca=a.mv&&b.mv&&a.tr===b.r&&a.tc===b.c&&b.tr===a.r&&b.tc===a.c;
   if(mesma||troca){if(a.mv)bate(a);if(b.mv)bate(b);mudou=true;}}
 }
 for(const b of ativos){
  delete b.vira;
  if(!b.mv){delete b.mv;delete b.tr;delete b.tc;continue;}
  b.r=b.tr;b.c=b.tc;delete b.mv;delete b.tr;delete b.tc;
  const o=P.cel[b.r][b.c];
  if(o.t==='op'){const v0=b.v;b.v=aplica(o,b.v);b.ev={op:o,de:v0};}
  if(o.t==='porta')b.ev={porta:o};
  if(o.t==='saida'&&o.cor===b.cor){b.salvo=true;b.ev={salvo:1};}
 }
 return bs;
}

/* simula a fase inteira: estados[0..T]; fim = turno em que todos se salvaram (ou -1) */
function simula(P,ev){
 ev=ev||[];
 let est=P.bips.map(b=>({id:b.id,cor:b.cor,r:b.r,c:b.c,d:b.d,v:b.v,salvo:false}));
 const estados=[est],setasT=[P.setas.map((s,i)=>dirSeta(P,ev,i,0))];let fim=est.every(b=>b.salvo)?0:-1;
 for(let t=0;t<P.T;t++){
  const ds=P.setas.map((s,i)=>dirSeta(P,ev,i,t));
  est=passo(P,est,i=>ds[i]);estados.push(est);setasT.push(P.setas.map((s,i)=>dirSeta(P,ev,i,t+1)));
  if(fim<0&&est.every(b=>b.salvo))fim=t+1;
 }
 return {estados,setasT,fim};
}

/* giro do jogador: a seta s passa a apontar para d a partir do turno t
   (apaga os giros posteriores daquela seta). Devolve a nova lista. */
function gira(P,ev,s,t,d){
 const fica=ev.filter(e=>!(e.s===s&&e.t>=t));
 if(d===dirSeta(P,fica,s,t))return fica;
 fica.push({t,s,d});fica.sort((a,b)=>a.t-b.t||a.s-b.s);return fica;
}
/* quantos giros a solução usa (cada mudança de direção conta 1) */
function toques(P,ev){return ev.length;}

const API={prepara,simula,gira,toques,dirSeta,passo,leCasa,DR,DC};
if(typeof module!=='undefined'&&module.exports)module.exports=API;else raiz.TEMPO=API;
})(this);
