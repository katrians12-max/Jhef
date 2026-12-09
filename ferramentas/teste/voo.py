import asyncio,sys
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT='/home/claude/trabalho/'
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
NOMES=['Ana','Bia','Caio','Duda','Enzo','Fê','Gui']
ENQ="""(()=>{const t=window.__telao(),c=t.cam;c.updateMatrixWorld();return t.lista().map(a=>{const v=a.G.position.clone().setY(a.y+1).project(c);return Math.abs(v.x)<=1&&Math.abs(v.y)<=1&&v.z<1})})()"""
# simula um aluno que acerta a cada T segundos durante S segundos e devolve a altura final
SIM="""((T,S)=>{const t=window.__telao(),a=t.lista()[0];a.y=20;a.vy=0;a.tb=0;let c=0;for(let i=0;i<S*120;i++){c+=1/120;if(c>=T){c=0;t.bate(a.id)}t.passo(1/120)}return a.y-20})"""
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
    await T.goto(B+'/voo.html?local#telao&sala=v1&cod=4826&modo=tabuada');await T.wait_for_timeout(700)
    check('telão abre com o código e o lobby vazio',await T.inner_text('#tCod2')=='4826' and await T.is_visible('#tNin'))
    cels=[]
    for i,n in enumerate(NOMES):
      m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});m.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      await m.goto(B+f'/voo.html?local&sala=v1&nome={n}#p-v{i}');cels.append(m)
    await T.wait_for_timeout(2800)
    r=await T.evaluate("(()=>{const t=window.__telao();const l=t.lista();return {n:l.length,cols:l.map(a=>a.col),bips:l.filter(a=>a.G&&a.G.visible).length,asas:l.every(a=>a.asas&&a.asas.length==2)}})()")
    check('7 alunos viram 7 Bips com asas, lado a lado',r['n']==7 and sorted(r['cols'])==list(range(7)) and r['bips']==7 and r['asas'],r)
    await T.click('#tTempo button[data-t="60"]');check('dá para escolher o tempo do voo',await T.evaluate("window.__telao().TEMPO")==60)
    await T.click('#tTempo button[data-t="120"]')
    await T.screenshot(path=OUT+'v-lobby.png')
    await T.click('#tGo');await T.wait_for_timeout(4300)
    check('contagem e o voo começa',await T.evaluate("window.__telao().fase")=='voo')
    c0=cels[0];await c0.wait_for_timeout(400)
    check('no celular aparece a conta com 4 respostas',await c0.is_visible('#cJogo') and await c0.locator('#cOps button').count()==4)
    idc=await c0.evaluate("window.__ctl().ID")
    r0=await c0.evaluate("window.__ctl().conta.r");await c0.click(f'#cOps button[data-v="{r0}"]');await T.wait_for_timeout(450)
    r=await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{idc}');return {{ac:a.acertos,y:a.y}}}})()")
    check('conta certa é uma batida de asa: o Bip sai do chão',r['ac']==1 and r['y']>0.3,r)
    d=await c0.inner_text('#cDica');check('celular mostra que o Bip está planando','Planando' in d,d)
    await c0.screenshot(path=OUT+'v-cel-jogo.png')
    await c0.wait_for_timeout(380)
    errado=await c0.evaluate("(()=>{const c=window.__ctl().conta;return c.ops.find(v=>v!=c.r)})()");await c0.click(f'#cOps button[data-v="{errado}"]');await T.wait_for_timeout(200)
    dis=await c0.evaluate("[...document.querySelectorAll('#cOps button')].every(b=>b.disabled)")
    r=await T.evaluate(f"(()=>{{const a=window.__telao().alunos.get('{idc}');return {{seq:a.seq,erros:a.erros}}}})()")
    check('conta errada zera a sequência e trava as respostas um instante',dis and r['seq']==0 and r['erros']==1,r)
    await c0.wait_for_timeout(3600);d=await c0.inner_text('#cDica');check('se demorar, o celular avisa que o Bip está caindo','Caindo' in d or 'cansando' in d or 'chão' in d,d)
    # física
    await T.evaluate("window.__telao().TEMPO=1e9")
    r=await T.evaluate(f"(()=>{{const t=window.__telao(),a=t.lista()[0];a.y=50;a.vy=0;t.bate(a.id);const v=[];for(let i=0;i<120*8;i++){{t.passo(1/120);if(i%60==59)v.push(+a.vy.toFixed(2))}}return v}})()")
    plana=max(abs(x) for x in r[1:3]);cai=-r[-1]
    check('depois da batida plana devagar e, se demorar, cai cada vez mais rápido',plana<1.3 and cai>4.5 and r[-1]<r[5]<r[3],r)
    r=await T.evaluate("(()=>{const f="+SIM+";return [1.5,2.5,4,6].map(T=>+f(T,30).toFixed(1))})()")
    check('quem acerta mais rápido sobe; quem demora desce',r[0]>25 and r[1]>8 and r[2]<-8 and r[3]<r[2],r)
    r=await T.evaluate("""(()=>{const t=window.__telao(),a=t.lista()[0];return [5,100,200].map(y0=>{a.y=y0;a.vy=0;a.tb=0;let c=0;for(let i=0;i<20*120;i++){c+=1/120;if(c>=1.5){c=0;t.bate(a.id)}t.passo(1/120)}return +(a.y-y0).toFixed(1)})})()""")
    check('a gravidade pesa com a altura: o mesmo ritmo sobe menos lá em cima',r[0]>r[1]>r[2] and r[2]<5,r)
    r=await T.evaluate("(()=>{const t=window.__telao(),a=t.lista()[0];a.y=30;a.vy=-6;a.tb=99;for(let i=0;i<120*12;i++)t.passo(1/120);return {y:a.y,vy:a.vy,chao:a.chao}})()")
    check('o Bip cai até o chão e fica em pé lá',r['y']==0 and r['vy']==0 and r['chao'],r)
    # voo com a turma: alturas diferentes e câmera
    await T.evaluate("(()=>{const t=window.__telao();t.TEMPO=120;t.tVoo=0})()");check('o voo continua depois dos testes de física',await T.evaluate("window.__telao().fase")=='voo')
    await T.evaluate("""(()=>{const t=window.__telao();t.lista().forEach((a,k)=>{a.y=4+k*2;a.vy=0;a.tb=0});window.__rr=setInterval(()=>t.lista().forEach((a,k)=>{if(Math.random()<.42)t.bate(a.id)}),500);t.camReset()})()""")
    await T.wait_for_timeout(3500);await T.screenshot(path=OUT+'v-voo.png')
    r=await T.evaluate(ENQ);bx=await T.inner_text('#tBaixo') if await T.is_visible('#tBaixo') else ''
    nm=await T.evaluate("window.__telao().lista().map(a=>a.nome)")
    check('cada Bip aparece na tela ou na faixa de quem está lá embaixo',all(v or (nm[i] in bx) for i,v in enumerate(r)),(r,bx))
    await T.evaluate("clearInterval(window.__rr)")
    rk=await T.inner_text('#tRank');check('o ranking mostra a altura de cada um',' m' in rk and '1º' in rk,rk[:80])
    await T.evaluate("(()=>{const t=window.__telao(),a=t.lista()[6];a.y=240;a.vy=0;a.tb=0;t.camReset()})()");await T.wait_for_timeout(2500)
    await T.screenshot(path=OUT+'v-alto.png')
    r=await T.evaluate("(()=>{const t=window.__telao(),c=t.cam,a=t.lista()[6];c.updateMatrixWorld();const v=a.G.position.clone().setY(a.y+1).project(c);return {x:v.x,y:v.y,camY:c.position.y}})()")
    check('quando alguém dispara lá para cima, a câmera segue quem está no alto',abs(r['x'])<=1 and abs(r['y'])<=1 and r['camY']>150,r)
    bx=await T.inner_text('#tBaixo') if await T.is_visible('#tBaixo') else ''
    check('quem ficou lá embaixo aparece na faixa de baixo da tela','lá embaixo' in bx and 'Ana' in bx,bx)
    m=await ctx.new_page();await m.goto(B+'/voo.html?local&sala=v1&nome=Hugo#p-v9');await m.wait_for_timeout(2600)
    r=await T.evaluate("(()=>{const a=[...window.__telao().alunos.values()].find(x=>x.nome=='Hugo');return a?{col:a.col,y:a.y,vis:a.G&&a.G.visible}:null})()")
    check('aluno que chega no meio ganha uma coluna nova e começa no chão',r and r['col']==7 and r['y']==0 and r['vis'],r)
    await T.evaluate("(()=>{const t=window.__telao();t.lista().forEach((a,k)=>{a.y=10+k*3;a.rec=a.y});t.TEMPO=t.tVoo+.5})()");await T.wait_for_timeout(1500)
    pod=await T.inner_text('#tPod') if await T.is_visible('#tPod') else ''
    check('quando o tempo acaba: pódio de quem está mais alto, medalhas e destaques',await T.evaluate("window.__telao().fase")=='fim' and '🥇' in pod and 'voou mais alto' in pod and 'Mais alto em algum momento' in pod,pod[:200])
    await T.screenshot(path=OUT+'v-podio.png')
    txt=await c0.inner_text('#cMsg');check('celular mostra a colocação e a altura','lugar' in txt and ' m' in txt,txt[:140])
    await T.click('#tDeNovo');await T.wait_for_timeout(600);check('novo voo volta ao lobby e todos no chão',await T.is_visible('#tLob') and await T.evaluate("window.__telao().lista().every(a=>a.y==0)"))
    await T.click('#tGo');await T.wait_for_timeout(4300);await T.click('#tFim');await T.wait_for_timeout(400)
    check('botão Encerrar voo termina na hora',await T.evaluate("window.__telao().fase")=='fim')
    # turma grande: 20 Bips em duas fileiras
    cel2=[]
    for i in range(13):
      m=await ctx.new_page();await m.goto(B+f'/voo.html?local&sala=v1&nome=Aluno{i}#p-x{i}');cel2.append(m)
    await T.click('#tDeNovo');await T.wait_for_timeout(3000)
    r=await T.evaluate("(()=>{const l=window.__telao().lista();const zs=new Set(l.map(a=>a.G.position.z));return {n:l.length,zs:[...zs]}})()")
    check('turma grande (mais de 12) fica em duas fileiras',r['n']>=20 and len(r['zs'])==2,r)
    await T.click('#tGo');await T.wait_for_timeout(4300)
    await T.evaluate("(()=>{const t=window.__telao();t.lista().forEach((a,k)=>{a.y=3+(k%5)*1.5;a.tb=0});t.camReset()})()");await T.wait_for_timeout(2500)
    await T.screenshot(path=OUT+'v-turma.png')
    r=await T.evaluate(ENQ);check('com 20 Bips a câmera mostra todo mundo',all(r),r)
    check('sem erros',not errs,errs[:3])
    await b.close()
  print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
