"""Bip Dupla: dois alunos em abas diferentes (?local usa BroadcastChannel), sala por código, piloto e navegador,
rota marcada, troca de papéis a cada 5 portais, erro do navegador, fim da partida com Bipcoins para os dois,
sala cheia para um terceiro, saída do colega e o layout no celular."""
import asyncio,sys,re
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
THREE=open('/home/claude/trabalho/lib/three.min.js').read()
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
async def pagina(ctx,url):
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(url);await pg.wait_for_timeout(700);return pg,errs
async def espera_longe(A):
    for _ in range(100):
        if await A.evaluate('__d.G.bs[0]&&(__d.G.bs[0].t-__d.G.T)>1.8'):return
        await A.wait_for_timeout(100)
async def joga_portal(A,Bp,piloto,nav,certo=True):
    """o navegador responde (certo ou errado) e o piloto vai para a pista do portal certo"""
    await espera_longe(A)
    b=await A.evaluate('__d.G.bs[0]')
    alvo=b['c'];eu=await piloto.evaluate('__d.meuL')
    while eu!=alvo:
        await piloto.evaluate(f'__d.muda({1 if alvo>eu else -1})');eu=await piloto.evaluate('__d.meuL')
    r=b['n'][b['c']] if certo else b['n'][b['c']]+1
    for ch in str(r):await nav.evaluate(f'__d.tecla("{ch}")')
    await nav.evaluate('__d.tecla("OK")')
    i0=await A.evaluate('__d.G.i')
    for _ in range(200):
        await A.wait_for_timeout(100)
        if await A.evaluate('__d.G.i')>i0 or await A.evaluate('__d.G.fim'):break
    return b
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(args=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader'])
        ctx=await br.new_context(viewport={'width':1100,'height':760})
        async def rt(r):
            u=r.request.url
            if 'three.min.js' in u:await r.fulfill(body=THREE,content_type='application/javascript')
            elif u.startswith(B):await r.continue_()
            else:await r.abort()
        await ctx.route('**/*',rt)
        A,ea=await pagina(ctx,B+'/dupla.html?local&nome=Ana#p-ana')
        Bt,eb=await pagina(ctx,B+'/dupla.html?local&nome=Beto#p-beto')
        check('a tela inicial explica piloto e navegador',await A.is_visible('#bCria') and 'Navegador' in await A.inner_text('.papeis'))
        await A.click('#bCria');await A.wait_for_timeout(500)
        cod=await A.inner_text('#sCod')
        check('criar sala mostra um código de 4 números',re.fullmatch(r'\d{4}',cod) is not None,cod)
        check('começar fica bloqueado até o colega entrar',await A.is_disabled('#bComeca'))
        await A.screenshot(path=OUT+'dupla-sala.png')
        await Bt.fill('#eCod',cod);await Bt.click('#bEntra');await Bt.wait_for_timeout(1500)
        check('o colega entra com o código e vê quem criou',await Bt.is_visible('#sSala') and 'Ana' in await Bt.inner_text('#j1n'))
        check('quem criou vê o colega e pode começar','Beto' in await A.inner_text('#j2n') and not await A.is_disabled('#bComeca'))
        # sala cheia
        C,ec=await pagina(ctx,B+'/dupla.html?local&nome=Caio#p-caio')
        await C.fill('#eCod',cod);await C.click('#bEntra');await C.wait_for_timeout(1500)
        check('um terceiro aluno recebe "sala já tem dois"','dois jogadores' in await C.inner_text('#iAviso'),await C.inner_text('#iAviso'))
        await C.close()
        await A.click('[data-m="tabuada"]')
        await A.evaluate('window.ACEL=1.6');await Bt.evaluate('window.ACEL=1.6')
        await A.click('#bComeca');await A.wait_for_timeout(1200)
        check('a partida começa nas duas abas',await A.evaluate('__d.estado')=='jogo' and await Bt.evaluate('__d.estado')=='jogo')
        check('quem criou começa como piloto e o colega como navegador',await A.evaluate('__d.souPiloto()') and not await Bt.evaluate('__d.souPiloto()'))
        await A.evaluate('__d.G.esc=40')  # o teste não desvia das pedras: escudos extras
        check('só o navegador vê a conta',await Bt.is_visible('#pNav') and not await A.is_visible('#pNav') and await A.is_visible('#pPil'))
        await A.wait_for_timeout(600)
        await Bt.screenshot(path=OUT+'dupla-nav.png');await A.screenshot(path=OUT+'dupla-piloto.png')
        # 1º portal: navegador (colega) acerta, rota marca para o piloto
        await espera_longe(A)
        b=await A.evaluate('__d.G.bs[0]')
        alvo=b['c']
        while await A.evaluate('__d.meuL')!=alvo:await A.evaluate(f'__d.muda({1 if alvo>await A.evaluate("__d.meuL") else -1})')
        r=b['n'][b['c']]
        for ch in str(r):await Bt.evaluate(f'__d.tecla("{ch}")')
        await Bt.evaluate('__d.tecla("OK")');await A.wait_for_timeout(300)
        check('a resposta certa do navegador marca o portal para o piloto',await A.evaluate('__d.G.bs[0].mk')==1)
        await A.screenshot(path=OUT+'dupla-marcado.png')
        for _ in range(200):
            await A.wait_for_timeout(100)
            if await A.evaluate('__d.G.i')>b['i']:break
        ult=await A.evaluate('__d.G.ev.filter(e=>e.k=="certo").pop()||null')
        check('passar pelo portal certo dá pontos para a dupla',ult is not None and ult['i']==b['i'] and ult['ganho']>=15,ult)
        await Bt.wait_for_timeout(400)
        check('o colega vê os mesmos pontos',await Bt.evaluate('__d.G.pts')==await A.evaluate('__d.G.pts'))
        while await A.evaluate('__d.G.i')<5:await joga_portal(A,Bt,A,Bt)
        await A.wait_for_timeout(600)
        check('depois de 5 portais os papéis trocam',not await A.evaluate('__d.souPiloto()') and await Bt.evaluate('__d.souPiloto()'))
        check('o aviso de troca aparece','Trocar' in await Bt.inner_text('#grande'))
        await Bt.screenshot(path=OUT+'dupla-troca.png')
        # agora o colega pilota e quem criou navega; navegador erra uma vez
        await espera_longe(A)
        b=await A.evaluate('__d.G.bs[0]')
        alvo=b['c']
        while await Bt.evaluate('__d.meuL')!=alvo:await Bt.evaluate(f'__d.muda({1 if alvo>await Bt.evaluate("__d.meuL") else -1})')
        for ch in str(b['n'][b['c']]+1):await A.evaluate(f'__d.tecla("{ch}")')
        await A.evaluate('__d.tecla("OK")');await A.wait_for_timeout(300)
        check('resposta errada do navegador não marca e avisa',await A.evaluate('__d.G.bs[0].mk')==0 and 'Não é esse' in await A.inner_text('#nEst'))
        c0=await A.evaluate('__d.G.certos');await joga_portal(A,Bt,Bt,A)
        check('com o colega pilotando, o portal certo também conta',await A.evaluate('__d.G.certos')==c0+1,(c0,await A.evaluate('__d.G.certos')))
        # deixa a nave bater até acabar
        await A.evaluate('__d.G.esc=2')
        for _ in range(400):
            await A.wait_for_timeout(150)
            if await A.evaluate('__d.estado')=='fim' and await Bt.evaluate('__d.estado')=='fim':break
            b=await A.evaluate('__d.G.bs[0]||null')
            if b:
                pil=Bt if await Bt.evaluate('__d.souPiloto()') else A
                errado=(b['c']+1)%3;eu=await pil.evaluate('__d.meuL')
                if eu!=errado:await pil.evaluate(f'__d.muda({1 if errado>eu else -1})')
        await A.wait_for_timeout(1800)
        check('a partida termina nas duas abas quando os escudos acabam',await A.is_visible('#sFim') and await Bt.is_visible('#sFim'))
        ra=await A.evaluate("JSON.parse(localStorage.getItem(BIPV.runKey('ana')))");rb=await Bt.evaluate("JSON.parse(localStorage.getItem(BIPV.runKey('beto')))")
        check('os dois ganham Bipcoins e o recorde é salvo',sum(ra['wcoins'].values())>0 and sum(rb['wcoins'].values())>0 and ra['best']['dupla']>0,(ra.get('wcoins'),rb.get('wcoins')))
        check('as contas do navegador ficam registradas',ra['tot']['dupla']['bad']>=1 and rb['tot']['dupla']['ok']>=3,(ra['tot'],rb['tot']))
        await A.screenshot(path=OUT+'dupla-fim.png')
        # jogar de novo e o colega sair
        await A.click('#bDeNovo');await A.wait_for_timeout(1200)
        check('jogar de novo recomeça para os dois',await A.evaluate('__d.estado')=='jogo' and await Bt.evaluate('__d.estado')=='jogo')
        await Bt.click('#sair');await A.wait_for_timeout(1200)
        check('quando o colega sai, quem ficou é avisado','saiu' in await A.inner_text('#fTxt'),await A.inner_text('#fTxt'))
        check('sem erros nas páginas',not ea and not eb,(ea+eb)[:3])
        # menu e celular
        M=await br.new_context(viewport={'width':390,'height':800},is_mobile=True,has_touch=True);await M.route('**/*',rt)
        m1,em=await pagina(M,B+'/dupla.html?local&nome=Ana#p-ana2');await m1.screenshot(path=OUT+'dupla-cel-ini.png')
        m2,em2=await pagina(M,B+'/dupla.html?local&nome=Bia#p-bia')
        await m1.click('#bCria');await m1.wait_for_timeout(500);c2=await m1.inner_text('#sCod')
        await m2.fill('#eCod',c2);await m2.click('#bEntra');await m2.wait_for_timeout(1500);await m1.click('#bComeca');await m1.wait_for_timeout(1500)
        await m2.screenshot(path=OUT+'dupla-cel-nav.png');await m1.screenshot(path=OUT+'dupla-cel-pil.png')
        larg=await m2.evaluate('document.documentElement.scrollWidth')
        check('no celular nada passa da largura',larg<=390,larg)
        tb=await m2.evaluate("document.getElementById('pNav').getBoundingClientRect().bottom")
        check('no celular o teclado do navegador cabe na tela',tb<=800,tb)
        check('sem erros no celular',not em and not em2,(em+em2)[:3])
        I,ei=await pagina(ctx,B+'/index.html')
        check('o menu tem o cartão do Bip Dupla',await I.locator('#wGo').count()==1)
        await br.close()
    print(f'\n{len(ok)} passaram, {len(bad)} falharam');sys.exit(1 if bad else 0)
asyncio.run(main())
