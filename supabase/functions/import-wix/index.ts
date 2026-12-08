// TEMPORARY one-off importer (8 Dec 2026): reads product data from the old Wix store and copies cover images
// into the `covers` bucket; mode `crop` re-cuts author photos (author photos, 8 Dec 2026). Called from SQL via pg_net with a one-time token (public.import_token_check, service role only); delete after the import.
import { createClient } from 'npm:@supabase/supabase-js@2';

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
  if (body.mode === 'crop') {
    // Author photos: cut the orange ring Wix baked into the image (box = x, y, side), round on the site surface colour, 400 px.
    const { Image } = await import('https://deno.land/x/imagescript@1.3.0/mod.ts');
    const out = [];
    for (const it of body.items ?? []) {
      try {
        const r = await fetch(it.url);
        const img = await Image.decode(new Uint8Array(await r.arrayBuffer()));
        const [x, y, side] = it.box;
        const c = img.crop(x, y, side, side).resize(400, 400).cropCircle(false, 0.01);
        const bg = new Image(400, 400).fill(0xF5F5F3FF).composite(c, 0, 0);
        const buf = await bg.encode(1);
        const { error } = await sb.storage.from('media').upload(it.path, buf, { contentType: 'image/png', upsert: true });
        out.push({ path: it.path, bytes: buf.length, error: error?.message ?? null });
      } catch (e) { out.push({ path: it.path, error: String(e) }); }
    }
    return json(out);
  }
  return json({ error: 'bad_mode' }, 400);
});
