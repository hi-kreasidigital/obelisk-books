// TEMPORARY one-off importer (8 Dec 2026): reads product data from the old Wix store and copies cover images
// into the `covers` bucket. Called from SQL via pg_net with a one-time token (public.import_token_check, service role only); delete after the import.
import { createClient } from 'npm:@supabase/supabase-js@2';
import postgres from 'npm:postgres@3';

const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json' } });
const WIX = 'https://www.obeliskbooks.com/product-page/';

function findProduct(o: any, depth = 0): any {
  if (!o || typeof o !== 'object' || depth > 40) return null;
  if (!Array.isArray(o) && typeof o.name === 'string' && Array.isArray(o.media) && ('description' in o) && ('price' in o || 'formattedPrice' in o)) return o;
  for (const v of Object.values(o)) { const r = findProduct(v, depth + 1); if (r) return r; }
  return null;
}

async function scan(slug: string) {
  const res = await fetch(WIX + slug, { headers: { 'user-agent': 'Mozilla/5.0 (Obelisk import)' } });
  const html = await res.text();
  const ld = [...html.matchAll(/<script type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)].map((m) => { try { return JSON.parse(m[1]); } catch { return null; } }).filter(Boolean);
  const w = html.match(/<script type="application\/json" id="wix-warmup-data"[^>]*>([\s\S]*?)<\/script>/);
  let p: any = null;
  if (w) { try { p = findProduct(JSON.parse(w[1])); } catch { /* */ } }
  const product = p ? {
    name: p.name, description: p.description, sku: p.sku, price: p.price, comparePrice: p.comparePrice, formattedPrice: p.formattedPrice,
    weight: p.weight, ribbon: p.ribbon, isInStock: p.isInStock, inventory: p.inventory, productType: p.productType,
    additionalInfo: p.additionalInfo ?? p.additionalInfoSections ?? p.infoSections,
    media: (p.media ?? []).map((m: any) => ({ url: m.fullUrl ?? m.url, w: m.width, h: m.height, title: m.title, type: m.mediaType })),
    options: p.options ?? p.productOptions, customTextFields: p.customTextFields, brand: p.brand, seo: p.seoSettings ?? p.seoData,
  } : null;
  return { slug, status: res.status, ld, product, warmup: !!w, len: html.length };
}

async function page(url: string) {
  const res = await fetch(url, { headers: { 'user-agent': 'Mozilla/5.0 (Obelisk import)' } });
  const html = await res.text();
  const strip = (h: string) => h.replace(/<br\s*\/?>/g, '\n').replace(/<\/(p|h[1-6]|li)>/g, '\n').replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/\n{3,}/g, '\n\n').trim();
  const blocks = [...html.matchAll(/data-testid="richTextElement"[^>]*>([\s\S]*?)<\/div>/g)].map((m) => strip(m[1])).filter(Boolean);
  const products = [...new Set([...html.matchAll(/product-page\/([a-z0-9-]+)/g)].map((m) => m[1]))];
  const images = [...new Set([...html.matchAll(/https:\/\/static\.wixstatic\.com\/media\/([^/"?]+~mv2\.(?:png|jpe?g|webp))/g)].map((m) => m[1]))];
  return { url, status: res.status, blocks, products, images };
}

Deno.serve(async (req) => {
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
  const { data: tok } = await sb.rpc('import_token_check', { t: req.headers.get('x-import-token') ?? '' });
  if (tok !== true) return json({ error: 'unauthorized' }, 401);
  const body = await req.json().catch(() => ({}));
  if (body.mode === 'scan') {
    const out = [];
    for (const s of body.slugs ?? []) { try { out.push(await scan(s)); } catch (e) { out.push({ slug: s, error: String(e) }); } }
    return json(out);
  }
  if (body.mode === 'page') {
    const out = [];
    for (const u of body.urls ?? []) { try { out.push(await page(u)); } catch (e) { out.push({ url: u, error: String(e) }); } }
    return json(out);
  }
  if (body.mode === 'sqlfile') {
    // Runs an import SQL file committed under scripts/wix-import/ in the repo (read with the publish token).
    const path = String(body.path ?? '');
    if (!/^scripts\/wix-import\/[a-z0-9_.-]+\.sql$/.test(path)) return json({ error: 'bad_path' }, 400);
    const r = await fetch(`https://api.github.com/repos/hi-kreasidigital/obelisk-books/contents/${path}?ref=main`, {
      headers: { Authorization: `Bearer ${Deno.env.get('GITHUB_PUBLISH_TOKEN')}`, Accept: 'application/vnd.github.raw', 'User-Agent': 'obelisk-import' } });
    if (!r.ok) return json({ error: 'github', status: r.status });
    const text = await r.text();
    const db = postgres(Deno.env.get('SUPABASE_DB_URL')!, { max: 1 });
    try { await db.begin((tx) => tx.unsafe(text)); return json({ ok: true, path, bytes: text.length }); }
    catch (e) { return json({ ok: false, error: String(e) }); }
    finally { await db.end(); }
  }
  if (body.mode === 'covers') {
    const out = [];
    for (const it of body.items ?? []) {
      try {
        const r = await fetch(it.url);
        const buf = new Uint8Array(await r.arrayBuffer());
        const type = r.headers.get('content-type') ?? 'image/jpeg';
        const { error } = await sb.storage.from(it.bucket ?? 'covers').upload(it.path, buf, { contentType: type, upsert: true });
        out.push({ path: it.path, bytes: buf.length, type, error: error?.message ?? null });
      } catch (e) { out.push({ path: it.path, error: String(e) }); }
    }
    return json(out);
  }
  return json({ error: 'bad_mode' }, 400);
});
