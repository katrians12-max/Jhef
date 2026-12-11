/* Trilha sonora dos jogos de telão: músicas compostas aqui e tocadas pelo próprio navegador (Web Audio),
   sem arquivos de áudio. Cada jogo tem a sua música; os efeitos (soco, remada, laser, apito, torcida…)
   acompanham o que acontece na tela. O navegador só deixa tocar som depois de um clique: a música começa
   no primeiro clique na página (por exemplo em "Começar"). Botão 🔊 no canto liga e desliga (fica guardado). */
const TRILHA=(()=>{let saida=null,gravar=null,bus=null,ana=null,ctx=null,mestre=null,musG=null,sfxG=null,ruido=null,ligado=true,musAtual=null,passo=0,prox=0,relogio=0,ult={},ultCont="",botaoEl=null;
 try{ligado=localStorage.getItem("bip-som")!=="0"}catch(e){}
 const VOL=1.6,MV=.75;/* volume geral (a TV costuma ficar longe) e da música */
 const mtof=m=>440*Math.pow(2,(m-69)/12);
 function inicia(){if(!ctx){const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;ctx=new AC();
   const comp=ctx.createDynamicsCompressor();comp.threshold.value=-14;comp.knee.value=6;comp.ratio.value=6;comp.attack.value=.004;comp.release.value=.2;mestre=ctx.createGain();mestre.gain.value=ligado?VOL:0;mestre.connect(comp);ana=ctx.createAnalyser();ana.fftSize=2048;comp.connect(ana);ana.connect(ctx.destination);saida=comp;
   musG=ctx.createGain();musG.gain.value=MV;musG.connect(mestre);sfxG=ctx.createGain();sfxG.gain.value=1;sfxG.connect(mestre);
   ruido=ctx.createBuffer(1,ctx.sampleRate,ctx.sampleRate);const d=ruido.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
   relogio=setInterval(agenda,50);novoBus()}
  if(ctx.state=="suspended")ctx.resume().catch(()=>{});return true}
  /* ---- instrumentos ---- */
 function nota(t,m,dur,o={}){const tipo=o.tipo||"square",vol=o.vol??.12,at=o.at??.005,qd=o.qd??.08,su=o.su??.55,so=o.so??.06,dest=o.dest||bus;
  const os=ctx.createOscillator();os.type=tipo;os.frequency.setValueAtTime(mtof(m),t);if(o.desliza)os.frequency.exponentialRampToValueAtTime(mtof(m+o.desliza),t+dur);
  const g=ctx.createGain(),fim=t+Math.max(at+qd,dur);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(vol,t+at);g.gain.linearRampToValueAtTime(vol*su,t+at+qd);g.gain.setValueAtTime(vol*su,fim);g.gain.linearRampToValueAtTime(0,fim+so);
  let n=os;if(o.filtro){const f=ctx.createBiquadFilter();f.type="lowpass";f.frequency.value=o.filtro;os.connect(f);n=f}n.connect(g);g.connect(dest);os.start(t);os.stop(fim+so+.02)}
 function chiado(t,dur,o={}){const s=ctx.createBufferSource();s.buffer=ruido;const f=ctx.createBiquadFilter();f.type=o.tipo||"bandpass";f.frequency.setValueAtTime(o.f||2000,t);if(o.f2)f.frequency.exponentialRampToValueAtTime(o.f2,t+dur);f.Q.value=o.q??1;
  const g=ctx.createGain(),vol=o.vol??.2;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(vol,t+(o.at??.003));g.gain.exponentialRampToValueAtTime(.0008,t+dur);s.connect(f);f.connect(g);g.connect(o.dest||bus);s.start(t,Math.random()*.5);s.stop(t+dur+.02)}
 function bumbo(t,vol=.5,dest=bus){const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.setValueAtTime(150,t);o.frequency.exponentialRampToValueAtTime(42,t+.13);g.gain.setValueAtTime(vol,t);g.gain.exponentialRampToValueAtTime(.001,t+.3);o.connect(g);g.connect(dest);o.start(t);o.stop(t+.32)}
 const caixa=(t,vol=.22)=>{chiado(t,.16,{f:1900,q:.7,vol});nota(t,55,.05,{tipo:"triangle",vol:vol*.5,qd:.04,su:0,so:.04})};
 const chimbal=(t,vol=.06,aberto)=>chiado(t,aberto?.18:.045,{tipo:"highpass",f:7500,vol});
 const palma=(t,vol=.16)=>{for(let i=0;i<3;i++)chiado(t+i*.012,.09,{f:1300,q:1.2,vol})};
 /* ---- músicas: 4 compassos, um acorde por compasso; melodia em colcheias ("-" segura a nota, "." pausa) ---- */
 const ACORDE={M:[0,4,7,12],m:[0,3,7,12]};
 const S={
  lobby:{bpm:96,ac:[[60,"M"],[57,"m"],[53,"M"],[55,"M"]],baixo:"pulso",arp:{tipo:"triangle",vol:.05,o:12},lead:{tipo:"triangle",vol:.09},
   mel:["72 - 76 - 79 - 76 -","72 - 76 - 81 - 79 -","77 - 76 - 74 - 72 -","74 - 71 - 74 - - ."],k:"x.......x.......",s:"",h:"..x...x...x...x."},
  corrida:{bpm:150,ac:[[62,"M"],[59,"m"],[55,"M"],[57,"M"]],baixo:"oitava",arp:{tipo:"square",vol:.035,o:12},lead:{tipo:"square",vol:.085,filtro:3500},
   mel:["74 - 78 81 - 78 76 74","71 - 74 78 - 76 74 71","71 74 79 - 78 76 74 .","73 76 81 - 79 78 76 73"],k:"x...x...x...x...",s:"....x.......x...",h:"x.x.x.x.x.x.x.x."},
  correnteza:{bpm:126,ac:[[53,"M"],[48,"M"],[50,"m"],[46,"M"]],baixo:"pulso",arp:{tipo:"sine",vol:.09,o:24,marimba:true},lead:{tipo:"triangle",vol:.1},
   mel:["77 - 81 - 84 81 79 77","76 - 79 - 84 - 79 76","74 - 77 81 - 79 77 74","74 77 82 - 81 79 77 -"],k:"x.....x...x.....",s:"....x.......x...",h:"xxxxxxxxxxxxxxxx",hv:.025},
  arena:{bpm:140,ac:[[52,"m"],[48,"M"],[50,"M"],[47,"M"]],baixo:"serra",arp:{tipo:"square",vol:.03,o:12},lead:{tipo:"square",vol:.09,filtro:2800},
   mel:["76 . 76 79 . 76 74 76","72 . 72 76 . 79 76 72","74 . 74 78 . 81 78 74","75 - 78 - 83 - 78 75"],k:"x..x..x...x..x..",s:"....x.......x...",h:"x.x.x.x.x.x.x.x."},
  cabo:{bpm:132,ac:[[55,"M"],[48,"M"],[50,"M"],[55,"M"]],baixo:"marcha",arp:null,lead:{tipo:"square",vol:.09,filtro:3000},
   mel:["67 - 71 - 74 - 71 -","72 - 76 - 79 - 76 -","74 - 78 - 81 - 78 74","79 - 74 - 71 - 67 ."],k:"x...x...x...x...",s:"....x...x.x.x...",h:"",palma:"....x.......x..."},
  fortaleza:{bpm:118,ac:[[50,"m"],[46,"M"],[53,"M"],[48,"M"]],baixo:"oitava",arp:{tipo:"triangle",vol:.04,o:12},lead:{tipo:"sawtooth",vol:.075,filtro:2200},
   mel:["74 - - 77 81 - 79 77","74 - - 77 82 - 81 79","77 - 81 - 84 - 81 79","76 - 79 - 84 - - ."],k:"x.....x.x.......",s:"....x.......x...",h:"..x...x...x...x."},
  chefe:{bpm:136,ac:[[50,"m"],[46,"M"],[48,"M"],[45,"M"]],baixo:"serra",arp:{tipo:"square",vol:.035,o:12},lead:{tipo:"sawtooth",vol:.08,filtro:2600},
   mel:["74 74 77 - 74 74 81 -","74 74 77 - 82 - 81 -","72 72 76 - 72 72 79 -","73 - 76 - 81 - 76 73"],k:"x.x.x.x.x.x.x.x.",s:"....x.......x.x.",h:"xxxxxxxxxxxxxxxx",hv:.03},
  voo:{bpm:112,ac:[[65,"M"],[62,"m"],[58,"M"],[60,"M"]],baixo:"pulso",arp:{tipo:"triangle",vol:.05,o:24,marimba:true},lead:{tipo:"triangle",vol:.11},
   mel:["77 - 81 - 84 - 81 79","77 - 74 - 81 - 77 -","74 - 77 82 - 81 79 77","79 - 84 - 88 - - ."],k:"x.......x.......",s:"....x.......x...",h:"..x...x...x...x.",hv:.04},
  penalti:{bpm:124,ac:[[57,"m"],[62,"m"],[55,"M"],[60,"M"]],baixo:"oitava",arp:{tipo:"square",vol:.03,o:12},lead:{tipo:"square",vol:.08,filtro:3200},
   mel:["69 . 72 76 . 74 72 69","74 . 77 81 . 79 77 74","71 74 79 . 77 76 74 .","72 76 79 - 84 - . ."],k:"x..x..x.x..x..x.",s:"....x.......x...",h:"x.xxx.xxx.xxx.xx",hv:.035,palma:"..x...x...x...x."},
  bomba:{bpm:118,ac:[[57,"m"],[53,"M"],[55,"M"],[52,"M"]],baixo:"oitava",arp:{tipo:"triangle",vol:.04,o:12},lead:{tipo:"square",vol:.075,filtro:2400},
   mel:["69 . 72 . 76 . 72 69","69 . 72 . 77 . 76 72","71 . 74 . 79 . 77 74","76 - 75 - 76 - . ."],k:"x.......x.......",s:"....x.......x...",h:"x.x.x.x.x.x.x.x.",hv:.05},
  zumbi:{bpm:122,ac:[[52,"m"],[48,"M"],[45,"m"],[47,"M"]],baixo:"oitava",arp:{tipo:"triangle",vol:.045,o:12},lead:{tipo:"square",vol:.07,filtro:2000},
   mel:["76 . 79 . 76 75 76 .","72 . 76 . 79 - 76 .","69 . 72 . 76 . 75 72","71 - 75 - 78 - 75 ."],k:"x.....x...x.....",s:"....x.......x...",h:"..x...x...x...x.",hv:.04},
  /* faroeste: guitarra em arpejo, assobio na melodia e o galope no chimbal (lá menor, cadência andaluza) */
  duelo:{bpm:92,ac:[[57,"m"],[55,"M"],[53,"M"],[52,"M"]],baixo:"oitava",arp:{tipo:"triangle",vol:.05,o:12},lead:{tipo:"sine",vol:.12,filtro:3200},
   mel:["69 - 76 - - - 74 72","74 - 71 - - - 67 69","72 - 69 - 65 - 69 72","71 - - - 68 - 64 -"],k:"x.......x.......",s:"....x.......x...",h:"x.xx..x.x.xx..x.",hv:.05},
  olimpiada:{bpm:108,ac:[[48,"M"],[53,"M"],[55,"M"],[48,"M"]],baixo:"marcha",arp:{tipo:"triangle",vol:.05,o:12},lead:{tipo:"square",vol:.085,filtro:3200},
   mel:["72 - 76 79 - 84 - 79","77 - 81 84 - 81 - 77","79 - 83 86 - 83 81 79","84 - - 79 - 76 - ."],k:"x.......x.......",s:"....x.......x...",h:"x.x.x.x.x.x.x.x."}};
 const evMel=str=>{const tk=str.split(/\s+/),ev=[];tk.forEach((x,i)=>{if(x=="-"){if(ev.length&&ev[ev.length-1].fim==i)ev[ev.length-1].fim=i+1}else if(x!=".")ev.push({m:+x,ini:i,fim:i+1})});return ev};
 for(const k in S)S[k].ev=S[k].mel.map(evMel);
 function agenda(){if(!ctx||ctx.state!="running"||!musAtual)return;const M=S[musAtual],dp=60/M.bpm/4;if(prox<ctx.currentTime)prox=ctx.currentTime+.05;
  while(prox<ctx.currentTime+1){toca1(M,passo,prox,dp);prox+=dp;passo++}}
 function toca1(M,p,t,dp){const st=p%16,bar=Math.floor(p/16)%4,[raiz,q]=M.ac[bar],c=ACORDE[q].map(x=>raiz+x);
  if(M.k[st]=="x")bumbo(t,.42);if(M.s&&M.s[st]=="x")caixa(t);if(M.h&&M.h[st]=="x")chimbal(t,M.hv||.05);if(M.palma&&M.palma[st]=="x")palma(t);
  const b=raiz-12;if(M.baixo=="pulso"&&st%4==0)nota(t,b,dp*3,{tipo:"triangle",vol:.2,qd:.1,su:.6});
  else if(M.baixo=="oitava"&&st%2==0)nota(t,b+(st%4==2?12:0),dp*1.6,{tipo:"triangle",vol:.2,qd:.05,su:.5});
  else if(M.baixo=="serra"&&st%2==0)nota(t,b,dp*1.5,{tipo:"sawtooth",vol:.11,filtro:700,qd:.05,su:.5});
  else if(M.baixo=="marcha"&&st%4==0)nota(t,b+(st%8==4?7:0),dp*3,{tipo:"triangle",vol:.22,qd:.08,su:.5});
  if(M.arp){const ord=[0,1,2,3,2,1,0,2][st%8];if(M.arp.marimba?st%2==0:true)nota(t,c[ord]+M.arp.o,dp*(M.arp.marimba?1.8:.9),{tipo:M.arp.tipo,vol:M.arp.vol,qd:M.arp.marimba?.18:.04,su:M.arp.marimba?0:.4,so:.05})}
  if(st%2==0){const i=st/2;for(const e of M.ev[bar])if(e.ini==i)nota(t,e.m,(e.fim-e.ini)*dp*2*.92,{tipo:M.lead.tipo,vol:M.lead.vol,filtro:M.lead.filtro,qd:.06,su:.7,so:.05})}}
 function novoBus(){/* cada música toca num "fio" próprio: ao trocar de música, o fio antigo some aos poucos (as notas já agendadas param) */const t=ctx.currentTime;if(bus){const v=bus;v.gain.setValueAtTime(1,t);v.gain.linearRampToValueAtTime(0,t+.25);setTimeout(()=>v.disconnect(),1500)}bus=ctx.createGain();bus.connect(musG)}
 function toca(nome){if(nome=="lobby"&&/(^|&)olimp(&|$)/.test(location.hash.slice(1)))nome="olimpiada";if(!S[nome]){if(musAtual&&ctx)novoBus();musAtual=null;return}if(musAtual==nome)return;musAtual=nome;passo=0;if(ctx){novoBus();prox=ctx.currentTime+.08}}
 /* ---- efeitos (com limite: muitos alunos acertando ao mesmo tempo não viram barulho) ---- */
 function pode(nome,ms){const a=performance.now();if(a-(ult[nome]||0)<ms)return false;ult[nome]=a;return true}
 function efeito(nome,x=0){if(!ctx||ctx.state!="running"||!ligado)return;const t=ctx.currentTime+.01,D={dest:sfxG};
  switch(nome){
   case "bip":nota(t,81,.12,{...D,tipo:"sine",vol:.35,qd:.05,su:.6});break;
   case "ja":nota(t,88,.45,{...D,tipo:"sine",vol:.4,qd:.1,su:.6});nota(t,76,.45,{...D,tipo:"square",vol:.08,filtro:2000});break;
   case "apito":for(let i=0;i<2;i++){nota(t+i*.28,98,.22,{...D,tipo:"sine",vol:.25,qd:.02,su:.9});nota(t+i*.28,97.4,.22,{...D,tipo:"sine",vol:.18,qd:.02,su:.9})}break;
   case "torcida":chiado(t,2.4,{...D,f:1100,q:.4,vol:.25,at:.5});chiado(t+.1,2.2,{...D,f:2600,q:.5,vol:.12,at:.4});break;
   case "passo":if(!pode(nome,70))return;nota(t,72+Math.min(14,x*2),.07,{...D,tipo:"square",vol:.06,qd:.03,su:.3,filtro:3000});break;
   case "remada":if(!pode(nome,90))return;chiado(t,.22,{...D,f:1500,f2:400,q:1,vol:.13});break;
   case "splash":chiado(t,.7,{...D,f:2500,f2:300,q:.6,vol:.35});bumbo(t,.3,sfxG);break;
   case "pow":{const v=Math.min(1,.5+x/30);bumbo(t,.6*v,sfxG);chiado(t,.18,{...D,f:900,q:.6,vol:.4*v});nota(t,48,.08,{...D,tipo:"square",vol:.12*v,filtro:900,qd:.04,su:.2})}break;
   case "ko":bumbo(t,.8,sfxG);chiado(t,.5,{...D,tipo:"lowpass",f:800,vol:.5});nota(t+.05,84,.7,{...D,tipo:"sine",vol:.2,desliza:-24});break;
   case "gongo":[0,7,12,19].forEach((d,i)=>nota(t,45+d,1.6,{...D,tipo:"sine",vol:.18/(i+1)*2,at:.005,qd:1.2,su:.15,so:.4}));break;
   case "buzina":[0,4,7].forEach(d=>nota(t,57+d,.7,{...D,tipo:"sawtooth",vol:.06,filtro:1600,at:.05,qd:.2,su:.8,so:.15}));break;
   case "puxa":if(!pode(nome,110))return;bumbo(t,.25,sfxG);chiado(t,.08,{...D,f:500,vol:.08});break;
   case "laser":if(!pode(nome,45))return;nota(t,96,.13,{...D,tipo:"square",vol:.05,desliza:-26,qd:.05,su:.4,filtro:5000});break;
   case "explode":if(!pode(nome,60))return;chiado(t,.45,{...D,tipo:"lowpass",f:1200,f2:200,vol:.35});bumbo(t,.35,sfxG);break;
   case "impacto":bumbo(t,.7,sfxG);chiado(t,.5,{...D,tipo:"lowpass",f:500,vol:.45});break;
   case "asa":if(!pode(nome,60))return;chiado(t,.2,{...D,f:500,f2:1900,q:1.4,vol:.22});bumbo(t,.1,sfxG);break;
   case "marco":[84,88,91,96].forEach((m,i)=>nota(t+i*.09,m,.35,{...D,tipo:"sine",vol:.22,qd:.2,su:.3,so:.2}));break;
   case "pouso":if(!pode(nome,120))return;bumbo(t,.45,sfxG);chiado(t,.3,{...D,tipo:"lowpass",f:700,vol:.3});break;
   case "chute":bumbo(t,.55,sfxG);chiado(t,.06,{...D,f:1200,vol:.25});break;
   case "rede":chiado(t,.55,{...D,f:900,f2:300,q:.7,vol:.3});break;
   case "luva":bumbo(t,.45,sfxG);chiado(t,.1,{...D,f:700,vol:.35});break;
   case "ooh":{const s2=ctx.createBufferSource();s2.buffer=ruido;s2.loop=true;const f=ctx.createBiquadFilter();f.type="bandpass";f.frequency.setValueAtTime(380,t);f.frequency.linearRampToValueAtTime(520,t+.5);f.frequency.linearRampToValueAtTime(300,t+1.4);f.Q.value=3;const g=ctx.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.5,t+.25);g.gain.linearRampToValueAtTime(0,t+1.5);s2.connect(f);f.connect(g);g.connect(sfxG);s2.start(t);s2.stop(t+1.6)}break;
   case "acende":chiado(t,.6,{...D,tipo:"highpass",f:3000,vol:.12});break;
   case "passa":if(!pode(nome,60))return;chiado(t,.3,{...D,f:700,f2:2400,q:1.2,vol:.22});nota(t,79,.1,{...D,tipo:"sine",vol:.12,qd:.05,su:.3});break;
   case "tique":if(!pode(nome,70))return;nota(t,96,.03,{...D,tipo:"square",vol:.08,qd:.02,su:0,so:.02,filtro:6000});chiado(t,.02,{...D,tipo:"highpass",f:6000,vol:.15});break;
   case "bum":bumbo(t,1,sfxG);bumbo(t+.05,.7,sfxG);chiado(t,1.3,{...D,tipo:"lowpass",f:2600,f2:150,vol:.65});chiado(t,.25,{...D,f:900,q:.6,vol:.4});break;
   case "saiu":[67,66,65,64].forEach((m,i)=>nota(t+i*.28,m,i==3?.7:.26,{...D,tipo:"sawtooth",vol:.07,filtro:1400,qd:.08,su:.7,so:.12}));break;
   case "alerta":for(let i=0;i<3;i++){nota(t+i*.36,81,.17,{...D,tipo:"square",vol:.07,filtro:2600,qd:.03,su:.8});nota(t+i*.36+.18,76,.17,{...D,tipo:"square",vol:.07,filtro:2600,qd:.03,su:.8})}break;
   case "tiro":if(!pode(nome,40))return;chiado(t,.12,{...D,f:2600,f2:700,q:.8,vol:.32});bumbo(t,.32,sfxG);nota(t,90,.08,{...D,tipo:"square",vol:.06,desliza:-30,qd:.04,su:.2,filtro:4000});break;
   case "cabeca":[88,95].forEach((m,i)=>nota(t+i*.07,m,.22,{...D,tipo:"sine",vol:.25,qd:.12,su:.3,so:.1}));break;
   case "gemido":if(!pode(nome,500))return;nota(t,40+Math.random()*4,.9,{...D,tipo:"sawtooth",vol:.05,filtro:500,at:.15,qd:.3,su:.8,so:.3,desliza:-3});break;
   case "trava":nota(t,50,.25,{...D,tipo:"square",vol:.07,filtro:700,qd:.05,su:.4});chiado(t+.05,.15,{...D,tipo:"highpass",f:2500,vol:.12});break;
   case "dano":bumbo(t,.6,sfxG);nota(t,55,.35,{...D,tipo:"sawtooth",vol:.08,filtro:900,desliza:-12});break;
   case "revolver":chiado(t,.32,{...D,f:3000,f2:450,q:.7,vol:.42});bumbo(t,.5,sfxG);nota(t+.09,101,.4,{...D,tipo:"sine",vol:.05,desliza:-26,qd:.3,su:.25});chiado(t+.15,1.1,{...D,f:700,q:.3,vol:.08,at:.05});break;
   case "engatilha":chiado(t,.03,{...D,tipo:"highpass",f:4200,vol:.22});chiado(t+.1,.04,{...D,tipo:"highpass",f:3000,vol:.25});break;
   case "sino":nota(t,76,1.6,{...D,tipo:"sine",vol:.22,qd:1.3,su:.05});nota(t,88,.9,{...D,tipo:"sine",vol:.07,qd:.7,su:.05});nota(t,95,.5,{...D,tipo:"sine",vol:.03,qd:.4,su:.05});break;
   case "assobio":nota(t,86,.55,{...D,tipo:"sine",vol:.12,desliza:-7,at:.04,qd:.2,su:.6});break;
   case "chapeu":nota(t,74,.35,{...D,tipo:"triangle",vol:.08,desliza:12,qd:.2,su:.2});break;
   case "erro":if(!pode(nome,150))return;nota(t,43,.12,{...D,tipo:"square",vol:.05,filtro:600,qd:.05,su:.4});break}}
 /* vinhetas: a música baixa um pouco enquanto toca */
 const VIN={vitoria:[[72,0,.15],[76,.15,.15],[79,.3,.15],[84,.45,.9],[79,.45,.9],[76,.45,.9]],derrota:[[67,0,.3],[66,.3,.3],[65,.6,.3],[64,.9,1]],largada:[[72,0,.12],[76,.12,.12],[79,.24,.12],[84,.36,.5]]};
 function vinheta(nome){if(!ctx||ctx.state!="running"||!VIN[nome])return;const t=ctx.currentTime+.02;musG.gain.cancelScheduledValues(t);musG.gain.setValueAtTime(musG.gain.value,t);musG.gain.linearRampToValueAtTime(.08,t+.1);musG.gain.setValueAtTime(.08,t+2.2);musG.gain.linearRampToValueAtTime(MV,t+3);
  for(const [m,dt,d] of VIN[nome]){nota(t+dt,m,d,{dest:sfxG,tipo:"square",vol:.11,filtro:3500,qd:.05,su:.7,so:.12});nota(t+dt,m-12,d,{dest:sfxG,tipo:"triangle",vol:.12})}
  if(nome=="vitoria"){chiado(t+.45,2.2,{dest:sfxG,f:1100,q:.4,vol:.22,at:.4})}}
 /* contagem regressiva: bip em cada número e um som diferente no "JÁ!"/"LUTA!" */
 function contagem(txt){txt=String(txt);if(txt!=ultCont){ultCont=txt;if(/^\d+$/.test(txt))efeito("bip");else if(txt)efeito(/LUTA/.test(txt)?"gongo":"ja")}return txt}
 function liga(v){ligado=v;try{localStorage.setItem("bip-som",v?"1":"0")}catch(e){}if(mestre)mestre.gain.setTargetAtTime(v?VOL:0,ctx.currentTime,.05);if(botaoEl)botaoEl.textContent=v?"🔊 Som":"🔇 Som";if(v)inicia()}
 function botao(){if(botaoEl)return botaoEl;addEventListener("pointerdown",()=>{if(ligado)inicia()},true);addEventListener("keydown",()=>{if(ligado)inicia()},true);if(ligado)inicia();const b=document.createElement("button");b.className="somBt";b.type="button";b.textContent=ligado?"🔊 Som":"🔇 Som";b.setAttribute("aria-label","Ligar ou desligar a música e os efeitos");
  b.style.cssText="position:fixed;left:16px;bottom:16px;z-index:9;min-height:40px;padding:6px 14px;border-radius:999px;border:1px solid rgba(255,255,255,.25);background:rgba(10,14,40,.85);color:#fff;font:700 1rem system-ui,sans-serif;cursor:pointer";
  b.onclick=()=>liga(!ligado);document.body.appendChild(b);botaoEl=b;return b}
 return {inicia,toca,efeito,vinheta,contagem,botao,liga,get ligado(){return ligado},get ctx(){return ctx},get musica(){return musAtual},gravacao(){/* só para gerar a amostra de áudio */if(!gravar&&saida){gravar=ctx.createMediaStreamDestination();saida.connect(gravar)}return gravar},nivel(){if(!ana)return 0;const d=new Float32Array(ana.fftSize);ana.getFloatTimeDomainData(d);let m=0;for(const x of d)m=Math.max(m,Math.abs(x));return m},S}})();
window.TRILHA=TRILHA;
