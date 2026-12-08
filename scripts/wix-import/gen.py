# Builds the import SQL. Usage: python3 gen.py base > base.sql  |  python3 gen.py tr fr de ... > tr.sql
import sys, json, importlib
from data import *
import en

def q(v):
    if v is None: return 'null'
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, (int, float)): return str(v)
    return "'" + str(v).replace("'", "''") + "'"

def media_id(path): return uid('media:' + path)
def cover_path(b, im): return f"{b['id']}/wix-{im['u'].split('/')[-1].replace('~mv2', '')}"
def mime(u): return 'image/png' if u.endswith('.png') else 'image/jpeg'

def base():
    out = []
    # media
    rows = []
    for b in BOOKS:
        for i, im in enumerate(b['imgs']):
            p = cover_path(b, im)
            alt = {'en': f"{'Cover' if i == 0 else 'Image'} of {b['title']}"}
            rows.append(f"({q(media_id(p))},'covers',{q(p)},{q(mime(im['u']))},{im['w']},{im['h']},{q(json.dumps(alt))}::jsonb)")
    for k, a in AUTHORS.items():
        p = f"authors/wix-{k}-{a['photo'].replace('~mv2', '')}"
        a['media'] = media_id(p)
        rows.append(f"({q(a['media'])},'media',{q(p)},{q(mime(a['photo']))},null,null,{q(json.dumps({'en': 'Portrait of ' + a['name']}))}::jsonb)")
    out.append("insert into media (id,bucket,path,mime,width,height,alt) values\n" + ",\n".join(rows) + "\non conflict (bucket,path) do nothing;")
    # authors
    out.append("insert into authors (id,name,sort_name,photo_media_id,website_url,status,wix_slug) values\n" + ",\n".join(
        f"({q(a['id'])},{q(a['name'])},{q(a['sort'])},{q(a['media'])},{q(a.get('web'))},'published',{q('https://www.obeliskbooks.com/' + k)})" for k, a in AUTHORS.items()) + "\non conflict (id) do nothing;")
    # collections
    out.append("insert into collections (id,sort,status,wix_slug) values\n" + ",\n".join(
        f"({q(c['id'])},{c['sort']},'published',{q(c['wix'])})" for c in COLLECTIONS.values()) + "\non conflict (id) do nothing;")
    # books
    out.append("insert into books (id,internal_title,text_language,publisher,collection_id,collection_position,cover_media_id,status,featured,wix_slugs) values\n" + ",\n".join(
        f"({q(b['id'])},{q(b['title'])},'en','Obelisk Books',{q(COLLECTIONS[b['col']]['id'] if b.get('col') else None)},{q(b.get('pos'))},{q(media_id(cover_path(b, b['imgs'][0])))},'published',false,array[{','.join(q(w) for w in b['wix'])}])" for b in BOOKS) + "\non conflict (id) do nothing;")
    # formats
    rows = []
    for b in BOOKS:
        for i, f in enumerate(b['formats']):
            w, h = f.get('size') or (None, None)
            rows.append(f"({q(uid('format:' + b['slug'] + ':' + f['type']))},{q(b['id'])},{q(f['type'])},{q(f.get('isbn'))},{int(round(f['eur'] * 100))},{usd(f['eur'])},{q('preorder' if b.get('preorder') else 'available')},{q(b['date'])},{q(f.get('pages'))},{q(w)},{q(h)},{q(f.get('g'))},{i + 1})")
    out.append("insert into formats (id,book_id,type,isbn13,price_eur_cents,price_usd_cents,availability,release_date,pages,width_mm,height_mm,weight_g,sort) values\n" + ",\n".join(rows) + "\non conflict (id) do nothing;")
    out.append("insert into book_contributors (book_id,author_id,role,position) values\n" + ",\n".join(
        f"({q(b['id'])},{q(AUTHORS[b['author']]['id'])},'author',1)" for b in BOOKS) + "\non conflict do nothing;")
    out.append("insert into book_categories (book_id,category_id) values\n" + ",\n".join(
        f"({q(b['id'])},{q(CATS[c])})" for b in BOOKS for c in b['cats']) + "\non conflict do nothing;")
    out.append("insert into book_gallery (book_id,media_id,position) values\n" + ",\n".join(
        f"({q(b['id'])},{q(media_id(cover_path(b, im)))},{i})" for b in BOOKS for i, im in enumerate(b['imgs'][1:], 1)) + "\non conflict do nothing;")
    return "\n".join(out)

def tr(lang):
    code = {'pt': 'pt-BR'}.get(lang, lang)
    m = en if lang == 'en' else importlib.import_module('tr_' + lang)
    out = []
    rows = []
    for b in BOOKS:
        t = m.BOOK[b['slug']]
        sub = b['sub'] if lang == 'en' else t['sub']
        isbn = next((f.get('isbn') for f in b['formats'] if f.get('isbn')), None)
        a = AUTHORS[b['author']]['name']
        h2 = f"{b['title']} | {isbn}" if isbn else b['title']
        h3 = f"{b['sub']} | {a}" if b['sub'] else a
        rows.append(f"({q(b['id'])},{q(code)},{q(b['slug'])},{q(b['title'])},{q(sub)},{q(t['desc'])},{q(b['title'] + ' | Obelisk Books')},{q(t['seo'])},{q(h2)},{q(h3)},true)")
    out.append("insert into book_translations (book_id,lang,slug,title,subtitle,description,seo_title,seo_description,heading_h2,heading_h3,complete) values\n" + ",\n".join(rows) +
               "\non conflict (book_id,lang) do update set slug=excluded.slug,title=excluded.title,subtitle=excluded.subtitle,description=excluded.description,seo_title=excluded.seo_title,seo_description=excluded.seo_description,heading_h2=excluded.heading_h2,heading_h3=excluded.heading_h3,complete=true;")
    rows = []
    for k, a in AUTHORS.items():
        t = m.AUTHOR[k]
        rows.append(f"({q(a['id'])},{q(code)},{q(k)},{q(t['bio'])},{q(a['name'] + ' | Obelisk Books')},{q(t['seo'])},true)")
    out.append("insert into author_translations (author_id,lang,slug,bio,seo_title,seo_description,complete) values\n" + ",\n".join(rows) +
               "\non conflict (author_id,lang) do update set slug=excluded.slug,bio=excluded.bio,seo_title=excluded.seo_title,seo_description=excluded.seo_description,complete=true;")
    rows = []
    for k, c in COLLECTIONS.items():
        t = m.COLLECTION[k]
        name = c['name'] if lang == 'en' else t['name']
        slug = k if lang == 'en' else t['slug']
        rows.append(f"({q(c['id'])},{q(code)},{q(slug)},{q(name)},{q(t['intro'])},{q(name + ' | Obelisk Books')},{q(t['seo'])},true)")
    out.append("insert into collection_translations (collection_id,lang,slug,name,intro,seo_title,seo_description,complete) values\n" + ",\n".join(rows) +
               "\non conflict (collection_id,lang) do update set slug=excluded.slug,name=excluded.name,intro=excluded.intro,seo_title=excluded.seo_title,seo_description=excluded.seo_description,complete=true;")
    return "\n".join(out)

if __name__ == '__main__':
    if sys.argv[1] == 'base': print(base())
    else: print("\n".join(tr(l) for l in sys.argv[2:]))
