#!/usr/bin/env python3
"""Build «مكتبة رواق» (/kitab/): index + one page per book.

Source: data/library.json
Output: kitab/index.html, kitab/<slug>.html, sitemap entries.
Editorial ratings are ours and labelled as such; no reader ratings, no borrowed summaries.
"""
import html
import json
import pathlib
import re
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'kitab'
SITE = 'https://riwaq.itqan-ifrs.com'
TODAY = date.today().isoformat()

CATS = ["تطوير ذات", "نفس", "مال واستثمار", "إدارة وريادة", "فلسفة", "دين وأخلاق", "تاريخ وسير", "أدب وروايات"]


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
<meta property="og:type" content="book" />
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
    <a href="/kitab/">كتب مختارة</a>
  </nav>
</div>
"""

FOOT = """<footer class="pfoot">
    <nav class="itqan-net" aria-label="مواقع شبكة إتقان" style="margin:28px 0 0;padding:16px 12px;border-top:1px solid rgba(128,128,128,.35);font-size:13px;line-height:1.9;text-align:center"><a href="https://sites.itqan-ifrs.com/" style="display:block;width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid rgba(128,128,128,.35);border-radius:10px;color:inherit;text-decoration:none;font-weight:700;text-align:center">مواقع شبكة إتقان</a></nav>
</footer>
<script src="/kitab/lib.js?v=1" defer></script>
</body>
</html>
"""

CSS = """<style>
.sitebrand{display:inline-flex;align-items:center;gap:5px;flex:none}
.brandlogo{width:24px;height:24px;object-fit:contain;flex:none}
.kb-cats{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0}
.kb-cats a{font-size:12.5px;padding:6px 12px;border-radius:999px;background:var(--cream);border:1px solid var(--gold-soft);color:var(--navy)}
.kb-grid{display:grid;grid-template-columns:1fr;gap:10px;margin-top:12px}
.kb-card{display:block;border:1px solid var(--hair);border-radius:14px;padding:12px 14px;background:#fff}
.kb-card:hover{border-color:var(--gold-soft);box-shadow:0 2px 10px rgba(23,48,92,.06)}
.kb-card .t{font-weight:700;color:var(--navy);font-size:15.5px}
.kb-card .a{font-size:12.5px;color:var(--ink-2);margin-top:2px}
.kb-card .s{font-size:13px;color:var(--ink);margin-top:6px}
.kb-stars{color:var(--gold);font-size:13px;letter-spacing:1px}
.kb-rate{display:flex;align-items:center;gap:8px;margin:10px 0 0;font-size:12.5px;color:var(--ink-2)}
.kb-btn{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--gold-soft);background:var(--cream);color:var(--navy);border-radius:999px;padding:9px 16px;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer}
.kb-btn.on{background:var(--navy);color:#fff;border-color:var(--navy)}
.kb-sec{font-size:17px;color:var(--navy);margin:26px 0 8px}
.kb-quote{border-right:3px solid var(--gold);padding:10px 14px;margin:10px 0;background:#fffdf7;font-family:var(--read);font-size:16.5px;line-height:1.9}
</style>"""


def stars(n):
    n = int(n or 0)
    return '★' * n + '☆' * (5 - n)


def book_page(b, related, translated=None):
    slug = b['slug']
    canon = f'{SITE}/kitab/{slug}.html'
    title = f"{b['title_ar']} — {b['author']} | مكتبة رواق"
    desc = b['summary'][:170]
    ld = {"@context": "https://schema.org", "@type": "Book", "name": b['title_ar'],
          "alternateName": b['title'], "inLanguage": "ar", "author": {"@type": "Person", "name": b['author']},
          "datePublished": str(b.get('year') or ''), "description": b['summary'], "url": canon}
    extra = CSS + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    quotes = ''.join(f'<div class="kb-quote">{esc(q)}</div>' for q in b.get('quotes', []))
    rel = ''.join(f'<a class="kb-card" href="/kitab/{esc(r["slug"])}.html"><div class="t">{esc(r["title_ar"])}</div>'
                  f'<div class="a">{esc(r["author"])}</div></a>' for r in related)
    gutenberg = (f'<p><a href="https://www.gutenberg.org/ebooks/{b["gid"]}" rel="noopener">النص الأصلي على مشروع جوتنبرج (ملك عام)</a></p>'
                 if b.get('gid') else '')
    trans = (f'<p><a href="{esc(translated)}">الترجمة العربية الكاملة على رواق ←</a></p>' if translated else '')
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon, ogimg=SITE + '/logo.jpg', extra=extra)
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> › <a href="/kitab/">كتب مختارة</a> › {esc(b["cat"])}</p>
  <div class="hero">
    <h1 class="bt">{esc(b["title_ar"])}</h1>
    <p class="sub">{esc(b["title"])} · {esc(b["author"])}{(' · ' + esc(b["year"])) if b.get("year") else ''}</p>
    <div class="kb-rate"><span class="kb-stars">{stars(b.get("rating"))}</span> <span>{esc(b.get("rating"))}/٥ — تقييم رواق التحريري</span></div>
    <div class="kb-cats"><span class="chip">{esc(b["cat"])}</span>{'<span class="chip">ملك عام</span>' if b.get("pd") else '<span class="chip">محمي بحقوق النشر</span>'}</div>
  </div>
  <section class="blurb"><h2>ملخص</h2><p>{esc(b["summary"])}</p></section>
  {('<h2 class="kb-sec">اقتباسات</h2>' + quotes) if quotes else ''}
  <div class="startrow" style="margin-top:18px">
    <button type="button" class="kb-btn" id="readBtn" data-slug="{esc(slug)}" data-title="{esc(b["title_ar"])}">أضف إلى قائمة القراءة</button>
  </div>
  <div class="src" style="margin-top:22px">
    {gutenberg}
    {trans}
    <p>{esc(b.get("note",""))}</p>
    <p><a href="/kitab/">← كل الكتب</a></p>
  </div>
  <h2 class="kb-sec">كتب قريبة</h2>
  <div class="kb-grid">{rel}</div>
</main>
'''
    return out + FOOT


def index_page(books):
    canon = f'{SITE}/kitab/'
    title = 'مكتبة رواق — كتب مختارة بملخصات وتقييم تحريري'
    desc = f'{len(books)} كتابًا مختارًا في تطوير الذات وعلم النفس والمال والإدارة، بملخصات مكتوبة عندنا وتقييم تحريري من رواق.'
    # كتاب اليوم: ثابت طول اليوم
    seed = sum(ord(c) for c in TODAY)
    pick = books[seed % len(books)]
    cats = ''.join(f'<a href="#c-{i}">{esc(c)}</a>' for i, c in enumerate(CATS))
    sections = []
    for i, c in enumerate(CATS):
        items = [b for b in books if b['cat'] == c]
        if not items:
            continue
        cards = ''.join(
            f'<a class="kb-card" href="/kitab/{esc(b["slug"])}.html"><div class="t">{esc(b["title_ar"])}</div>'
            f'<div class="a">{esc(b["author"])} · <span class="kb-stars">{stars(b.get("rating"))}</span></div>'
            f'<div class="s">{esc(b["summary"][:130])}…</div></a>' for b in items)
        sections.append(f'<h2 class="kb-sec" id="c-{i}">{esc(c)} ({len(items)})</h2><div class="kb-grid">{cards}</div>')
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon, ogimg=SITE + '/logo.jpg', extra=CSS)
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> › كتب مختارة</p>
  <div class="hero">
    <h1 class="bt">مكتبة رواق</h1>
    <p class="sub">{len(books)} كتابًا مختارًا · ملخصات وتقييم من عندنا</p>
    <div class="kb-cats">{cats}</div>
  </div>
  <div class="blurb" style="margin-top:18px">
    <h2>كتاب اليوم</h2>
    <p><a href="/kitab/{esc(pick["slug"])}.html"><b>{esc(pick["title_ar"])}</b></a> — {esc(pick["author"])}<br>{esc(pick["summary"][:180])}…</p>
  </div>
  <p class="note">كل ملخص هنا مكتوب عندنا، والتقييم تقييم رواق التحريري لا تقييم قرّاء. الكتب المحمية بحقوق النشر تُعرَّف ولا يُنقل نصها.</p>
  {''.join(sections)}
</main>
'''
    return out + FOOT


def main():
    OUT.mkdir(exist_ok=True)
    data = json.loads((ROOT / 'data' / 'library.json').read_text(encoding='utf-8'))
    books = data['books']
    # ترجمات موجودة على الموقع
    trans = {}
    tpath = ROOT / 'data' / 'translations.json'
    if tpath.exists():
        for t in json.loads(tpath.read_text(encoding='utf-8')).get('books', []):
            trans[t['title_en']] = f'/tarjama/{t["slug"]}.html'
    for b in books:
        rel = [x for x in books if x['cat'] == b['cat'] and x['slug'] != b['slug']][:3]
        (OUT / f"{b['slug']}.html").write_text(book_page(b, rel, trans.get(b['title'])), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page(books), encoding='utf-8')

    sm_path = ROOT / 'sitemap.xml'
    sm = sm_path.read_text(encoding='utf-8')
    sm = re.sub(r'\s*<url><loc>https://riwaq\.itqan-ifrs\.com/kitab/[^<]*</loc>.*?</url>', '', sm)
    urls = [f'{SITE}/kitab/'] + [f'{SITE}/kitab/{b["slug"]}.html' for b in books]
    block = ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls)
    sm = sm.replace('</urlset>', block + '\n</urlset>')
    sm_path.write_text(sm, encoding='utf-8')
    print(f'books={len(books)} urls_added={len(urls)}')


if __name__ == '__main__':
    main()
    import build_footer
    build_footer.main()
