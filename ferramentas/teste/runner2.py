"""Bip Runner, mecânicas do trecho livre: pular, rolar, barreiras, trens com rampa, estrelas, tropeço com o Bug, skate e foguete.
Regra central testada: obstáculo NUNCA tira vida e a pista até o portal fica limpa enquanto a conta está na tela."""
import asyncio,sys
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
THREE=open('/tmp/claude-0/-home-claude/45cd848e-0f4f-57b8-918c-4bd4556fe55d/scratchpad/lib/three.min.js').read()
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
async def ctx(b,w=1366,h=800,mob=False):
    c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob)
    async def rt(r):
        u=r.request.url
        if 'three.min.js' in u:await r.fulfill(body=THREE,content_type='application/javascript')
        elif u.startswith(B):await r.continue_()
        else:await r.abort()
    await c.route('**/*',rt);pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));return c,pg,errs
# "laboratório": tira portais e pista, para montar cada situação na mão
LAB="(()=>{gates.forEach(dropGate);gates=[];limpaCurso();S.querQ=false;bug.t=0;S.skate=0;S.fog=0;S.trop=0;S.est=0;Bip.lane=1;Bip.x=0;Bip.y=0;Bip.vy=0;rol=0;stumble=0;S.speed=11})()"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader'])
        c,P,errs=await ctx(b)
        await P.goto(B+'/');await P.evaluate("localStorage.setItem('bipsite-profiles',JSON.stringify([{id:'t1',name:'Ana',color:'#f00'}]));localStorage.setItem('bipsite-cur','t1')")
        await P.goto(B+'/runner.html#p-t1');await P.wait_for_timeout(1500)
        await P.click('#bGo');await P.wait_for_timeout(4000)
        check('primeira conta na tela',' = ?' in await P.inner_text('#qt'))
        r=await P.evaluate("(()=>{const g=gates.find(x=>!x.done);return {gz:g.G.position.z,perto:curso.filter(o=>o.tipo!='marca'&&o.z>g.G.position.z-2).length,marca:curso.some(o=>o.tipo=='marca'&&o.z<g.G.position.z)}})()")
        check('pista até o portal está LIMPA (nada entre o Bip e o portal)',r['perto']==0,r)
        check('o trecho livre já está planejado depois do portal',r['marca'],r)
        # deixa o robô acertar a 1ª conta e olha o trecho livre
        await P.evaluate("window._iv=setInterval(()=>{const g=gates.find(x=>!x.done);if(g&&state=='run'){if(Bip.lane<g.q.ok)move(1);else if(Bip.lane>g.q.ok)move(-1)}},60)")
        await P.wait_for_function("S.ok>=1",timeout=20000);await P.wait_for_timeout(1500)
        check('no trecho livre a caixa da conta some',await P.evaluate("$('q').style.visibility")=='hidden' and await P.evaluate("!gates.some(g=>!g.done)"))
        check('barreira baixa avisa como pular',await P.evaluate("VISTO.has('baixa')") or await P.evaluate("!curso.some(o=>o.tipo=='baixa')"))
        await P.screenshot(path=OUT+'r2-livre.png')
        await P.wait_for_function("gates.some(g=>!g.done)",timeout=15000)
        check('depois do trecho livre vem a próxima conta',' = ?' in await P.inner_text('#qt') and await P.evaluate("$('q').style.visibility")=='visible')
        check('nenhum obstáculo tirou vida',await P.evaluate("S.lives")==3,await P.evaluate("[S.lives,S.trop]"))
        await P.evaluate("clearInterval(window._iv)")
        # gerador: 300 trechos sem conflito
        r=await P.evaluate("""(()=>{const bk=curso;curso=[];const out={limpo:true,livre:true,tremFim:true,ini:true,trens:0,alta:0,baixa:0};const sv={...S};
          for(let k=0;k<300;k++){S.ciclo=k%12;S.speed=11+(k%7)*1.6;const gz=-60;const a=curso.length;planeja(gz);const novo=curso.slice(a);const v=S.speed;
           const marca=novo.find(o=>o.tipo=='marca').z;
           novo.forEach(o=>{if(['baixa','alta','trem','rampa'].includes(o.tipo)&&o.z>gz-7.9)out.ini=false;if(o.tipo=='trem'){out.trens++;if(o.z-o.len<marca+v*.85)out.tremFim=false}if(o.tipo=='alta')out.alta++;if(o.tipo=='baixa')out.baixa++;
            if((o.tipo=='baixa'||o.tipo=='alta')&&o.z<marca+v*.55)out.limpo=false});
           const linhas={};novo.filter(o=>o.tipo=='baixa'||o.tipo=='alta').forEach(o=>{(linhas[o.z.toFixed(2)]=linhas[o.z.toFixed(2)]||new Set()).add(o.lane)});
           for(const z in linhas){const zz=+z,trens=novo.filter(o=>o.tipo=='trem'&&zz<=o.z+(o.rampa?RAMPA+1.4:v*.55)&&zz>=o.z-o.len-v*.55).map(o=>o.lane);const bloq=new Set([...linhas[z],...trens]);if(bloq.size>=3)out.livre=false}
           novo.forEach(tiraPeca);curso.length=a}
          curso=bk;Object.assign(S,sv);return out})()""")
        check('gerador: obstáculos só no trecho livre, longe do portal anterior e da próxima conta',r['ini'] and r['limpo'],r)
        check('gerador: toda fileira deixa pelo menos 1 faixa livre',r['livre'],r)
        check('gerador: trens acabam antes da próxima conta',r['tremFim'] and r['trens']>20,r)
        check('gerador: tem barreiras de pular e de rolar',r['alta']>50 and r['baixa']>50,r)
        await P.evaluate(LAB)
        # pulo e rolagem
        await P.keyboard.press('ArrowUp');await P.wait_for_timeout(180);y=await P.evaluate("Bip.y")
        check('↑ pula',y>.6,y);await P.wait_for_timeout(700);check('e volta ao chão',await P.evaluate("Bip.y")<.02)
        await P.keyboard.press(' ');await P.wait_for_timeout(150);check('espaço também pula',await P.evaluate("Bip.y")>.4);await P.wait_for_timeout(700)
        await P.keyboard.press('ArrowDown');await P.wait_for_timeout(120);check('↓ rola (cambalhota: o Bip gira para frente, sem amassar)',await P.evaluate("rol>0&&P.inner.rotation.x>.3&&Math.abs(P.g.scale.x-P.g.scale.y)<.01"),await P.evaluate("[rol,P.inner.rotation.x,P.g.scale.x,P.g.scale.y]"))
        await P.wait_for_timeout(700)
        # barreira baixa: bater = tropeço, sem perder vida; pular = passa
        await P.evaluate("add({tipo:'baixa',lane:1,z:-4})");await P.wait_for_timeout(700)
        check('bater na barreira baixa: tropeça, NÃO perde vida e o Bug aparece',await P.evaluate("S.trop==1&&S.lives==3&&bug.t>0"),await P.evaluate("[S.trop,S.lives,bug.t]"))
        await P.wait_for_timeout(400);await P.screenshot(path=OUT+'r2-bug.png')
        await P.evaluate(LAB);await P.evaluate("add({tipo:'baixa',lane:1,z:-8})");await P.wait_for_function("curso[0].z>-3.6");await P.keyboard.press('ArrowUp');await P.wait_for_timeout(700)
        check('pulando, passa por cima da barreira baixa',await P.evaluate("S.trop")==0)
        await P.evaluate(LAB);await P.evaluate("add({tipo:'alta',lane:1,z:-8})");await P.wait_for_function("curso[0].z>-3.6");await P.keyboard.press('ArrowDown');await P.wait_for_timeout(700)
        check('rolando, passa por baixo da barreira alta',await P.evaluate("S.trop")==0)
        await P.evaluate(LAB);await P.evaluate("add({tipo:'alta',lane:1,z:-3.5})");await P.keyboard.press('ArrowUp');await P.wait_for_timeout(700)
        check('pulando, a barreira alta pega o Bip (tem que rolar)',await P.evaluate("S.trop")==1)
        # Bug pega as estrelas no 2º tropeço
        await P.evaluate("S.est=12;drawEst();add({tipo:'baixa',lane:1,z:-3})");await P.wait_for_timeout(600)
        check('2º tropeço com o Bug perto: ele pega as estrelas (vida continua)',await P.evaluate("S.est==0&&S.lives==3"),await P.evaluate("[S.est,S.lives]"))
        check('aviso do Bug pegando',('Bug' in await P.inner_text('#toast')),await P.inner_text('#toast'))
        # estrelas
        await P.evaluate(LAB);await P.evaluate("linhaEstrelas(1,-3,-9,.8)");await P.wait_for_timeout(1200)
        check('passar pelas estrelas pega todas',await P.evaluate("S.est")==4 and '4' in await P.inner_text('#estr'),await P.evaluate("S.est"))
        await P.evaluate(LAB);await P.evaluate("linhaEstrelas(0,-3,-9,.8)");await P.wait_for_timeout(1200)
        check('estrelas de outra faixa não contam',await P.evaluate("S.est")==0)
        # trem com rampa: sobe, corre no teto, pega estrelas lá em cima e desce no fim
        await P.evaluate(LAB);await P.evaluate("add({tipo:'rampa',lane:1,z:-2});add({tipo:'trem',lane:1,z:-7,len:12,rampa:true});linhaEstrelas(1,-8,-17,TETO+.85)")
        await P.wait_for_timeout(1100);y=await P.evaluate("Bip.y");await P.screenshot(path=OUT+'r2-trem.png')
        check('rampa leva o Bip para o teto do trem',abs(y-2)<.05,y)
        await P.wait_for_timeout(900);check('no teto pega as estrelas',await P.evaluate("S.est")>=5,await P.evaluate("S.est"))
        await P.wait_for_timeout(800);check('no fim do trem o Bip desce ao chão, sem tropeço',await P.evaluate("Bip.y<.05&&S.trop==0"),await P.evaluate("[Bip.y,S.trop]"))
        # trem sem rampa de frente: tropeça e vai para a faixa livre
        await P.evaluate(LAB);await P.evaluate("add({tipo:'trem',lane:1,z:-3,len:10})");await P.wait_for_timeout(600)
        check('de frente com o trem: tropeça, desvia de faixa e NÃO perde vida',await P.evaluate("S.trop==1&&Bip.lane!=1&&S.lives==3"),await P.evaluate("[S.trop,Bip.lane,S.lives]"))
        # esbarrar no lado do trem
        await P.evaluate(LAB);await P.evaluate("add({tipo:'trem',lane:2,z:4,len:14})");await P.keyboard.press('ArrowRight');await P.wait_for_timeout(100)
        check('trocar de faixa para o lado do trem: esbarra e fica na faixa',await P.evaluate("Bip.lane==1&&S.trop==1"),await P.evaluate("[Bip.lane,S.trop]"))
        # skate e foguete pelos acertos seguidos
        await P.evaluate(LAB);await P.evaluate("S.combo=4;const q=pergunta(0);const g=makeGate(q,-1);gates.push(g);Bip.lane=q.ok;Bip.x=laneX(q.ok)")
        await P.wait_for_timeout(1100);check('5 acertos seguidos dão o skate',await P.evaluate("S.skate>0&&skateM.visible")and 'Skate' in await P.inner_text('#pw'))
        await P.evaluate("gates.forEach(dropGate);gates=[];limpaCurso();add({tipo:'baixa',lane:Bip.lane,z:-3})");await P.wait_for_timeout(600)
        check('o skate protege de 1 tropeço (e acaba)',await P.evaluate("S.trop==0&&S.skate==0&&bug.t==0"),await P.evaluate("[S.trop,S.skate,bug.t]"))
        await P.evaluate(LAB);await P.evaluate("S.combo=9;const q=pergunta(0);const g=makeGate(q,-1);gates.push(g);Bip.lane=q.ok;Bip.x=laneX(q.ok)")
        await P.wait_for_timeout(1700);r=await P.evaluate("[S.fog,Bip.y,curso.filter(o=>o.tipo=='estrela').length+S.est]")
        check('10 acertos seguidos dão o foguete: o Bip voa',r[0]>0 and r[1]>4,r);await P.screenshot(path=OUT+'r2-foguete.png')
        await P.evaluate("gates.forEach(dropGate);gates=[];add({tipo:'baixa',lane:Bip.lane,z:-3});add({tipo:'alta',lane:Bip.lane,z:-6})");await P.wait_for_timeout(900)
        check('voando, passa por cima de tudo e pega estrelas no ar',await P.evaluate("S.trop==0&&S.est>0"),await P.evaluate("[S.trop,S.est]"))
        await P.wait_for_timeout(4500);check('o foguete acaba e o Bip pousa',await P.evaluate("S.fog==0&&Bip.y<.05"),await P.evaluate("[S.fog,Bip.y]"))
        # fim: estrelas na tela final e recorde de estrelas
        await P.evaluate("S.est=17;S.lives=1;drawLives();const q=pergunta(0);const g=makeGate(q,-1);gates.push(g);Bip.lane=(q.ok+1)%3;Bip.x=laneX(Bip.lane)")
        await P.wait_for_selector('#sEnd:not([hidden])',timeout=8000)
        check('tela final mostra as estrelas e o recorde',('17' in await P.inner_text('#eEst')) and 'recorde' in await P.inner_text('#eEstS'))
        rec=await P.evaluate("JSON.parse(localStorage.getItem('bipsite-runner:t1'))")
        check('recorde de estrelas salvo, sem mexer nos pontos da tabuada',rec['best'].get('estrelas')==17 and 'tabuada' in rec['best'],rec['best'])
        sc=await P.evaluate("S.score");check('Bipcoins continuam vindo só dos pontos da matemática (1 a cada 8 pontos, estrelas não contam)',f'+{sc//8} Bipcoins' in await P.inner_text('#eCoin'),(sc,await P.inner_text('#eCoin')))
        # treino: sem obstáculos
        await P.click('#bMenu');await P.click('[data-modo="treino"]');await P.click('#bGo');await P.wait_for_timeout(4000)
        r=await P.evaluate("(()=>{let n=0;for(let k=0;k<50;k++){const a=curso.length;planeja(-60);n+=curso.slice(a).filter(o=>['baixa','alta','trem','rampa'].includes(o.tipo)).length}return n})()")
        check('modo treino: só estrelas, sem barreiras nem trens',r==0,r)
        check('sem erros (computador)',not errs,errs[:3]);await c.close()
        # celular
        c,P,errs=await ctx(b,390,844,True)
        await P.goto(B+'/runner.html');await P.wait_for_timeout(1200);await P.click('#bGo');await P.wait_for_timeout(4000)
        check('celular: botões ◀ ▼ ▲ ▶',all([await P.is_visible(x) for x in ['#tL','#tD','#tU','#tR']]))
        await P.evaluate(LAB)
        T="""(([t,x,y])=>document.getElementById('cv').dispatchEvent(new PointerEvent(t,{bubbles:true,pointerId:3,pointerType:'touch',clientX:x,clientY:y,isPrimary:true})))"""
        await P.evaluate(T,['pointerdown',200,500]);await P.evaluate(T,['pointermove',200,440]);await P.wait_for_timeout(150)
        check('deslizar para cima pula (na hora, sem esperar soltar o dedo)',await P.evaluate("Bip.y")>.4);await P.evaluate(T,['pointerup',200,440]);await P.wait_for_timeout(700)
        await P.evaluate(T,['pointerdown',200,400]);await P.evaluate(T,['pointermove',200,470]);check('deslizar para baixo rola',await P.evaluate("rol>0"));await P.evaluate(T,['pointerup',200,470]);await P.wait_for_timeout(700)
        await P.evaluate(T,['pointerdown',200,500]);await P.evaluate(T,['pointermove',270,505]);check('deslizar para o lado troca de faixa',await P.evaluate("Bip.lane")==2);await P.evaluate(T,['pointerup',270,505])
        await P.tap('#tU');await P.wait_for_timeout(120);check('botão ▲ pula',await P.evaluate("Bip.y")>.3);await P.wait_for_timeout(700)
        await P.evaluate("add({tipo:'rampa',lane:Bip.lane,z:-2});add({tipo:'trem',lane:Bip.lane,z:-7,len:14,rampa:true});add({tipo:'baixa',lane:(Bip.lane+1)%3,z:-9});add({tipo:'alta',lane:(Bip.lane+2)%3,z:-14});linhaEstrelas(Bip.lane,-8,-19,TETO+.85)")
        await P.wait_for_timeout(1300);await P.screenshot(path=OUT+'r2-cel.png')
        check('celular sem rolagem lateral',await P.evaluate("document.documentElement.scrollWidth")<=390)
        check('sem erros (celular)',not errs,errs[:3]);await c.close();await b.close()
    print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
