#!/usr/bin/env python3
# Build podcast episode data from books that have full texts on the site.
import json, os, re, sys
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime

SITE = '/downloads/riwaq-site'

BASE = 'https://elsayed1334.github.io/riwaq/'
OWNER_NAME = 'رواق'
OWNER_EMAIL = 'elsayedi870@icloud.com'
PUB_START = datetime(2026, 11, 1, 9, 0, tzinfo=timezone(timedelta(hours=3)))


def xesc(s):
    return (str(s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;'))


def hhmmss(secs):
    secs = int(secs or 0)
    h, rem = divmod(secs, 3600)
    m, sec = divmod(rem, 60)
    return f'{h}:{m:02d}:{sec:02d}'


def write_rss(episodes):
    """Write podcast.xml. Single source of truth for the feed: run with --rss-only."""
    eps = [e for e in episodes if e.get('audio')]
    items = []
    for i, e in enumerate(eps):
        pub = PUB_START + timedelta(days=i)
        desc_html = xesc(e['desc_ar'])
        items.append((i + 1, f"""    <item>
      <title>{xesc(e['title_ar'])}</title>
      <itunes:title>{xesc(e['title_ar'])}</itunes:title>
      <description><![CDATA[<p>{desc_html}</p><p>المدة: {hhmmss(e.get('secs', 0))} — بودكاست رواق، نصوص من الملكية العامة.</p>]]></description>
      <link>{BASE}#/podcast</link>
      <guid isPermaLink="false">riwaq-{xesc(e['id'])}</guid>
      <pubDate>{format_datetime(pub)}</pubDate>
      <enclosure url="{BASE}{xesc(e['audio'])}" length="{int(e.get('bytes', 0))}" type="audio/mpeg"/>
      <itunes:author>رواق</itunes:author>
      <itunes:duration>{hhmmss(e.get('secs', 0))}</itunes:duration>
      <itunes:explicit>false</itunes:explicit>
      <itunes:episode>{i + 1}</itunes:episode>
      <itunes:episodeType>full</itunes:episodeType>
      <itunes:image href="{BASE}cover-3000.jpg"/>
    </item>"""))
    items = [x[1] for x in reversed(items)]
    last = format_datetime(datetime.now(timezone(timedelta(hours=3))))
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>بودكاست رواق</title>
    <link>{BASE}#/podcast</link>
    <atom:link href="{BASE}podcast.xml" rel="self" type="application/rss+xml"/>
    <description>حلقات عن الكتب والروايات والقصص: تعريف بالعمل ثم قراءة من نصه. كل النصوص من الملكية العامة أو بترخيص حر.</description>
    <language>ar</language>
    <copyright>رواق — نصوص من الملكية العامة</copyright>
    <lastBuildDate>{last}</lastBuildDate>
    <generator>riwaq build_podcast.py</generator>
    <itunes:author>رواق</itunes:author>
    <itunes:summary>حلقات عن الكتب والروايات والقصص: تعريف بالعمل ثم قراءة من نصه.</itunes:summary>
    <itunes:owner>
      <itunes:name>{xesc(OWNER_NAME)}</itunes:name>
      <itunes:email>{xesc(OWNER_EMAIL)}</itunes:email>
    </itunes:owner>
    <itunes:image href="{BASE}cover-3000.jpg"/>
    <itunes:category text="Arts">
      <itunes:category text="Books"/>
    </itunes:category>
    <itunes:explicit>false</itunes:explicit>
    <itunes:type>episodic</itunes:type>
{chr(10).join(items)}
  </channel>
</rss>
"""
    open(f'{SITE}/podcast.xml', 'w', encoding='utf-8').write(xml)
    print('rss episodes', len(eps), 'bytes', os.path.getsize(f'{SITE}/podcast.xml'))
if '--rss-only' in sys.argv:
    _eps = json.load(open(f'{SITE}/data/podcast.json', encoding='utf-8'))
    write_rss(_eps)
    sys.exit(0)

books = json.load(open(f'{SITE}/data/books.json', encoding='utf-8'))
i18n = json.load(open(f'{SITE}/data/i18n.json', encoding='utf-8'))

PICKS = [
    'كليلة ودمنة', 'البخلاء', 'مقدمة ابن خلدون', 'رسالة الغفران', 'حي بن يقظان',
    'رحلة ابن بطوطة', 'الأيام', 'حديث عيسى بن هشام', 'البيان والتبيين', 'طوق الحمامة',
    'ألف ليلة وليلة', 'كليلة ودمنة', 'المستطرف', 'نفح الطيب', 'العقد الفريد',
    'الأغاني', 'الحيوان', 'البصائر والذخائر', 'الإمتاع والمؤانسة', 'المواقف',
]

def norm(s):
    return re.sub(r'[^\w\u0600-\u06FF]+', '', s or '')

def first_paras(text, target=150):
    out, n = [], 0
    for ch in text['chapters']:
        for p in ch['p']:
            p = p.strip()
            if len(p) < 60:
                continue
            out.append(p)
            n += len(p.split())
            if n >= target:
                return ch['t'], out
    return text['chapters'][0]['t'], out

episodes = []
used = set()
cands = [b for b in books if b.get('chapters') and b['words'] > 2000]
def find(want):
    w = norm(want)
    for x in cands:
        if x['id'] in used:
            continue
        if norm(x['title']) == w:
            return x
    for x in cands:
        if x['id'] in used:
            continue
        if w and w in norm(x['title']):
            return x
    return None
for want in PICKS:
    b = find(want)
    if not b:
        continue
    used.add(b['id'])
    try:
        text = json.load(open(f"{SITE}/data/texts/{b['id']}.json", encoding='utf-8'))
    except Exception:
        continue
    chapter, paras = first_paras(text)
    en = i18n.get(b['id'], {})
    title_en = en.get('title_en') or b['title']
    author_en = en.get('author_en') or b['author']
    desc_ar = (en.get('desc_ar') or '').strip()
    desc_en = (en.get('desc_en') or '').strip()
    intro_ar = (f"حلقة عن {b['title']} لـ{b['author']}. {desc_ar} النص كامل على رواق، "
                f"{b['words']:,} كلمة. نقرأ منها فصل «{chapter}».")
    intro_en = (f"An episode on {title_en} by {author_en}. {desc_en} The full text runs to "
                f"{b['words']:,} words and is free on Riwaq. The passage that follows is read in Arabic.")
    body = '\n'.join(paras)
    episodes.append({
        'id': 'ep-' + str(len(episodes) + 1),
        'book': b['id'],
        'section': b['section'],
        'title_ar': f"{b['title']} — {chapter}",
        'title_en': f'{title_en} — {chapter}',
        'desc_ar': intro_ar,
        'desc_en': intro_en,
        'chapter': chapter,
        'script_ar': intro_ar + '\n\n' + body,
        'script_en': intro_en,
        'words': len((intro_ar + ' ' + body).split()),
        'secs': int(len((intro_ar + ' ' + body).split()) / 2.6),
    })

# fill up to 40 episodes with the biggest remaining full texts
while len(episodes) < 40:
    pool = [b for b in cands if b['id'] not in used and b['words'] > 12000]
    if not pool:
        break
    b = max(pool, key=lambda x: x['words'])
    used.add(b['id'])
    try:
        text = json.load(open(f"{SITE}/data/texts/{b['id']}.json", encoding='utf-8'))
    except Exception:
        break
    chapter, paras = first_paras(text)
    en = i18n.get(b['id'], {})
    desc_ar = (en.get('desc_ar') or '').strip()
    intro_ar = (f"حلقة عن {b['title']} لـ{b['author']}. {desc_ar} نقرأ منها فصل «{chapter}».")
    intro_en = (f"An episode on {en.get('title_en') or b['title']} by {en.get('author_en') or b['author']}. {en.get('desc_en') or ''} The passage that follows is read in Arabic.")
    body = '\n'.join(paras)
    episodes.append({
        'id': 'ep-' + str(len(episodes) + 1), 'book': b['id'], 'section': b['section'],
        'title_ar': f"{b['title']} — {chapter}", 'title_en': f"{en.get('title_en') or b['title']} — {chapter}",
        'desc_ar': intro_ar, 'desc_en': intro_en, 'chapter': chapter,
        'script_ar': intro_ar + '\n\n' + body, 'script_en': intro_en,
        'words': len((intro_ar + ' ' + body).split()), 'secs': int(len((intro_ar + ' ' + body).split()) / 2.6),
    })

# a few foreign-classic episodes (introduction only, no translated text)
for want in ['pride-and-prejudice', 'pg-1342', 'pg-11', 'pg-1661', 'pg-2701', 'pg-174']:
    b = next((x for x in books if x['id'] == want), None)
    if not b:
        continue
    en = i18n.get(b['id'], {})
    desc_ar = (en.get('desc_ar') or '').strip()
    intro_ar = f"حلقة عن {b['title']} لـ{b['author']}. {desc_ar} النص الأصلي الكامل مجاني على مشروع جوتنبرج، ولا ننشر ترجمة عربية حديثة."
    intro_en = f"An episode on {en.get('title_en') or b['title']} by {en.get('author_en') or b['author']}. {en.get('desc_en') or ''} The complete original text is free at Project Gutenberg; we publish no modern Arabic translation."
    episodes.append({
        'id': 'ep-' + b['id'], 'book': b['id'], 'section': b['section'],
        'title_ar': b['title'], 'title_en': en.get('title_en') or b['title'],
        'desc_ar': intro_ar, 'desc_en': intro_en, 'chapter': '',
        'script_ar': intro_ar, 'script_en': intro_en,
        'words': len(intro_ar.split()), 'secs': int(len(intro_ar.split()) / 2.6),
    })

# keep audio already recorded for the same episode id
prev_path = f'{SITE}/data/podcast.json'
if os.path.exists(prev_path):
    try:
        prev = {e['id']: e for e in json.load(open(prev_path, encoding='utf-8'))}
    except Exception:
        prev = {}
    for e in episodes:
        old = prev.get(e['id'])
        if old and old.get('audio') and os.path.exists(f"{SITE}/{old['audio']}"):
            e['audio'] = old['audio']
            e['bytes'] = os.path.getsize(f"{SITE}/{old['audio']}")
            e['secs'] = old.get('secs', e.get('secs', 0))




json.dump(episodes, open(prev_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
write_rss(episodes)
print('episodes', len(episodes), 'total words', sum(e['words'] for e in episodes),
      'total secs', sum(e['secs'] for e in episodes))
