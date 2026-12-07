import asyncio,sys
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT='/home/claude/trabalho/'
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
NOMES=['Ana','Bia','Caio','Duda','Enzo','Fê','Gui']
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
    await T.goto(B+'/correnteza.html?local#telao&sala=t1&cod=4821&modo=tabuada');await T.wait_for_timeout(600)
    check('telão abre com o código e o lobby vazio',await T.inner_text('#tCod2')=='4821' and await T.is_visible('#tNin'))
    cels=[]
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/correnteza.html?local&sala=t1&nome={n}#p-a{i}');cels.append(m)
    await T.wait_for_timeout(2600)
    r=await T.evaluate("(()=>{const t=window.__telao();return {n:t.alunos.size,botes:t.botes.map(b=>b.membros.length)}})()")
    check('7 alunos entram e viram 2 botes (4 + 3)',r['n']==7 and sorted(r['botes'])==[3,4],r)
    await T.screenshot(path=OUT+'c-lobby.png')
    txt=await cels[0].inner_text('#cMsg')
    check('celular mostra o bote e o lugar do aluno na espera','Bote' in txt and ('Esquerda' in txt or 'Direita' in txt or 'Turbo' in txt or 'Freio' in txt),txt[:120])
    await cels[0].screenshot(path=OUT+'c-cel-espera.png')
    await T.click('#tGo');await T.wait_for_timeout(4300)
    r=await T.evaluate("window.__telao().fase")
    check('contagem 3-2-1 e a corrida começa',r=='corrida',r)
    vis=await cels[0].is_visible('#cJogo');check('no celular aparecem a conta e o botão BOMBEAR',vis)
    # resolve uma conta certa e bombeia
    c0=cels[0]
    r0=await c0.evaluate("window.__ctl().conta.r");await c0.click(f'#cOps button[data-v="{r0}"]');await c0.wait_for_timeout(450)
    ar=await c0.evaluate("window.__ctl().ar");check('conta certa enche a bombinha (+1 de ar)',ar==1,ar)
    meu=await c0.evaluate("window.__ctl().meu.lugares")
    pos0=await T.evaluate(f"(()=>{{const t=window.__telao(),a=t.alunos.get(window.__id0||'') ;return null}})()")
    idc=await c0.evaluate("window.__ctl().ID")
    antes=await T.evaluate(f"(()=>{{const t=window.__telao(),a=t.alunos.get('{idc}'),b=t.botes[a.time];return [b.vx,b.vy]}})()")
    await c0.dispatch_event('.pump','pointerdown');await T.wait_for_timeout(120)
    depois=await T.evaluate(f"(()=>{{const t=window.__telao(),a=t.alunos.get('{idc}'),b=t.botes[a.time];return [b.vx,b.vy,a.jatos||0]}})()")
    check('BOMBEAR no celular empurra o bote no telão',depois[2]==1,(meu,antes,depois))
    ar=await c0.evaluate("window.__ctl().ar");check('o sopro gasta o ar',ar==0,ar)
    await c0.dispatch_event('.pump','pointerdown');await T.wait_for_timeout(120)
    j=await T.evaluate(f"window.__telao().alunos.get('{idc}').jatos");check('sem ar não sopra (precisa resolver a conta)',j==1,j)
    # conta errada trava um pouco
    errado=await c0.evaluate("(()=>{const c=window.__ctl().conta;return c.ops.find(v=>v!=c.r)})()");await c0.click(f'#cOps button[data-v="{errado}"]')
    dis=await c0.evaluate("[...document.querySelectorAll('#cOps button')].every(b=>b.disabled)");check('conta errada mostra a resposta e trava os botões um instante',dis)
    await c0.screenshot(path=OUT+'c-cel-jogo.png')
    # rio com curvas e quedas
    r=await T.evaluate("(()=>{const t=window.__telao();return {ang:t.angMax(),q:t.quedas.length,p:t.postos.length}})()")
    check('o rio tem curvas fortes (mais de 40 graus)',r['ang']>0.7,r)
    check('o rio tem quedas d\'água',r['q']>=1,r)
    # queda: o bote voa e cai lá embaixo
    r=await T.evaluate("""(()=>{const t=window.__telao(),b=t.botes[0],q=t.quedas[0];t.coloca(b,q-5,0,4);const y0=b.y;let voou=false;
      for(let i=0;i<60*4;i++){t.passo(1/60);if(b.y>t.ponto(b.s,0).y+.2)voou=true;if(b.s>q+8)break}return {y0,y1:b.y,voou,quedas:b.quedas}})()""")
    check('na queda d\'água o bote voa e cai mais embaixo',r['voou'] and r['y1']<r['y0']-2 and r['quedas']==1,r)
    # espinho fura a boia
    r=await T.evaluate("""(()=>{const t=window.__telao(),b=t.botes[1];t.botes.forEach(x=>{if(x!==b)t.coloca(x,42,-2,0)});t.coloca(b,40,t.hw-2,0);b.inv=0;b.vida=3;b.furos=0;const p=t.ponto(b.s,0),c=Math.cos(p.a),s=Math.sin(p.a);b.vx=-s*5;b.vz=c*5;
      for(let i=0;i<30;i++)t.passo(1/60);return {vida:b.vida,furos:b.furos}})()""")
    check('bater nos espinhos da margem fura a boia',r['vida']==2 and r['furos']==1,r)
    await T.wait_for_timeout(600)
    st=await c0.inner_text('#cSt');check('celular mostra a boia (corações)','♥' in st,st)
    r=await T.evaluate("""(()=>{const t=window.__telao(),b=t.botes[1];const bate=()=>{t.botes.forEach(x=>{if(x!==b)t.coloca(x,42,-2,0)});t.coloca(b,40,t.hw-2,0);b.inv=0;const p=t.ponto(b.s,0),c=Math.cos(p.a),s=Math.sin(p.a);b.vx=-s*5;b.vz=c*5;for(let i=0;i<30;i++)t.passo(1/60)};
      bate();bate();const est=b.estoura>0;for(let i=0;i<60*3;i++){t.botes.forEach(x=>{if(x!==b)t.coloca(x,b.s+2,-2,0)});t.passo(1/60)}return {est,vida:b.vida,estouros:b.estouros}})()""")
    check('3 furos estouram a boia e o bote volta com a boia nova',r['est'] and r['vida']==3 and r['estouros']==1,r)
    # fotos: curva e queda
    await T.evaluate("""(()=>{const t=window.__telao();let best=60,bd=0;for(let s=40;s<t.L-30;s+=4){const d=Math.abs(t.ponto(s+12,0).a-t.ponto(s,0).a);if(d>bd){bd=d;best=s}}
      t.botes.forEach((b,k)=>{t.coloca(b,best-4+k*2,(k?2:-2),4);b.vida=3;b.inv=0;b.pisca=0})})()""")
    await T.wait_for_timeout(2500);await T.screenshot(path=OUT+'c-curva.png')
    await T.evaluate("(()=>{const t=window.__telao(),q=t.quedas[0];t.botes.forEach((b,k)=>{t.coloca(b,q-20-k*4,(k?2.5:-2.5),4);b.inv=0;b.pisca=0})})()")
    await T.wait_for_timeout(3000);await T.screenshot(path=OUT+'c-queda.png')
    # corrida curta até o fim
    await T.evaluate("(()=>{const t=window.__telao();t.L=60;for(let i=0;i<60*40;i++){if(t.fase!='corrida')break;t.passo(1/60)}})()")
    await T.wait_for_timeout(700)
    r=await T.evaluate("window.__telao().fase");check('a corrida termina e mostra o pódio',r=='fim' and await T.is_visible('#tPod'),r)
    await T.screenshot(path=OUT+'c-podio.png')
    txt=await cels[0].inner_text('#cMsg');check('celular mostra a colocação do bote','lugar' in txt,txt[:80])
    await T.click('#tDeNovo');await T.wait_for_timeout(500);check('nova corrida volta ao lobby',await T.is_visible('#tLob'))
    await T.click('#tGo');await T.wait_for_timeout(5200);await T.evaluate("(()=>{const t=window.__telao();for(const b of t.botes){const a=t.alunos.get(b.lugar.dir);if(a)t.jato(b,'dir',a)}})()");await T.wait_for_timeout(200);await T.screenshot(path=OUT+'c-corrida.png')
    # aluno que chega no meio da corrida
    m=await ctx.new_page();await m.goto(B+'/correnteza.html?local&sala=t1&nome=Hugo#p-a9');await m.wait_for_timeout(2500)
    r=await T.evaluate("window.__telao().botes.map(b=>b.membros.length)");check('aluno que chega no meio entra no bote com menos gente',sorted(r)==[4,4],r)
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
