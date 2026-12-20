-- ============================================================
-- Tâche quotidienne des cartes cadeaux (envois programmés, rappels,
-- nettoyage, jeton Instagram) — à exécuter UNE FOIS dans le SQL Editor,
-- APRÈS avoir déployé la fonction gift-card-cron.
-- Le secret partagé est généré dans la base (app_settings.cron_secret) :
-- aucune valeur à recopier. (Installé en production le 20/12/2026.)
-- ============================================================
create extension if not exists pg_cron;
create extension if not exists pg_net;

insert into app_settings (key, value)
values ('cron_secret', encode(gen_random_bytes(32), 'hex'))
on conflict (key) do nothing;

select cron.unschedule('mya-gift-card-cron')
where exists (select 1 from cron.job where jobname = 'mya-gift-card-cron');

-- Tous les jours à 7h15 UTC (8h15 à Paris en hiver, 9h15 en été)
select cron.schedule(
  'mya-gift-card-cron',
  '15 7 * * *',
  $$
  select net.http_post(
    url     := 'https://gsriapmzlbyzmznkssrt.supabase.co/functions/v1/gift-card-cron',
    headers := jsonb_build_object('Content-Type', 'application/json',
                 'x-cron-secret', (select value from public.app_settings where key = 'cron_secret')),
    body    := '{}'::jsonb
  );
  $$
);
