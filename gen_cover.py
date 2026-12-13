#!/usr/bin/env python3
# Build the 3000x3000 podcast cover (Apple/Spotify need at least 1400x1400).
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

SITE = '/downloads/riwaq-site'
S = 3000
NAVY = (23, 48, 92)
GOLD = (198, 160, 84)
CREAM = (244, 240, 230)

def shape(txt):
    return get_display(arabic_reshaper.reshape(txt))

def font(path, size):
    return ImageFont.truetype(path, size)

bold = '/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'
reg = '/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf'

img = Image.new('RGB', (S, S), NAVY)
d = ImageDraw.Draw(img)

# subtle frame
d.rectangle([120, 120, S - 120, S - 120], outline=GOLD, width=8)

# logo
logo = Image.open(f'{SITE}/logo.jpg').convert('RGB')
lw = 1150
logo = logo.resize((lw, lw), Image.LANCZOS)
img.paste(logo, ((S - lw) // 2, 470))

# title
f1 = font(bold, 300)
t1 = shape('بودكاست رواق')
w1 = d.textlength(t1, font=f1)
d.text(((S - w1) / 2, 1750), t1, font=f1, fill=CREAM)

# subtitle
f2 = font(reg, 130)
t2 = shape('كتب وروايات وقصص · قراءة من النصوص الحرة')
w2 = d.textlength(t2, font=f2)
d.text(((S - w2) / 2, 2160), t2, font=f2, fill=GOLD)

# brand line
f3 = font(reg, 100)
t3 = 'RIWAQ · PODCAST'
w3 = d.textlength(t3, font=f3)
d.text(((S - w3) / 2, 2420), t3, font=f3, fill=CREAM)

img.save(f'{SITE}/podcast-cover.jpg', 'JPEG', quality=82, optimize=True)
import os
print('cover', img.size, round(os.path.getsize(f'{SITE}/podcast-cover.jpg') / 1024), 'KB')
