#!/usr/bin/env python3
"""Add new podcast episodes from a scripts file, and attach recorded mp3 files.

Usage:
  python3 add_episodes.py add /tmp/eps1.json      # append episodes (no audio yet)
  python3 add_episodes.py attach                   # attach any dl/podcast/<ep-id>.mp3
  python3 add_episodes.py list
"""
import json, os, subprocess, sys, re

SITE = '/downloads/riwaq-site'
POD = f'{SITE}/data/podcast.json'
AUD = f'{SITE}/dl/podcast'


def load():
    return json.load(open(POD, encoding='utf-8'))


def save(eps):
    json.dump(eps, open(POD, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout.strip()
    return int(round(float(out or 0))), os.path.getsize(path)


def add(src):
    eps = load()
    have = {e['title_ar'] for e in eps}
    scripts = json.load(open(src, encoding='utf-8'))
    start = len(eps) + 1
    for i, s in enumerate(scripts):
        if s['title'] in have:
            continue
        eps.append({
            'id': 'ep-%d' % (start + i),
            'book': s.get('book', ''),
            'section': s.get('section', 'turath'),
            'title_ar': s['title'],
            'title_en': s['title'],
            'desc_ar': s['body'].strip()[:600],
            'desc_en': s['body'].strip()[:600],
            'script_ar': s['body'].strip(),
            'script_en': s['body'].strip(),
            'source': s.get('source', ''),
            'words': len(s['body'].split()),
            'secs': 0,
        })
    save(eps)
    print('episodes now', len(eps))


def attach():
    eps = load()
    n = 0
    for e in eps:
        for cand in (f"{AUD}/{e['id']}.mp3", f"{AUD}/{e['id']}-1.mp3"):
            if os.path.exists(cand) and os.path.getsize(cand) > 5000:
                dur, size = probe(cand)
                e['audio'] = 'dl/podcast/' + os.path.basename(cand)
                e['secs'] = dur
                e['bytes'] = size
                n += 1
                print('attached', e['id'], dur, 's', size // 1024, 'KB')
                break
    save(eps)
    print('attached', n, 'episodes with audio', sum(1 for e in eps if e.get('audio')))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'list'
    if cmd == 'add':
        add(sys.argv[2])
    elif cmd == 'attach':
        attach()
    else:
        eps = load()
        print('episodes', len(eps), 'with audio', sum(1 for e in eps if e.get('audio')))
