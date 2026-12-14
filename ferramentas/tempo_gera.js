/* Gerador de candidatas para o Bipuzzle Linha do Tempo.
   Monta labirintos pequenos (corredores entre nós), põe setas nos
   cruzamentos, contas e portas nos corredores, e guarda só as fases
   que o verificador resolve e que NÃO se resolvem sozinhas.
   Uso: node ferramentas/tempo_gera.js <mundo> <quantas> [semente]
   As escolhidas são copiadas à mão para fonte/menu/tempo-fases.js. */
const path=require('path');
const M=require(path.join(__dirname,'../fonte/menu/tempo-motor.js'));
const {resolve}=require(path.join(__dirname,'teste/tempo_resolve.js'));
let seed=+(process.argv[4]||1);const rnd=()=>{seed=(seed*1103515245+12345)%2147483648;return seed/2147483648};
const ri=(a,b)=>a+Math.floor(rnd()*(b-a+1)),pick=a=>a[Math.floor(rnd()*a.length)];
const DIRCH='NESW',FIXCH='^>v<';

function labirinto(nw,nh,extra){
 /* nós em (2i,2j); árvore aleatória + algumas ligações extras */
 const W=nw*2-1,H=nh*2-1;const g=Array.from({length:H},()=>Array(W).fill(' '));
 const vis=new Set(),pilha=[[0,0]];vis.add('0,0');g[0][0]='.';
 const viz=(i,j)=>[[i+1,j],[i-1,j],[i,j+1],[i,j-1]].filter(([a,b])=>a>=0&&b>=0&&a<nw&&b<nh);
 while(pilha.length){const [i,j]=pilha[pilha.length-1];const nv=viz(i,j).filter(([a,b])=>!vis.has(a+','+b));
  if(!nv.length){pilha.pop();continue;}const [a,b]=pick(nv);vis.add(a+','+b);g[b*2][a*2]='.';g[j+b][i+a]='.';pilha.push([a,b]);}
 for(let k=0;k<extra;k++){const i=ri(0,nw-1),j=ri(0,nh-1);const [a,b]=pick(viz(i,j));g[j+b][i+a]='.';}
 /* tira alguns nós de canto para não ficar tudo quadrado */
 return g;
}
const grau=(g,r,c)=>[[r-1,c],[r+1,c],[r,c-1],[r,c+1]].filter(([a,b])=>g[a]&&g[a][b]&&g[a][b]!==' ').length;

function gera(cfg){
 const g=labirinto(cfg.nw,cfg.nh,cfg.extra);const H=g.length,W=g[0].length;
 const nos=[];for(let r=0;r<H;r+=2)for(let c=0;c<W;c+=2)if(g[r][c]!==' ')nos.push([r,c]);
 const pontas=nos.filter(([r,c])=>grau(g,r,c)===1),cruz=nos.filter(([r,c])=>grau(g,r,c)>=3);
 if(pontas.length<cfg.bips*2||cruz.length<cfg.setas)return null;
 const usa=new Set();const k=(r,c)=>r+','+c;
 const bips={},letras='ABC',saidas='abc';
 const pts=pontas.slice().sort(()=>rnd()-.5);
 for(let i=0;i<cfg.bips;i++){const [r,c]=pts[i*2];const [er,ec]=pts[i*2+1];
  const d=[[-1,0],[0,1],[1,0],[0,-1]].findIndex(([dr,dc])=>g[r+dr]&&g[r+dr][c+dc]&&g[r+dr][c+dc]!==' ');
  g[r][c]=letras[i];g[er][ec]=saidas[i];usa.add(k(r,c));usa.add(k(er,ec));bips[letras[i]]={d,v:cfg.v0?ri(cfg.v0[0],cfg.v0[1]):0};}
 const cz=cruz.filter(([r,c])=>!usa.has(k(r,c))).sort(()=>rnd()-.5);
 for(let i=0;i<cfg.setas&&i<cz.length;i++){const [r,c]=cz[i];g[r][c]=pick(DIRCH);usa.add(k(r,c));}
 for(let i=0;i<(cfg.fixas||0)&&cfg.setas+i<cz.length;i++){const [r,c]=cz[cfg.setas+i];g[r][c]=pick(FIXCH);usa.add(k(r,c));}
 /* corredores (casas entre nós) */
 const corr=[];for(let r=0;r<H;r++)for(let c=0;c<W;c++)if(g[r][c]==='.'&&(r%2||c%2))corr.push([r,c]);
 corr.sort(()=>rnd()-.5);
 const kk={};let li=0;const KEYS='defghijklmnopqrstuwxyz0123456789';
 for(let i=0;i<(cfg.ops||[]).length&&corr.length;i++){const [r,c]=corr.pop();const ch=KEYS[li++];g[r][c]=ch;kk[ch]=cfg.ops[i];}
 for(let i=0;i<(cfg.portas||[]).length&&corr.length;i++){const [r,c]=corr.pop();const ch=KEYS[li++];g[r][c]=ch;kk[ch]=cfg.portas[i];}
 const mapa=g.map(l=>l.join('').replace(/\s+$/,''));
 return {mapa,bips,k:kk};
}

function avalia(F,cfg){
 const P=M.prepara(Object.assign({},F,{T:cfg.Tmax}));
 if(M.simula(P,[]).fim>=0)return null;
 const r=resolve(F,cfg.Tmax);if(!r)return null;
 /* precisa de tempo? (resolve com todos os giros no turno 0?) */
 const est=r.ev.map(e=>({t:0,s:e.s,d:e.d}));const porSeta={};for(const e of r.ev)porSeta[e.s]=(porSeta[e.s]||0)+1;
 const tempo=Object.values(porSeta).some(n=>n>1)?1:0;
 const sim=M.simula(P,r.ev);let bate=0;for(const e of sim.estados.slice(0,r.fim+1))for(const b of e)if(b.ev==='bate')bate++;
 return {par:r.toques,fim:r.fim,tempo,bate,sol:r.ev.map(e=>[e.t,e.s,e.d])};
}

const MUNDOS={
 1:()=>({nw:ri(3,5),nh:ri(2,4),extra:ri(0,3),bips:1,setas:ri(2,5),fixas:ri(0,1),Tmax:30}),
 2:()=>({nw:ri(3,5),nh:ri(2,4),extra:ri(1,3),bips:1,setas:ri(1,3),v0:[0,3],Tmax:30,
  ops:Array.from({length:ri(2,4)},()=>pick(['+1','+2','+3','+4','+5','-1','-2','-3'])),portas:rnd()<.4?['='+ri(4,9)]:[],alvo:1}),
 3:()=>({nw:ri(3,5),nh:ri(2,4),extra:ri(1,3),bips:1,setas:ri(1,3),v0:[1,6],Tmax:30,
  ops:Array.from({length:ri(2,4)},()=>pick(['x2','x3','/2','/3','+1','+3','-1','x2'])),portas:rnd()<.6?[pick(['par','impar','m3','m4','>10','>20'])]:[],alvo:1}),
 4:()=>({nw:ri(3,5),nh:ri(3,4),extra:ri(1,4),bips:rnd()<.15?3:2,setas:ri(2,4),Tmax:32,ops:[],portas:[]}),
};

const mundo=+process.argv[2]||1,quantas=+process.argv[3]||10;const achadas=[];let tent=0;
while(achadas.length<quantas&&tent<4000){tent++;
 const cfg=MUNDOS[mundo]();const F0=gera(cfg);if(!F0)continue;
 let F=Object.assign({id:'g',nome:'g'},F0);
 if(cfg.alvo){
  /* escolhe o número da saída: precisa de pelo menos um giro a mais que o caminho "sem conta" */
  const semC=resolve(F,cfg.Tmax);if(!semC)continue;
  const P=M.prepara(Object.assign({},F,{T:cfg.Tmax}));const s=M.simula(P,semC.ev);const vFim=s.estados[s.fim].find(b=>b.id==='A').v;
  let melhor=null;
  for(let alvo=-6;alvo<=40;alvo++){if(alvo===vFim)continue;const G=Object.assign({},F,{saida:{a:'='+alvo}});
   const a=avalia(G,cfg);if(a&&(!melhor||a.par>melhor.a.par||(a.par===melhor.a.par&&a.tempo>melhor.a.tempo)))melhor={G,a};}
  if(!melhor)continue;F=melhor.G;const a=melhor.a;achadas.push({F,a});
 }else{const a=avalia(F,cfg);if(!a)continue;achadas.push({F,a});}
}
achadas.sort((x,y)=>(x.a.par*3+x.a.tempo*4+x.a.fim/8)-(y.a.par*3+y.a.tempo*4+y.a.fim/8));
for(const {F,a} of achadas){
 console.log(JSON.stringify({mapa:F.mapa,bips:F.bips,k:F.k,saida:F.saida,par:a.par,fim:a.fim,tempo:a.tempo,bate:a.bate,sol:a.sol}));
}
console.error(`${achadas.length} candidatas em ${tent} tentativas`);
