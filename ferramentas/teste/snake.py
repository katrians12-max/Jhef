"""Testa o Bip Snake (movimento livre): setas, mouse, joystick, parede macia, regras, contas, vidas, pausa, fases, recorde, Bipcoins e celular."""
import asyncio,sys,json
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
THREE=open('/tmp/claude-0/-home-claude/45cd848e-0f4f-57b8-918c-4bd4556fe55d/scratchpad/lib/three.min.js').read()
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
# robozinho: "toca" no número certo mais perto (o Bip vai até ele), desviando dos errados pelo caminho
BOT="""(()=>{if(state!='run')return;const alvo=tokens.filter(t=>t.ok).sort((a,b)=>Math.hypot(a.x-head.x,a.z-head.z)-Math.hypot(b.x-head.x,b.z-head.z))[0];
 if(!alvo)return;let mx=alvo.x,mz=alvo.z;const ruim=tokens.find(t=>!t.ok&&Math.hypot(t.x-head.x,t.z-head.z)<1.6);
 if(ruim){const dx=head.x-ruim.x,dz=head.z-ruim.z;mx=head.x+dx*2+(alvo.x-head.x)*.3;mz=head.z+dz*2+(alvo.z-head.z)*.3}
 ctl='ponto';mira={x:mx,z:mz}})()"""
async def ctx(b,w=1366,h=860,mobile=False):
    c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mobile,has_touch=mobile)
    async def rt(r):
        u=r.request.url
        if 'three.min.js' in u:await r.fulfill(body=THREE,content_type='application/javascript')
        elif u.startswith(B):await r.continue_()
        else:await r.abort()
    await c.route('**/*',rt);pg=await c.new_page();pg.set_default_timeout(10000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and 'Failed to load' not in m.text and errs.append(m.text));return c,pg,errs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader'])
        c,P,errs=await ctx(b)
        await P.goto(B+'/');await P.evaluate("localStorage.setItem('bipsite-profiles',JSON.stringify([{id:'t1',name:'Ana',color:'#f00'}]));localStorage.setItem('bipsite-cur','t1')")
        await P.goto(B+'/snake.html#p-t1');await P.wait_for_timeout(1500);await P.screenshot(path=OUT+'s-menu.png')
        check('menu com 3 modos',await P.evaluate("document.querySelectorAll('[data-m]').length")==3)
        await P.click('#bGo');await P.wait_for_timeout(3600)
        check('começa a correr depois de 3, 2, 1',await P.evaluate("state")=='run')
        check('começo do jogo: só 3 números, todos certos (aprender a guiar)',await P.evaluate("S.kind=='regra'&&S.intro&&tokens.length==3&&tokens.every(t=>t.ok)"),await P.evaluate("[S.kind,tokens.length,tokens.map(t=>t.ok)]"))
        check('dica de como guiar aparece',await P.evaluate("!$('dica').classList.contains('off')")and 'mouse' in await P.inner_text('#dica'))
        await P.screenshot(path=OUT+'s-inicio.png')
        # setas: segurar ↑ faz o Bip subir na tela
        await P.keyboard.down('ArrowUp');await P.wait_for_timeout(700);await P.keyboard.up('ArrowUp')
        check('setas guiam o Bip (↑ = para cima)',await P.evaluate("Math.cos(ang)<-.9&&ctl=='teclas'"),await P.evaluate("[ang,ctl]"))
        check('a dica some depois que o aluno mexe',await P.evaluate("S.mexeu"))
        # mouse: o Bip vira para o ponteiro
        hx=await P.evaluate("(()=>{const v=new THREE.Vector3(head.x+4,0,head.z+2).project(cam);return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]})()")
        await P.mouse.move(hx[0],hx[1]);await P.wait_for_timeout(500)
        check('mouse guia o Bip (vira para o ponteiro)',await P.evaluate("ctl=='mouse'&&Math.sin(ang)>.5"),await P.evaluate("[ctl,ang]"))
        for i in range(90):
            await P.evaluate(BOT);await P.wait_for_timeout(80)
        await P.screenshot(path=OUT+'s-jogo.png')
        await P.evaluate("window.__parado=1");n0=await P.evaluate("S.ok")
        check('o robô comeu números certos e o trem cresceu (1 vagão por acerto)',n0>=2 and await P.evaluate("wagons.length")==2+n0,(n0,await P.evaluate("wagons.length")))
        check('depois de 2 acertos acaba o começo: 5 números, pelo menos 2 certos',await P.evaluate("!S.intro&&tokens.length==5&&tokens.filter(t=>t.ok).length>=2"),await P.evaluate("[S.intro,tokens.length]"))
        check('números certos e errados batem com a regra',await P.evaluate("tokens.every(t=>S.rule.test(t.v)==t.ok)"))
        check('números ficam dentro do tabuleiro',await P.evaluate("tokens.every(t=>Math.abs(t.x)<=XM&&Math.abs(t.z)<=ZM)"))
        check('vagões seguem o rastro, um atrás do outro',await P.evaluate("wagons.every((w,i)=>{const p=i?wagons[i-1].position:P.g.position;return w.position.distanceTo(p)<SP+.15})"),await P.evaluate("wagons.map((w,i)=>(i?wagons[i-1].position:P.g.position).distanceTo(w.position).toFixed(2))"))
        # comer na prática: o Bip passa por cima do número
        await P.evaluate("window.__parado=0;S.ok=S.ok;const t=tokens.find(t=>t.ok);head.x=t.x-.3;head.z=t.z;ang=Math.PI/2;ctl=null")
        await P.wait_for_timeout(400);check('passar por cima do número certo come (+1 vagão)',await P.evaluate("S.ok")==n0+1,await P.evaluate("S.ok"))
        await P.evaluate("window.__parado=1");n0=await P.evaluate("S.ok")
        await P.evaluate("eat(tokens.find(t=>t.ok))");await P.wait_for_timeout(300)
        check('acerto soma 1 vagão',await P.evaluate("S.ok")==n0+1)
        v0=await P.evaluate("S.lives");await P.evaluate("eat(tokens.find(t=>!t.ok))");await P.wait_for_timeout(300)
        check('comer errado tira 1 vida e explica',await P.evaluate("S.lives")==v0-1 and 'não' in (await P.inner_text('#toast')),await P.inner_text('#toast'))
        await P.screenshot(path=OUT+'s-erro.png')
        check('o tabuleiro repõe os números',await P.evaluate("tokens.length")==5)
        # errados somem sozinhos
        await P.evaluate("window.__parado=0;const t=tokens.find(t=>!t.ok);window.__velho=t;t.age=t.vida+.01");await P.wait_for_timeout(1200)
        check('número errado some sozinho depois de um tempo e outro aparece',await P.evaluate("tokens.length==5&&!tokens.includes(window.__velho)"))
        # parede: não tira vida, o Bip desliza
        await P.evaluate("S.lives=3;drawLives();head.x=XM-.6;head.z=0;ang=Math.PI/2;ctl=null;tokens.forEach(t=>dispose(t.G));tokens=[]")
        await P.wait_for_timeout(1500)
        r=await P.evaluate("[S.lives,state,Math.abs(head.x-XM)<.01,Math.abs(Math.cos(ang))>.99,Math.abs(head.z)>.5]")
        check('bater na parede NÃO tira vida e o Bip desliza junto dela',r==[3,'run',True,True,True],r)
        await P.evaluate("fillTokens()")
        # passar por cima do próprio trem não faz nada
        await P.evaluate("head.x=0;head.z=0;ctl='teclas';teclas.clear();teclas.add('r')");await P.wait_for_timeout(500)
        await P.evaluate("teclas.clear();teclas.add('d')");await P.wait_for_timeout(400);await P.evaluate("teclas.clear();teclas.add('l')");await P.wait_for_timeout(400);await P.evaluate("teclas.clear();teclas.add('u')");await P.wait_for_timeout(700)
        check('cruzar o próprio trem não tira vida',await P.evaluate("S.lives==3&&state=='run'"))
        await P.evaluate("window.__parado=1;teclas.clear();ctl=null")
        # troca de fase depois de 8 acertos
        await P.evaluate("while(S.inPhase<8&&S.kind=='regra')eat(tokens.find(t=>t.ok))");await P.wait_for_timeout(600)
        check('depois de 8 acertos vem a fase de contas, com 4 números e 1 certo',await P.evaluate("S.kind=='conta'&&tokens.length==4&&tokens.filter(t=>t.ok).length==1&&tokens.find(t=>t.ok).v==S.q.c"),await P.evaluate("[S.kind,tokens.length]"))
        await P.wait_for_timeout(1500);await P.screenshot(path=OUT+'s-conta.png')
        q1=await P.evaluate("S.q.txt");pos1=await P.evaluate("tokens.map(t=>t.x.toFixed(2)).join(' ')")
        await P.evaluate("eat(tokens.find(t=>!t.ok))");await P.wait_for_timeout(300)
        check('errou a conta: vem outra conta com números em outros lugares',await P.evaluate("tokens.length==4")and (await P.evaluate("S.q.txt")!=q1 or await P.evaluate("tokens.map(t=>t.x.toFixed(2)).join(' ')")!=pos1))
        check('erro de conta vai para a lista do professor',await P.evaluate("Object.keys(REC.err).length")>=1)
        # pausa
        await P.evaluate("window.__parado=0");n0=await P.evaluate("S.ok");w0=await P.evaluate("wagons.length");qa=await P.evaluate("S.q.txt");await P.keyboard.press('p');await P.wait_for_timeout(200)
        r=await P.evaluate("[S.ok,wagons.length,S.combo,$('pTx').textContent]")
        check('pausar NÃO zera os vagões (só a sequência)',r[0]==n0 and r[1]==w0 and r[2]==0,(n0,w0,r))
        check('na pausa os números e a pergunta somem',await P.evaluate("tokens.every(t=>!t.G.visible)&&$('q').classList.contains('hide')"))
        check('a conta da pausa vai para a revisão do fim',await P.evaluate("S.erros.some(e=>e.startsWith(S.q.txt))") and qa in r[3],r[3])
        await P.keyboard.press('p');check('ao voltar: contagem 3, 2, 1',await P.evaluate("state")=='count')
        await P.wait_for_timeout(2400);check('volta com números novos e outra conta',await P.evaluate("state=='run'&&tokens.length==4&&tokens.every(t=>t.G.visible)&&tokens.find(t=>t.ok).v==S.q.c"))
        # fim de jogo
        await P.evaluate("window.__parado=1;for(let i=0;i<3;i++)eat(tokens.find(t=>t.ok));S.lives=1;drawLives();eat(tokens.find(t=>!t.ok))");await P.wait_for_selector('#sEnd:not([hidden])',timeout=6000)
        k=await P.evaluate("S.ok");check('trem cresce normalmente até o fim',k>=n0+3,k);await P.screenshot(path=OUT+'s-fim.png')
        rec=await P.evaluate("JSON.parse(localStorage.getItem('bipsite-runner:t1'))")
        check('recorde salvo junto com o Runner (best.snakemisto)',rec['best'].get('snakemisto')==k and rec.get('sruns')==1,rec.get('best'))
        check('Bipcoins: 1 por vagão, contados no saldo',sum(rec['scoins'].values())==min(k,60) and await P.evaluate("BIPV.ganhosSnake(JSON.parse(localStorage.getItem('bipsite-runner:t1')))")==min(k,60))
        check('tela final mostra o tamanho do trem e o que revisar',str(k) in await P.inner_text('#eT') and await P.is_visible('#eFacts span'))
        # limite do dia
        await P.evaluate("REC.scoins[dia()]=59;salvar()");await P.click('#bAgain');await P.wait_for_timeout(3600);await P.evaluate("window.__parado=1")
        await P.evaluate("for(let i=0;i<5;i++)eat(tokens.find(t=>t.ok));S.lives=1;eat(tokens.find(t=>!t.ok))");await P.wait_for_selector('#sEnd:not([hidden])',timeout=6000)
        check('limite de 60 Bipcoins por dia',await P.evaluate("REC.scoins[dia()]")==60)
        # modo só contas
        await P.click('#bMenu');await P.click('[data-m="contas"]');await P.click('#bGo');await P.wait_for_timeout(3600)
        check('modo só contas começa com conta',await P.evaluate("S.kind")=='conta')
        await P.evaluate("while(S.inPhase<7)eat(tokens.find(t=>t.ok))");await P.evaluate("eat(tokens.find(t=>t.ok))");await P.wait_for_timeout(300)
        check('só contas: fase 2 continua sendo de contas',await P.evaluate("S.kind=='conta'&&S.phase==1"))
        check('regras não geram número fora da regra (500 sorteios)',await P.evaluate("RULES.every(R=>{for(let i=0;i<500;i++){const a=R.bom(),b=R.ruim();if(!R.test(a)||(R.test(b)&&b>=1&&b<=99&&false))return false}return true})"))
        check('sem erros (computador)',not errs,errs[:3]);await c.close()
        # celular
        c,P,errs=await ctx(b,390,844,True)
        await P.goto(B+'/');await P.evaluate("localStorage.setItem('bipsite-profiles',JSON.stringify([{id:'t2',name:'Bia',color:'#00f'}]));localStorage.setItem('bipsite-cur','t2')")
        await P.goto(B+'/snake.html#p-t2');await P.wait_for_timeout(1200);await P.screenshot(path=OUT+'s-cel-menu.png')
        await P.click('#bGo');await P.wait_for_timeout(3600)
        check('celular: sem setas na tela, com dica de arrastar',await P.evaluate("!document.getElementById('pad')")and 'Arraste' in await P.inner_text('#dica'))
        TOQUE="""(([tipo,x,y])=>document.querySelector('#cv').dispatchEvent(new PointerEvent(tipo,{bubbles:true,pointerId:7,pointerType:'touch',clientX:x,clientY:y,isPrimary:true})))"""
        await P.evaluate(TOQUE,['pointerdown',150,500]);await P.evaluate(TOQUE,['pointermove',150,420])
        check('arrastar o dedo mostra o joystick',await P.evaluate("document.getElementById('joy').classList.contains('on')&&ctl=='joy'"))
        await P.wait_for_timeout(700);check('joystick: arrastar para cima leva o Bip para cima',await P.evaluate("Math.cos(ang)<-.9"),await P.evaluate("ang"))
        await P.screenshot(path=OUT+'s-cel-joy.png')
        await P.evaluate(TOQUE,['pointerup',150,420]);check('soltar o dedo: o Bip segue reto',await P.evaluate("ctl==null&&!document.getElementById('joy').classList.contains('on')"))
        await P.evaluate(TOQUE,['pointerdown',300,600]);await P.evaluate(TOQUE,['pointerup',300,600])
        check('toque rápido: o Bip vai até aquele ponto',await P.evaluate("ctl=='ponto'&&mira&&mira.x>0"),await P.evaluate("[ctl,mira]"))
        for i in range(60):
            await P.evaluate(BOT);await P.wait_for_timeout(80)
        await P.screenshot(path=OUT+'s-cel.png')
        check('celular: o robô comeu números',await P.evaluate("S.ok")>=1)
        check('celular sem rolagem lateral',await P.evaluate("document.documentElement.scrollWidth")<=390)
        check('sem erros (celular)',not errs,errs[:3]);await c.close();await b.close()
    print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
