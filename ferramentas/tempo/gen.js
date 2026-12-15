// Moldes desenhados à mão (voltas, cruzamento de contas, trombada, fila): varre os números e guarda as fases que o verificador confirma.
// Uso: node ferramentas/tempo/gen.js <volta|entrada|serie|cruz|cruzporta|cruzsoma|encontro|fila>  (saída: uma fase por linha, JSON)
// Gera candidatas a partir de moldes desenhados à mão (voltas, cruzamentos, trombadas)
const {resolve,contaPlanos}=require(require('path').join(__dirname,'../teste/tempo_resolve.js'));
const M=require(require('path').join(__dirname,'../../fonte/menu/tempo-motor.js'));
const molde=process.argv[2];const out=[];
function av(F){F=Object.assign({id:'x',nome:'x',T:F.T||46},F);try{const P=M.prepara(F);if(M.simula(P,[]).fim>=0)return null;
 const r=resolve(F);if(!r)return null;const pl=contaPlanos(Object.assign({},F,{T:r.fim+4}),r.toques);
 return {F,par:r.toques,fim:r.fim,pl,sol:r.ev.map(e=>[e.t,e.s,e.d])};}catch(e){return null}}
const OPS=s=>s;
const M_={
 // uma volta (com conta na entrada opcional)
 volta:()=>{for(const op of ['+2','+3','+4','+5','-2','-3'])for(const v0 of [0,1,2,5,20])for(const k of [2,3,4]){
   const n=+op.slice(1)*(op[0]==='-'?-1:1);const alvo=v0+n*k;if(alvo<0)continue;
   out.push(av({mapa:[" vd<","A>.N.a"],bips:{A:{d:'>',v:v0}},k:{d:op},saida:{a:'='+alvo}}));}},
 entrada:()=>{for(const [e,d] of [['+5','+3'],['-1','+4'],['+2','-3'],['+7','+2'],['-4','+5']])for(const v0 of [0,3,10])for(const k of [2,3]){
   const ne=+e.replace('+',''),nd=+d.replace('+','');const alvo=v0+ne+nd*k;if(alvo<0)continue;
   out.push(av({mapa:["  vd<","Ae>.N.a"],bips:{A:{d:'>',v:v0}},k:{d,e},saida:{a:'='+alvo}}));}},
 serie:()=>{for(const [d,e] of [['+3','+5'],['+2','+5'],['+4','+3'],['+5','-2'],['+3','-1'],['+6','-4']])for(const v0 of [0,1,2])for(const alvo of [12,14,15,17,19,20,22,23]){
   out.push(av({mapa:[" vd<","A>.N>.S.a","    ^e<"],bips:{A:{d:'>',v:v0}},k:{d,e},saida:{a:'='+alvo}}));}},
 cruz:()=>{for(const [d,e] of [['x2','+3'],['x2','+1'],['x3','+1'],['x2','-1'],['x3','-2'],['x2','+5'],['/2','+1'],['/3','+2'],['/2','+3']])for(const v0 of [1,2,3,4,5,6,7])for(let alvo=1;alvo<=40;alvo++){
   const r=av({mapa:[" vd<","A>.N.a"," ^e<"],bips:{A:{d:'>',v:v0}},k:{d,e},saida:{a:'='+alvo}});if(r&&r.par>=3&&r.pl<=2)out.push(r);}},
 cruzporta:()=>{for(const [d,e] of [['x2','+3'],['x2','+1'],['x3','-1'],['+5','x2']])for(const v0 of [1,2,3])for(const pt of ['par','impar','m3','>10','=8','=6'])for(let alvo=2;alvo<=40;alvo++){
   const r=av({mapa:[" vd<","A>.N.f.a"," ^e<"],bips:{A:{d:'>',v:v0}},k:{d,e,f:pt},saida:{a:'='+alvo}});if(r&&r.par>=3&&r.pl<=2)out.push(r);}},
 cruzsoma:()=>{for(const [d,e] of [['+5','-3'],['+4','-1'],['+7','-2'],['+3','-5'],['+6','-4']])for(const v0 of [0,2,10])for(const pt of [null,'=8','=12','par','impar','>10'])for(let alvo=1;alvo<=30;alvo++){
   const mapa=pt?[" vd<","A>.N.f.a"," ^e<"]:[" vd<","A>.N.a"," ^e<"];const k=pt?{d,e,f:pt}:{d,e};
   const r=av({mapa,bips:{A:{d:'>',v:v0}},k,saida:{a:'='+alvo}});if(r&&r.par>=2&&r.pl<=2)out.push(r);}},
 fila:()=>{for(const [d,e] of [['x2','+3'],['+2','+5'],['x2','+1'],['+4','-1'],['x3','+1']])for(const [va,vb] of [[1,2],[2,1],[1,1],[3,1]])for(let a=2;a<=30;a++)for(const db of [-6,-3,-2,-1,1,2,3,5,7,9]){const b=a+db;if(b<1)continue;
   const r=av({mapa:["  vd<","BA>.N.ab","  ^e<"],bips:{A:{d:'>',v:va},B:{d:'>',v:vb}},k:{d,e},saida:{a:'='+a,b:'='+b},T:40});if(r&&r.par>=2&&r.pl<=2)out.push(r);}},
 encontro:()=>{for(const [d,e] of [['x2','+3'],['+3','+2'],['+4','x2'],['x3','-1'],['+5','-2'],['x2','x2']])for(const v0 of [1,2,3])for(let alvo=1;alvo<=40;alvo++){
   const r=av({mapa:["       >v  ","b.Bd.e..N.Aa"],bips:{A:{d:'<'},B:{d:'>',v:v0}},k:{d,e},saida:{b:'='+alvo},T:24});if(r&&r.pl<=2)out.push(r);}},
};
M_[molde]();
const L=out.filter(Boolean);
for(const r of L)console.log(JSON.stringify(r));
console.error(molde,L.length);
