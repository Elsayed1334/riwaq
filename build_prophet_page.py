#!/usr/bin/env python3
"""Build the static page for «النبي» (The Prophet) in /tarjama/, matching build_tarjama.py."""
import html, importlib.util, json, pathlib, re, glob
from datetime import date

ROOT = pathlib.Path('/downloads/riwaq')
spec = importlib.util.spec_from_file_location('bt', ROOT / 'build_tarjama.py')
bt = importlib.util.module_from_spec(spec); spec.loader.exec_module(bt)
SITE = 'https://riwaq.itqan-ifrs.com'
TODAY = date.today().isoformat()
esc = lambda s: html.escape(str(s), quote=True)

BLURB = ("كتاب جبران خليل جبران الأشهر: حكيم اسمه المصطفى يتهيّأ للرحيل عن مدينة أورفاليس، "
         "فيسأله أهلها قبل أن يذهب أن يكلّمهم في المحبة والزواج والأبناء والعطاء والعمل والفرح والحزن "
         "والبيوت والحرية والعقل والعاطفة والألم ومعرفة الذات والصداقة والزمن والخير والشر والصلاة والجمال والدين والموت. "
         "نصّ شعري أقرب إلى النشيد منه إلى النثر، صدر بالإنجليزية في نيويورك عام 1923، وتُرجم إلى أكثر من خمسين لغة، ولم ينقطع عن الطبع منذ صدوره. "
         "والنص الإنجليزي الأصلي في الملك العام.")

# --- read Arabic chapters ---
chapters = []
for f in sorted(glob.glob('/downloads/prophet/ar/*.txt')):
    cur = None; buf = []
    def flush():
        if buf:
            cur['paras'].append(' '.join(buf)); buf.clear()
    for line in open(f, encoding='utf-8').read().split('\n'):
        t = line.strip()
        if t.startswith('### '):
            if cur: flush()
            cur = {'title': t[4:].strip(), 'paras': []}
            chapters.append(cur)
        elif t == '---':
            flush(); cur['paras'].append(None)
        elif not t:
            flush()
        else:
            buf.append(t)
    flush()

words_ar = sum(len(p.split()) for c in chapters for p in c['paras'] if p)
words_src = 12418
slug = 'prophet'
META = dict(slug=slug, title_ar='النبي', title_en='The Prophet',
            author_ar='جبران خليل جبران', author_en='Kahlil Gibran',
            author_slug='kahlil-gibran', author_birth='1883', author_death='1931',
            translator='السيد إبراهيم', first_published='1923',
            words_ar=words_ar, words_src=words_src,
            source_url='https://www.gutenberg.org/ebooks/58585',
            source_label='The Prophet — Project Gutenberg #58585',
            blurb=BLURB)

DIV = ('<p style="text-align:center;letter-spacing:.55em;color:#c9922f;margin:4px 0 20px">'
       '✦ ✦ ✦</p>')

def book_page(b):
    canon = f"{SITE}/tarjama/{slug}.html"
    title = f"{b['title_ar']} — {b['author_ar']} | ترجمة السيد إبراهيم | رواق"
    desc = b['blurb'][:180]
    ld = {"@context": "https://schema.org", "@type": "Book", "name": b['title_ar'],
          "alternateName": b['title_en'], "inLanguage": "ar",
          "author": {"@type": "Person", "name": b['author_ar'], "deathDate": b['author_death']},
          "translator": {"@type": "Person", "name": b['translator']},
          "datePublished": b['first_published'], "description": b['blurb'], "url": canon,
          "isBasedOn": b['source_url'], "publisher": {"@type": "Organization", "name": "رواق"}}
    extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    toc = '<ol>' + ''.join(f'<li><a href="#ch{i+1}">{esc(c["title"])}</a></li>'
                           for i, c in enumerate(chapters)) + '</ol>'
    body = []
    for i, c in enumerate(chapters):
        paras = ''.join(DIV if p is None else f'<p>{esc(p)}</p>' for p in c['paras'])
        body.append(f'<section class="chapter" id="ch{i+1}"><h3>{esc(c["title"])}</h3>{paras}</section>')
    meta_bits = [f'نُشر أول مرة {b["first_published"]}', f'الأصل: {b["title_en"]}',
                 f'{b["words_src"]:,} كلمة إنجليزية ← {b["words_ar"]:,} كلمة عربية']
    out = bt.HEAD.format(title=esc(title), desc=esc(desc), canon=canon,
                         ogimg=SITE + '/logo.jpg', extra=extra)
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> › <a href="/tarjama/">ركن المترجم</a></p>
  <div class="hero">
    <h1 class="bt">{esc(b["title_ar"])}</h1>
    <p class="sub"><a href="/tarjama/author/{esc(b["author_slug"])}.html">{esc(b["author_ar"])}</a> (ت {esc(b["author_death"])}) · <span class="tr">ترجمة: {esc(b["translator"])}</span></p>
    <p class="meta">{esc(" · ".join(meta_bits))}</p>
  </div>
  <section class="blurb"><h2>نبذة</h2><p>{esc(b["blurb"])}</p></section>
  <nav class="toc"><h2>فهرس الفصول</h2>{toc}</nav>
  <section class="text"><h2>النص الكامل</h2>{"".join(body)}</section>
  <div class="src">
    <p>النص الأصلي: <a href="{esc(b["source_url"])}" rel="noopener">{esc(b["source_label"])}</a> — النص الإنجليزي في الملك العام (المؤلف متوفى {esc(b["author_death"])}).</p>
    <p>الترجمة العربية: {esc(b["translator"])}. النص المترجم منشور هنا للقراءة المجانية.</p>
    <p style="margin-top:8px"><a href="/tarjama/">← ركن المترجم</a> · <a href="/tarjama/author/{esc(b["author_slug"])}.html">كل ما تُرجم لـ{esc(b["author_ar"])}</a></p>
  </div>
</main>
'''
    return out + bt.FOOT

# --- write my book page + author page ---
(ROOT / 'tarjama' / f'{slug}.html').write_text(book_page(META), encoding='utf-8')
auth_card = (f'<a class="card" href="/tarjama/{slug}.html"><div class="t">{esc(META["title_ar"])}</div>'
             f'<div class="m">{META["words_ar"]:,} كلمة · ترجمة {esc(META["translator"])}</div>'
             f'<div class="b">{esc(META["blurb"][:150])}…</div></a>')
auth = bt.author_page('kahlil-gibran', META['author_ar'], META['author_en'],
                      META['author_birth'], META['author_death'],
                      [{'slug': slug, 'title_ar': META['title_ar'], 'words_ar': META['words_ar'],
                        'blurb': META['blurb'], 'translator': META['translator']}])
(ROOT / 'tarjama' / 'author' / 'kahlil-gibran.html').write_text(auth, encoding='utf-8')

# --- merge into translations.json, regenerate index + sitemap from the union ---
tj = ROOT / 'data' / 'translations.json'
data = json.loads(tj.read_text(encoding='utf-8'))
books = [b for b in data['books'] if b['slug'] != slug]
entry = {k: META[k] for k in ('slug','title_ar','title_en','author_ar','author_slug',
                              'author_death','source_url','words_ar','words_src',
                              'first_published','blurb')}
books.append(entry)
books.sort(key=lambda b: b['title_ar'])
tj.write_text(json.dumps({'count': len(books), 'generated': TODAY, 'books': books},
                         ensure_ascii=False, indent=1), encoding='utf-8')
(ROOT / 'tarjama' / 'index.html').write_text(bt.index_page(books), encoding='utf-8')

sm_path = ROOT / 'sitemap.xml'
sm = sm_path.read_text(encoding='utf-8')
sm = re.sub(r'\s*<url><loc>https://riwaq\.itqan-ifrs\.com/tarjama/[^<]*</loc>.*?</url>', '', sm)
urls = [f'{SITE}/tarjama/'] + [f'{SITE}/tarjama/{b["slug"]}.html' for b in books] \
     + [f'{SITE}/tarjama/author/{s}.html' for s in sorted({b['author_slug'] for b in books})]
sm = sm.replace('</urlset>', ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>' for u in urls) + '\n</urlset>')
sm_path.write_text(sm, encoding='utf-8')
print('words_ar', words_ar, 'chapters', len(chapters), 'books', len(books))
