-- =====================================================================
-- Mundo do Bip · 018: Fundamental 1 (contas mais fáceis por turma)
-- O professor liga "Fundamental 1" na turma; os jogos de contas e os desafios ao vivo
-- dessa turma passam a usar tabuadas do 2, 3, 4, 5 e 10 e somas/subtrações pequenas.
-- Pode rodar de novo sem problema.
-- =====================================================================
alter table public.turmas add column if not exists fund1 boolean not null default false;

create or replace function public.professor_fund1(p_turma uuid, p_on boolean) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r turmas;
begin
  update turmas set fund1 = coalesce(p_on, false) where id = p_turma and professor_id = auth.uid() returning * into r;
  if not found then raise exception 'turma_nao_encontrada' using errcode = 'P0001'; end if;
  return jsonb_build_object('ok', true, 'fund1', r.fund1);
end $$;
revoke all on function public.professor_fund1(uuid, boolean) from public, anon;
grant execute on function public.professor_fund1(uuid, boolean) to authenticated;

create or replace function public.professor_turmas() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'nome', t.nome, 'codigo', t.codigo, 'ativa', t.ativa, 'criado_em', t.criado_em,
          'aberta', t.aberta, 'aberta_em', t.aberta_em, 'foco', t.foco, 'foco_em', t.foco_em, 'fund1', t.fund1,
          'alunos', (select count(*) from alunos a where a.turma_id = t.id)) order by t.criado_em desc), '[]'::jsonb)
  from turmas t where t.professor_id = auth.uid()
$$;

-- o aluno recebe "fund1" junto com os dados da turma (ao entrar, ao se cadastrar e ao sincronizar)
create or replace function public._resposta_aluno(p_aluno uuid, p_token uuid) returns jsonb
language sql stable set search_path = public as $$
  select jsonb_build_object(
    'token', p_token, 'aluno_id', a.id, 'apelido', a.apelido, 'cor', a.cor,
    'turma', jsonb_build_object('nome', t.nome, 'codigo', t.codigo, 'aberta', t.aberta, 'foco', t.foco, 'foco_em', t.foco_em, 'fund1', t.fund1),
    'progresso', coalesce((select jsonb_object_agg(p.jogo, p.dados) from progresso p where p.aluno_id = a.id), '{}'::jsonb))
  from alunos a join turmas t on t.id = a.turma_id where a.id = p_aluno
$$;

-- a sala ao vivo também conta se a turma está no Fundamental 1
create or replace function public._aovivo_placar(p_sala uuid, p_aluno uuid) returns jsonb
language sql stable set search_path = public as $$
  with r as (
    select j.*, a.apelido, a.cor,
           row_number() over (order by j.pontos desc, (j.saiu is null) desc, j.saiu desc nulls first, j.entrou) as pos,
           row_number() over (order by j.total desc, j.pontos desc, j.entrou) as posg
      from aovivo_jogadores j join alunos a on a.id = j.aluno_id where j.sala_id = p_sala)
  select jsonb_build_object(
    'id', s.id, 'codigo', s.codigo, 'jogo', s.jogo, 'opcao', s.opcao, 'semente', s.semente, 'estado', s.estado,
    'fund1', coalesce((select t.fund1 from turmas t where t.id = s.turma_id), false),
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
