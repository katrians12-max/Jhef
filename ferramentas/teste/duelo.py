"""Duelo no Velho Oeste (telão + celulares): chave com impasse, saque, tempo medido no celular, palpites, fim.
uso: python3 ferramentas/teste/duelo.py [pasta das capturas]   (servidor em localhost:8767 servindo dist/)"""
import asyncio,sys,os
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
THREE=open(os.environ.get('THREE_JS','/home/claude/trabalho/lib/three.min.js')).read()
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i!='' and not c else ''))
NOMES=['Ana','Bia','Caio','Duda','Eva']
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader']);ctx=await b.new_context(viewport={'width':1366,'height':768})
    async def rt(r):
      u=r.request.url
      if 'three.min.js' in u:await r.fulfill(body=THREE,content_type='application/javascript')
      elif u.startswith(B):await r.continue_()
      else:await r.abort()
    await ctx.route('**/*',rt);errs=[]
    T=await ctx.new_page();T.on('pageerror',lambda e:errs.append('telão: '+str(e)))
    await T.goto(B+'/duelo.html?local#telao&sala=d1&cod=4242&modo=tabuada');await T.wait_for_timeout(900)
    check('telão abre no saguão com o código',await T.inner_text('#tCod2')=='4242' and await T.is_visible('#tNin'))
    await T.screenshot(path=OUT+'du-lobby-vazio.png')
    cel={}
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/duelo.html?local&sala=d1&nome={n}#p-x{i}');cel['x'+str(i)]=m
    await T.wait_for_timeout(2600)
    est=await T.inner_text('#tEst');check('saguão: 5 caubóis → 3 duelos, com 1 impasse de três','5 caubóis' in est and '3 duelos' in est and '1 impasse' in est,est)
    r=await T.evaluate("[2,3,4,5,6,7,8,30,31].map(n=>{let d=0,imp=0,k=n,rs=[];while(k>1){const r=window.__telao().fazRodada(Array.from({length:k},(_,i)=>i));rs.push(r.map(m=>m.ids.length).join(''));d+=r.length;imp+=r.filter(m=>m.ids.length==3).length;k=r.length}return [n,d,imp,rs.join('|')]})")
    check('chave: ímpar vira impasse de 3, ninguém passa direto; sempre sai 1 campeão',r[1][3]=='3' and r[3][3]=='23|2' and r[7][3]=='222222222222222|2222223|223|3' and r[0][3]=='2',r)
    await T.screenshot(path=OUT+'du-lobby.png')
    # ritmo rápido para o teste andar
    await T.click('[data-r="rapido"]')
    await T.click('#tGo');await T.wait_for_timeout(500)
    check('sorteou a chave: aparece o quadro das chaves',await T.is_visible('#tChv') and await T.evaluate("window.__telao().fase")=='chaves')
    await T.screenshot(path=OUT+'du-chaves.png')
    m0=await T.evaluate("window.__telao().rod[0].map(m=>m.ids)")
    check('1ª rodada: um duelo e um impasse de três',sorted(len(x) for x in m0)==[2,3],m0)
    await T.evaluate("window.__telao().pula()");await T.wait_for_function("window.__telao().fase=='duelo'",timeout=5000)
    d=await T.evaluate("(()=>{const d=window.__telao().du;return {ids:d.ids,sub:d.sub,id:d.id}})()");A,Bb=d['ids']
    outros=[k for k in cel if k not in d['ids']]
    await cel[A].wait_for_selector('#cColdre:not([hidden])',timeout=4000)
    check('duelista vê "mão no coldre" (sem conta antes do SAQUE)',await cel[A].is_visible('#cColdre') and await cel[A].is_hidden('#cJogo'))
    await cel[outros[0]].wait_for_selector('#cPal:not([hidden])',timeout=4000)
    nb=await cel[outros[0]].locator('#cPalB button').count();check('quem está de fora vê o palpite com os 2 duelistas',nb==2,nb)
    # palpites: dois em B (o vencedor deste teste), um em A
    await cel[outros[0]].evaluate("window.__ctl().palpita(1)");await cel[outros[1]].evaluate("window.__ctl().palpita(1)");await cel[outros[2]].evaluate("window.__ctl().palpita(0)")
    await T.wait_for_timeout(700);pal=await T.evaluate("window.__telao().du.palps")
    check('o telão recebe os palpites',len(pal)==3 and list(pal.values()).count(Bb)==2,pal)
    await T.wait_for_timeout(300);tp=await T.inner_text('#tPalp');check('o telão mostra a contagem de palpites','Palpites' in tp and '2' in tp,tp)
    await T.screenshot(path=OUT+'du-intro.png');await cel[outros[0]].screenshot(path=OUT+'du-cel-palpite.png')
    # até o "Preparar…": tocar antes do SAQUE dá +1 s
    while await T.evaluate("window.__telao().du.sub") not in ('espera','saque'):
      await T.evaluate("window.__telao().pula()");await T.wait_for_timeout(250)
    s=await T.evaluate("window.__telao().du.sub")
    if s=='espera':
      await cel[A].wait_for_timeout(400);await cel[A].dispatch_event('#cColdre','pointerdown');await cel[A].wait_for_timeout(300)
      t=await cel[A].inner_text('#cColT');check('tocou antes do SAQUE: "Calma, caubói!" (+1 s)','Calma' in t,t)
      await T.screenshot(path=OUT+'du-espera.png')
    await T.wait_for_function("window.__telao().du.sub=='saque'",timeout=8000)
    await cel[A].wait_for_selector('#cJogo:not([hidden])',timeout=4000);await cel[Bb].wait_for_selector('#cJogo:not([hidden])',timeout=4000)
    ca=await cel[A].evaluate("window.__ctl().conta.t");cb=await cel[Bb].evaluate("window.__ctl().conta.t");tv=await T.inner_text('#tConta')
    check('SAQUE!: a mesma conta aparece nos dois celulares e no telão',ca==cb==tv,(ca,cb,tv))
    await T.screenshot(path=OUT+'du-saque.png');await cel[A].screenshot(path=OUT+'du-cel-saque.png')
    # A erra: a arma trava
    await cel[A].evaluate("window.__ctl().responde(false)");await T.wait_for_timeout(300)
    check('conta errada: o celular trava e o telão sabe',await T.evaluate(f"window.__telao().alunos.get('{A}').erros")==1 and await cel[A].locator('#cOps button:disabled').count()==4)
    # quem decide é o tempo medido no celular, não quem chega primeiro: chega o de A (2,0 s) e depois o de B (1,5 s)
    sq=await T.evaluate("window.__telao().du.sq")
    await T.evaluate(f"(()=>{{const bc=new BroadcastChannel('bip-duelo-d1');bc.postMessage({{ev:'tiro',p:{{id:'{A}',sq:{sq},t:2000}}}});setTimeout(()=>bc.postMessage({{ev:'tiro',p:{{id:'{Bb}',sq:{sq},t:1500}}}}),300)}})()")
    await T.wait_for_function("window.__telao().du&&window.__telao().du.sub=='tiro'",timeout=5000)
    r=await T.evaluate("(()=>{const d=window.__telao().du;return {v:d.venc,a:d.atirador,al:d.alvo,t:d.tempos}})()")
    check('vence o menor tempo (1,5 s), mesmo chegando depois',r['v']==Bb and r['al']==A,r)
    await T.wait_for_timeout(700);await T.screenshot(path=OUT+'du-tiro.png')
    tt=await T.inner_text('#tTempos');check('o telão mostra os tempos dos dois','1,50 s' in tt and '2,00 s' in tt,tt)
    g=await T.inner_text('#tGrito');check('o telão conta quantos acertaram o palpite','2 de 3 acertaram' in g,g)
    await cel[A].wait_for_timeout(500);ma=await cel[A].inner_text('#cMT');mb=await cel[Bb].inner_text('#cMT');mo=await cel[outros[0]].inner_text('#cMT')
    check('celulares: perdedor "chapéu voou", vencedor "venceu", palpiteiro "acertou"','chapéu' in ma and 'venceu' in mb.lower() and 'Acertou' in mo,(ma,mb,mo))
    await cel[A].screenshot(path=OUT+'du-cel-perdeu.png')
    # próximo: o impasse
    await T.wait_for_function("window.__telao().du&&window.__telao().du.ids.length==3",timeout=12000)
    d=await T.evaluate("window.__telao().du.ids");X,Y,Z=d
    check('o próximo é o impasse de três',len(d)==3,d)
    check('quem perdeu já dá palpite no impasse',(await cel[A].wait_for_selector('#cPal:not([hidden])',timeout=5000)) is not None)
    while await T.evaluate("window.__telao().du.sub")!='espera':
      await T.evaluate("window.__telao().pula()");await T.wait_for_timeout(250)
    await T.screenshot(path=OUT+'du-impasse.png')
    await T.wait_for_function("window.__telao().du.sub=='saque'",timeout=8000);sq=await T.evaluate("window.__telao().du.sq")
    await T.evaluate(f"(()=>{{const bc=new BroadcastChannel('bip-duelo-d1');bc.postMessage({{ev:'tiro',p:{{id:'{Y}',sq:{sq},t:1800}}}});bc.postMessage({{ev:'tiro',p:{{id:'{X}',sq:{sq},t:2400}}}})}})()")
    await T.wait_for_function("window.__telao().du.sub=='tiro'",timeout=5000)
    r=await T.evaluate("(()=>{const d=window.__telao().du;return {caiu:d.caiu,at:d.atirador,vivos:d.vivos}})()")
    check('impasse: dois acertaram, o terceiro (mais lento) leva o tiro do mais rápido',r['caiu']==Z and r['at']==Y and sorted(r['vivos'])==sorted([X,Y]),r)
    await T.wait_for_timeout(600);await T.screenshot(path=OUT+'du-impasse-tiro.png')
    await T.wait_for_function("window.__telao().du&&window.__telao().du.sub!='tiro'",timeout=8000)
    check('depois do tiro, os dois que sobraram duelam',await T.evaluate("window.__telao().du.vivos.length")==2)
    while await T.evaluate("window.__telao().du.sub")!='saque':
      await T.evaluate("window.__telao().pula()");await T.wait_for_timeout(250)
    await cel[X].wait_for_selector('#cJogo:not([hidden])',timeout=4000);await cel[X].evaluate("window.__ctl().responde(true)")
    await T.wait_for_function("window.__telao().du&&window.__telao().du.sub=='tiro'",timeout=5000)
    check('X acertou sozinho e vence o impasse',await T.evaluate("window.__telao().du.venc")==X)
    # final: B × X
    await T.wait_for_function("window.__telao().fase=='chaves'",timeout=12000)
    check('acabou a rodada: volta às chaves para a final',await T.is_visible('#tChv'))
    nf=await T.inner_text('#tPxR');check('fase seguinte é a Grande final','Grande final' in nf,nf)
    await T.screenshot(path=OUT+'du-chaves2.png')
    await T.evaluate("window.__telao().pula()");await T.wait_for_function("window.__telao().fase=='duelo'",timeout=5000)
    fin=await T.evaluate("window.__telao().du.ids");check('a final é entre os vencedores',sorted(fin)==sorted([Bb,X]),fin)
    while await T.evaluate("window.__telao().du.sub")!='saque':
      await T.evaluate("window.__telao().pula()");await T.wait_for_timeout(250)
    await cel[Bb].wait_for_selector('#cJogo:not([hidden])',timeout=4000);await cel[Bb].evaluate("window.__ctl().responde(true)")
    await T.wait_for_function("window.__telao().fase=='fim'",timeout=15000);await T.wait_for_timeout(1500)
    check('fim: pódio com o campeão',await T.is_visible('#tPod') and NOMES[int(Bb[1:])] in await T.inner_text('#tPodT'),await T.inner_text('#tPodT'))
    rk=await T.evaluate("window.__telao().ranking().map(a=>a.id)")
    check('ranking: campeão, vice (final), depois quem caiu por último',rk[0]==Bb and rk[1]==X and rk[-1] in (A,Z),rk)
    dest=await T.inner_text('#tDest');check('destaques: saque mais rápido e melhor palpiteiro','Saque mais rápido' in dest and 'palpiteiro' in dest,dest)
    await T.screenshot(path=OUT+'du-fim.png')
    await cel[Bb].wait_for_timeout(600);mt=await cel[Bb].inner_text('#cMT');check('o celular do campeão comemora','mais rápido' in mt,mt)
    await cel[Bb].screenshot(path=OUT+'du-cel-campeao.png')
    check('sem erros nas páginas',not errs,errs[:4])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
