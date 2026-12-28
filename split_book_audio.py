#!/usr/bin/env python3
"""تقطيع ملف صوت لكتاب إلى أجزاء عند حدود معروفة.

الاستخدام:
    python3 split_book_audio.py <bookid> <source.mp3> <durations.txt> [<outdir>]

durations.txt: مدة كل مقطع بالثواني، سطر لكل مقطع، بنفس ترتيب الأجزاء.
(سطر فيه mm:ss مقبول كمان.)

بيطلع <bookid>-01.mp3, <bookid>-02.mp3 … وبيتحقق إن مدة كل جزء مطابقة للمطلوب
(فرق ≤ ٠٫٥ ثانية) وإن مجموع الأجزاء = مدة الملف الأصلي.
"""
import os, re, subprocess, sys

TOL = 0.5


def dur(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    return float(out)


def parse(txt):
    vals = []
    for line in txt.splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        m = re.fullmatch(r'(?:(\d+):)?(\d+(?:\.\d+)?)', line)
        if not m:
            raise SystemExit(f'سطر غير مفهوم: {line!r}')
        vals.append(int(m.group(1) or 0) * 60 + float(m.group(2)))
    return vals


def main():
    bid, src, durfile = sys.argv[1], sys.argv[2], sys.argv[3]
    outdir = sys.argv[4] if len(sys.argv) > 4 else os.path.dirname(src)
    segs = parse(open(durfile, encoding='utf-8').read())
    total = dur(src)
    if abs(sum(segs) - total) > 2.0:
        print(f'تحذير: مجموع المقاطع {sum(segs):.1f}s والملف {total:.1f}s — الفرق {abs(sum(segs)-total):.1f}s')
    start = 0.0
    bad = []
    for i, s in enumerate(segs, 1):
        out = os.path.join(outdir, f'{bid}-{i:02d}.mp3')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{start:.3f}', '-t', f'{s:.3f}',
                        '-i', src, '-c', 'copy', out], check=True)
        got = dur(out)
        if abs(got - s) > TOL:
            bad.append((i, round(s, 2), round(got, 2)))
        print(f'{i:02d}  مطلوب {s:7.2f}s  فعلي {got:7.2f}s  {out}')
        start += s
    if bad:
        print('أجزاء خارج السماحية:', bad)
        return 1
    print(f'تم: {len(segs)} جزء، مجموع {sum(segs):.1f}s من {total:.1f}s')
    return 0


if __name__ == '__main__':
    sys.exit(main())
