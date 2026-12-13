#!/usr/bin/env python3
"""Turn the locally cached Arabic Wikisource wikitext into clean book texts."""
import json, re, html

SRC = '/downloads/riwaq-data/ws_texts.json'
SITE = '/downloads/riwaq-site'
OUT = '/downloads/riwaq-data/ws_local_books.json'

books = {b['title']: b for b in json.load(open(f'{SITE}/data/books.json', encoding='utf-8'))}
raw = json.load(open(SRC, encoding='utf-8'))


def strip_templates(s):
    for _ in range(12):
        new = re.sub(r'\{\{[^{}]*\}\}', '', s, flags=re.S)
        if new == s:
            break
        s = new
    return s


def to_text(wt):
    wt = re.sub(r'<ref[^>]*>.*?</ref>', ' ', wt, flags=re.S | re.I)
    wt = re.sub(r'<!--.*?-->', ' ', wt, flags=re.S)
    wt = strip_templates(wt)
    wt = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', wt)
    wt = re.sub(r'\[https?://\S+ ?([^\]]*)\]', r'\1', wt)
    wt = re.sub(r"'''''|'''|''", '', wt)
    wt = re.sub(r'<[^>]+>', ' ', wt)
    wt = html.unescape(wt)
    return wt


def parse(wt, title):
    txt = to_text(wt)
    chapters = []
    cur = {'t': title, 'p': []}
    for line in txt.split('\n'):
        l = re.sub(r'\s+', ' ', line).strip()
        if not l:
            continue
        m = re.match(r'^=+\s*(.*?)\s*=+$', l)
        if m and m.group(1):
            if cur['p']:
                chapters.append(cur)
            cur = {'t': m.group(1)[:120], 'p': []}
            continue
        if l.startswith(('|', '!', '{|', '|-', '|}')):
            continue
        if len(l) < 40:
            continue
        cur['p'].append(l)
    if cur['p']:
        chapters.append(cur)
    chapters = [c for c in chapters if len(' '.join(c['p'])) > 150]
    if not chapters:
        return None
    words = sum(len(' '.join(c['p']).split()) for c in chapters)
    paras = sum(len(c['p']) for c in chapters)
    return {'chapters': chapters, 'words': words, 'paras': paras}


def author_of(wt):
    m = re.search(r'\|\s*(?:مؤلف|المؤلف|كاتب)\s*=\s*([^\|\n\}]+)', wt)
    if not m:
        return ''
    a = re.sub(r'\[\[|\]\]', '', m.group(1)).strip()
    return re.sub(r'\s+', ' ', a)[:60]


out = []
for title, chunks in raw.items():
    if title in books:
        continue
    wt = '\n'.join(c[1] if isinstance(c, (list, tuple)) and len(c) > 1 else str(c) for c in chunks)
    p = parse(wt, title)
    if not p or p['words'] < 1500 or p['paras'] < 5:
        continue
    out.append({
        'title': title,
        'author': author_of(wt) or 'غير معروف',
        'section': 'turath',
        'topic': 'تراث عربي',
        'source': 'https://ar.wikisource.org/wiki/' + title.replace(' ', '_'),
        'chapters': p['chapters'],
        'words': p['words'],
        'paras': p['paras'],
    })

json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('accepted', len(out), 'of', len(raw), 'total words', sum(b['words'] for b in out))
for b in out:
    print(' -', b['title'], b['words'], 'words', len(b['chapters']), 'ch', '|', b['author'])
