#!/usr/bin/env python3
# Build the full Gutenberg catalogue (metadata only, public domain) as chunked JSON.
import csv, json, os, re, unicodedata

SRC = '/downloads/riwaq-data/pg_catalog.csv'
OUT = '/downloads/riwaq-site/data/cat'
os.makedirs(OUT, exist_ok=True)

LANG = {
    'en': ('الإنجليزية', 'English'), 'fr': ('الفرنسية', 'French'), 'de': ('الألمانية', 'German'),
    'es': ('الإسبانية', 'Spanish'), 'it': ('الإيطالية', 'Italian'), 'pt': ('البرتغالية', 'Portuguese'),
    'nl': ('الهولندية', 'Dutch'), 'fi': ('الفنلندية', 'Finnish'), 'sv': ('السويدية', 'Swedish'),
    'hu': ('المجرية', 'Hungarian'), 'zh': ('الصينية', 'Chinese'), 'el': ('اليونانية', 'Greek'),
    'la': ('اللاتينية', 'Latin'), 'ru': ('الروسية', 'Russian'), 'da': ('الدنماركية', 'Danish'),
    'no': ('النرويجية', 'Norwegian'), 'pl': ('البولندية', 'Polish'), 'cs': ('التشيكية', 'Czech'),
    'tr': ('التركية', 'Turkish'), 'he': ('العبرية', 'Hebrew'), 'ar': ('العربية', 'Arabic'),
    'ja': ('اليابانية', 'Japanese'), 'ca': ('الكاتالونية', 'Catalan'), 'eo': ('الإسبرانتو', 'Esperanto'),
    'tl': ('التاغالوغية', 'Tagalog'), 'af': ('الأفريكانية', 'Afrikaans'), 'ro': ('الرومانية', 'Romanian'),
    'bg': ('البلغارية', 'Bulgarian'), 'hi': ('الهندية', 'Hindi'), 'id': ('الإندونيسية', 'Indonesian'),
}

def clean_author(raw):
    raw = (raw or '').strip()
    if not raw:
        return '', 0
    first = raw.split(';')[0].strip()
    died = 0
    m = re.search(r',?\s*(\d{3,4})(?:\s*-\s*\d{3,4})?\s*$', first)
    if m:
        died = int(m.group(1))
        first = first[:m.start()].strip()
    if ',' in first:
        last, _, rest = first.partition(',')
        first = (rest.strip() + ' ' + last.strip()).strip()
    first = re.sub(r'\s+', ' ', first).strip(' ,')
    return first, died

rows = []
seen = set()
with open(SRC, encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        if r['Type'] != 'Text':
            continue
        try:
            gid = int(r['Text#'])
        except ValueError:
            continue
        if gid in seen:
            continue
        seen.add(gid)
        title = re.sub(r'\s+', ' ', (r['Title'] or '').strip())
        if not title:
            continue
        author, died = clean_author(r['Authors'])
        lang = re.split(r'[^a-zA-Z]', (r['Language'] or 'en'))[0].lower() or 'en'
        year = (r['Issued'] or '')[:4]
        shelf = (r['Bookshelves'] or '') + ' ' + (r['Subjects'] or '')
        subj = ''
        for code, keys in (('history', ('History', 'Historical', 'Chronolog')), ('religion', ('Religion', 'Theology', 'Bible', 'Islam', 'Christian', 'Jewish', 'Quran')),
                           ('science', ('Science', 'Mathematics', 'Astronomy', 'Physics', 'Chemistry', 'Medicine', 'Natural history', 'Engineering')),
                           ('philosophy', ('Philosophy', 'Ethics', 'Logic')), ('poetry', ('Poetry', 'Poems')), ('literature', ('Fiction', 'Literature', 'Drama', 'Short stories'))):
            if any(k.lower() in shelf.lower() for k in keys):
                subj = code
                break
        rows.append([gid, title[:160], author[:70], lang, int(year) if year.isdigit() else 0, died, subj])

by_lang = {}
for row in rows:
    by_lang.setdefault(row[3], []).append(row)

manifest = {'total': len(rows), 'langs': []}
for code, items in sorted(by_lang.items(), key=lambda kv: -len(kv[1])):
    items.sort(key=lambda x: x[1].lower())
    CH = 6000
    chunks = [items[i:i + CH] for i in range(0, len(items), CH)]
    for n, ch in enumerate(chunks, 1):
        with open(os.path.join(OUT, f'{code}-{n}.json'), 'w', encoding='utf-8') as fh:
            json.dump(ch, fh, ensure_ascii=False, separators=(',', ':'))
    ar, en = LANG.get(code, (code, code))
    manifest['langs'].append({'code': code, 'ar': ar, 'en': en, 'count': len(items), 'chunks': len(chunks)})

with open(os.path.join(OUT, 'manifest.json'), 'w', encoding='utf-8') as fh:
    json.dump(manifest, fh, ensure_ascii=False, separators=(',', ':'))

print('catalog entries:', len(rows), 'languages:', len(manifest['langs']))
print('top:', [(l['code'], l['count'], l['chunks']) for l in manifest['langs'][:6]])
print('bytes:', sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)))
