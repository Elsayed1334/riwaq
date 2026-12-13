#!/usr/bin/env python3
"""Pull full Arabic texts from Arabic Wikisource (free licence CC BY-SA / public domain).

Resumable: keeps state in /downloads/riwaq-data/ws_scrape_state.json so it can be
run in short batches. Output: /downloads/riwaq-data/ws_new_books.json
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

API = 'https://ar.wikisource.org/w/api.php'
UA = {'User-Agent': 'RiwaqLibrary/1.0 (public-domain Arabic library; contact: elsayedi870@icloud.com)'}
DATA = '/downloads/riwaq-data'
STATE = f'{DATA}/ws_scrape_state.json'
OUT = f'{DATA}/ws_new_books.json'

CATS = [
    ('كتب', 'turath', 'كتب عربية'),
    ('كتب تاريخ مطبوعة', 'turath', 'تاريخ'),
    ('كتب إسلامية مطبوعة', 'turath', 'دين'),
    ('كتب دينية', 'turath', 'دين'),
    ('كتب البلدان والجغرافيا والرحلات', 'turath', 'رحلات وجغرافيا'),
    ('كتب أدب عربي مطبوعة', 'turath', 'أدب'),
    ('روايات', 'riwayat', 'روايات'),
    ('كتب مترجمة', 'mutarjama', 'ترجمات قديمة'),
    ('قصص قصيرة', 'qisas', 'قصص قصيرة'),
    ('دواوين', 'shir', 'دواوين'),
    ('كتب مدرسية', 'turath', 'كتب مدرسية'),
    ('روايات عربية', 'riwayat', 'روايات'),
    ('قصص', 'qisas', 'قصص'),
]


LAST = [0.0]


def api(params):
    params = dict(params, format='json', formatversion='2')
    url = API + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(4):
        wait = 1.1 - (time.time() - LAST[0])
        if wait > 0:
            time.sleep(wait)
        LAST[0] = time.time()
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception:
            time.sleep(3 + 4 * attempt)
    return {}


def category_pages(cat, depth=0):
    out = []
    stack = [(cat, 0)]
    seen = set()
    while stack:
        c, d = stack.pop()
        if c in seen:
            continue
        seen.add(c)
        cont = {}
        while True:
            p = {'action': 'query', 'list': 'categorymembers', 'cmtitle': 'تصنيف:' + c,
                 'cmlimit': '500', 'cmtype': 'page|subcat'}
            p.update(cont)
            j = api(p)
            for m in j.get('query', {}).get('categorymembers', []):
                if m['ns'] == 14:
                    if d < depth:
                        stack.append((m['title'].replace('تصنيف:', ''), d + 1))
                else:
                    out.append(m['title'])
            if 'continue' in j:
                cont = j['continue']
            else:
                break
    return out


def clean(html):
    html = re.sub(r'<(script|style|sup|table)[^>]*>.*?</\1>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'<h([23])[^>]*>(.*?)</h\1>', r'\n@@H@@\2\n', html, flags=re.S | re.I)
    html = re.sub(r'<p[^>]*>(.*?)</p>', r'\n\1\n', html, flags=re.S | re.I)
    html = re.sub(r'<li[^>]*>(.*?)</li>', r'\n\1\n', html, flags=re.S | re.I)
    html = re.sub(r'<br\s*/?>', '\n', html, flags=re.I)
    html = re.sub(r'<[^>]+>', '', html)
    import html as H
    html = H.unescape(html)
    lines = [re.sub(r'\s+', ' ', l).strip() for l in html.split('\n')]
    return [l for l in lines if l]


AUTHOR = ['']


def parse_book(title):
    j = api({'action': 'parse', 'page': title, 'prop': 'text', 'disableeditsection': '1'})
    html = j.get('parse', {}).get('text', '')
    if not html:
        return None
    AUTHOR[0] = author_from_html(html)
    lines = clean(html)
    chapters, cur = [], {'t': title, 'p': []}
    for l in lines:
        if l.startswith('@@H@@'):
            h = l[5:].strip()
            if cur['p']:
                chapters.append(cur)
            cur = {'t': h or title, 'p': []}
        elif len(l) > 40:
            cur['p'].append(l)
    if cur['p']:
        chapters.append(cur)
    chapters = [c for c in chapters if len(' '.join(c['p'])) > 200]
    if not chapters:
        return None
    words = sum(len(' '.join(c['p']).split()) for c in chapters)
    return {'title': title, 'chapters': chapters, 'words': words,
            'paras': sum(len(c['p']) for c in chapters)}


def author_from_html(html):
    m = re.search(r'مؤلف[^<]{0,40}</t[dh]>\s*<t[dh][^>]*>(.*?)</t[dh]>', html, flags=re.S)
    if not m:
        return ''
    a = re.sub(r'<[^>]+>', ' ', m.group(1))
    a = re.sub(r'\s+', ' ', html_unescape(a)).strip(' |')
    return a[:60]


def html_unescape(s):
    import html as H
    return H.unescape(s)


def meta(title):
    j = api({'action': 'parse', 'page': title, 'prop': 'wikitext'})
    wt = j.get('parse', {}).get('wikitext', '') or ''
    author = ''
    m = re.search(r'\|\s*(?:مؤلف|المؤلف|كاتب)\s*=\s*([^\|\n\}]+)', wt)
    if m:
        author = re.sub(r'\[\[|\]\]', '', m.group(1)).strip()
    died = 0
    m = re.search(r'وفاة[^0-9]{0,12}(\d{3,4})', wt)
    if m:
        died = int(m.group(1))
    return author, died


def main():
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 300
    t0 = time.time()
    state = json.load(open(STATE, encoding='utf-8')) if os.path.exists(STATE) else {'queue': None, 'done': [], 'books': []}
    books_existing = {b['title'] for b in json.load(open('/downloads/riwaq-site/data/books.json', encoding='utf-8'))}
    state['done'] = [t for t in state['done'] if t in books_existing or True]

    if state['queue'] is None:
        crawl = json.load(open(f'{DATA}/crawl.json', encoding='utf-8'))['pages']
        q, seen = [], set()
        for title, meta_ in crawl.items():
            if title in books_existing or '/' in title or title in seen:
                continue
            cat = (meta_ or {}).get('cat', '')
            sec, topic = 'turath', 'تراث عربي'
            if 'روايات' in cat:
                sec, topic = 'riwayat', 'روايات'
            elif 'قصص' in cat:
                sec, topic = 'qisas', 'قصص'
            elif 'شعر' in cat:
                sec, topic = 'shir', 'شعر'
            elif 'مترجمة' in cat:
                sec, topic = 'mutarjama', 'ترجمات قديمة'
            elif 'تاريخ' in cat:
                topic = 'تاريخ'
            elif 'إسلام' in cat or 'دين' in cat:
                topic = 'دين'
            seen.add(title)
            q.append([title, sec, topic])
        state['queue'] = q
        print('queue', len(q), flush=True)

    done = set(state['done'])
    todo = [x for x in state['queue'] if x[0] not in done]
    print('todo', len(todo), flush=True)

    def work(item):
        title, sec, topic = item
        try:
            b = parse_book(title)
        except Exception:
            return None
        if not b or b['words'] < 1500 or b['paras'] < 5:
            return None
        author, died = AUTHOR[0], 0
        b.update({'section': sec, 'topic': topic, 'author': author or 'غير معروف',
                  'died': died, 'source': 'https://ar.wikisource.org/wiki/' + urllib.parse.quote(title.replace(' ', '_'))})
        return b

    results = list(state['books'])
    i = 0
    while i < len(todo) and time.time() - t0 < budget:
        chunk = todo[i:i + 6]
        i += 16
        with ThreadPoolExecutor(max_workers=3) as ex:
            for it, r in zip(chunk, ex.map(work, chunk)):
                done.add(it[0])
                if r:
                    results.append(r)
                    print('OK', r['title'], r['words'], 'words', flush=True)
        json.dump(results, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
        state['books'] = results
        state['done'] = sorted(done)
        json.dump(state, open(STATE, 'w', encoding='utf-8'), ensure_ascii=False)

    state['books'] = results
    state['done'] = sorted(done)
    json.dump(state, open(STATE, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(results, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    print('books so far', len(results), 'done', len(done), 'of', len(state['queue']), flush=True)


if __name__ == '__main__':
    main()
