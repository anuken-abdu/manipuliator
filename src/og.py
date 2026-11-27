# -*- coding: utf-8 -*-
"""Превью для мессенджеров (assets/og.png 1200x630), фавиконы и иконки. Нужны Pillow, fontTools, brotli."""
import os, io
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
Y, INK = (255, 194, 26), (14, 16, 19)

def font(name, size):
    path = os.path.join(A, "fonts", name)
    f = TTFont(path); f.flavor = None; b = io.BytesIO(); f.save(b); b.seek(0)
    return ImageFont.truetype(b, size)

def grid(im, step=32, col=(255, 255, 255, 12)):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(0, im.width, step): d.line([(x, 0), (x, im.height)], fill=col)
    for y in range(0, im.height, step): d.line([(0, y), (im.width, y)], fill=col)
    im.alpha_composite(lay)

def mixed(d, xy, text, fc, fl, fill):
    x, y = xy
    for ch in text:
        f = fc if ("\u0400" <= ch <= "\u04ff") else fl
        d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f)

# OG
og = Image.new("RGBA", (1200, 630), INK + (255,)); grid(og)
draw = Image.open(os.path.join(A, "orig", "obshchiy.png")).convert("RGBA")
draw = draw.resize((760, round(760 * draw.height / draw.width)), Image.LANCZOS)
og.alpha_composite(draw, (470, 630 - draw.height - 40))
d = ImageDraw.Draw(og)
fh = font("unbounded-cyrillic-700-normal.woff2", 58); fl = font("unbounded-latin-700-normal.woff2", 30); fb = font("onest-cyrillic-400-normal.woff2", 28)
d.text((64, 60), "MANIPULIATOR", font=fl, fill=(255, 255, 255)); w = d.textlength("MANIPULIATOR", font=fl); d.text((64 + w, 60), ".KZ", font=fl, fill=Y)
d.text((64, 150), "Услуги", font=fh, fill=(255, 255, 255)); d.text((64, 222), "манипулятора", font=fh, fill=Y); d.text((64, 294), "в Алматы", font=fh, fill=(255, 255, 255))
fbl = font("onest-latin-400-normal.woff2", 28)
mixed(d, (64, 392), "Контейнеры, бытовки, ЖБИ,", fb, fbl, (201, 206, 212)); mixed(d, (64, 430), "спецтехника, оборудование", fb, fbl, (201, 206, 212))
for i in range(0, 1200 + 40, 40):
    d.polygon([(i, 630), (i + 20, 630), (i + 20 - 10, 618), (i - 10, 618)], fill=Y)
d.rectangle([0, 618, 1200, 630], outline=None)
og.convert("RGB").save(os.path.join(A, "og.png"), optimize=True)

# Иконки: жёлтый квадрат, чёрный крюк-«М»
def icon(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = round(size * 0.2); d.rounded_rectangle([0, 0, size - 1, size - 1], r, fill=Y)
    f = font("unbounded-latin-700-normal.woff2", round(size * 0.62))
    bb = d.textbbox((0, 0), "M", font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((size - tw) / 2 - bb[0], (size - th) / 2 - bb[1]), "M", font=f, fill=INK)
    return im
icon(512).save(os.path.join(A, "icon-512.png")); icon(192).save(os.path.join(A, "icon-192.png"))
a = icon(180); bg = Image.new("RGBA", (180, 180), Y + (255,)); bg.alpha_composite(a); bg.convert("RGB").save(os.path.join(A, "apple-touch-icon.png"))
icon(256).save(os.path.join(A, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
open(os.path.join(A, "icon.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="13" fill="#FFC21A"/><path d="M15 47V17h8l9 15 9-15h8v30h-8V31l-9 14-9-14v16z" fill="#0E1013"/></svg>')
print("og + icons ok")
