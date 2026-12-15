"""Bipuzzle (linha do tempo): mapa dos 4 mundos, as 40 fases resolvidas com a solução guardada (e 3 estrelas),
girar uma seta pelo tabuleiro, linha do tempo, dica, aviso quando o tempo acaba, travas em ordem,
o Clássico fora do ar e o layout no celular."""
import asyncio,sys,json
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
THREE=open('/home/claude/trabalho/lib/three.min.js').read()
ok=[];bad=[]
def check(name,cond,info=''):
    (ok if cond else bad).append(name);print(('  ✓ ' if cond else '  ✗ ')+name+(' — '+str(info) if info and not cond else ''))
async def ctx(b,w=1280,h=820,mobile=False):
    c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mobile,has_touch=mobile)
    async def rt(r):
        u=r.request.url
        if 'three.min.js' in u:await r.fulfill(body=THREE,content_type='application/javascript')
        elif u.startswith(B):await r.continue_()
        else:await r.abort()
    await c.route('**/*',rt);pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));return c,pg,errs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader'])
        c,Z,errs=await ctx(b)
        await Z.goto(B+'/puzzle.html');await Z.wait_for_timeout(900)
        check('o mapa tem 4 mundos e 40 fases',await Z.locator('.mundo').count()==4 and await Z.locator('.fase').count()==40)
        check('no começo só a fase 1 está aberta',await Z.locator('.fase:not([disabled])').count()==1)
        check('os mundos 2 a 4 aparecem trancados',await Z.locator('.mundo.tranca').count()==3)
        check('não tem mais link para o Clássico',await Z.locator('#aClassico').count()==0)
        await Z.screenshot(path=OUT+'tempo-mapa.png')
        r=await Z.evaluate("(()=>{const run={pz:{eq1:{s:3},m3_5:{s:2},q1_1:{s:2}}};return [BIPV.puzzleFeitas(run),BIPV.puzzleEstrelas(run),BIPV.ganhosPuzzle(run)==3*BIPV.POR_FASE+7*BIPV.POR_ESTRELA]})()")
        check('fases do Clássico não contam mais em fases e estrelas, mas as moedas ganhas lá continuam',r==[1,2,True],r)
        # fase 2: pôr a 1ª seta da solução clicando no tabuleiro, no turno certo
        await Z.evaluate('window.ACEL=6');await Z.evaluate('BPZ.vaiFase(1)');await Z.wait_for_timeout(900)
        check('a fase abre com a missão na fala',await Z.is_visible('#fala') and len(await Z.inner_text('#falaTxt'))>20)
        sol=await Z.evaluate('BPZ.F.sol')
        await Z.evaluate(f'BPZ.vaiPara({sol[0][0]})');await Z.wait_for_timeout(200)
        await Z.evaluate('BPZ.vaiPara(0)');await Z.wait_for_timeout(100)
        check('a linha mostra só o passado (no turno 0 não há caminho)',await Z.evaluate('BPZ.trilhaVisivel()')<=1)
        await Z.evaluate(f'BPZ.vaiPara({sol[0][0]})');await Z.wait_for_timeout(200)
        pos=await Z.evaluate(f"""()=>{{const P=BPZ.P,S=P.setas[{sol[0][1]}];const v=new THREE.Vector3(S.c-(P.W-1)/2,0,S.r-(P.H-1)/2);v.project(BPZ.cam);return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]}}""")
        await Z.mouse.click(pos[0],pos[1]);await Z.wait_for_timeout(250)
        check('clicar na casa de seta abre a escolha de direção',await Z.is_visible('#pk'))
        await Z.screenshot(path=OUT+'tempo-giro.png')
        await Z.click(f'#pk button[data-d="{sol[0][2]}"]');await Z.wait_for_timeout(200)
        ev=await Z.evaluate('BPZ.EV')
        check('o giro fica gravado no turno em que foi feito',ev==[{'t':sol[0][0],'s':sol[0][1],'d':sol[0][2]}],ev)
        check('a marca do giro aparece na linha do tempo',await Z.locator('#marcas i:not(.fim):not(.dec)').count()==1)
        check('a linha do tempo marca os turnos em que o Bip pisa numa seta',await Z.locator('#marcas i.dec').count()>=1)
        await Z.evaluate('BPZ.EV=BPZ.F.sol.map(([t,s,d])=>({t,s,d}))')
        await Z.click('#tIni');await Z.click('#tPlay');await Z.wait_for_selector('#card:not([hidden])',timeout=15000)
        check('tocar até o fim conclui a fase com 3 estrelas',await Z.locator('#cEst .on').count()==3)
        pz=await Z.evaluate("JSON.parse(localStorage.getItem('bipuzzle:local')).pz")
        fid=await Z.evaluate('BPZ.F.id')
        check('progresso salvo (pz)',pz.get(fid,{}).get('s')==3,pz)
        await Z.screenshot(path=OUT+'tempo-card.png')
        # limite de giros
        await Z.evaluate('BPZ.vaiFase(0)');await Z.wait_for_timeout(600)
        for s_ in range(5):
            await Z.evaluate(f'BPZ.abrePk({s_})');await Z.wait_for_timeout(80);await Z.click('#pk button[data-d="0"]');await Z.wait_for_timeout(80)
        g=await Z.evaluate('BPZ.EV.length');mx=await Z.evaluate('BPZ.F.par+2')
        check('o limite de giros segura',g==mx,(g,mx))
        check('o aviso do limite aparece','só tem' in await Z.inner_text('#falaTxt'))
        await Z.click('#bVer');await Z.wait_for_timeout(200)
        check('ver o caminho inteiro mostra o futuro e conta como ajuda',await Z.evaluate('BPZ.trilhaVisivel()')>2 and 'ajuda usada' in await Z.inner_text('#medidas'))
        # tempo acaba sem solução
        await Z.evaluate('BPZ.vaiFase(2)');await Z.wait_for_timeout(800)
        await Z.click('#tPlay');await Z.wait_for_timeout(9000)
        check('quando o tempo acaba aparece o aviso de voltar no tempo','Volte no tempo' in await Z.inner_text('#falaTxt'),await Z.inner_text('#falaTxt'))
        await Z.screenshot(path=OUT+'tempo-acabou.png')
        # linha do tempo e teclado
        await Z.evaluate("()=>{const s=document.getElementById('tSl');s.value=5;s.dispatchEvent(new Event('input'))}");await Z.wait_for_timeout(100)
        check('arrastar a linha do tempo muda o turno',await Z.evaluate('Math.floor(BPZ.tf)')==5)
        await Z.keyboard.press('ArrowLeft');await Z.keyboard.press('ArrowLeft');await Z.wait_for_timeout(100)
        check('as setas do teclado andam turno a turno',await Z.evaluate('Math.floor(BPZ.tf)')==3)
        # dica
        await Z.click('#bDica');await Z.wait_for_timeout(150)
        check('a 1ª dica aponta a seta e o turno','turno' in await Z.inner_text('#falaTxt'))
        await Z.click('#bDica');await Z.wait_for_timeout(150)
        t=await Z.inner_text('#falaTxt');sol=await Z.evaluate('BPZ.F.sol[0]')
        check('a 2ª dica diz a direção e leva ao turno certo',await Z.evaluate('Math.floor(BPZ.tf)')==sol[0] and 'aponte' in t,t)
        await Z.evaluate('BPZ.EV=BPZ.F.sol.map(([t,s,d])=>({t,s,d}))');await Z.click('#tIni');await Z.click('#tPlay');await Z.wait_for_selector('#card:not([hidden])',timeout=15000)
        check('com ajuda a fase vale no máximo 2 estrelas',await Z.locator('#cEst .on').count()==2)
        # todas as fases
        print('AS 40 FASES')
        n=await Z.evaluate('BPZ.FASES.length');falhas=[]
        for i in range(n):
            await Z.evaluate(f'BPZ.vaiFase({i})');await Z.wait_for_timeout(420)
            fid=await Z.evaluate('BPZ.F.id')
            await Z.evaluate('BPZ.EV=BPZ.F.sol.map(([t,s,d])=>({t,s,d}))')
            await Z.evaluate('BPZ.vaiPara(0);BPZ.toca()')
            try:
                await Z.wait_for_selector('#card:not([hidden])',timeout=20000)
                st=await Z.locator('#cEst .on').count()
                if st!=3:falhas.append((fid,'estrelas',st))
            except Exception as e:falhas.append((fid,'não concluiu',await Z.evaluate('BPZ.SIM.fim')))
            if i in (9,19,29,39):await Z.screenshot(path=OUT+f'tempo-{fid}.png')
        check(f'as {n} fases se resolvem com a solução guardada e dão 3 estrelas',not falhas,falhas)
        await Z.evaluate('BPZ.vaiFase(26)');await Z.wait_for_timeout(500);await Z.evaluate('BPZ.EV=BPZ.F.sol.map(([t,s,d])=>({t,s,d}))');await Z.evaluate('BPZ.vaiPara(24)');await Z.wait_for_timeout(400)
        t=await Z.inner_text('#hConta');check('a conta do Bip aparece como expressão','((1 + 3) × 2 + 3) × 2 = 22' in t,t)
        await Z.screenshot(path=OUT+'tempo-conta.png')
        await Z.evaluate('BPZ.vaiFase(36)');await Z.wait_for_timeout(500);await Z.evaluate('BPZ.EV=BPZ.F.sol.map(([t,s,d])=>({t,s,d}))');await Z.evaluate('BPZ.vaiPara(8)');await Z.wait_for_timeout(400)
        await Z.screenshot(path=OUT+'tempo-dois.png')
        await Z.click('#bMapa');await Z.wait_for_timeout(300)
        check('depois de tudo, as 40 fases estão abertas no mapa',await Z.locator('.fase:not([disabled])').count()==40)
        check('sem erros de página',not errs,errs[:3])
        # Clássico fora do ar
        c2,K,e2=await ctx(b)
        r=await K.goto(B+'/puzzle-classico.html')
        check('a página do Clássico não existe mais',r.status==404,r.status)
        # celular
        c3,M,e3=await ctx(b,390,780,True)
        await M.goto(B+'/puzzle.html?todas');await M.wait_for_timeout(900)
        await M.screenshot(path=OUT+'tempo-cel-mapa.png')
        await M.evaluate('BPZ.vaiFase(24)');await M.wait_for_timeout(900)
        await M.screenshot(path=OUT+'tempo-cel.png')
        lar=await M.evaluate('document.documentElement.scrollWidth')
        check('no celular nada passa da largura da tela',lar<=390,lar)
        box=await M.evaluate("(()=>{const a=document.querySelector('.titf').getBoundingClientRect(),b=document.getElementById('tl').getBoundingClientRect();return [a.bottom,b.top,b.bottom]})()")
        check('no celular a linha do tempo cabe na tela',box[2]<=780,box)
        check('sem erros no celular',not e3,e3[:3])
        await b.close()
    print(f'\n{len(ok)} passaram, {len(bad)} falharam');sys.exit(1 if bad else 0)
asyncio.run(main())
