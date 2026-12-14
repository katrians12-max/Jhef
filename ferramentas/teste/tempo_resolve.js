/* Verificador das fases do Bipuzzle Linha do Tempo.
   Para cada fase: acha a solução com MENOS toques nas setas (e, empatando,
   a que termina mais cedo), confere se ela cabe no limite de turnos T e
   se a fase NÃO se resolve sozinha (sem toques), salvo quando "livre:1".
   Uso: node ferramentas/teste/tempo_resolve.js [--json] [id...] */
const path=require('path'),fs=require('fs'),vm=require('vm');
const M=require(path.join(__dirname,'../../fonte/menu/tempo-motor.js'));
const src=fs.readFileSync(path.join(__dirname,'../../fonte/menu/tempo-fases.js'),'utf8');
const ctx={};vm.createContext(ctx);vm.runInContext(src+';this.FASES=TEMPO_FASES;this.MUNDOS=TEMPO_MUNDOS;',ctx);

function chave(est,ds){return est.map(b=>b.salvo?'s':b.r+','+b.c+','+b.d+','+b.v).join('|')+'#'+ds.join('')}

function resolve(F,Tmax){
 const P=M.prepara(Object.assign({},F,{T:Tmax||F.T||40}));
 const ini=P.bips.map(b=>({id:b.id,cor:b.cor,r:b.r,c:b.c,d:b.d,v:b.v,salvo:false}));
 const ds0=P.setas.map(s=>s.d0);
 /* fila por (toques, turno) */
 const filas=[];const push=(n)=>{(filas[n.custo]=filas[n.custo]||[]).push(n)};
 push({est:ini,ds:ds0,t:0,custo:0,ev:[]});
 const visto=new Set();
 for(let c=0;c<filas.length||c<60;c++){
  const q=filas[c];if(!q)continue;
  q.sort((a,b)=>a.t-b.t);
  for(let qi=0;qi<q.length;qi++){const n=q[qi];
   if(n.est.every(b=>b.salvo))return {toques:n.custo,fim:n.t,ev:n.ev};
   if(n.t>=P.T)continue;
   const k=chave(n.est,n.ds);if(visto.has(k))continue;visto.add(k);
   /* setas com Bip em cima neste turno: escolher a direção */
   const sob=[...new Set(n.est.filter(b=>!b.salvo).map(b=>{const o=P.cel[b.r][b.c];return o.t==='seta'&&!o.fixa?o.i:-1}).filter(i=>i>=0))];
   const combos=[[]];for(const s of sob){const nv=[];for(const cb of combos)for(let d=0;d<4;d++)nv.push(cb.concat([[s,d]]));combos.splice(0,combos.length,...nv);}
   for(const cb of combos){
    const ds=n.ds.slice();let custo=n.custo;const ev=n.ev.slice();
    for(const [s,d] of cb){if(d!==ds[s]){custo++;ds[s]=d;ev.push({t:n.t,s,d});}}
    const est=M.passo(P,n.est,i=>ds[i]).map(b=>({id:b.id,cor:b.cor,r:b.r,c:b.c,d:b.d,v:b.v,salvo:b.salvo}));
    const nn={est,ds,t:n.t+1,custo,ev};
    if(custo===c)q.push(nn);else push(nn);
   }
  }
 }
 return null;
}
module.exports={resolve};
if(require.main===module){
 const args=process.argv.slice(2),json=args.includes('--json'),ids=args.filter(a=>!a.startsWith('--'));
 let erros=0;const out={};
 for(const F of ctx.FASES){if(ids.length&&!ids.includes(F.id))continue;
  let r;try{r=resolve(F);}catch(e){console.log(F.id,'ERRO',e.message);erros++;continue;}
  const P=M.prepara(F);const sozinho=M.simula(P,[]).fim;
  let msg='';
  if(!r){msg='SEM SOLUÇÃO';erros++;}
  else{
   const chk=M.simula(P,r.ev);
   if(chk.fim!==r.fim){msg+=' [simulação não confere '+chk.fim+']';erros++;}
   if(F.T&&r.fim>F.T){msg+=' [passa do limite T='+F.T+']';erros++;}
   if(sozinho>=0&&!F.livre){msg+=' [resolve sozinha em '+sozinho+']';erros++;}
   if(F.par!=null&&F.par!==r.toques){msg+=' [par no arquivo='+F.par+' mas o mínimo é '+r.toques+']';erros++;}
   const folga=F.T?F.T-r.fim:'-';
   msg=`toques ${r.toques} · termina no turno ${r.fim} · T ${F.T||'-'} (folga ${folga}) · giros ${JSON.stringify(r.ev.map(e=>[e.t,e.s,e.d]))}`+msg;
   out[F.id]={par:r.toques,fim:r.fim,sol:r.ev.map(e=>[e.t,e.s,e.d])};
  }
  console.log(F.id.padEnd(6),F.nome.padEnd(30),msg);
 }
 if(json)fs.writeFileSync('/tmp/tempo_sol.json',JSON.stringify(out));
 console.log(erros?`\n${erros} problema(s)`:'\nTodas as fases conferidas.');
 process.exit(erros?1:0);
}
