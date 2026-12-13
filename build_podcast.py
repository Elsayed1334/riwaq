#!/usr/bin/env python3
# Build podcast episode data from books that have full texts on the site.
import json, os, re

SITE = '/downloads/riwaq-site'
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

def first_paras(text, target=380):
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

json.dump(episodes, open(f'{SITE}/data/podcast.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('episodes', len(episodes), 'total words', sum(e['words'] for e in episodes),
      'total secs', sum(e['secs'] for e in episodes))
