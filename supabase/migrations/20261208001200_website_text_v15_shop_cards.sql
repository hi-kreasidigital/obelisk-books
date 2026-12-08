-- Obelisk Books — 0012: website text v1.5 (8 Dec 2026) — shop cards + filter panel revision.
-- Three new texts (section 29), added with their translations in one migration so no language site drops out of the build.
with k(key, note, sort) as (values
  ('filter.cover', 'Filter group: paperback / hardcover', 664),
  ('filter.reset', 'Small link next to each filter group heading', 665),
  ('product.pages_count', 'Shop cards: number of pages', 666)
), v(key, lang, value) as (values
  ('filter.cover', 'en', 'Book cover'),
  ('filter.reset', 'en', 'Reset'),
  ('product.pages_count', 'en', '{count} pages')
), ins as (
  insert into public.text_keys (key, section_no, section_title, note, placeholders, sort)
  select k.key, 29, 'Public site — Phase 3 additions (v1.4)', k.note, public.text_placeholders(v.value), k.sort
  from k join v on v.key = k.key and v.lang = 'en'
  on conflict (key) do nothing
  returning key
)
insert into public.text_translations (key, lang, value)
select v.key, v.lang, v.value from v join ins using (key)
on conflict (key, lang) do nothing;

-- Translations (after English, so the placeholder check can compare against it).
insert into public.text_translations (key, lang, value) values
  ('filter.cover', 'fr', 'Couverture'), ('filter.cover', 'de', 'Einband'), ('filter.cover', 'it', 'Copertina'),
  ('filter.cover', 'pt-BR', 'Capa'), ('filter.cover', 'es', 'Tapa'),
  ('filter.reset', 'fr', 'Réinitialiser'), ('filter.reset', 'de', 'Zurücksetzen'), ('filter.reset', 'it', 'Reimposta'),
  ('filter.reset', 'pt-BR', 'Limpar'), ('filter.reset', 'es', 'Restablecer'),
  ('product.pages_count', 'fr', '{count} pages'), ('product.pages_count', 'de', '{count} Seiten'), ('product.pages_count', 'it', '{count} pagine'),
  ('product.pages_count', 'pt-BR', '{count} páginas'), ('product.pages_count', 'es', '{count} páginas')
on conflict (key, lang) do nothing;
