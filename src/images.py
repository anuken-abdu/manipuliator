# -*- coding: utf-8 -*-
"""Фото/чертежи из assets/orig/*.png -> assets/img/<имя>-480/800/1200.webp (прозрачность сохраняется, EXIF удаляется).
Все изображения приводятся к одинаковому холсту 1680x936, чтобы в сетке были одного размера и пропорций.
Нужен Pillow. Запуск: python3 src/images.py"""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, "assets", "orig"); OUT = os.path.join(ROOT, "assets", "img")
W, H = 1680, 936
os.makedirs(OUT, exist_ok=True)
for fn in sorted(os.listdir(ORIG)):
    name, ext = os.path.splitext(fn)
    if ext.lower() not in (".png", ".webp", ".jpg", ".jpeg"):
        continue
    im = Image.open(os.path.join(ORIG, fn)).convert("RGBA")
    bbox = im.getchannel("A").getbbox()
    if bbox:
        im = im.crop(bbox)
    pad = 0.04
    sc = min(W * (1 - 2 * pad) / im.width, H * (1 - 2 * pad) / im.height)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(im, ((W - im.width) // 2, H - round(H * pad) - im.height), im)
    for w in (480, 800, 1200):
        h = round(H * w / W)
        canvas.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, "%s-%d.webp" % (name, w)), "WEBP", quality=82, method=6)
    print("ok", name)
