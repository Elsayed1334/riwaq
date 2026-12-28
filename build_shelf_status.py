#!/usr/bin/env python3
"""حالة رف التحفيز وتطوير الذات: المؤهّل مقابل المنشور — من مصدر رسمي لا من الذاكرة.

المصدر: data/translations-queue-psych.json (مرشحون من كتالوج جوتنبرج، مؤلفهم متوفى ≤١٩٥٥،
والنص الأصلي متاح كاملًا) مقابل ملفات tarjama/books/*.md المنشورة فعلًا.
يكتب data/tarjama-shelf-status.json ويستخدمه build_tarjama لعرض سطر واحد على الرف.
"""
import glob, json, re, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
QUEUE = ROOT / 'data' / 'translations-queue-psych.json'
OUT = ROOT / 'data' / 'tarjama-shelf-status.json'
SHELF = 'التحفيز وتطوير الذات'
DEATH_MAX = 1955  # وفاة +٧٠ سنة (٢٠٢٦)


def norm(s):
    return re.sub(r'[^a-z0-9]+', '', (s or '').lower())


def published():
    rows = {}
    for f in glob.glob(str(ROOT / 'tarjama' / 'books' / '*.md')):
        t = open(f, encoding='utf-8').read()
        g = lambda k: (re.search(r'^' + k + r':\s*(.+)$', t, re.M).group(1).strip()
                       if re.search(r'^' + k + r':\s*(.+)$', t, re.M) else '')
        slug = g('slug')
        if not slug:
            continue
        full = bool(g('words_ar')) or bool(g('chapters'))
        rows[norm(g('title_en'))] = {'slug': slug, 'shelf': SHELF in g('shelf'), 'full': full,
                                     'title_en': g('title_en')}
    return rows


def main():
    q = json.loads(QUEUE.read_text(encoding='utf-8'))
    pub = published()
    eligible, done_full, done_blurb, remaining = [], [], [], []
    for b in q.get('books', []):
        if b.get('status') != 'verified':
            continue
        d = b.get('author_death')
        if not isinstance(d, int) or d > DEATH_MAX:
            continue
        row = pub.get(norm(b.get('title_en')))
        rec = {'title_en': b.get('title_en'), 'author_en': b.get('author_en'),
               'author_death': d, 'gutenberg_id': b.get('gutenberg_id'), 'source_url': b.get('source_url')}
        eligible.append(rec)
        if row and row['full']:
            done_full.append(rec)
        elif row:
            done_blurb.append(rec)
        else:
            remaining.append(rec)
    shelf_full = sum(1 for v in pub.values() if v['shelf'] and v['full'])
    shelf_blurb = sum(1 for v in pub.values() if v['shelf'] and not v['full'])
    data = {
        'generated': datetime.date.today().isoformat(),
        'shelf': SHELF,
        'rule': 'ترجمة كاملة فقط لو: وفاة المؤلف +٧٠ سنة (≤١٩٥٥) والعمل خارج الحقوق في بلد نشره.',
        'sources': {'queue': 'data/translations-queue-psych.json (كتالوج جوتنبرج)',
                    'published': 'tarjama/books/*.md'},
        'eligible': len(eligible),
        'done_full_from_queue': len(done_full),
        'done_blurb_from_queue': len(done_blurb),
        'remaining': len(remaining),
        'shelf_titles_total': shelf_full + shelf_blurb,
        'shelf_full': shelf_full,
        'shelf_blurb': shelf_blurb,
        'remaining_titles': [r['title_en'] for r in remaining],
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"eligible={data['eligible']} full={data['done_full_from_queue']} "
          f"blurb={data['done_blurb_from_queue']} remaining={data['remaining']} "
          f"| shelf_total={data['shelf_titles_total']} (full {shelf_full} / blurb {shelf_blurb})")


if __name__ == '__main__':
    main()
