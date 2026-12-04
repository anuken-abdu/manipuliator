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
lg = Image.open(os.path.join(A, "orig", "_logo.png")).convert("RGBA"); lg = lg.resize((330, round(330 * lg.height / lg.width)), Image.LANCZOS); og.alpha_composite(lg, (52, 22))
d.text((64, 160), "Услуги", font=fh, fill=(255, 255, 255)); d.text((64, 232), "манипулятора", font=fh, fill=Y); d.text((64, 304), "в Алматы", font=fh, fill=(255, 255, 255))
fbl = font("onest-latin-400-normal.woff2", 28)
mixed(d, (64, 400), "Контейнеры, бытовки, ЖБИ,", fb, fbl, (201, 206, 212)); mixed(d, (64, 438), "спецтехника, оборудование", fb, fbl, (201, 206, 212))
for i in range(0, 1200 + 40, 40):
    d.polygon([(i, 630), (i + 20, 630), (i + 20 - 10, 618), (i - 10, 618)], fill=Y)
d.rectangle([0, 618, 1200, 630], outline=None)
og.convert("RGB").save(os.path.join(A, "og.png"), optimize=True)

# Иконки из фавикона клиента (круглый, прозрачный фон)
fav = Image.open(os.path.join(A, "orig", "_favicon.png")).convert("RGBA")
bb = fav.getchannel("A").getbbox(); fav = fav.crop(bb)
side = max(fav.size); sq = Image.new("RGBA", (side, side), (0, 0, 0, 0)); sq.paste(fav, ((side - fav.width) // 2, (side - fav.height) // 2)); fav = sq
for n, sz in (("icon-512.png", 512), ("icon-192.png", 192), ("favicon-32.png", 32)):
    fav.resize((sz, sz), Image.LANCZOS).quantize(256, method=Image.Quantize.FASTOCTREE).save(os.path.join(A, n), optimize=True)
mk = Image.new("RGBA", (512, 512), INK + (255,)); mk.alpha_composite(fav.resize((360, 360), Image.LANCZOS), (76, 76)); mk.convert("RGB").save(os.path.join(A, "icon-maskable-512.png"), optimize=True)
bg = Image.new("RGBA", (180, 180), INK + (255,)); bg.alpha_composite(fav.resize((164, 164), Image.LANCZOS), (8, 8)); bg.convert("RGB").save(os.path.join(A, "apple-touch-icon.png"))
fav.resize((256, 256), Image.LANCZOS).save(os.path.join(A, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
lg = Image.open(os.path.join(A, "orig", "_logo.png")).convert("RGBA"); lg = lg.crop(lg.getchannel("A").getbbox()); print("logo", lg.size); lg.resize((360, round(360 * lg.height / lg.width)), Image.LANCZOS).save(os.path.join(A, "logo.webp"), "WEBP", quality=86)
if os.path.exists(os.path.join(A, "icon.svg")): os.remove(os.path.join(A, "icon.svg"))
print("og + icons ok")
