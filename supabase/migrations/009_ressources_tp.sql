-- Résonance — migration 009 (29/11/2026) : vidéos de secours des TP, ouvertes par l'enseignant à une heure choisie.
-- Suppose les migrations 004 (ma_classe) et 005 (mes_classes_prof) collées.
-- À coller une fois dans Supabase : SQL Editor → New query → Run. Peut être relancée sans dommage.
--
-- BESOIN (M. Van Hoorde, 29/11/2026)
--   L'outil « Pointage vidéo » propose une vidéo de secours par TP (TP11 plongeon, TP12 chute parabolique), pour
--   les groupes dont la vidéo a échoué. Elle ne doit pas être là dès le début de la séance : l'enseignant règle,
--   dans le Tableau de bord, l'heure à partir de laquelle elle devient disponible pour une classe.
--
-- ARBITRAGES
--   · Une ligne par classe et par ressource : l'heure d'ouverture. Pas de ligne = vidéo fermée. Fermer = effacer.
--   · L'enseignant règle les ressources de SES classes (mes_classes_prof()) ; l'élève lit celles de sa classe.
--   · Verrou pédagogique, pas de sécurité : le dépôt est public, le fichier vidéo reste téléchargeable par
--     son adresse. Le but est que la vidéo n'apparaisse pas dans l'outil avant l'heure.
--
-- RGPD : aucune donnée d'élève. Fin d'année : delete from public.ressources_tp;

create table if not exists public.ressources_tp (
  classe    text not null check (char_length(classe) between 1 and 80),
  ressource text not null check (ressource in ('tp11-video', 'tp12-video')),
  ouverte_a timestamptz not null,
  prof      uuid not null default auth.uid() references public.profils on delete cascade,
  maj_le    timestamptz not null default now(),
  primary key (classe, ressource)
);
alter table public.ressources_tp enable row level security;

drop policy if exists "ressource : prof lit ses classes" on public.ressources_tp;
create policy "ressource : prof lit ses classes" on public.ressources_tp for select to authenticated
  using (public.est_prof() and classe in (select public.mes_classes_prof()));
drop policy if exists "ressource : prof programme ses classes" on public.ressources_tp;
create policy "ressource : prof programme ses classes" on public.ressources_tp for insert to authenticated
  with check (public.est_prof() and prof = auth.uid() and classe in (select public.mes_classes_prof()));
drop policy if exists "ressource : prof modifie ses classes" on public.ressources_tp;
create policy "ressource : prof modifie ses classes" on public.ressources_tp for update to authenticated
  using (public.est_prof() and classe in (select public.mes_classes_prof()))
  with check (public.est_prof() and classe in (select public.mes_classes_prof()));
drop policy if exists "ressource : prof ferme ses classes" on public.ressources_tp;
create policy "ressource : prof ferme ses classes" on public.ressources_tp for delete to authenticated
  using (public.est_prof() and classe in (select public.mes_classes_prof()));
drop policy if exists "ressource : élève lit celles de sa classe" on public.ressources_tp;
create policy "ressource : élève lit celles de sa classe" on public.ressources_tp for select to authenticated
  using (classe = public.ma_classe());

revoke all on table public.ressources_tp from anon, authenticated;
grant select, delete on table public.ressources_tp to authenticated;
grant insert (classe, ressource, ouverte_a, maj_le) on table public.ressources_tp to authenticated;
grant update (classe, ressource, ouverte_a, maj_le) on table public.ressources_tp to authenticated;

-- Séances de M. Van Hoorde (demande du 29/11/2026) : TP11 le mercredi 2 décembre, TP12 le mercredi 9 décembre,
-- séance de 8 h 15 à 9 h 55 ; vidéo de secours disponible à partir de 8 h 45. Modifiable ensuite dans le
-- Tableau de bord. Ne remplace pas une heure déjà réglée.
insert into public.ressources_tp (classe, ressource, ouverte_a, prof)
select 'B1_T_3_PH-CH_VANHOORDE', r.ressource, r.ouverte_a, g.compte
from public.gestionnaires g
cross join (values ('tp11-video', timestamptz '2026-12-02 08:45 Europe/Paris'),
                   ('tp12-video', timestamptz '2026-12-09 08:45 Europe/Paris')) as r(ressource, ouverte_a)
on conflict (classe, ressource) do nothing;
