"""Bipuzzle (o novo, da linha do tempo, abre pelo menu; o Clássico fica em puzzle-classico.html): o card no menu, as 30 fases do Clássico resolvidas pela solução esperada, estrelas, Bipcoins, energia do Modo foco,
fases travadas em ordem e o progresso subindo para a nuvem (dentro da chave do Runner)."""
import asyncio,sys,subprocess,json
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
TODAS='--rapido' not in sys.argv
THREE=open('/tmp/claude-0/-home-claude/45cd848e-0f4f-57b8-918c-4bd4556fe55d/scratchpad/lib/three.min.js').read()
def db(q):return subprocess.run(['psql','-h','/tmp','-p','5433','-U','postgres','-d','bip','-At','-c',q],capture_output=True,text=True).stdout.strip()
ok=[];bad=[]
def check(name,cond,info=''):
    (ok if cond else bad).append(name);print(('  ✓ ' if cond else '  ✗ ')+name+(' — '+str(info) if info and not cond else ''))
async def ctx(b,w=1280,h=860,mobile=False):
    c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mobile,has_touch=mobile)
    async def rt(r):
        u=r.request.url
        if 'three.min.js' in u:await r.fulfill(body=THREE,content_type='application/javascript')
        elif u.startswith(B):await r.continue_()
        else:await r.abort()
    await c.route('**/*',rt);pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));return c,pg,errs
# resolve a fase aberta com a solução guardada nos dados (move itens, gira, digita no cofre/terminal e anda até a saída)
SOL=r"""async ()=>{
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));const F=BPZ.F,s=F.solucao||{};const item=k=>BPZ.ITENS.find(it=>it.k===k);
 for(const [k,c,r] of s.mover||[]){const it=item(k);it.c=c;it.r=r;}
 for(const k in s.yaw||{})item(k).yaw=s.yaw[k]*Math.PI/180;
 await sleep(2500);
 const acha=ch=>{let p=null;F.mapa.forEach((l,r)=>{const c=l.indexOf(ch);if(c>=0&&!p)p=[c,r];});return p;};
 const digita=async(vals)=>{await sleep(300);const T=BPZ.TERM;if(!T||document.getElementById('term').hidden)return false;T.eixos.forEach((e,j)=>{e.v=vals[j]});document.getElementById('tOk').click();await sleep(1500);return true;};
 if(s.cofre){const z=acha('Z');BPZ.irPara(z[0],z[1]);await sleep(5000);BPZ.acao();if(!await digita(s.cofre))return 'cofre não abriu o terminal';}
 if(s.portal){const p=acha('P'),o=acha('o');BPZ.irPara(p[0],p[1]);await sleep(6000);BPZ.acao();if(!await digita(BPZ.PLANO.V.alvo))return 'terminal não abriu';
  await sleep(1500);BPZ.irPara(o[0],o[1]);await sleep(6500);return BPZ.estado;}
 BPZ.irPara(BPZ.porta.c,BPZ.porta.r);await sleep(7000);return BPZ.estado;}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader'])
        print('PROFESSOR')
        cP,P,eP=await ctx(b)
        await P.goto(B+'/professor.html');await P.wait_for_timeout(300)
        await P.click('#toUp');await P.fill('#upName','Prof. Jhef');await P.fill('#upEmail','jhef@escola.br');await P.fill('#upPass','segredo123');await P.click('#bUp')
        await P.wait_for_selector('#scrTurmas:not([hidden])',timeout=12000)
        await P.fill('#tNome','7º ano A');await P.click('#bTurma');await P.wait_for_selector('#scrTurma:not([hidden])')
        code=(await P.inner_text('#tCode')).strip();await P.click('#bAula');await P.wait_for_timeout(500);await P.click('#bFoco');await P.wait_for_timeout(500)
        print('ALUNO')
        c1,A,e1=await ctx(b)
        await A.goto(B+'/');await A.click('#bTurma');await A.click('#bTurmaNova')
        await A.fill('#nCod',code);await A.fill('#nApe','Bia');await A.fill('#nPin','1234');await A.fill('#nPin2','1234');await A.click('#bNovaOk')
        await A.wait_for_selector('#scrMenu:not([hidden])',timeout=12000);await A.wait_for_timeout(400)
        check('menu tem o card do Bipuzzle com 0 de 70 fases (40 novas + 30 do Clássico)',await A.is_visible('#zGo') and '0 de 70 fases' in await A.inner_text('#zTxt'),await A.inner_text('#zTxt'))
        check('o Bipuzzle fica livre mesmo sem energia (é de aprender)',not await A.is_disabled('#zGo'))
        coins0=int((await A.inner_text('#coinN')).replace('.',''))
        await A.screenshot(path=OUT+'pz-menu.png')
        await A.click('#zGo');await A.wait_for_timeout(1800);f=A.frames[1]
        check('o Bipuzzle abre dentro do site com o mapa dos 4 mundos',await f.locator('.mundo').count()==4 and await f.locator('.fase').count()==40)
        check('só a 1ª fase está aberta no começo',await f.locator('.fase:not([disabled])').count()==1,await f.locator('.fase:not([disabled])').count())
        await f.evaluate('window.ACEL=4');await f.click('.fase[data-f="0"]');await f.wait_for_timeout(1200)
        await f.click('#tPlay');await f.wait_for_selector('#card:not([hidden])',timeout=15000)
        check('fase 1 resolvida apertando ▶',await f.is_visible('#card'))
        g=await f.inner_text('#cGanho') if await f.is_visible('#cGanho') else ''
        est=(await f.locator('#cEst .on').count())
        check('o cartão mostra os Bipcoins e a energia ganhos',f'+{10+5*est} Bipcoins' in g and '⚡+2' in g,g)
        await A.screenshot(path=OUT+'pz-card.png')
        pz=await f.evaluate("JSON.parse(localStorage.getItem('bipsite-runner:'+location.hash.slice(3))).pz")
        check('progresso salvo na chave do Runner (pz)',pz and pz.get('t1_1',{}).get('s')==est,pz)
        await f.click('#cMapa');await f.wait_for_timeout(400)
        check('depois da fase 1, a fase 2 abre e a 3 continua travada',not await f.is_disabled('.fase[data-f="1"]') and await f.is_disabled('.fase[data-f="2"]'))
        await f.click('#voltar');await A.wait_for_timeout(1500)
        check('o botão voltar fecha o jogo e volta ao menu',await A.is_hidden('#play'))
        check('menu mostra 1 de 70 fases e as estrelas',('1 de 70 fases' in await A.inner_text('#zTxt')) and f'{est} ★' in await A.inner_text('#zStar'))
        coins1=int((await A.inner_text('#coinN')).replace('.',''))
        check(f'Bipcoins subiram {10+5*est}',coins1-coins0==10+5*est,(coins0,coins1))
        e=await A.evaluate("BIPV.energia(cur)")
        check('fase nova do Bipuzzle dá ⚡2 no Modo foco',e['energia']==2,e)
        await A.wait_for_timeout(2500)
        v=db("select dados->'pz'->'t1_1'->>'s' from progresso where jogo='runner'")
        check('o progresso do Bipuzzle sobe para a nuvem',v==str(est),v)
        m=await A.evaluate("JSON.stringify(mergePz({a:{s:1,m:5,d:10},b:{s:3,m:2,d:5}},{a:{s:2,m:7,d:8},c:{s:1,m:1,d:1}}))")
        check('juntar progresso de dois aparelhos: maior estrela, menor medida',json.loads(m)=={'a':{'s':2,'m':5,'d':8},'b':{'s':3,'m':2,'d':5},'c':{'s':1,'m':1,'d':1}},m)
        print('PROFESSOR VÊ')
        await P.reload();await P.wait_for_timeout(1500)
        try:
            await P.click(f'text=7º ano A');await P.wait_for_timeout(1500)
        except Exception:pass
        t=await P.inner_text('body')
        check('placar do professor tem o Bipuzzle',('Bipuzzle' in t),t[:200])
        await P.screenshot(path=OUT+'pz-prof.png',full_page=True)
        check('sem erros de página',not(eP+e1),eP+e1)
        if TODAS:
            print('AS 30 FASES DO CLÁSSICO')
            c2,Z,e2=await ctx(b)
            await Z.goto(B+'/puzzle-classico.html');await Z.wait_for_timeout(800);await Z.evaluate('window.ACEL=3')
            n=await Z.evaluate('BPZ_FASES.length');falhas=[]
            for i in range(n):
                await Z.evaluate(f'BPZ.vaiFase({i})');await Z.wait_for_timeout(900)
                fid=await Z.evaluate('BPZ.F.id');r=await Z.evaluate(SOL)
                if r!='card':falhas.append((fid,r))
                else:await Z.click('#cMapa')
            check(f'as {n} fases se resolvem com a solução esperada',not falhas,falhas)
            check('sem erros nas 30 fases',not e2,e2[:3])
        await b.close()
    print(f'\n{len(ok)} passaram, {len(bad)} falharam');sys.exit(1 if bad else 0)
asyncio.run(main())
