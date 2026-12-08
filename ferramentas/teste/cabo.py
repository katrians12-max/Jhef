import asyncio,sys
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT='/home/claude/trabalho/'
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
NOMES=['Ana','Bia','Caio','Duda','Enzo','Fê','Gui']
ENQ="""(()=>{const t=window.__telao(),c=t.cam;c.updateMatrixWorld();return [...t.alunos.values()].filter(a=>a.G&&a.G.visible).map(a=>{const v=a.G.position.clone().setY(1).project(c);return Math.abs(v.x)<=1&&Math.abs(v.y)<=1})})()"""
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
    await T.goto(B+'/cabo.html?local#telao&sala=g1&cod=2468&modo=tabuada');await T.wait_for_timeout(700)
    check('telão abre com o código e o lobby vazio',await T.inner_text('#tCod2')=='2468' and await T.is_visible('#tNin'))
    cels={}
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/cabo.html?local&sala=g1&nome={n}#p-g{i}');cels[n]=m
    await T.wait_for_timeout(2600)
    r=await T.evaluate("(()=>{const t=window.__telao();return [t.time(0).length,t.time(1).length]})()")
    check('7 alunos viram dois times equilibrados (4 e 3)',sorted(r)==[3,4],r)
    txt=await cels['Ana'].inner_text('#cMsg');check('celular mostra o time do aluno','Time' in txt,txt[:100])
    await T.screenshot(path=OUT+'g-lobby.png')
    await T.click('#tMist');await T.wait_for_timeout(400)
    r=await T.evaluate("(()=>{const t=window.__telao();return [t.time(0).length,t.time(1).length]})()");check('misturar mantém os times equilibrados',sorted(r)==[3,4],r)
    await T.click('#tGo');await T.wait_for_timeout(4300)
    check('contagem e o jogo começa',await T.evaluate("window.__telao().fase")=='jogo')
    ver=await T.evaluate("window.__telao().time(0)[0].nome");c=cels[ver];await c.wait_for_timeout(400)
    check('no celular aparece a conta',await c.is_visible('#cJogo') and await c.locator('#cOps button').count()==4)
    r0=await c.evaluate("window.__ctl().conta.r");await c.click(f'#cOps button[data-v="{r0}"]');await T.wait_for_timeout(250)
    r=await T.evaluate(f"(()=>{{const t=window.__telao(),a=[...t.alunos.values()].find(x=>x.nome=='{ver}');return {{ac:a.acertos,V:t.V}}}})()")
    check('conta certa do time vermelho puxa a corda para o vermelho',r['ac']==1 and r['V']<0,r)
    for k in range(3):
      await c.wait_for_timeout(380);r0=await c.evaluate("window.__ctl().conta.r");await c.click(f'#cOps button[data-v="{r0}"]')
    await T.wait_for_timeout(250);sq=await T.evaluate(f"[...window.__telao().alunos.values()].find(x=>x.nome=='{ver}').seq")
    check('acertos seguidos aumentam a sequência',sq==4,sq)
    await c.screenshot(path=OUT+'g-cel-jogo.png')
    await c.wait_for_timeout(380);errado=await c.evaluate("(()=>{const q=window.__ctl().conta;return q.ops.find(v=>v!=q.r)})()");await c.click(f'#cOps button[data-v="{errado}"]');await T.wait_for_timeout(200)
    sq=await T.evaluate(f"[...window.__telao().alunos.values()].find(x=>x.nome=='{ver}').seq");check('conta errada zera a sequência',sq==0,sq)
    r=await T.evaluate("""(()=>{const t=window.__telao();t.X=0;t.V=0;for(const a of t.alunos.values())a.seq=0;const dt=1/60;let tt=0;
      for(let i=0;i<60*20;i++){tt+=dt;if(tt>=2.5){tt=0;for(const a of t.alunos.values()){if(a.time!=null){t.puxa(a.id);a.seq=Math.min(a.seq,1)}}}t.passo(dt);if(t.fase!='jogo')break}return {X:t.X,f:t.fase}})()""")
    check('times de 4 e de 3 no mesmo ritmo ficam empatados (justo)',abs(r['X'])<.6 and r['f']=='jogo',r)
    await T.evaluate("""(()=>{const t=window.__telao();window.__p=setInterval(()=>{for(const a of t.alunos.values())if(a.time!=null&&Math.random()<(a.time==0?.55:.35))t.puxa(a.id)},450)})()""")
    await T.wait_for_timeout(2500);await T.screenshot(path=OUT+'g-jogo.png')
    r=await T.evaluate(ENQ);check('a câmera mostra todos os Bips',all(r),r)
    await T.evaluate("clearInterval(window.__p)")
    r=await T.evaluate("""(()=>{const t=window.__telao(),[V,A]=[t.time(0),t.time(1)];const dt=1/60;let a=0,b=0;
      for(let i=0;i<60*120&&t.fase=='jogo';i++){a+=dt;b+=dt;if(a>=1.2){a=0;V.forEach(x=>t.puxa(x.id))}if(b>=3){b=0;A.forEach(x=>t.puxa(x.id))}t.passo(dt)}return {f:t.fase,v:t.vencedor,X:t.X}})()""")
    check('o time que acerta mais rápido puxa o lenço até a sua linha e vence',r['f']=='fim' and r['v']==0 and r['X']<=-4,r)
    await T.wait_for_timeout(3000)
    pod=await T.inner_text('#tPod') if await T.is_visible('#tPod') else ''
    check('fim mostra o time campeão, os destaques e os acertos de cada time','Vermelho venceu' in pod and 'Maior sequência' in pod,pod[:160])
    await T.screenshot(path=OUT+'g-fim.png')
    txt=await c.inner_text('#cMsg');check('celular do time vencedor comemora','Seu time venceu' in txt,txt[:80])
    await T.evaluate("(()=>{window.__telao().TEMPO=2})()");await T.click('#tDeNovo');await T.wait_for_timeout(4300)
    r=await T.evaluate("(()=>{const t=window.__telao();t.X=1;t.V=0;for(let i=0;i<60*3&&t.fase=='jogo';i++)t.passo(1/60);return {f:t.fase,v:t.vencedor}})()")
    check('revanche; quando o tempo acaba, vence quem está ganhando',r['f']=='fim' and r['v']==1,r)
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
