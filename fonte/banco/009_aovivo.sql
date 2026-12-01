-- =====================================================================
-- Mundo do Bip · atualização 009: Desafio ao vivo
--  O professor cria uma sala para uma turma, escolhendo um jogo rápido (Runner, Snake, Defesa, Bomber ou Space)
--  ou a MARATONA (os 5 jogos em sequência, até 3 minutos cada; pontos pela colocação em cada jogo).
--  Aparece um código de 4 números. Os alunos DESSA turma entram com o código e esperam.
--  O professor toca em "Começar": todos começam juntos, na mesma partida, até o último perder.
--  Cada aparelho manda a pontuação a cada poucos segundos e recebe o placar.
--
-- Como usar: no Supabase, abra "SQL Editor", cole este arquivo inteiro e clique em "Run".
-- Não apaga nada. Pode rodar de novo sem problema.
-- Privacidade: guarda só apelido (que já existe), pontos e as contas erradas da partida.
-- =====================================================================

create table if not exists public.aovivo_salas (
  id            uuid primary key default gen_random_uuid(),
  professor_id  uuid not null references auth.users(id) on delete cascade,
  turma_id      uuid not null references public.turmas(id) on delete cascade,
  codigo        text not null check (codigo ~ '^[0-9]{4}$'),
  jogo          text not null,
  opcao         text not null default '' check (char_length(opcao) <= 20),
  semente       int  not null,
  estado        text not null default 'espera' check (estado in ('espera','jogando','fim')),
  inicio        timestamptz,
  fim           timestamptz,
  criado_em     timestamptz not null default now()
);
alter table public.aovivo_salas drop constraint if exists aovivo_salas_jogo_check;
alter table public.aovivo_salas add constraint aovivo_salas_jogo_check check (jogo in ('runner','snake','defesa','bomber','space'));
-- maratona: a lista de jogos ("runner:tabuada", "snake:misto", "defesa"…), em qual está e quantos segundos dura cada um
alter table public.aovivo_salas add column if not exists etapas text[];
alter table public.aovivo_salas add column if not exists etapa  int not null default 0;
alter table public.aovivo_salas add column if not exists limite int not null default 600;
-- o mesmo código não pode estar em duas salas abertas ao mesmo tempo
create unique index if not exists aovivo_codigo_aberto on public.aovivo_salas (codigo) where estado <> 'fim';
create index if not exists aovivo_salas_prof on public.aovivo_salas (professor_id, criado_em desc);

create table if not exists public.aovivo_jogadores (
  sala_id   uuid not null references public.aovivo_salas(id) on delete cascade,
  aluno_id  uuid not null references public.alunos(id) on delete cascade,
  pontos    int  not null default 0,
  vivo      boolean not null default true,
  entrou    timestamptz not null default now(),
  visto     timestamptz not null default now(),
  saiu      timestamptz,
  extra     jsonb not null default '{}'::jsonb,
  primary key (sala_id, aluno_id)
);

-- maratona: pontos somados pela colocação em cada jogo, e o histórico de cada etapa
alter table public.aovivo_jogadores add column if not exists total int not null default 0;
alter table public.aovivo_jogadores add column if not exists hist  jsonb not null default '[]'::jsonb;

-- ninguém lê nem altera direto pela internet: tudo passa pelas funções abaixo
alter table public.aovivo_salas enable row level security;
alter table public.aovivo_jogadores enable row level security;
revoke all on public.aovivo_salas, public.aovivo_jogadores from anon, authenticated;

-- ---------- interno: fecha o jogo da vez. Na maratona, dá os pontos pela colocação e passa para o próximo jogo ----------
create or replace function public._aovivo_fecha_etapa(p_sala uuid, p_final boolean default false) returns void language plpgsql set search_path = public as $$
declare s aovivo_salas;
begin
  select * into s from aovivo_salas where id = p_sala;
  if not found or s.estado <> 'jogando' then return; end if;
  update aovivo_jogadores set vivo = false, saiu = coalesce(saiu, now()) where sala_id = p_sala and vivo;
  if s.etapas is not null then
    -- 1º lugar ganha tantos pontos quantos alunos na sala; o último ganha 1
    with r as (select aluno_id, pontos, count(*) over () as n,
                      row_number() over (order by pontos desc, (saiu is null) desc, saiu desc nulls first, entrou) as pos
                 from aovivo_jogadores where sala_id = p_sala)
    update aovivo_jogadores j set total = j.total + (r.n - r.pos + 1),
           hist = j.hist || jsonb_build_array(jsonb_build_object('j', s.jogo, 'p', r.pontos, 'pos', r.pos, 'mp', r.n - r.pos + 1))
      from r where j.sala_id = p_sala and j.aluno_id = r.aluno_id;
    if not p_final and s.etapa + 1 < coalesce(array_length(s.etapas, 1), 0) then
      -- próximo jogo começa daqui a 20 s (dá tempo de ver a classificação e abrir o jogo novo)
      update aovivo_salas set etapa = etapa + 1, jogo = split_part(etapas[etapa + 2], ':', 1), opcao = split_part(etapas[etapa + 2], ':', 2),
             inicio = now() + interval '20 seconds' where id = p_sala;
      update aovivo_jogadores set pontos = 0, vivo = true, saiu = null, visto = now() + interval '20 seconds' where sala_id = p_sala;
      return;
    end if;
  end if;
  update aovivo_salas set estado = 'fim', fim = now() where id = p_sala;
end $$;

-- ---------- interno: arruma a sala (quem sumiu, fim do jogo, salas esquecidas) ----------
create or replace function public._aovivo_arruma(p_sala uuid) returns void language plpgsql set search_path = public as $$
declare s aovivo_salas;
begin
  select * into s from aovivo_salas where id = p_sala;
  if not found or s.estado = 'fim' then return; end if;
  if s.estado = 'espera' then
    -- saiu da sala de espera (não manda sinal há 40 s): sai da lista
    delete from aovivo_jogadores where sala_id = p_sala and visto < now() - interval '40 seconds';
    -- sala esquecida aberta por mais de 3 horas
    if s.criado_em < now() - interval '3 hours' then update aovivo_salas set estado = 'fim', fim = now() where id = p_sala; end if;
    return;
  end if;
  -- jogando: quem fechou o jogo (25 s sem sinal) conta como eliminado
  if now() > s.inicio + interval '20 seconds' then
    update aovivo_jogadores set vivo = false, saiu = visto
     where sala_id = p_sala and vivo and visto < now() - interval '25 seconds';
  end if;
  -- acabou o jogo da vez: ninguém mais jogando, ou passou do tempo (o limite + 1 min de folga)
  if (now() > s.inicio + interval '3 seconds' and not exists (select 1 from aovivo_jogadores where sala_id = p_sala and vivo))
     or now() > s.inicio + make_interval(secs => s.limite + 60) then
    perform _aovivo_fecha_etapa(p_sala);
  end if;
end $$;

-- ---------- interno: o placar (para o professor vem completo; para o aluno, os 5 primeiros e a posição dele) ----------
-- "pos" = colocação no jogo da vez; "posg" = colocação geral da maratona (pela soma dos pontos de colocação)
create or replace function public._aovivo_placar(p_sala uuid, p_aluno uuid) returns jsonb language sql stable set search_path = public as $$
  with r as (
    select j.*, a.apelido, a.cor,
           row_number() over (order by j.pontos desc, (j.saiu is null) desc, j.saiu desc nulls first, j.entrou) as pos,
           row_number() over (order by j.total desc, j.pontos desc, j.entrou) as posg
      from aovivo_jogadores j join alunos a on a.id = j.aluno_id where j.sala_id = p_sala)
  select jsonb_build_object(
    'id', s.id, 'codigo', s.codigo, 'jogo', s.jogo, 'opcao', s.opcao, 'semente', s.semente, 'estado', s.estado,
    'inicio', s.inicio, 'fim', s.fim, 'agora', now(), 'limite', s.limite, 'etapa', s.etapa, 'etapas', to_jsonb(s.etapas),
    'total', (select count(*) from r), 'vivos', (select count(*) from r where vivo),
    'eu', (select jsonb_build_object('pos', pos, 'posg', posg, 'pontos', pontos, 'total', total, 'vivo', vivo) from r where aluno_id = p_aluno),
    'ranking', coalesce((select jsonb_agg(jsonb_build_object('pos', pos, 'apelido', apelido, 'cor', cor, 'pontos', pontos, 'vivo', vivo, 'eu', aluno_id = p_aluno) order by pos)
                           from r where p_aluno is null or pos <= 5 or s.estado = 'espera'), '[]'::jsonb),
    'geral', case when s.etapas is not null then coalesce((select jsonb_agg(jsonb_build_object('pos', posg, 'apelido', apelido, 'cor', cor, 'pontos', total, 'vivo', true, 'eu', aluno_id = p_aluno) order by posg)
                           from r where p_aluno is null or posg <= 5), '[]'::jsonb) end,
    'jogadores', case when p_aluno is null then coalesce((select jsonb_agg(jsonb_build_object(
                   'aluno_id', aluno_id, 'pos', pos, 'posg', posg, 'apelido', apelido, 'cor', cor, 'pontos', pontos, 'total', total, 'hist', hist, 'vivo', vivo, 'saiu', saiu, 'extra', extra,
                   'look', (select p.dados->'look' from progresso p where p.aluno_id = r.aluno_id and p.jogo = 'loja')) order by pos) from r), '[]'::jsonb) end)
  from aovivo_salas s where s.id = p_sala
$$;

-- ---------- professor ----------
create or replace function public.professor_aovivo_criar(p_turma uuid, p_jogo text, p_opcao text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); c text; s_id uuid;
begin
  if u is null then raise exception 'precisa_entrar' using errcode = 'P0001'; end if;
  if not exists (select 1 from turmas where id = p_turma and professor_id = u) then raise exception 'turma_nao_encontrada' using errcode = 'P0001'; end if;
  if not ((p_jogo = 'runner' and p_opcao in ('tabuada','somasub')) or (p_jogo = 'snake' and p_opcao in ('misto','regras','contas'))
          or (p_jogo in ('defesa','bomber','space') and coalesce(p_opcao,'') = '') or p_jogo = 'maratona') then
    raise exception 'jogo_invalido' using errcode = 'P0001'; end if;
  -- uma sala aberta por professor: a anterior fecha
  update aovivo_salas set estado = 'fim', fim = now() where professor_id = u and estado <> 'fim';
  loop
    c := lpad((1000 + floor(random() * 9000))::int::text, 4, '0');
    exit when not exists (select 1 from aovivo_salas where codigo = c and estado <> 'fim');
  end loop;
  if p_jogo = 'maratona' then
    insert into aovivo_salas (professor_id, turma_id, codigo, jogo, opcao, semente, etapas, limite)
      values (u, p_turma, c, 'runner', 'tabuada', 1 + floor(random() * 2147483000)::int,
              array['runner:tabuada','snake:misto','defesa','bomber','space'], 180) returning id into s_id;
  else
    insert into aovivo_salas (professor_id, turma_id, codigo, jogo, opcao, semente)
      values (u, p_turma, c, p_jogo, coalesce(p_opcao,''), 1 + floor(random() * 2147483000)::int) returning id into s_id;
  end if;
  return _aovivo_placar(s_id, null);
end $$;

create or replace function public.professor_aovivo_estado(p_sala uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from aovivo_salas where id = p_sala and professor_id = auth.uid()) then raise exception 'sala_nao_encontrada' using errcode = 'P0001'; end if;
  perform _aovivo_arruma(p_sala);
  return _aovivo_placar(p_sala, null);
end $$;

create or replace function public.professor_aovivo_comecar(p_sala uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from aovivo_salas where id = p_sala and professor_id = auth.uid()) then raise exception 'sala_nao_encontrada' using errcode = 'P0001'; end if;
  perform _aovivo_arruma(p_sala);
  if not exists (select 1 from aovivo_jogadores where sala_id = p_sala) then raise exception 'sala_vazia' using errcode = 'P0001'; end if;
  -- começa daqui a 6 segundos: dá tempo de todos os aparelhos verem e contarem 3, 2, 1 juntos
  update aovivo_salas set estado = 'jogando', inicio = now() + interval '6 seconds' where id = p_sala and estado = 'espera';
  update aovivo_jogadores set visto = now() + interval '6 seconds' where sala_id = p_sala;
  return _aovivo_placar(p_sala, null);
end $$;

create or replace function public.professor_aovivo_encerrar(p_sala uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from aovivo_salas where id = p_sala and professor_id = auth.uid()) then raise exception 'sala_nao_encontrada' using errcode = 'P0001'; end if;
  -- na maratona, o jogo da vez conta para a classificação antes de terminar
  perform _aovivo_fecha_etapa(p_sala, true);
  update aovivo_jogadores set vivo = false, saiu = coalesce(saiu, now()) where sala_id = p_sala and vivo;
  update aovivo_salas set estado = 'fim', fim = coalesce(fim, now()) where id = p_sala;
  return _aovivo_placar(p_sala, null);
end $$;

-- ---------- aluno (só da turma da sala) ----------
create or replace function public.aluno_aovivo_entrar(p_token uuid, p_codigo text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare a_id uuid := _aluno_da_sessao(p_token); s aovivo_salas;
begin
  if a_id is null then raise exception 'sessao_expirada' using errcode = 'P0001'; end if;
  select * into s from aovivo_salas where codigo = btrim(coalesce(p_codigo,'')) and estado <> 'fim';
  if not found then raise exception 'sala_nao_encontrada' using errcode = 'P0001'; end if;
  if s.turma_id <> (select turma_id from alunos where id = a_id) then raise exception 'sala_outra_turma' using errcode = 'P0001'; end if;
  perform _aovivo_arruma(s.id);
  select * into s from aovivo_salas where id = s.id;
  if s.estado = 'fim' then raise exception 'sala_nao_encontrada' using errcode = 'P0001'; end if;
  if s.estado = 'jogando' and not exists (select 1 from aovivo_jogadores where sala_id = s.id and aluno_id = a_id) then
    raise exception 'sala_ja_comecou' using errcode = 'P0001'; end if;
  if (select count(*) from aovivo_jogadores where sala_id = s.id) >= 80 then raise exception 'sala_cheia' using errcode = 'P0001'; end if;
  insert into aovivo_jogadores (sala_id, aluno_id) values (s.id, a_id)
    on conflict (sala_id, aluno_id) do update set visto = greatest(aovivo_jogadores.visto, now());
  update alunos set ultimo_acesso = now() where id = a_id;
  return _aovivo_placar(s.id, a_id);
end $$;

-- sinal de vida + pontuação (a cada poucos segundos); devolve o placar
create or replace function public.aluno_aovivo_ping(p_token uuid, p_sala uuid, p_pontos int default 0, p_vivo boolean default true, p_extra jsonb default null)
returns jsonb language plpgsql security definer set search_path = public as $$
declare a_id uuid := _aluno_da_sessao(p_token); s aovivo_salas; seg numeric;
begin
  if a_id is null then raise exception 'sessao_expirada' using errcode = 'P0001'; end if;
  if not exists (select 1 from aovivo_jogadores where sala_id = p_sala and aluno_id = a_id) then raise exception 'fora_da_sala' using errcode = 'P0001'; end if;
  select * into s from aovivo_salas where id = p_sala;
  if s.estado = 'jogando' and now() >= s.inicio then
    seg := extract(epoch from now() - s.inicio);
    update aovivo_jogadores set
        visto  = now(),
        -- pontos só sobem, com um teto bem largo (contra números absurdos)
        pontos = case when vivo then greatest(pontos, least(greatest(coalesce(p_pontos,0),0), (1000 + 800 * seg)::int)) else pontos end,
        vivo   = vivo and coalesce(p_vivo, true),
        saiu   = case when vivo and not coalesce(p_vivo, true) then now() else saiu end,
        -- o que errou: chega uma vez, quando o aluno cai; na maratona vai juntando os erros de cada jogo
        extra  = case when vivo and not coalesce(p_vivo, true) and p_extra is not null and jsonb_typeof(p_extra) = 'object' and octet_length(p_extra::text) <= 8000
                      then p_extra || jsonb_build_object('lista', coalesce(case when jsonb_typeof(extra->'lista') = 'array' then extra->'lista' end, '[]'::jsonb)
                                                                || coalesce(case when jsonb_typeof(p_extra->'lista') = 'array' then p_extra->'lista' end, '[]'::jsonb))
                      else extra end
      where sala_id = p_sala and aluno_id = a_id;
  elsif s.estado <> 'fim' then
    update aovivo_jogadores set visto = greatest(visto, now()) where sala_id = p_sala and aluno_id = a_id;
  end if;
  perform _aovivo_arruma(p_sala);
  return _aovivo_placar(p_sala, a_id);
end $$;

-- sair da sala de espera (antes de começar)
create or replace function public.aluno_aovivo_sair(p_token uuid, p_sala uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
declare a_id uuid := _aluno_da_sessao(p_token);
begin
  if a_id is null then raise exception 'sessao_expirada' using errcode = 'P0001'; end if;
  delete from aovivo_jogadores j using aovivo_salas s where j.sala_id = p_sala and j.aluno_id = a_id and s.id = j.sala_id and s.estado = 'espera';
  return jsonb_build_object('ok', true);
end $$;

-- ---------- quem pode chamar cada função ----------
revoke all on function public._aovivo_arruma(uuid), public._aovivo_placar(uuid, uuid), public._aovivo_fecha_etapa(uuid, boolean) from public, anon, authenticated;
revoke all on function public.professor_aovivo_criar(uuid,text,text), public.professor_aovivo_estado(uuid), public.professor_aovivo_comecar(uuid), public.professor_aovivo_encerrar(uuid) from public, anon;
grant execute on function public.professor_aovivo_criar(uuid,text,text), public.professor_aovivo_estado(uuid), public.professor_aovivo_comecar(uuid), public.professor_aovivo_encerrar(uuid) to authenticated;
revoke all on function public.aluno_aovivo_entrar(uuid,text), public.aluno_aovivo_ping(uuid,uuid,int,boolean,jsonb), public.aluno_aovivo_sair(uuid,uuid) from public;
grant execute on function public.aluno_aovivo_entrar(uuid,text), public.aluno_aovivo_ping(uuid,uuid,int,boolean,jsonb), public.aluno_aovivo_sair(uuid,uuid) to anon, authenticated;
