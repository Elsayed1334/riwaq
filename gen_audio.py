#!/usr/bin/env python3
# Record real Arabic audio: first chapter of famous books + more podcast episodes.
import asyncio, json, os, re, subprocess
import edge_tts

SITE = '/downloads/riwaq-site'
VOICE = 'ar-EG-SalmaNeural'
BOOK_OUT = f'{SITE}/dl/audio'
POD_OUT = f'{SITE}/dl/podcast'
os.makedirs(BOOK_OUT, exist_ok=True)
os.makedirs(POD_OUT, exist_ok=True)

books = json.load(open(f'{SITE}/data/books.json', encoding='utf-8'))
i18n = json.load(open(f'{SITE}/data/i18n.json', encoding='utf-8'))
eps = json.load(open(f'{SITE}/data/podcast.json', encoding='utf-8'))
idx_path = f'{SITE}/data/audio_index.json'
idx = json.load(open(idx_path, encoding='utf-8')) if os.path.exists(idx_path) else {}

FAMOUS = ['كليلة ودمنة', 'البخلاء', 'مقدمة ابن خلدون', 'رسالة الغفران', 'حي بن يقظان',
          'رحلة ابن بطوطة', 'الأيام', 'حديث عيسى بن هشام', 'طوق الحمامة', 'ألف ليلة وليلة',
          'البيان والتبيين', 'العقد الفريد', 'المستطرف', 'نفح الطيب', 'الحيوان', 'الأغاني']

def norm(s):
    return re.sub(r'[^\w\u0600-\u06FF]+', '', s or '')

def pick(want, used):
    w = norm(want)
    for b in books:
        if b['id'] in used or not b.get('chapters'):
            continue
        if norm(b['title']) == w:
            return b
    for b in books:
        if b['id'] in used or not b.get('chapters'):
            continue
        if w and w in norm(b['title']):
            return b
    return None

def chapter_text(path, max_words):
    t = json.load(open(path, encoding='utf-8'))
    ch = t['chapters'][0]
    words, out = 0, []
    for p in ch['p']:
        p = p.strip()
        if not p:
            continue
        out.append(p)
        words += len(p.split())
        if words >= max_words:
            break
    return ch['t'], ' '.join(out)

async def speak(text, path, sem):
    async with sem:
        tmp = path + '.raw.mp3'
        await edge_tts.Communicate(text, VOICE, rate='-4%').save(tmp)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ac', '1', '-b:a', '40k', path], check=True)
        os.remove(tmp)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                   capture_output=True, text=True).stdout.strip() or 0)
        return path, int(round(dur)), os.path.getsize(path)

async def main():
    sem = asyncio.Semaphore(6)
    used = {e['book'] for e in eps}
    jobs = []

    # 1) book audio (first chapter) for famous works
    for want in FAMOUS:
        b = pick(want, set())
        if not b:
            continue
        out = f"{BOOK_OUT}/{b['id']}.mp3"
        if os.path.exists(out) and os.path.getsize(out) > 5000:
            dur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',out],capture_output=True,text=True).stdout.strip() or 0)
            idx[b['id']] = {'src': 'dl/audio/' + b['id'] + '.mp3', 'secs': int(round(dur)),
                            'label_ar': 'الفصل الأول', 'label_en': 'Chapter 1'}
            continue
        try:
            ch, text = chapter_text(f"{SITE}/data/texts/{b['id']}.json", 430)
        except Exception:
            continue
        jobs.append(('book', b, ch, text, out))

    # 1b) book audio for the biggest remaining full texts (up to 10 more)
    extra_books = 0
    for b in sorted([x for x in books if x.get('chapters')], key=lambda x: -x['words']):
        if extra_books >= 10:
            break
        if b['id'] in idx:
            continue
        out = f"{BOOK_OUT}/{b['id']}.mp3"
        if os.path.exists(out) and os.path.getsize(out) > 5000:
            continue
        try:
            ch, text = chapter_text(f"{SITE}/data/texts/{b['id']}.json", 430)
        except Exception:
            continue
        extra_books += 1
        jobs.append(('book', b, ch, text, out))

    # 2) more podcast episodes from remaining famous works
    extra = 0
    pool = [b for b in books if b.get('chapters') and b['id'] not in used and b['words'] > 8000]
    def rank(b):
        tp = (b.get('topic') or '')
        want = any(k in tp for k in ('تاريخ', 'دين', 'علوم', 'فلسفة', 'تراجم', 'رحلات'))
        return (0 if want else 1, -b['words'])
    pool.sort(key=rank)
    for b in pool:
        if extra >= 10:
            break
        used.add(b['id'])
        extra += 1
        try:
            ch, text = chapter_text(f"{SITE}/data/texts/{b['id']}.json", 420)
        except Exception:
            continue
        en = i18n.get(b['id'], {})
        desc_ar = (en.get('desc_ar') or '').strip()
        intro_ar = f"حلقة عن {b['title']} لـ{b['author']}. {desc_ar} نقرأ منها فصل «{ch}»."
        ep = {
            'id': 'ep-' + str(len(eps) + 1), 'book': b['id'], 'section': b['section'],
            'title_ar': f"{b['title']} — {ch}", 'title_en': f"{en.get('title_en') or b['title']} — {ch}",
            'desc_ar': intro_ar,
            'desc_en': f"An episode on {en.get('title_en') or b['title']} by {en.get('author_en') or b['author']}. {en.get('desc_en') or ''} The passage that follows is read in Arabic.",
            'chapter': ch, 'script_ar': intro_ar + '\n\n' + text,
            'script_en': f"An episode on {en.get('title_en') or b['title']}. The passage that follows is read in Arabic.",
        }
        out = f"{POD_OUT}/{ep['id']}.mp3"
        ep['audio'] = 'dl/podcast/' + ep['id'] + '.mp3'
        eps.append(ep)
        if os.path.exists(out) and os.path.getsize(out) > 5000:
            continue
        jobs.append(('pod', ep, ch, intro_ar + '\n\n' + text, out))

    print('jobs', len(jobs), 'words', sum(len(j[3].split()) for j in jobs), flush=True)
    async def run(job):
        kind, obj, ch, text, out = job
        try:
            path, dur, size = await speak(text, out, sem)
        except Exception as e:
            print('FAIL', obj.get('id'), e, flush=True)
            return
        if kind == 'book':
            idx[obj['id']] = {'src': 'dl/audio/' + obj['id'] + '.mp3', 'secs': dur,
                              'label_ar': 'الفصل الأول: ' + ch, 'label_en': 'Chapter 1'}
            print('book', obj['title'], dur, size // 1024, 'KB', flush=True)
        else:
            obj['secs'] = dur
            obj['bytes'] = size
            print('pod', obj['id'], dur, size // 1024, 'KB', flush=True)
        json.dump(idx, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        json.dump(eps, open(f'{SITE}/data/podcast.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    await asyncio.gather(*[run(j) for j in jobs])

    if False:
        pass
        if kind == 'book':
            idx[obj['id']] = {'src': 'dl/audio/' + obj['id'] + '.mp3', 'secs': dur,
                              'label_ar': 'الفصل الأول: ' + ch, 'label_en': 'Chapter 1'}
            print('book', obj['title'], dur, size // 1024, 'KB', flush=True)
        else:
            obj['secs'] = dur
            obj['bytes'] = size
            print('pod', obj['id'], dur, size // 1024, 'KB', flush=True)

    json.dump(idx, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(eps, open(f'{SITE}/data/podcast.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('books', len(idx), 'episodes', len(eps), flush=True)

asyncio.run(main())
