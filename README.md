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
| `fonte/menu/puzzle.src.html` + `puzzle-fases.js` | Bipuzzle: quebra-cabeças em 3D com câmera do alto (3 mundos × 10 fases: balanças, laser e plano cartesiano). Cada fase é só um mapa em texto no `puzzle-fases.js`. |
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
- Alunos não informam e-mail nem nome completo: só apelido + PIN de 4 números (guardado embaralhado).
- Testes locais: `ferramentas/teste/` (Postgres local imitando o Supabase + teste completo no navegador).

## Desafio ao vivo e Maratona

- Banco: `fonte/banco/009_aovivo.sql` (rodar uma vez no SQL Editor; pode rodar de novo).
- Professor: na turma, **⚡ Desafio ao vivo** → escolhe um jogo rápido ou a **Maratona** → aparece um código de 4 números → **Começar**.
- Aluno (só quem entrou na turma): no menu, **⚡ Desafio ao vivo** → digita o código. O jogo abre como `jogo.html#p-<perfil>&ao`.
- `fonte/comum/aovivo.js` é o módulo comum (entra no script principal de cada jogo pelo `/*AOVIVO_JS*/`): sala de espera, começo junto pelo relógio do servidor, placar ao vivo, "você caiu", pódio e, na maratona, a troca de jogo.
- Cada jogo só precisa: `AOVIVO.liga({iniciar, pontos, acabar, voltar, contagemMs})` e chamar `AOVIVO.perdi(pontos, extra)` quando termina. Sem pausa e sem gastar energia no modo ao vivo.
- Runner e Snake usam a semente da sala para as contas e obstáculos (iguais para todos, pela ordem da conta). Aos 80% do tempo vem a morte súbita.
- Tempo: 10 min no desafio de um jogo; 3 min por jogo na maratona. Na maratona, em cada jogo o 1º ganha tantos pontos quantos alunos na sala e o último ganha 1.
- Testes: `ferramentas/teste/aovivo.py` (professor + 3 alunos, Runner e Snake) e `ferramentas/teste/maratona.py` (os 5 jogos em sequência).

## Bip Bomber (v3: chaves, portão e névoa)

- Uma regra de matemática: a bomba N só quebra números **múltiplos de N**. Bombas são infinitas (escolher a certa é o desafio; errar só custa tempo e a estrela).
- Quem quebra uma caixa (ou derruba um robô) com a bomba N ganha a **chave N**. O portão mostra a fatoração com espaços: `30 = □ × □ × □`; cada chave preenche um espaço e, completo, ele abre sozinho.
- Até a arena 3 o jogo mostra quais chaves faltam; da 4 em diante o aluno descobre os fatores.
- **Névoa de vírus** (roxa) vem do começo da arena e não para: dentro dela o Bip perde vida e é jogado para a frente. Substitui o relógio.
- **Movimento contínuo** (estilo Pac-Man): o Bip segue andando; a curva pedida fica guardada até dar. No celular: **deslizar o dedo** (sem joystick) e **tocar no número** solta a bomba.
- Escudo grátis em cada arena (segura o 1º golpe). Estrelas: sair + sem dano + sem bomba errada.
- Se não sobrar caixa útil para uma chave que falta, aparece uma caixa nova à frente da névoa (`garanteChaves`).
- Primeira partida: treino guiado de 7 passos (`bmeta.tot.treino`).
- **Monstros** (um tipo novo estreia por arena, `NOVO`): Gosminha (anda à toa e cai nas explosões), Caçador (arena 2, acha o caminho até o Bip por BFS e desvia das bombas), Fujão (3, foge do Bip), Saltador (4, pula caixas), Blindado (4, número dividido a cada bomba certa), Multiplicador (6, número dobra), Bombardeiro (7, solta bombas vermelhas que só machucam o Bip). IA em `atualizaIA`/`escolhe`.
- **Rei Vírus** a cada 5 arenas: o número dele é o do portão (arena 5: 210 = □ × □ × □ × □). Cada bomba certa divide o número dele e preenche um □; ele avança em linha reta quando vê o Bip e chama Gosminhas. Nessa arena não há névoa e as caixas não dão chave.
- Testes: `ferramentas/teste/bomber.py` (59 verificações). O three.js local vem de `THREE_JS` (padrão `/home/claude/trabalho/lib/three.min.js`).

## Bip Correnteza (corrida de botes em equipe)

- Banco: `fonte/banco/010_correnteza.sql` (rodar uma vez; libera o jogo `correnteza` na sala do Desafio ao vivo).
- Professor: **⚡ Desafio ao vivo** → **🚣 Bip Correnteza** → abre `correnteza.html#telao&sala=…&cod=…` (o rio no telão). Este computador simula a corrida.
- Aluno: **⚡ Desafio ao vivo** → código → o celular vira o controle de um Bip (`correnteza.html#p-…&ao`): conta certa = +1 de ar na bombinha (até 3); **BOMBEAR** solta o sopro e empurra o bote (Esquerda, Direita, Turbo ou Freio). Bote com menos de 4: alguém fica com 2 lugares.
- Telão 3D: o rio é sorteado a cada corrida (curvas fechadas para os dois lados, 1 a 3 quedas d'água com placa ⚠ QUEDA!). Cada aluno aparece como o próprio Bip (visual da loja) segurando a bombinha.
- Bips no bote: maiores, de colete salva-vidas laranja, sempre virados para o telão. O rosto reage: pensando enquanto o aluno faz a conta, festa ao bombear, susto ao bater no espinho ou cair da queda, pulando e acenando na chegada.
- Espinhos: bater forte na margem ou num ouriço roxo fura a boia (♥♥♥ no telão e no celular). Com 3 furos a boia estoura e o bote volta na última bandeira verde (a cada 90 m).
- Teste: `python3 ferramentas/teste/correnteza.py` (telão + 7 celulares, 21 verificações).
- Até 4 alunos por bote; quem chega no meio entra no bote com menos gente. Quem fica muito para trás ganha correnteza mais forte.
- Tempo real: Supabase Realtime (broadcast) no canal `bip-correnteza-<id da sala>`; nada vai para o banco além da sala. Biblioteca `@supabase/supabase-js@2.45.4` carregada só nesta página.
- Teste: `ferramentas/teste/correnteza.py` (telão + 7 celulares, com `?local`, que troca o Realtime por BroadcastChannel).

