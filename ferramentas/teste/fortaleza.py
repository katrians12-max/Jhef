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
    T=await ctx.new_page();T.on('pageerror',lambda e:errs.append('telão: '+str(e)));T.on('console',lambda m:errs.append('console: '+m.text) if 'Unknown color' in m.text else None)
    await T.goto(B+'/fortaleza.html?local#telao&sala=f1&cod=1357&modo=tabuada');await T.wait_for_timeout(700)
    check('telão abre com o código e o lobby vazio',await T.inner_text('#tCod2')=='1357' and await T.is_visible('#tNin'))
    cels={}
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/fortaleza.html?local&sala=f1&nome={n}#p-f{i}');cels[n]=m
    await T.wait_for_timeout(2600)
    r=await T.evaluate("(()=>{const t=window.__telao();return [...t.alunos.values()].filter(a=>a.G&&a.G.visible).length})()")
    check('6 alunos viram 6 defensores na muralha',r==6,r)
    await T.click('#tGo');await T.wait_for_timeout(4300)
    r=await T.evaluate("(()=>{const t=window.__telao();return {f:t.fase,s:t.sub}})()");av=await T.inner_text('#tAv') if await T.is_visible('#tAv') else ''
    check('a defesa começa anunciando a onda 1',r['f']=='jogo' and 'Onda 1' in av,(r,av))
    await T.wait_for_timeout(3000)
    r=await T.evaluate("(()=>{const t=window.__telao();return {s:t.sub,m:t.mons.length,f:t.fila.length}})()")
    check('os monstros da onda 1 vão aparecendo',r['s']=='onda' and r['m']+r['f']>0,r)
    c=cels['Ana'];check('no celular aparece a conta',await c.is_visible('#cJogo') and await c.locator('#cOps button').count()==4)
    await T.evaluate("(()=>{const t=window.__telao();t.mons.forEach(m=>m.z=-30)})()")
    await T.wait_for_function("window.__telao().mons.length>0",timeout=20000)
    idc=await c.evaluate("window.__ctl().ID");antes=await T.evaluate("window.__telao().derrotados")
    r0=await c.evaluate("window.__ctl().conta.r");await c.click(f'#cOps button[data-v="{r0}"]');await T.wait_for_timeout(150)
    r=await T.evaluate("window.__telao().tiros.length");check('conta certa dispara um tiro de laser',r>=1,r)
    await T.wait_for_timeout(900)
    r=await T.evaluate(f"(()=>{{const t=window.__telao(),a=t.alunos.get('{idc}');return {{ac:a.acertos,k:a.kills,d:t.derrotados}}}})()")
    check('o tiro acerta o monstro e o derruba (a gosma tem 1 de vida)',r['ac']==1 and r['k']==1 and r['d']==antes+1,r)
    r=await T.evaluate("(()=>{const t=window.__telao(),a=[...t.alunos.values()][1];a.seq=2;t.atira(a.id);return t.tiros[t.tiros.length-1]&&t.tiros[t.tiros.length-1].d})()")
    check('com 3 acertos seguidos, o tiro vale 2',r==2,r)
    await c.wait_for_timeout(400);errado=await c.evaluate("(()=>{const q=window.__ctl().conta;return q.ops.find(v=>v!=q.r)})()");await c.click(f'#cOps button[data-v="{errado}"]');await T.wait_for_timeout(200)
    r=await T.evaluate(f"window.__telao().alunos.get('{idc}').seq");check('conta errada zera a sequência',r==0,r)
    b0=await T.evaluate("window.__telao().base")
    await T.evaluate("(()=>{const t=window.__telao();const m=t.mons.find(x=>x.hp>0);if(m)m.z=-1.3})()");await T.wait_for_timeout(600)
    r=await T.evaluate("window.__telao().base");check('monstro que chega na muralha tira energia da base',r<b0,(b0,r))
    await T.evaluate("""(()=>{const t=window.__telao();window.__f=setInterval(()=>{const ids=[...t.alunos.keys()];ids.forEach(id=>{if(Math.random()<.6)t.atira(id)})},500);t.mons.forEach(m=>m.z=Math.max(m.z,-22))})()""")
    await T.wait_for_timeout(2600);await T.screenshot(path=OUT+'f-jogo.png');await c.screenshot(path=OUT+'f-cel-jogo.png')
    await T.evaluate("clearInterval(window.__f)")
    # vence as 5 ondas atirando muito
    r=await T.evaluate("""(()=>{const t=window.__telao(),ids=[...t.alunos.keys()];let viuChefe=false,ondas=new Set();
      for(let i=0;i<60*400&&t.fase=='jogo';i++){if(i%20==0)ids.forEach(id=>t.atira(id));if(t.mons.some(m=>m.tipo=='chefe'))viuChefe=true;ondas.add(t.onda);t.passo(1/60)}
      return {f:t.fase,v:t.venceu,chefe:viuChefe,ondas:[...ondas].length,base:t.base,d:t.derrotados}})()""")
    check('a turma vence as 5 ondas (a última com chefão)',r['f']=='fim' and r['v'] and r['chefe'] and r['ondas']>=5,r)
    await T.wait_for_timeout(3200)
    pod=await T.inner_text('#tPod') if await T.is_visible('#tPod') else ''
    check('fim mostra a vitória, os monstros derrotados e os destaques','resistiu' in pod and 'Mais monstros derrubados' in pod,pod[:160])
    await T.screenshot(path=OUT+'f-fim.png')
    txt=await c.inner_text('#cMsg');check('celular mostra a vitória e quantos monstros o aluno derrubou','resistiu' in txt and 'derrubou' in txt,txt[:100])
    await T.click('#tDeNovo');await T.wait_for_timeout(4300);await T.wait_for_timeout(3200)
    r=await T.evaluate("(()=>{const t=window.__telao();for(let i=0;i<60*200&&t.fase=='jogo';i++){t.mons.forEach(m=>m.z+=.5);t.passo(1/60)}return {f:t.fase,v:t.venceu,base:t.base}})()")
    check('sem acertos, os monstros derrubam a base (derrota)',r['f']=='fim' and r['v']==False and r['base']==0,r)
    await T.wait_for_timeout(3000);pod=await T.inner_text('#tPod') if await T.is_visible('#tPod') else ''
    check('fim da derrota avisa que a base caiu e convida a tentar de novo','caiu' in pod,pod[:100])
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
