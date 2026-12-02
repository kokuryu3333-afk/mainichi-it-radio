#!/usr/bin/env python3
# Make a 1200x630 share card for one episode from Mai's header art + title text.
# Usage: make_share.py YYYY-MM-DD
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser('~/workspace/mainichi-it-radio')
DATE = sys.argv[1] if len(sys.argv) > 1 else '2026-12-02'
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FONTB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'

ep = json.load(open(os.path.join(BASE, 'episodes', f'{DATE}-ja.json')))
station = json.load(open(os.path.join(BASE, 'station.json')))

W, H = 1200, 630
head = Image.open(os.path.join(BASE, 'character', 'header.png')).convert('RGB')
# cover-fit the header into the top 400px
scale = max(W / head.width, 400 / head.height)
head = head.resize((round(head.width * scale), round(head.height * scale)))
x = (head.width - W) // 2
y = max(0, (head.height - 400) // 2)
card = Image.new('RGB', (W, H), (34, 57, 43))
card.paste(head.crop((x, y, x + W, y + 400)), (0, 0))
d = ImageDraw.Draw(card)
fb = ImageFont.truetype(FONTB, 44)
fr = ImageFont.truetype(FONT, 30)
fb2 = ImageFont.truetype(FONTB, 34)
d.text((48, 424), station['name'], font=fb2, fill=(232, 161, 58))
title = ep['title']
# wrap title at ~24 chars
lines, cur = [], ''
for ch in title:
    if len(cur) >= 24:
        lines.append(cur)
        cur = ''
    cur += ch
if cur:
    lines.append(cur)
yy = 470
for ln in lines[:2]:
    d.text((48, yy), ln, font=fb, fill=(255, 255, 255))
    yy += 58
d.text((48, yy + 4), DATE, font=fr, fill=(200, 220, 205))
out = os.path.join(BASE, 'share', f'{DATE}-ja.jpg')
card.save(out, quality=88)
print('saved', out, card.size)

page = f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<title>{station['name']} {DATE}｜{title}</title>
<meta property="og:type" content="website">
<meta property="og:site_name" content="{station['name']}">
<meta property="og:title" content="{station['name']} {DATE}｜{title}">
<meta property="og:description" content="{station['description']}">
<meta property="og:image" content="{station['url']}share/{DATE}-ja.jpg">
<meta property="og:url" content="{station['url']}share/{DATE}-ja.html">
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0; url=../index.html?date={DATE}">
</head><body><p><a href="../index.html?date={DATE}">{station['name']} {DATE} の放送へ</a></p></body></html>
'''
open(os.path.join(BASE, 'share', f'{DATE}-ja.html'), 'w').write(page)
print('saved share page')
