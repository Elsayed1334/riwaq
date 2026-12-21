#!/usr/bin/env python3
"""Build data/audio_index.json (per-book clips) and mirror a compact audio field onto books.json."""
import json, os, re, subprocess


def dur(path):
    try:
        out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                              '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
        return int(round(float(out)))
    except Exception:
        return int(os.path.getsize(path) * 8 / 40000)

SITE = '/downloads/riwaq-site'
books = json.load(open(f'{SITE}/data/books.json', encoding='utf-8'))
eps = json.load(open(f'{SITE}/data/podcast.json', encoding='utf-8'))
byid = {b['id']: b for b in books}


def norm(s):
    return re.sub(r'[^\w\u0600-\u06FF]+', '', s or '')


bytitle, byauthor = {}, {}
for b in books:
    bytitle.setdefault(norm(b['title']), b)
    byauthor.setdefault(norm(b['author']), []).append(b)

OVERRIDE = {'وصايا الملوك': 'وصايا-الملوك-وصية-عريب-بن-زهير-8852'}
AUTHOR_HINT = {'ديوان ابن الرومي': 'ابن الرومي', 'ديوان أبي تمام': 'أبو تمام', 'ديوان الشريف الرضي': 'الشريف الرضي'}


def find_book(e):
    raw = e.get('book') or ''
    if OVERRIDE.get(raw):
        return byid.get(OVERRIDE[raw])
    if raw in AUTHOR_HINT:
        lst = byauthor.get(norm(AUTHOR_HINT[raw]))
        if lst:
            return lst[0]
    b = byid.get(raw) or bytitle.get(norm(raw))
    if b:
        return b
    head = (e.get('title_ar') or '').split('—')[0].split(':')[0]
    return bytitle.get(norm(head))


index, skipped = {}, []

adir = f'{SITE}/dl/audio'
parts_present = set()
if os.path.isdir(adir):
    for f in os.listdir(adir):
        m = re.match(r'^(.*)-(\d{2})\.mp3$', f)
        if m and m.group(1) in byid:
            parts_present.add(m.group(1))
if os.path.isdir(adir):
    for f in sorted(os.listdir(adir)):
        if not f.endswith('.mp3'):
            continue
        # legacy whole-book file next to split parts: keep it for old links, index the parts
        if f[:-4] in parts_present:
            continue
        bid = f[:-4]
        part = None
        if bid not in byid:
            m = re.match(r'^(.*)-(\d{2})$', bid)
            if not m or m.group(1) not in byid:
                continue
            bid, part = m.group(1), int(m.group(2))
        secs = dur(f'{adir}/{f}')
        label = 'الفصل الأول (تسجيل كامل)' if part is None else f'الجزء {part}'
        index.setdefault(bid, []).append({'t': label, 'src': 'dl/audio/' + f, 'secs': secs,
                                          'kind': 'chapter', 'part': part})

for e in eps:
    if not e.get('audio'):
        continue
    b = find_book(e)
    if not b:
        skipped.append(e['id'])
        continue
    index.setdefault(b['id'], []).append({'t': e['title_ar'], 'src': e['audio'], 'secs': e.get('secs', 0), 'kind': 'episode', 'ep': e['id']})

out = {}
for bid, clips in index.items():
    clips.sort(key=lambda c: (c['kind'] != 'chapter', c.get('part') or 0, c.get('ep') or ''))
    multi = len([c for c in clips if c['kind'] == 'chapter']) > 1
    label = 'تسجيل كامل للكتاب (أجزاء)' if multi else clips[0]['t']
    out[bid] = {
        'src': clips[0]['src'],
        'secs': sum(c['secs'] for c in clips),
        'n': len(clips),
        'label_ar': label,
        'label_en': label,
        'clips': [{'t': c['t'], 'src': c['src'], 'secs': c['secs']} for c in clips],
    }

json.dump(out, open(f'{SITE}/data/audio_index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

for b in books:
    a = out.get(b['id'])
    if a:
        b['audio'] = {'src': a['src'], 'secs': a['secs'], 'n': a['n'],
                      'label_ar': a['label_ar'], 'label_en': a['label_en'], 'clips': a['clips']}
    else:
        b.pop('audio', None)
json.dump(books, open(f'{SITE}/data/books.json', 'w', encoding='utf-8'), ensure_ascii=False)

mins = sum(v['secs'] for v in out.values()) / 60
print('books with audio', len(out), 'of', len(books), '| clips', sum(v['n'] for v in out.values()),
      '| minutes', round(mins, 1), '| without audio', len(books) - len(out))
print('unlinked episodes', len(skipped))
