"""Desafio ao vivo: professor cria a sala, 3 alunos entram (2 no computador, 1 no celular), todos começam juntos,
a mesma partida para todos, placar ao vivo, quem cai vê a posição, o último a cair encerra, pódio e erros da turma.
Depois uma rodada de Snake. Testa também: código errado, aluno de outra turma, sem pausa, sem gastar energia,
quem fecha o jogo conta como eliminado, morte súbita aos 8 min e fim aos 10 min."""
import asyncio,sys,json,subprocess,time
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
THREE=open('/home/claude/trabalho/lib/three.min.js').read()
def db(q):return subprocess.run(['psql','-h','/tmp','-p','5433','-U','postgres','-d','bip','-At','-c',q],capture_output=True,text=True).stdout.strip()
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
ARGS=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader']
async def ctx(b,w=1280,h=800,mob=False):
    c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob)
    async def rt(r):
        u=r.request.url
        if 'three.min.js' in u:await r.fulfill(body=THREE,content_type='application/javascript')
        elif u.startswith(B):await r.continue_()
        else:await r.abort()
    await c.route('**/*',rt);pg=await c.new_page();pg.set_default_timeout(15000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));return c,pg,errs
def aluno(tid,ap,cor):
    aid=db(f"insert into alunos(turma_id,apelido,nome_real,cor,pin_hash,ultimo_acesso) values('{tid}','{ap}','Aluno {ap}','{cor}','x',now()) returning id").split('\n')[0]
    tok=db(f"insert into sessoes(aluno_id) values('{aid}') returning token").split('\n')[0]
    return aid,tok
async def entra(P,aid,tok,ap,cor,codigo):
    pid='c'+aid.replace('-','')
    prof=json.dumps([{'id':pid,'name':ap,'color':cor,'cloud':{'token':tok,'turma':{'nome':'7º A','codigo':'X'},'apelido':ap,'vista':0}}])
    await P.goto(B+'/');await P.evaluate("([p,id])=>{localStorage.setItem('bipsite-profiles',p);localStorage.setItem('bipsite-cur',id)}",[prof,pid])
    await P.goto(B+'/');await P.wait_for_selector('#scrMenu:not([hidden])')
    await P.click('#bAoVivo');await P.fill('#aoCod',codigo);await P.click('#aoOk')
    await P.wait_for_selector('#play:not([hidden])');await P.wait_for_timeout(1500)
    return P.frame_locator('#frame'),[f for f in P.frames if 'runner.html' in f.url or 'snake.html' in f.url][0]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        cP,PR,eP=await ctx(b,1366,860)
        await PR.goto(B+'/professor.html')
        await PR.click('#toUp');await PR.fill('#upName','Prof. Ao Vivo');await PR.fill('#upEmail','aovivo@escola.br');await PR.fill('#upPass','segredo123');await PR.click('#bUp')
        await PR.wait_for_selector('#scrTurmas:not([hidden])');await PR.fill('#tNome','7º A');await PR.click('#bTurma');await PR.wait_for_selector('#scrTurma:not([hidden])')
        tid=db("select id from turmas where nome='7º A'");db(f"update turmas set foco=true,aberta=true where id='{tid}'")
        outra=db(f"insert into turmas(professor_id,nome,codigo,aberta) select professor_id,'Outra','ZZZZZ2',true from turmas where id='{tid}' returning id").split('\n')[0]
        A=[aluno(tid,'Ana','#e0408f'),aluno(tid,'Davi','#2f9bff'),aluno(tid,'Lia','#2fd47a')];X=aluno(outra,'Fora','#999999')
        # professor cria a sala
        await PR.click('#bAoVivo');await PR.wait_for_selector('#aoTel:not([hidden])')
        check('telão do desafio: 10 jogos (com o Bip Zombies e a Batalha Naval) + Maratona + Correnteza + 100 metros + Arena + Cabo + Fortaleza + Olimpíada + Voo + Pênalti + Bomba + Duelo',await PR.evaluate("document.querySelectorAll('[data-aoj]').length")==21)
        await PR.screenshot(path='/home/claude/trabalho/painel-tv.png')
        await PR.screenshot(path=OUT+'ao-escolha.png')
        await PR.click('[data-aoj="0"]');await PR.click('#aoCria');await PR.wait_for_selector('.codigo')
        cod=(await PR.inner_text('.codigo')).strip();check('sala criada com código de 4 números',len(cod)==4 and cod.isdigit(),cod)
        check('Começar desligado sem alunos',await PR.is_disabled('#aoGo'))
        # código errado e aluno de outra turma
        cs,S1,e1=await ctx(b)
        pidX='c'+X[0].replace('-','')
        await S1.goto(B+'/');await S1.evaluate("([p,id])=>{localStorage.setItem('bipsite-profiles',p);localStorage.setItem('bipsite-cur',id)}",[json.dumps([{'id':pidX,'name':'Fora','color':'#999999','cloud':{'token':X[1],'turma':{'nome':'Outra','codigo':'ZZZZZ2'},'apelido':'Fora','vista':0}}]),pidX])
        await S1.goto(B+'/');await S1.wait_for_selector('#scrMenu:not([hidden])');await S1.click('#bAoVivo')
        await S1.fill('#aoCod','0000' if cod!='0000' else '1111');await S1.click('#aoOk');await S1.wait_for_function("document.getElementById('aoErr').textContent.length>3")
        check('código errado: avisa',('Não achei essa sala' in await S1.inner_text('#aoErr')),await S1.inner_text('#aoErr'))
        await S1.fill('#aoCod',cod);await S1.click('#aoOk');await S1.wait_for_function("document.getElementById('aoErr').textContent.includes('outra turma')")
        check('aluno de outra turma não entra',True);await cs.close()
        # perfil sem turma: explica
        cs,S1,e1=await ctx(b)
        await S1.goto(B+'/');await S1.evaluate("localStorage.setItem('bipsite-profiles',JSON.stringify([{id:'loc1',name:'Bia',color:'#f00'}]));localStorage.setItem('bipsite-cur','loc1')")
        await S1.goto(B+'/');await S1.wait_for_selector('#scrMenu:not([hidden])');await S1.click('#bAoVivo')
        check('perfil só do aparelho: explica que precisa entrar na turma','entre na sua turma' in await S1.inner_text('#aoTx') and await S1.is_hidden('#aoCod'));await cs.close()
        # 3 alunos entram
        C=[];F=[];E=[]
        for i,(ap,cor,mob) in enumerate([('Ana','#e0408f',False),('Davi','#2f9bff',False),('Lia','#2fd47a',True)]):
            c,pg,er=await ctx(b,390 if mob else 1100,844 if mob else 720,mob);C.append((c,pg));E.append(er)
            fl,fr=await entra(pg,A[i][0],A[i][1],ap,cor,cod);F.append(fr)
        await F[0].wait_for_selector('.aov:not([hidden])')
        t=await F[0].inner_text('.aov');check('aluno vê a sala de espera com o jogo e os colegas','Esperando o professor' in t and 'Tabuada' in t,t[:200])
        await PR.wait_for_function("document.querySelectorAll('#aoGente > div').length==3",timeout=8000)
        g=await PR.inner_text('#aoGente');check('telão mostra os 3 alunos com o Bip de cada um',all(n in g for n in ['Ana','Davi','Lia']) and await PR.evaluate("document.querySelectorAll('#aoGente svg').length")>=3,g)
        await F[1].wait_for_function("document.querySelector('.aov').innerText.includes('Lia')",timeout=8000)
        check('na espera o aluno vê quem já entrou','Lia' in await F[1].inner_text('.aov'))
        await PR.screenshot(path=OUT+'ao-espera.png');await C[2][1].screenshot(path=OUT+'ao-espera-cel.png')
        # começa
        await PR.click('#aoGo')
        await PR.wait_for_function("document.getElementById('aoCd')&&!document.getElementById('aoCd').hidden",timeout=6000);check('telão faz a contagem',True)
        for f in F:await f.wait_for_function("state=='run'",timeout=20000)
        # setas funcionam logo no começo, sem o aluno clicar no jogo (ele digitou o código no menu)
        l0=await F[0].evaluate("Bip.lane");await C[0][1].keyboard.press('ArrowLeft' if l0>0 else 'ArrowRight');await asyncio.sleep(.4)
        check('setas funcionam logo que começa, sem clicar no jogo',await F[0].evaluate("Bip.lane")!=l0,(l0,await F[0].evaluate("Bip.lane")))
        await C[1][1].evaluate("document.getElementById('bAoVivo').focus()");l1=await F[1].evaluate("Bip.lane")
        await C[1][1].keyboard.press('ArrowLeft' if l1>0 else 'ArrowRight');await asyncio.sleep(.4)
        check('mesmo se o foco voltar para o menu, a tecla chega ao jogo',await F[1].evaluate("Bip.lane")!=l1,(l1,await F[1].evaluate("Bip.lane")))
        ts=[await f.evaluate("performance.timeOrigin+performance.now()") for f in F]
        inicio=[await f.evaluate("AOVIVO.t()") for f in F]
        check('os 3 começam juntos (diferença menor que 1,5 s)',max(inicio)-min(inicio)<1.5,inicio)
        qs=[await f.evaluate("S.q.txt") for f in F];check('a mesma primeira conta para todos',len(set(qs))==1,qs)
        lay=[await f.evaluate("JSON.stringify(curso.filter(o=>o.tipo!='estrela').map(o=>[o.tipo,o.lane,Math.round(o.z-gates[0].G.position.z)]))") for f in F]
        check('os mesmos obstáculos para todos',len(set(lay))==1,lay)
        check('energia: começa mesmo com Modo foco e energia zero',all([await f.evaluate("state=='run'") for f in F]))
        await F[0].press('body','p') if False else None
        await F[0].evaluate("document.dispatchEvent(new KeyboardEvent('keydown',{key:'p'}))");await asyncio.sleep(.3)
        check('no desafio não dá para pausar',await F[0].evaluate("state")=='run')
        # Ana acerta tudo, Davi erra, Lia acerta um pouco
        BOT="(errar)=>{window._iv=setInterval(()=>{const g=gates.find(x=>!x.done);if(!g||state!='run')return;let a=g.q.ok;if(errar)a=(a+1)%3;if(Bip.lane<a)move(1);else if(Bip.lane>a)move(-1)},60)}"
        await F[1].evaluate("S.lives=1;drawLives()");await F[0].evaluate(BOT,False);await F[1].evaluate(BOT,True);await F[2].evaluate(BOT,False)
        await F[1].wait_for_function("state=='end'",timeout=120000)
        await F[1].wait_for_selector('.aov:not([hidden]) >> text=Você caiu',timeout=8000)
        t=await F[1].inner_text('.aov');check('quem cai vê "Você caiu!", a posição e quantos ainda jogam','Você caiu' in t and 'Ainda jogando' in t and 'º de 3' in t,t[:300])
        await C[1][1].screenshot(path=OUT+'ao-caiu.png')
        await PR.wait_for_function("document.getElementById('aoVivos')&&document.getElementById('aoVivos').textContent.includes('2 de 3')",timeout=10000)
        check('telão: jogando 2 de 3, e Davi aparece como caiu',('caiu' in await PR.inner_text('#aoLista')))
        await F[0].wait_for_function("S.ok>=2",timeout=90000);await asyncio.sleep(3)
        h=await F[0].inner_text('.aovh');check('placar ao vivo no jogo (AO VIVO · posição)','AO VIVO' in h and 'º' in h,h)
        await PR.screenshot(path=OUT+'ao-jogando.png');await C[0][1].screenshot(path=OUT+'ao-jogando-aluno.png')
        # Lia fecha o jogo (sem sinal): conta como eliminada
        await F[2].evaluate("clearInterval(window._iv)");await C[2][0].close()
        db(f"update aovivo_jogadores set visto=now()-interval '40 seconds' where aluno_id='{A[2][0]}'")
        await PR.wait_for_function("document.getElementById('aoVivos').textContent.includes('1 de 3')",timeout=10000);check('quem fecha o jogo conta como eliminado',True)
        # morte súbita (8 min) e fim (10 min): adianta o relógio da sala
        db(f"update aovivo_salas set inicio=inicio-interval '481 seconds' where codigo='{cod}' and estado='jogando'")
        try:await F[0].wait_for_function("S.morte===true",timeout=60000)
        except Exception as e:print('DEBUG',await F[0].evaluate("[state,S.morte,AOVIVO.t(),AOVIVO.morte(),AOVIVO.fase(),S.ok,S.lives,gates.length,curso.length]"),db("select estado,inicio,now() from aovivo_salas order by criado_em desc limit 1"));raise
        check('aos 8 minutos: morte súbita (1 vida)',await F[0].evaluate("S.lives<=1"))
        await PR.wait_for_function("!document.getElementById('aoMorte').hidden",timeout=6000);check('telão mostra a morte súbita',True)
        db(f"update aovivo_salas set inicio=inicio-interval '120 seconds' where codigo='{cod}' and estado='jogando'")
        await F[0].wait_for_function("state=='end'",timeout=20000);check('aos 10 minutos o jogo acaba sozinho',True)
        await PR.wait_for_selector('#aoPod .podium',timeout=12000)
        pod=await PR.inner_text('#aoPod');check('fim: pódio com Ana em 1º','Ana' in pod.split('1º')[0] or await PR.evaluate("AO.jogadores[0].apelido")=='Ana',pod)
        er=await PR.inner_text('#aoErrs');check('fim: o que a turma mais errou (contas de verdade)','×' in er or '÷' in er,er)
        await F[0].wait_for_selector('.aov:not([hidden]) >> text=FIM DO DESAFIO',timeout=10000)
        t=await F[0].inner_text('.aov');check('aluno vê o fim: "Você venceu!" e o pódio','Você venceu' in t,t[:200])
        await PR.screenshot(path=OUT+'ao-fim.png');await C[0][1].screenshot(path=OUT+'ao-fim-aluno.png')
        rec=await F[0].evaluate("JSON.parse(localStorage.getItem(RKEY))");check('Bipcoins e recorde salvos como numa corrida normal',(rec.get('runs') or 0)>=1)
        check('sem erros de script (Runner)',not E[0] and not E[1],(E[0]+E[1])[:3])
        # botão voltar fecha o jogo
        await F[0].click('#aoVolta');await C[0][1].wait_for_selector('#play[hidden]',state='attached',timeout=6000);check('"← Mundo do Bip" volta ao menu',True)
        # rodada de Snake
        await PR.click('#aoNovo');await PR.click('[data-aoj="2"]');await PR.click('#aoCria');await PR.wait_for_selector('.codigo')
        cod2=(await PR.inner_text('.codigo')).strip();check('novo desafio tem outro código e a sala anterior fecha',cod2!=cod and db(f"select estado from aovivo_salas where codigo='{cod}' order by criado_em limit 1")=='fim')
        F2=[]
        for i,(c,pg) in enumerate(C[:2]):
            ap=['Ana','Davi'][i];await pg.evaluate("if(!document.getElementById('play').hidden)closeGame()");await pg.wait_for_timeout(400)
            await pg.click('#bAoVivo');await pg.fill('#aoCod',cod2);await pg.click('#aoOk');await pg.wait_for_selector('#play:not([hidden])');await pg.wait_for_timeout(1500)
            F2.append([f for f in pg.frames if 'snake.html' in f.url][0])
        await PR.wait_for_function("document.querySelectorAll('#aoGente > div').length==2",timeout=8000);await PR.click('#aoGo')
        for f in F2:await f.wait_for_function("state=='run'",timeout=20000)
        await asyncio.sleep(.5)
        vs=[await f.evaluate("JSON.stringify([S.rule.t,tokens.map(t=>t.v).sort((a,b)=>a-b)])") for f in F2]
        check('Snake: mesma regra e mesmos números para todos',len(set(vs))==1,vs)
        check('Snake: placar ao vivo aparece',('AO VIVO' in await F2[0].inner_text('.aovh')))
        await F2[1].evaluate("S.lives=1;drawLives();eat(tokens.find(t=>t.ok));eat(tokens.find(t=>t.ok));S.lives=1;const w=tokens.find(t=>!t.ok);if(w)eat(w);else over()")
        await F2[0].evaluate("eat(tokens.find(t=>t.ok));eat(tokens.find(t=>t.ok));eat(tokens.find(t=>t.ok))")
        await asyncio.sleep(3.5)
        await PR.click('#aoFim');await PR.wait_for_selector('#aoPod .podium',timeout=12000)
        check('professor encerra: o jogo acaba para quem ainda jogava',await F2[0].evaluate("state")=='end' or (await F2[0].wait_for_function("state=='end'",timeout=8000)) is not None)
        pod=await PR.inner_text('#aoPod');check('Snake: pódio em vagões','vag' in pod,pod)
        await PR.screenshot(path=OUT+'ao-fim-snake.png')
        check('sem erros de script (professor)',not eP,eP[:3])
        check('sem erros de script (Snake)',not E[0] and not E[1],(E[0]+E[1])[:3])
        await b.close()
    print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
