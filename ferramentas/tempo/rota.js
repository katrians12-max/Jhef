// Fases de setas construídas de trás para frente: um caminho com K curvas (casas vazias O nas curvas),
// pedras e casas-isca fora do caminho; fica só o que o verificador confirma (par alto, poucos planos).
const {resolve,contaPlanos}=require(require('path').join(__dirname,'../teste/tempo_resolve.js'));
const M=require(require('path').join(__dirname,'../../fonte/menu/tempo-motor.js'));
let seed=+process.argv[2]||5;const rnd=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return ((seed>>>0)%1e6)/1e6};
const K=+process.argv[3]||4,N=+process.argv[4]||400,H=+process.argv[5]||6,W=+process.argv[6]||7;
const cnt={a:0,b:0,c:0,d:0};const DR=[-1,0,1,0],DC=[0,1,0,-1];const out=[];
for(let it=0;it<N;it++){
 const g=Array.from({length:H},()=>Array(W).fill('.'));
 // caminho
 let r=0,c=0,d=1;const path=new Set(['0,0']);const curvas=[];let ok=true;
 for(let k=0;k<=K;k++){const len=1+Math.floor(rnd()*4);for(let i=0;i<len;i++){const nr=r+DR[d],nc=c+DC[d];if(nr<0||nc<0||nr>=H||nc>=W||path.has(nr+','+nc)){ok=false;break;}r=nr;c=nc;path.add(r+','+c);}
  if(!ok)break;if(k<K){curvas.push([r,c]);const nd=rnd()<.5?(d+1)%4:(d+3)%4;d=nd;}}
 if(!ok||curvas.length<K){cnt.a++;continue;}
 g[0][0]='A';g[r][c]='a';for(const [cr,cc] of curvas)g[cr][cc]='O';
 // pedras e iscas
 for(let rr=0;rr<H;rr++)for(let cc=0;cc<W;cc++){if(path.has(rr+','+cc))continue;const x=rnd();if(x<.28)g[rr][cc]='#';else if(x<.33)g[rr][cc]=' ';else if(x<.40)g[rr][cc]='O';else if(x<.43)g[rr][cc]='^>v<'[Math.floor(rnd()*4)];}
 const F={id:'x',nome:'x',mapa:g.map(l=>l.join('')),bips:{A:{d:'>'}},T:28};
 let P;try{P=M.prepara(F);}catch(e){continue}
 if(P.setas.length>8){cnt.b++;continue;}if(M.simula(P,[]).fim>=0){cnt.c++;continue;}
 const res=resolve(F);if(!res||res.toques<K-1){cnt.d++;continue;}
 const pl=contaPlanos(Object.assign({},F,{T:res.fim+3}),res.toques);if(pl>2)continue;
 out.push({mapa:F.mapa,bips:F.bips,par:res.toques,fim:res.fim,pl,sol:res.ev.map(e=>[e.t,e.s,e.d])});
}
for(const o of out)console.log(JSON.stringify(o));console.error(out.length,"achadas",JSON.stringify(cnt));
