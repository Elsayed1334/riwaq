#!/usr/bin/env python3
"""Build the static Arabic-translation section (/tarjama/) of Riwaq.

Source of truth: /downloads/riwaq-translations/books/*.md
Each file starts with a simple `key: value` front-matter block between `---`
fences, then the Arabic body. A body line starting with `## ` starts a chapter.

Outputs (all static HTML, crawlable without JavaScript):
  tarjama/index.html                      - translator section index
  tarjama/<slug>.html                     - one page per translated book
  tarjama/author/<author_slug>.html       - one page per original author
  data/translations.json                  - machine index for the SPA
  sitemap.xml                             - tarjama URLs refreshed in place
"""
import html
import json
import pathlib
import re
import sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent
SRC_DIRS = [ROOT / 'tarjama' / 'books', pathlib.Path('/downloads/riwaq-translations/books')]
OUT = ROOT / 'tarjama'
AUTH = OUT / 'author'
SITE = 'https://riwaq.itqan-ifrs.com'
TODAY = date.today().isoformat()


def clip(text, n):
    text = (text or '').strip()
    if len(text) <= n:
        return text
    cut = text[:n]
    sp = cut.rfind(' ')
    if sp > n * 0.6:
        cut = cut[:sp]
    return cut.rstrip('\u060c,;:.\u2014- ') + '\u2026'


def plural(n, one, two, few, many):
    if n == 1:
        return one
    if n == 2:
        return two
    if 3 <= n <= 10:
        return f'{n} {few}'
    return f'{n} {many}'


ORNAMENT = '<p class="orn">✦</p>'


def paras_html(paras):
    out = []
    for p in paras:
        if p.strip() in ('***', '* * *', '—', '✦'):
            out.append(ORNAMENT)
        else:
            out.append(f'<p>{esc(p)}</p>')
    return ''.join(out)


def esc(s):
    return html.escape(str(s), quote=True)


def read_book(path):
    raw = path.read_text(encoding='utf-8')
    parts = re.split(r'(?m)^---$', raw, maxsplit=2)
    if len(parts) < 3:
        raise SystemExit(f'bad front matter: {path}')
    fm = {}
    for line in parts[1].strip().splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        k, _, v = line.partition(':')
        fm[k.strip()] = v.strip()
    body = parts[2].strip()
    chapters, cur = [], {'title': None, 'paras': []}
    for block in [b.strip() for b in body.split('\n\n') if b.strip()]:
        if block.startswith('## '):
            if cur['paras']:
                chapters.append(cur)
            cur = {'title': block[3:].strip(), 'paras': []}
        else:
            cur['paras'].append(block)
    if cur['paras']:
        chapters.append(cur)
    fm['chapters'] = chapters
    fm['words_ar'] = sum(len(p.split()) for c in chapters for p in c['paras'])
    return fm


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
<meta name="twitter:card" content="summary_large_image" />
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
    <a href="/#/podcast">بودكاست</a>
    <a href="/#/audio">كتب صوتية</a>
    <a href="/tarjama/">ركن المترجم</a>
  </nav>
</div>
"""

FOOT = """<footer class="pfoot">
    <nav class="itqan-net" aria-label="مواقع شبكة إتقان" style="margin:28px 0 0;padding:16px 12px;border-top:1px solid rgba(128,128,128,.35);font-size:13px;line-height:1.9;text-align:center"><a href="https://sites.itqan-ifrs.com/" style="display:block;width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid rgba(128,128,128,.35);border-radius:10px;color:inherit;text-decoration:none;font-weight:700;text-align:center">مواقع شبكة إتقان</a></nav>
</footer>
</body>
</html>
"""

CSS = """:root{
  --navy:#17305c;--gold:#c9922f;--gold-soft:#f0dfbb;--cream:#faf5ea;--cream-2:#f4ecdc;
  --ink:#1c2434;--ink-2:#5b6478;--hair:#e8e1d4;
  --font:system-ui,-apple-system,"Segoe UI","Noto Sans Arabic","Noto Naskh Arabic",Tahoma,sans-serif;
  --read:"Noto Naskh Arabic","Amiri","Traditional Arabic",Georgia,serif;
}
*{box-sizing:border-box}
html,body{margin:0;min-height:100%}
body{font-family:var(--font);color:var(--ink);background:#fff;line-height:1.7;-webkit-text-size-adjust:100%}
a{color:inherit;text-decoration:none}
h1,h2,h3,p,ol,ul{margin:0}
.sitebar{position:sticky;top:0;z-index:20;display:flex;align-items:center;justify-content:space-between;gap:10px;
  max-width:780px;margin:0 auto;padding:10px 18px;background:rgba(255,255,255,.94);
  backdrop-filter:blur(6px);border-bottom:1px solid var(--hair)}
.sitebrand{font-weight:700;color:var(--navy);font-size:15px}
.sitebrand{display:inline-flex;align-items:center;gap:5px;flex:none}
.brandlogo{width:24px;height:24px;object-fit:contain;flex:none}
.sitebar-nav{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;color:var(--ink-2)}
.sitebar-nav a:hover{color:var(--gold)}
.wrap{max-width:760px;margin:0 auto;padding:6px 18px 40px}
.crumb{font-size:12.5px;color:var(--ink-2);margin:14px 0 6px}
.crumb a{color:var(--gold)}
h1.bt{font-size:27px;line-height:1.35;color:var(--navy);margin:6px 0 6px}
.sub{font-size:14.5px;color:var(--ink);font-weight:600}
.sub .tr{color:var(--gold)}
.meta{font-size:12.5px;color:var(--ink-2);margin-top:4px}
.hero{border:1px solid var(--hair);background:linear-gradient(180deg,var(--cream) 0%,#fffdf8 100%);
  border-radius:18px;padding:16px 16px 14px;margin:12px 0 4px}
.blurb{margin:22px 0 0;background:#fffdf7;border:1px solid var(--hair);border-right:3px solid var(--gold);
  border-radius:12px;padding:14px 16px}
.blurb h2,.toc h2,.text h2{font-size:16px;color:var(--navy);margin-bottom:8px}
.blurb p{font-size:14.5px;color:var(--ink)}
.toc{margin:22px 0 0;border:1px solid var(--hair);border-radius:12px;padding:14px 16px;background:#fff}
.toc ol{margin:0;padding-inline-start:22px;font-size:14px}
.toc li{margin:5px 0}
.toc a{color:var(--navy);border-bottom:1px dotted var(--gold-soft)}
.text{margin-top:26px}
.text .chapter{margin-bottom:26px}
.text .chapter h3{font-size:17px;color:var(--navy);margin:22px 0 10px}
.text p{font-family:var(--read);font-size:18.5px;line-height:2.05;margin:0 0 16px;text-align:justify}
.text p:first-of-type::first-letter{font-size:1.05em}
.src{margin-top:34px;border-top:1px solid var(--hair);padding-top:14px;font-size:13px;color:var(--ink-2)}
.src a{color:var(--gold);border-bottom:1px dotted var(--gold-soft)}
.cardlist{display:grid;gap:12px;margin-top:18px}
.card{display:block;border:1px solid var(--hair);border-radius:14px;padding:14px 16px;background:#fff}
.card:hover{border-color:var(--gold-soft);box-shadow:0 2px 10px rgba(23,48,92,.06)}
.card .t{font-size:18px;font-weight:700;color:var(--navy)}
.card .m{font-size:12.5px;color:var(--ink-2);margin-top:3px}
.card .b{font-size:13.5px;color:var(--ink);margin-top:7px}
.sec-h{font-size:17px;color:var(--navy);margin:24px 0 4px}
.orn{text-align:center;color:var(--gold);font-size:15px;letter-spacing:.4em;margin:20px 0}
.btn{display:inline-block;border:1px solid var(--gold-soft);background:var(--cream);color:var(--navy);border-radius:999px;padding:11px 20px;font:inherit;font-size:14px;font-weight:700;cursor:pointer}
.btn.sm{padding:7px 14px;font-size:13px}
.btn.ghost{background:#fff;border-color:var(--hair);color:var(--ink-2);font-weight:600}
.resume{display:flex;gap:8px;flex-wrap:wrap;align-items:center;justify-content:space-between;border:1px solid var(--gold-soft);background:#fffdf5;border-radius:12px;padding:10px 14px;margin:14px 0;font-size:13.5px;color:var(--ink)}
.resume[hidden]{display:none}
.chapnav{display:flex;gap:10px;justify-content:space-between;align-items:center;flex-wrap:wrap;margin:30px 0 0;padding-top:16px;border-top:1px solid var(--hair);font-size:13.5px}
.chapnav .mid{color:var(--ink-2)}
.chapnav a{color:var(--navy);border-bottom:1px dotted var(--gold-soft)}
.startrow{margin-top:16px}
.note{font-size:13.5px;color:var(--ink-2);margin-top:10px}
.pfoot{margin-top:34px}
.itqan-net{margin:28px 0 0;padding:16px 12px;border-top:1px solid rgba(128,128,128,.35);display:flex;
  flex-wrap:wrap;gap:10px 22px;justify-content:center;align-items:center;font-size:13px;line-height:1.9;text-align:center}
.itqan-net a{color:inherit;border-bottom:1px dotted rgba(128,128,128,.6)}
@media(max-width:480px){.text p{font-size:17.5px;line-height:1.95}h1.bt{font-size:23px}}
"""


def index_only_page(b):
    canon = f"{SITE}/tarjama/{b['slug']}.html"
    title = f"{b['title_ar']} — {b['author_ar']} | فهرس ونبذة | رواق"
    desc = b.get('blurb','')[:180]
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon,
                      ogimg=SITE + '/logo.jpg', extra='')
    titles = [c.get('title') or f"الفصل {i+1}" for i, c in enumerate(b.get('chapters', []))]
    chap_list = ''
    if titles:
        chap_list = '<ol class="chaps">' + ''.join(f'<li>{esc(t)}</li>' for t in titles) + '</ol>'
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> \u203a <a href="/tarjama/">ركن المترجم</a> \u203a التحفيز وتطوير الذات</p>
  <h1 class="bt">{esc(b['title_ar'])}</h1>
  <p class="sub">{esc(b['author_ar'])}</p>
  <p class="meta">{esc(b.get('first_published',''))}</p>
  <p class="note">{esc(b.get('blurb',''))}</p>
  <p class="note">العمل ده لسه تحت حماية حقوق النشر، فمفيش نص مترجم هنا. الصفحة دي فهرس ونبذة ولينك المصدر القانوني بس.</p>
  {chap_list}
  <p><a class="btn" href="{esc(b.get('source_url','#'))}" rel="nofollow noopener" target="_blank">المصدر القانوني</a></p>
</main>
'''
    return out + FOOT


def book_page(b):
    slug = b['slug']
    if str(b.get('index_only','')).lower() in ('1','true','yes'):
        return index_only_page(b)
    canon = f"{SITE}/tarjama/{slug}.html"
    title = f"{b['title_ar']} — {b['author_ar']} | ترجمة السيد إبراهيم | رواق"
    desc = b.get('blurb', '')[:180]
    ld = {
        "@context": "https://schema.org",
        "@type": "Book",
        "name": b['title_ar'],
        "alternateName": b.get('title_en', ''),
        "inLanguage": "ar",
        "author": {"@type": "Person", "name": b['author_ar'],
                   "deathDate": b.get('author_death', '')},
        "translator": {"@type": "Person", "name": b.get('translator', 'السيد إبراهيم')},
        "datePublished": b.get('first_published', ''),
        "description": b.get('blurb', ''),
        "url": canon,
        "isBasedOn": b.get('source_url', ''),
        "publisher": {"@type": "Organization", "name": "رواق"},
    }
    extra = ('<script type="application/ld+json">'
             + json.dumps(ld, ensure_ascii=False) + '</script>')
    chapters = b['chapters']
    multi = any(c['title'] for c in chapters)
    slug = b['slug']
    toc = '<ol>' + ''.join(
        f'<li><a href="/tarjama/{slug}/chapter-{i+1}.html">{esc(c["title"] or f"الفصل {i+1}")}</a></li>'
        for i, c in enumerate(chapters)) + '</ol>'
    first_url = f'/tarjama/{slug}/chapter-1.html'
    titles_json = json.dumps({i + 1: (c['title'] or f'الفصل {i+1}') for i, c in enumerate(chapters)}, ensure_ascii=False)
    meta_bits = []
    if b.get('first_published'):
        meta_bits.append(f'نُشر أول مرة {esc(b["first_published"])}')
    if b.get('title_en'):
        meta_bits.append(f'الأصل: {esc(b["title_en"])}')
    ws = str(b.get('words_src') or '').replace(',', '').strip()
    wa = str(b.get('words_ar') or '').replace(',', '').strip()
    if ws.isdigit() and wa.isdigit():
        meta_bits.append(f'{int(ws):,} كلمة {b.get("src_lang","إنجليزية")} ← {int(wa):,} كلمة عربية')
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon,
                      ogimg=SITE + '/logo.jpg', extra=extra)
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> › <a href="/tarjama/">ركن المترجم</a></p>
  <div class="hero">
    <h1 class="bt">{esc(b["title_ar"])}</h1>
    <p class="sub"><a href="/tarjama/author/{esc(b["author_slug"])}.html">{esc(b["author_ar"])}</a> (ت {esc(b.get("author_death",""))}) · <span class="tr">ترجمة: {esc(b.get("translator","السيد إبراهيم"))}</span></p>
    <p class="meta">{esc(" · ".join(meta_bits))}</p>
  </div>
  <section class="blurb"><h2>نبذة</h2><p>{esc(b.get("blurb",""))}</p></section>
  <div id="resumeBar" class="resume" data-cover="1" data-book="{slug}" data-titles='{esc(titles_json)}' hidden></div>
  <nav class="toc"><h2>فهرس الفصول</h2>{toc}</nav>
  <div class="startrow"><a class="btn" href="{first_url}">ابدأ القراءة ←</a></div>
  <div class="src">
    <p>النص الأصلي: <a href="{esc(b.get("source_url",""))}" rel="noopener">{esc(b.get("source_label", b.get("source_url","")))}</a> — النص {b.get("src_lang_adj","الإنجليزي")} في الملك العام (المؤلف متوفى {esc(b.get("author_death",""))}).</p>
    <p>الترجمة العربية: {esc(b.get("translator","السيد إبراهيم"))}. النص المترجم منشور هنا للقراءة المجانية.</p>
    <p style="margin-top:8px"><a href="/tarjama/">← ركن المترجم</a> · <a href="/tarjama/author/{esc(b["author_slug"])}.html">كل ما تُرجم من أعمال {esc(b["author_ar"])}</a></p>
  </div>
</main>
'''
    return out + '<script src="/tarjama/reader.js?v=1" defer></script>' + FOOT


def chapter_page(b, i):
    slug = b['slug']
    chapters = b['chapters']
    total = len(chapters)
    c = chapters[i]
    n = i + 1
    ctitle = c['title'] or f'الفصل {n}'
    canon = f"{SITE}/tarjama/{slug}/chapter-{n}.html"
    title = f"{ctitle} — {b['title_ar']} | {b['author_ar']} | رواق"
    desc = clip(c['paras'][0] if c['paras'] else b.get('blurb', ''), 170)
    prev_html = (f'<a href="chapter-{n-1}.html">→ {esc(chapters[i-1]["title"] or f"الفصل {n-1}")}</a>'
                 if i > 0 else '<span></span>')
    next_html = (f'<a href="chapter-{n+1}.html">{esc(chapters[i+1]["title"] or f"الفصل {n+1}")} ←</a>'
                 if i + 1 < total else '<span></span>')
    ld = {"@context": "https://schema.org", "@type": "Chapter", "name": ctitle,
          "position": n, "inLanguage": "ar", "url": canon,
          "isPartOf": {"@type": "Book", "name": b['title_ar'],
                       "author": {"@type": "Person", "name": b['author_ar']},
                       "url": f"{SITE}/tarjama/{slug}.html"}}
    extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon,
                      ogimg=SITE + '/logo.jpg', extra=extra)
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> › <a href="/tarjama/">ركن المترجم</a> › <a href="/tarjama/{slug}.html">{esc(b["title_ar"])}</a></p>
  <div id="reader" data-book="{slug}" data-ch="{n}" data-total="{total}"></div>
  <div id="resumeBar" class="resume" hidden></div>
  <h1 class="bt">{esc(ctitle)}</h1>
  <p class="meta">{esc(b["title_ar"])} · {esc(b["author_ar"])} · الفصل {n} من {total} · ترجمة: {esc(b.get("translator","السيد إبراهيم"))}</p>
  <section class="text">{paras_html(c['paras'])}</section>
  <nav class="chapnav">{prev_html}<a class="mid" href="/tarjama/{slug}.html">فهرس الكتاب</a>{next_html}</nav>
</main>
'''
    return out + '<script src="/tarjama/reader.js?v=1" defer></script>' + FOOT


def author_page(slug, name_ar, name_en, birth, death, books):
    canon = f"{SITE}/tarjama/author/{slug}.html"
    title = f"{name_ar} — الأعمال المترجمة | ركن المترجم | رواق"
    desc = f"الأعمال المترجمة إلى العربية للكاتب {name_ar} ({birth}–{death}) في ركن المترجم بموقع رواق."
    cards = ''.join(
        f'<a class="card" href="/tarjama/{esc(b["slug"])}.html"><div class="t">{esc(b["title_ar"])}</div>'
        f'<div class="m">{b["words_ar"]:,} كلمة · ترجمة {esc(b.get("translator","السيد إبراهيم"))}</div>'
        f'<div class="b">{esc(clip(b.get("blurb",""), 150))}</div></a>' for b in books)
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon,
                      ogimg=SITE + '/logo.jpg', extra='')
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> › <a href="/tarjama/">ركن المترجم</a></p>
  <div class="hero">
    <h1 class="bt">{esc(name_ar)}</h1>
    <p class="meta">{esc(name_en)} · {esc(birth)}–{esc(death)} · أعماله في الملك العام</p>
  </div>
  <h2 class="sec-h">المترجم إلى العربية هنا ({len(books)})</h2>
  <div class="cardlist">{cards}</div>
</main>
'''
    return out + FOOT


def index_page(books):
    canon = f"{SITE}/tarjama/"
    title = "ركن المترجم — ترجمات عربية كاملة لأعمال عالمية في الملك العام | رواق"
    desc = ("ترجمات عربية كاملة لأعمال أدبية عالمية انتهت مدة حماية حقوقها، "
            "بترجمة السيد إبراهيم: النص كامل، مع نبذة وفهرس ولينك النص الأصلي.")
    def card(b):
        if str(b.get('index_only','')).lower() in ('1','true','yes'):
            m = f'{esc(b["author_ar"])} · فهرس ونبذة'
        else:
            m = f'{esc(b["author_ar"])} (ت {esc(b.get("author_death",""))}) · {b["words_ar"]:,} كلمة عربية'
        return (f'<a class="card" href="/tarjama/{esc(b["slug"])}.html"><div class="t">{esc(b["title_ar"])}</div>'
                f'<div class="m">{m}</div>'
                f'<div class="b">{esc(clip(b.get("blurb",""), 170))}</div></a>')
    main_books = [b for b in books if not b.get('shelf')]
    shelf_books = [b for b in books if b.get('shelf')]
    cards = ''.join(card(b) for b in main_books)
    shelf_cards = ''.join(card(b) for b in shelf_books)
    shelf_html = ''
    if shelf_books:
        status_line = ''
        sp = ROOT / 'data' / 'tarjama-shelf-status.json'
        if sp.exists():
            st = json.loads(sp.read_text(encoding='utf-8'))
            status_line = ('<p class="note" style="margin-top:.2rem">'
                           f'مؤهّل للترجمة الكاملة (وفاة المؤلف +٧٠ سنة والعمل خارج الحقوق): '
                           f'<b>{st["eligible"]}</b> · نُشر كاملًا: <b>{st["done_full_from_queue"]}</b> · '
                           f'متبقّي: <b>{st["remaining"]}</b> · '
                           f'على الرف كله: {st["shelf_full"]} بنص كامل و{st["shelf_blurb"]} بفهرس ونبذة.'
                           '</p>')
        shelf_html = ('<h2 class="bt" style="margin-top:2rem">التحفيز وتطوير الذات</h2>'
                      '<p class="note">كتب تحفيز وتطوير ذات: اللي ملكه العام بنص كامل مترجم، '
                      'واللي لسه محفوظ الحقوق بفهرس ونبذة ولينك المصدر القانوني — بدون نص مترجم.</p>'
                      + status_line +
                      f'<div class="cardlist">{shelf_cards}</div>')
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon,
                      ogimg=SITE + '/logo.jpg', extra='')
    out += f'''<main class="wrap">
  <p class="crumb"><a href="/">رواق</a> › ركن المترجم</p>
  <div class="hero">
    <h1 class="bt">ركن المترجم</h1>
    <p class="sub">ترجمة: السيد إبراهيم</p>
    <p class="meta">{plural(len(books), "عمل واحد", "عملان", "أعمال", "عملًا")} · ترجمات كاملة، لا مقتطفات</p>
  </div>
  <p class="note">كل عمل هنا مترجم كاملًا من أصله الأجنبي، وأصله في الملك العام: مؤلفه متوفى قبل ١٩٥٦، والنص الأصلي متاح للجميع. كل صفحة فيها النص الكامل، ونبذة، وفهرس، ولينك الأصل الذي تُرجم منه.</p>
  <div class="cardlist">{cards}</div>
  {shelf_html}
</main>
'''
    return out + FOOT


def main():
    OUT.mkdir(exist_ok=True)
    AUTH.mkdir(exist_ok=True)
    seen, books = set(), []
    for d in SRC_DIRS:
        if not d.is_dir():
            continue
        for p in sorted(d.glob('*.md')):
            b = read_book(p)
            if b['slug'] in seen:
                continue
            seen.add(b['slug'])
            books.append(b)
    hold_path = ROOT / 'data' / 'tarjama-hold.json'
    held = set()
    if hold_path.exists():
        held = set(json.loads(hold_path.read_text(encoding='utf-8')).get('slugs', []))
    if held:
        books = [b for b in books if b['slug'] not in held]
        print('held:', ', '.join(sorted(held)))
    books.sort(key=lambda b: b['title_ar'])
    (OUT / 'tarjama.css').write_text(CSS, encoding='utf-8')
    for b in books:
        if str(b.get('index_only','')).lower() not in ('1','true','yes'):
            fp = str(b.get('first_published','') or '')[:4]
            dy = str(b.get('author_death','') or '')[:4]
            if fp.isdigit() and int(fp) > 1930:
                print('GUARD: index_only enforced for', b['slug'], fp)
                b['index_only'] = 'true'
            elif dy.isdigit() and int(dy) >= 1956:
                print('GUARD: index_only enforced (author died', dy + ') for', b['slug'])
                b['index_only'] = 'true'
    index = []
    by_author = {}
    for b in books:
        (OUT / f"{b['slug']}.html").write_text(book_page(b), encoding='utf-8')
        bdir = OUT / b['slug']
        bdir.mkdir(exist_ok=True)
        if str(b.get('index_only','')).lower() not in ('1','true','yes'):
            for i in range(len(b['chapters'])):
                (bdir / f'chapter-{i+1}.html').write_text(chapter_page(b, i), encoding='utf-8')
        by_author.setdefault(b['author_slug'], []).append(b)
        index.append({k: b[k] for k in ('slug', 'title_ar', 'title_en', 'author_ar',
                                        'author_slug', 'author_death', 'source_url',
                                        'words_ar', 'words_src', 'first_published', 'blurb',
                                        'shelf', 'index_only')
                      if k in b})
    for slug, items in by_author.items():
        b0 = items[0]
        (AUTH / f'{slug}.html').write_text(
            author_page(slug, b0['author_ar'], b0.get('author_en', ''),
                        b0.get('author_birth', ''), b0.get('author_death', ''), items),
            encoding='utf-8')
    (OUT / 'index.html').write_text(index_page(books), encoding='utf-8')
    (ROOT / 'data' / 'translations.json').write_text(
        json.dumps({'count': len(index), 'generated': TODAY, 'books': index},
                   ensure_ascii=False, indent=1), encoding='utf-8')

    # refresh tarjama URLs in sitemap.xml
    sm_path = ROOT / 'sitemap.xml'
    sm = sm_path.read_text(encoding='utf-8')
    sm = re.sub(r'\s*<url><loc>https://riwaq\.itqan-ifrs\.com/tarjama/[^<]*</loc>.*?</url>', '', sm)
    urls = [f'{SITE}/tarjama/'] + [f'{SITE}/tarjama/{b["slug"]}.html' for b in books] \
        + [f'{SITE}/tarjama/author/{s}.html' for s in by_author] \
        + [f'{SITE}/tarjama/{b["slug"]}/chapter-{i+1}.html'
           for b in books
           if str(b.get('index_only', '')).lower() not in ('1', 'true', 'yes')
           for i in range(len(b['chapters']))]
    block = ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls)
    sm = sm.replace('</urlset>', block + '\n</urlset>')
    sm_path.write_text(sm, encoding='utf-8')
    print(f'books={len(books)} authors={len(by_author)} chapter_pages={sum(len(b["chapters"]) for b in books)} urls_added={len(urls)}')
    for b in books:
        print(' -', b['slug'], b['words_ar'], 'words')


if __name__ == '__main__':
    _rc = main()
    import build_footer
    build_footer.main()
    sys.exit(_rc)
