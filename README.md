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

## Bip Bomber: corrida no labirinto

- Objetivo de cada arena: chegar ao **portão de saída** antes do tempo acabar. O portão tem um número; cada ficha levada até a casa amarela da frente dele divide esse número (30 ÷ 2 ÷ 3 ÷ 5 = 1) e, em 1, ele abre.
- As fichas servem para as duas coisas: soltar bomba e abrir o portão (essa é a estratégia).
- **Muros de número** (a partir da arena 2): o muro k desce quando o **pulso** (a cada 4 s) é múltiplo de k. Piscam antes de mudar e não fecham em cima do Bip.
- Tempo esgotado: −1 vida e labirinto novo. Robôs são vigias (não precisa derrubar).
- Primeira partida: **treino guiado** de 6 passos (fica marcado em `bmeta.tot.treino`).
- Controles: a tecla/botão do número solta a bomba daquele número na hora; X monta bomba composta (arena 3+). Chute de bomba desde o começo.
- Testes: `ferramentas/teste/bomber.py` (54 verificações).

