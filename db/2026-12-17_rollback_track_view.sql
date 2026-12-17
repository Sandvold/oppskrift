-- Rollback: opprinnelige versjoner før "unike besøkende per dag" (17.12.2026)
CREATE OR REPLACE FUNCTION public.oppskrift_track_view(p_path text, p_source text DEFAULT 'direct'::text)
 RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public', 'pg_temp'
AS $function$
declare
  v_path text;
  v_src text;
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
  values ((now() at time zone 'Europe/Oslo')::date, v_path, v_src, 1)
  on conflict (day, path, source)
  do update set views = public.oppskrift_views.views + 1;
end;
$function$;
-- oppskrift_get_stats: hent forrige versjon fra git-historikken (denne filen) eller ta bort nøklene uniques_* fra den nye.
