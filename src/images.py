# -*- coding: utf-8 -*-
"""Фото из assets/orig/*.png -> assets/img/<имя>-480/800/1200.webp (прозрачность сохраняется, EXIF удаляется).
Все кадры вписываются в одинаковый холст 1680:936 по центру и по низу, без обрезки — в сетке машины одного размера.
Файлы, начинающиеся с «_» (логотип, фавикон), обрабатывает og.py. Нужен Pillow. Запуск: python3 src/images.py"""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, "assets", "orig"); OUT = os.path.join(ROOT, "assets", "img")
RATIO = 936 / 1680
os.makedirs(OUT, exist_ok=True)
import sys
ONLY = sys.argv[1:]
for fn in sorted(os.listdir(ORIG)):
    name, ext = os.path.splitext(fn)
    if ONLY and os.path.splitext(fn)[0] not in ONLY:
        continue
    if name.startswith("_") or ext.lower() not in (".png", ".webp", ".jpg", ".jpeg"):
        continue
    src = Image.open(os.path.join(ORIG, fn)).convert("RGBA")
    if name == "obshchiy":  # общий чертёж героя: обрезка по контуру и поля 4%, под ним выверены подписи «стрела, борт, крюк, опоры»
        src = src.crop(src.getchannel("A").getbbox())
        W0, H0 = 1680, 936; sc = min(W0 * 0.92 / src.width, H0 * 0.92 / src.height)
        im0 = src.resize((round(src.width * sc), round(src.height * sc)), Image.LANCZOS)
        src = Image.new("RGBA", (W0, H0), (0, 0, 0, 0)); src.paste(im0, ((W0 - im0.width) // 2, H0 - round(H0 * 0.04) - im0.height), im0)
    for w in (320, 480, 800, 1200):
        h = round(w * RATIO)
        sc = min(w / src.width, h / src.height)
        im = src.resize((round(src.width * sc), round(src.height * sc)), Image.LANCZOS)
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.paste(im, ((w - im.width) // 2, h - im.height), im)
        canvas.save(os.path.join(OUT, "%s-%d.webp" % (name, w)), "WEBP", quality=82, method=4)
    print("ok", name)
