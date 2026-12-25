#!/usr/bin/env python3
"""Build the «موسوعة الأدباء والمفكرين» section (/mawsu3a/).

Source: data/encyclopedia.json
Output: mawsu3a/index.html + mawsu3a/<slug>.html + sitemap entries.
No design changes: reuses /tarjama/tarjama.css and its palette.
"""
import html
import json
import pathlib
import re
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'mawsu3a'
SITE = 'https://riwaq.itqan-ifrs.com'
TODAY = date.today().isoformat()


def esc(s):
    return html.escape(str(s), quote=True)


HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{title}</title>
<meta name="description" content="{desc}" />
<meta name="theme-color" content="#17305c" />
<link rel="icon" href="/logo.jpg" />
<link rel="canonical" href="{canon}" />
<meta property="og:type" content="profile" />
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{desc}" />
<meta property="og:url" content="{canon}" />
<meta property="og:image" content="{ogimg}" />
<meta property="og:site_name" content="رواق" />
<script async src="https://www.googletagmanager.com/gtag/js?id=G-1QWMDDZC1F"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-1QWMDDZC1F');</script>
<link rel="stylesheet" href="/tarjama/tarjama.css?v=1" />
{extra}
</head>
<body>
<div class="sitebar">
  <a class="sitebrand" href="/" aria-label="رواق — الصفحة الرئيسية"><img class="brandlogo" src="/assets/logo.png" alt="رواق" width="24" height="24" loading="eager"></a>
  <nav class="sitebar-nav">
    <a href="/#/all">المكتبة الكاملة</a>
    <a href="/tarjama/">ركن المترجم</a>
    <a href="/mawsu3a/">الموسوعة</a>
  </nav>
</div>
"""

FOOT = """<footer class="pfoot">
    <nav class="itqan-net" aria-label="مواقع شبكة إتقان" style="margin:28px 0 0;padding:16px 12px;border-top:1px solid rgba(128,128,128,.35);font-size:13px;line-height:1.9;text-align:center"><a href="https://sites.itqan-ifrs.com/" style="display:block;width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid rgba(128,128,128,.35);border-radius:10px;color:inherit;text-decoration:none;font-weight:700;text-align:center">مواقع شبكة إتقان</a></nav>
</footer>
</body>
</html>
"""

EXTRA_CSS = """<style>
.sitebrand{display:inline-flex;align-items:center;gap:5px;flex:none}
.brandlogo{width:24px;height:24px;object-fit:contain;flex:none}
.mw-hero{display:flex;gap:16px;align-items:flex-start}
.mw-pic{width:104px;height:104px;border-radius:14px;object-fit:cover;border:1px solid var(--gold-soft);flex:none}
.mw-pic.ph{display:flex;align-items:center;justify-content:center;background:var(--cream);color:var(--gold);font-size:30px;font-weight:700}
.mw-facts{display:grid;grid-template-columns:1fr 1fr;gap:6px 14px;margin:14px 0 0;font-size:13.5px;color:var(--ink-2)}
.mw-facts b{color:var(--ink);font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.chip{font-size:12px;padding:4px 10px;border-radius:999px;background:var(--cream);border:1px solid var(--gold-soft);color:var(--navy)}
.work{border:1px solid var(--hair);border-radius:12px;padding:12px 14px;margin-bottom:10px;background:#fff}
.work .wt{font-weight:700;color:var(--navy);font-size:15.5px}
.work .wc{font-size:11.5px;color:var(--gold);margin-inline-start:6px}
.work .wd{font-size:13.5px;color:var(--ink);margin-top:5px}
.q{border-right:3px solid var(--gold);padding:8px 14px;margin:10px 0;background:#fffdf7;font-family:var(--read);font-size:16px;line-height:1.9}
@media(max-width:480px){.mw-facts{grid-template-columns:1fr}}
</style>"""


def author_page(a):
    slug = a['slug']
    canon = f'{SITE}/mawsu3a/{slug}.html'
    title = f"{a['name']} ({a['born']}–{a['died']}) — موسوعة الأدباء والمفكرين | رواق"
    desc = f"سيرة {a['name']} ({a['born']}–{a['died']})، {a['country']}: حياته، أشهر كتبه وتصنيفها، وملخص كل كتاب."
    ld = {"@context": "https://schema.org", "@type": "Person", "name": a['name'],
          "alternateName": a.get('full', ''), "birthDate": a['born'], "deathDate": a['died'],
          "nationality": a['country'], "description": a['bio'][0], "url": canon}
    extra = EXTRA_CSS + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    pic = (f'<img class="mw-pic" src="{esc(a["image"])}" alt="{esc(a["name"])}" loading="lazy">'
           if a.get('image') else '<div class="mw-pic ph">' + esc(a['name'][:1]) + '</div>')
    works = ''.join(
        f'<div class="work"><div class="wt">{esc(t)}<span class="wc">{esc(c)}</span></div>'
        f'<div class="wd">{esc(d)}</div></div>' for t, c, d in a['works'])
    quotes = ''.join(f'<div class="q">{esc(q)}</div>' for q in a.get('quotes', []))
    chips = ''.join(f'<span class="chip">{esc(c)}</span>' for c in a['cats'])
    internal = a.get('internal_links', [])
    ilinks = ''.join(f'<p><a href="{esc(u)}">{esc(t)}</a></p>' for t, u in internal)
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon, ogimg=SITE + '/logo.jpg', extra=extra)
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> › <a href="/mawsu3a/">الموسوعة</a></p>
  <div class="hero mw-hero">
    {pic}
    <div>
      <h1 class="bt" style="margin:0">{esc(a["name"])}</h1>
      <p class="meta">{esc(a.get("full",""))}</p>
      <div class="mw-facts">
        <div><b>الدولة</b> · {esc(a["country"])}</div>
        <div><b>الميلاد</b> · {esc(a["born"])} — {esc(a.get("born_place",""))}</div>
        <div><b>الوفاة</b> · {esc(a["died"])}</div>
        <div><b>التصنيف</b> · {esc(" / ".join(a["cats"]))}</div>
      </div>
      <div class="chips">{chips}</div>
    </div>
  </div>
  <section class="blurb"><h2>سيرة مختصرة</h2>{''.join(f'<p>{esc(p)}</p>' for p in a["bio"])}</section>
  <h2 class="sec-h">أشهر الكتب</h2>
  {works}
  {('<h2 class="sec-h">اقتباسات</h2>' + quotes) if quotes else ''}
  <div class="src">
    <p>{esc(a.get("note",""))}</p>
    {ilinks}
    <p><a href="https://www.gutenberg.org/ebooks/search/?query={esc(a["name"])}" rel="noopener">بحث في مشروع جوتنبرج</a> · <a href="/mawsu3a/">← الموسوعة</a></p>
  </div>
</main>
'''
    return out + FOOT


def index_page(authors):
    canon = f'{SITE}/mawsu3a/'
    title = 'موسوعة الأدباء والمفكرين — سِيَر وأعمال واقتباسات | رواق'
    desc = 'صفحات تعريفية بالأدباء والمفكرين: السيرة، أشهر الكتب وتصنيفها، ملخص كل كتاب، واقتباسات مختارة.'
    cards = ''.join(
        f'<a class="card" href="/mawsu3a/{esc(a["slug"])}.html"><div class="t">{esc(a["name"])}</div>'
        f'<div class="m">{esc(a["country"])} · {esc(a["born"])}–{esc(a["died"])} · {esc(" / ".join(a["cats"]))}</div>'
        f'<div class="b">{esc(a["bio"][0][:150])}…</div></a>' for a in authors)
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon, ogimg=SITE + '/logo.jpg', extra=EXTRA_CSS)
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> › الموسوعة</p>
  <div class="hero">
    <h1 class="bt">موسوعة الأدباء والمفكرين</h1>
    <p class="sub">سِيَر وأعمال واقتباسات</p>
    <p class="meta">{len(authors)} أديبًا ومفكرًا في هذه الدفعة</p>
  </div>
  <p class="note">كل صفحة: الاسم الكامل، الدولة، تاريخ الميلاد والوفاة، سيرة مختصرة، أشهر الكتب وتصنيفها، ملخص قصير لكل كتاب، واقتباسات مختارة حيث يكون النص في الملك العام. الكتب الحديثة تُعرَّف ولا يُنقل نصها.</p>
  <div class="cardlist">{cards}</div>
</main>
'''
    return out + FOOT


def main():
    OUT.mkdir(exist_ok=True)
    data = json.loads((ROOT / 'data' / 'encyclopedia.json').read_text(encoding='utf-8'))
    authors = data['authors']
    for a in authors:
        (OUT / f"{a['slug']}.html").write_text(author_page(a), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page(authors), encoding='utf-8')

    sm_path = ROOT / 'sitemap.xml'
    sm = sm_path.read_text(encoding='utf-8')
    sm = re.sub(r'\s*<url><loc>https://riwaq\.itqan-ifrs\.com/mawsu3a/[^<]*</loc>.*?</url>', '', sm)
    urls = [f'{SITE}/mawsu3a/'] + [f'{SITE}/mawsu3a/{a["slug"]}.html' for a in authors]
    block = ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls)
    sm = sm.replace('</urlset>', block + '\n</urlset>')
    sm_path.write_text(sm, encoding='utf-8')
    print(f'authors={len(authors)} urls_added={len(urls)}')


if __name__ == '__main__':
    main()
    import build_footer
    build_footer.main()
