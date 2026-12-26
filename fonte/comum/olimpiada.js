/* Olimpíada do Mundo do Bip: os jogos de telão em sequência, com pontos e medalhas somados.
   Modo ligado quando o endereço tem "olimp" (ex.: cabo.html#telao&sala=…&olimp).
   - Todas as provas usam o mesmo canal de tempo real ("bip-olimp-<sala>"), então os celulares seguem o telão:
     quando chega um "estado" de outra prova, o celular abre a página dessa prova sozinho.
   - O placar fica guardado no navegador do telão (localStorage "bip-olimp-<sala>"). */
const OLIMP=(()=>{const H=new URLSearchParams(location.hash.slice(1)),ativo=H.has("olimp");
 const NOMES={corrida:"🏃 100 metros",cabo:"🪢 Cabo de Guerra",correnteza:"🚣 Correnteza",fortaleza:"🏰 Fortaleza",arena:"🥊 Arena",voo:"🪽 Bip Voo",penalti:"⚽ Pênalti",bomba:"💣 Bomba-Relógio",duelo:"🤠 Duelo",naval:"⚓ Batalha Naval"};
 const chave=s=>"bip-olimp-"+s;
 const ler=s=>{try{return JSON.parse(localStorage.getItem(chave(s))||"null")}catch(e){return null}};
 const grava=(s,o)=>{try{localStorage.setItem(chave(s),JSON.stringify(o))}catch(e){}};
 const canal=(jogo,sala)=>ativo?"bip-olimp-"+sala:"bip-"+jogo+"-"+sala;
 /* celular: se o telão já está em outra prova, vai para ela */
 function troca(e,jogo,pid){if(!ativo||!e||!e.jogo||e.jogo==jogo)return false;location.replace(`${e.jogo}.html${location.search}#p-${encodeURIComponent(pid)}&ao&olimp`);return true}
 if(ativo){const st=document.createElement("style");st.textContent=".olimpSelo{margin:0;padding:8px 14px;border-radius:12px;background:linear-gradient(90deg,rgba(255,210,74,.22),rgba(255,122,138,.18));border:1px solid rgba(255,210,74,.55);color:#fff!important;font-weight:700}";document.head.appendChild(st)}
 function selo(card,sala,jogo){if(!ativo||!card)return;const o=ler(sala);if(!o)return;const i=o.etapas.indexOf(jogo);const d=document.createElement("p");d.className="olimpSelo";
  d.innerHTML=`🏅 <b>Olimpíada</b> · prova ${i+1} de ${o.etapas.length}: ${NOMES[jogo]||jogo}`;card.prepend(d)}
 /* soma os pontos da prova: lista = [{id,nome,pts,m}] com m = "o" (ouro), "p" (prata), "b" (bronze) ou nada */
 /* toda partida de telão (Olimpíada ou não) vai para o ranking do professor: o telão usa a sessão do professor guardada pelo painel */
 const JOGO=(location.pathname.match(/([a-z]+)\.html$/)||[])[1]||"";let ultimo="";
 async function tokenProf(){let s=null;try{s=JSON.parse(localStorage.getItem("bipsite-prof")||"null")}catch(e){}if(!s||!s.access_token)return null;
  if(Date.now()>s.expires_at-60000){try{const j=await NUVEM.auth("token?grant_type=refresh_token",{refresh_token:s.refresh_token});s={...s,access_token:j.access_token,refresh_token:j.refresh_token,expires_at:Date.now()+(j.expires_in||3600)*1000};localStorage.setItem("bipsite-prof",JSON.stringify(s))}catch(e){return null}}
  return s.access_token}
 async function nuvem(sala,lista,partida){try{if(typeof NUVEM=="undefined"||!NUVEM.on||!/^[0-9a-f-]{36}$/.test(sala||""))return;
  const l=lista.filter(x=>/^[0-9a-f-]{8}c[0-9a-f]{32}$/.test(String(x.id||""))).map(x=>({id:x.id,pts:Math.round(x.pts||0),m:x.m||null}));if(!l.length)return;
  const sig=(partida[0]=="t"?"":partida)+JSON.stringify(l);if(sig==ultimo)return;ultimo=sig;const t=await tokenProf();if(!t)return;
  await NUVEM.rpc("professor_aovivo_resultado",{p_sala:sala,p_jogo:JOGO,p_partida:partida,p_lista:l},t)}catch(e){}}
 function registra(sala,lista){if(!ativo){nuvem(sala,lista,"t"+Date.now().toString(36));return}
  {const o=ler(sala);if(o&&o.feito!==o.i)nuvem(sala,lista,"o"+o.i+"-"+(o.etapas[o.i]||JOGO))}
  const o=ler(sala);if(!o||o.feito===o.i)return;const prova=o.etapas[o.i];
  for(const x of lista){const r=o.pts[x.id]||(o.pts[x.id]={nome:x.nome,pts:0,o:0,p:0,b:0,provas:{}});r.nome=x.nome;r.pts+=Math.round(x.pts);if(x.m)r[x.m]++;r.provas[prova]=Math.round(x.pts)}
  o.feito=o.i;grava(sala,o)}
 const proxima=sala=>{const o=ler(sala);return o?(o.etapas[o.i+1]||null):null};
 function vai(RT,sala,cod,modo){const o=ler(sala);if(!o)return;o.i++;grava(sala,o);const nx=o.etapas[o.i]||"olimpiada";
  const envia=()=>RT.envia("estado",{jogo:nx,fase:"troca"});envia();setTimeout(envia,500);setTimeout(envia,1000);
  setTimeout(()=>{location.href=`${nx}.html${location.search}#telao&sala=${encodeURIComponent(sala)}&cod=${encodeURIComponent(cod)}&modo=${encodeURIComponent(modo)}&olimp${nx=="olimpiada"?"&final":""}${/[#&]f1\b/.test(location.hash)?"&f1":""}`},1400)}
 /* fim da prova: no lugar de "jogar de novo", o botão da próxima prova */
 function botoes(acts,RT,sala,cod,modo){if(!ativo||!acts)return;[...acts.children].forEach(b=>{if(b.tagName=="BUTTON"&&!/Fechar|chaves/i.test(b.textContent)&&!b.classList.contains("olimpBt"))b.hidden=true});
  let bt=acts.querySelector(".olimpBt");if(!bt){bt=document.createElement("button");bt.className="btn go olimpBt";acts.prepend(bt)}
  const nx=proxima(sala);bt.disabled=false;bt.textContent=nx?`▶ Próxima prova: ${NOMES[nx]}`:"🏅 Ver o resultado da Olimpíada";bt.onclick=()=>{bt.disabled=true;vai(RT,sala,cod,modo)}}
 return {ativo,canal,troca,selo,registra,tokenProf,vai,botoes,NOMES,ler,grava,proxima}})();
window.OLIMP=OLIMP;
