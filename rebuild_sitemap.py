#!/usr/bin/env python3
"""إعادة بناء sitemap.xml من ملفات الموقع نفسها (regenerate، مش patch).

القاعدة: يفضل في الخريطة أي رابط ظهر في Search Console خلال ٢٨ يوم
(القائمة في data/sitemap-keep.txt) + صفحات الأقسام الرئيسية.
الباقي يخرج من الخريطة فقط — الصفحات نفسها تفضل شغالة ومفهرسة عادي.
"""
import os, re, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = 'https://riwaq.itqan-ifrs.com'
KEEP_FILE = ROOT / 'data' / 'sitemap-keep.txt'
HUBS = {'/', '/tarjama/', '/kitab/', '/mawsu3a/', '/podcast/'}
SKIP_DIRS = {'.git', 'assets', 'img', 'audio', 'data', 'download', 'fonts', 'thumb'}


def walk_pages():
    urls = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = Path(dirpath).relative_to(ROOT)
        parts = rel.parts
        if parts and parts[0] in SKIP_DIRS:
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
        for f in filenames:
            if not f.endswith('.html'):
                continue
            if f in ('404.html',):
                continue
            p = (rel / f).as_posix()
            if p == 'index.html':
                u = '/'
            elif f == 'index.html':
                u = '/' + rel.as_posix() + '/'
            else:
                u = '/' + p
            urls.append(u)
    return sorted(set(urls))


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


def main():
    pages = walk_pages()
    keep = load_keep()
    kept = [u for u in pages if u in keep or u in HUBS]
    dropped = len(pages) - len(kept)
    today = datetime.date.today().isoformat()
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in kept:
        pri = '1.0' if u == '/' else ('0.9' if u in HUBS else '0.6')
        out.append(f'  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod><priority>{pri}</priority></url>')
    out.append('</urlset>')
    (ROOT / 'sitemap.xml').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'pages_on_disk={len(pages)} keep_list={len(keep)} in_sitemap={len(kept)} dropped={dropped}')


if __name__ == '__main__':
    main()
