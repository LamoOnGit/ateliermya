-- ============================================================
-- Cartes cadeaux — L'Atelier Mya  (v3 : cartes par soin, Stripe, QR code)
--
-- Ce script peut être exécuté sur une base neuve OU relancé sur la base
-- existante (v2) : il ajoute ce qui manque sans rien effacer.
-- Supabase > SQL Editor > coller > Run.
--
-- Principe de sécurité :
--   • Le public (clé anon) n'a PLUS AUCUN droit sur les tables. Les cartes
--     sont créées uniquement côté serveur (fonctions Netlify, clé service_role),
--     après vérification du prix dans le catalogue et du paiement Stripe.
--   • Seuls les comptes listés dans la table `admins` (Myriam) peuvent lire,
--     valider ou débiter une carte — même si quelqu'un d'autre réussit à se
--     créer un compte Supabase Auth.
-- ============================================================

create extension if not exists "pgcrypto";

-- ─── Table des cartes ───────────────────────────────────────
create table if not exists gift_cards (
  id                uuid primary key default gen_random_uuid(),
  code              text unique not null,
  amount_cents      integer not null,
  balance_cents     integer not null,
  buyer_name        text,
  buyer_email       text not null,
  recipient_name    text,
  message           text,
  status            text not null default 'active',
  stripe_session_id text unique,
  created_at        timestamptz not null default now(),
  expires_at        timestamptz not null,
  redeemed_at       timestamptz
);

-- Colonnes ajoutées en v3
alter table gift_cards add column if not exists kind                    text not null default 'montant'; -- soin | montant
alter table gift_cards add column if not exists soin_id                 text;   -- ex. head-spa-2 (catalogue)
alter table gift_cards add column if not exists soin_name               text;   -- ex. Rituel Prestige
alter table gift_cards add column if not exists soin_family             text;   -- ex. Head Spa
alter table gift_cards add column if not exists soin_duration           text;   -- ex. 1 h
alter table gift_cards add column if not exists recipient_email         text;
alter table gift_cards add column if not exists send_at                 timestamptz; -- envoi programmé au destinataire
alter table gift_cards add column if not exists public_token            uuid not null default gen_random_uuid();
alter table gift_cards add column if not exists payment_mode            text not null default 'stripe'; -- stripe | simule
alter table gift_cards add column if not exists paid_at                 timestamptz;
alter table gift_cards add column if not exists buyer_email_sent_at     timestamptz;
alter table gift_cards add column if not exists recipient_email_sent_at timestamptz;
alter table gift_cards add column if not exists owner_notified_at       timestamptz;
alter table gift_cards add column if not exists reminder_sent_at        timestamptz;
-- v4 : les cures (5 ou 10 séances) se valident séance par séance
alter table gift_cards add column if not exists sessions_total          integer not null default 1;
alter table gift_cards add column if not exists sessions_left           integer not null default 1;
alter table gift_cards add column if not exists refunded_at             timestamptz;
alter table gift_cards alter column kind set default 'soin'; -- plus de nouvelles cartes « montant »
-- v5 : plusieurs soins sur une même carte. Chaque élément :
--   {id, nom, famille, duree, prix, seances, restant}  (restant = séances encore à faire)
alter table gift_cards add column if not exists items jsonb not null default '[]'::jsonb;
alter table gift_cards drop constraint if exists gift_cards_sessions_check;
alter table gift_cards add constraint gift_cards_sessions_check
  check (sessions_total >= 1 and sessions_left >= 0 and sessions_left <= sessions_total);

-- Statuts : pending (en attente de paiement) | active | used | expired | cancelled
alter table gift_cards alter column status set default 'pending';
alter table gift_cards drop constraint if exists gift_cards_status_check;
alter table gift_cards add constraint gift_cards_status_check
  check (status in ('pending','active','used','expired','cancelled'));
alter table gift_cards drop constraint if exists gift_cards_kind_check;
alter table gift_cards add constraint gift_cards_kind_check check (kind in ('soin','montant'));
alter table gift_cards drop constraint if exists gift_cards_balance_check;
alter table gift_cards add constraint gift_cards_balance_check
  check (balance_cents >= 0 and balance_cents <= amount_cents);

create unique index if not exists idx_gift_cards_public_token on gift_cards (public_token);
create index if not exists idx_gift_cards_code   on gift_cards (code);
create index if not exists idx_gift_cards_status on gift_cards (status);

-- ─── Historique des utilisations ────────────────────────────
create table if not exists gift_card_redemptions (
  id            uuid primary key default gen_random_uuid(),
  gift_card_id  uuid not null references gift_cards(id) on delete cascade,
  amount_cents  integer not null,
  note          text,
  redeemed_by   text,
  redeemed_at   timestamptz not null default now()
);
create index if not exists idx_redemptions_card on gift_card_redemptions (gift_card_id);
alter table gift_card_redemptions add column if not exists item_index integer; -- soin validé (carte multi-soins)
alter table gift_card_redemptions drop constraint if exists gift_card_redemptions_amount_cents_check;
alter table gift_card_redemptions add constraint gift_card_redemptions_amount_cents_check check (amount_cents >= 0);

-- ─── Administratrices ───────────────────────────────────────
create table if not exists admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);

create or replace function is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from admins where user_id = auth.uid());
$$;

-- ─── Petits réglages applicatifs (jeton Instagram rafraîchi par le cron) ──
create table if not exists app_settings (
  key        text primary key,
  value      text not null,
  updated_at timestamptz not null default now()
);

-- ============================================================
-- RLS
-- ============================================================
alter table gift_cards            enable row level security;
alter table gift_card_redemptions enable row level security;
alter table admins                enable row level security;
alter table app_settings          enable row level security;

-- Anciennes règles v2 (trop larges) — supprimées
drop policy if exists "public peut créer une carte cadeau" on gift_cards;
drop policy if exists "mya peut tout lire"                  on gift_cards;
drop policy if exists "mya peut débiter une carte"          on gift_cards;
drop policy if exists "mya peut lire l'historique"          on gift_card_redemptions;
drop policy if exists "mya peut enregistrer un débit"       on gift_card_redemptions;

-- Lecture réservée aux administratrices. Les modifications passent par les
-- fonctions ci-dessous (atomiques), jamais par un UPDATE direct.
drop policy if exists "admin lit les cartes" on gift_cards;
create policy "admin lit les cartes" on gift_cards
  for select to authenticated using (is_admin());

drop policy if exists "admin lit l'historique" on gift_card_redemptions;
create policy "admin lit l'historique" on gift_card_redemptions
  for select to authenticated using (is_admin());

drop policy if exists "admin se voit" on admins;
create policy "admin se voit" on admins
  for select to authenticated using (user_id = auth.uid());
-- app_settings : aucune règle → accessible uniquement avec la clé service_role.

-- ============================================================
-- Fonctions appelées depuis valider.html et admin.html
-- (security definer + vérification is_admin() en première ligne)
-- ============================================================

-- Scan du QR code : valide un soin.
-- • Carte à un seul soin : comme avant (une séance décomptée par scan pour une cure).
-- • Carte à plusieurs soins : Myriam choisit le soin réalisé (p_item = position dans items, à partir de 0).
--   Sans p_item, et s'il reste plusieurs soins, la fonction renvoie reason = 'choose_item'.
drop function if exists redeem_gift_card(text);
create or replace function redeem_gift_card(p_code text, p_item integer default null)
returns json language plpgsql security definer set search_path = public as $$
declare c gift_cards%rowtype; consumed integer; seance integer; it jsonb; idx integer; n integer;
        pending integer[]; last_r gift_card_redemptions%rowtype; prix_c integer; nb integer; reste integer;
begin
  if not is_admin() then raise exception 'not_admin'; end if;

  select * into c from gift_cards where code = upper(trim(p_code)) for update;
  if not found then return json_build_object('ok', false, 'reason', 'not_found'); end if;

  if c.status = 'active' and c.expires_at < now() then
    update gift_cards set status = 'expired' where id = c.id;
    c.status := 'expired';
  end if;

  if c.status <> 'active' then
    return json_build_object('ok', false, 'reason', c.status, 'card', row_to_json(c));
  end if;

  n := jsonb_array_length(c.items);

  if n > 1 then
    -- Soins qui restent à faire
    select array_agg(i - 1) into pending from generate_series(1, n) i where (c.items -> (i - 1) ->> 'restant')::int > 0;
    if p_item is null then
      if coalesce(array_length(pending, 1), 0) = 1 then idx := pending[1];
      else return json_build_object('ok', false, 'reason', 'choose_item', 'card', row_to_json(c)); end if;
    else
      idx := p_item;
    end if;
    if idx < 0 or idx >= n or (c.items -> idx ->> 'restant')::int <= 0 then
      return json_build_object('ok', false, 'reason', 'item_done', 'card', row_to_json(c));
    end if;
    -- Garde-fou : le même soin scanné deux fois en moins de 2 minutes
    select * into last_r from gift_card_redemptions where gift_card_id = c.id order by redeemed_at desc limit 1;
    if found and last_r.item_index = idx and last_r.redeemed_at > now() - interval '2 minutes' then
      return json_build_object('ok', false, 'reason', 'just_redeemed', 'card', row_to_json(c));
    end if;
    it := c.items -> idx;
    prix_c := (it ->> 'prix')::int * 100; nb := (it ->> 'seances')::int; reste := (it ->> 'restant')::int;
    if reste > 1 then consumed := prix_c / nb;                       -- une séance de cure
    else consumed := prix_c - (prix_c / nb) * (nb - 1); end if;     -- dernière séance : le reste du prix
    consumed := least(consumed, c.balance_cents);
    seance := nb - reste + 1;
    update gift_cards
       set items = jsonb_set(items, array[idx::text, 'restant'], to_jsonb(reste - 1)),
           balance_cents = balance_cents - consumed,
           sessions_left = greatest(sessions_left - 1, 0),
           status = case when sessions_left - 1 <= 0 then 'used' else 'active' end,
           redeemed_at = now()
     where id = c.id returning * into c;
    insert into gift_card_redemptions (gift_card_id, amount_cents, note, redeemed_by, item_index)
    values (c.id, consumed,
            (it ->> 'nom') || case when nb > 1 then ' — séance ' || seance || '/' || nb else '' end || ' (QR code)',
            coalesce(auth.jwt() ->> 'email', 'admin'), idx);
    return json_build_object('ok', true, 'card', row_to_json(c), 'consumed_cents', consumed, 'seance', seance, 'item', idx);
  end if;

  -- Carte à un seul soin (ou ancienne carte)
  if c.sessions_total > 1 and c.redeemed_at is not null and c.redeemed_at > now() - interval '2 minutes' then
    return json_build_object('ok', false, 'reason', 'just_redeemed', 'card', row_to_json(c));
  end if;

  if c.sessions_left > 1 then
    consumed := c.amount_cents / c.sessions_total;            -- une séance
  else
    consumed := c.balance_cents;                              -- dernière séance : le reste
  end if;
  seance := c.sessions_total - c.sessions_left + 1;
  update gift_cards
     set balance_cents = balance_cents - consumed,
         sessions_left = sessions_left - 1,
         items = case when jsonb_array_length(items) = 1 then jsonb_set(items, '{0,restant}', to_jsonb(sessions_left - 1)) else items end,
         status = case when sessions_left - 1 = 0 then 'used' else 'active' end,
         redeemed_at = now()
   where id = c.id returning * into c;
  insert into gift_card_redemptions (gift_card_id, amount_cents, note, redeemed_by, item_index)
  values (c.id, consumed,
          case when c.sessions_total > 1 then 'Séance ' || seance || '/' || c.sessions_total || ' (QR code)' else 'Validation par QR code' end,
          coalesce(auth.jwt() ->> 'email', 'admin'), case when jsonb_array_length(c.items) = 1 then 0 end);

  return json_build_object('ok', true, 'card', row_to_json(c), 'consumed_cents', consumed, 'seance', seance);
end $$;

-- Annule une validation faite par erreur (dans les 15 minutes).
create or replace function undo_redemption(p_code text)
returns json language plpgsql security definer set search_path = public as $$
declare c gift_cards%rowtype; r gift_card_redemptions%rowtype;
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  select * into c from gift_cards where code = upper(trim(p_code)) for update;
  if not found then return json_build_object('ok', false, 'reason', 'not_found'); end if;

  select * into r from gift_card_redemptions
   where gift_card_id = c.id order by redeemed_at desc limit 1;
  if not found or r.redeemed_at < now() - interval '15 minutes' then
    return json_build_object('ok', false, 'reason', 'too_late');
  end if;

  delete from gift_card_redemptions where id = r.id;
  update gift_cards
     set balance_cents = least(amount_cents, balance_cents + r.amount_cents),
         sessions_left = least(sessions_total, sessions_left + 1),
         items = case when r.item_index is not null and jsonb_array_length(items) > r.item_index
                      then jsonb_set(items, array[r.item_index::text, 'restant'],
                                     to_jsonb(least((items -> r.item_index ->> 'seances')::int, (items -> r.item_index ->> 'restant')::int + 1)))
                      else items end,
         status = 'active',
         redeemed_at = (select max(redeemed_at) from gift_card_redemptions where gift_card_id = c.id)
   where id = c.id returning * into c;
  return json_build_object('ok', true, 'card', row_to_json(c));
end $$;

-- Débit partiel (anciennes cartes "montant" uniquement — plus vendues), depuis admin.html.
create or replace function debit_gift_card(p_code text, p_amount_cents integer)
returns json language plpgsql security definer set search_path = public as $$
declare c gift_cards%rowtype;
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  if p_amount_cents is null or p_amount_cents <= 0 then
    return json_build_object('ok', false, 'reason', 'bad_amount');
  end if;
  select * into c from gift_cards where code = upper(trim(p_code)) for update;
  if not found then return json_build_object('ok', false, 'reason', 'not_found'); end if;
  if c.status <> 'active' or c.expires_at < now() then
    return json_build_object('ok', false, 'reason', c.status);
  end if;
  if p_amount_cents > c.balance_cents then
    return json_build_object('ok', false, 'reason', 'insufficient', 'card', row_to_json(c));
  end if;
  update gift_cards
     set balance_cents = balance_cents - p_amount_cents,
         status = case when balance_cents - p_amount_cents = 0 then 'used' else 'active' end,
         redeemed_at = now()
   where id = c.id returning * into c;
  insert into gift_card_redemptions (gift_card_id, amount_cents, note, redeemed_by)
  values (c.id, p_amount_cents, 'Débit manuel', coalesce(auth.jwt() ->> 'email', 'admin'));
  return json_build_object('ok', true, 'card', row_to_json(c));
end $$;

-- Annulation (remboursement fait à part dans Stripe).
create or replace function cancel_gift_card(p_code text)
returns json language plpgsql security definer set search_path = public as $$
declare c gift_cards%rowtype;
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  update gift_cards set status = 'cancelled'
   where code = upper(trim(p_code)) and status in ('active','pending')
   returning * into c;
  if not found then return json_build_object('ok', false, 'reason', 'not_cancellable'); end if;
  return json_build_object('ok', true, 'card', row_to_json(c));
end $$;

create or replace function mark_expired_gift_cards() returns void
language sql security definer set search_path = public as $$
  update gift_cards set status = 'expired' where status = 'active' and expires_at < now();
$$;

-- Le public ne peut appeler aucune de ces fonctions.
revoke all on function redeem_gift_card(text, integer)     from public, anon;
revoke all on function undo_redemption(text)               from public, anon;
revoke all on function debit_gift_card(text, integer)      from public, anon;
revoke all on function cancel_gift_card(text)              from public, anon;
revoke all on function mark_expired_gift_cards()           from public, anon;
grant execute on function redeem_gift_card(text, integer)  to authenticated;
grant execute on function undo_redemption(text)            to authenticated;
grant execute on function debit_gift_card(text, integer)   to authenticated;
grant execute on function cancel_gift_card(text)           to authenticated;
grant execute on function is_admin()                       to authenticated;

-- Note : la base de production est passée de la v1 à cette version le 20/12/2026
-- (migration « cartes_cadeaux_v5_conserve_v1 ») en conservant les cartes existantes ;
-- copie de l'ancienne table dans gift_cards_backup_v1. La contrainte
-- gift_card_redemptions_amount_cents_check y est « >= 0 » (un soin peut valoir 0 €
-- si la carte est déjà entièrement débitée).

-- ============================================================
-- À FAIRE UNE FOIS, après avoir créé le compte de Myriam
-- (Authentication > Users > Add user) — remplacer l'email :
--
--   insert into admins (user_id)
--   select id from auth.users where email = 'email-de-myriam@exemple.fr'
--   on conflict do nothing;
--
-- Et dans Authentication > Sign In / Providers : désactiver
-- « Allow new users to sign up ».
-- ============================================================

-- Compte de Myriam : admin automatiquement dès sa création (installé le 21/12/2026).
create or replace function public.grant_admin_myriam() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if lower(new.email) = 'lateliermyaparis@gmail.com' then
    insert into public.admins (user_id) values (new.id) on conflict do nothing;
  end if;
  return new;
end $$;
revoke all on function public.grant_admin_myriam() from public, anon, authenticated;
drop trigger if exists on_auth_user_admin_myriam on auth.users;
create trigger on_auth_user_admin_myriam
  after insert on auth.users
  for each row execute function public.grant_admin_myriam();
