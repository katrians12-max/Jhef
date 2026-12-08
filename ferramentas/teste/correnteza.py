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
    r=await T.evaluate("(()=>{const t=window.__telao();return {n:t.alunos.size,botes:t.botes.map(b=>b.membros.length),bips:t.botes.map(b=>Object.keys(b.bips).length)}})()")
    check('7 alunos entram e viram 2 canoas (4 + 3), um Bip com remo para cada aluno',r['n']==7 and sorted(r['botes'])==[3,4] and sorted(r['bips'])==[3,4],r)
    await T.screenshot(path=OUT+'c-lobby.png')
    txt=await cels[0].inner_text('#cMsg')
    check('celular mostra a canoa e os colegas de equipe na espera','Canoa' in txt and 'Ana' in txt,txt[:140])
    await cels[0].screenshot(path=OUT+'c-cel-espera.png')
    await T.click('#tGo');await T.wait_for_timeout(4300)
    r=await T.evaluate("window.__telao().fase")
    check('contagem 3-2-1 e a corrida começa',r=='corrida',r)
    c0=cels[0];await c0.wait_for_timeout(400)
    check('no celular aparece a conta com 4 respostas',await c0.is_visible('#cJogo') and await c0.locator('#cOps button').count()==4)
    idc=await c0.evaluate("window.__ctl().ID")
    # conta certa -> o Bip rema
    r0=await c0.evaluate("window.__ctl().conta.r");await c0.click(f'#cOps button[data-v="{r0}"]');await T.wait_for_timeout(250)
    r=await T.evaluate(f"(()=>{{const t=window.__telao(),a=t.alunos.get('{idc}'),b=t.botes[a.time],bp=b.bips[a.id];return {{ac:a.acertos,seq:a.seq,rema:bp.ph<1||bp.fila>0}}}})()")
    check('conta certa no celular faz o Bip remar no telão',r['ac']==1 and r['seq']==1 and r['rema'],r)
    for k in range(3):
      await c0.wait_for_timeout(380);r0=await c0.evaluate("window.__ctl().conta.r");await c0.click(f'#cOps button[data-v="{r0}"]')
    await T.wait_for_timeout(250)
    sq=await T.evaluate(f"window.__telao().alunos.get('{idc}').seq");s2=await c0.inner_text('#cSeq')
    check('acertos seguidos aumentam a sequência (telão e celular)',sq==4 and '4' in s2,(sq,s2))
    await c0.screenshot(path=OUT+'c-cel-jogo.png')
    await c0.wait_for_timeout(380)
    errado=await c0.evaluate("(()=>{const c=window.__ctl().conta;return c.ops.find(v=>v!=c.r)})()");await c0.click(f'#cOps button[data-v="{errado}"]');await T.wait_for_timeout(200)
    dis=await c0.evaluate("[...document.querySelectorAll('#cOps button')].every(b=>b.disabled)")
    r=await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{idc}');return {{seq:a.seq,erros:a.erros}}}})()")
    check('conta errada zera a sequência e trava os botões um instante',dis and r['seq']==0 and r['erros']==1,r)
    # simulação: equipe rápida x equipe lenta
    r=await T.evaluate("""(()=>{const t=window.__telao(),[A,Bc]=t.botes;t.botes.forEach(b=>{t.coloca(b,0,0);b.membros.forEach(a=>{a.seq=0;a.acertos=0})});
      const dt=1/60;let tA=0,tB=0;for(let i=0;i<60*30;i++){tA+=dt;tB+=dt;
        if(tA>=1.5){tA=0;A.membros.forEach(a=>t.rema(a.id))} if(tB>=4){tB=0;Bc.membros.forEach(a=>t.rema(a.id))} t.passo(dt)}
      return {A:A.s,B:Bc.s,vA:A.v,vB:Bc.v}})()""")
    check('a equipe que acerta mais rápido vai mais longe',r['A']>r['B']*1.4,r)
    # justiça: canoa de 4 e de 3 no mesmo ritmo andam parecido
    r=await T.evaluate("""(()=>{const t=window.__telao(),[A,Bc]=t.botes;t.botes.forEach(b=>{t.coloca(b,0,0);b.v=0;b.membros.forEach(a=>{a.seq=0})});
      for(const b of t.botes)for(const id in b.bips){b.bips[id].fila=0;b.bips[id].ph=1}
      const dt=1/60;let tt=0;for(let i=0;i<60*30;i++){tt+=dt;if(tt>=2.5){tt=0;t.botes.forEach(b=>b.membros.forEach(a=>{t.rema(a.id);a.seq=Math.min(a.seq,1)}))}t.passo(dt)}
      return {A:A.s,B:Bc.s,nA:A.membros.length,nB:Bc.membros.length}})()""")
    check('canoa de 4 e canoa de 3 no mesmo ritmo andam quase igual (justo)',abs(r['A']-r['B'])/max(r['A'],r['B'])<.06,r)
    # sequência deixa o remo mais rápido
    r=await T.evaluate("""(()=>{const t=window.__telao(),b=t.botes[0],a=b.membros[0],bp=b.bips[a.id];bp.fila=0;bp.ph=1;a.seq=0;t.rema(a.id);t.passo(1/60);const d1=bp.dur;
      bp.fila=0;bp.ph=1;a.seq=5;t.rema(a.id);t.passo(1/60);return {d1,d6:bp.dur}})()""")
    check('com sequência alta a remada fica mais rápida',r['d6']<r['d1']-.25,r)
    # rio e queda
    r=await T.evaluate("(()=>{const t=window.__telao();return {ang:t.angMax(),q:t.quedas.length}})()")
    check("o rio tem curvas e quedas d'água",r['ang']>0.7 and r['q']>=1,r)
    r=await T.evaluate("""(()=>{const t=window.__telao(),b=t.botes[0],q=t.quedas[0];t.coloca(b,q-4,4);b.quedas=0;const y0=b.y;let voou=false;
      for(let i=0;i<60*4;i++){t.passo(1/60);if(b.y>t.ponto(b.s,0).y+.2)voou=true;if(b.s>q+8)break}return {y0,y1:b.y,voou,quedas:b.quedas}})()""")
    check("na queda d'água a canoa voa e cai lá embaixo",r['voou'] and r['y1']<r['y0']-2 and r['quedas']==1,r)
    # fotos
    await T.evaluate("""(()=>{const t=window.__telao();t.botes.forEach((b,k)=>{t.coloca(b,60+k*2.5,3);b.membros.forEach(a=>{a.seq=3});});
      window.__rem=setInterval(()=>{t.botes.forEach(b=>b.membros.forEach(a=>{if(Math.random()<.5)t.rema(a.id)}))},700);t.camReset()})()""")
    await T.wait_for_timeout(3500);await T.screenshot(path=OUT+'c-corrida.png')
    r=await T.evaluate("""(()=>{const t=window.__telao(),c=t.cam;c.updateMatrixWorld();return t.botes.map(b=>[b.CL/2,-b.CL/2].every(ds=>{const p=t.ponto(b.s+ds,t.raia(b.i)),v=new THREE.Vector3(p.x,b.y+1.6,p.z).project(c);return Math.abs(v.x)<=1&&Math.abs(v.y)<=1&&v.z<1}))})()""")
    check('a câmera mostra todas as canoas inteiras',all(r),r)
    await T.evaluate("""(()=>{const t=window.__telao(),q=t.quedas[0];t.botes.forEach((b,k)=>t.coloca(b,q-14-k*2,4));t.camReset()})()""")
    await T.wait_for_timeout(3200);await T.screenshot(path=OUT+'c-queda.png')
    await T.evaluate("clearInterval(window.__rem)")
    # aluno que chega no meio da corrida
    m=await ctx.new_page();await m.goto(B+'/correnteza.html?local&sala=t1&nome=Hugo#p-a9');await m.wait_for_timeout(2500)
    r=await T.evaluate("window.__telao().botes.map(b=>b.membros.length)");check('aluno que chega no meio entra na canoa com menos gente',sorted(r)==[4,4],r)
    # fim
    await T.evaluate("(()=>{const t=window.__telao();t.L=Math.max(...t.botes.map(b=>b.s))+20;for(let i=0;i<60*120;i++){if(t.fase!='corrida')break;t.botes.forEach(b=>b.membros.forEach(a=>{if(i%90==0)t.rema(a.id)}));t.passo(1/60)}})()")
    await T.wait_for_timeout(700)
    r=await T.evaluate("window.__telao().fase");pod=await T.inner_text('#tPod') if await T.is_visible('#tPod') else ''
    check('a corrida termina e mostra o pódio com os destaques',r=='fim' and 'Mais contas certas' in pod and 'Maior sequência' in pod,(r,pod[:200]))
    await T.screenshot(path=OUT+'c-podio.png')
    txt=await c0.inner_text('#cMsg');check('celular mostra a colocação e quantas contas o aluno acertou','lugar' in txt and 'acertou' in txt,txt[:120])
    await c0.screenshot(path=OUT+'c-cel-fim.png')
    await T.click('#tDeNovo');await T.wait_for_timeout(500);check('nova corrida volta ao lobby',await T.is_visible('#tLob'))
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
