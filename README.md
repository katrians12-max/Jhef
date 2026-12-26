# Mundo do Bip

Plataforma de matemática e lógica de programação com o robô Bip.
Site no ar: https://mundodobip.com.br (hospedado no Cloudflare Pages: publica a pasta dist/ a cada push na main)

## O que tem aqui

| Pasta | O que é |
|---|---|
| `dist/` | O site pronto. É isto que o Netlify publica. |
| `fonte/menu/` | Tela inicial: perfis de aluno, menu dos jogos e código de progresso. |
| `fonte/robo/` | Robô Programador (91 fases, 9 mundos), dividido em módulos. |
| `fonte/academia/` | Academia do Bip em 3D (Mundo 1: Fundamentos da Geometria, 12 aulas). |
| `fonte/menu/puzzle.src.html` + `tempo-motor.js` + `tempo-fases.js` | Bipuzzle (linha do tempo, inspirado no Causality): os Bips andam sozinhos; o aluno põe e gira setas e arrasta o tempo. A linha mostra só o passado (👁 mostra o futuro e conta como ajuda), cada fase tem limite de giros e a conta do Bip aparece como expressão. 4 mundos × 10 fases: rota de setas; voltas que somam e tiram (equações); ordem das operações; dois Bips numa mesma seta. Toda fase é conferida por `node ferramentas/teste/tempo_resolve.js` (menor número de giros e quantos planos resolvem). Os moldes e geradores ficam em `ferramentas/tempo/`. |
| `fonte/robo-matematica/` | Versão do Robô com 4 mundos de matemática (6º ao 9º ano), testada, ainda fora do site. |
| `build.py` | Junta tudo da pasta `fonte/` e gera a pasta `dist/`. |

## Como atualizar

1. Mude os arquivos em `fonte/`.
2. Rode `python3 build.py` (precisa de Python 3 e Node).
3. Envie para o GitHub. O Netlify publica sozinho em cerca de 1 minuto
   (projeto **mundo-do-bip** no Netlify, ligado a este repositório, pasta `dist`).

## Regras para não perder o progresso dos alunos

- O progresso fica no navegador de cada aluno, separado por perfil (`robo4:<id>` e `academia-bip-3d-v1:<id>`).
- O Bipuzzle guarda o progresso dentro da chave do Runner (`bipsite-runner:<id>`, campo `pz`), pelo **id** de cada fase. Não troque o id de uma fase que já existe; fases novas ganham id novo.
- O código de progresso usa a **ordem** das fases do Robô e das aulas da Academia.
  Fases e aulas novas entram **sempre no final**. Não renomeie nem reordene as que já existem.
- Não volte a colocar o "Liberar todas as fases" (modo professor). O progresso é fase por fase.

## Turmas e progresso na nuvem (Supabase)

- `fonte/banco/001_turmas.sql`: tabelas e regras de segurança. Rode no **SQL Editor** do Supabase (pode rodar de novo sem perder dados).
- `fonte/config.json`: endereço do projeto e a chave **publishable/anon** (pública por natureza). **Nunca** coloque a chave secreta/service_role aqui.
- `fonte/menu/nuvem.js`: conexão com o banco (só `fetch`, sem biblioteca).
- `professor.html`: área do professor (criar turmas, ver progresso, trocar PIN).
- Alunos não informam e-mail: entram com apelido + PIN de 4 números (guardado embaralhado).
- **Nome verdadeiro** (`fonte/banco/023_nome_real_aovivo.sql`): o cadastro pede o nome verdadeiro ("só o professor vê") além do apelido. Quem já tinha acesso escreve uma vez ao entrar (`aluno_tem_nome` / `aluno_nome_real`), e o professor corrige na aba 👥 Alunos (✏️ Nome → `professor_aluno_nome`). Nos jogos e no telão projetado aparece só o **apelido**; no painel o professor vê "Nome verdadeiro (apelido)", e a planilha tem as duas colunas.
- Testes locais: `ferramentas/teste/` (Postgres local imitando o Supabase + teste completo no navegador).

## Ranking do professor (5 botões) e jogos ao vivo no ranking
- Botões: ⭐ Geral · 📚 Atividades ▾ (todas, estrelas do Robô, aulas, Bipuzzle) · 🎮 Jogos ▾ (recorde de cada um em cada jogo, incluindo Bip Dupla) · ⚡ Ao vivo ▾ (todas as partidas, 🏅 Olimpíada e cada jogo ao vivo separado) · 🪙 Bipcoins. O menu lembra o último item escolhido em cada botão.
- **⚡ Ao vivo** é a 10ª área do placar geral. Em cada partida (Desafio ao vivo, Maratona, jogos de telão, provas da Olimpíada) o aluno ganha pontos de colocação: participantes − posição + 1 (com 25 jogando, o 1º ganha 25 e o último 1). No Desafio ao vivo, 1º/2º/3º contam como medalhas.
- O telão grava cada partida ao terminar: `OLIMP.registra` (em `fonte/comum/olimpiada.js`) chama `professor_aovivo_resultado` com a sessão do professor guardada pelo painel (`bipsite-prof`). O servidor só aceita alunos da turma da sala cujo id de tempo real (8 letras do token + "c" + id do aluno) bate com uma sessão real. O Desafio ao vivo e a Maratona já ficam nas tabelas das salas. `professor_turma_aovivo` junta tudo por aluno e por jogo.
- **📋 Ficha do aluno**: todos os recordes de um aluno num lugar só (geral, atividades, cada jogo, cada jogo ao vivo e medalhas). Abre pelo botão ou tocando no nome na tabela.
- Teste: `ferramentas/teste/nomes_aovivo.py` (e `placar.py` para o placar geral).

## Fundamental 1 (contas mais fáceis por turma)
- No painel do professor, dentro da turma, o botão **🌱 Ligar Fundamental 1** deixa as contas mais fáceis para essa turma (banco: `fonte/banco/018_fund1.sql`).
- Contas do Fundamental 1 (`BIPV.f1Conta` / `BIPV.f1Par` em `fonte/comum/bipvisual.js`): tabuadas do 2, 3, 5 e 10 no começo, depois também a do 4 (sempre ×1 a ×10); somas e subtrações pequenas que crescem devagar (até 10, 20, 30 e 50), sem resultado negativo.
- Vale em todos os jogos de telão (o professor abre o telão com `&f1`; o telão avisa os celulares no `estado` e mostra o selo "🌱 Fundamental 1"), na Olimpíada (o `&f1` passa de prova em prova), no Bip Runner (tabuada só do 2 ao 5, sem divisão; adição e subtração só nos 2 primeiros níveis), no Bip Snake (contas fáceis; regras só de pares, ímpares e múltiplos de 5, 10 e 3) e no Bip Space.
- O aluno fica sabendo pela turma (`turma.fund1`, ao entrar ou sincronizar) e pela sala ao vivo (`fund1` no placar).
- Bip Defesa, Bip Bomber (primos e múltiplos), Robô, Academia e Bipuzzle têm conteúdo do 6º ao 9º ano e não mudam.
- Teste: `ferramentas/teste/fund1.py` (44 conferências).

## Desafio ao vivo e Maratona

- Banco: `fonte/banco/009_aovivo.sql` (rodar uma vez no SQL Editor; pode rodar de novo).
- Professor: na turma, **⚡ Desafio ao vivo** → escolhe um jogo rápido ou a **Maratona** → aparece um código de 4 números → **Começar**.
- Aluno (só quem entrou na turma): no menu, **⚡ Desafio ao vivo** → digita o código. O jogo abre como `jogo.html#p-<perfil>&ao`.
- `fonte/comum/aovivo.js` é o módulo comum (entra no script principal de cada jogo pelo `/*AOVIVO_JS*/`): sala de espera, começo junto pelo relógio do servidor, placar ao vivo, "você caiu", pódio e, na maratona, a troca de jogo.
- Cada jogo só precisa: `AOVIVO.liga({iniciar, pontos, acabar, voltar, contagemMs})` e chamar `AOVIVO.perdi(pontos, extra)` quando termina. Sem pausa e sem gastar energia no modo ao vivo.
- Runner e Snake usam a semente da sala para as contas e obstáculos (iguais para todos, pela ordem da conta). Aos 80% do tempo vem a morte súbita.
- Tempo: 10 min no desafio de um jogo; 3 min por jogo na maratona. Na maratona, em cada jogo o 1º ganha tantos pontos quantos alunos na sala e o último ganha 1.
- Testes: `ferramentas/teste/aovivo.py` (professor + 3 alunos, Runner e Snake) e `ferramentas/teste/maratona.py` (os 6 jogos em sequência, com o Bip Zombies no fim).

## Bip Zombies (jogo rápido)

- 3D visto de lado: o Bip defende a plataforma contra ondas de zumbis numa escadaria de cemitério. O aluno **controla o ângulo da arma** arrastando o dedo para cima e para baixo (ou ↑/↓, W/S, roda do mouse) e **só atira quando acerta a conta** (tabuada, mais e menos ou misturado; respeita o Fundamental 1). Conta errada trava a arma por 1,3 s.
- Partes do zumbi: **cabeça** 100 de dano (derruba o comum na hora), **corpo** 50, **perna** 35 e deixa o zumbi lento por 3 s. A mira mostra a linha do tiro e o nome da parte.
- Zumbis: comum (100), rápido de capuz (50), morcego voando alto (40, onda 3+) e Grandão de capacete (300, onda 5+). Comuns e rápidos **saem das covas**; morcego e Grandão chegam pela direita. Cada onda tem mais zumbis e mais rápidos (`composicao`, `VELOC`, `INTERVALO`).
- **Tiro SUPER**: 5 acertos seguidos carregam um tiro que atravessa todos os zumbis da linha com 50% a mais de dano.
- Câmera: entra de longe, acompanha um pouco a mira, treme no golpe e no tiro, dá zoom e câmera lenta no tiro na cabeça que derruba e no último zumbi da onda. O tiro sai sempre da boca da arma parada no ângulo pedido (`bocaEm`), então atirar rápido não desvia.
- 3 vidas; a cada 2 ondas limpas volta 1. Recorde na chave do Runner (vai para a nuvem): `best.zombies` = onda × 100000 + pontos, `zruns`, `zcoins` (3 por onda vencida + 1 a cada 5 contas certas, até 60 por dia), `tot.zombies` {ok, bad, cab}. Ranking da turma por `aluno_recordes(…,'zombies')`.
- Saguão: cartão nos Jogos rápidos (grade 2×3), Modo foco (gasta energia), Equilíbrio e Painel do professor (9ª área do placar geral, coluna, planilha, tempo de jogo). `fonte/banco/019_zombies.sql`: Bip Zombies, Bip Space e Bipuzzle no Painel do criador.
- Testes: `ferramentas/teste/zombies.py` (49 verificações).

## Bip Bomber (clássico)

- Voltou à versão clássica (a de antes da "corrida no labirinto"): arena de bombas com divisibilidade, munição de fatores primos, bombas compostas, cartas, missões e conquistas.
- O Bip **só anda enquanto o aluno segura** a seta (ou WASD) ou o joystick, e para ao soltar. Também para se a aba perder o foco ou ficar escondida.
- As versões do labirinto (portão com chaves, névoa de vírus, movimento contínuo, Rei Vírus) continuam no histórico do git (commits f27e994, 80b1071 e 2a670f0), se um dia quiser trazer algo de volta.
- Testes: `ferramentas/teste/bomber.py`.

## Bip Voo (telão)

- `fonte/menu/voo.src.html` → `voo.html`. Cada aluno é um Bip com asas, todos lado a lado no chão (mais de 12: duas fileiras). Cada conta certa no celular é uma batida de asa.
- Física (metros e segundos): a batida empurra para cima (45 m/s² por 0,3 s); arrasto quadrático. Subindo, só o corpo freia; descendo de asas abertas o Bip plana a ~0,7 m/s. Depois de 2 s sem bater, as asas cansam e fecham em 2 s, e a queda chega a ~6 m/s. Acertando a cada ~3,4 s o Bip fica na mesma altura; mais rápido sobe, mais devagar desce. A gravidade pesa com a altura: g × (1 + altura/120 m), ou seja, 1,8× a 100 m e 3× a 240 m. Lá em cima é preciso acertar mais rápido para não cair, e o líder não dispara sozinho (em 3 min: uma conta a cada 1,2 s chega a ~160 m; a cada 2 s, ~90 m; a cada 3 s, ~20 m). A TV mostra a gravidade de quem está mais alto, e o celular mostra a de cada um. No chão ele fica em pé e decola de novo com a próxima batida.
- Ganha quem estiver mais alto quando o tempo acabar (1, 2 ou 3 minutos). O pódio também mostra quem foi mais alto em algum momento.
- Câmera com zoom automático: enquadra a fileira toda e a altura dos Bips; quem ficar muito abaixo aparece na faixa "lá embaixo". Régua de altura a cada 10 m; o céu escurece com a altura (araras, nuvens, balão, avião e estrelas).
- No celular, a barra de fôlego mostra quanto falta para as asas cansarem ("Planando", "As asas estão cansando", "Caindo!").
- Banco: `fonte/banco/015_voo.sql` libera o jogo "voo". Também é prova da Olimpíada. Teste: `ferramentas/teste/voo.py`.

## Bip Pênalti (telão)

- `fonte/menu/penalti.src.html` → `penalti.html`. Disputa de pênaltis individual em revezamento: quem acabou de bater vai para o gol na cobrança seguinte (o primeiro goleiro é o último da fila). Numa rodada, cada um bate uma vez e defende uma vez; o professor escolhe 1, 2 ou 3 rodadas. Quem chega no meio entra no fim da fila.
- Cada cobrança: apresentação (2,4 s), escolha (12 s) e chute. No celular, o batedor escolhe o canto e o goleiro o lado do pulo (esquerda/meio/direita como aparecem na TV), e os dois resolvem uma conta (evento `jogada`). Batedor errou a conta ou não respondeu: pra fora. Goleiro errou ou não respondeu: gol. Os dois acertaram: canto igual é defesa, diferente é gol. Gol = 1 ponto, defesa = 2.
- Os outros alunos assistem: o celular mostra quem bate, quem defende e quantas cobranças faltam para a sua vez. O telão tem Pausar (segura o resultado), Pular cobrança e Encerrar.
- Banco: `fonte/banco/016_penalti.sql` libera o jogo "penalti". Na Olimpíada é prova opcional (desligada por padrão, porque é longa). Teste: `ferramentas/teste/penalti.py`.

## Duelo no Velho Oeste (telão)

- Torneio de **saque rápido** em chave, **um duelo por vez** na rua de uma cidadezinha do velho oeste ao pôr do sol (saloon, xerife, banco, hotel, cartazes de "procura-se", caixa d'água, moinho, cactos, bola de feno, montanhas vermelhas). Os Bips usam chapéu de caubói (branco, preto ou marrom), lenço na cor do aluno e revólver no coldre.
- Cada duelo: cartaz "próximo duelo" → os dois entram na rua → **close nos olhos** de cada um (faixas de cinema) → "Preparar…" com o sino (tempo sorteado de 1,4 a 3,2 s) → **SAQUE!**: a mesma conta aparece no telão e nos dois celulares → quem acerta primeiro atira, o chapéu do outro voa e ele **tomba de costas** (física simples: gira no calcanhar como um pêndulo invertido, bate no chão, quica e escorrega um pouco para trás; braços e pernas são molas amortecidas, então ficam moles) e fica deitado, tonto, com estrelinhas (desenho animado, sem sangue).
- **Quem é mais rápido** é decidido pelo tempo medido no próprio celular desde que o SAQUE apareceu nele (o telão espera 0,8 s depois da primeira resposta certa), então a internet não atrapalha. Conta errada trava a arma por 1,5 s e vem outra conta. Tocar no celular durante o "Preparar…" enrosca o revólver: +1 s no tempo. Ninguém acertou em 15 s: novo saque; se um duelista saiu da sala, o outro vence por W.O.
- **Impasse mexicano**: quando a quantidade de caubóis é ímpar, ninguém passa direto; os três últimos da rodada se apontam (armas já sacadas). Quando dois acertam, o mais rápido atira no terceiro; depois os dois que sobraram duelam. Com 3 na chave, a final é um impasse.
- **Palpites**: quem não está duelando (quem espera, quem já caiu e quem entrou depois do sorteio) escolhe no celular quem vai vencer, até o "Preparar…". O telão mostra a contagem e quantos acertaram.
- Ritmo: 🎬 Cinema (com os closes) ou ⚡ Rápido. Chaves entre as rodadas (com "Esperar" e "Começar o duelo"), botões Pausar, Pular cena e Chaves.
- Fim: pódio (campeão, vice, 3º), saque mais rápido, melhor palpiteiro, tempo médio dos vencedores e a classificação (quem caiu mais tarde fica na frente). Olimpíada: prova "🤠 Duelo" (desligada por padrão), 3 pontos por vitória + 1 por palpite certo + medalhas.
- Banco: `fonte/banco/020_duelo.sql`. Trilha: tema `duelo` (faroeste em orquestra: galope nas cordas) e efeitos `revolver`, `engatilha`, `sino`, `assobio`, `chapeu`.
- Teste: `ferramentas/teste/duelo.py` (29 conferências).

## Bomba-Relógio (telão)

- `fonte/menu/bomba.src.html` → `bomba.html`. Os Bips formam uma roda; bombas com pavio aceso passam de mão em mão. Quem está com a bomba recebe uma conta no celular; acertou, a bomba voa para alguém sorteado na roda. O sorteio é justo, como um saquinho de nomes: quem já recebeu só recebe de novo depois que todos da roda receberam (e pula quem está com outra bomba). Errou, trava 1,3 s e ganha outra conta.
- Pavio: 24 s (±20%), 1,5 s mais curto a cada explosão, no mínimo 8 s. Explodiu na mão: perde uma vida (2, 3 ou 5, escolhidas no lobby); sem vidas, vai para a arquibancada (torcida, Bip acinzentado). Uma bomba a cada 8 alunos na roda; depois de uma explosão, uma bomba nova é acesa em 1,8 s. Ganha o último Bip de pé.
- A câmera segue a bomba mais perto de explodir, de frente para quem está com ela, e o nome dessa pessoa aparece grande no alto da tela (com as outras bombas listadas embaixo). Explosão com fogo, fumaça, faíscas, tremor de câmera e fuligem no Bip.
- No celular: a conta com a barra do pavio e as vidas (sem aviso de quem é o próximo: é surpresa). Quem chega no meio entra na próxima rodada. O professor pode pausar o pavio.
- Banco: `fonte/banco/017_bomba.sql` libera o jogo "bomba". Na Olimpíada é prova opcional. Teste: `ferramentas/teste/bomba.py`.

## Trilha sonora dos jogos de telão

- `fonte/comum/trilha.js` (inserido no lugar de `/*TRILHA*/` pelo `build.py`): trilha de orquestra composta em código e tocada pelo navegador (Web Audio), sem arquivos de áudio. Instrumentos sintetizados: cordas (fundo e ostinato), trompas e violinos na melodia, coro, metais graves ("braam"), tímpano, tambores graves, caixa militar, pratos e eco de sala de concerto.
- Forma de cada tema: 8 compassos por bloco; A = tensão (ostinato, tímpano, melodia baixa nas violas), B = tema completo (trompas, coro, tambores, prato), C = suspense (fundo e pulso grave). Antes de cada B há prato subindo e rufar de tímpano.
- Botão de som (`TRILHA.botao()`): abre um menu com duas chaves, **🎵 Música de fundo** e **💥 Efeitos** (tiros, explosões, acertos). O rótulo mostra o estado (🔊 Som, 🎵 Só música, 💥 Só efeitos, 🔇 Som). Escolhas guardadas em `bip-musica` e `bip-efeitos` (e `bip-som` = alguma ligada). Música desligada nem é gravada nem tocada. Jogos com efeitos próprios checam `TRILHA.efeitosOn`. Teste: `ferramentas/teste/som.py`.
- Modo gravado (o normal): cada trecho de 2 compassos é gravado uma vez em segundo plano (`OfflineAudioContext`, 22 kHz) e depois só repetido; a orquestra fica leve no processador durante o jogo (~3% de um núcleo). Começa a gravar já no `toca()`, antes do primeiro clique; guarda as 3 últimas músicas. Sem `OfflineAudioContext`, toca ao vivo.
- Amostra para ouvir: `python3 ferramentas/teste/trilha_amostra.py PASTA 30 lobby:6 corrida:2` (grava WAV de cada tema como toca no jogo).
- Jogos rápidos e de pensar também têm tema: `runner`, `cobra` (Snake), `bomber`, `defesa`, `espaco` (Space), e os calmos `enigma` (Bipuzzle) e `oficina` (Robô Programador), com `leve:true` (sem tambores) e volume menor (`vol`). Nesses jogos a música toca durante a partida e para na pausa e no fim (um vigia de `state` a cada 250 ms chama `TRILHA.toca`). O botão 🔊 Som também cala os efeitos do jogo; no Bipuzzle e no Robô o botão de som próprio usa `TRILHA.silencia()`. `TRILHA.botao(css)` muda a posição do botão quando o canto de baixo tem controles (Runner, Bomber, Space). O Robô recebe a trilha pelo `build.py` (copia `trilha.js` como `48-trilha.js`).
- Cada jogo tem o seu tema (`lobby`, `corrida`, `correnteza`, `arena`, `cabo`, `fortaleza`, `chefe` na última onda, `voo`, `penalti`, `bomba`, `zumbi`, `duelo`, `olimpiada`); a contagem regressiva fica em silêncio, com bipes em cada número e "JÁ!"/gongo.
- Efeitos acompanham o jogo: passos, remadas, respingo na queda, socos e K.O., puxões, lasers, explosões, impacto na muralha, torcida e vinheta de vitória/derrota (com limite, para muitos acertos ao mesmo tempo não virarem barulho).
- Só o telão toca som (o celular do aluno fica em silêncio). O navegador libera o som no primeiro clique na página; o botão **🔊 Som** no canto liga e desliga (fica guardado no navegador).
- Teste: `/home/claude/trabalho/som/som.py` (não versionado) confere cada tema, os efeitos, o botão e o silêncio no celular.

## Bip Olimpíada (provas de telão em sequência)

- Banco: `fonte/banco/014_olimpiada.sql` (libera o jogo `olimpiada`).
- Professor: na página da turma, a faixa **📺 Jogos ao vivo na TV** (ou **⚡ Desafio ao vivo**) abre o menu com a seção **Na TV, todos juntos**; o cartão **🏅 Bip Olimpíada** abre `olimpiada.html#telao&…`, onde se escolhem as provas (100 metros, Cabo de Guerra, Correnteza, Fortaleza e, opcional, Arena), o tipo de conta, e aparece o tempo estimado.
- Cada prova abre com `&olimp`: todas usam o mesmo canal `bip-olimp-<sala>`, e todo `estado` do telão leva `jogo`; o celular que recebe um `jogo` diferente do seu abre a página dessa prova (`fonte/comum/olimpiada.js`, inserido pelo build no lugar de `/*OLIMP*/`).
- Pontos por prova = contas certas + bônus: 100 metros 15/10/6 (+3 para quem completa), Correnteza 10/6/3 para a canoa, Arena 15/10/6, Cabo de Guerra 10 para o time vencedor (3 para o outro; empate 5), Fortaleza 10 para todos se a base resistir (+5 para quem derrubou mais monstros). Medalhas: pódio das provas individuais, canoa e time vencedores.
- No fim de cada prova, o botão **▶ Próxima prova** troca o "jogar de novo"; depois da última, o **quadro de medalhas** (`olimpiada.html#…&final`) mostra os pontos por prova, as medalhas e o campeão. O placar fica no navegador do telão (`localStorage` `bip-olimp-<sala>`).
- Teste: `python3 ferramentas/teste/olimpiada.py` (4 celulares, 100 metros + Cabo de Guerra + quadro; 15 verificações).

## Bip Cabo de Guerra (dois times)

- Banco: `fonte/banco/013_cabo_fortaleza.sql` (libera `cabo` e `fortaleza`).
- Professor: **⚡ Desafio ao vivo** → **🪢 Bip Cabo de Guerra** → `cabo.html#telao&…`. Tempo: 1 min, 1 min 30 ou 2 min. Quem entra vai para o time com menos gente; **🔀 Misturar times** sorteia de novo.
- Cada conta certa = puxão de 0,58 m/s × (1 + 0,12 por acerto seguido, até 5), **dividido pelo número de alunos do time** (times de 3 e de 4 no mesmo ritmo empatam). A corda perde velocidade com o atrito.
- Vence quem puxar o lenço até a sua linha (4 m) ou estiver ganhando quando o tempo acaba (empate se o lenço está a menos de 20 cm do meio). **Revanche** mantém os times.
- Telão: campo com lama no meio, linhas vermelha e azul, Bips com camiseta do time inclinados puxando a corda; medidor do lenço embaixo e placar de acertos de cada time.
- Teste: `python3 ferramentas/teste/cabo.py` (16 verificações).

## Bip Fortaleza (defesa coletiva)

- Professor: **⚡ Desafio ao vivo** → **🏰 Bip Fortaleza** → `fortaleza.html#telao&…`.
- A turma inteira em cima da muralha contra 5 ondas de monstros (gosma, rápido, blindado com 4 de vida; a 5ª onda tem um chefão com vida 10 + 2,2 por aluno). A vida total de cada onda é 5, 6, 10, 12 e 14 por aluno, e cada onda dura 15 + 2×onda segundos (mais difícil desde dez/2026: numa simulação com 20 alunos, uma conta certa a cada 3–4 s vence; turma misturada vence no sufoco; 5 s por conta perde).
- Cada conta certa = tiro de laser do Bip do aluno no monstro mais perto da muralha (vale 1; 2 com 3 seguidas; 3 com 6 seguidas). Monstro que chega na muralha tira energia da base (gosma 4, rápido 3, blindado 7, chefão 40); eles andam mais rápido (gosma 2 m/s, rápido 3,2, blindado 1,4).
- **Caçador** (a partir da 2ª onda, um por vez, a cada ~16–22 s): persegue um aluno sorteado com justiça (saquinho: ninguém é perseguido de novo antes de todos) e chega nele em 15 s. A TV mostra "O Caçador está atrás de Fulano", a vida dele e quantos estão ajudando (nunca quem não ajudou). No celular dos outros aparece "Fulano está sob ataque" com **⚔ Atacar o monstro de Fulano** ou **🏰 Defender o castelo** (evento `mira`); o perseguido atira sempre no Caçador. Vida do Caçador: 4 + 1,4 por aluno. Derrubado a tempo: quem ajudou ganha "salvou" (+3 pontos na Olimpíada); se chega: o aluno perde 1 de 3 corações. Sem corações vira **fantasma** (transparente, flutuando): as contas dele passam a congelar os monstros (ficam mais lentos por 3 s), sem dano.
- Vitória se a base aguenta as 5 ondas; derrota se a energia zera. Placar ao vivo com corações; no fim, destaques (mais monstros, mais contas, maior sequência, colegas salvos e quem mais salvou) e lista da turma.
- Teste: `python3 ferramentas/teste/fortaleza.py` (30 verificações).

## Bip Arena (torneio de luta em chaves)

- Banco: `fonte/banco/012_arena.sql` (libera o jogo `arena` na sala do Desafio ao vivo).
- Professor: **⚡ Desafio ao vivo** → **🥊 Bip Arena** → abre `arena.html#telao&sala=…&cod=…`. No lobby escolhe o tipo de conta e o tempo por luta (20, 30 ou 45 s); o telão mostra quantas lutas serão e quanto tempo leva.
- Chaves: sorteadas no início, com tamanho na próxima potência de 2; quem sobra passa direto para a 2ª fase. Para n alunos são n − 1 lutas, **uma por vez** no ringue.
- Entre as lutas: tela das chaves (vencedores em verde, K.O. marcado) com a próxima luta e contagem de 8 s (**▶ Começar agora** ou **⏸ Esperar**).
- Na luta: cada conta certa = golpe de 11 × (1 + 0,12 por acerto seguido, até 5); energia 100. Vence por nocaute ou com mais energia no fim do tempo; empate vira **morte súbita** (o primeiro acerto vence). Errar zera a sequência e trava as respostas 1,3 s. Botão **⏭ Encerrar esta luta** decide pela energia.
- Quem saiu do Desafio perde por W.O.; quem entra depois do sorteio assiste e luta no próximo torneio. Quem perde sai do torneio e acompanha as lutas (o celular mostra a energia dos dois).
- Ringue 3D com cordas, corners vermelho e azul, torcida e holofotes; Bips com luvas da cor do corner, socos, estrelas e "POW!", nocaute (voa e cai) e comemoração.
- Fim: campeão, vice e semifinalistas, destaques (mais contas certas, maior sequência, golpe mais forte, total da turma) e as chaves completas.
- Tempo real: canal `bip-arena-<id da sala>`, eventos `oi`, `acerto`, `erro`, `estado`, `tchau`.
- Teste: `python3 ferramentas/teste/arena.py` (telão + 6 celulares com `?local`; 24 verificações).

## Bip 100 metros (corrida individual)

- Banco: `fonte/banco/011_corrida.sql` (libera o jogo `corrida` na sala do Desafio ao vivo; opções tabuada, somasub, misto).
- Professor: **⚡ Desafio ao vivo** → **🏃 Bip 100 metros** → abre `corrida.html#telao&sala=…&cod=…` (a pista no telão). Este computador simula a corrida.
- Aluno: **⚡ Desafio ao vivo** → código → o celular mostra só as contas (`corrida.html#p-…&ao`).
- Cada aluno é um Bip (visual da loja) na sua raia. Conta certa = impulso de 1,15 m/s × (1 + 0,12 por acerto seguido, até 5). O atrito tira velocidade aos poucos, então quem para de acertar desacelera. Errar zera a sequência e trava as respostas 1,3 s.
- Pista de atletismo 3D: raias numeradas com blocos de largada, marcas de 10 em 10 m, chegada quadriculada com pórtico e relógio, arquibancada com torcida. Câmera de transmissão com zoom automático (mostra todos; se o último ficar longe demais, fica com o grupo da frente). Placar dos 8 primeiros e botão **🏁 Encerrar corrida**.
- Fim: quando todos chegam ou 60 s depois do primeiro (ou pelo botão). Pódio com 🥇🥈🥉, classificação com tempos e contas certas, e destaques (mais contas, maior sequência, total da turma).
- Quem entra com a corrida andando ganha uma raia nova e larga do zero.
- Tempo real: canal `bip-corrida-<id da sala>`, eventos `oi`, `acerto`, `erro`, `estado`, `tchau`.
- Teste: `python3 ferramentas/teste/corrida.py` (telão + 7 celulares com `?local`; 18 verificações).

## Bip Correnteza (corrida de canoas em equipe)

- Banco: `fonte/banco/010_correnteza.sql` (já aplicado; libera o jogo `correnteza` na sala do Desafio ao vivo).
- Professor: **⚡ Desafio ao vivo** → **🚣 Bip Correnteza** → abre `correnteza.html#telao&sala=…&cod=…` (o rio no telão). Este computador simula a corrida.
- Aluno: **⚡ Desafio ao vivo** → código → o celular mostra só as contas (`correnteza.html#p-…&ao`). Cada conta certa = 2 remadas do Bip dele. Acertando seguido, a remada fica mais rápida e mais forte (até 5 na sequência); errar zera a sequência e trava as respostas 1,3 s.
- Corrida de rapidez: cada canoa tem a sua raia (separada por boias) e segue o rio sozinha; não há direção nem dano. A força de cada remada é dividida pelo número de alunos da canoa, então ganha a equipe que, na média, acerta mais rápido (canoa de 3 e de 4 no mesmo ritmo andam igual).
- Telão 3D: o rio é sorteado a cada corrida (curvas e 1 a 3 quedas d'água, onde a canoa voa e cai com embalo). Placas de 100 em 100 m, arcos de largada e chegada, placar ao vivo no canto e câmera de transmissão (à frente e de lado, para ver o rosto dos Bips).
- Bips na canoa: cada aluno é o próprio Bip (visual da loja), de colete salva-vidas, com o seu remo (pá na cor da equipe). O rosto reage: festa ao acertar, susto ao errar ou cair da queda, pensando quando o aluno demora, remo para o alto na chegada.
- Pódio: ordem das canoas, contas certas de cada aluno, destaques (mais contas certas, maior sequência, total da turma). O celular mostra a colocação e quantas contas o aluno acertou.
- Até 4 alunos por canoa (até 8 canoas); quem chega no meio entra na canoa com menos gente.
- Tempo real: Supabase Realtime (broadcast) no canal `bip-correnteza-<id da sala>`, eventos `oi`, `rema`, `erro`, `estado`, `tchau`. Biblioteca `@supabase/supabase-js@2.45.4` carregada só nesta página.
- Teste: `python3 ferramentas/teste/correnteza.py` (telão + 7 celulares com `?local`, que troca o Realtime por BroadcastChannel; 18 verificações).


- Bipuzzle Clássico (30 fases de balanças, laser e plano cartesiano) saiu do ar em dez/2026; o código está no histórico do git. O progresso antigo (`pz`) fica guardado: as moedas ganhas lá continuam, mas fases e estrelas só contam as fases atuais.

- Bip Dupla (`fonte/menu/dupla.src.html`): o clássico dos asteroides em 3D e em dupla, na mesma nave. Cabine: voo livre (W A S D / setas ou manche no toque), turbo e freio. Arma: gira livre em 360° (arrastar, W A S D / setas ou manche amarelo no toque) e só atira acertando a conta; erro trava a arma; 5 acertos seguidos = tiro especial. A cada 1 minuto os dois trocam de lugar sozinhos (3 s de escudo na troca). Asteroide grande parte em 2 médios, médio em 2 pequenos; desde a 1ª onda vêm naves inimigas de lados diferentes (caça, atirador com rajada de 3, cruzador a partir da onda 4), com setas na borda da tela mostrando inimigos e tiros chegando. Sala por código; o anfitrião simula o mundo e manda o estado ~15×/s pelo Supabase Realtime, o colega manda os comandos. Bipcoins em `wcoins` (até 60/dia), recorde em `best.dupla`. Teste: `ferramentas/teste/dupla.py` (duas abas com `?local`).
- Bip Zombies entrou no Desafio ao vivo e é o 6º jogo da Maratona (migração `021_zombies_aovivo.sql`).

- `fonte/menu/naval.src.html` → `naval.html`: **Bip Batalha Naval** (Desafio ao vivo e prova da Olimpíada). O mar é o plano cartesiano de −5 a 5; a frota (porta-aviões 5, encouraçado 4, cruzador 3, submarino 3, destróier 2) fica nos pontos inteiros, sem navios encostados. O aluno digita (x, y) (teclado na tela ou `-3,2 Enter`) e vê a mira com as linhas saindo dos eixos antes de atirar. Pontos: acerto +100, navio afundado +150, água −10; afundou tudo: bônus por tiros que sobraram e pelo tempo. Desafio ao vivo: a frota sai da semente da sala (igual para todos), ranking pelo servidor (`022_naval_aovivo.sql`). Olimpíada: `#telao&…&olimp` mostra só a classificação (nunca os tiros) e o celular (`#p-…&ao&olimp`) recebe a semente do telão; 1 ponto por acerto + pódio. Sem `#ao`: treino. Teste: `ferramentas/teste/naval.py`.
