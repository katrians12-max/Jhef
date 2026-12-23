"""Maratona ao vivo: 6 jogos em sequência (Runner → Snake → Defesa → Bomber → Space → Zombies), 2 alunos.
Cada jogo acaba pelo tempo (aqui adiantamos o relógio da sala); os aparelhos trocam sozinhos de jogo,
mostram a contagem e a classificação geral; no fim, pódio pela soma dos pontos de colocação."""
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
sys.path.insert(0,'ferramentas/teste')
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
exec(open('ferramentas/teste/aovivo.py').read().split('async def main')[0].split("ok=[];bad=[]")[1].split("ARGS=")[0]) if False else None
THREE=open('/tmp/claude-0/-home-claude/45cd848e-0f4f-57b8-918c-4bd4556fe55d/scratchpad/lib/three.min.js').read()
def db(q):return subprocess.run(['psql','-h','/tmp','-p','5433','-U','postgres','-d','bip','-At','-c',q],capture_output=True,text=True).stdout.strip()
ok=[];bad=[]
def check(n,c,i=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+(' — '+str(i) if i and not c else ''))
ARGS=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader']
src=open('ferramentas/teste/aovivo.py').read()
exec(src[src.index('async def ctx'):src.index('async def main')])
# como deixar a Ana na frente em cada jogo (pontuação do jogo da vez)
MELHOR={'runner':"S.score=500",'snake':"S.ok=9",'defesa':"pts=900",'bomber':"pts=900",'space':"st.ap=8000",'zombies':"__z.pts=900"}
ANDANDO={'runner':"state=='run'",'snake':"state=='run'",'defesa':"state=='plan'||state=='wave'",'bomber':"state=='play'||state=='carta'",'space':"state=='voo'||state=='cd'",'zombies':"__z.state=='play'"}
def fr(pg,jogo):
    l=[f for f in pg.frames if f'/{jogo}.html' in f.url];return l[0] if l else None
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        cP,PR,eP=await ctx(b,1366,860)
        await PR.goto(B+'/professor.html')
        await PR.click('#toUp');await PR.fill('#upName','Prof. Maratona');await PR.fill('#upEmail','mara@escola.br');await PR.fill('#upPass','segredo123');await PR.click('#bUp')
        await PR.wait_for_selector('#scrTurmas:not([hidden])');await PR.fill('#tNome','8º D');await PR.click('#bTurma');await PR.wait_for_selector('#scrTurma:not([hidden])')
        tid=db("select id from turmas where nome='8º D'");db(f"update turmas set aberta=true where id='{tid}'")
        A=[aluno(tid,'Ana','#e0408f'),aluno(tid,'Davi','#2f9bff')]
        await PR.click('#bAoVivo');await PR.wait_for_selector('#aoTel:not([hidden])')
        await PR.click('[data-aoj="10"]');await PR.click('#aoCria');await PR.wait_for_selector('.codigo')
        cod=(await PR.inner_text('.codigo')).strip()
        check('Maratona: telão mostra a sequência dos 6 jogos','Runner' in await PR.inner_text('#aoTitle') and 'Zombies' in await PR.inner_text('#aoTitle'))
        C=[];E=[]
        for i,ap in enumerate(['Ana','Davi']):
            c,pg,er=await ctx(b,1000,700);C.append(pg);E.append(er);await entra(pg,A[i][0],A[i][1],ap,'#e0408f',cod)
        await fr(C[0],'runner').wait_for_selector('.aov:not([hidden])')
        check('aluno vê que é uma maratona','Maratona' in await fr(C[0],'runner').inner_text('.aov'))
        await PR.wait_for_function("document.querySelectorAll('#aoGente > div').length==2",timeout=8000);await PR.click('#aoGo')
        for n,jogo in enumerate(['runner','snake','defesa','bomber','space','zombies']):
            F=[None,None]
            for i in range(2):
                for _ in range(80):
                    F[i]=fr(C[i],jogo)
                    if F[i]:break
                    await asyncio.sleep(.5)
            check(f'jogo {n+1}: os aparelhos abriram o {jogo}',all(F),[pg.frames[-1].url for pg in C])
            if n>0:
                try:
                    await F[0].wait_for_selector('.aov:not([hidden]) >> text=Classificação geral',timeout=15000)
                    t=await F[0].inner_text('.aov');check(f'jogo {n+1}: contagem e classificação geral antes de começar','para começar' in t and 'Ana' in t,t[:160])
                    if n==1:await C[0].screenshot(path=OUT+'mara-intervalo.png');await PR.screenshot(path=OUT+'mara-intervalo-telao.png')
                except Exception as e:check(f'jogo {n+1}: contagem e classificação geral antes de começar',False,str(e)[:120])
            for f in F:await f.wait_for_function(ANDANDO[jogo],timeout=40000)
            check(f'jogo {n+1}: {jogo} começou nos 2 aparelhos',True)
            h=await F[0].inner_text('.aovh');check(f'jogo {n+1}: placar mostra MARATONA {n+1}/6',f'MARATONA {n+1}/6' in h,h)
            await asyncio.sleep(1);await C[0].screenshot(path=OUT+f'mara-{jogo}.png')
            if n==2:await PR.screenshot(path=OUT+'mara-telao.png')
            await F[0].evaluate(MELHOR[jogo]);await asyncio.sleep(3.2)
            db(f"update aovivo_salas set inicio=inicio-interval '200 seconds' where codigo='{cod}' and estado='jogando'")
            if n<5:await PR.wait_for_function(f"AO&&AO.etapa=={n+1}",timeout=30000)
        await PR.wait_for_selector('#aoPod .podium',timeout=40000)
        R=await PR.evaluate("AO.jogadores.map(r=>[r.apelido,r.total,r.posg,(r.hist||[]).map(h=>h.j+':'+h.pos).join(',')])")
        ana=[r for r in R if r[0]=='Ana'][0];davi=[r for r in R if r[0]=='Davi'][0]
        check('pontos da maratona: Ana 1º em tudo = 6×2 = 12; Davi 6×1 = 6',ana[1]==12 and davi[1]==6 and ana[2]==1,R)
        check('histórico com os 6 jogos',len(ana[3].split(','))==6,ana[3])
        pod=await PR.inner_text('#aoPod');check('telão: pódio da maratona com a soma','Ana' in pod and '12 pts' in pod,pod)
        await PR.screenshot(path=OUT+'mara-fim.png')
        f=fr(C[0],'zombies');await f.wait_for_selector('.aov:not([hidden]) >> text=FIM DA MARATONA',timeout=15000)
        t=await f.inner_text('.aov');check('aluno vê "Você venceu a maratona!"','venceu a maratona' in t,t[:200])
        await C[0].screenshot(path=OUT+'mara-fim-aluno.png')
        f2=fr(C[1],'zombies');t2=await f2.inner_text('.aov') if f2 else '';check('o outro aluno vê a colocação dele','2º' in t2,t2[:200])
        check('sem erros de script',not eP and not E[0] and not E[1],(eP+E[0]+E[1])[:4])
        await b.close()
    print(f'\n{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
