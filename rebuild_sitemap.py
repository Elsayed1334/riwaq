#!/usr/bin/env python3
"""إعادة بناء sitemap.xml من ملفات الموقع (regenerate، مش patch).

الخريطة = صفحات محورية + قائمة الحماية (أي صفحة ظهرت في Search Console) +
          أفضل ٢٠٠ صفحة كتاب/ترجمة (rolling top 200).

ترتيب أفضل ٢٠٠: عدد الروابط الداخلية اللي بتشاور على الصفحة، وبعدها الأحدث إضافة.
الترتيب بيتحفظ في data/sitemap-top200.json ويفضل ثابت؛ للتحديث: python3 rebuild_sitemap.py --refresh
الباقي يخرج من الخريطة فقط — الصفحات تفضل شغالة ومفهرسة، بدون أي noindex.
"""
import os, re, sys, json, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = 'https://riwaq.itqan-ifrs.com'
KEEP_FILE = ROOT / 'data' / 'sitemap-keep.txt'
TOP_FILE = ROOT / 'data' / 'sitemap-top200.json'
TOP_N = 200
HUBS = {'/', '/tarjama/', '/kitab/', '/mawsu3a/', '/podcast/'}
SKIP_DIRS = {'.git', 'assets', 'img', 'audio', 'data', 'download', 'fonts', 'thumb'}

HREF_RE = re.compile(r'href="(?:' + re.escape(SITE) + r')?/([^"#?]*)"')


def walk_pages():
    urls = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = Path(dirpath).relative_to(ROOT)
        parts = rel.parts
        if parts and parts[0] in SKIP_DIRS:
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
        for f in filenames:
            if not f.endswith('.html') or f == '404.html':
                continue
            p = (rel / f).as_posix()
            u = '/' if p == 'index.html' else ('/' + rel.as_posix() + '/' if f == 'index.html' else '/' + p)
            urls[u] = os.path.getmtime(os.path.join(dirpath, f))
    return urls


def link_scores():
    """عدد الروابط الداخلية الواردة لكل صفحة."""
    score = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        if '.git' in dirpath:
            continue
        for f in filenames:
            if not f.endswith('.html'):
                continue
            try:
                text = open(os.path.join(dirpath, f), encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            for m in HREF_RE.finditer(text):
                t = m.group(1)
                if not t:
                    continue
                key = '/' + t
                if key.endswith('/index.html'):
                    key = key[:-len('index.html')]
                score[key] = score.get(key, 0) + 1
    return score


def load_keep():
    if not KEEP_FILE.exists():
        return set()
    keep = set()
    for line in KEEP_FILE.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith(SITE):
            line = line[len(SITE):] or '/'
        keep.add(line)
    return keep


def is_item(u):
    # pool الترتيب: التراجم والموسوعة فقط — صفحات /kitab/ بتدخل كلها على طول
    return bool(re.match(r'^/(tarjama|mawsu3a)/[^/].*', u)) and u not in HUBS


def build_top(pages):
    links = link_scores()
    items = [(u, links.get(u, 0), m) for u, m in pages.items() if is_item(u)]
    items.sort(key=lambda x: (-x[1], -x[2], x[0]))
    top = [u for u, _, _ in items[:TOP_N]]
    TOP_FILE.write_text(json.dumps({'generated': datetime.date.today().isoformat(), 'count': len(top), 'urls': top},
                                   ensure_ascii=False, indent=1), encoding='utf-8')
    return top


def main():
    pages = walk_pages()
    keep = load_keep()
    refresh = '--refresh' in sys.argv
    if refresh or not TOP_FILE.exists():
        top = build_top(pages)
        print('top200 recomputed')
    else:
        top = json.loads(TOP_FILE.read_text(encoding='utf-8'))['urls']
    kitab_all = {u for u in pages if u.startswith('/kitab/') and u.endswith('.html')}
    selected = set(HUBS) | kitab_all | (keep & set(pages)) | (set(top) & set(pages))
    kept = [u for u in pages if u in selected]
    kept.sort(key=lambda u: (u != '/', u not in HUBS, u))
    today = datetime.date.today().isoformat()
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in kept:
        pri = '1.0' if u == '/' else ('0.9' if u in HUBS else '0.7')
        out.append(f'  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod><priority>{pri}</priority></url>')
    out.append('</urlset>')
    (ROOT / 'sitemap.xml').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'pages_on_disk={len(pages)} keep={len(keep)} top={len(top)} kitab={len(kitab_all)} in_sitemap={len(kept)} dropped={len(pages)-len(kept)}')


if __name__ == '__main__':
    main()
