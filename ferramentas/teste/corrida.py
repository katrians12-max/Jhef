import asyncio,sys
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT='/home/claude/trabalho/'
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
NOMES=['Ana','Bia','Caio','Duda','Enzo','Fê','Gui']
ENQ="""(()=>{const t=window.__telao(),c=t.cam;c.updateMatrixWorld();return t.lista().map(a=>{const v=a.G.position.clone().setY(1).project(c);return Math.abs(v.x)<=1&&Math.abs(v.y)<=1&&v.z<1})})()"""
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
    await T.goto(B+'/corrida.html?local#telao&sala=c1&cod=7310&modo=tabuada');await T.wait_for_timeout(700)
    check('telão abre com o código e o lobby vazio',await T.inner_text('#tCod2')=='7310' and await T.is_visible('#tNin'))
    cels=[]
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/corrida.html?local&sala=c1&nome={n}#p-c{i}');cels.append(m)
    await T.wait_for_timeout(2800)
    r=await T.evaluate("(()=>{const t=window.__telao();const l=t.lista();return {n:l.length,raias:l.map(a=>a.raia),bips:l.filter(a=>a.G&&a.G.visible).length}})()")
    check('7 alunos viram 7 corredores, cada um na sua raia',r['n']==7 and sorted(r['raias'])==list(range(7)) and r['bips']==7,r)
    await T.screenshot(path=OUT+'k-lobby.png')
    txt=await cels[0].inner_text('#cMsg');check('celular mostra a raia do aluno','raia' in txt,txt[:120])
    await T.click('#tGo');await T.wait_for_timeout(4300)
    check('contagem e a corrida começa',await T.evaluate("window.__telao().fase")=='corrida')
    c0=cels[0];await c0.wait_for_timeout(400)
    check('no celular aparece a conta com 4 respostas',await c0.is_visible('#cJogo') and await c0.locator('#cOps button').count()==4)
    idc=await c0.evaluate("window.__ctl().ID")
    r0=await c0.evaluate("window.__ctl().conta.r");await c0.click(f'#cOps button[data-v="{r0}"]');await T.wait_for_timeout(250)
    r=await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{idc}');return {{ac:a.acertos,v:a.v}}}})()")
    check('conta certa dá impulso no Bip',r['ac']==1 and r['v']>0.5,r)
    for k in range(3):
      await c0.wait_for_timeout(380);r0=await c0.evaluate("window.__ctl().conta.r");await c0.click(f'#cOps button[data-v="{r0}"]')
    await T.wait_for_timeout(250);sq=await T.evaluate(f"window.__telao().alunos.get('{idc}').seq");s2=await c0.inner_text('#cSeq')
    check('acertos seguidos aumentam a sequência (telão e celular)',sq==4 and '4' in s2,(sq,s2))
    await c0.screenshot(path=OUT+'k-cel-jogo.png')
    await c0.wait_for_timeout(380)
    errado=await c0.evaluate("(()=>{const c=window.__ctl().conta;return c.ops.find(v=>v!=c.r)})()");await c0.click(f'#cOps button[data-v="{errado}"]');await T.wait_for_timeout(200)
    dis=await c0.evaluate("[...document.querySelectorAll('#cOps button')].every(b=>b.disabled)")
    r=await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{idc}');return {{seq:a.seq,erros:a.erros}}}})()")
    check('conta errada zera a sequência e trava as respostas um instante',dis and r['seq']==0 and r['erros']==1,r)
    r=await T.evaluate(f"(()=>{{const t=window.__telao(),a=t.alunos.get('{idc}');a.v=3;for(let i=0;i<180;i++)t.passo(1/60);return a.v}})()")
    check('sem acertar, o Bip vai perdendo velocidade',r<1.8,r)
    r=await T.evaluate("""(()=>{const t=window.__telao(),[A,Bc]=t.lista();for(const a of t.lista()){a.s=0;a.v=0;a.seq=0}
      const dt=1/60;let tA=0,tB=0;for(let i=0;i<60*15;i++){tA+=dt;tB+=dt;if(tA>=1.5){tA=0;t.acerto(A.id)}if(tB>=4){tB=0;t.acerto(Bc.id)}t.passo(dt)}return {A:A.s,B:Bc.s}})()""")
    check('quem acerta mais rápido corre mais',r['A']>r['B']*1.8,r)
    await T.evaluate("""(()=>{const t=window.__telao();t.lista().forEach((a,k)=>{a.s=18+k*1.6;a.v=2+k*.2});window.__rr=setInterval(()=>t.lista().forEach((a,k)=>{if(Math.random()<.4)t.acerto(a.id)}),600);t.camReset()})()""")
    await T.wait_for_timeout(3500);await T.screenshot(path=OUT+'k-corrida.png')
    r=await T.evaluate(ENQ);check('a câmera mostra todos os corredores',all(r),r)
    await T.evaluate("clearInterval(window.__rr)")
    m=await ctx.new_page();await m.goto(B+'/corrida.html?local&sala=c1&nome=Hugo#p-c9');await m.wait_for_timeout(2600)
    r=await T.evaluate("(()=>{const a=[...window.__telao().alunos.values()].find(x=>x.nome=='Hugo');return a?{raia:a.raia,s:a.s,vis:a.G&&a.G.visible}:null})()")
    check('aluno que chega no meio ganha uma raia nova e larga do zero',r and r['raia']==7 and r['s']==0 and r['vis'],r)
    st=await m.inner_text('#cSt');check('o aluno novo já vê a sua posição',' de ' in st,st)
    await T.evaluate("(()=>{const t=window.__telao();for(let i=0;i<60*200;i++){if(t.fase!='corrida')break;t.lista().forEach((a,k)=>{if(i%(40+k*12)==0)t.acerto(a.id)});t.passo(1/60)}})()")
    await T.wait_for_timeout(800)
    pod=await T.inner_text('#tPod') if await T.is_visible('#tPod') else ''
    check('a corrida termina com pódio, medalhas e destaques',await T.evaluate("window.__telao().fase")=='fim' and '🥇' in pod and 'Mais contas certas' in pod,pod[:160])
    await T.screenshot(path=OUT+'k-podio.png')
    txt=await c0.inner_text('#cMsg');check('celular mostra a colocação e as contas certas','lugar' in txt and 'Acertou' in txt,txt[:120])
    await c0.screenshot(path=OUT+'k-cel-fim.png')
    await T.click('#tDeNovo');await T.wait_for_timeout(600);check('nova corrida volta ao lobby',await T.is_visible('#tLob'))
    await T.click('#tGo');await T.wait_for_timeout(4300);await T.click('#tFim');await T.wait_for_timeout(400)
    check('botão Encerrar corrida termina na hora',await T.evaluate("window.__telao().fase")=='fim')
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
