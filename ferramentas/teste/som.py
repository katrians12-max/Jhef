"""Botão de som com duas chaves (música de fundo e efeitos): menu abre e fecha, cada chave liga e desliga a sua parte,
a escolha fica guardada depois de recarregar, a música some de verdade (nível do áudio) e o rótulo do botão acompanha.
uso: python3 ferramentas/teste/som.py PASTA_DAS_IMAGENS"""
import asyncio,sys
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        c=await b.new_context(viewport={'width':1280,'height':800})
        await c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(B) else r.abort())
        P=await c.new_page();er=[];P.on('pageerror',lambda e:er.append(str(e)))
        await P.goto(B+'/naval.html');await P.evaluate("localStorage.removeItem('bip-som');localStorage.removeItem('bip-musica');localStorage.removeItem('bip-efeitos')")
        await P.reload();await P.click('#bComeca');await P.wait_for_function("__n.estado=='jogo'")
        await P.evaluate("TRILHA.ctx&&TRILHA.ctx.resume()");await P.wait_for_timeout(3500)
        check('começa com tudo ligado e o botão "🔊 Som"',await P.inner_text('.somBt')=='🔊 Som' and await P.evaluate('TRILHA.musicaOn&&TRILHA.efeitosOn'))
        n1=await P.evaluate('TRILHA.nivel()');check('a música está tocando',n1>.01,n1)
        await P.click('.somBt');await P.wait_for_timeout(200)
        check('o botão abre o menu com as duas chaves',await P.is_visible('.somPainel') and await P.locator('.somPainel [role=switch]').count()==2)
        await P.screenshot(path=OUT+'som-menu.png')
        await P.click('[data-som="m"]');await P.wait_for_timeout(1500)
        check('desligar a música: fica "💥 Só efeitos"',await P.inner_text('.somBt')=='💥 Só efeitos' and not await P.evaluate('TRILHA.musicaOn') and await P.evaluate('TRILHA.efeitosOn'))
        check('a chave mostra "Desligado" e aria-checked=false',await P.get_attribute('[data-som="m"]','aria-checked')=='false' and 'Desligado' in await P.inner_text('[data-som="m"]'))
        n2=await P.evaluate('TRILHA.nivel()');check('sem música o som de fundo some',n2<.003,n2)
        await P.keyboard.press('Escape');await P.wait_for_timeout(150);check('Esc fecha o menu',not await P.is_visible('.somPainel'))
        await P.reload();await P.wait_for_timeout(500)
        check('a escolha fica guardada depois de recarregar',await P.inner_text('.somBt')=='💥 Só efeitos')
        await P.click('#bComeca');await P.evaluate("TRILHA.ctx&&TRILHA.ctx.resume()");await P.wait_for_timeout(2500)
        n3=await P.evaluate('TRILHA.nivel()');check('depois de recarregar a música continua desligada',n3<.003,n3)
        await P.click('.somBt');await P.click('[data-som="m"]');await P.click('[data-som="e"]');await P.wait_for_timeout(3500)
        check('só música: fica "🎵 Só música"',await P.inner_text('.somBt')=='🎵 Só música' and await P.evaluate('TRILHA.musicaOn') and not await P.evaluate('TRILHA.efeitosOn'))
        n4=await P.evaluate('TRILHA.nivel()');check('a música volta a tocar quando religa',n4>.01,n4)
        await P.click('[data-som="m"]');await P.wait_for_timeout(300)
        check('as duas desligadas: "🔇 Som"',await P.inner_text('.somBt')=='🔇 Som' and not await P.evaluate('TRILHA.ligado'))
        await P.mouse.click(600,300);await P.wait_for_timeout(150);check('clicar fora fecha o menu',not await P.is_visible('.somPainel'))
        # celular: o menu cabe na tela
        M=await (await b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)).new_page()
        await M.route('**/*',lambda r:r.continue_() if r.request.url.startswith(B) else r.abort())
        await M.goto(B+'/naval.html');await M.click('#bComeca');await M.click('.somBt');await M.wait_for_timeout(200)
        bx=await M.locator('.somPainel').bounding_box();check('no celular o menu cabe na tela',bx['x']>=0 and bx['x']+bx['width']<=390 and bx['y']>=0 and bx['y']+bx['height']<=844,bx)
        await M.screenshot(path=OUT+'som-menu-cel.png')
        # outro jogo usa o mesmo botão
        c3=await b.new_context(viewport={'width':1280,'height':800});TH=open('/home/claude/trabalho/lib/three.min.js').read()
        async def rt3(r):
            u=r.request.url
            if 'three' in u and u.endswith('.js'):await r.fulfill(body=TH,content_type='application/javascript')
            elif u.startswith(B):await r.continue_()
            else:await r.abort()
        await c3.route('**/*',rt3)
        Z=await c3.new_page();await Z.goto(B+'/snake.html');await Z.wait_for_timeout(800);await Z.click('.somBt');await Z.wait_for_timeout(200)
        check('o mesmo menu aparece em outro jogo (Snake)',await Z.is_visible('.somPainel'))
        check('sem erros na página',not er,er)
        await b.close()
    print(f'\n{len(ok)} passaram, {len(bad)} falharam')
asyncio.run(main())
