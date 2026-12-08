import asyncio,sys
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT='/home/claude/trabalho/'
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
NOMES=['Ana','Bia','Caio','Duda','Enzo','Fê']
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader']);ctx=await b.new_context(viewport={'width':1366,'height':768})
    THREE=open('/home/claude/trabalho/lib/three.min.js').read()
    async def rt(r):
      if 'three.min.js' in r.request.url: await r.fulfill(body=THREE,content_type='application/javascript')
      elif r.request.url.startswith(B): await r.continue_()
      else: await r.abort()
    await ctx.route('**/*',rt)
    errs=[]
    T=await ctx.new_page();T.on('pageerror',lambda e:errs.append('telão: '+str(e)))
    await T.goto(B+'/arena.html?local#telao&sala=a1&cod=5150&modo=tabuada');await T.wait_for_timeout(700)
    check('telão abre com o código e o lobby vazio',await T.inner_text('#tCod2')=='5150' and await T.is_visible('#tNin'))
    cels={}
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/arena.html?local&sala=a1&nome={n}#p-z{i}');cels[n]=m
    await T.wait_for_timeout(2600)
    est=await T.inner_text('#tEst')
    check('lobby mostra os 6 lutadores e quantas lutas serão','6 lutadores' in est and '5 lutas' in est and 'passam direto' in est,est)
    await T.screenshot(path=OUT+'a-lobby.png')
    await T.click('#tGo');await T.wait_for_timeout(700)
    r=await T.evaluate("(()=>{const t=window.__telao();return {f:t.fase,r:t.rod.map(x=>x.length),byes:t.rod[0].filter(m=>m.bye).length,lutas:t.rod[0].filter(m=>!m.bye).length}})()")
    check('chaves sorteadas: quartas com 2 lutas e 2 que passam direto, semi e final',r['f']=='chaves' and r['r']==[4,2,1] and r['byes']==2 and r['lutas']==2,r)
    await T.screenshot(path=OUT+'a-chaves.png')
    # quem luta agora?
    px=await T.evaluate("(()=>{const t=window.__telao(),[r,k]=t.proxima(),m=t.rod[r][k];return [t.alunos.get(m.a).nome,t.alunos.get(m.b).nome]})()")
    A,Bn=px;await T.wait_for_timeout(500)
    txt=await cels[A].inner_text('#cMsg');check('celular de quem luta avisa: Você luta agora','luta agora' in txt and Bn in txt,txt[:100])
    outro=[n for n in NOMES if n not in px][0];txt=await cels[outro].inner_text('#cMsg');check('quem não luta vê a próxima luta','Próxima luta' in txt,txt[:120])
    await T.evaluate("window.__telao().pula()");await T.wait_for_timeout(400);await T.evaluate("window.__telao().pula()");await T.wait_for_timeout(700)
    r=await T.evaluate("window.__telao().luta&&window.__telao().luta.sub");check('a luta começa (contagem e LUTA!)',r=='ativa',r)
    cA=cels[A];check('no celular do lutador aparece a conta',await cA.is_visible('#cJogo') and await cA.locator('#cOps button').count()==4)
    txt=await cels[outro].inner_text('#cMsg');check('quem não luta assiste (com a energia dos dois)','Assista' in txt and await cels[outro].is_visible('#cVs'),txt[:80])
    r0=await cA.evaluate("window.__ctl().conta.r");await cA.click(f'#cOps button[data-v="{r0}"]');await T.wait_for_timeout(300)
    r=await T.evaluate("(()=>{const L=window.__telao().luta;return {hpB:L.hp[L.b],hpA:L.hp[L.a]}})()")
    check('conta certa é um golpe: a energia do adversário cai',r['hpB']<100 and r['hpA']==100,r)
    for k in range(2):
      await cA.wait_for_timeout(380);r0=await cA.evaluate("window.__ctl().conta.r");await cA.click(f'#cOps button[data-v="{r0}"]')
    await T.wait_for_timeout(300)
    r=await T.evaluate("(()=>{const L=window.__telao().luta;return 100-L.hp[L.b]})()")
    check('acertos seguidos batem mais forte (12 + 14 + 15)',r==41,r)
    await T.screenshot(path=OUT+'a-luta.png');await cA.screenshot(path=OUT+'a-cel-luta.png')
    await cA.wait_for_timeout(380);errado=await cA.evaluate("(()=>{const c=window.__ctl().conta;return c.ops.find(v=>v!=c.r)})()");await cA.click(f'#cOps button[data-v="{errado}"]');await T.wait_for_timeout(250)
    r=await T.evaluate("(()=>{const t=window.__telao(),L=t.luta;return t.alunos.get(L.a).seq})()");check('conta errada zera a sequência',r==0,r)
    # nocaute
    await T.evaluate("(()=>{const t=window.__telao(),L=t.luta;for(let i=0;i<12&&t.luta.sub!='fim';i++)t.golpe(L.a)})()");await T.wait_for_timeout(500)
    r=await T.evaluate("(()=>{const t=window.__telao(),L=t.luta;return {sub:L.sub,v:t.alunos.get(L.v).nome,ko:L.m.ko}})()")
    g=await T.inner_text('#tGrito')
    check('nocaute: K.O.! e o vencedor passa de fase',r['sub']=='fim' and r['v']==A and r['ko'] and 'K.O.' in g,(r,g))
    await T.wait_for_timeout(700);await T.screenshot(path=OUT+'a-ko.png')
    await T.wait_for_timeout(4200)
    check('depois da luta volta para as chaves',await T.evaluate("window.__telao().fase")=='chaves')
    txt=await cels[Bn].inner_text('#cMsg');check('quem perdeu vê que foi eliminado e passa a assistir','eliminado' in txt and A in txt,txt[:140])
    await cels[Bn].screenshot(path=OUT+'a-cel-elim.png')
    # vitória por tempo
    await T.evaluate("(()=>{const t=window.__telao();t.pula()})()");await T.wait_for_timeout(300);await T.evaluate("window.__telao().pula()");await T.wait_for_timeout(500)
    r=await T.evaluate("(()=>{const t=window.__telao(),L=t.luta;t.golpe(L.b);L.t=.05;return t.alunos.get(L.b).nome})()");await T.wait_for_timeout(600)
    r2=await T.evaluate("(()=>{const t=window.__telao(),L=t.luta;return L?{sub:L.sub,v:L.v&&t.alunos.get(L.v).nome,ko:L.m.ko}:null})()")
    check('tempo acabou: vence quem tem mais energia',r2 and r2['sub']=='fim' and r2['v']==r and not r2['ko'],(r,r2))
    await T.wait_for_function("window.__telao().fase=='chaves'",timeout=15000)
    # morte súbita
    await T.evaluate("window.__telao().pula()");await T.wait_for_timeout(300);await T.evaluate("window.__telao().pula()");await T.wait_for_timeout(500)
    r=await T.evaluate("(()=>{const t=window.__telao(),L=t.luta;L.t=.05;return 1})()");await T.wait_for_timeout(600)
    r=await T.evaluate("window.__telao().luta.sub");check('empate no tempo vira morte súbita',r=='morte',r)
    r=await T.evaluate("(()=>{const t=window.__telao(),L=t.luta;t.golpe(L.b);return {sub:L.sub,ko:L.m.ko,v:L.v==L.b}})()")
    check('na morte súbita, o primeiro acerto vence',r['sub']=='fim' and r['v'] and r['ko'],r)
    await T.wait_for_function("window.__telao().fase=='chaves'",timeout=15000)
    # W.O.: quem saiu do Desafio perde sem lutar
    r=await T.evaluate("(()=>{const t=window.__telao(),[rr,k]=t.proxima(),m=t.rod[rr][k];t.alunos.get(m.b).visto=-1e9;t.comecaLuta();return {wo:m.wo,v:m.v==m.a,f:t.fase}})()")
    check('quem saiu do Desafio perde por W.O. (sem lutar)',r['wo'] and r['v'] and r['f']=='chaves',r)
    # aluno que chega depois do sorteio
    m=await ctx.new_page();await m.goto(B+'/arena.html?local&sala=a1&nome=Hugo#p-z9');await m.wait_for_timeout(2500)
    txt=await m.inner_text('#cMsg');check('quem chega depois do sorteio assiste e luta no próximo torneio','depois do sorteio' in txt,txt[:120])
    # final
    await T.evaluate("""(async()=>{const t=window.__telao();for(let i=0;i<40&&t.fase!='fim';i++){if(t.fase=='chaves'){const [rr,k]=t.proxima()||[];if(rr!=null){t.rod[rr][k].a&&(t.alunos.get(t.rod[rr][k].a).visto=performance.now());t.rod[rr][k].b&&(t.alunos.get(t.rod[rr][k].b).visto=performance.now())}t.pula()}
      await new Promise(r=>setTimeout(r,350));if(t.luta&&t.luta.sub=='contagem')t.pula();await new Promise(r=>setTimeout(r,350));if(t.luta&&(t.luta.sub=='ativa'||t.luta.sub=='morte'))for(let j=0;j<12&&t.luta.sub!='fim';j++)t.golpe(t.luta.a);
      await new Promise(r=>setTimeout(r,4400))}})()""")
    await T.wait_for_timeout(900)
    pod=await T.inner_text('#tPod') if await T.is_visible('#tPod') else ''
    camp=await T.evaluate("(()=>{const t=window.__telao(),f=t.rod[t.rod.length-1][0];return t.alunos.get(f.v).nome})()")
    check('o torneio termina com o campeão, o vice e os destaques',await T.evaluate("window.__telao().fase")=='fim' and 'campeão' in pod and camp in pod and 'Golpe mais forte' in pod,pod[:200])
    await T.screenshot(path=OUT+'a-campeao.png')
    txt=await cels[camp].inner_text('#cMsg');check('o celular do campeão comemora','campeão' in txt,txt[:80])
    await cels[camp].screenshot(path=OUT+'a-cel-campeao.png')
    n=await T.evaluate("window.__telao().rod.flat().filter(m=>!m.bye).length");check('foram 5 lutas para 6 alunos (n − 1)',n==5,n)
    await T.click('#tDeNovo');await T.wait_for_timeout(500);check('novo torneio volta ao lobby',await T.is_visible('#tLob'))
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
