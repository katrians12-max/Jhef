import asyncio,sys
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT='/home/claude/trabalho/'
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
NOMES=['Ana','Bia','Caio','Duda']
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
    await T.goto(B+'/olimpiada.html?local#telao&sala=o1&cod=9090&modo=tabuada');await T.wait_for_timeout(600)
    cels=[]
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/olimpiada.html?local&sala=o1&nome={n}#p-o{i}&ao');cels.append(m)
    await T.wait_for_timeout(2600)
    g=await T.inner_text('#tGente');check('a tela da Olimpíada mostra os alunos conectados','4 alunos' in g,g)
    txt=await cels[0].inner_text('#cMsg');check('o celular espera na Olimpíada','Olimpíada' in txt,txt[:80])
    await T.screenshot(path=OUT+'o-config.png')
    await T.click('[data-pv="2"]');await T.click('[data-pv="3"]');await T.click('[data-pv="5"]');await T.click('[data-pv="9"]');await T.wait_for_timeout(300)
    tt=await T.inner_text('#tTempo');check('escolhendo 2 provas, mostra o tempo estimado','2 provas' in tt,tt)
    await T.click('#tGo');await T.wait_for_url('**/corrida.html**',timeout=15000);await T.wait_for_timeout(3200)
    check('o telão abre a 1ª prova (100 metros) no modo Olimpíada','olimp' in T.url)
    urls=[c.url for c in cels];check('os celulares vão sozinhos para a 1ª prova',all('corrida.html' in u and 'olimp' in u for u in urls),urls)
    sel=await T.inner_text('.olimpSelo');check('o lobby mostra "prova 1 de 2"','prova 1 de 2' in sel,sel)
    r=await T.evaluate("window.__telao().lista().length");check('os 4 alunos estão nas raias',r==4,r)
    await T.click('#tGo');await T.wait_for_timeout(4300)
    v100=await T.evaluate("(()=>{const t=window.__telao();t.lista().forEach((a,k)=>{a.acertos=12-k*2;a.s=95-k*6});t.termina();return t.lista()[0].nome})()");await T.wait_for_timeout(600)
    bt=await T.inner_text('.olimpBt');vis=await T.evaluate("[...document.querySelectorAll('#tPod .acts button')].filter(b=>!b.hidden).map(b=>b.textContent)")
    check('no fim da prova aparece "Próxima prova: Cabo de Guerra" (e some o "jogar de novo")','Cabo de Guerra' in bt and not any('Nova corrida' in v for v in vis),(bt,vis))
    await T.screenshot(path=OUT+'o-fim-prova.png')
    await T.click('.olimpBt');await T.wait_for_url('**/cabo.html**',timeout=15000);await T.wait_for_timeout(3200)
    urls=[c.url for c in cels];check('telão e celulares passam para a 2ª prova',all('cabo.html' in u for u in urls),urls)
    r=await T.evaluate("(()=>{const t=window.__telao();return [t.time(0).length,t.time(1).length]})()");check('no cabo de guerra os 4 viram dois times',sorted(r)==[2,2],r)
    await T.click('#tGo');await T.wait_for_timeout(4300)
    await T.evaluate("(()=>{const t=window.__telao();for(const a of t.alunos.values())a.acertos=5;t.termina(0)})()");await T.wait_for_timeout(2800)
    bt=await T.inner_text('.olimpBt');check('na última prova o botão leva ao resultado','resultado' in bt,bt)
    await T.click('.olimpBt');await T.wait_for_url('**/olimpiada.html**final**',timeout=15000);await T.wait_for_timeout(1800)
    q=await T.inner_text('#tQuadro');top=await T.inner_text('#tTop')
    linhas=await T.evaluate("document.querySelectorAll('#tQuadro tr').length")
    check('o quadro de medalhas mostra os 4 alunos com pontos por prova',linhas==5 and '🏅' not in q,(linhas,q[:200]))
    r=await T.evaluate("window.__olimp().final.map(r=>[r.nome,r.pts,r.o,r.p,r.b])")
    ord_ok=all(r[i][1]>=r[i+1][1] for i in range(len(r)-1));venc=[x for x in r if x[0]==v100][0]
    check('o quadro está em ordem de pontos e o vencedor dos 100 metros tem medalha de ouro',ord_ok and venc[2]>=1,(v100,r))
    await T.screenshot(path=OUT+'o-quadro.png')
    await cels[0].wait_for_timeout(1500);urls=[c.url for c in cels];txt=await cels[0].inner_text('#cMsg')
    check('os celulares voltam para a Olimpíada e mostram a colocação','olimpiada.html' in urls[0] and ('campeão' in txt or 'lugar' in txt),(urls[0],txt[:100]))
    await cels[0].screenshot(path=OUT+'o-cel-final.png')
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
