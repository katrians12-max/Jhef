"""Bip Dupla (asteroides em 3D, em dupla): sala por código, cabine e arma, a arma do colega mira e atira
acertando a conta, asteroide grande se parte, erro trava a arma, dano no casco, ondas, troca de lugar
(o colega pilota), arma livre (360° e quase na vertical), troca automática de lugar com escudo,
inimigos de lados diferentes desde a 1ª onda atirando, fim com Bipcoins para os dois, sala cheia, saída do colega e o celular."""
import asyncio,sys,re
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
THREE=open('/home/claude/trabalho/lib/three.min.js').read()
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
async def pagina(ctx,url):
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(url);await pg.wait_for_timeout(700);return pg,errs
async def certa(pg):
    """responde a conta certa na aba do artilheiro"""
    c=await pg.evaluate('__d.conta');await pg.evaluate(f'__d.responde({c["ops"].index(c["r"])})')
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(args=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader'])
        ctx=await br.new_context(viewport={'width':1100,'height':720})
        async def rt(r):
            u=r.request.url
            if 'three.min.js' in u:await r.fulfill(body=THREE,content_type='application/javascript')
            elif u.startswith(B):await r.continue_()
            else:await r.abort()
        await ctx.route('**/*',rt)
        A,ea=await pagina(ctx,B+'/dupla.html?local&nome=Ana#p-ana')
        Bt,eb=await pagina(ctx,B+'/dupla.html?local&nome=Beto#p-beto')
        await A.evaluate("localStorage.removeItem('bipdupla-lugar')")
        check('a tela inicial explica cabine e arma',await A.is_visible('#bCria') and 'Arma' in await A.inner_text('.papeis'))
        await A.click('#bCria');await A.wait_for_timeout(500);cod=await A.inner_text('#sCod')
        check('criar sala mostra um código de 4 números',re.fullmatch(r'\d{4}',cod) is not None,cod)
        await Bt.fill('#eCod',cod);await Bt.click('#bEntra');await Bt.wait_for_timeout(1500)
        check('o colega entra e vê os lugares','Cabine' in await Bt.inner_text('#sSala') and 'Arma' in await Bt.inner_text('#sSala'))
        C,ec=await pagina(ctx,B+'/dupla.html?local&nome=Caio#p-caio')
        await C.fill('#eCod',cod);await C.click('#bEntra');await C.wait_for_timeout(1500)
        check('um terceiro aluno recebe "sala já tem dois"','dois jogadores' in await C.inner_text('#iAviso'));await C.close()
        await A.screenshot(path=OUT+'dupla-sala.png')
        await A.click('#bComeca');await A.wait_for_timeout(1500)
        check('a partida começa nas duas abas',await A.evaluate('__d.estado')=='jogo' and await Bt.evaluate('__d.estado')=='jogo')
        check('quem criou fica na cabine e o colega na arma',await A.evaluate('__d.souPiloto()') and not await Bt.evaluate('__d.souPiloto()'))
        check('só a arma vê a conta e a mira',await Bt.is_visible('#pArm') and await Bt.is_visible('#mira') and not await A.is_visible('#pArm'))
        await A.wait_for_timeout(3500)
        check('a 1ª onda traz asteroides',await A.evaluate('__d.G.onda')==1 and await A.evaluate('__d.G.met.length')>=3)
        ang=await A.evaluate('''(()=>{const G=__d.G,inv=G.n.q.clone().invert();const ds=G.ini.map(e=>e.p.clone().sub(G.n.p).normalize().applyQuaternion(inv));
          let m=0;for(let i=0;i<ds.length;i++)for(let j=i+1;j<ds.length;j++)m=Math.max(m,ds[i].angleTo(ds[j]));return [ds.length,m]})()''')
        check('já na 1ª onda vêm naves inimigas de lados diferentes',ang[0]>=2 and ang[1]>1.2,ang)
        await A.evaluate('window.ACEL=3');await A.wait_for_function('__d.G.pl.length>0',timeout=20000);await A.evaluate('window.ACEL=1')
        check('as naves inimigas atiram na nave',await A.evaluate('__d.G.pl.length')>0)
        await A.evaluate('window.ACEL=3');okc=True
        try:await A.wait_for_function('__d.carregando()>0',timeout=20000)
        except Exception:okc=False
        await A.evaluate('window.ACEL=1')
        check('o inimigo acende antes de atirar (aviso do tiro)',okc)
        await A.screenshot(path=OUT+'dupla-cabine.png');await Bt.screenshot(path=OUT+'dupla-arma.png')
        # a cabine vira a nave
        q0=await A.evaluate('__d.G.n.q.toArray()');await A.evaluate('__d.tec.ArrowLeft=1');await A.wait_for_timeout(900);await A.evaluate('__d.tec.ArrowLeft=0')
        q1=await A.evaluate('__d.G.n.q.toArray()')
        check('a cabine vira a nave',max(abs(a-b) for a,b in zip(q0,q1))>.05,(q0,q1))
        # a arma do colega mira; o anfitrião recebe a mira
        await Bt.evaluate('__d.mira={yaw:.6,pitch:.15}');await A.wait_for_timeout(600)
        mi=await A.evaluate('__d.G.mi')
        check('a mira do colega chega no anfitrião (a torre gira)',abs(mi[0]-.6)<.05 and abs(mi[1]-.15)<.05,mi)
        # a arma gira livre: para o lado sem limite e para cima quase na vertical
        await Bt.evaluate('window.ACEL=4');y0=await Bt.evaluate('__d.mira.yaw')
        await Bt.keyboard.down('KeyD');await Bt.wait_for_timeout(2500);await Bt.keyboard.up('KeyD')
        await Bt.keyboard.down('KeyW');await Bt.wait_for_timeout(2500);await Bt.keyboard.up('KeyW');await Bt.evaluate('window.ACEL=1')
        mr=await Bt.evaluate('__d.mira')
        check('a arma gira livre (mais de meia volta e quase na vertical)',abs(mr['yaw']-y0)>3.2 and mr['pitch']>1.4,(y0,mr))
        await Bt.evaluate('__d.mira={yaw:.6,pitch:.15}');await A.wait_for_timeout(500)
        # atira: asteroide pequeno na mira
        await A.evaluate('__d.limpaOnda()');m0=await A.evaluate('__d.G.mets');p0=await A.evaluate('__d.G.pts')
        await A.evaluate('__d.alvoEm(__d.G.mi[0],__d.G.mi[1],28,1)');await A.wait_for_timeout(300)
        await certa(Bt);await Bt.wait_for_timeout(150);ef=[await Bt.get_attribute('#hitX','class'),await Bt.evaluate('__d.nEfeitos')];await A.wait_for_timeout(550)
        check('acertar a conta atira e destrói o asteroide na mira',await A.evaluate('__d.G.mets')==m0+1 and await A.evaluate('__d.G.pts')>p0)
        check('o acerto tem impacto na tela da arma (marca na mira e faíscas)','on' in (ef[0] or '') and ef[1]>=3,ef)
        await Bt.wait_for_timeout(400)
        check('o colega vê os mesmos pontos',await Bt.evaluate('__d.G.pts')==await A.evaluate('__d.G.pts'))
        await Bt.screenshot(path=OUT+'dupla-tiro.png')
        # inimigo resistente: o tiro acerta, ele pisca e é empurrado, mas continua vivo
        await A.evaluate('__d.limpaOnda();__d.G.prox=30');iid=await A.evaluate('__d.inimigoEm(__d.G.mi[0],__d.G.mi[1],30,"c")');await A.wait_for_timeout(300)
        await certa(Bt);await Bt.screenshot(path=OUT+'dupla-impacto.png');efA=0
        try:await A.wait_for_function('__d.nEfeitos>=2',timeout=2000);efA=2
        except Exception:pass
        await A.wait_for_timeout(300)
        hp=await A.evaluate(f'(__d.G.ini.find(e=>e.id=={iid})||{{}}).hp')
        check('acertar o cruzador tira vida dele sem destruir (3 tiros)',hp==2,hp)
        check('o anfitrião também vê o impacto',efA>=2,efA)
        # atraso da internet: o alvo que o artilheiro viu vale, mesmo um pouco fora do raio no anfitrião
        await A.evaluate('__d.limpaOnda()')
        r=await A.evaluate('''(()=>{const G=__d.G,d=[-Math.sin(G.mi[0])*Math.cos(G.mi[1]),Math.sin(G.mi[1]),-Math.cos(G.mi[0])*Math.cos(G.mi[1])];
          const lado=new THREE.Vector3(...d).cross(new THREE.Vector3(0,1,0)).normalize();
          const poe=()=>{__d.alvoEm(G.mi[0],G.mi[1],30,1);const m=G.met[G.met.length-1];m.p.addScaledVector(lado,4.6);return m.id};
          const a=poe();const sem=__d.disparo(d,false,null);const b=poe();const com=__d.disparo(d,false,'m'+b);return [sem,com]})()''')
        check('o alvo que o colega viu na mira vale (compensa o atraso)',r==[False,True],r)
        await A.evaluate('__d.limpaOnda();__d.G.prox=2')
        # troca automática de lugar
        await A.evaluate('__d.G.tr=.2');await A.wait_for_timeout(1500)
        check('a troca de lugar acontece sozinha nas duas abas',not await A.evaluate('__d.souPiloto()') and await Bt.evaluate('__d.souPiloto()'))
        check('os dois são avisados da troca','Troca' in await A.inner_text('#grande') and 'Troca' in await Bt.inner_text('#grande'))
        check('depois da troca cada um vê o painel do novo lugar',await A.is_visible('#pArm') and await Bt.is_visible('#pPil') and not await Bt.is_visible('#pArm'))
        await A.screenshot(path=OUT+'dupla-troca.png')
        c0=await A.evaluate('__d.G.casco');await A.evaluate('__d.limpaOnda()');await A.evaluate('__d.meteoroNaNave(3)');await A.wait_for_timeout(400)
        check('logo depois da troca o escudo protege a nave',await A.evaluate('__d.G.casco')==c0 and await A.evaluate('__d.G.esc')>0)
        await A.evaluate('__d.G.tr=.2');await A.wait_for_timeout(1500);await A.evaluate('__d.G.esc=0')
        check('e depois de mais 1 minuto trocam de volta',await A.evaluate('__d.souPiloto()') and not await Bt.evaluate('__d.souPiloto()'))
        await Bt.evaluate('__d.mira={yaw:__d.G.mi[0],pitch:__d.G.mi[1]}');await A.wait_for_timeout(500)
        # grande se parte em dois médios
        await A.evaluate('__d.limpaOnda();__d.G.prox=30');await A.evaluate('__d.alvoEm(__d.G.mi[0],__d.G.mi[1],40,3)');await A.wait_for_timeout(300)
        await certa(Bt);await A.wait_for_timeout(700)
        ns=await A.evaluate('__d.G.met.map(m=>m.n)')
        check('asteroide grande se parte em dois médios',sorted(ns)==[2,2],ns)
        # erro trava a arma
        c=await Bt.evaluate('__d.conta');errada=[i for i,v in enumerate(c['ops']) if v!=c['r']][0]
        await Bt.evaluate(f'__d.responde({errada})');tr=await Bt.evaluate('__d.trava')
        check('resposta errada trava a arma',tr>0 and 'trava' in await Bt.get_attribute('#contaBar','class'))
        # dano e nova onda
        await A.evaluate('__d.limpaOnda()');c0=await A.evaluate('__d.G.casco');await A.evaluate('__d.meteoroNaNave(3)');await A.wait_for_timeout(500)
        check('asteroide batendo na nave tira casco',await A.evaluate('__d.G.casco')<c0)
        o0=await A.evaluate('__d.G.onda');await A.evaluate('__d.limpaOnda();__d.G.prox=1');await A.wait_for_timeout(4500)
        check('limpar tudo chama a próxima onda',await A.evaluate('__d.G.onda')==o0+1)
        # fim
        await A.evaluate('__d.G.casco=5');await A.evaluate('__d.meteoroNaNave(3)');await A.wait_for_timeout(2600)
        check('a partida termina nas duas abas quando o casco acaba',await A.is_visible('#sFim') and await Bt.is_visible('#sFim'))
        ra=await A.evaluate("JSON.parse(localStorage.getItem(BIPV.runKey('ana')))");rb=await Bt.evaluate("JSON.parse(localStorage.getItem(BIPV.runKey('beto')))")
        check('os dois ganham Bipcoins e o recorde é salvo',sum(ra['wcoins'].values())>0 and sum(rb['wcoins'].values())>0 and ra['best']['dupla']>0,(ra.get('wcoins'),rb.get('wcoins')))
        check('as contas da arma ficam registradas',rb['tot']['dupla']['ok']>=2 and rb['tot']['dupla']['bad']>=1,rb.get('tot'))
        await A.screenshot(path=OUT+'dupla-fim.png')
        # troca de lugar: agora o colega pilota
        await A.click('#bFimTroca');await A.click('#bDeNovo');await A.wait_for_timeout(1500)
        check('trocar de lugar: quem criou vai para a arma e o colega para a cabine',not await A.evaluate('__d.souPiloto()') and await Bt.evaluate('__d.souPiloto()'))
        q0=await A.evaluate('__d.G.n.q.toArray()');await Bt.evaluate('__d.tec.ArrowRight=1');await Bt.wait_for_timeout(1200);await Bt.evaluate('__d.tec.ArrowRight=0');await A.wait_for_timeout(300)
        q1=await A.evaluate('__d.G.n.q.toArray()')
        check('o colega na cabine vira a nave do anfitrião',max(abs(a-b) for a,b in zip(q0,q1))>.05)
        await A.evaluate('__d.limpaOnda()');await A.evaluate('__d.alvoEm(__d.mira.yaw,__d.mira.pitch,28,1)');m0=await A.evaluate('__d.G.mets');await certa(A);await A.wait_for_timeout(400)
        check('o anfitrião na arma também atira',await A.evaluate('__d.G.mets')==m0+1)
        await Bt.screenshot(path=OUT+'dupla-cabine-colega.png')
        await Bt.click('#sair');await A.wait_for_timeout(1200)
        check('quando o colega sai, quem ficou é avisado','saiu' in await A.inner_text('#fTxt'),await A.inner_text('#fTxt'))
        check('sem erros nas páginas',not ea and not eb,(ea+eb)[:3])
        # celular
        M=await br.new_context(viewport={'width':390,'height':800},is_mobile=True,has_touch=True);await M.route('**/*',rt)
        m1,em=await pagina(M,B+'/dupla.html?local&nome=Ana#p-ana2');m2,em2=await pagina(M,B+'/dupla.html?local&nome=Bia#p-bia')
        await m1.screenshot(path=OUT+'dupla-cel-ini.png')
        await m1.click('#bCria');await m1.wait_for_timeout(500);c2=await m1.inner_text('#sCod')
        await m2.fill('#eCod',c2);await m2.click('#bEntra');await m2.wait_for_timeout(1500);await m1.click('#bComeca');await m1.wait_for_timeout(3500)
        await m2.screenshot(path=OUT+'dupla-cel-arma.png');await m1.screenshot(path=OUT+'dupla-cel-cabine.png')
        check('no celular a cabine tem manche e turbo',await m1.is_visible('#stick') and await m1.is_visible('#bTurbo'))
        check('no celular a arma tem o seu próprio manche',await m2.is_visible('#stickA'))
        bx=await m2.locator('#stickA').bounding_box();y0=await m2.evaluate('__d.mira.yaw')
        await m2.mouse.move(bx['x']+bx['width']/2,bx['y']+bx['height']/2);await m2.mouse.down();await m2.mouse.move(bx['x']+bx['width']-4,bx['y']+bx['height']/2,steps=4)
        await m2.wait_for_timeout(1500);await m2.mouse.up();y1=await m2.evaluate('__d.mira.yaw')
        check('o manche amarelo gira a arma',abs(y1-y0)>.2,(y0,y1))
        ra_=await m2.locator('#radar').bounding_box();pa_=await m2.locator('#pArm').bounding_box()
        check('no celular o radar não cobre as respostas',ra_['y']+ra_['height']<=pa_['y'],(ra_,pa_))
        larg=await m2.evaluate('document.documentElement.scrollWidth');check('no celular nada passa da largura',larg<=390,larg)
        check('sem erros no celular',not em and not em2,(em+em2)[:3])
        I,ei=await pagina(ctx,B+'/index.html');check('o menu tem o cartão do Bip Dupla',await I.locator('#wGo').count()==1)
        await br.close()
    print(f'\n{len(ok)} passaram, {len(bad)} falharam');sys.exit(1 if bad else 0)
asyncio.run(main())
