"""Bip Zombies (protótipo): mira pelo ângulo, tiro só com conta certa, partes do corpo, ondas, fim de jogo, celular.
uso: python3 ferramentas/teste/zombies.py [pasta das capturas]   (servidor em localhost:8767 servindo dist/)"""
import asyncio,sys,os
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
THREE=open(os.environ.get('THREE_JS','/home/claude/trabalho/lib/three.min.js')).read()
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i!='' and not c else ''))
ANDA=lambda seg:f"for(let i=0;i<{int(seg*20)};i++)__z.passo(.05)"
CERTA="(()=>{const c=__z.conta;__z.responde(c.ops.indexOf(c.r))})()"
ERRADA="(()=>{const c=__z.conta;__z.responde(c.ops.findIndex(x=>x!==c.r))})()"
async def mira(P,parte,i=0):
  """procura o ângulo que acerta a parte do zumbi i (o cano muda de lugar com o ângulo, então repete)"""
  for k in range(4):
    a=await P.evaluate(f"""(()=>{{const z=__z.zumbis[{i}],l=[];for(let a=-30;a<=75;a+=.25){{const h=__z.onde(a);if(h.z===z&&h.p=='{parte}')l.push(a)}}return l.length?l[Math.floor(l.length/2)]:null}})()""")
    if a is None:return None
    await P.evaluate(f"__z.ang={a}");await P.wait_for_timeout(250)
  return await P.evaluate(f"(()=>{{const h=__z.onde();return h.z===__z.zumbis[{i}]&&h.p=='{parte}'}})()")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader'])
    async def rt(r):
      u=r.request.url
      if 'three.min.js' in u:await r.fulfill(body=THREE,content_type='application/javascript')
      elif u.startswith(B):await r.continue_()
      else:await r.abort()
    errs=[]
    ctx=await b.new_context(viewport={'width':1280,'height':720});await ctx.route('**/*',rt)
    P=await ctx.new_page();P.on('pageerror',lambda e:errs.append(str(e)))
    await P.goto(B+'/zombies.html');await P.wait_for_timeout(1200)
    check('abre na tela inicial',await P.is_visible('#sStart') and await P.evaluate("__z.state")=='menu')
    await P.click('[data-m="somasub"]');check('escolhe as contas (mais e menos)',await P.get_attribute('[data-m="somasub"]','aria-pressed')=='true')
    await P.click('[data-m="tabuada"]')
    await P.click('#bGo');await P.wait_for_timeout(400)
    r=await P.evaluate("({s:__z.state,c:__z.conta,o:__z.onda,f:__z.fila.length})")
    check('começa a onda 1 com 2 zumbis e uma conta',r['s']=='play' and r['o']==1 and r['f']==2 and r['c']['r'] in r['c']['ops'] and len(set(r['c']['ops']))==4,r)
    txt=await P.inner_text('#qT');check('a conta aparece no painel',txt==r['c']['t'],txt)
    await P.evaluate("__z.TESTE.congela=true;__z.limpa();__z.plano()")
    # mira: arrastar para cima aumenta o ângulo; para baixo diminui; tem limite
    await P.evaluate("__z.ang=10");box=await P.evaluate("(()=>{const r=__z.mira();return [r.left+r.width*.6,r.top+r.height*.5]})()")
    await P.mouse.move(*box);await P.mouse.down();await P.mouse.move(box[0],box[1]-120,steps=6);await P.mouse.up()
    a1=await P.evaluate("__z.ang");check('arrastar para cima levanta a arma',a1>25,a1)
    await P.mouse.move(*box);await P.mouse.down();await P.mouse.move(box[0],box[1]+700,steps=8);await P.mouse.up()
    a2=await P.evaluate("__z.ang");check('a arma não passa de −30°',abs(a2+30)<1e-6,a2)
    await P.keyboard.down('ArrowUp');await P.evaluate(ANDA(.5));await P.keyboard.up('ArrowUp');await P.wait_for_timeout(150)
    a3=await P.evaluate("__z.ang");check('seta para cima também mira',a3>-10,a3)
    await P.wait_for_timeout(300);r=await P.evaluate("[document.getElementById('ang').textContent,Math.round(__z.ang)]");check('o ângulo aparece perto do Bip',r[0]==f"{r[1]}°",r)
    # conta errada: não atira e trava a arma
    await P.evaluate("__z.montaZumbi('comum',10)")
    t0=await P.evaluate("__z.stats.tiros");await P.evaluate(ERRADA)
    r=await P.evaluate("({t:__z.stats.tiros,tr:__z.trava,v:!document.getElementById('trava').hidden})")
    check('conta errada não atira e trava a arma',r['t']==t0 and r['tr']>1 and r['v'],r)
    c0=await P.evaluate("__z.conta.t");await P.evaluate(CERTA);t1=await P.evaluate("__z.stats.tiros")
    check('com a arma travada, nem a certa atira',t1==t0)
    await P.evaluate(ANDA(1.4))
    r=await P.evaluate("({tr:__z.trava,v:document.getElementById('trava').hidden})");check('depois de 1,3 s a arma destrava e vem conta nova',r['tr']==0 and r['v'],r)
    # cabeça: derruba na hora
    ok1=await mira(P,'cabeca');check('a mira encontra a cabeça do zumbi',ok1)
    alvo=await P.inner_text('#alvo');check('o rótulo mostra a parte mirada (CABEÇA)',alvo=='CABEÇA',alvo)
    await P.screenshot(path=OUT+'z-mira-cabeca.png')
    await P.evaluate(CERTA);await P.wait_for_timeout(150)
    r=await P.evaluate("({n:__z.zumbis.length,ab:__z.stats.abatidos,cb:__z.stats.cabeca,pts:__z.pts})")
    check('tiro na cabeça derruba o zumbi comum na hora',r['n']==0 and r['ab']==1 and r['cb']==1 and r['pts']>=20,r)
    # corpo: dois tiros
    await P.evaluate("__z.montaZumbi('comum',11)");ok2=await mira(P,'corpo')
    await P.evaluate(CERTA);await P.wait_for_timeout(200);hp=await P.evaluate("__z.zumbis[0].hp")
    check('tiro no corpo tira 50 (o zumbi comum continua de pé)',ok2 and hp==50,hp)
    await mira(P,'corpo');await P.evaluate(CERTA);await P.wait_for_timeout(150)
    check('o segundo tiro no corpo derruba',await P.evaluate("__z.zumbis.length")==0)
    # perna: 30 e fica lento
    await P.evaluate("__z.montaZumbi('comum',9)");ok3=await mira(P,'perna')
    await P.evaluate(CERTA);await P.wait_for_timeout(100);r=await P.evaluate("({hp:__z.zumbis[0].hp,l:__z.zumbis[0].lento})")
    check('tiro na perna tira 35 e deixa o zumbi lento',ok3 and r['hp']==65 and r['l']>2,r)
    await P.evaluate("__z.limpa()")
    # errou o alvo
    await P.evaluate("__z.ang=75");await P.wait_for_timeout(250);r0=await P.evaluate("[__z.stats.tiros,__z.stats.acertos]")
    await P.evaluate(CERTA);r1=await P.evaluate("[__z.stats.tiros,__z.stats.acertos]")
    check('conta certa com a mira no vazio: atira e erra',r1[0]==r0[0]+1 and r1[1]==r0[1],[r0,r1])
    # morcego voando: precisa mirar para cima; um tiro derruba
    await P.evaluate("__z.montaZumbi('voador',12)");await P.wait_for_timeout(200);ok4=await mira(P,'corpo')
    a=await P.evaluate("__z.ang");await P.evaluate(CERTA);await P.wait_for_timeout(150)
    check('o zumbi-morcego voa alto (mira para cima) e cai com um tiro',ok4 and a>12 and await P.evaluate("__z.zumbis.length")==0,a)
    # grandão aguenta mais
    await P.evaluate("__z.montaZumbi('grandao',13)");await mira(P,'cabeca');await P.evaluate(CERTA);await P.wait_for_timeout(150)
    hp=await P.evaluate("__z.zumbis[0].hp");check('o Grandão aguenta um tiro na cabeça (300 de vida)',hp==200,hp)
    vis=await P.evaluate("(()=>{const b=document.getElementById('qT');return getComputedStyle(b).opacity>.9&&getComputedStyle(document.getElementById('conta')).opacity>.9&&b.textContent==__z.conta.t})()")
    check('depois de vários tiros a conta continua visível no painel',vis)
    await P.screenshot(path=OUT+'z-grandao.png')
    await P.evaluate("__z.limpa()")
    # tiro SUPER: depois de 5 acertos seguidos, atravessa os zumbis da linha
    await P.evaluate("__z.superPronto=false");await P.evaluate("__z.montaZumbi('comum',8);__z.montaZumbi('comum',12)");ok5=await mira(P,'corpo',0)
    lab=await P.inner_text('#qLab');await P.evaluate("__z.superPronto=true");lab2=await P.inner_text('#qLab')
    check('o painel avisa quando o tiro SUPER está pronto',lab.lower()=='acerte para atirar' and 'SUPER' in lab2.upper() and await P.evaluate("document.getElementById('painel').classList.contains('super')"),[lab,lab2])
    hp0=await P.evaluate("__z.zumbis.map(z=>z.hp)");await P.evaluate(CERTA);await P.wait_for_timeout(150);hp1=await P.evaluate("__z.zumbis.map(z=>z.hp)")
    check('tiro SUPER atravessa os dois zumbis da linha com 50% a mais (75 no corpo)',ok5 and hp1==[25,25],[hp0,hp1])
    check('depois de usar, o SUPER acaba',not await P.evaluate("__z.superPronto"))
    await P.evaluate("__z.limpa()")
    await P.evaluate("__z.combo=0;for(let i=0;i<5;i++)__z.montaZumbi('comum',9+i*.01)")
    await mira(P,'cabeca',0);sup=[]
    for k in range(5):
      await P.evaluate(CERTA);await P.wait_for_timeout(60);sup.append(await P.evaluate("__z.superPronto"))
    check('5 acertos seguidos carregam o SUPER (e não antes)',sup==[False,False,False,False,True],sup)
    await P.evaluate("__z.limpa();__z.superPronto=false")
    # tiro na cabeça que derruba: a cabeça voa e entra a câmera lenta
    await P.evaluate("__z.montaZumbi('comum',10)");await mira(P,'cabeca');await P.evaluate(CERTA)
    r=await P.evaluate("({esc:__z.escala,cab:document.querySelectorAll('#pops .pop').length})")
    check('tiro na cabeça que derruba: câmera lenta por um instante',r['esc']<1,r)
    await P.wait_for_timeout(250);await P.screenshot(path=OUT+'z-cabeca-voa.png')
    await P.evaluate("__z.limpa()")
    # zumbis saem das covas
    cov=await P.evaluate("__z.covas.length");await P.evaluate("__z.TESTE.congela=false;__z.limpa()")
    r=await P.evaluate("(()=>{const z=__z.surge('comum');return {sobe:z.sobe,y:z.y,chao:z.chao,x:z.x,cova:__z.covas.some(c=>Math.abs(c-z.x)<.3)}})()")
    check('o zumbi comum sai de uma cova (começa debaixo da terra)',cov>=2 and r['sobe']>1 and r['y']<r['chao']-1 and r['cova'],r)
    await P.evaluate(ANDA(1.3));r=await P.evaluate("(()=>{const z=__z.zumbis[0];return {sobe:z.sobe,y:z.y,chao:__z.chaoEm(z.x)}})()")
    check('depois de 1 s ele está em pé no chão',r['sobe']==0 and abs(r['y']-r['chao'])<.05,r)
    r=await P.evaluate("(()=>{const z=__z.surge('voador');return z.x>20&&z.y>4})()");check('o morcego chega voando pela direita',r)
    await P.evaluate("__z.limpa();__z.TESTE.congela=true;__z.montaZumbi('comum',5)");await P.evaluate(ANDA(.2))
    check('zumbi perto do Bip: aparece o anel vermelho de perigo',await P.evaluate("__z.zumbis[0].perigo.material.opacity")>0.01)
    await P.evaluate("__z.limpa()")
    # zumbi chega no Bip: perde vida
    await P.evaluate("__z.TESTE.congela=false;__z.limpa();__z.montaZumbi('rapido',3.2)");await P.evaluate(ANDA(1))
    r=await P.evaluate("({v:__z.vidas,n:__z.zumbis.length})");check('zumbi que chega no Bip tira uma vida',r['v']==2 and r['n']==0,r)
    # ondas: limpou, vem a próxima com mais zumbis e mais rápidos
    await P.evaluate(ANDA(3.6));r=await P.evaluate("({o:__z.onda,f:__z.fila.length})")
    check('onda limpa: vem a onda 2 com mais zumbis',r['o']==2 and r['f']==4,r)
    comp=await P.evaluate("[1,2,3,4,5,8,12].map(w=>__z.composicao(w))")
    check('as ondas crescem (2, 4, 6, 8, 8, 14, 18 zumbis)',[len(c) for c in comp]==[2,4,6,8,8,14,18],[len(c) for c in comp])
    check('morcegos a partir da onda 3 e Grandão a partir da 5',all('voador' not in c for c in comp[:2]) and 'voador' in comp[2] and all('grandao' not in c for c in comp[:4]) and 'grandao' in comp[4])
    # zumbis andam de verdade até o Bip
    await P.evaluate("__z.limpa();__z.montaZumbi('comum',16)");x0=await P.evaluate("__z.zumbis[0].x");await P.evaluate(ANDA(1.5));x1=await P.evaluate("__z.zumbis[0].x")
    check('o zumbi anda em direção ao Bip',x1<x0-1,[x0,x1])
    await P.screenshot(path=OUT+'z-pc.png')
    # fim de jogo
    await P.evaluate("__z.limpa();for(let i=0;i<3;i++)__z.montaZumbi('rapido',2+i*2.2)");await P.evaluate(ANDA(4.5));await P.wait_for_timeout(1000)
    r=await P.evaluate("({s:__z.state,v:__z.vidas})");vis=await P.is_visible('#sEnd')
    check('sem vidas: fim de jogo com o resumo',r['s']=='end' and vis,r)
    rec=await P.evaluate("(()=>{const o=JSON.parse(localStorage.getItem('bipsite-runner:'+(localStorage.getItem('bipsite-cur')||'anon'))||'null')||{};return {b:(o.best||{}).zombies,runs:o.zruns,coins:o.zcoins,tot:(o.tot||{}).zombies}})()")
    check('guarda o recorde na chave do Runner (vai para a nuvem): onda × 100000 + pontos',bool(rec['b']) and rec['b']//100000>=2 and rec['runs']==1,rec)
    check('guarda as contas certas/erradas e os tiros na cabeça',rec['tot'] and rec['tot']['ok']>=7 and rec['tot']['cab']>=2,rec['tot'])
    g=await P.inner_text('#eGanho');moed=sum((rec['coins'] or {}).values())
    check('ganha Bipcoins: 3 por onda vencida + 1 a cada 5 contas certas',moed>=3+1 and f'+{moed} Bipcoins' in g,[moed,g])
    await P.screenshot(path=OUT+'z-fim.png')
    await P.keyboard.press('r');await P.wait_for_timeout(400)
    r=await P.evaluate("({s:__z.state,o:__z.onda,v:__z.vidas,p:__z.pts})");check('R recomeça na onda 1 com 3 vidas',r=={'s':'play','o':1,'v':3,'p':0},r)
    check('sem erros (computador)',not errs,errs[:3]);await ctx.close()
    # celular deitado: toque nos botões e arrastar mira
    errs2=[];ctx=await b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True);await ctx.route('**/*',rt)
    P=await ctx.new_page();P.on('pageerror',lambda e:errs2.append(str(e)))
    await P.goto(B+'/zombies.html');await P.wait_for_timeout(1000);await P.tap('#bGo');await P.wait_for_timeout(400)
    await P.evaluate("__z.TESTE.congela=true;__z.limpa();__z.plano();__z.montaZumbi('comum',10)");await mira(P,'cabeca')
    i=await P.evaluate("__z.conta.ops.indexOf(__z.conta.r)");await P.tap(f'.op[data-i="{i}"]');await P.wait_for_timeout(200)
    check('celular: tocar na resposta certa atira',await P.evaluate("__z.stats.tiros")==1 and await P.evaluate("__z.zumbis.length")==0)
    a0=await P.evaluate("__z.ang");cvb=await P.evaluate("(()=>{const r=__z.mira();return [r.left+r.width*.3,r.top+r.height*.7]})()")
    cdp=await ctx.new_cdp_session(P)
    async def toque(tipo,x,y):await cdp.send('Input.dispatchTouchEvent',{'type':tipo,'touchPoints':[] if tipo=='touchEnd' else [{'x':x,'y':y}]})
    await toque('touchStart',*cvb)
    for k in range(1,7):await toque('touchMove',cvb[0],cvb[1]-k*12);await P.wait_for_timeout(16)
    await toque('touchEnd',0,0);a1=await P.evaluate("__z.ang")
    check('celular: arrastar o dedo para cima levanta a arma',a1>a0+8,[a0,a1])
    sw=await P.evaluate("document.documentElement.scrollWidth<=innerWidth");check('celular: sem rolagem para o lado',sw)
    pb=await P.evaluate("(()=>{const c=__z.mira(),p=document.getElementById('painel').getBoundingClientRect();return c.bottom<=p.top+1})()")
    check('celular: a cena fica acima do painel das contas',pb)
    await P.screenshot(path=OUT+'z-cel.png')
    check('sem erros (celular)',not errs2,errs2[:3]);await ctx.close()
    # celular em pé e Fundamental 1
    ctx=await b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);await ctx.route('**/*',rt)
    P=await ctx.new_page();await P.goto(B+'/zombies.html#p-zf')
    await P.evaluate("""localStorage.setItem('bipsite-profiles',JSON.stringify([{id:'zf',name:'Ana',cloud:{turma:{fund1:true}}}]))""");await P.reload();await P.wait_for_timeout(900)
    check('Fundamental 1: aparece o aviso na tela inicial',await P.is_visible('#f1info'))
    await P.tap('#bGo');await P.wait_for_timeout(300)
    ts=[];
    for k in range(40):
      t=await P.evaluate("__z.conta.t");ts.append(t);await P.evaluate("__z.TESTE.congela=true;__z.limpa()");await P.evaluate(CERTA)
    import re
    def facil(t):
      m=re.match(r'^(\d+) ([×+−]) (\d+)$',t);a,op,c=int(m[1]),m[2],int(m[3])
      return (a in (2,3,4,5,10) and c<=10) or (c in (2,3,4,5,10) and a<=10) if op=='×' else a+c<=50 if op=='+' else a-c>=0
    check('Fundamental 1: contas fáceis',all(facil(t) for t in ts),[t for t in ts if not facil(t)][:4])
    await P.screenshot(path=OUT+'z-retrato.png')
    pb=await P.evaluate("(()=>{const c=__z.mira(),p=document.getElementById('painel').getBoundingClientRect();return c.bottom<=p.top+1&&document.documentElement.scrollWidth<=innerWidth})()")
    check('celular em pé: cena em cima, respostas embaixo (2×2), sem rolagem',pb and await P.evaluate("document.body.classList.contains('retrato')"))
    await ctx.close();await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
