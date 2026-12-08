-- Print formats: spine thickness (depth) in mm, shown as W × H × D on the site (client, 8 Dec 2026).
alter table public.formats add column if not exists thickness_mm numeric(5,1);
comment on column public.formats.thickness_mm is 'Spine thickness in mm (print formats).';
