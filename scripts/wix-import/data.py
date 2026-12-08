# Wix → Supabase import (8 Dec 2026). English source data, read from the Wix product, author and series pages.
import uuid, math
NS = uuid.UUID('6f1b8a52-6a7e-4c4e-9d0a-0b1e15c0ffee')
uid = lambda k: str(uuid.uuid5(NS, k))
W = 'https://static.wixstatic.com/media/'

def usd(eur):  # EUR + 10 %, rounded up to .99 (client to confirm)
    return int(round((math.ceil(eur * 1.1) - 0.01) * 100))

CATS = {'spirituality': 'd8a71a93-edfd-4bd9-b2cf-d5121e15b5e0', 'awareness': 'f8b5e3f3-7d27-4ad8-88fe-cb8e345bf3a1',
        'science': 'de58c2b3-3097-4ed2-8b73-417532c21e15'}

AUTHORS = {
  'suzanne-ward': dict(name='Suzanne Ward', sort='Ward, Suzanne', photo='27a80e_0881be483de04883b478d3fa11d3bcf1~mv2.png'),
  'thea-terlouw': dict(name='Thea Terlouw', sort='Terlouw, Thea', photo='27a80e_14f68bcc0256419aa418f33de5b4ca29~mv2.png'),
  'marcel-messing': dict(name='Marcel Messing', sort='Messing, Marcel', photo='27a80e_b24ecc013eef413488832e048974a3b9~mv2.png'),
  'karsten-van-asdonk': dict(name='Karsten van Asdonk', sort='Asdonk, Karsten van', photo='27a80e_f4d359b3b3cb4c609549555eb5e47059~mv2.png', web='https://energyabundance.nl/'),
  'bert-weteringe': dict(name='Bert Weteringe', sort='Weteringe, Bert', photo='27a80e_d81f9f572913461f83c04f37eaf5235d~mv2.png'),
  'frank-stadermann': dict(name='Frank Stadermann', sort='Stadermann, Frank', photo='27a80e_cbd680135a434b7491ed13af11d75bbf~mv2.png'),
  'paolo-renati': dict(name='Paolo Renati', sort='Renati, Paolo', photo='27a80e_331e884ad2ad4f598bdc7f6f3cf7b3c6~mv2.png'),
  'marianne-van-den-dungen': dict(name='Marianne van den Dungen', sort='Dungen, Marianne van den', photo='27a80e_11c11d6a9a774f14a22857c2cd2d117f~mv2.png'),
  'jan-de-dood': dict(name='Jan de Dood', sort='Dood, Jan de', photo='27a80e_63956cc84b2944b696cc634e52065556~mv2.png'),
}

COLLECTIONS = {
  'matthew-books': dict(name='Matthew Books', sort=1, wix='https://www.obeliskbooks.com/book-series'),
  'thea-terlouw-collection': dict(name='Thea Terlouw Collection', sort=2, wix='https://www.obeliskbooks.com/book-series'),
}

A5 = (148, 210)
def img(u, w, h): return dict(u=W + u, w=w, h=h)
# books: slug (= English slug, also the Wix slug of the print edition)
BOOKS = [
  dict(slug='matthew-tell-me-about-heaven', title='Matthew, Tell Me about Heaven', sub='A Firsthand Description of the Afterlife', author='suzanne-ward',
       cats=['spirituality'], col='matthew-books', pos=1, date='2023-06-28',
       imgs=[img('27a80e_ece692ea2d254ecda9a147270ceac747~mv2.jpg', 1165, 1654), img('27a80e_d54d61eb9e3e4d2e8df7c191d96d98bb~mv2.png', 2262, 3000), img('27a80e_6b2bbce8f83240aa95662344d3e68660~mv2.jpg', 1292, 1874)],
       formats=[dict(type='paperback', isbn='9789464610758', eur=19.99, pages=156, size=A5, g=214)], wix=['matthew-tell-me-about-heaven']),
  dict(slug='revelations-for-a-new-era', title='Revelations for a New Era', sub='Keys to Restoring Paradise on Earth', author='suzanne-ward',
       cats=['spirituality'], col='matthew-books', pos=2, date='2023-09-01',
       imgs=[img('27a80e_f843fe023f2442d09adf100513536de7~mv2.jpg', 1165, 1654), img('27a80e_7ec86b9b3c0d4f26a234bd0a836e6178~mv2.png', 1510, 2442), img('27a80e_502dc43a9b244f9a932548ff48613945~mv2.jpg', 1224, 1826)],
       formats=[dict(type='paperback', isbn='9789464610765', eur=23.99, pages=232, size=A5, g=310)], wix=['revelations-for-a-new-era']),
  dict(slug='illuminations-for-a-new-era', title='Illuminations for a New Era', sub='Understanding These Turbulent Times', author='suzanne-ward',
       cats=['spirituality'], col='matthew-books', pos=3, date='2023-09-01',
       imgs=[img('27a80e_7413c36a1b204e09b7642402a412c491~mv2.jpg', 1165, 1654), img('27a80e_58ba6aae517c479d9300a32c856895ec~mv2.png', 1510, 2442), img('27a80e_124ea60a419947baa50d6003a59db865~mv2.jpg', 1218, 1860)],
       formats=[dict(type='paperback', isbn='9789464610772', eur=23.99, pages=270, size=A5, g=338)], wix=['illuminations-for-a-new-era']),
  dict(slug='voices-of-the-universe', title='Voices of the Universe', sub=None, author='suzanne-ward',
       cats=['spirituality'], col='matthew-books', pos=4, date='2023-06-28',
       imgs=[img('27a80e_b6b37538f2e949ed9db5c1573a4821d7~mv2.jpg', 1165, 1654), img('27a80e_defd9281a3544330b88bc76fe81638cc~mv2.png', 1510, 2442), img('27a80e_dfae67119aa14fdab3c3f3c1a1f32353~mv2.jpg', 1194, 1870)],
       formats=[dict(type='paperback', isbn='9789464610789', eur=19.99, pages=184, size=A5, g=249)], wix=['voices-of-the-universe']),
  dict(slug='earths-golden-age', title="Earth's Golden Age", sub='Life beyond 2012', author='suzanne-ward',
       cats=['spirituality'], col='matthew-books', pos=5, date='2023-09-01',
       imgs=[img('27a80e_a0e12c573b0748d9aa8fe5b1fa8f2028~mv2.jpg', 1165, 1654), img('27a80e_b6f5ea61c2864765bb0e1784acced2ea~mv2.png', 1510, 2442), img('27a80e_63973a0d2b654661bc7e6f98b39e334e~mv2.jpg', 1216, 1870)],
       formats=[dict(type='paperback', isbn='9789464610796', eur=20.99, pages=140, size=A5, g=193)], wix=['earth-s-golden-age']),
  dict(slug='the-healing-chambers', title='The Healing Chambers', sub='Love beyond Life', author='thea-terlouw',
       cats=['spirituality'], col='thea-terlouw-collection', pos=1, date='2022-09-02',
       imgs=[img('27a80e_14d3ac5ddca74ab2b6909dee61479343~mv2.jpg', 1165, 1654), img('27a80e_1ea6c3797b8a4d75a4b8265c7ee0b69a~mv2.png', 2262, 3000), img('27a80e_8125e575cd4042069b258152768b3e89~mv2.jpg', 1542, 2202)],
       formats=[dict(type='paperback', isbn='9789493071285', eur=25.99, pages=236, size=A5, g=315), dict(type='ebook', eur=7.49, pages=236)],
       wix=['the-healing-chambers', 'healing-chambers-ebook']),
  dict(slug='the-cycle-of-life-and-death', title='The Cycle of Life and Death', sub='A Magnificent Journey', author='thea-terlouw',
       cats=['spirituality'], col='thea-terlouw-collection', pos=2, date='2023-06-28',
       imgs=[img('27a80e_61bea49c4d294b98a6cea797cf499730~mv2.jpg', 1165, 1654), img('27a80e_23b44981ac0d426b91ece4c68d9a3bda~mv2.png', 2262, 3000), img('27a80e_3fc86e699a4b45c2829e935e9e547eee~mv2.jpg', 1470, 2080)],
       formats=[dict(type='paperback', isbn='9789493071995', eur=23.99, pages=246, size=A5, g=328), dict(type='ebook', eur=7.49, pages=246)],
       wix=['the-cycle-of-life-and-death', 'the-cycle-of-life-and-death-ebook']),
  dict(slug='will-we-wake-up', title='Will We Wake Up?', sub='The Hidden Powers Behind The World Stage', author='marcel-messing',
       cats=['spirituality', 'awareness'], date='2022-01-21',
       imgs=[img('27a80e_bafdcff19a614b95bd0b98ca360db14f~mv2.png', 1225, 1878), img('27a80e_219d03a3a01e417b950a07cff936a2f3~mv2.png', 2262, 3000), img('27a80e_2d714854bb2d4023a389211faf3a385f~mv2.png', 1225, 1878)],
       formats=[dict(type='paperback', isbn='9789493071902', eur=24.99, pages=236, size=A5, g=315), dict(type='ebook', eur=7.50, pages=236)],
       wix=['will-we-wake-up', 'will-we-wake-up-e-book']),
  dict(slug='energy-abundance', title='Energy Abundance', sub='Introduction to Free Energy', author='karsten-van-asdonk',
       cats=['science'], date='2024-03-01',
       imgs=[img('27a80e_951d9e081a054056b9ce73923451ccc9~mv2.jpg', 1165, 1654), img('363e17_e2b35dbda28d4f54afcab6de148b5f89~mv2.png', 1421, 1595), img('363e17_3c0a6008bee04ba4a7499fe78959ea1a~mv2.png', 1282, 1832)],
       formats=[dict(type='paperback', isbn='9789464611489', eur=18.99, pages=120), dict(type='ebook', eur=7.49, pages=120)],
       wix=['energy-abundance', 'energy-abundance-ebook', 'energy-abundance-e-book']),
  dict(slug='down-wind', title='Down Wind', sub='The impact of large-scale energy production using wind turbines', author='bert-weteringe',
       cats=['science'], date='2024-02-01',
       imgs=[img('27a80e_12668acdcc984de5945db6aa42cbcdc3~mv2.jpg', 1339, 1921), img('27a80e_36b60012f8d541638e245fc3a833b4ee~mv2.png', 1421, 1595), img('27a80e_f6310b5024854ce6bbb746d076d037de~mv2.jpg', 1486, 2158)],
       formats=[dict(type='paperback', isbn='9789464611342', eur=21.99, pages=195)], wix=['down-wind']),
  dict(slug='co-science-back-to-life', title='Co-Science back to Life', sub='Critics to the bio-synthetic anti-Nature delirium', author='paolo-renati',
       cats=['science'], date=None,
       imgs=[img('363e17_4f9bd09b39eb48549937e913e863d3a0~mv2.png', 1270, 1866), img('363e17_9ed7e52d795b413794e0544069cdcaa9~mv2.png', 1421, 1595), img('363e17_0a8c21d8621e4bf786d88da97f7535de~mv2.png', 1286, 1860)],
       formats=[dict(type='paperback', isbn='9789464611335', eur=18.99, pages=None)], wix=['co-science-back-to-life']),
  dict(slug='the-intangible-orb', title='The Intangible Orb', sub='A wondrous phenomenon observed from all angles', author='frank-stadermann',
       cats=['spirituality'], date='2024-05-23',
       imgs=[img('27a80e_1c17d3206ad34a048852368ad0b22e59~mv2.jpg', 1654, 2339), img('363e17_9cd912229bc3496a8c8665ee8ca22556~mv2.png', 1421, 1595), img('363e17_b9de0752825f4b689b9f94ac24df4e08~mv2.jpg', 2480, 3508)],
       formats=[dict(type='hardcover', isbn='9789464611212', eur=54.99, pages=228, g=1086)], wix=['the-intangible-orb']),
  dict(slug='parzival-and-the-grail', title='Parzival and the Grail', sub='The path of the soul', author='marianne-van-den-dungen',
       cats=['spirituality'], date='2022-09-08',
       imgs=[img('363e17_dbb28a77b8c94eadb4fcd79f136b8717~mv2.jpg', 1213, 1247), img('363e17_2aa6fe023dd549b08881fe96d1fab60d~mv2.png', 1421, 1595), img('363e17_a9974b8f86b44536b241d7e9547d5e08~mv2.jpg', 1214, 1244)],
       formats=[dict(type='hardcover', isbn='9789464611526', eur=34.99, pages=200, size=(217, 217))], wix=['parzival-and-the-grail']),
  dict(slug='living-through-the-future', title='Living Through the Future', sub=None, author='jan-de-dood',
       cats=['spirituality'], date='2026-11-30', preorder=True,
       imgs=[img('27a80e_1f091837339248629b7eb2973f0e6081~mv2.jpg', 1213, 1852), img('27a80e_999b957bcd8f47a0b7f15f8badcd0479~mv2.png', 1421, 1595)],
       formats=[dict(type='paperback', isbn='9789464612530', eur=23.99, pages=130), dict(type='ebook', eur=9.99, pages=130)],
       wix=['living-through-the-future', 'living-through-the-future-e-book']),
]
for b in BOOKS: b['id'] = uid('book:' + b['slug'])
for k, a in AUTHORS.items(): a['id'] = uid('author:' + k)
for k, c in COLLECTIONS.items(): c['id'] = uid('collection:' + k)
