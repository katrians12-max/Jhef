# Nome verdadeiro + apelido e os jogos ao vivo no ranking do professor.
#  - cadastro novo pede o nome verdadeiro; quem já tinha acesso escreve uma vez ao entrar; o professor corrige no painel
#  - o telão grava cada partida (Olimpíada ou não) com a sessão do professor; o Desafio ao vivo já fica nas salas
#  - painel: 5 botões (⭐ Geral, 📚 Atividades ▾, 🎮 Jogos ▾, ⚡ Ao vivo ▾, 🪙 Bipcoins), área ⚡ no Geral, ficha do aluno
#  - o professor vê "Nome (apelido)"; no telão projetado aparece só o apelido
import asyncio,sys,json,subprocess,re
from playwright.async_api import async_playwright
B='http://localhost:8767';OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
def db(q):return subprocess.run(['psql','-h','/tmp','-p','5433','-U','postgres','-d','bip','-At','-c',q],capture_output=True,text=True).stdout.strip()
ok=[];bad=[]
def check(n,c,info=''):(ok if c else bad).append(n);print(('  ✓ ' if c else '  ✗ ')+n+('' if c else f' — {info}'))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':1280,'height':900},accept_downloads=True)
        THREE=open('/home/claude/trabalho/lib/three.min.js').read()
        async def rt(r):
            if 'three.min.js' in r.request.url:await r.fulfill(body=THREE,content_type='application/javascript')
            elif r.request.url.startswith(B):await r.continue_()
            else:await r.abort()
        await c.route('**/*',rt);P=await c.new_page();errs=[];P.on('pageerror',lambda e:errs.append(str(e)))
        await P.goto(B+'/professor.html')
        await P.click('#toUp');await P.fill('#upName','Prof. Nomes');await P.fill('#upEmail','nomes@escola.br');await P.fill('#upPass','segredo123');await P.click('#bUp')
        await P.wait_for_selector('#scrTurmas:not([hidden])');await P.fill('#tNome','8º ano E');await P.click('#bTurma');await P.wait_for_selector('#scrTurma:not([hidden])')
        await P.click('#bAula');await P.wait_for_timeout(500)
        code=(await P.inner_text('#tCode')).strip();tid=db("select id from turmas where nome='8º ano E'");pid=db("select professor_id from turmas where nome='8º ano E'")

        # ---- aluno novo: o cadastro pede o nome verdadeiro ----
        A=await b.new_context(viewport={'width':390,'height':844});await A.route('**/*',rt);a=await A.new_page();a.on('pageerror',lambda e:errs.append('aluno: '+str(e)))
        await a.goto(B+'/');await a.click('#bTurma');await a.click('#bTurmaNova')
        t=await a.inner_text('#fTurmaNova')
        check('cadastro tem “nome verdadeiro (só o professor vê)” e explica o apelido','Seu nome verdadeiro' in t and 'só o professor vê' in t and 'é o que os colegas veem' in t,t[:300])
        await a.fill('#nCod',code);await a.fill('#nApe','Ana7');await a.fill('#nPin','1234');await a.fill('#nPin2','1234');await a.click('#bNovaOk');await a.wait_for_timeout(300)
        check('sem o nome verdadeiro, não cria o acesso','nome verdadeiro' in await a.inner_text('#errNova'),await a.inner_text('#errNova'))
        await a.fill('#nReal','  ana   clara souza ');await a.click('#bNovaOk');await a.wait_for_selector('#scrMenu:not([hidden])',timeout=8000)
        check('nome verdadeiro guardado no banco (arrumado)',db("select nome_real from alunos where apelido='Ana7'")=='Ana Clara Souza',db("select nome_real from alunos where apelido='Ana7'"))
        await a.wait_for_timeout(500);check('quem acabou de se cadastrar não vê a pergunta de novo',await a.is_hidden('#nrEnt'))
        check('no menu do aluno aparece o apelido','Ana7' in await a.inner_text('#meHi'),await a.inner_text('#meHi'))
        await a.screenshot(path=OUT+'nome-cadastro.png')
        # ---- aluno antigo (sem nome): pergunta uma vez ----
        db(f"select aluno_cadastrar('{code.replace('-','')}','Bruno','4321','#33aaff')")
        B2=await b.new_context(viewport={'width':390,'height':844});await B2.route('**/*',rt);bb=await B2.new_page();bb.on('pageerror',lambda e:errs.append('aluno2: '+str(e)))
        await bb.goto(B+'/');await bb.click('#bTurma');await bb.fill('#tCod',code);await bb.fill('#tApe','bruno');await bb.fill('#tPin','4321');await bb.click('#bTurmaOk')
        await bb.wait_for_selector('#nrEnt:not([hidden])',timeout=8000)
        check('aluno que já tinha acesso: aparece “Qual é o seu nome?”','Só o professor vê' in await bb.inner_text('#nrEnt'))
        await bb.screenshot(path=OUT+'nome-pergunta.png')
        await bb.click('#nrOk');check('não aceita vazio','nome verdadeiro' in await bb.inner_text('#nrErr'))
        await bb.fill('#nrNome','bruno lima');await bb.click('#nrOk');await bb.wait_for_selector('#nrEnt',state='hidden')
        check('nome do aluno antigo salvo',db("select nome_real from alunos where apelido='Bruno'")=='Bruno Lima')
        await bb.reload();await bb.wait_for_selector('#scrMenu:not([hidden])');await bb.wait_for_timeout(700)
        check('depois de responder, não pergunta mais',await bb.is_hidden('#nrEnt'))
        # um terceiro aluno sem nome (o professor vai escrever)
        db(f"select aluno_cadastrar('{code.replace('-','')}','Caio','1111','#ff7733')")
        al={r.split('|')[0]:r.split('|')[1] for r in db(f"select apelido,id from alunos where turma_id='{tid}'").split('\n')}
        tok={k:db(f"select token from sessoes where aluno_id='{v}' order by criado_em desc limit 1") for k,v in al.items()}
        rid={k:tok[k][:8]+'c'+al[k].replace('-','') for k in al}

        # ---- Desafio ao vivo (Runner): Caio 1º, Ana 2º, Bruno 3º ----
        s1=db(f"insert into aovivo_salas(professor_id,turma_id,codigo,jogo,opcao,semente,estado,inicio) values('{pid}','{tid}','1111','runner','tabuada',1,'fim',now()) returning id").split('\n')[0]
        for k,pt in [('Caio',900),('Ana7',500),('Bruno',300)]:db(f"insert into aovivo_jogadores(sala_id,aluno_id,pontos) values('{s1}','{al[k]}',{pt})")
        # ---- telão (100 metros) fora da Olimpíada: o telão grava sozinho ----
        s2=db(f"insert into aovivo_salas(professor_id,turma_id,codigo,jogo,opcao,semente,estado,inicio) values('{pid}','{tid}','2222','corrida','tabuada',1,'jogando',now()) returning id").split('\n')[0]
        T=await c.new_page();T.on('pageerror',lambda e:errs.append('telão: '+str(e)))
        await T.goto(f"{B}/corrida.html#telao&sala={s2}&cod=2222&modo=tabuada");await T.wait_for_timeout(800)
        lista=[{'id':rid['Ana7'],'nome':'Ana7','pts':30,'m':'o'},{'id':rid['Bruno'],'nome':'Bruno','pts':20,'m':'p'},{'id':rid['Caio'],'nome':'Caio','pts':10,'m':'b'},
               {'id':'ffffffffc'+al['Caio'].replace('-',''),'nome':'falso','pts':99},{'id':'local-3','nome':'Sem nuvem','pts':50}]
        await T.evaluate(f"OLIMP.registra('{s2}',{json.dumps(lista)})");await T.wait_for_timeout(900)
        n2=db(f"select string_agg(a.apelido||':'||r.posicao||':'||r.participantes||':'||coalesce(r.medalha,'-')||':'||r.modo,',' order by r.posicao) from aovivo_resultados r join alunos a on a.id=r.aluno_id where sala_id='{s2}'")
        check('telão grava a partida (só alunos da turma com sessão certa)',n2=='Ana7:1:3:o:telao,Bruno:2:3:p:telao,Caio:3:3:b:telao',n2)
        await T.evaluate(f"OLIMP.registra('{s2}',{json.dumps(lista)})");await T.wait_for_timeout(500)
        check('o mesmo fim de partida não é gravado duas vezes',db(f"select count(*) from aovivo_resultados where sala_id='{s2}'")=='3')
        # ---- Olimpíada: prova 1 = Batalha Naval ----
        s3=db(f"insert into aovivo_salas(professor_id,turma_id,codigo,jogo,opcao,semente,estado,inicio) values('{pid}','{tid}','3333','olimpiada','tabuada',1,'jogando',now()) returning id").split('\n')[0]
        await T.evaluate(f"localStorage.setItem('bip-olimp-{s3}',JSON.stringify({{etapas:['naval','corrida'],i:0,pts:{{}}}}))")
        await T.goto(f"{B}/naval.html?x=1#telao&sala={s3}&cod=3333&modo=tabuada&olimp");await T.wait_for_timeout(800)
        await T.evaluate(f"OLIMP.registra('{s3}',{json.dumps([{'id':rid['Bruno'],'nome':'Bruno','pts':40,'m':'o'},{'id':rid['Ana7'],'nome':'Ana7','pts':25,'m':'p'}])})");await T.wait_for_timeout(900)
        n3=db(f"select string_agg(a.apelido||':'||r.jogo||':'||r.posicao||':'||r.modo||':'||r.partida,',' order by r.posicao) from aovivo_resultados r join alunos a on a.id=r.aluno_id where sala_id='{s3}'")
        check('prova da Olimpíada gravada como “olimpiada”, com o jogo da prova',n3=='Bruno:naval:1:olimpiada:o0-naval,Ana7:naval:2:olimpiada:o0-naval',n3)
        ol=await T.evaluate(f"JSON.parse(localStorage.getItem('bip-olimp-{s3}')).pts")
        check('o placar da Olimpíada no telão continua somando',ol.get(rid['Bruno'],{}).get('pts')==40,ol)
        await T.close()

        # ---- painel do professor ----
        await P.click('#bReload');await P.wait_for_timeout(1000)
        nb=await P.evaluate("[...document.querySelectorAll('#crit [data-grp]')].map(b=>b.textContent)")
        check('5 botões no ranking',nb==['⭐ Geral','📚 Atividades ▾','🎮 Jogos ▾','⚡ Ao vivo ▾','🪙 Bipcoins'],nb)
        rk=await P.inner_text('#rankBox')
        check('Geral: o professor vê “Nome verdadeiro (apelido)”','Ana Clara Souza (Ana7)' in rk and 'Bruno Lima (Bruno)' in rk,rk[:300])
        check('tabela do Geral tem a coluna ⚡ Ao vivo','⚡ AO VIVO' in (await P.inner_text('.gtab')).upper())
        await P.click('#crit [data-grp="ao"]');sel=await P.input_value('#crit [data-critsel]')
        ops=await P.evaluate("[...document.querySelectorAll('#crit [data-critsel] option')].map(o=>o.textContent)")
        check('⚡ Ao vivo ▾ abre em “Todas as partidas” e lista Olimpíada e cada jogo',sel=='aovivo' and ops[0]=='Todas as partidas' and ops[1].startswith('🏅 Olimpíada') and any('100 metros' in o for o in ops) and any('Batalha Naval' in o for o in ops),ops)
        pts=await P.evaluate("Object.fromEntries(SS.map(S=>[S.a.apelido,[S.av.pc,S.av.partidas,S.av.o,S.av.p,S.av.b]]))")
        # Desafio: Caio 3, Ana 2, Bruno 1 · 100 m: Ana 3, Bruno 2, Caio 1 · Olimpíada naval: Bruno 2, Ana 1
        check('pontos de colocação somam todas as partidas',pts=={'Ana7':[6,3,1,2,0],'Bruno':[5,3,1,1,1],'Caio':[4,2,1,0,1]},pts)
        pod=await P.evaluate("[...document.querySelectorAll('#rankBox .pod b')].map(e=>e.textContent)")
        check('pódio ao vivo: Ana 1º, Bruno 2º, Caio 3º',pod==['Bruno Lima (Bruno)','Ana Clara Souza (Ana7)','Caio'],pod)
        await P.screenshot(path=OUT+'rank-aovivo.png',full_page=True)
        await P.select_option('#crit [data-critsel]','av_olimp');t=await P.inner_text('#rankBox')
        check('🏅 Olimpíada: só as provas (Bruno 1º, com ouro)','Bruno Lima' in t and 'Caio' not in t.split('Ainda sem pontos')[0] and '🥇1' in t,t[:300])
        await P.select_option('#crit [data-critsel]','av_corrida');t=await P.inner_text('#rankBox')
        check('jogo separado (100 metros): recorde de cada um','recorde 30' in t and 'recorde 20' in t,t[:300])
        await P.click('#crit [data-grp="geral"]')
        g=await P.evaluate("Object.fromEntries(SS.map(S=>[S.a.apelido,Math.round(S.notas.aovivo||0)]))")
        check('Ao vivo entra no Geral como uma área (nota pela posição)',g=={'Ana7':100,'Bruno':67,'Caio':33},g)
        # telão projetado: só apelidos
        await P.click('#crit [data-grp="ao"]');await P.click('#bTelao');await P.wait_for_timeout(300);tt=await P.inner_text('#telao')
        check('telão (os alunos veem): só o apelido','Ana7' in tt and 'Bruno' in tt and 'Ana Clara' not in tt and 'Lima' not in tt,tt[:300])
        check('telão também tem os 5 botões e a escolha',await P.locator('#telao [data-grp]').count()==5 and await P.locator('#telao [data-critsel]').count()==1)
        await P.screenshot(path=OUT+'rank-telao.png');await P.click('#telX')
        # ficha
        await P.click('#bFicha');await P.wait_for_selector('#ficha:not([hidden])');await P.select_option('#fiSel',al['Ana7']);f=await P.inner_text('#ficha')
        check('ficha do aluno: geral, atividades, jogos e ao vivo com cada jogo',all(x in f for x in ['Ana Clara Souza','apelido: Ana7','Placar geral','Robô Programador','Bip Snake','Bip Dupla','Todas as partidas','100 metros','Batalha Naval','🥇1']),f[:600])
        await P.screenshot(path=OUT+'ficha.png');await P.keyboard.press('Escape');check('Esc fecha a ficha',await P.is_hidden('#ficha'))
        # professor escreve o nome do Caio
        await P.click('[data-tab="alunos"]');tb=await P.inner_text('#rows')
        check('aba Alunos mostra quem está sem nome','sem nome verdadeiro ainda' in tb and 'apelido: Ana7' in tb,tb[:300])
        await P.click(f'[data-nome="{al["Caio"]}"]');await P.fill(f'[data-nomef="{al["Caio"]}"] input','caio  pereira');await P.click(f'[data-nomef="{al["Caio"]}"] button.main');await P.wait_for_timeout(600)
        check('professor corrige o nome no painel',db(f"select nome_real from alunos where id='{al['Caio']}'")=='caio pereira' and 'caio pereira' in await P.inner_text('#rows'),db(f"select nome_real from alunos where id='{al['Caio']}'"))
        await P.screenshot(path=OUT+'alunos-nomes.png',full_page=True)
        async with P.expect_download() as d:await P.click('#bCsv')
        csv=open(await (await d.value).path(),encoding='utf-8-sig').read().splitlines();h=csv[0].split(';')
        an=[l for l in csv if ';Ana7;' in l][0].split(';')
        check('planilha: nome verdadeiro e colunas do ao vivo',an[1]=='Ana Clara Souza' and an[h.index('Ao vivo: pontos de colocação')]=='6' and an[h.index('Olimpíada: provas')]=='1',(h[:4],an[:4]))
        await P.set_viewport_size({'width':390,'height':844});await P.click('[data-tab="rank"]');await P.wait_for_timeout(300)
        r=await P.evaluate("[document.documentElement.scrollWidth,innerWidth]");check('celular: não vaza para o lado',r[0]<=r[1],r)
        await P.screenshot(path=OUT+'rank-cel.png',full_page=True)
        check('sem erros de JavaScript',not errs,errs)
        await b.close()
    print(f'{len(ok)} ok, {len(bad)} com problema',bad)
asyncio.run(main())
