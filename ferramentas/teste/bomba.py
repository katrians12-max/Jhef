import asyncio
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT='/home/claude/trabalho/'
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
NOMES=['Ana','Bia','Caio','Duda','Eva']
BOTS="""(n)=>{const bc=new BroadcastChannel('bip-bomba-b1');window.__bc=bc;const f=()=>{for(let i=0;i<n;i++)bc.postMessage({ev:'oi',p:{id:'bot'+i,nome:'Robô '+(i+1)}})};f();window.__bt=setInterval(f,1500)}"""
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
    await T.goto(B+'/bomba.html?local#telao&sala=b1&cod=7070&modo=tabuada');await T.wait_for_timeout(700)
    check('telão abre com o código e o lobby vazio',await T.inner_text('#tCod2')=='7070' and await T.is_visible('#tNin'))
    cel={}
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/bomba.html?local&sala=b1&nome={n}#p-x{i}');cel['x'+str(i)]=m
    await T.wait_for_timeout(2600)
    est=await T.inner_text('#tEst');check('lobby: 5 na roda, 3 vidas, 1 bomba','5 na roda' in est and '3 vidas' in est and '1 bomba' in est,est)
    await T.screenshot(path=OUT+'bo-lobby.png')
    await T.click('#tGo');await T.wait_for_function("window.__telao().fase=='jogo'",timeout=8000);await T.wait_for_timeout(500)
    r=await T.evaluate("(()=>{const t=window.__telao();return {nb:t.bombas.length,h:t.bombas[0].h.id,roda:t.roda.map(a=>a.id)}})()")
    check('o pavio é aceso: uma bomba na mão de alguém da roda',r['nb']==1 and r['h'] in r['roda'],r)
    h=r['h'];mh=cel[h];await mh.wait_for_selector('#cJogo:not([hidden])',timeout=4000)
    check('quem está com a bomba vê a conta no celular',await mh.locator('#cOps button').count()==4)
    nome_h=await T.evaluate(f"window.__telao().alunos.get('{h}').nome");await T.wait_for_timeout(400)
    com=await T.inner_text('#tComN');check('a TV mostra grande o nome de quem está com a bomba',com==nome_h,(com,nome_h))
    r=await T.evaluate(f"(()=>{{const t=window.__telao(),a=t.alunos.get('{h}'),c=t.cam;c.updateMatrixWorld();const v=a.G.position.clone().setY(1.5).project(c);return {{x:v.x,y:v.y}}}})()")
    check('a câmera segue a bomba (quem está com ela fica no meio da tela)',abs(r['x'])<.45 and abs(r['y'])<.6,r)
    await T.screenshot(path=OUT+'bo-jogo.png');await mh.screenshot(path=OUT+'bo-cel-bomba.png')
    r=await T.evaluate(f"(()=>{{const t=window.__telao(),a=t.alunos.get('{h}'),s=new Set();for(let i=0;i<60;i++)s.add(t.proximo(a).id);return [...s]}})()")
    check('o destino da bomba é sorteado (nunca quem está com ela)',len(r)>=3 and h not in r,r)
    errado=await mh.evaluate("(()=>{const c=window.__ctl().conta;return c.ops.find(v=>v!=c.r)})()");await mh.click(f'#cOps button[data-v="{errado}"]');await T.wait_for_timeout(300)
    r=await T.evaluate(f"window.__telao().bombas[0].h.id");check('conta errada: a bomba continua na mão',r==h,r)
    await mh.wait_for_timeout(1400);cr=await mh.evaluate("window.__ctl().conta.r");await mh.click(f'#cOps button[data-v="{cr}"]')
    try:await T.wait_for_function(f"window.__telao().bombas[0].h.id!='{h}'&&!window.__telao().bombas[0].voo",timeout=4000)
    except Exception:pass
    r=await T.evaluate("(()=>{const b=window.__telao().bombas[0];return {h:b.h.id,voo:!!b.voo}})()");prox=r['h']
    check('conta certa: a bomba voa para outro aluno da roda',r['h']!=h and r['h'] in cel and not r['voo'],(r,h))
    await T.wait_for_timeout(500);com=await T.inner_text('#tComN');nome_p=await T.evaluate(f"window.__telao().alunos.get('{prox}').nome")
    check('o nome na TV troca para o novo dono da bomba',com==nome_p,(com,nome_p))
    r=await T.evaluate("(()=>{const t=window.__telao();return {seq:t.simula(60),ini:t.bombas[0].h.id,n:t.naRoda().length}})()")
    seq=r['seq'];n=r['n'];pior=99
    for i,x in enumerate(seq):
      for j in range(i+1,len(seq)):
        if seq[j]==x:pior=min(pior,len(set(seq[i+1:j])));break
    from collections import Counter
    cont=Counter(seq)
    check('sorteio justo: ninguém recebe de novo logo em seguida e todos recebem quase o mesmo tanto',pior>=(n-1)//2 and max(cont.values())-min(cont.values())<=2 and len(cont)==n,(pior,dict(cont),seq[:16]))
    await T.evaluate(f"(()=>{{const t=window.__telao();t.bombas[0].h=t.alunos.get('{prox}');t.bombas[0].ant=null}})()")
    # explosão
    await T.evaluate("window.__telao().acelera(.05)");await T.wait_for_timeout(700)
    r=await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{prox}');return {{v:a.vidas,exp:a.exp,nb:window.__telao().bombas.length}}}})()")
    check('o pavio acabou: BUM, perde uma vida',r['v']==2 and r['exp']==1,r)
    await T.screenshot(path=OUT+'bo-bum.png')
    t3=await T.inner_text('#tGrito');check('a TV mostra o BUM e quem perdeu a vida','BUM' in t3,t3)
    await T.wait_for_function("window.__telao().bombas.length==1",timeout=6000)
    r=await T.evaluate("window.__telao().explosoes");check('depois de um instante, uma bomba nova é acesa',r==1)
    r=await T.evaluate("(()=>{const b=window.__telao().bombas[0];return b.dur})()");check('o pavio novo é mais curto que o primeiro',r<24*1.2,r)
    # alguém sai da roda
    vit=await T.evaluate("window.__telao().bombas[0].h.id")
    await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{vit}');a.vidas=1;window.__telao().acelera(.05)}})()");await T.wait_for_timeout(1500)
    r=await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{vit}');return {{fora:a.fora,roda:window.__telao().naRoda().length}}}})()")
    check('sem vidas: sai da roda e vira torcida',r['fora']==1 and r['roda']==4,r)
    t4=await cel[vit].inner_text('#cMT');check('no celular de quem saiu: agora é torcida','saiu' in t4,t4)
    m=await ctx.new_page();await m.goto(B+'/bomba.html?local&sala=b1&nome=Hugo#p-x9');await m.wait_for_timeout(2600)
    t5=await m.inner_text('#cMP');check('quem chega no meio entra na próxima rodada','próxima rodada' in t5,t5)
    await T.wait_for_timeout(2500);await T.screenshot(path=OUT+'bo-torcida.png')
    # até sobrar um
    for _ in range(30):
      n=await T.evaluate("window.__telao().naRoda().length")
      if n<=1 or await T.evaluate("window.__telao().fase")=='fim':break
      await T.evaluate("(()=>{const t=window.__telao();for(const b of t.bombas)b.h.vidas=1;t.acelera(.05)})()");await T.wait_for_timeout(2300)
    await T.wait_for_function("window.__telao().fase=='fim'",timeout=8000)
    pod=await T.inner_text('#tPod');check('fim: o último Bip de pé vence, com pódio e destaques','último Bip de pé' in pod and '🥇' in pod and 'Mais passes' in pod,pod[:200])
    await T.screenshot(path=OUT+'bo-podio.png')
    txt=await cel['x0'].inner_text('#cMsg');check('celular mostra a colocação','lugar' in txt,txt[:100])
    # turma grande: mais bombas
    await T.click('#tDeNovo');await T.wait_for_timeout(500);await T.evaluate(BOTS,12);await T.wait_for_timeout(1500)
    est=await T.inner_text('#tEst');check('com 18 alunos, 2 bombas ao mesmo tempo','2 bombas' in est,est)
    await T.click('#tGo');await T.wait_for_function("window.__telao().fase=='jogo'",timeout=8000);await T.wait_for_timeout(2500)
    r=await T.evaluate("window.__telao().bombas.map(b=>b.h.id)");check('as 2 bombas começam em lugares diferentes da roda',len(r)==2 and r[0]!=r[1],r)
    out=await T.inner_text('#tComO');check('a TV avisa com quem está a outra bomba','também com' in out,out)
    await T.screenshot(path=OUT+'bo-grande.png')
    await T.click('#tPausa');await T.wait_for_timeout(1500);r1=await T.evaluate("window.__telao().bombas.map(b=>b.rest)");await T.wait_for_timeout(1200);r2=await T.evaluate("window.__telao().bombas.map(b=>b.rest)")
    check('pausar congela o pavio',r1==r2,(r1,r2));await T.click('#tPausa')
    await T.click('#tFim');await T.wait_for_timeout(400);check('botão Encerrar termina na hora',await T.evaluate("window.__telao().fase")=='fim')
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
