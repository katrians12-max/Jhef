"""Fundamental 1: contas mais fáceis. Confere o telão (&f1), o celular, a Olimpíada e os jogos de contas (Runner, Snake, Space)."""
import asyncio,re
from playwright.async_api import async_playwright
B='http://localhost:8767'
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
TV=['corrida','correnteza','arena','cabo','fortaleza','voo','penalti','bomba']
TABS={2,3,4,5,10}
def facil(t):
  m=re.match(r'^(\d+) ([×+−]) (\d+)',t)
  if not m:return False
  a,op,b=int(m[1]),m[2],int(m[3])
  if op=='×':return (a in TABS and 1<=b<=10) or (b in TABS and 1<=a<=10)
  if op=='+':return a+b<=50
  return a-b>=0 and a<=50 and b<=9
GRAVA="""(()=>{const o=BroadcastChannel.prototype.postMessage;BroadcastChannel.prototype.postMessage=function(m){if(m&&m.ev=='estado')window.__ult=m.p;return o.call(this,m)}})()"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader']);ctx=await b.new_context(viewport={'width':1280,'height':720})
    THREE=open('/home/claude/trabalho/lib/three.min.js').read()
    async def rt(r):
      if 'three.min.js' in r.request.url: await r.fulfill(body=THREE,content_type='application/javascript')
      elif r.request.url.startswith(B): await r.continue_()
      else: await r.abort()
    await ctx.route('**/*',rt);await ctx.add_init_script(GRAVA)
    errs=[]
    # 1) cada jogo do telão: com &f1 o telão avisa os celulares e mostra o selo; sem &f1, não
    for j in TV:
      for f1 in (True,False):
        T=await ctx.new_page();T.on('pageerror',lambda e,j=j:errs.append(j+': '+str(e)))
        await T.goto(B+f'/{j}.html?local#telao&sala=f{j}&cod=1234&modo=misto'+('&f1' if f1 else ''));await T.wait_for_timeout(1300)
        e=await T.evaluate('window.__ult||null');selo=await T.evaluate("!!document.getElementById('f1selo')")
        if f1:check(f'{j}: telão manda f1 e mostra o selo',bool(e and e.get('f1')==1 and selo),(e or {}).get('f1'))
        else:check(f'{j}: sem Fundamental 1 não manda f1',bool(e and not e.get('f1') and not selo))
        await T.close()
      C=await ctx.new_page();C.on('pageerror',lambda e,j=j:errs.append(j+' cel: '+str(e)))
      await C.goto(B+f'/{j}.html?local&sala=x{j}&nome=Ana#p-a1');await C.wait_for_timeout(500)
      qs=await C.evaluate("(()=>{const r=[];for(const m of ['tabuada','somasub','misto'])for(let n=0;n<4;n++)for(let k=0;k<40;k++){const q=novaConta(m,n,true);r.push([q.t,q.r,q.ops])}return r})()")
      ruins=[q for q in qs if not facil(q[0]) or len(set(q[2]))!=4 or q[1] not in q[2]]
      check(f'{j}: contas do celular no Fundamental 1 são fáceis ({len(qs)})',not ruins,ruins[:3])
      dif=await C.evaluate("(()=>{let n=0;for(let k=0;k<300;k++){const q=novaConta('tabuada',3,false);if(/^[6-9] × [6-9]/.test(q.t))n++}return n})()")
      check(f'{j}: sem Fundamental 1 as contas continuam iguais',dif>0)
      await C.close()
    # 2) corrida de verdade: telão com f1, celular joga e só recebe contas fáceis
    T=await ctx.new_page();T.on('pageerror',lambda e:errs.append('corrida: '+str(e)))
    await T.goto(B+'/corrida.html?local#telao&sala=cf&cod=7310&modo=misto&f1');await T.wait_for_timeout(900)
    C=await ctx.new_page();await C.goto(B+'/corrida.html?local&sala=cf&nome=Ana#p-a2');await C.wait_for_timeout(1500)
    await T.click('#tGo');await T.wait_for_timeout(4500)
    vistas=[]
    for k in range(20):
      t=(await C.inner_text('#cQ')).strip();vistas.append(t)
      m=re.match(r'^(\d+) ([×+−]) (\d+)',t)
      if not m:await C.wait_for_timeout(300);continue
      a,op,bb=int(m[1]),m[2],int(m[3]);r=a*bb if op=='×' else a+bb if op=='+' else a-bb
      await C.click(f'#cOps button[data-v="{r}"]');await C.wait_for_timeout(450)
    conta=[v for v in vistas if re.match(r'^\d+ [×+−] \d+$',v)]
    check(f'corrida: o aluno joga e todas as contas são fáceis ({len(conta)})',len(conta)>=10 and all(facil(v) for v in conta),vistas[:8])
    ac=await T.evaluate("window.__telao().lista()[0].acertos")
    check('corrida: os acertos contam no telão',ac>=10,ac)
    await T.screenshot(path='/home/claude/trabalho/f1-corrida.png');await T.close();await C.close()
    # 3) Olimpíada: a próxima prova continua com &f1
    T=await ctx.new_page();T.on('pageerror',lambda e:errs.append('olimp: '+str(e)))
    await T.goto(B+'/olimpiada.html?local#telao&sala=of&cod=4321&modo=tabuada&f1');await T.wait_for_timeout(900)
    check('olimpíada: selo no telão',await T.evaluate("!!document.getElementById('f1selo')"))
    src=await T.evaluate("document.documentElement.outerHTML.includes('&f1')")
    check('olimpíada: o endereço da próxima prova leva o &f1',src);await T.close()
    # 4) jogos de contas: o perfil da turma com Fundamental 1
    G=await ctx.new_page();G.on('pageerror',lambda e:errs.append('jogos: '+str(e)))
    perfis='[{"id":"pf1","name":"Ana","cloud":{"token":"t","turma":{"nome":"3º A","codigo":"ABCDEF","aberta":true,"fund1":true}}}]'
    await G.goto(B+'/runner.html#p-pf1');await G.evaluate(f"localStorage.setItem('bipsite-profiles',{perfis!r})");await G.reload();await G.wait_for_timeout(900)
    for tr in ('tabuada','somasub'):
      qs=await G.evaluate(f"(()=>{{trilha='{tr}';const r=[];for(let lv=0;lv<7;lv++)for(let k=0;k<30;k++)r.push(pergunta(lv).txt);return r}})()")
      lim=(lambda t:facil(t)) if tr=='tabuada' else (lambda t:bool(re.match(r'^(\d+) [+−] (\d+)$',t)) and max(map(int,re.findall(r'\d+',t)))<100)
      ruins=[q for q in qs if not lim(q) or '÷' in q]
      check(f'runner ({tr}): só contas fáceis com o Fundamental 1',not ruins,ruins[:4])
    await G.goto(B+'/snake.html#p-pf1');await G.wait_for_timeout(900)
    qs=await G.evaluate("(()=>{const r=[];for(let lv=0;lv<7;lv++)for(let k=0;k<30;k++)r.push(pergunta(lv).txt);return r})()")
    check('snake: contas fáceis',all(facil(q) for q in qs),[q for q in qs if not facil(q)][:4])
    rs=await G.evaluate("RULES_F1.map(r=>r.t)")
    check('snake: regras do Fundamental 1 sem primos nem divisores',not any('primo' in r or 'divisor' in r for r in rs),rs)
    await G.goto(B+'/space.html#p-pf1');await G.wait_for_timeout(900)
    qs=await G.evaluate("(()=>{const r=[];for(let k=0;k<200;k++){const a=contaTab(),b=contaAS();r.push([a.t,a.c,a.o],[b.t,b.c,b.o])}return r})()")
    ruins=[q for q in qs if not facil(q[0]) or q[1] not in q[2] or len(set(q[2]))!=3]
    check('space: contas fáceis com 3 alternativas',not ruins,ruins[:3])
    # sem Fundamental 1 na turma, o Space volta ao normal
    await G.evaluate("localStorage.setItem('bipsite-profiles',JSON.stringify([{id:'pf1',name:'Ana',cloud:{turma:{fund1:false}}}]))");await G.reload();await G.wait_for_timeout(700)
    n=await G.evaluate("(()=>{let n=0;for(let k=0;k<300;k++)if(/^[6-9] × [6-9]/.test(contaTab().t))n++;return n})()")
    check('space: sem Fundamental 1 continua normal',n>0)
    # 5) painel do professor carrega sem erro
    P=await ctx.new_page();P.on('pageerror',lambda e:errs.append('professor: '+str(e)))
    await P.goto(B+'/professor.html');await P.wait_for_timeout(800)
    check('professor: página abre e tem o botão Fundamental 1',await P.evaluate("typeof drawFund1=='function'&&!!document.getElementById('fund1')"))
    check('sem erros de página',not errs,errs[:5])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} problemas')
asyncio.run(main())
