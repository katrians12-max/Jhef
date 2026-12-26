-- =====================================================================
-- Mundo do Bip · atualização 023: nome real do aluno e resultados ao vivo no ranking
--  1) Nome real: o aluno continua aparecendo para os colegas só pelo APELIDO. O nome real fica guardado
--     para o professor da turma (painel, ranking, planilha). O aluno preenche no cadastro (ou na próxima entrada)
--     e o professor pode corrigir no painel. Ninguém mais lê esse campo.
--  2) Resultados ao vivo: cada partida de telão (Corrida, Cabo, Voo, Batalha Naval…), inclusive nas provas da
--     Olimpíada, é gravada pelo telão do professor ao terminar. O Desafio ao vivo e a Maratona já ficam guardados
--     nas salas. professor_turma_aovivo junta tudo por aluno e por jogo para o ranking do painel.
-- Não apaga nada. Pode rodar de novo sem problema.
-- =====================================================================

-- ---------- 1) nome real ----------
alter table public.alunos add column if not exists nome_real text;
alter table public.alunos drop constraint if exists alunos_nome_real_tam;
alter table public.alunos add constraint alunos_nome_real_tam check (nome_real is null or char_length(nome_real) between 2 and 60);

create or replace function public._limpa_nome(p text) returns text language sql immutable as $$
  select nullif(left(btrim(regexp_replace(coalesce(p,''), '\s+', ' ', 'g')), 60), '')
$$;

-- o próprio aluno (pela sessão) grava ou corrige o nome real
create or replace function public.aluno_nome_real(p_token uuid, p_nome text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare a_id uuid; n text := _limpa_nome(p_nome);
begin
  select aluno_id into a_id from sessoes where token = p_token and expira_em > now();
  if a_id is null then raise exception 'sessao_expirada' using errcode = 'P0001'; end if;
  if n is null or char_length(n) < 2 or n !~ '[[:alpha:]]' then raise exception 'nome_real_invalido' using errcode = 'P0001'; end if;
  update alunos set nome_real = n where id = a_id;
  return jsonb_build_object('ok', true);
end $$;

-- o aluno já preencheu o nome real? (para pedir uma vez a quem tinha conta antes)
create or replace function public.aluno_tem_nome(p_token uuid)
returns jsonb language plpgsql security definer stable set search_path = public as $$
declare a alunos;
begin
  select al.* into a from sessoes s join alunos al on al.id = s.aluno_id where s.token = p_token and s.expira_em > now();
  if a.id is null then raise exception 'sessao_expirada' using errcode = 'P0001'; end if;
  return jsonb_build_object('tem', a.nome_real is not null);
end $$;

-- o professor corrige o nome real de um aluno da turma dele (vazio apaga)
create or replace function public.professor_aluno_nome(p_aluno uuid, p_nome text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare n text := _limpa_nome(p_nome);
begin
  if n is not null and char_length(n) < 2 then raise exception 'nome_real_invalido' using errcode = 'P0001'; end if;
  update alunos a set nome_real = n from turmas t where a.id = p_aluno and t.id = a.turma_id and t.professor_id = auth.uid();
  if not found then raise exception 'aluno_nao_encontrado' using errcode = 'P0001'; end if;
  return jsonb_build_object('ok', true, 'nome_real', n);
end $$;

-- a lista de alunos do painel passa a trazer o nome real
create or replace function public.professor_alunos(p_turma uuid)
returns jsonb language plpgsql security definer stable set search_path = public as $$
begin
  if not exists (select 1 from turmas where id = p_turma and professor_id = auth.uid()) then raise exception 'turma_nao_encontrada' using errcode = 'P0001'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', a.id, 'apelido', a.apelido, 'nome_real', a.nome_real, 'cor', a.cor, 'criado_em', a.criado_em, 'ultimo_acesso', a.ultimo_acesso,
            'progresso', coalesce((select jsonb_object_agg(p.jogo, p.dados) from progresso p where p.aluno_id = a.id), '{}'::jsonb)) order by lower(coalesce(a.nome_real, a.apelido)))
          from alunos a where a.turma_id = p_turma), '[]'::jsonb);
end $$;

-- ---------- 2) resultados das partidas de telão e da Olimpíada ----------
create table if not exists public.aovivo_resultados (
  sala_id        uuid not null references public.aovivo_salas(id) on delete cascade,
  partida        text not null check (char_length(partida) between 1 and 40),
  jogo           text not null,
  aluno_id       uuid not null references public.alunos(id) on delete cascade,
  modo           text not null check (modo in ('telao','olimpiada')),
  pontos         int  not null default 0,
  posicao        int  not null,
  participantes  int  not null,
  medalha        text check (medalha in ('o','p','b')),
  criado_em      timestamptz not null default now(),
  primary key (sala_id, partida, jogo, aluno_id)
);
create index if not exists aovivo_resultados_aluno on public.aovivo_resultados (aluno_id);
alter table public.aovivo_resultados enable row level security;
revoke all on public.aovivo_resultados from anon, authenticated;

-- o telão manda a lista do fim da partida: [{id, pts, m}]. O "id" do aluno no tempo real é
-- 8 letras do token da sessão + "c" + o id do aluno: só vale se essa sessão existir e o aluno for da turma da sala.
create or replace function public.professor_aovivo_resultado(p_sala uuid, p_jogo text, p_partida text, p_lista jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare s aovivo_salas; n int; gravou int;
begin
  select * into s from aovivo_salas where id = p_sala and professor_id = auth.uid();
  if not found then raise exception 'sala_nao_encontrada' using errcode = 'P0001'; end if;
  if p_jogo not in ('correnteza','corrida','arena','cabo','fortaleza','voo','penalti','bomba','duelo','naval') then raise exception 'jogo_invalido' using errcode = 'P0001'; end if;
  if jsonb_typeof(p_lista) <> 'array' or jsonb_array_length(p_lista) > 100 then raise exception 'lista_invalida' using errcode = 'P0001'; end if;
  with itens as (
         select (x->>'id') as rid, greatest(0, least(100000, coalesce((x->>'pts')::numeric, 0)))::int as pts,
                case when x->>'m' in ('o','p','b') then x->>'m' end as m
           from jsonb_array_elements(p_lista) x
          where coalesce(x->>'id','') ~ '^[0-9a-f-]{8}c[0-9a-f]{32}$'),
       alunos_ok as (
         select distinct on (a.id) a.id as aluno_id, i.pts, i.m
           from itens i
           join alunos a on a.id = (substr(i.rid, 10, 8) || '-' || substr(i.rid, 18, 4) || '-' || substr(i.rid, 22, 4) || '-' || substr(i.rid, 26, 4) || '-' || substr(i.rid, 30, 12))::uuid
           join sessoes se on se.aluno_id = a.id and left(se.token::text, 8) = left(i.rid, 8)
          where a.turma_id = s.turma_id
          order by a.id, i.pts desc),
       contagem as (select count(*)::int as c from alunos_ok),
       ranqueado as (select aluno_id, pts, m, rank() over (order by pts desc)::int as pos from alunos_ok)
  insert into aovivo_resultados (sala_id, partida, jogo, aluno_id, modo, pontos, posicao, participantes, medalha)
  select p_sala, left(p_partida, 40), p_jogo, r.aluno_id, case when s.jogo = 'olimpiada' then 'olimpiada' else 'telao' end, r.pts, r.pos, (select c from contagem), r.m
    from ranqueado r
  on conflict (sala_id, partida, jogo, aluno_id) do update set pontos = excluded.pontos, posicao = excluded.posicao, participantes = excluded.participantes, medalha = excluded.medalha;
  get diagnostics gravou = row_count;
  return jsonb_build_object('ok', true, 'gravados', gravou);
end $$;

-- tudo o que a turma jogou ao vivo, por aluno e por jogo:
--  partidas, melhor pontuação, pontos de colocação (em cada partida: participantes − posição + 1), 1º/2º/3º lugares e medalhas.
--  Fontes: Desafio ao vivo (salas de um jogo só), Maratona (soma da colocação) e as partidas de telão/Olimpíada gravadas acima.
--  No Desafio ao vivo (com 2 alunos ou mais), 1º, 2º e 3º lugar contam como ouro, prata e bronze.
create or replace function public.professor_turma_aovivo(p_turma uuid)
returns jsonb language plpgsql security definer stable set search_path = public as $$
begin
  if not exists (select 1 from turmas where id = p_turma and professor_id = auth.uid()) then raise exception 'turma_nao_encontrada' using errcode = 'P0001'; end if;
  return coalesce((
    with desafio as (
           select j.aluno_id, case when s.etapas is not null then 'maratona' else s.jogo end as jogo, 'desafio'::text as modo,
                  case when s.etapas is not null then j.total else j.pontos end as pontos, s.id as sala
             from aovivo_salas s join aovivo_jogadores j on j.sala_id = s.id
            where s.turma_id = p_turma and s.inicio is not null
              and (s.etapas is not null or s.jogo in ('runner','snake','defesa','bomber','space','zombies','naval'))),
         desafio_pos as (
           select aluno_id, jogo, modo, pontos,
                  rank() over (partition by sala order by pontos desc)::int as posicao,
                  count(*) over (partition by sala)::int as participantes
             from desafio),
         desafio_med as (
           select *, case posicao when 1 then 'o' when 2 then 'p' when 3 then 'b' end as medalha from desafio_pos where participantes > 1),
         telao as (
           select r.aluno_id, r.jogo, r.modo, r.pontos, r.posicao, r.participantes, r.medalha
             from aovivo_resultados r join aovivo_salas s on s.id = r.sala_id where s.turma_id = p_turma),
         tudo as (select aluno_id, jogo, modo, pontos, posicao, participantes, medalha from desafio_med union all select * from telao)
    select jsonb_agg(jsonb_build_object('aluno', aluno_id, 'jogo', jogo, 'modo', modo, 'partidas', partidas, 'melhor', melhor, 'pc', pc,
                                        'p1', p1, 'p2', p2, 'p3', p3, 'o', o, 'p', p, 'b', b))
      from (select aluno_id, jogo, modo, count(*)::int as partidas, max(pontos)::int as melhor,
                   sum(greatest(1, participantes - posicao + 1))::int as pc,
                   count(*) filter (where posicao = 1)::int as p1, count(*) filter (where posicao = 2)::int as p2, count(*) filter (where posicao = 3)::int as p3,
                   count(*) filter (where medalha = 'o')::int as o, count(*) filter (where medalha = 'p')::int as p, count(*) filter (where medalha = 'b')::int as b
              from tudo group by aluno_id, jogo, modo) g), '[]'::jsonb);
end $$;

revoke all on function public.aluno_nome_real(uuid, text), public.aluno_tem_nome(uuid) from public;
grant execute on function public.aluno_nome_real(uuid, text), public.aluno_tem_nome(uuid) to anon, authenticated;
revoke all on function public.professor_aluno_nome(uuid, text), public.professor_alunos(uuid), public.professor_aovivo_resultado(uuid, text, text, jsonb), public.professor_turma_aovivo(uuid) from public, anon;
grant execute on function public.professor_aluno_nome(uuid, text), public.professor_alunos(uuid), public.professor_aovivo_resultado(uuid, text, text, jsonb), public.professor_turma_aovivo(uuid) to authenticated;
revoke all on function public._limpa_nome(text) from public, anon, authenticated;
