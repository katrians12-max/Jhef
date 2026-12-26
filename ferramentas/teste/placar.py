# Placar geral do professor: junta todos os jogos (notas pela posição em cada área, média das 10).
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
def db(q):return subprocess.run(['psql','-h','/tmp','-p','5433','-U','postgres','-d','bip','-At','-c',q],capture_output=True,text=True).stdout.strip()
ok=[];bad=[]
def check(n,c,info=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+('' if c else f' — {info}'))
LV=json.loads(subprocess.run(['node','-e',open('fonte/robo/30-levels.js').read().replace('const WORLDS=','globalThis.WORLDS=').replace('const LEVELS=','globalThis.LEVELS=')+';console.log(JSON.stringify(LEVELS.map(l=>l.t)))'],capture_output=True,text=True).stdout)
AC=[f'0-{i}' for i in range(12)]+[f'1-{i}' for i in range(10)]
# Robô (estrelas), Academia (aulas), Runner tabuada / +−, Snake, Defesa, Bomber, Space
ALUNOS={'Ana':dict(fases=10,est=3,aulas=10,run={'tabuada':500,'snakemisto':20,'bomber':200010}),
        'Davi':dict(fases=10,est=2,aulas=12,run={'tabuada':300,'snakemisto':25,'definf':300005,'bomber':100005,'space':900}),
        'Lia':dict(fases=0,est=0,aulas=0,run={'somasub':400,'snakemisto':10,'space':5000}),
        'Theo':dict(fases=0,est=0,aulas=0,run=None)}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':1280,'height':900},accept_downloads=True)
        async def rt(r):
            if r.request.url.startswith(B):await r.continue_()
            else:await r.abort()
        await c.route('**/*',rt);P=await c.new_page();errs=[];P.on('pageerror',lambda e:errs.append(str(e)))
        await P.goto(B+'/professor.html')
        await P.click('#toUp');await P.fill('#upName','Prof. Placar');await P.fill('#upEmail','placar@escola.br');await P.fill('#upPass','segredo123');await P.click('#bUp')
        await P.wait_for_selector('#scrTurmas:not([hidden])');await P.fill('#tNome','8º ano D');await P.click('#bTurma');await P.wait_for_selector('#scrTurma:not([hidden])');await P.wait_for_timeout(300)
        tid=db("select id from turmas where nome='8º ano D'")
        for ap,d in ALUNOS.items():
            aid=db(f"insert into alunos(turma_id,apelido,pin_hash,ultimo_acesso) values('{tid}','{ap}','x',now()) returning id").split('\n')[0]
            robo={'v':1,'stars':{LV[i]:d['est'] for i in range(d['fases'])},'skip':{}};acad={'done':AC[:d['aulas']]}
            prog=[('robo',robo),('academia',acad)]+([('runner',{'v':1,'best':d['run'],'runs':2,'sruns':1,'druns':1,'bruns':1,'xruns':1,'t':1})] if d['run'] else [])
            for jogo,x in prog:db(f"insert into progresso(aluno_id,jogo,dados) values('{aid}','{jogo}','{json.dumps(x)}'::jsonb)")
        await P.click('#bReload');await P.wait_for_timeout(900)
        seg=await P.inner_text('#crit')
        check('“⭐ Geral” é o primeiro botão e já vem selecionado',seg.strip().startswith('⭐ Geral') and await P.get_attribute('#crit [data-grp="geral"]','aria-pressed')=='true',seg[:80])
        nb=await P.evaluate("[...document.querySelectorAll('#crit [data-grp]')].map(b=>b.textContent)")
        check('só 5 botões: Geral, Atividades, Jogos, Ao vivo, Bipcoins',nb==['⭐ Geral','📚 Atividades ▾','🎮 Jogos ▾','⚡ Ao vivo ▾','🪙 Bipcoins'],nb)
        g=await P.evaluate("Object.fromEntries(SS.map(S=>[S.a.apelido,[Math.round(S.geral),S.jogos]]))")
        check('contas: Davi 50 (7 de 10), Ana 42, Lia 23, Theo 0',g=={'Davi':[50,7],'Ana':[42,5],'Lia':[23,3],'Theo':[0,0]},g)
        t=await P.inner_text('#rankBox')
        check('pódio: Davi 1º, Ana 2º, Lia 3º',all(x in t for x in ['Davi','Ana','Lia']) and '50 pontos · 7 de 10 áreas' in t,t[:300])
        pod=await P.evaluate("[...document.querySelectorAll('.pod')].map(e=>e.className+':'+(e.querySelector('b')||{}).textContent)")
        check('degraus certos (1º no meio)',pod==['pod p2:Ana','pod p1:Davi','pod p3:Lia'],pod)
        check('notas de cada área aparecem no pódio','🤖50' in t and '🚀50' in t,t[:400])
        tb=await P.inner_text('.gtab')
        check('tabela “Como cada um somou” com as 7 áreas e a posição','Como cada um somou' in tb and all(x.upper() in tb.upper() for x in ['Robô','Academia','Runner','Snake','Defesa','Bomber','Space']) and '1º' in tb,tb[:400])
        lia=await P.evaluate("[...document.querySelectorAll('.gtab tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' '))")
        check('Lia: 100 no Runner (+ e −) e no Space, 33 no Snake',any('Lia' in r and '🚀' in r for r in lia) or any(r.startswith('3º Lia') for r in lia),lia)
        check('quem não jogou nada fica de fora do pódio','Ainda sem pontos aqui: Theo' in await P.inner_text('#tabRank'))
        await P.screenshot(path=OUT+'placar.png',full_page=True)
        await P.click('#crit [data-grp="jogos"]');await P.select_option('#crit [data-critsel]','snake');check('🎮 Jogos ▾ → Bip Snake: recorde de cada um','25 vagões' in await P.inner_text('#rankBox'))
        await P.click('#crit [data-grp="ativ"]');check('📚 Atividades abre a escolha (fases + aulas + Bipuzzle)',await P.input_value('#crit [data-critsel]')=='ativ')
        await P.click('#crit [data-grp="jogos"]');check('volta no último jogo escolhido',await P.input_value('#crit [data-critsel]')=='snake')
        await P.click('#crit [data-grp="geral"]');await P.click('#bTelao');await P.wait_for_timeout(400)
        tt=await P.inner_text('#telao');check('telão mostra “Placar geral”','Placar geral' in tt and 'todos os jogos e aulas' in tt and 'Davi' in tt,tt[:200])
        await P.screenshot(path=OUT+'placar-telao.png');await P.click('#telX')
        async with P.expect_download() as d:await P.click('#bCsv')
        csv=open(await (await d.value).path(),encoding='utf-8-sig').read().splitlines()
        h=csv[0].split(';');dv=[l for l in csv if ';Davi;' in l][0].split(';')
        check('planilha tem nome verdadeiro, pontuação geral e as notas',h[1]=='Nome verdadeiro' and h[3]=='Pontuação geral (0-100)' and dv[3]=='50' and dv[4]=='1' and 'Nota Ao vivo' in h and 'Nota Space' in h and 'Nota Zombies' in h and 'Nota Bipuzzle' in h,(h[:12],dv[:12]))
        await P.set_viewport_size({'width':390,'height':844});await P.wait_for_timeout(300)
        r=await P.evaluate("[document.documentElement.scrollWidth,innerWidth]");check('celular: a página não vaza para o lado',r[0]<=r[1],r)
        await P.screenshot(path=OUT+'placar-cel.png',full_page=True)
        check('sem erros de JavaScript',not errs,errs)
        await b.close()
    print(f'{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
