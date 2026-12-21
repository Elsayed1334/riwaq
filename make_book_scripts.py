#!/usr/bin/env python3
"""Generate audiobook recording scripts for Riwaq books that have no audio yet.

Usage: python3 make_book_scripts.py [--batch N] [--size 10]
Writes /downloads/riwaq-audiobooks-<first>-<last>.txt and keeps data/audio_plan.json
so the next batch can be picked up later.
"""
import argparse, json, os, re

SITE = '/downloads/riwaq-site'
TARGET_WORDS = 650  # excerpt length per clip (~5 minutes of speech)


TEXT_DIRS = ['/downloads/riwaq-texts-2/texts',
             '/downloads/riwaq-texts-pd/texts',
             f'{SITE}/data/texts']
CLIP_CHARS = 6000  # one clip per book when the full text fits, otherwise split


def load_text(bid):
    p = next((f'{d}/{bid}.json' for d in TEXT_DIRS
              if os.path.exists(f'{d}/{bid}.json')), None)
    if not p:
        return []
    d = json.load(open(p, encoding='utf-8'))
    paras = []
    for ch in d.get('chapters', []):
        for p_ in ch.get('p', []):
            s = re.sub(r'\s+', ' ', p_).strip()
            if s:
                paras.append(s)
    return paras


def excerpt(paras, limit=TARGET_WORDS):
    out, n = [], 0
    for s in paras:
        w = len(s.split())
        if n >= limit:
            break
        if n + w > limit + 120 and n > 0:
            # take a slice of this paragraph up to the limit on a sentence end
            room = limit + 120 - n
            words = s.split()[:room]
            out.append(' '.join(words) + '…')
            n += len(words)
            break
        out.append(s)
        n += w
    return out, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--batch', type=int, default=0)
    ap.add_argument('--size', type=int, default=10)
    a = ap.parse_args()

    books = json.load(open(f'{SITE}/data/books.json', encoding='utf-8'))
    ai = json.load(open(f'{SITE}/data/audio_index.json', encoding='utf-8'))
    plan_p = f'{SITE}/data/audio_plan.json'
    plan = json.load(open(plan_p, encoding='utf-8')) if os.path.exists(plan_p) else {}

    if not plan.get('order'):
        need = [b for b in books if not ai.get(b['id'])]
        need.sort(key=lambda b: (-int(b.get('words') or 0), b['title']))
        plan = {'order': [b['id'] for b in need], 'size': a.size, 'done': []}
        json.dump(plan, open(plan_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    order = [b for b in plan['order'] if b not in plan.get('done', [])]
    byid = {b['id']: b for b in books}
    batch = a.batch or (len(plan.get('done', [])) // a.size + 1)
    chunk = order[(batch - 1) * a.size: batch * a.size]
    # drop books with no local text (nothing to narrate) and refill the batch
    def _has_text(bid):
        return any(os.path.exists(f'{d}/{bid}.json') for d in TEXT_DIRS)
    skipped_notext = [i for i in chunk if not _has_text(i)]
    if skipped_notext:
        pool = [i for i in order[(batch - 1) * a.size:] if _has_text(i)]
        chunk = pool[:a.size]
        print('skipped (no text):', len(skipped_notext))
    if not chunk:
        print('nothing left to script')
        return

    lines = [f'دفعة الكتب الصوتية {batch} — {len(chunk)} كتب (جاهزة للتسجيل بصوت Sadaltager).',
             'كل كتاب: العنوان والمؤلف + النص الكامل (مش تعريف) + سطر المصدر + أسماء ملفات mp3 المطلوبة.',
             'الكتب اللي نصها أطول من ٦٠٠٠ حرف متقسّمة مقاطع مرقّمة، وكل مقطع ملف لوحده.', '']
    total_chars = 0
    for i, bid in enumerate(chunk, 1):
        b = byid[bid]
        paras = load_text(bid)
        full = '\n\n'.join(paras)
        if not paras:
            lines += [f'— كتاب {i} من {len(chunk)}: {b["title"]} — {b["author"]} (مفيش نص محلي)', '', '————', '']
            continue
        clips, cur, n = [], [], 0
        for s_ in paras:
            if n and n + len(s_) > CLIP_CHARS:
                clips.append(cur); cur, n = [], 0
            cur.append(s_); n += len(s_)
        if cur:
            clips.append(cur)
        total_chars += len(full)
        names = ([f'{bid}.mp3'] if len(clips) == 1
                 else [f'{bid}-{k:02d}.mp3' for k in range(1, len(clips) + 1)])
        kind = 'تسجيل كامل للكتاب' if len(clips) == 1 else f'{len(clips)} مقاطع (النص كامل)'
        lines += [f'— كتاب {i} من {len(chunk)}: {b["title"]} — {b["author"]} '
                  f'({len(full)} حرف، {len(full.split())} كلمة، حوالي '
                  f'{round(len(full) / 15 / 60, 1)} دقيقة، {kind})',
                  f'معرّف الكتاب: {bid}',
                  f'الملفات المطلوبة: {", ".join(names)}',
                  '',
                  f'اقرأ: كتاب {b["title"]}، للمؤلف {b["author"]}.', '']
        for k, cl in enumerate(clips, 1):
            if len(clips) > 1:
                lines += [f'--- مقطع {k} من {len(clips)} ({names[k-1]}) ---', '']
            lines += ['\n\n'.join(cl), '']
        lines += [f'سطر المصدر: {b["source"]} — {b["license"]}',
                  '', '————', '']
    lines.append(f'إجمالي الدفعة: {len(chunk)} كتب، {total_chars} حرف، يعني حوالي '
                 f'{round(total_chars / 15 / 60, 1)} دقيقة صوت بمعدل ١٥ حرف في الثانية.')
    lines.append('ابعت لي ملفات mp3 بأسماء المعرّفات دي وأنا أركّبها في الموقع وأعيد بناء الفهرس.')

    first = (batch - 1) * a.size + 1
    out = f'/downloads/riwaq-audiobooks-{first:02d}-{first + len(chunk) - 1:02d}.txt'
    open(out, 'w', encoding='utf-8').write('\n'.join(lines))
    plan.setdefault('done', [])
    plan['done'] = sorted(set(plan['done']) | set(chunk))
    plan['batches'] = plan.get('batches', {})
    plan['batches'][str(batch)] = chunk
    json.dump(plan, open(plan_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', out, '| books', len(chunk), '| chars', total_chars,
          '| est minutes', round(total_chars / 15 / 60, 1), '| remaining', len(order) - len(chunk))


if __name__ == '__main__':
    main()
