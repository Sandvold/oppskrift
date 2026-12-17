-- Unike besøkende per dag uten cookies: hash av (dagssalt + IP + User-Agent). IP lagres aldri.
-- Rå hasher slettes etter 2 dager; kun aggregerte tall beholdes.
create table if not exists public.oppskrift_daily_salt (day date primary key, salt text not null);
create table if not exists public.oppskrift_visitors (day date not null, h text not null, primary key (day, h));
create table if not exists public.oppskrift_visitor_paths (day date not null, path text not null, h text not null, primary key (day, path, h));
create table if not exists public.oppskrift_uniques_day (day date primary key, uniques integer not null default 0);
create table if not exists public.oppskrift_uniques_path (day date not null, path text not null, uniques integer not null default 0, primary key (day, path));
alter table public.oppskrift_daily_salt enable row level security;
alter table public.oppskrift_visitors enable row level security;
alter table public.oppskrift_visitor_paths enable row level security;
alter table public.oppskrift_uniques_day enable row level security;
alter table public.oppskrift_uniques_path enable row level security;
revoke all on public.oppskrift_daily_salt, public.oppskrift_visitors, public.oppskrift_visitor_paths, public.oppskrift_uniques_day, public.oppskrift_uniques_path from anon, authenticated;

CREATE OR REPLACE FUNCTION public.oppskrift_track_view(p_path text, p_source text DEFAULT 'direct'::text)
 RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public', 'pg_temp'
AS $function$
declare
  v_path text;
  v_src text;
  v_day date := (now() at time zone 'Europe/Oslo')::date;
  v_hdr json;
  v_ip text;
  v_ua text;
  v_salt text;
  v_h text;
  v_n int;
begin
  if p_path is null or p_path !~ '^/[a-zA-Z0-9/._-]{0,179}$' then
    return;
  end if;
  v_path := p_path;
  v_src := lower(coalesce(nullif(trim(p_source), ''), 'direct'));
  if v_src not in ('google', 'pinterest', 'bing', 'duckduckgo', 'facebook', 'instagram', 'reddit', 'internal', 'direct', 'other') then
    v_src := 'other';
  end if;

  insert into public.oppskrift_views (day, path, source, views)
  values (v_day, v_path, v_src, 1)
  on conflict (day, path, source)
  do update set views = public.oppskrift_views.views + 1;

  -- unike (best effort: feil her skal aldri hindre visningstellingen)
  begin
    v_hdr := nullif(current_setting('request.headers', true), '')::json;
    v_ip := trim(split_part(coalesce(v_hdr->>'cf-connecting-ip', v_hdr->>'x-forwarded-for', ''), ',', 1));
    v_ua := coalesce(v_hdr->>'user-agent', '');
    if v_ip <> '' then
      insert into public.oppskrift_daily_salt (day, salt) values (v_day, gen_random_uuid()::text || gen_random_uuid()::text)
        on conflict (day) do nothing;
      select salt into v_salt from public.oppskrift_daily_salt where day = v_day;
      v_h := encode(sha256(convert_to(v_salt || '|' || v_ip || '|' || v_ua, 'UTF8')), 'hex');

      insert into public.oppskrift_visitors (day, h) values (v_day, v_h) on conflict do nothing;
      get diagnostics v_n = row_count;
      if v_n = 1 then
        insert into public.oppskrift_uniques_day (day, uniques) values (v_day, 1)
          on conflict (day) do update set uniques = public.oppskrift_uniques_day.uniques + 1;
      end if;

      insert into public.oppskrift_visitor_paths (day, path, h) values (v_day, v_path, v_h) on conflict do nothing;
      get diagnostics v_n = row_count;
      if v_n = 1 then
        insert into public.oppskrift_uniques_path (day, path, uniques) values (v_day, v_path, 1)
          on conflict (day, path) do update set uniques = public.oppskrift_uniques_path.uniques + 1;
      end if;

      delete from public.oppskrift_visitors where day < v_day - 1;
      delete from public.oppskrift_visitor_paths where day < v_day - 1;
      delete from public.oppskrift_daily_salt where day < v_day - 1;
    end if;
  exception when others then
    null;
  end;
end;
$function$;
