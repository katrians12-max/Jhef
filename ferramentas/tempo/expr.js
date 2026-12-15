const M=require(require('path').join(__dirname,'../../fonte/menu/tempo-motor.js'));
module.exports=function(r){const P=M.prepara(Object.assign({id:'x',T:60},r.F));const S=M.simula(P,r.sol.map(([t,s,d])=>({t,s,d})));
 const SY={'+':'+','-':'−','x':'×','/':'÷'};return P.bips.map((b,i)=>{let ex=String(b.v),pr=0;for(let k=1;k<S.estados.length;k++){const e=S.estados[k][i];if(e.ev&&e.ev.op){const o=e.ev.op,p2=(o.op==='x'||o.op==='/')?2:1;if(p2===2&&pr===1)ex='('+ex+')';ex+=` ${SY[o.op]} ${o.n}`;pr=p2;}}return ex;}).join(' | ');}
