#!/usr/bin/env python3
# Generate real mp3 audio for every podcast episode with an Arabic neural voice.
import asyncio, json, os, subprocess, sys
import edge_tts

SITE = '/downloads/riwaq-site'
OUT = f'{SITE}/dl/podcast'
os.makedirs(OUT, exist_ok=True)
VOICE = 'ar-EG-SalmaNeural'
RATE = '-4%'

eps = json.load(open(f'{SITE}/data/podcast.json', encoding='utf-8'))

async def make(ep):
    path = f"{OUT}/{ep['id']}.mp3"
    tmp = path + '.raw.mp3'
    text = ep['script_ar']
    com = edge_tts.Communicate(text, VOICE, rate=RATE)
    await com.save(tmp)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ac', '1', '-b:a', '40k', path], check=True)
    os.remove(tmp)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                                'csv=p=0', path], capture_output=True, text=True).stdout.strip() or 0)
    return path, dur

async def main():
    total = 0
    for i, ep in enumerate(eps, 1):
        path = f"{OUT}/{ep['id']}.mp3"
        if os.path.exists(path) and os.path.getsize(path) > 5000:
            dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                                        'csv=p=0', path], capture_output=True, text=True).stdout.strip() or 0)
        else:
            path, dur = await make(ep)
        ep['audio'] = 'dl/podcast/' + ep['id'] + '.mp3'
        ep['secs'] = int(round(dur))
        ep['bytes'] = os.path.getsize(path)
        total += dur
        print(f"{i}/{len(eps)} {ep['id']} {int(dur)}s {ep['bytes']//1024}KB", flush=True)
        json.dump(eps, open(f'{SITE}/data/podcast.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('DONE total_minutes', round(total / 60, 1), flush=True)

asyncio.run(main())
