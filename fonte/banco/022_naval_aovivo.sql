-- Bip Batalha Naval no Desafio ao vivo: libera o jogo "naval" nas salas (sem opção de contas: o tiro é um par ordenado do plano cartesiano).
-- A Olimpíada não precisa de mudança aqui (as provas correm pelo tempo real). Pode rodar de novo sem problema.
alter table public.aovivo_salas drop constraint if exists aovivo_salas_jogo_check;
alter table public.aovivo_salas add constraint aovivo_salas_jogo_check
  check (jogo in ('runner','snake','defesa','bomber','space','correnteza','corrida','arena','cabo','fortaleza','olimpiada','voo','penalti','bomba','duelo','zombies','naval'));

create or replace function public.professor_aovivo_criar(p_turma uuid, p_jogo text, p_opcao text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); c text; s_id uuid;
begin
  if u is null then raise exception 'precisa_entrar' using errcode = 'P0001'; end if;
  if not exists (select 1 from turmas where id = p_turma and professor_id = u) then raise exception 'turma_nao_encontrada' using errcode = 'P0001'; end if;
  if not ((p_jogo = 'runner' and p_opcao in ('tabuada','somasub')) or (p_jogo = 'snake' and p_opcao in ('misto','regras','contas'))
          or (p_jogo in ('defesa','bomber','space','naval') and coalesce(p_opcao,'') = '') or p_jogo = 'maratona'
          or (p_jogo in ('correnteza','corrida','arena','cabo','fortaleza','olimpiada','voo','penalti','bomba','duelo','zombies') and p_opcao in ('tabuada','somasub','misto'))) then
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
              array['runner:tabuada','snake:misto','defesa','bomber','space','zombies:misto'], 180) returning id into s_id;
  else
    insert into aovivo_salas (professor_id, turma_id, codigo, jogo, opcao, semente)
      values (u, p_turma, c, p_jogo, coalesce(p_opcao,''), 1 + floor(random() * 2147483000)::int) returning id into s_id;
  end if;
  return _aovivo_placar(s_id, null);
end $$;

revoke all on function public.professor_aovivo_criar(uuid, text, text) from public, anon;
grant execute on function public.professor_aovivo_criar(uuid, text, text) to authenticated;
