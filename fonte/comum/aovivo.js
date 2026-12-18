/* ===== Mundo do Bip · Desafio ao vivo (parte do aluno, dentro do jogo) =====
   O menu abre o jogo como  jogo.html#p-<perfil>&ao  e guarda a sala em localStorage "bip-aovivo".
   Este módulo cuida da sala de espera, do começo junto (relógio do servidor), do placar ao vivo,
   do "você caiu" e do pódio. O jogo só avisa: quando começar, quantos pontos tem e quando perdeu.
   Todos usam a mesma semente: as contas e obstáculos saem iguais para todos (por número da conta/trecho). */
const AOVIVO=(()=>{
 let cfg=null;try{cfg=JSON.parse(localStorage.getItem("bip-aovivo"))}catch(e){}
 const on=/[#&]ao\b/.test(location.hash)&&!/[#&](olimp|telao)\b/.test(location.hash)&&!!(cfg&&cfg.sala&&cfg.token)&&typeof NUVEM!="undefined"&&NUVEM.on;
 if(!on)return {on:false,t:()=>0,rng:()=>Math.random};
 /* tempo de cada jogo: o servidor manda (10 min no desafio de um jogo, 3 min por jogo na maratona).
    Aos 80% do tempo vem a morte súbita (nos jogos que têm); no fim do tempo o jogo acaba para todos. */
 const LIM=()=>(P&&P.limite)||600;
 const NOMES={runner:"Bip Runner",snake:"Bip Snake",defesa:"Bip Defesa",bomber:"Bip Bomber",space:"Bip Space",zombies:"Bip Zombies",naval:"Bip Batalha Naval"},OPC={tabuada:"Tabuada",somasub:"Adição e subtração",misto:"Misturado",regras:"Só regras",contas:"Só contas"};
 const UNID={snake:"vagões",space:"de altitude"};
 const PAGINA=(location.pathname.split("/").pop()||"").replace(/\.html$/,"");
 const MARA=()=>!!(P&&P.etapas);
 const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
 /* números "aleatórios" iguais em todos os aparelhos */
 const h32=s=>{let h=2166136261>>>0;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return h>>>0};
 const mulberry=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 const rng=(...k)=>mulberry(h32(cfg.semente+":"+k.join(":")));
 /* relógio do servidor (para todos começarem juntos) */
 let off=0,melhorRtt=1e9;let fimMostrado=false;
 const agora=()=>Date.now()+off;
 let P=null,fase="espera",G={},vivo=true,mostrarApos=0,trocando=false,minhaFinal=null,timer=0,falhas=0,inicioMs=0,disparou=false;
 const t=()=>inicioMs?Math.max(0,(agora()-inicioMs)/1000):0;
 /* ---------- visual (fica por cima do jogo) ---------- */
 const css=`.aov{position:fixed;inset:0;z-index:60;display:grid;place-items:center;padding:max(16px,env(safe-area-inset-top,0px)) max(16px,env(safe-area-inset-right,0px)) 16px max(16px,env(safe-area-inset-left,0px));background:rgba(7,10,26,.78);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);overflow:auto;color:#fff;font-family:var(--body,system-ui)}
.aov[hidden]{display:none}
.aov .cx{width:min(480px,100%);padding:22px;border-radius:22px;background:rgba(10,14,36,.9);border:1px solid rgba(255,255,255,.18);display:flex;flex-direction:column;gap:12px}
.aov h2{margin:0;font-family:var(--display,system-ui);font-size:clamp(1.7rem,6vw,2.3rem);line-height:1.05}
.aov .tag{align-self:flex-start;padding:4px 12px;border-radius:99px;background:linear-gradient(90deg,#ff4fd8,#ffb03a);font-weight:800;font-size:.85rem;letter-spacing:.06em}
.aov p{margin:0;color:#c9d3f5;line-height:1.45}
.aov .big{font-family:var(--display,system-ui);font-weight:800;font-size:clamp(2.6rem,11vw,3.6rem);line-height:1;font-variant-numeric:tabular-nums}
.aov ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:5px;max-height:44vh;overflow:auto}
.aov li{display:grid;grid-template-columns:38px 14px minmax(0,1fr) auto;gap:8px;align-items:center;padding:6px 10px;border-radius:10px;background:rgba(255,255,255,.07);font-weight:700;font-variant-numeric:tabular-nums}
.aov li.eu{background:rgba(242,194,48,.2);outline:1px solid rgba(242,194,48,.7)}
.aov li.caiu{opacity:.5}
.aov li i{width:12px;height:12px;border-radius:50%;display:block}
.aov li span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.aov .gente{display:flex;flex-wrap:wrap;gap:6px}.aov .gente span{padding:5px 10px;border-radius:99px;background:rgba(255,255,255,.1);font-weight:700;font-size:.9rem}
.aov .gente span.eu{background:#f2c230;color:#3a2600}
.aov .bt{display:flex;flex-wrap:wrap;gap:8px}
.aov button{font:inherit;font-weight:800;border-radius:14px;padding:11px 18px;min-height:46px;border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.1);color:#fff;cursor:pointer}
.aov button.go{background:linear-gradient(180deg,#ffe45c,#f5b70f);color:#3a2600;border:none}
.aov .esp{display:inline-block;width:10px;height:10px;border-radius:50%;background:#2fd47a;margin-right:6px;animation:aovp 1.2s ease-in-out infinite}@keyframes aovp{50%{opacity:.25}}
.aov .pod{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));align-items:end;gap:8px;text-align:center}
.aov .pod div{display:flex;flex-direction:column;gap:4px;align-items:center;min-width:0}.aov .pod b{max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.aov .pod em{width:100%;border-radius:12px 12px 4px 4px;display:grid;place-items:center;font-style:normal;font-family:var(--display,system-ui);font-weight:800;font-size:1.5rem}
.aovh{position:fixed;z-index:3;left:max(14px,env(safe-area-inset-left,0px));padding:7px 12px;border-radius:14px;background:rgba(10,14,36,.72);border:1px solid rgba(255,255,255,.2);color:#fff;font-weight:800;font-size:.88rem;line-height:1.3;pointer-events:none;font-family:var(--body,system-ui);max-width:min(60vw,260px)}
.aovh small{display:block;font-weight:700;color:#c9d3f5;font-size:.78rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.aovh b{color:#ffd24a}.aovh .m{color:#ff6a7a}
@media (prefers-reduced-motion:reduce){.aov .esp{animation:none}}`;
 const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
 const box=document.createElement("div");box.className="aov";box.setAttribute("role","dialog");box.setAttribute("aria-modal","true");box.setAttribute("aria-live","polite");
 const hud=document.createElement("div");hud.className="aovh";hud.hidden=true;hud.setAttribute("aria-live","polite");
 document.addEventListener("DOMContentLoaded",()=>{document.body.appendChild(box);document.body.appendChild(hud)});
 if(document.body){document.body.appendChild(box);document.body.appendChild(hud)}
 const titulo=()=>MARA()?`🏁 Maratona · jogo ${P.etapa+1} de ${P.etapas.length}`:`${NOMES[cfg.jogo]||"Desafio"}${OPC[cfg.opcao]?" · "+OPC[cfg.opcao]:""}`;
 const nomeJogo=()=>`${NOMES[(P&&P.jogo)||cfg.jogo]||""}${OPC[(P&&P.opcao)||cfg.opcao]?" · "+OPC[(P&&P.opcao)||cfg.opcao]:""}`;
 let cdTimer=0;
 const linha=r=>`<li class="${r.eu?"eu":""}${r.vivo?"":" caiu"}"><span>${r.pos}º</span><i style="background:${esc(r.cor||"#f2c230")}"></i><span>${esc(r.apelido)}${r.eu?" (você)":""}${r.vivo||fase=="fim"?"":(G.caiu||" · caiu")}</span><span>${Number(r.pontos||0).toLocaleString("pt-BR")}</span></li>`;
 const med=["🥇","🥈","🥉"],cores=["#f5c518","#cfd8e3","#e0955a"];
 function tela(){if(!P)return;
  if(fase=="espera"){const n=P.total||0;box.hidden=false;
   box.innerHTML=`<div class="cx"><span class="tag">⚡ DESAFIO AO VIVO</span><h2>${MARA()?"🏁 Maratona":esc(titulo())}</h2><p>Sala <b>${esc(cfg.codigo)}</b>. <span class="esp"></span>Esperando o professor começar…</p>
    <p><b>${n}</b> ${n==1?"aluno na sala":"alunos na sala"}:</p><div class="gente">${(P.ranking||[]).map(r=>`<span class="${r.eu?"eu":""}">${esc(r.apelido)}</span>`).join("")}</div>
    <p style="font-size:.9rem">${MARA()?`Os ${P.etapas.length} jogos rápidos, um depois do outro (até ${Math.round(LIM()/60)} min cada). Em cada jogo, quanto melhor a sua colocação, mais pontos na maratona.`:"Todos jogam a mesma partida, ao mesmo tempo, até o último perder."} Não dá para pausar.</p>
    <div class="bt"><button id="aoSair">Sair da sala</button></div></div>`;
   box.querySelector("#aoSair").onclick=sair;return}
  if(fase=="contagem"){/* esperando a hora de começar: mostra o jogo, a contagem e (na maratona) a classificação geral */
   const falta=Math.max(0,Math.ceil((inicioMs-agora())/1000));hud.hidden=true;
   if(falta*1000<=(G.contagemMs||0)+150&&G.contagemMs){box.hidden=true;return}
   box.hidden=false;const geral=MARA()&&P.etapa>0;
   box.innerHTML=`<div class="cx"><span class="tag">${MARA()?esc(titulo()):"⚡ DESAFIO AO VIVO"}</span><h2>${esc(nomeJogo())}</h2>
    <div><div class="big">${falta}</div><p>${falta==1?"segundo":"segundos"} para começar · prepare-se!</p></div>
    ${geral?`<p><b>Classificação geral</b>${P.eu?` · você está em <b>${P.eu.posg}º</b> com ${P.eu.total} pontos`:""}</p><ol>${(P.geral||[]).map(linha).join("")}</ol>`:""}</div>`;
   clearTimeout(cdTimer);cdTimer=setTimeout(()=>{if(fase=="contagem")tela()},250);return}
  if(fase=="jogando"){box.hidden=true;hudDraw();return}
  if(fase=="fora"||fase=="fim"){hud.hidden=true;box.hidden=false;const eu=P.eu||{},pts=minhaFinal!=null?minhaFinal:(eu.pontos||0),M=MARA(),LIST=fase=="fim"&&M?(P.geral||[]):(P.ranking||[]);
   if(fase=="fim"&&M){/* fim da maratona: pódio pela soma */
    box.innerHTML=`<div class="cx"><span class="tag">🏁 FIM DA MARATONA</span><h2>${eu.posg==1?"Você venceu a maratona! 🎉":`Você ficou em ${eu.posg||"—"}º`}</h2>
     <div><div class="big">${Number(eu.total||0).toLocaleString("pt-BR")}</div><p>pontos na maratona · ${P.total} ${P.total==1?"jogador":"jogadores"}</p></div>
     <div class="pod">${[1,0,2].map(i=>{const r=LIST[i];return r?`<div><span style="font-size:1.6rem">${med[i]}</span><b>${esc(r.apelido)}</b><small>${r.pontos} pts</small><em style="height:${[70,52,40][i]}px;background:${cores[i]};color:#172536">${i+1}º</em></div>`:"<div></div>"}).join("")}</div>
     <ol>${LIST.map(linha).join("")}${eu.posg>5?linha({pos:eu.posg,apelido:"Você",cor:"#f2c230",eu:true,vivo:true,pontos:eu.total}):""}</ol>
     <div class="bt"><button id="aoVer">Ver o último jogo</button><button class="go" id="aoVolta">← Mundo do Bip</button></div></div>`;
    box.querySelector("#aoVolta").onclick=()=>{fase="saiu";box.hidden=true;G.voltar&&G.voltar()};box.querySelector("#aoVer").onclick=()=>{box.hidden=true};return}
   const pod=fase=="fim"?`<div class="pod">${[1,0,2].map(i=>{const r=(P.ranking||[])[i];return r?`<div><span style="font-size:1.6rem">${med[i]}</span><b>${esc(r.apelido)}</b><small>${Number(r.pontos).toLocaleString("pt-BR")}</small><em style="height:${[70,52,40][i]}px;background:${cores[i]};color:#172536">${i+1}º</em></div>`:"<div></div>"}).join("")}</div>`:"";
   box.innerHTML=`<div class="cx"><span class="tag">${fase=="fim"?"🏆 FIM DO DESAFIO":"⚡ AO VIVO"}</span>
    <h2>${fase=="fim"?(eu.pos==1?"Você venceu! 🎉":`Você ficou em ${eu.pos||"—"}º`):(G.tituloFora?G.tituloFora():"Você caiu!")}</h2>
    <div><div class="big">${Number(pts).toLocaleString("pt-BR")}</div><p>${UNID[PAGINA]||"pontos"}${fase=="fora"?` · agora você está em <b>${eu.pos||"—"}º de ${P.total}</b>`:` · ${P.total} ${P.total==1?"jogador":"jogadores"}`}</p></div>
    ${fase=="fora"?`<p><span class="esp"></span>Ainda jogando: <b>${P.vivos}</b>. ${M?(P.etapa+1<P.etapas.length?`Depois vem o <b>${esc(NOMES[String(P.etapas[P.etapa+1]).split(":")[0]]||"")}</b>.`:"Este é o último jogo da maratona!"):"Torça pelos colegas!"}</p>`:pod}
    <ol>${(P.ranking||[]).map(linha).join("")}${P.eu&&P.eu.pos>5?linha(Object.assign({apelido:"Você",cor:"#f2c230",eu:true},P.eu)):""}</ol>
    <div class="bt">${fase=="fim"?`<button id="aoVer">Ver o que revisar</button>`:""}${M&&fase=="fora"?"":`<button class="go" id="aoVolta">← Mundo do Bip</button>`}</div></div>`;
   const vb=box.querySelector("#aoVolta");if(vb)vb.onclick=()=>{fase="saiu";box.hidden=true;G.voltar&&G.voltar()};
   const v=box.querySelector("#aoVer");if(v)v.onclick=()=>{box.hidden=true};fimMostrado=fase=="fim"}}
 function hudDraw(){if(!P||fase!="jogando")return;const eu=P.eu||{},lider=(P.ranking||[])[0],tt=t();hud.hidden=false;if(G.hudTopo){hud.style.top=G.hudTopo+"px";hud.style.bottom="auto"}else hud.style.bottom=(G.hudBaixo||16)+"px";
  hud.innerHTML=`${MARA()?`🏁 MARATONA ${P.etapa+1}/${P.etapas.length}`:"⚡ AO VIVO"} · você: <b>${eu.pos||"—"}º</b> de ${P.total}<small>${MARA()&&P.etapa>0?`geral: ${eu.posg}º · `:""}${G.morte&&tt>=LIM()*.8?'<span class="m">☠ Morte súbita!</span> · ':""}${lider&&!lider.eu?`1º ${esc(lider.apelido)} · ${Number(lider.pontos).toLocaleString("pt-BR")} · `:""}jogando: ${P.vivos}</small>`}
 /* ---------- conversa com o banco ---------- */
 async function ping(){if(fase=="saiu"||fase=="fim")return;
  if(document.hidden&&fase=="jogando")return agenda(1000);/* aba escondida durante o jogo: não manda sinal (se demorar, conta como saiu) */
  const t0=Date.now();
  try{const extra=(!vivo&&G.extra)?G.extra():null;
   const r=await NUVEM.rpc("aluno_aovivo_ping",{p_token:cfg.token,p_sala:cfg.sala,p_pontos:Math.floor(minhaFinal!=null?minhaFinal:(G.pontos?G.pontos():0)),p_vivo:vivo,p_extra:extra});
   const t1=Date.now();if(t1-t0<melhorRtt){melhorRtt=t1-t0;off=Date.parse(r.agora)-(t0+t1)/2}falhas=0;recebe(r)}
  catch(e){falhas++;if(e&&(e.code=="fora_da_sala"||e.code=="sessao_expirada")){erro(e.code=="sessao_expirada"?"Sua entrada na turma expirou. Volte ao menu e entre de novo.":"Você não está mais nesta sala.");return}}
  agenda(fase=="espera"||fase=="contagem"?1500:fase=="jogando"?2500:2000)}
 function agenda(ms){clearTimeout(timer);timer=setTimeout(ping,ms)}
 function recebe(r){P=r;
  if(r.inicio)inicioMs=Date.parse(r.inicio);
  if(r.estado=="fim"){if(vivo&&disparou&&G.acabar){vivo=false;G.acabar()}fase="fim";clearTimeout(timer);setTimeout(tela,Math.max(0,mostrarApos-Date.now()));return}
  /* maratona: o servidor passou para o próximo jogo → abre a página dele (o jogo atual termina antes) */
  if(r.estado=="jogando"&&r.jogo&&PAGINA&&r.jogo!=PAGINA){if(vivo&&disparou&&G.acabar){vivo=false;G.acabar()}
   if(!trocando){trocando=true;clearTimeout(timer);cfg.jogo=r.jogo;cfg.opcao=r.opcao;try{localStorage.setItem("bip-aovivo",JSON.stringify(cfg))}catch(e){}
    setTimeout(()=>location.replace(r.jogo+".html"+location.hash),Math.max(1200,mostrarApos-Date.now()+1500))}return}
  if(r.estado=="jogando"&&!disparou){disparou=true;fase="contagem";tela();
   const falta=inicioMs-agora()-(G.contagemMs||0);setTimeout(()=>{fase="jogando";box.hidden=true;try{window.focus();if(document.activeElement&&document.activeElement!=document.body)document.activeElement.blur()}catch(e){}G.iniciar&&G.iniciar();hudDraw()},Math.max(0,falta))}
  if(r.eu&&!r.eu.vivo&&vivo&&fase=="jogando"){/* o servidor marcou como fora (ficou sem sinal) */vivo=false;G.acabar&&G.acabar()}
  if(fase=="espera"||(fase=="fora"&&Date.now()>=mostrarApos))tela();else hudDraw()}
 function erro(msg){fase="saiu";clearTimeout(timer);hud.hidden=true;box.hidden=false;
  box.innerHTML=`<div class="cx"><span class="tag">⚡ DESAFIO AO VIVO</span><h2>Ops!</h2><p>${esc(msg)}</p><div class="bt"><button class="go" id="aoVolta">← Mundo do Bip</button></div></div>`;box.querySelector("#aoVolta").onclick=()=>G.voltar&&G.voltar()}
 async function sair(){fase="saiu";clearTimeout(timer);try{await NUVEM.rpc("aluno_aovivo_sair",{p_token:cfg.token,p_sala:cfg.sala})}catch(e){}try{localStorage.removeItem("bip-aovivo")}catch(e){}G.voltar&&G.voltar()}
 /* ---------- o que o jogo chama ---------- */
 function liga(o){G=o||{};tela();ping()}
 /* o jogo terminou para este aluno (perdeu as vidas, acabou o tempo ou o professor encerrou) */
 function perdi(pontos,extra){if(minhaFinal!=null)return;minhaFinal=Math.floor(pontos||0);vivo=false;mostrarApos=Date.now()+1300;if(extra)G.extra=()=>extra;if(fase=="jogando"||fase=="contagem")fase="fora";
  clearTimeout(timer);ping();setTimeout(()=>{if(fase=="fora"||fase=="fim")tela()},1300)}
 /* se a página fechar no meio do jogo, avisa que caiu (melhor esforço) */
 addEventListener("pagehide",()=>{if(fase=="jogando"&&vivo)try{NUVEM.rpc("aluno_aovivo_ping",{p_token:cfg.token,p_sala:cfg.sala,p_pontos:Math.floor(G.pontos?G.pontos():0),p_vivo:false},null,true)}catch(e){}});
 return {on:true,cfg,liga,perdi,rng,t,morte:()=>inicioMs>0&&t()>=LIM()*.8,limite:()=>inicioMs>0&&t()>=LIM(),jogando:()=>fase=="jogando",fase:()=>fase}})();
