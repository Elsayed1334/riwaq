#!/usr/bin/env python3
"""Remove every OpenITI CC BY-NC-SA (non-commercial) book from Riwaq in one command.

Dry run (default) prints what would happen:
    python3 scripts/remove_openiti.py

Apply (removes from data/books.json, data/nc-ids.json and the public texts repo):
    python3 scripts/remove_openiti.py --apply

After --apply, commit + push both repos (the site and Elsayed1334/riwaq-texts-pd).
"""
import json
import os
import sys

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = os.path.join(SITE, 'data', 'books.json')
NCIDS = os.path.join(SITE, 'data', 'nc-ids.json')
TEXTS = '/downloads/riwaq-texts-pd/texts'
TEXTS_LOCAL = '/downloads/riwaq-texts/texts'


def main():
    apply_ = '--apply' in sys.argv
    books = json.load(open(BOOKS, encoding='utf-8'))
    nc = [b for b in books if b.get('nc') or b.get('license') == 'openiti-nc'
          or b.get('provider') == 'OpenITI']
    print('NC books found: %d of %d' % (len(nc), len(books)))
    print('words in them : %d' % sum(int(b.get('words') or 0) for b in nc))
    files = [os.path.join(TEXTS, b['id'] + '.json') for b in nc]
    present = [f for f in files if os.path.exists(f)]
    print('text files in the public repo: %d of %d' % (len(present), len(files)))
    if not apply_:
        print('DRY RUN — nothing changed. Re-run with --apply to remove them.')
        return 0
    keep = [b for b in books if not (b.get('nc') or b.get('license') == 'openiti-nc'
                                     or b.get('provider') == 'OpenITI')]
    json.dump(keep, open(BOOKS, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({'count': 0, 'ids': []}, open(NCIDS, 'w', encoding='utf-8'))
    removed = 0
    for f in files:
        for path in (f, f.replace(TEXTS, TEXTS_LOCAL)):
            if os.path.exists(path):
                os.remove(path)
                removed += 1
    print('removed: %d books, %d text files. library now %d.' % (len(nc), removed, len(keep)))
    print('next: git -C %s commit -am "remove OpenITI NC books" && push (site + riwaq-texts-pd)' % SITE)
    return 0


if __name__ == '__main__':
    sys.exit(main())
