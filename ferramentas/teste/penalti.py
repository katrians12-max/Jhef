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
    await T.goto(B+'/penalti.html?local#telao&sala=p1&cod=5150&modo=tabuada');await T.wait_for_timeout(700)
    check('telão abre com o código e o lobby vazio',await T.inner_text('#tCod2')=='5150' and await T.is_visible('#tNin'))
    cel={}
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/penalti.html?local&sala=p1&nome={n}#p-q{i}');cel['q'+str(i)]=m
    await T.wait_for_timeout(2600)
    est=await T.inner_text('#tEst');check('lobby mostra os 4 jogadores e a estimativa','4 jogadores' in est and '4 cobranças' in est,est)
    await T.click('#tRods button[data-r="2"]');est=await T.inner_text('#tEst');check('escolhendo 2 rodadas, dobra as cobranças','8 cobranças' in est,est)
    await T.click('#tRods button[data-r="1"]')
    await T.screenshot(path=OUT+'p-lobby.png')
    await T.click('#tGo');await T.wait_for_timeout(600)
    r=await T.evaluate("(()=>{const t=window.__telao(),c=t.cob;return {f:t.fase,b:c.b,g:c.g,L:t.L,sub:c.sub}})()")
    check('a disputa começa: o primeiro batedor contra o último da fila no gol',r['f']=='jogo' and r['b']==r['L'][0] and r['g']==r['L'][-1],r)
    L=r['L']
    async def lance(cb,cg,okb=True,okg=True,semG=False):
      c=await T.evaluate("(()=>{const c=window.__telao().cob;return {b:c.b,g:c.g,kid:c.kid}})()")
      await T.wait_for_function(f"window.__telao().cob&&window.__telao().cob.kid=={c['kid']}&&window.__telao().cob.sub=='escolha'",timeout=8000);await T.wait_for_timeout(500)
      for pid,cc,okk,pap in [(c['b'],cb,okb,'b'),(c['g'],cg,okg,'g')]:
        if pap=='g' and semG:continue
        m=cel[pid];await m.click(f'#cCantos button[data-c="{cc}"]');await m.wait_for_timeout(150)
        cr=await m.evaluate("window.__ctl().conta.r")
        v=cr if okk else await m.evaluate("(()=>{const c=window.__ctl().conta;return c.ops.find(v=>v!=c.r)})()")
        await m.click(f'#cOps button[data-v="{v}"]')
      if semG:await T.evaluate("window.__telao().pula()")
      await T.wait_for_function(f"window.__telao().cob&&window.__telao().cob.kid=={c['kid']}&&window.__telao().cob.sub=='resultado'",timeout=10000)
      res=await T.evaluate("window.__telao().cob.res");return c,res
    # 1º lance: canto diferente, os dois acertam → gol
    c0=await T.evaluate("window.__telao().cob")
    await T.wait_for_function("window.__telao().cob.sub=='escolha'",timeout=6000);await T.wait_for_timeout(500)
    mb=cel[c0['b']];vis=await mb.is_visible('#cCantos');t1=await mb.inner_text('#cJT')
    check('no celular do batedor aparecem os cantos',vis and 'canto' in t1,t1)
    outro=[k for k in cel if k not in(c0['b'],c0['g'])][0];txt=await cel[outro].inner_text('#cMT')
    check('quem não está na cobrança vê quem bate e quem defende','×' in txt,txt)
    await T.screenshot(path=OUT+'p-escolha.png');await mb.screenshot(path=OUT+'p-cel-cantos.png')
    c,res=await lance(-1,1)
    check('cantos diferentes e as duas contas certas: GOL',res=='gol',res)
    await T.wait_for_timeout(400);await T.screenshot(path=OUT+'p-gol.png')
    r=await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{c['b']}');return [a.gols,a.pts]}})()");check('o gol vale 1 ponto para o batedor',r==[1,1],r)
    t2=await cel[c['b']].inner_text('#cMT');check('celular do batedor comemora o gol','GOOOL' in t2,t2)
    await T.wait_for_function(f"window.__telao().cob&&window.__telao().cob.kid=={c['kid']+1}",timeout=8000)
    r=await T.evaluate("window.__telao().cob")
    check('revezamento: quem acabou de bater vai para o gol',r['g']==c['b'] and r['b']==L[1],(r['b'],r['g'],L))
    # 2º lance: mesmo canto → defesa
    c,res=await lance(1,1)
    check('mesmo canto e as duas contas certas: DEFESA',res=='defesa',res)
    r=await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{c['g']}');return [a.def,a.pts]}})()");check('a defesa vale 2 pontos para o goleiro',r[0]==1 and r[1]>=2,r)
    await T.wait_for_timeout(500);await T.screenshot(path=OUT+'p-defesa.png')
    # 3º lance: batedor erra a conta → pra fora (mesmo com canto diferente)
    await T.wait_for_function(f"window.__telao().cob&&window.__telao().cob.kid=={c['kid']+1}",timeout=8000)
    c,res=await lance(0,-1,okb=False)
    check('batedor errou a conta: PRA FORA',res=='fora',res)
    # pausa entre cobranças
    await T.click('#tPausa');await T.wait_for_timeout(4200)
    r=await T.evaluate("(()=>{const c=window.__telao().cob;return {kid:c.kid,sub:c.sub}})()");check('pausar segura o resultado na tela',r['kid']==c['kid'] and r['sub']=='resultado',r)
    await T.click('#tPausa')
    # 4º lance: goleiro não responde e o batedor acerta → gol
    await T.wait_for_function(f"window.__telao().cob&&window.__telao().cob.kid=={c['kid']+1}",timeout=8000)
    m=await ctx.new_page();await m.goto(B+'/penalti.html?local&sala=p1&nome=Hugo#p-q9');await m.wait_for_timeout(2600)
    r=await T.evaluate("window.__telao().fila");check('aluno que chega no meio entra na fila de batedores',any('q9' in x for x in r),r)
    c,res=await lance(0,0,semG=True)
    check('goleiro não respondeu a tempo: GOL',res=='gol',res)
    t3=await cel[c['g']].inner_text('#cMsg');check('o goleiro vê o resultado no celular','gol' in t3.lower(),t3[:80])
    # Hugo bate e a rodada acaba
    await T.wait_for_function(f"window.__telao().cob&&window.__telao().cob.kid=={c['kid']+1}",timeout=8000)
    r=await T.evaluate("window.__telao().cob.b");check('Hugo bate na sua vez',r.endswith('q9'),r)
    cel['q9']=m
    c,res=await lance(1,-1)
    await T.wait_for_function("window.__telao().fase=='fim'",timeout=10000)
    pod=await T.inner_text('#tPod')
    check('fim da rodada: pódio, artilheiro e paredão','🥇' in pod and 'Artilheiro' in pod and 'Paredão' in pod,pod[:220])
    r=await T.evaluate("window.__telao().ranking().map(a=>[a.nome,a.bateu,a.goleiro])")
    check('cada um bateu uma vez e foi goleiro (Hugo, que chegou depois, só bateu)',all(x[1]==1 for x in r) and sum(x[2] for x in r)==5,r)
    await T.screenshot(path=OUT+'p-podio.png')
    txt=await cel['q0'].inner_text('#cMsg');check('celular mostra a colocação, gols e defesas','lugar' in txt and 'gol' in txt,txt[:140])
    await cel['q0'].screenshot(path=OUT+'p-cel-fim.png')
    await T.click('#tDeNovo');await T.wait_for_timeout(600);check('nova disputa volta ao lobby',await T.is_visible('#tLob'))
    await T.click('#tGo');await T.wait_for_timeout(800);await T.click('#tFim');await T.wait_for_timeout(400)
    check('botão Encerrar termina na hora',await T.evaluate("window.__telao().fase")=='fim')
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
