/* Confere a opção "só sons, sem música" da trilha (fonte/comum/trilha.js), sem navegador:
   uso: node ferramentas/teste/trilha_musica.js
   Imita o Web Audio, a página e o localStorage, aperta os botões 🔊 Som e 🎵 Música e confere
   o volume da música, os efeitos, a escolha guardada e que a música não é tocada quando está desligada. */
const fs=require("fs"),path=require("path");
const SRC=fs.readFileSync(path.join(__dirname,"..","..","fonte","comum","trilha.js"),"utf8");
let ok=0,bad=0;const check=(n,c,info="")=>{if(c){ok++;console.log("  ✓ "+n)}else{bad++;console.log("  ✗ "+n+(info?" — "+info:""))}};

function carrega(guardado={}){
 const store=Object.assign({},guardado),ouvintes={},timers=[],criados={osc:0,gain:0};let musG=null,gains=[];
 const param=v=>({value:v,setValueAtTime(x){this.value=x},linearRampToValueAtTime(x){this.value=x},exponentialRampToValueAtTime(x){this.value=x},setTargetAtTime(x){this.value=x},cancelScheduledValues(){}});
 const no=extra=>Object.assign({connect(){},disconnect(){}},extra);
 class AC{constructor(){this.state="running";this.currentTime=0;this.sampleRate=44100;this.destination=no()}
  createGain(){criados.gain++;const g=no({gain:param(1)});gains.push(g);return g}
  createOscillator(){criados.osc++;return no({type:"",frequency:param(440),detune:param(0),start(){},stop(){}})}
  createBiquadFilter(){return no({type:"",frequency:param(0),Q:param(0),gain:param(0)})}
  createDynamicsCompressor(){return no({threshold:param(0),knee:param(0),ratio:param(0),attack:param(0),release:param(0)})}
  createWaveShaper(){return no({})}createAnalyser(){return no({fftSize:0,getFloatTimeDomainData(){}})}
  createConvolver(){return no({})}createStereoPanner(){return no({pan:param(0)})}
  createBufferSource(){return no({start(){},stop(){}})}
  createBuffer(c,l){const d=new Float32Array(l);return {getChannelData:()=>d}}
  resume(){return Promise.resolve()}}
 const el=tag=>({tag,style:{cssText:"",opacity:"",textDecoration:""},children:[],attrs:{},textContent:"",title:"",onclick:null,
  setAttribute(k,v){this.attrs[k]=String(v)},appendChild(c){this.children.push(c);return c}});
 const body=el("body");
 const win={AudioContext:AC,localStorage:{getItem:k=>k in store?store[k]:null,setItem:(k,v)=>{store[k]=String(v)}},
  addEventListener:(t,f)=>{(ouvintes[t]=ouvintes[t]||[]).push(f)},location:{hash:""},performance:{now:()=>Date.now()},console};
 win.window=win;
 const doc={createElement:el,body};
 const fn=new Function("window","document","localStorage","addEventListener","location","setInterval","setTimeout","performance","console",SRC+"\nreturn TRILHA;");
 const T=fn(win,doc,win.localStorage,win.addEventListener,win.location,(f)=>{timers.push(f);return timers.length},()=>0,win.performance,console);
 /* o gain da música é o que fica com o valor .6 (ou 0) logo depois do mestre */
 const acha=()=>{if(!musG){const g=gains.find(g=>Math.abs(g.gain.value-.6)<1e-9||g.gain.value===0);musG=g}return musG};
 return {T,store,body,criados,timers,ouvintes,gains,acha};}

console.log("Música e som ligados (padrão)");
let A=carrega();const g=A.T.botao();A.T.toca("runner");
const [bs,bm]=g.children;
check("aparecem dois botões no canto: Som e Música",g.children.length==2&&/Som/.test(bs.textContent)&&/Música/.test(bm.textContent),bs.textContent+" | "+bm.textContent);
check("o grupo fica no lugar do botão antigo (canto de baixo)",/position:fixed/.test(g.style.cssText)&&/bottom:16px/.test(g.style.cssText));
check("música ligada no começo",A.T.musicaLigada===true&&bm.attrs["aria-pressed"]=="true");
// o volume da música é o 2º gain criado depois do mestre (mestre, musG, sfxG)
const musGain=A.gains.find(g=>Math.abs(g.gain.value-.6)<1e-9);
check("volume da música no normal (0,6)",!!musGain);
const antes=A.criados.osc;A.timers[0]();check("com música ligada, notas são tocadas",A.criados.osc>antes);

console.log("Aperta 🎵 Música (tirar só a música)");
bm.onclick();
check("volume da música vai a zero",musGain.gain.value===0,musGain.gain.value);
check("o som geral continua ligado (efeitos tocam)",A.T.ligado===true);
check("a escolha fica guardada (bip-musica = 0)",A.store["bip-musica"]==="0");
check("botão mostra 'Sem música' riscado",/Sem música/.test(bm.textContent)&&bm.style.textDecoration=="line-through"&&bm.attrs["aria-pressed"]=="false");
check("o botão de Som continua '🔊 Som'",bs.textContent=="🔊 Som");
let o=A.criados.osc;A.T.efeito("laser");check("um efeito ainda toca",A.criados.osc>o);
o=A.criados.osc;A.T.ctx.currentTime+=5;A.timers[0]();A.timers[0]();check("sem música, nenhuma nota é tocada (poupa o processador)",A.criados.osc===o);
o=A.criados.osc;A.T.vinheta("vitoria");check("a vinheta de vitória (efeito) ainda toca",A.criados.osc>o);
check("depois da vinheta a música continua em zero",musGain.gain.value===0,musGain.gain.value);

console.log("Aperta 🎵 de novo (volta a música)");
bm.onclick();
check("volume da música volta a 0,6",Math.abs(musGain.gain.value-.6)<1e-9,musGain.gain.value);
o=A.criados.osc;A.T.ctx.currentTime+=5;A.timers[0]();check("as notas voltam a tocar",A.criados.osc>o);
check("guardado bip-musica = 1",A.store["bip-musica"]==="1");

console.log("Aperta 🔊 Som (desliga tudo, como antes)");
bs.onclick();
check("som todo desligado e guardado (bip-som = 0)",A.T.ligado===false&&A.store["bip-som"]==="0");
check("botão mostra '🔇 Som' e a Música fica apagadinha",bs.textContent=="🔇 Som"&&bm.style.opacity==".55");
o=A.criados.osc;A.T.efeito("laser");check("efeitos calados",A.criados.osc===o);

console.log("Nova visita: escolha guardada vale em todos os jogos");
let B=carrega({"bip-musica":"0"});const g2=B.T.botao("top:64px;left:12px");B.T.toca("cobra");
check("entra com a música desligada",B.T.musicaLigada===false&&/Sem música/.test(g2.children[1].textContent));
check("posição própria do jogo continua valendo",/top:64px/.test(g2.style.cssText)&&/bottom:auto/.test(g2.style.cssText));
check("botões menores quando o jogo pede outra posição",/min-height:34px/.test(g2.children[0].style.cssText));
const z=B.gains.find(x=>x.gain.value===0);check("volume da música começa em zero",!!z);
o=B.criados.osc;B.timers[0]();check("e nenhuma nota é tocada",B.criados.osc===o);
o=B.criados.osc;B.T.efeito("bip");check("mas os efeitos tocam",B.criados.osc>o);

console.log("Som todo desligado e o aluno liga a música");
let C=carrega({"bip-som":"0","bip-musica":"0"});const g3=C.T.botao();
g3.children[1].onclick();
check("ligar a música liga o som também",C.T.ligado===true&&C.T.musicaLigada===true&&C.store["bip-som"]==="1");

console.log("Robô e Bipuzzle (botão de som próprio): a música segue a escolha");
let D=carrega({"bip-musica":"0"});D.T.prepara();D.T.silencia(false);D.T.toca("oficina");D.T.inicia();
o=D.criados.osc;D.timers[0]();check("Robô com música desligada: nenhuma nota",D.criados.osc===o);
D.T.ligaMusica(true);o=D.criados.osc;D.T.ctx.currentTime+=5;D.timers[0]();check("ligando pela opção 'Música', a trilha volta",D.criados.osc>o);

console.log("Outra aba muda a escolha");
let E=carrega();const g4=E.T.botao();E.T.toca("runner");const mg=E.gains.find(g=>Math.abs(g.gain.value-.6)<1e-9);
E.ouvintes.storage.forEach(f=>f({key:"bip-musica",newValue:"0"}));
check("a música desliga também nesta aba",E.T.musicaLigada===false&&mg.gain.value===0&&/Sem música/.test(g4.children[1].textContent));

console.log(`\n${ok} certos, ${bad} errados`);process.exit(bad?1:0);
