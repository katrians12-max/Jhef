/* Trilha sonora dos jogos: músicas de orquestra compostas aqui e tocadas pelo próprio navegador (Web Audio),
   sem arquivos de áudio (cordas, metais, coro, tímpano e tambores sintetizados, com eco de sala de concerto). Cada jogo tem a sua música; os efeitos (soco, remada, laser, apito, torcida…)
   acompanham o que acontece na tela. O navegador só deixa tocar som depois de um clique: a música começa
   no primeiro clique na página (por exemplo em "Começar"). Botão 🔊 no canto liga e desliga (fica guardado). */
const TRILHA=(()=>{let revIn=null,saida=null,gravar=null,bus=null,ana=null,ctx=null,mestre=null,musG=null,sfxG=null,ruido=null,ligado=true,musAtual=null,passo=0,prox=0,relogio=0,ult={},ultCont="",botaoEl=null,calado=false,preparado=false;
 /* três escolhas guardadas: som geral, música de fundo e efeitos (tiros, explosões, acertos) */
 let musOn=true,efOn=true;
 try{ligado=localStorage.getItem("bip-som")!=="0";const m=localStorage.getItem("bip-musica"),e=localStorage.getItem("bip-efeitos");
  if(m!==null)musOn=m!=="0";else musOn=ligado;if(e!==null)efOn=e!=="0";else efOn=ligado;ligado=musOn||efOn}catch(e){}
 const VOL=1.6,MV=.6;/* volume geral (a TV costuma ficar longe) e da música */
 const mtof=m=>440*Math.pow(2,(m-69)/12);
 function monta(offline){const comp=ctx.createDynamicsCompressor();comp.threshold.value=-14;comp.knee.value=6;comp.ratio.value=6;comp.attack.value=.004;comp.release.value=.2;mestre=ctx.createGain();mestre.gain.value=((ligado&&!calado)||offline)?VOL:0;mestre.connect(comp);
   /* limitador suave no fim: nada passa de 1 (sem estalo na caixa de som) */
   const lim=ctx.createWaveShaper(),cu=new Float32Array(2049);for(let i=0;i<cu.length;i++){const x=i/1024-1,a=Math.abs(x);cu[i]=Math.sign(x)*(a<.7?a:.7+.3*Math.tanh((a-.7)/.3))}lim.curve=cu;lim.oversample="2x";comp.connect(lim);
   ana=ctx.createAnalyser();ana.fftSize=2048;lim.connect(ana);ana.connect(ctx.destination);saida=lim;
   /* equalização da música: tira o subgrave que caixinha de som não toca e abre o brilho */
   musG=ctx.createGain();musG.gain.value=musOn||offline?MV:0;const hp=ctx.createBiquadFilter();hp.type="highpass";hp.frequency.value=55;const ls=ctx.createBiquadFilter();ls.type="lowshelf";ls.frequency.value=180;ls.gain.value=-5;const hs=ctx.createBiquadFilter();hs.type="peaking";hs.frequency.value=3000;hs.Q.value=.7;hs.gain.value=4;
   musG.connect(hp);hp.connect(ls);ls.connect(hs);hs.connect(mestre);sfxG=ctx.createGain();sfxG.gain.value=efOn||offline?1:0;sfxG.connect(mestre);
   fazRuido(ctx)}
 function fazRuido(c){if(ruido)return;ruido=c.createBuffer(1,c.sampleRate,c.sampleRate);const d=ruido.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}
 /* sala de concerto: eco gerado na hora (ruído que some devagar, 2,4 s) */
 const irs={};function salaIR(c){const sr=c.sampleRate;if(irs[sr])return irs[sr];const L=Math.floor(sr*2.4),ir=c.createBuffer(2,L,sr);for(let ch=0;ch<2;ch++){const e=ir.getChannelData(ch);for(let i=0;i<L;i++)e[i]=i<sr*.015?0:(Math.random()*2-1)*Math.pow(1-i/L,3.5)}return irs[sr]=ir}
 /* um "fio" de música: as notas entram no fio, que vai para o destino com o eco da sala; vibrato e lados (esquerda/direita) compartilhados */
 function montaFio(dest,c){bus=c.createGain();bus.connect(dest);revIn=c.createGain();revIn.gain.value=.35;const lp=c.createBiquadFilter();lp.type="lowpass";lp.frequency.value=4500;const cv=c.createConvolver();cv.buffer=salaIR(c);revIn.connect(lp);lp.connect(cv);cv.connect(dest);bus.connect(revIn);
  ladoE=ladoD=null;if(c.createStereoPanner){ladoE=c.createStereoPanner();ladoE.pan.value=-.4;ladoE.connect(bus);ladoD=c.createStereoPanner();ladoD.pan.value=.4;ladoD.connect(bus)}
  const lfos=[];for(const [hz,cents,k] of [[4.8,5,"L"],[5.6,8,"F"]]){const l=c.createOscillator();l.frequency.value=hz;const lg=c.createGain();lg.gain.value=cents;l.connect(lg);l.start();lfos.push(l);if(k=="L")vibL=lg;else vibF=lg}bus.lfos=lfos}
 function inicia(){if(!ctx){const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;ctx=new AC();monta();
   relogio=setInterval(agenda,50);if(modoPre)novoFio();else novoBus()}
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
 /* ---- orquestra sintetizada: cordas, metais, coro, tímpano, tambores graves e eco de sala de concerto ----
    Cada música tem 8 compassos (um acorde por compasso) e uma forma em blocos de 8 compassos:
    A = tensão (cordas em ostinato, tímpano), B = tema completo (trompas, coro, tambores, prato), C = suspense (só o fundo e um pulso grave).
    Melodia em colcheias ("-" segura a nota, "." pausa). Tudo composto aqui, original. */
 const ACORDE={M:[0,4,7],m:[0,3,7],d:[0,3,6],s:[0,5,7]};
 /* leve no processador: os lados (esquerda/direita) e o vibrato são compartilhados por todas as notas */
 let ladoE=null,ladoD=null,vibL=null,vibF=null;
 const lado=(v,dest)=>!v||dest!==bus||!ladoE?dest:(v<0?ladoE:ladoD);
 /* uma "seção" de instrumentos: n osciladores levemente desafinados → filtro (com abertura) → envelope */
 function voz(t,m,dur,o){const n=o.n||2,g=ctx.createGain(),fim=t+Math.max(dur,(o.at||.01)+.02),rel=o.rel??.3,vol=o.vol??.05;
  const f=ctx.createBiquadFilter();f.type="lowpass";f.Q.value=o.q??.6;f.frequency.setValueAtTime(o.f||2000,t);if(o.f2)f.frequency.linearRampToValueAtTime(o.f2,t+(o.fAt||o.at||.1));if(o.f3)f.frequency.linearRampToValueAtTime(o.f3,fim);
  for(let i=0;i<n;i++){const os=ctx.createOscillator();os.type=o.tipo||"sawtooth";os.frequency.setValueAtTime(mtof(m),t);os.detune.value=n>1?(i/(n-1)-.5)*2*(o.det??8):0;if(o.vib&&vibL)(o.vib>5?vibF:vibL).connect(os.detune);os.connect(f);os.start(t);os.stop(fim+rel+.05)}
  let saida=f;if(o.form){const s=ctx.createGain();for(const [fc,q,gn] of o.form){const b=ctx.createBiquadFilter();b.type="bandpass";b.frequency.value=fc;b.Q.value=q;const bg=ctx.createGain();bg.gain.value=gn;f.connect(b);b.connect(bg);bg.connect(s)}saida=s}
  g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(vol,t+(o.at||.01));if(o.dec)g.gain.linearRampToValueAtTime(vol*o.dec,t+(o.at||.01)+(o.decT||.2));g.gain.setValueAtTime(vol*(o.dec||1),fim);g.gain.linearRampToValueAtTime(0,fim+rel);
  saida.connect(g);g.connect(lado(o.pan,o.dest||bus))}
 const cordas=(t,ms,dur,vol,br=0)=>ms.forEach((m,i)=>voz(t,m,dur,{n:2,det:9,at:.45,rel:.8,f:1500+br,f2:2600+br,fAt:dur*.6,vol,vib:5,vibP:4,pan:(i%2?.35:-.35)}));
 const spic=(t,m,dur,vol)=>voz(t,m,dur,{n:1,at:.006,rel:.09,f:3200,f2:1300,fAt:.09,vol,pan:-.15});
 const trompa=(t,m,dur,vol)=>voz(t,m,dur,{n:2,det:6,at:.07,rel:.25,f:450,f2:2800,fAt:.2,q:1,vol,vib:4.5,vibP:5,pan:.2});
 const violinos=(t,m,dur,vol)=>voz(t,m,dur,{n:2,det:10,at:.12,rel:.35,f:4200,vol,vib:5.5,vibP:8,pan:-.25});
 const coro=(t,ms,dur,vol)=>ms.forEach((m,i)=>voz(t,m,dur,{n:2,det:14,at:.7,rel:1,f:3200,form:[[650,6,1],[1100,7,.8]],vol,pan:(i%2?.5:-.5)}));
 const baixo=(t,m,dur,vol)=>voz(t,m,dur,{n:2,det:5,at:.06,rel:.4,f:700,vol});
 const braam=(t,m,dur,vol)=>{voz(t,m,dur,{n:2,det:12,at:.05,rel:1.2,f:180,f2:1500,fAt:.5,f3:400,q:1.4,vol});voz(t,m-12,dur,{n:2,det:6,at:.05,rel:1.2,f:300,vol:vol*.9})};
 function timpano(t,m,vol){for(const [k,v] of [[1,1],[1.5,.3]]){const o=ctx.createOscillator(),g=ctx.createGain();o.type="sine";o.frequency.setValueAtTime(mtof(m)*k*1.04,t);o.frequency.exponentialRampToValueAtTime(mtof(m)*k,t+.08);
   g.gain.setValueAtTime(vol*v,t);g.gain.exponentialRampToValueAtTime(.0005,t+1.1/k);o.connect(g);g.connect(bus);o.start(t);o.stop(t+1.15)}chiado(t,.09,{tipo:"lowpass",f:500,vol:vol*.6})}
 function taiko(t,vol){const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.setValueAtTime(95,t);o.frequency.exponentialRampToValueAtTime(40,t+.22);g.gain.setValueAtTime(vol,t);g.gain.exponentialRampToValueAtTime(.0008,t+.7);o.connect(g);g.connect(bus);o.start(t);o.stop(t+.75);chiado(t,.2,{tipo:"lowpass",f:260,vol:vol*.9})}
 const caixaMil=(t,vol)=>{chiado(t,.13,{f:2300,q:.8,vol});nota(t,53,.04,{tipo:"triangle",vol:vol*.4,qd:.03,su:0,so:.03})};
 const prato=(t,vol)=>chiado(t,2.6,{tipo:"highpass",f:4200,vol,at:.005});
 function pratoSobe(t,dur,vol){const s=ctx.createBufferSource();s.buffer=ruido;s.loop=true;const f=ctx.createBiquadFilter();f.type="highpass";f.frequency.value=3500;const g=ctx.createGain();g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(vol,t+dur);g.gain.linearRampToValueAtTime(0,t+dur+.03);s.connect(f);f.connect(g);g.connect(bus);s.start(t);s.stop(t+dur+.05)}
 const sino=(t,m,vol)=>{nota(t,m,1.4,{tipo:"sine",vol,at:.003,qd:1.2,su:.02,so:.3});nota(t,m+19,.4,{tipo:"sine",vol:vol*.25,at:.003,qd:.35,su:0,so:.1})};
 const tique_=(t,vol)=>{nota(t,98,.02,{tipo:"sine",vol,at:.001,qd:.02,su:0,so:.02});chiado(t,.015,{tipo:"highpass",f:5000,vol:vol*.6})};
 /* acordes posicionados numa região (sem saltos) */
 const regiao=(c,lo)=>c.map(x=>{while(x<lo)x+=12;while(x>=lo+12)x-=12;return x}).sort((a,b)=>a-b);
 /* padrões de percussão por seção (cada música pode trocar) */
 const PERC={A:{tim:"x.......x.......",tai:""},B:{tim:"x.......x.......",tai:"x..x..x.x...x.x."},C:{tai:"x..x............",tv:.15}};
 const S={
  /* espera / telão: suspense que cresce */
  lobby:{bpm:84,forma:"CABA",ac:[[50,"m"],[46,"M"],[43,"m"],[45,"M"],[50,"m"],[53,"M"],[48,"M"],[45,"M"]],
   mel:["62 - - 65 69 - - 67","65 - - 62 70 - 69 67","67 - 70 - 74 - - 72","73 - - - 69 - - .","74 - - 72 69 - 65 67","69 - - 72 77 - 76 74","72 - 76 - 79 - 77 76","73 - - 76 69 - - ."]},
  corrida:{bpm:148,forma:"ABAB",ac:[[52,"m"],[48,"M"],[50,"M"],[47,"M"],[52,"m"],[48,"M"],[45,"m"],[47,"M"]],
   mel:["64 - 67 71 - 69 67 66","64 - 67 72 - 71 69 67","66 - 69 74 - 72 71 69","71 - - 75 - 78 - .","76 - 74 72 - 71 69 67","72 - 71 69 - 67 66 64","69 - 72 76 - 74 72 71","71 - 75 78 - - 75 ."],
   p:{A:{tim:"x...x...x...x...",tai:"x.......x......."},B:{tim:"x...x...x...x...",tai:"x.x.x.x.x.x.x.xx"}}},
  correnteza:{bpm:126,forma:"ABAB",ac:[[53,"M"],[48,"M"],[50,"m"],[46,"M"],[53,"M"],[48,"M"],[46,"M"],[48,"M"]],
   mel:["65 - 69 72 - 77 - 76","72 - - 67 72 - 74 76","74 - 72 69 - 65 - 67","70 - 69 67 - 65 - 62","65 - 69 72 - 77 - 79","79 - 77 76 - 72 - 76","77 - 74 70 - 74 - 77","79 - - - 72 - 76 ."]},
  arena:{bpm:138,forma:"ABAB",ac:[[48,"m"],[44,"M"],[51,"M"],[46,"M"],[48,"m"],[44,"M"],[53,"m"],[43,"M"]],
   mel:["60 . 60 63 - 67 - 65","63 . 63 68 - 67 - 63","67 . 67 70 - 75 - 74","70 - - 72 74 - - .","72 . 72 75 - 79 - 77","75 . 75 72 - 68 - 72","77 . 77 75 - 72 - 68","71 - - 74 79 - - ."],
   p:{B:{tim:"x...x...x...x...",tai:"x..x..x.x..x..x."}}},
  cabo:{bpm:120,forma:"ABAB",ac:[[43,"m"],[51,"M"],[48,"m"],[50,"M"],[43,"m"],[51,"M"],[53,"M"],[50,"M"]],
   mel:["67 - - 70 74 - 72 70","67 - - 70 75 - 74 72","72 - 70 - 67 - 63 -","66 - 69 - 74 - - .","74 - - 72 70 - 67 -","70 - 72 - 75 - 74 72","72 - 74 - 77 - 75 74","74 - 72 - 69 - 66 ."],
   p:{A:{tim:"x.......x.......",cx:"....x.......x..x"},B:{tim:"x...x...x...x...",tai:"x.......x.......",cx:"x.xxx.x.x.xxx.xx"}}},
  fortaleza:{bpm:112,forma:"ABCB",ac:[[50,"m"],[43,"m"],[46,"M"],[45,"M"],[50,"m"],[48,"M"],[46,"M"],[45,"M"]],
   mel:["62 - 65 - 69 - - 70","69 - 67 - 62 - - .","65 - 70 - 74 - 72 70","69 - - - 73 - - .","74 - - 72 69 - 67 65","67 - 69 - 72 - 76 -","74 - 72 - 70 - 69 67","69 - - - 61 - 64 ."]},
  /* chefão: coro forte e semitons */
  chefe:{bpm:140,forma:"BABB",ac:[[52,"m"],[53,"M"],[52,"m"],[50,"M"],[52,"m"],[53,"M"],[55,"M"],[53,"M"]],
   mel:["64 64 65 - 64 - 71 -","65 65 69 - 72 - 71 -","64 64 67 - 71 - 72 71","69 - - 66 62 - - .","76 76 77 - 76 - 71 -","77 77 76 - 72 - 69 -","71 71 74 - 79 - 77 76","77 - - - 76 - - ."],
   p:{A:{tim:"x...x...x...x...",tai:"x.......x......."},B:{tim:"x.x.x.x.x.x.x.x.",tai:"x..x..x.x..x..x."}}},
  /* voo / espaço: tema que sobe */
  voo:{bpm:108,forma:"ABAB",ac:[[43,"m"],[51,"M"],[46,"M"],[53,"M"],[43,"m"],[51,"M"],[48,"m"],[50,"M"]],
   mel:["67 - - - 70 - 74 -","75 - - 74 70 - - .","70 - - - 74 - 77 -","77 - 75 - 74 - 72 -","74 - - - 79 - - 77","75 - 74 - 70 - 67 -","72 - 75 - 79 - 77 75","74 - - - 66 - 69 ."]},
  penalti:{bpm:124,forma:"ABAB",ac:[[45,"m"],[50,"m"],[53,"M"],[52,"M"],[45,"m"],[50,"m"],[55,"M"],[52,"M"]],
   mel:["69 . 72 76 - 74 72 69","74 . 77 81 - 79 77 74","77 - 76 74 - 72 74 76","76 - - 75 - 71 - .","81 . 79 76 - 72 - 76","77 . 76 74 - 69 - 74","79 - 77 76 - 74 - 72","71 - - 68 - 64 - ."]},
  /* bomba: relógio marcando e suspense */
  bomba:{bpm:112,forma:"CABA",relogio:true,ac:[[45,"m"],[53,"M"],[50,"m"],[52,"M"],[45,"m"],[53,"M"],[47,"d"],[52,"M"]],
   mel:["69 - - - 72 - 71 -","69 - - - 65 - - .","74 - - - 77 - 76 -","71 - - - 68 - - .","76 - - 77 76 - 72 -","77 - - 76 72 - 69 -","74 - 72 - 71 - 68 -","69 - - - - - - ."]},
  /* zumbis: terror, com sininho no suspense */
  zumbi:{bpm:104,forma:"CABA",sinos:true,ac:[[52,"m"],[48,"M"],[45,"m"],[47,"M"],[52,"m"],[48,"M"],[54,"d"],[47,"M"]],
   mel:["64 - - 67 66 - - 63","64 - - 67 72 - 71 -","69 - - 72 71 - - 67","66 - - - 63 - - .","76 - - 79 78 - - 75","76 - 72 - 71 - 67 -","69 - 72 - 75 - 72 -","71 - - - 63 - - ."]},
  /* faroeste em orquestra: galope nas cordas e trompete solo (lá menor, cadência andaluza) */
  duelo:{bpm:92,forma:"CABA",galope:true,ac:[[45,"m"],[43,"M"],[41,"M"],[40,"M"],[45,"m"],[43,"M"],[41,"M"],[40,"M"]],
   mel:["69 - 76 - - - 74 72","74 - 71 - - - 67 69","72 - 69 - 65 - 69 72","71 - - - 68 - 64 -","69 - 76 - - - 79 77","76 - 74 - - - 72 71","72 - 69 - 65 - 64 65","64 - - - - - - ."],
   p:{A:{tim:"x.......x......."},B:{tim:"x.......x.......",tai:"x.......x..x...."}}},
  /* jogos rápidos */
  runner:{bpm:150,forma:"ABAB",vol:.6,ac:[[50,"m"],[46,"M"],[53,"M"],[48,"M"],[50,"m"],[46,"M"],[43,"m"],[45,"M"]],
   mel:["74 . 74 77 - 76 74 72","74 . 74 77 - 79 - 81","82 - 81 79 - 77 - 76","77 - - 76 72 - - .","74 . 74 77 - 76 74 72","74 . 74 77 - 81 - 86","84 - 82 81 - 79 77 76","73 - - 76 81 - - ."],
   p:{A:{tim:"x...x...x...x...",tai:"x.......x......."},B:{tim:"x...x...x...x...",tai:"x.x.x.x.x.x.x.xx"}}},
  cobra:{bpm:116,forma:"CABA",vol:.6,sinos:true,ac:[[43,"m"],[43,"m"],[51,"M"],[50,"M"],[43,"m"],[48,"m"],[51,"M"],[50,"M"]],
   mel:["67 - 70 - 69 - 67 66","67 - - - 62 - - .","63 - 67 - 70 - 69 67","66 - - - 69 - - .","74 - 72 70 - 69 - 67","72 - 70 69 - 67 - 63","63 - 67 70 - 72 74 75","74 - - - 66 - - ."]},
  bomber:{bpm:132,forma:"ABAB",vol:.6,ac:[[48,"m"],[46,"M"],[44,"M"],[43,"M"],[48,"m"],[51,"M"],[53,"M"],[43,"M"]],
   mel:["72 - - 75 79 - 77 75","74 - - 77 82 - 80 79","80 - 79 77 - 75 - 72","74 - - - 71 - 74 .","79 - - 80 79 - 75 72","75 - 79 82 - 84 - 82","81 - 77 81 - 84 - 81","79 - - - 74 - 79 ."],
   p:{A:{tim:"x.......x.......",cx:"....x.......x..x"},B:{tim:"x...x...x...x...",tai:"x.......x.......",cx:"x.xxx.x.x.xxx.xx"}}},
  defesa:{bpm:112,forma:"ABCB",vol:.6,ac:[[52,"m"],[45,"m"],[48,"M"],[47,"M"],[52,"m"],[50,"M"],[48,"M"],[47,"M"]],
   mel:["64 - - 67 71 - - 72","71 - 69 - 64 - - .","67 - 72 - 76 - 74 72","71 - - - 75 - - .","76 - - 74 71 - 69 67","69 - 71 - 74 - 78 -","79 - 76 - 72 - 71 69","71 - - - 63 - 66 ."]},
  espaco:{bpm:120,forma:"CABA",vol:.8,ac:[[53,"m"],[49,"M"],[56,"M"],[51,"M"],[53,"m"],[49,"M"],[46,"m"],[48,"M"]],
   mel:["65 - - - 68 - 72 -","73 - - 72 68 - - .","68 - - - 72 - 75 -","75 - 73 - 72 - 70 -","77 - - - 80 - - 77","73 - 72 - 70 - 68 -","70 - 73 - 77 - 76 73","72 - - - 67 - 72 ."]},
  /* jogos de pensar: calmos, sem tambores e mais baixos */
  enigma:{bpm:90,forma:"CACB",vol:.5,leve:true,sinos:true,ac:[[45,"m"],[53,"M"],[50,"m"],[52,"M"],[45,"m"],[48,"M"],[55,"M"],[52,"M"]],
   mel:["69 - 72 - 76 - 74 72","71 - 69 - 64 - - .","65 - 69 - 72 - 71 69","68 - - - 64 - - .","69 - 72 - 76 - 79 77","76 - 72 - 67 - 72 74","71 - 74 - 79 - 77 74","76 - - - 68 - - ."]},
  oficina:{bpm:100,forma:"CACB",vol:.5,leve:true,sinos:true,ac:[[50,"M"],[47,"m"],[43,"M"],[45,"M"],[50,"M"],[54,"m"],[43,"M"],[45,"M"]],
   mel:["74 - 78 - 81 - 78 76","74 - 71 - 66 - - .","71 - 74 - 79 - 78 76","73 - - - 69 - - .","74 - 78 - 81 - 83 81","78 - 76 - 73 - 74 76","79 - 78 - 76 - 74 73","74 - - - 66 - 69 ."]},
  /* batalha naval: mar épico em ré menor */
  naval:{bpm:104,forma:"CABA",vol:.7,ac:[[50,"m"],[46,"M"],[48,"M"],[50,"m"],[53,"M"],[48,"M"],[46,"M"],[45,"M"]],
   mel:["62 - 65 69 - 67 65 64","65 - - 62 70 - 69 67","67 - 64 60 - 64 67 72","69 - - - 62 - - .","74 - 72 70 - 69 67 65","72 - 69 65 - 67 69 72","70 - 69 67 - 65 64 62","61 - - 64 69 - - ."]},
  /* olimpíada: fanfarra vitoriosa */
  olimpiada:{bpm:108,forma:"ABAB",ac:[[48,"M"],[53,"M"],[55,"M"],[48,"M"],[45,"m"],[53,"M"],[55,"M"],[48,"M"]],
   mel:["72 - 76 79 - 84 - 79","77 - 81 84 - 81 - 77","79 - 83 86 - 83 81 79","84 - - 79 - 76 - .","76 - 79 84 - 83 81 79","77 - 81 84 - 86 - 84","83 - 81 79 - 77 74 71","72 - - - 67 - 72 ."],
   p:{A:{tim:"x.......x.......",cx:"....x.......x..x"},B:{tim:"x...x...x...x...",tai:"x.......x.......",cx:"x.xxx.x.x.xxx.xx"}}}};
 const evMel=str=>{const tk=str.split(/\s+/),ev=[];tk.forEach((x,i)=>{if(x=="-"){if(ev.length&&ev[ev.length-1].fim==i)ev[ev.length-1].fim=i+1}else if(x!=".")ev.push({m:+x,ini:i,fim:i+1})});return ev};
 for(const k in S)S[k].ev=S[k].mel.map(evMel);
 function agenda(){if(!ctx||ctx.state!="running"||!musAtual||!musOn)return;if(modoPre){if(!fio)novoFio();tocaGravado();return}const M=S[musAtual],dp=60/M.bpm/4;if(prox<ctx.currentTime)prox=ctx.currentTime+.05;
  while(prox<ctx.currentTime+1){toca1(M,passo,prox,dp);prox+=dp;passo++}}
 /* um passo de semicolcheia */
 function toca1(M,p,t,dp){const st=p%16,barAbs=Math.floor(p/16),bar=barAbs%8,bloco=Math.floor(barAbs/8);passoMus(M,st,bar,M.forma[bloco%M.forma.length],M.forma[(bloco+1)%M.forma.length],t,dp)}
 function passoMus(M,st,bar,sec,secProx,t,dp){
  const [raiz,q]=M.ac[bar],c=ACORDE[q].map(x=>raiz+x),comp=dp*16,P=Object.assign({},PERC[sec],(M.p||{})[sec]||{}),forte=sec=="B",calmo=sec=="C";
  if(st==0){
   /* fundo de cordas (sempre), contrabaixo e coro no tema */
   cordas(t,regiao(c,55),comp,forte?.05:calmo?.04:.042,forte?900:0);
   const tb=raiz-12-(raiz>=48?12:0);/* raiz grave (mi1 a si1) */
   if(!calmo)baixo(t,tb+12,comp,forte?.055:.045);else voz(t,tb+12,comp,{tipo:"triangle",n:1,at:.4,rel:.6,f:500,vol:.09});
   if(forte)coro(t,regiao(c,64),comp,.03);
   /* começo do tema: prato e o "braam" dos metais graves */
   if(forte&&bar==0){if(M.leve)timpano(t,tb+12,.14);else{prato(t,.09);braam(t,tb+12,comp*2,.05);timpano(t,tb+12,.32)}}
   if(calmo&&M.sinos)[0,1,2].forEach(i=>sino(t+i*dp*3+dp*(bar%2?2:0),regiao(c,79)[i%c.length],.05));}
  /* chegando no tema: prato subindo e rufar do tímpano */
  if(bar==7&&secProx=="B"&&sec!="B"&&!M.leve){if(st==0)pratoSobe(t,comp,.09);if(st>=8)timpano(t,raiz-(raiz>=48?12:0),.06+(st-8)*.02)}
  /* ostinato das cordas graves (a tensão) */
  if(!calmo){const div=M.bpm>=128?2:1;if(st%div==0){const seq=M.galope?[0,0,0,2,0,0,0,2,1,1,1,2,1,1,0,2]:[0,0,2,0,1,0,2,1,0,0,2,0,1,2,1,0];const k=seq[(st/div)%16];
    if(!M.galope||st%4!=1)spic(t,regiao(c,M.galope?47:48)[k],dp*div*.6,(forte?.06:.05)*(M.leve?.6:1))}}
  /* percussão */
  const tr=raiz-(raiz>=48?12:0);/* tímpano: ré2 a lá2 */
  if(M.leve){if(st==0&&bar%2==0)timpano(t,tr,.1)}
  else if(P.tim&&P.tim[st]=="x"&&!(bar==7&&secProx=="B"&&sec!="B"&&st>=8))timpano(t,st%8==4?tr+7:tr,forte?.22:.16);
  if(!M.leve&&P.tai&&P.tai[st]=="x")taiko(t,(P.tv||.26)*(st==0?1.2:1));
  if(P.cx&&P.cx[st]=="x")caixaMil(t,forte?.12:.08);
  if(M.relogio&&st%4==0)tique_(t,st==0?.05:.03);
  /* melodia: trompas no tema (com violinos uma oitava acima), violas em voz baixa na tensão */
  if(st%2==0&&!calmo){const i=st/2;for(const e of M.ev[bar])if(e.ini==i){const d=(e.fim-e.ini)*dp*2*.94,m=e.m;
    if(forte){trompa(t,m>74?m-12:m,d,.075);violinos(t,m>74?m:m+12,d,.028)}else violinos(t,m-12,d,.026)}}}
 /* modo ao vivo (navegador sem gravação): cada música toca num "fio" próprio; ao trocar, o fio antigo some aos poucos */
 function novoBus(){const t=ctx.currentTime;if(bus){const v=bus;v.gain.setValueAtTime(1,t);v.gain.linearRampToValueAtTime(0,t+.4);setTimeout(()=>{v.disconnect();(v.lfos||[]).forEach(l=>{try{l.stop()}catch(e){}})},2500)}montaFio(musG,ctx)}
 /* ---- modo gravado (o normal): cada trecho de 2 compassos é gravado uma vez, em segundo plano (OfflineAudioContext),
    e depois só é repetido. Assim a orquestra inteira quase não usa o processador durante o jogo. ---- */
 const OAC=window.OfflineAudioContext||window.webkitOfflineAudioContext,SR=22050,CAUDA=2.2;
 let modoPre=!!OAC,fio=null,tPed=0,iPed=0,filaR=[],ocupado=false,usoCache=[];const cache={};
 /* ordem dos trechos: para cada bloco da forma (A, B, C…), 4 trechos de 2 compassos; a chave guarda a seção e a próxima (para o rufar antes do tema) */
 const ordem=M=>{const o=[];for(let i=0;i<M.forma.length;i++)for(let k=0;k<4;k++)o.push(M.forma[i]+M.forma[(i+1)%M.forma.length]+k);return o};
 function grava(nome,key){const M=S[nome],dp=60/M.bpm/4,dur=dp*32,k=+key[2],c=new OAC(2,Math.ceil(SR*(dur+CAUDA)),SR),sv={ctx,bus,revIn,ladoE,ladoD,vibL,vibF};
  ctx=c;try{fazRuido(c);const vo=c.createGain();vo.gain.value=M.vol||1;vo.connect(c.destination);montaFio(vo,c);for(let j=0;j<32;j++)passoMus(M,j%16,k*2+(j>>4),key[0],key[1],j*dp,dp)}finally{({ctx,bus,revIn,ladoE,ladoD,vibL,vibF}=sv)}
  return c.startRendering()}
 function pede(nome,key){if((cache[nome]||{})[key]||filaR.some(x=>x[0]==nome&&x[1]==key))return;filaR.push([nome,key]);trabalha()}
 async function trabalha(){if(ocupado)return;ocupado=true;
  while(filaR.length){const i=Math.max(0,filaR.findIndex(x=>x[0]==musAtual)),[nome,key]=filaR.splice(i,1)[0];if((cache[nome]||{})[key])continue;
   try{const b=await grava(nome,key);/* o fim do eco some de leve (sem corte seco) */for(let ch=0;ch<b.numberOfChannels;ch++){const d=b.getChannelData(ch),n=Math.floor(SR*.4);for(let i=0;i<n;i++)d[d.length-1-i]*=i/n}(cache[nome]=cache[nome]||{})[key]=b;usoCache=usoCache.filter(n=>n!=nome);usoCache.push(nome);
    while(usoCache.length>3){const v=usoCache.shift();if(v==musAtual){usoCache.push(v);if(usoCache.length<=3)break;continue}delete cache[v]}}
   catch(e){console.warn("trilha: gravação falhou, tocando ao vivo",e);modoPre=false;if(ctx&&musAtual){novoBus();prox=ctx.currentTime+.08;passo=0}break}}
  ocupado=false}
 function novoFio(){if(!ctx)return;if(fio){const v=fio,t=ctx.currentTime;v.gain.setValueAtTime(v.gain.value,t);v.gain.linearRampToValueAtTime(0,t+.5);setTimeout(()=>{v.fontes.forEach(s=>{try{s.stop()}catch(e){}});v.disconnect()},800)}
  fio=ctx.createGain();fio.fontes=[];fio.connect(musG);iPed=0;tPed=0}
 function tocaGravado(){const M=S[musAtual],dur=60/M.bpm/4*32,seq=ordem(M);
  for(let n=0;n<seq.length;n++)pede(musAtual,seq[(iPed+n)%seq.length]);/* grava tudo, na ordem em que vai tocar */
  for(let g=0;g<4;g++){const key=seq[iPed%seq.length],b=(cache[musAtual]||{})[key],ag=ctx.currentTime;
   if(!b){if(tPed<ag+.1)tPed=ag+.1;return}/* ainda gravando: espera */
   if(tPed>ag+1.5)return;if(tPed<ag)tPed=ag+.05;
   const s=ctx.createBufferSource(),f=fio;s.buffer=b;s.connect(f);s.start(tPed);f.fontes.push(s);s.onended=()=>{const i=f.fontes.indexOf(s);if(i>=0)f.fontes.splice(i,1)};tPed+=dur;iPed++}}
 function toca(nome){if(nome=="lobby"&&/(^|&)olimp(&|$)/.test(location.hash.slice(1)))nome="olimpiada";
  if(!S[nome]){if(musAtual&&ctx){if(modoPre)novoFio();else novoBus()}musAtual=null;return}if(musAtual==nome)return;musAtual=nome;passo=0;
  if(modoPre){filaR=filaR.filter(x=>x[0]==nome);if(musOn)ordem(S[nome]).slice(0,4).forEach(k=>pede(nome,k));if(ctx)novoFio()}/* começa a gravar já, mesmo antes do primeiro clique */
  else if(ctx){novoBus();prox=ctx.currentTime+.08}}
 /* amostra do modo gravado: junta os trechos exatamente como tocam no jogo (para conferir o som) */
 async function amostraGravada(nome,seg,ini=0){const M=S[nome],dur=60/M.bpm/4*32,seq=ordem(M);seq.forEach(k=>pede(nome,k));while(seq.some(k=>!(cache[nome]||{})[k]))await new Promise(r=>setTimeout(r,100));
  const sv={ctx,mestre,musG,sfxG,saida,ana};ctx=new OAC(2,Math.ceil(44100*seg),44100);monta(true);for(let t=.05,i=ini;t<seg;t+=dur,i++){const s=ctx.createBufferSource();s.buffer=cache[nome][seq[i%seq.length]];s.connect(musG);s.start(t)}
  const c=ctx;({ctx,mestre,musG,sfxG,saida,ana}=sv);return c.startRendering()}
 /* amostra: grava alguns segundos de uma música sem tocar (para conferir o som) */
 async function renderiza(nome,seg,inicio=0){const sv={ctx,mestre,musG,sfxG,ruido,bus,revIn,saida,ana,ladoE,ladoD,vibL,vibF};
  ctx=new OAC(2,Math.ceil(44100*seg),44100);bus=null;monta(true);montaFio(musG,ctx);const M=S[nome],dp=60/M.bpm/4;let p=Math.round(inicio/dp);for(let t=.05;t<seg;t+=dp,p++)toca1(M,p,t,dp);
  const buf=await ctx.startRendering();({ctx,mestre,musG,sfxG,ruido,bus,revIn,saida,ana,ladoE,ladoD,vibL,vibF}=sv);return buf}
 /* ---- efeitos (com limite: muitos alunos acertando ao mesmo tempo não viram barulho) ---- */
 function pode(nome,ms){const a=performance.now();if(a-(ult[nome]||0)<ms)return false;ult[nome]=a;return true}
 function efeito(nome,x=0){if(!ctx||ctx.state!="running"||!ligado||calado||!efOn)return;const t=ctx.currentTime+.01,D={dest:sfxG};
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
 function vinheta(nome){if(!ctx||ctx.state!="running"||!VIN[nome]||!efOn)return;const t=ctx.currentTime+.02,alvo=musOn?MV:0,baixo=Math.min(.08,alvo);musG.gain.cancelScheduledValues(t);musG.gain.setValueAtTime(musG.gain.value,t);musG.gain.linearRampToValueAtTime(baixo,t+.1);musG.gain.setValueAtTime(baixo,t+2.2);musG.gain.linearRampToValueAtTime(alvo,t+3);
  /* em metais: trompas e trombones, com tímpano e prato */
  for(const [m,dt,d] of VIN[nome]){voz(t+dt,m,d+.15,{n:2,det:6,at:.04,rel:.45,f:600,f2:2600,fAt:.12,q:1,vol:.08,dest:sfxG,vib:4.5,vibP:5});voz(t+dt,m-12,d+.15,{n:2,det:8,at:.05,rel:.5,f:400,f2:1600,fAt:.2,vol:.07,dest:sfxG})}
  const fim=VIN[nome].reduce((a,[,dt])=>Math.max(a,dt),0);bumbo(t+fim,.6,sfxG);
  if(nome=="vitoria"){chiado(t+fim,2.4,{dest:sfxG,tipo:"highpass",f:4200,vol:.12});chiado(t+.45,2.2,{dest:sfxG,f:1100,q:.4,vol:.16,at:.4})}
  if(nome=="derrota")voz(t+fim,40,1.6,{n:3,det:12,at:.05,rel:1,f:200,f2:900,fAt:.4,f3:250,vol:.08,dest:sfxG})}
 /* contagem regressiva: bip em cada número e um som diferente no "JÁ!"/"LUTA!" */
 function contagem(txt){txt=String(txt);if(txt!=ultCont){ultCont=txt;if(/^\d+$/.test(txt))efeito("bip");else if(txt)efeito(/LUTA/.test(txt)?"gongo":"ja")}return txt}
 function aplica(){if(!mestre)return;const t=ctx.currentTime;mestre.gain.setTargetAtTime(ligado&&!calado?VOL:0,t,.05);musG.gain.cancelScheduledValues(t);musG.gain.setTargetAtTime(musOn?MV:0,t,.05);sfxG.gain.setTargetAtTime(efOn?1:0,t,.05)}
 /* jogo que tem o próprio botão de som: cala ou solta a trilha sem mexer na escolha guardada */
 function silencia(v){calado=!!v;aplica();if(!v&&ligado)inicia()}
 /* libera o som no primeiro clique ou tecla (o navegador exige), sem criar o botão */
 function prepara(){if(preparado)return;preparado=true;addEventListener("pointerdown",()=>{if(ligado&&!calado)inicia()},true);addEventListener("keydown",()=>{if(ligado&&!calado)inicia()},true)}
 function guarda(){ligado=musOn||efOn;try{localStorage.setItem("bip-som",ligado?"1":"0");localStorage.setItem("bip-musica",musOn?"1":"0");localStorage.setItem("bip-efeitos",efOn?"1":"0")}catch(e){}aplica();rotulo();if(ligado)inicia()}
 /* liga ou desliga tudo de uma vez */
 function liga(v){musOn=efOn=!!v;guarda()}
 /* só a música de fundo, ou só os efeitos */
 function musica(v){musOn=!!v;guarda()}
 function efeitos(v){efOn=!!v;guarda()}
 function rotulo(){if(!botaoEl)return;botaoEl.textContent=!ligado?"🔇 Som":musOn&&efOn?"🔊 Som":musOn?"🎵 Só música":"💥 Só efeitos";
  if(painelEl)painelEl.querySelectorAll("[data-som]").forEach(b=>{const on=b.dataset.som=="m"?musOn:efOn;b.setAttribute("aria-checked",on);b.querySelector("i").textContent=on?"Ligado":"Desligado";b.classList.toggle("on",on)})}
 /* botão de som: abre um menu com duas chaves (música de fundo e efeitos); "lugar" muda a posição quando o canto de baixo já tem controles do jogo */
 let painelEl=null;
 function botao(lugar){if(botaoEl)return botaoEl;prepara();if(ligado)inicia();const b=document.createElement("button");b.className="somBt";b.type="button";b.setAttribute("aria-label","Som: escolher música de fundo e efeitos");b.setAttribute("aria-haspopup","true");b.setAttribute("aria-expanded","false");
  b.style.cssText="position:fixed;left:16px;bottom:16px;z-index:9;min-height:40px;padding:6px 14px;border-radius:999px;border:1px solid rgba(255,255,255,.25);background:rgba(10,14,40,.85);color:#fff;font:700 1rem system-ui,sans-serif;cursor:pointer;white-space:nowrap";
  if(lugar)b.style.cssText+=";bottom:auto;min-height:34px;padding:4px 12px;font-size:.85rem;"+lugar;
  const p=document.createElement("div");p.className="somPainel";p.hidden=true;p.setAttribute("role","group");p.setAttribute("aria-label","Som");
  p.style.cssText="position:fixed;z-index:10;width:250px;padding:10px;border-radius:16px;border:1px solid rgba(255,255,255,.22);background:rgba(10,14,40,.96);color:#fff;font:600 .95rem system-ui,sans-serif;box-shadow:0 12px 30px rgba(0,0,0,.45);display:grid;gap:6px";
  const linha=(k,ic,tx,sub)=>`<button type="button" role="switch" data-som="${k}" style="display:grid;grid-template-columns:1.6em 1fr auto;align-items:center;gap:8px;width:100%;text-align:left;padding:9px 10px;border-radius:12px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:#fff;font:inherit;cursor:pointer"><span style="font-size:1.2rem">${ic}</span><span>${tx}<small style="display:block;color:#b9c3e6;font-weight:500;font-size:.78rem">${sub}</small></span><i style="font-style:normal;font-size:.78rem;font-weight:800;padding:3px 8px;border-radius:99px"></i></button>`;
  p.innerHTML=`<b style="font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;color:#b9c3e6;padding:2px 4px">Som</b>`+linha("m","🎵","Música de fundo","a trilha de orquestra")+linha("e","💥","Efeitos","tiros, explosões, acertos");
  const pinta=()=>p.querySelectorAll("[data-som]").forEach(x=>{const on=x.classList.contains("on"),i=x.querySelector("i");i.style.background=on?"#2fd47a":"rgba(255,255,255,.14)";i.style.color=on?"#062a14":"#dfe6ff";x.style.borderColor=on?"rgba(47,212,122,.6)":"rgba(255,255,255,.18)"});
  p.addEventListener("click",e=>{const x=e.target.closest("[data-som]");if(!x)return;e.stopPropagation();if(x.dataset.som=="m")musica(!musOn);else efeitos(!efOn);pinta()});
  const fecha=()=>{if(p.hidden)return;p.hidden=true;b.setAttribute("aria-expanded","false");if(document.activeElement&&p.contains(document.activeElement)||document.activeElement==b)document.activeElement.blur()};
  const abre=()=>{const r=b.getBoundingClientRect(),W=innerWidth,H=innerHeight;p.hidden=false;const h=p.offsetHeight,w=p.offsetWidth;
   p.style.left=Math.max(8,Math.min(W-w-8,r.left+r.width/2-w/2))+"px";p.style.top=(r.top>H/2?Math.max(8,r.top-h-8):Math.min(H-h-8,r.bottom+8))+"px";b.setAttribute("aria-expanded","true")};
  b.onclick=e=>{e.stopPropagation();if(p.hidden)abre();else fecha()};
  addEventListener("pointerdown",e=>{if(!p.hidden&&!p.contains(e.target)&&e.target!=b)fecha()},true);
  addEventListener("keydown",e=>{if(e.key=="Escape")fecha()},true);
  document.body.appendChild(b);document.body.appendChild(p);botaoEl=b;painelEl=p;rotulo();pinta();return b}
 return {inicia,toca,efeito,vinheta,contagem,botao,liga,musica,efeitos,silencia,prepara,get ligado(){return ligado&&!calado},get musicaOn(){return ligado&&!calado&&musOn},get efeitosOn(){return ligado&&!calado&&efOn},get ctx(){return ctx},get musica(){return musAtual},get gravado(){return modoPre},prontos:n=>Object.keys(cache[n]||{}).length,renderiza,amostraGravada,gravacao(){/* só para gerar a amostra de áudio */if(!gravar&&saida){gravar=ctx.createMediaStreamDestination();saida.connect(gravar)}return gravar},nivel(){if(!ana)return 0;const d=new Float32Array(ana.fftSize);ana.getFloatTimeDomainData(d);let m=0;for(const x of d)m=Math.max(m,Math.abs(x));return m},S}})();
window.TRILHA=TRILHA;
