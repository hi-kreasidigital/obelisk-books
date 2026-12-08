# Wix import (8 Dec 2026)

One-off import of the books, ebooks, collections and authors from the old Wix store (obeliskbooks.com).

- `data.py` — book, format, author and collection data read from the Wix product, author and series pages (ISBN, prices, pages, sizes, dates, categories, images).
- `en.py` — English descriptions, bios and intros; `tr_<lang>.py` — translations (fr, de, it, pt = pt-BR, es).
- `gen.py` — builds the SQL: `python3 gen.py base > 01_base.sql`, `python3 gen.py tr <lang> > NN_tr_<lang>.sql`.
- Covers, back covers and author photos were copied from static.wixstatic.com into the `covers` and `media` buckets by the temporary Edge Function `import-wix` (removed after the import).
- IDs are deterministic (uuid5), so re-running the SQL is safe (`on conflict do nothing` / translations are upserted).
- USD prices: EUR + 10 %, rounded up to .99 — to be confirmed by the client.

## Status (8 Dec 2026)
- Base data, EN and FR translations: generated with `gen.py` (01_base.sql, 02_tr_en.sql, 03_tr_fr.sql).
- DE, IT, PT-BR and ES translations were written straight to the database (joined on the EN rows), so there are no tr_*.py files for them. The database is the source of truth.
- Cleanup done: `public.import_token_check`, `private.import_tokens` and `private.wix_scan` dropped. The `import-wix` edge function can no longer authenticate; delete it in the Supabase dashboard (Edge Functions → import-wix → Delete).
