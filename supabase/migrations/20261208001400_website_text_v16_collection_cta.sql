-- Obelisk Books — 0014: website text v1.6 (8 Dec 2026, client) — collection button without "and save".
-- The set price now sits next to the button and the saving line below it, so the button text is shortened. Key unchanged.
update public.text_translations t set value = v.value, updated_at = now()
from (values
  ('en', 'Buy the complete collection'),
  ('fr', 'Achetez la collection complète'),
  ('de', 'Komplette Kollektion kaufen'),
  ('it', 'Acquista la collezione completa'),
  ('pt-BR', 'Compre a coleção completa'),
  ('es', 'Compra la colección completa')
) v(lang, value)
where t.key = 'collection.cta' and t.lang = v.lang;
