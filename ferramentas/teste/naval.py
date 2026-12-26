"""Bip Batalha Naval: treino (digitar coordenadas, mira com linhas dos eixos, ponto repetido, fora do mar, afundar tudo),
Desafio ao vivo (professor cria a sala, 2 alunos com a MESMA frota, quem afunda tudo sai com "Frota afundada", ranking e pódio)
e prova da Olimpíada no telão (celulares pelo tempo real local, mesma frota sorteada pelo telão, classificação e medalhas).
uso: python3 ferramentas/teste/naval.py PASTA_DAS_IMAGENS"""
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
def db(q):return subprocess.run(['psql','-h','/tmp','-p','5433','-U','postgres','-d','bip','-At','-c',q],capture_output=True,text=True).stdout.strip()
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
async def ctx(b,w=1280,h=800,mob=False):
    c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob)
    async def rt(r):
        u=r.request.url
        if u.startswith(B):await r.continue_()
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
    return [f for f in P.frames if 'naval.html' in f.url][0]
AFUNDA="(()=>{let n=0;for(const s of __n.frota)for(const [x,y] of s.pts){__n.atira(x,y);n++}return n})()"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        # ---------------- treino ----------------
        c1,T,eT=await ctx(b,1366,820)
        await T.goto(B+'/naval.html');await T.wait_for_selector('#sStart:not([hidden])')
        await T.screenshot(path=OUT+'nv-inicio.png')
        await T.click('#bComeca');await T.wait_for_function("__n.estado=='jogo'")
        fr=await T.evaluate('__n.frota')
        check('frota com 5 navios e 17 pontos',len(fr)==5 and sum(len(s['pts']) for s in fr)==17,[len(s['pts']) for s in fr])
        pts=[tuple(q) for s in fr for q in s['pts']]
        check('todos os navios dentro do mar (−5 a 5)',all(-5<=x<=5 and -5<=y<=5 for x,y in pts))
        viz=all(not((x2,y2) in set(pts) and any((x2,y2) in [tuple(q) for q in s2['pts']] for s2 in fr if s2 is not s)) for s in fr for x,y in s['pts'] for x2 in (x-1,x,x+1) for y2 in (y-1,y,y+1))
        check('navios não encostam um no outro (nem na diagonal)',viz)
        agua=next((x,y) for x in range(-5,6) for y in range(-5,6) if (x,y) not in set(pts))
        # digitar no teclado: -3 , 2 Enter (agua)
        def tx(v):return ('-' if v<0 else '')+str(abs(v))
        for k in tx(agua[0]):await T.keyboard.press(k)
        await T.keyboard.press(',')
        for k in tx(agua[1]):await T.keyboard.press(k)
        await T.wait_for_timeout(300)
        check('a mira mostra o par antes do tiro',await T.evaluate('__n.ent')=={'x':tx(agua[0]),'y':tx(agua[1]),'slot':'y'},await T.evaluate('__n.ent'))
        d=await T.inner_text('#dica');check('a dica explica cada número (direita/esquerda, cima/baixo)',('direita' in d or 'esquerda' in d or 'eixo' in d) and ('cima' in d or 'baixo' in d or 'eixo' in d),d)
        await T.screenshot(path=OUT+'nv-mira.png')
        await T.keyboard.press('Enter');await T.wait_for_timeout(300)
        check('tiro na água: conta 1 tiro e avisa "Água"',await T.evaluate('__n.tiros')==1 and 'Água' in await T.inner_text('#aviso'),await T.inner_text('#aviso'))
        check('água tira 10 pontos, sem ficar negativo',await T.evaluate('__n.pts')==0)
        r=await T.evaluate(f'__n.atira({agua[0]},{agua[1]})');check('ponto repetido não gasta tiro',r=='repetido' and await T.evaluate('__n.tiros')==1)
        r=await T.evaluate('__n.atira(6,0)');check('fora do mar não gasta tiro',r=='fora' and 'vai de' in await T.inner_text('#aviso'))
        await T.keyboard.press('7');await T.wait_for_timeout(200);check('tecla 7 avisa que o mar vai até 5',('vai de' in await T.inner_text('#aviso')))
        await T.keyboard.press('Backspace');await T.keyboard.press('Backspace')
        s0=fr[0]['pts'][0];r=await T.evaluate(f'__n.atira({s0[0]},{s0[1]})');await T.wait_for_timeout(250)
        check('acerto: +100 e aviso "Acertou!"',r=='acerto' and await T.evaluate('__n.pts')==100 and 'Acertou' in await T.inner_text('#aviso'))
        await T.screenshot(path=OUT+'nv-acerto.png')
        for q in fr[4]['pts']:r=await T.evaluate(f'__n.atira({q[0]},{q[1]})')
        await T.wait_for_timeout(250)
        check('afundou o destróier: aviso e risco na lista da frota',r=='afundou' and 'Afundou' in await T.inner_text('#aviso') and await T.locator('.frota span.foi').count()==1)
        await T.screenshot(path=OUT+'nv-afundou.png')
        await T.evaluate(AFUNDA);await T.wait_for_selector('#sFim:not([hidden])',timeout=5000)
        check('afundou tudo: tela de fim com tiros, precisão e tempo',('Frota afundada' in await T.inner_text('#fTit')) and await T.inner_text('#fTir')!='0')
        await T.screenshot(path=OUT+'nv-fim.png')
        check('treino sem erros na página',not eT,eT)
        # celular: teclado de coordenadas
        c2,M,eM=await ctx(b,390,844,True)
        await M.goto(B+'/naval.html');await M.click('#bComeca');await M.wait_for_function("__n.estado=='jogo'")
        await M.click('[data-k="-"]');await M.click('[data-k="3"]');await M.click('[data-k="2"]');await M.wait_for_timeout(200)
        check('celular: teclado monta (−3, 2)',await M.evaluate('__n.ent')=={'x':'-3','y':'2','slot':'y'},await M.evaluate('__n.ent'))
        await M.screenshot(path=OUT+'nv-cel.png')
        await M.click('#bFogo');await M.wait_for_timeout(300);check('celular: FOGO atira',await M.evaluate('__n.tiros')==1)
        larg=await M.evaluate('document.documentElement.scrollWidth<=innerWidth+1');check('celular: nada sai da tela na largura',larg)
        bx=await M.locator('#cv').bounding_box();tc=await M.locator('#teclas').bounding_box()
        check('celular: o mar não fica embaixo do teclado',bx['y']+bx['height']<=tc['y']+2,(bx,tc))
        await c1.close();await c2.close()

        # ---------------- Desafio ao vivo ----------------
        cP,PR,eP=await ctx(b,1366,860)
        await PR.goto(B+'/professor.html')
        await PR.click('#toUp');await PR.fill('#upName','Prof. Naval');await PR.fill('#upEmail','naval@escola.br');await PR.fill('#upPass','segredo123');await PR.click('#bUp')
        await PR.wait_for_selector('#scrTurmas:not([hidden])');await PR.fill('#tNome','7º N');await PR.click('#bTurma');await PR.wait_for_selector('#scrTurma:not([hidden])')
        tid=db("select id from turmas where nome='7º N'");db(f"update turmas set foco=true,aberta=true where id='{tid}'")
        A=aluno(tid,'Ana','#e0408f');D=aluno(tid,'Davi','#2f9bff')
        await PR.click('#bAoVivo');await PR.wait_for_selector('#aoTel:not([hidden])')
        i=await PR.evaluate("([...document.querySelectorAll('[data-aoj]')].find(b=>b.textContent.includes('Batalha Naval'))||{dataset:{}}).dataset.aoj")
        check('painel do professor: Batalha Naval na lista do Desafio ao vivo',i is not None,i)
        await PR.click(f'[data-aoj="{i}"]');await PR.click('#aoCria');await PR.wait_for_selector('.codigo')
        cod=(await PR.inner_text('.codigo')).strip()
        check('banco aceita a sala da Batalha Naval (código de 4 números)',len(cod)==4 and cod.isdigit(),cod)
        cA,SA,eA=await ctx(b);cD,SD,eD=await ctx(b,390,844,True)
        FA=await entra(SA,*A,'Ana','#e0408f',cod);FD=await entra(SD,*D,'Davi','#2f9bff',cod)
        await PR.wait_for_function("document.querySelectorAll('#aoGente > div').length==2",timeout=10000)
        check('alunos esperam na sala',await FA.is_visible('.aov'))
        await PR.click('#aoGo')
        await FA.wait_for_function("__n.estado=='jogo'",timeout=20000);await FD.wait_for_function("__n.estado=='jogo'",timeout=20000)
        fa=await FA.evaluate('JSON.stringify(__n.frota)');fd=await FD.evaluate('JSON.stringify(__n.frota)')
        check('Desafio ao vivo: a mesma frota para todos',fa==fd)
        await FD.evaluate('__n.atira(0,0)')
        await FA.evaluate(AFUNDA);await FA.wait_for_function("document.querySelector('.aov') && !document.querySelector('.aov').hidden && document.querySelector('.aov').textContent.includes('Frota afundada')",timeout=12000)
        check('quem afunda tudo vê "Frota afundada!" e a posição',True)
        await SA.screenshot(path=OUT+'nv-ao-fora.png')
        await PR.wait_for_timeout(3000)
        await PR.screenshot(path=OUT+'nv-ao-telao.png')
        await PR.click('#aoFim');await PR.wait_for_selector('#aoPod .podium',timeout=15000)
        await FD.wait_for_function("document.querySelector('.aov') && document.querySelector('.aov').textContent.includes('FIM DO DESAFIO')",timeout=15000)
        t=await FD.inner_text('.aov');check('pódio: Davi em 2º',('2º' in t),t[:120])
        await SD.screenshot(path=OUT+'nv-ao-podio-cel.png')
        check('Desafio ao vivo sem erros nas páginas',not eA and not eD and not eP,(eA,eD,eP))
        await cA.close();await cD.close();await cP.close()

        # ---------------- Olimpíada (telão + celulares pelo tempo real local) ----------------
        cT,TV,eTV=await ctx(b,1600,900)
        await TV.goto(B+'/naval.html?local');await TV.evaluate("localStorage.setItem('bip-olimp-t1',JSON.stringify({etapas:['naval'],i:0,pts:{},modo:'tabuada'}))")
        await TV.goto(B+'/naval.html?local&tv=1#telao&sala=t1&cod=4321&olimp');await TV.wait_for_selector('#tLob:not([hidden])')
        async def aba():
            pg=await cT.new_page();await pg.set_viewport_size({'width':390,'height':844});er=[];pg.on('pageerror',lambda e:er.append(str(e)));return pg,er
        C1,e1=await aba();C2,e2=await aba()
        await C1.goto(B+'/naval.html?local&sala=t1&nome=Lia#p-lia&ao&olimp');await C2.goto(B+'/naval.html?local&sala=t1&nome=Rui#p-rui&ao&olimp')
        await TV.wait_for_function("document.querySelectorAll('#tRaias span').length==2",timeout=10000)
        check('Olimpíada: o telão mostra os 2 alunos conectados',True)
        check('Olimpíada: selo da prova no telão',('Olimpíada' in await TV.inner_text('#tLob')))
        await TV.screenshot(path=OUT+'nv-tv-lobby.png')
        await TV.click('#tGo');await C1.wait_for_function("__n.estado=='jogo'",timeout=12000);await C2.wait_for_function("__n.estado=='jogo'",timeout=12000)
        check('Olimpíada: a mesma frota nos dois celulares',await C1.evaluate('JSON.stringify(__n.frota)')==await C2.evaluate('JSON.stringify(__n.frota)'))
        await C2.evaluate('__n.atira(0,0)');await C1.evaluate(AFUNDA);await TV.wait_for_timeout(1500)
        rk=await TV.inner_text('#tPlaca');check('telão: classificação ao vivo com Lia em 1º',rk.strip().startswith('1º')and 'Lia' in rk.split('\n')[1] if '\n' in rk else 'Lia' in rk,rk[:80])
        check('telão: aviso de frota afundada',('afundou' in await TV.inner_text('#tFeed')))
        await TV.screenshot(path=OUT+'nv-tv-jogo.png')
        await TV.evaluate('__nt.termina()');await TV.wait_for_selector('#tPod:not([hidden])')
        o=await TV.evaluate("JSON.parse(localStorage.getItem('bip-olimp-t1'))")
        lia=[v for v in o['pts'].values() if v['nome']=='Lia']
        check('Olimpíada: Lia ganha ouro e 1 ponto por acerto + 15',bool(lia) and lia[0]['o']==1 and lia[0]['pts']==17+15,o['pts'])
        check('Olimpíada: botão para ver o resultado',('Olimpíada' in await TV.inner_text('#tPod .acts')))
        await C1.wait_for_function("document.getElementById('mT').textContent.includes('1º')",timeout=8000)
        check('celular da Lia: "1º lugar!"',True)
        await TV.screenshot(path=OUT+'nv-tv-podio.png');await C1.screenshot(path=OUT+'nv-tv-cel.png')
        check('Olimpíada sem erros nas páginas',not eTV and not e1 and not e2,(eTV,e1,e2))
        await b.close()
    print(f'\n{len(ok)} passaram, {len(bad)} falharam')
asyncio.run(main())
