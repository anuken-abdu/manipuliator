# -*- coding: utf-8 -*-
"""Генератор сайта manipuliator.kz. Только стандартная библиотека Python — работает на Vercel.
Запуск: python3 src/build.py  ->  папка dist/"""
import os, re, json, shutil, html, hashlib
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
DIST = os.path.join(ROOT, "dist")
ASSETS = os.path.join(ROOT, "assets")

import sys
sys.path.insert(0, SRC)
from data import SITE, FACTS, PRICE_FACTORS, PREP, STEPS, HOME_FAQ, SERVICES, TYPES, DISTRICTS, ARTICLES

S = SITE
BASE = S["base"]
TYPES_BY = {t["slug"]: t for t in TYPES}
SVC_BY = {s["slug"]: s for s in SERVICES}
YEAR = S["updated"][:4]

# ---------- утилиты ----------
def esc(s):
    return html.escape(str(s), quote=True)

NB = " "
def t(s):
    """Текст с неразрывными пробелами после коротких слов и перед единицами."""
    s = esc(s)
    for _ in range(2):
        s = re.sub(r"(^|[\s(«])([А-Яа-яЁёA-Za-z]{1,2})\s", lambda m: m.group(1) + m.group(2) + NB, s)
    s = re.sub(r"(\d)\s(т|м|ч|кг|футов|фута|мм)(?=[\s,.;:)]|$)", r"\1" + NB + r"\2", s)
    s = re.sub(r"\s—", NB + "—", s)
    s = re.sub(r"(\d)\s(\d)", r"\1" + NB + r"\2", s)
    return s

def wa(msg):
    from urllib.parse import quote
    return "https://wa.me/%s?text=%s" % (S["whatsapp"], quote(msg))

ICONS = {
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "up": '<path d="M12 19V5M5 12l7-7 7 7"/>',
    "left": '<path d="M19 12H5M12 19l-7-7 7-7"/>',
    "right": '<path d="M5 12h14M12 5l7 7-7 7"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "send": '<path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z"/>',
    "bot": '<path d="M5 8h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2zM12 8V4M9.5 4h5M9 13v2M15 13v2M1 13v2M23 13v2"/>',
}
WA_PATH = '<path d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.08-.3-.15-1.26-.46-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.18.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.91-2.2-.25-.59-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.42-.08-.12-.28-.2-.57-.35m-5.42 7.4h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.83 9.83 0 0 1 2.89 6.99c0 5.45-4.44 9.88-9.88 9.88m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89a11.82 11.82 0 0 0-3.48-8.41z"/>'

def ic(name):
    if name == "wa":
        return '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">%s</svg>' % WA_PATH
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % ICONS[name]

def tel_a(cls, inner, label=None):
    lab = ' aria-label="%s"' % esc(label) if label else ""
    return '<a class="%s" href="tel:%s"%s onclick="return gtag_report_conversion(&#39;tel:%s&#39;)">%s</a>' % (cls, S["phone_tel"], lab, S["phone_tel"], inner)

def wa_a(cls, inner, msg, label=None):
    lab = ' aria-label="%s"' % esc(label) if label else ""
    return '<a class="%s" href="%s" target="_blank" rel="noopener"%s onclick="gtag_report_conversion()">%s</a>' % (cls, esc(wa(msg)), lab, inner)

def cta_btns(msg, dark=True):
    return '<div class="btns">%s%s</div>' % (
        tel_a("btn btn-y", ic("phone") + "Позвонить"),
        wa_a("btn " + ("btn-o" if dark else "btn-ol"), ic("wa") + "WhatsApp", msg))

# ---------- изображения ----------
IMG_DIR = os.path.join(ASSETS, "img")
def img_name(name):
    return name if os.path.exists(os.path.join(IMG_DIR, name + "-800.webp")) else "obshchiy"

def pic(name, alt, sizes="(min-width:1180px) 50vw, 100vw", eager=False, cls=""):
    n = img_name(name)
    srcset = ", ".join("/assets/img/%s-%d.webp?v=%s %dw" % (n, w, VER_IMG.get(n, "1"), w) for w in (320, 480, 800, 1200))
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    return '<img%s src="/assets/img/%s-800.webp?v=%s" srcset="%s" sizes="%s" width="1200" height="669" alt="%s" %s>' % (
        (' class="%s"' % cls) if cls else "", n, VER_IMG.get(n, "1"), srcset, sizes, esc(alt), load)

def preload_img(name, sizes):
    n = img_name(name)
    srcset = ", ".join("/assets/img/%s-%d.webp?v=%s %dw" % (n, w, VER_IMG.get(n, "1"), w) for w in (320, 480, 800, 1200))
    return '<link rel="preload" as="image" type="image/webp" imagesrcset="%s" imagesizes="%s" fetchpriority="high">' % (srcset, sizes)

def file_ver(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]

VER_IMG = {}
if os.path.isdir(IMG_DIR):
    for fn in os.listdir(IMG_DIR):
        m = re.match(r"(.+)-800\.webp$", fn)
        if m:
            VER_IMG[m.group(1)] = file_ver(os.path.join(IMG_DIR, fn))

# ---------- CSS / JS ----------
def minify_css(c):
    c = re.sub(r"/\*.*?\*/", "", c, flags=re.S)
    c = re.sub(r"\s+", " ", c)
    c = re.sub(r"\s*([{}:;,>])\s*", r"\1", c)
    c = c.replace(";}", "}")
    return c.strip()

FONT_CSS = """
@font-face{font-family:'Unbounded';font-style:normal;font-weight:700;font-display:swap;src:url(/assets/fonts/unbounded-cyrillic-700-normal.woff2) format('woff2');unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:'Unbounded';font-style:normal;font-weight:700;font-display:swap;src:url(/assets/fonts/unbounded-latin-700-normal.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Unbounded';font-style:normal;font-weight:700;font-display:swap;src:url(/assets/fonts/unbounded-latin-ext-700-normal.woff2) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
"""
for w in (400, 600):
    FONT_CSS += """
@font-face{font-family:'Onest';font-style:normal;font-weight:%d;font-display:swap;src:url(/assets/fonts/onest-cyrillic-%d-normal.woff2) format('woff2');unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:'Onest';font-style:normal;font-weight:%d;font-display:swap;src:url(/assets/fonts/onest-latin-%d-normal.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Onest';font-style:normal;font-weight:%d;font-display:swap;src:url(/assets/fonts/onest-latin-ext-%d-normal.woff2) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
""" % (w, w, w, w, w, w)
# Onest 500 не грузим — браузер возьмёт 400/600
CSS = minify_css(FONT_CSS + open(os.path.join(SRC, "styles.css"), encoding="utf-8").read())
JS_VER = file_ver(os.path.join(SRC, "app.js"))

# ---------- разметка ----------
ORG_ID = BASE + "/#org"
def org_ld():
    d = {
        "@context": "https://schema.org", "@type": "LocalBusiness", "@id": ORG_ID,
        "name": S["brand"], "url": BASE + "/", "telephone": S["phone_tel"],
        "image": BASE + "/assets/og.png", "logo": BASE + "/assets/icon-512.png",
        "description": "Услуги манипулятора в Алматы: перевозка и подъём грузов. " + FACTS["fleet"] + ".",
        "address": {"@type": "PostalAddress", "addressLocality": "Алматы", "addressCountry": "KZ"},
        "areaServed": {"@type": "City", "name": "Алматы"},
    }
    if S["address"]:
        d["address"]["streetAddress"] = S["address"]
    if S["instagram"]:
        d["sameAs"] = [S["instagram"]]
    return d

def ld(obj):
    return '<script type="application/ld+json">%s</script>' % json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}

def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}

def crumbs_html(items):
    lis = []
    for i, (n, u) in enumerate(items):
        if i == len(items) - 1:
            lis.append('<li><span aria-current="page">%s</span></li>' % t(n))
        else:
            lis.append('<li><a href="%s">%s</a></li>' % (u, t(n)))
    return '<nav aria-label="Хлебные крошки"><ol class="crumbs">%s</ol></nav>' % "".join(lis)

# ---------- head ----------
def conv_js():
    if S["conversion_send_to"]:
        return ("<script>function gtag_report_conversion(url){var done=false;var cb=function(){if(done)return;done=true;"
                "if(typeof url!='undefined'&&url){window.location=url;}};"
                "if(typeof gtag==='function'){gtag('event','conversion',{'send_to':'%s','event_callback':cb});}"
                "setTimeout(cb,800);return false;}</script>" % S["conversion_send_to"])
    return "<script>function gtag_report_conversion(){return true}</script>"

def tags_js():
    out = ""
    ids = [i for i in (S["gtm_id"], S["ga_id"]) if i]
    if not ids:
        return ""
    first = ids[0]
    if first.startswith("GTM-"):
        out += ("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
                "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
                "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','%s');</script>" % first)
        gt = [i for i in ids[1:]]
    else:
        gt = ids
    if gt:
        out += '<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>' % gt[0]
        out += "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());%s</script>" % "".join("gtag('config','%s');" % i for i in gt)
    elif first.startswith("GTM-"):
        out += "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());</script>"
    return out

def head(p):
    url = BASE + p["path"]
    title = p["title"]
    lds = "".join(ld(x) for x in p.get("ld", []))
    pre = p.get("preload", "")
    robots = "noindex,follow" if p.get("noindex") else "index,follow,max-image-preview:large"
    return """<!doctype html><html lang="ru"><head><meta charset="utf-8">%s%s
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<meta name="robots" content="%s">
<meta name="theme-color" content="#0E1013">
<meta property="og:type" content="%s"><meta property="og:site_name" content="%s"><meta property="og:locale" content="ru_KZ">
<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">
<meta property="og:image" content="%s/assets/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="%s/assets/og.png">
<meta name="geo.region" content="KZ-75"><meta name="geo.placename" content="Алматы"><meta name="geo.position" content="%s;%s"><meta name="ICBM" content="%s, %s">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/favicon-32.png" type="image/png" sizes="32x32"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/unbounded-cyrillic-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/onest-cyrillic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
%s<style>%s</style>%s
<script src="/assets/app.js?v=%s" defer></script>
</head>""" % (tags_js(), conv_js(), esc(title), esc(p["desc"]), url, robots,
               "article" if p.get("article") else "website", esc(S["brand"]), esc(title), esc(p["desc"]), url, BASE,
               esc(title), esc(p["desc"]), BASE, S["geo"]["lat"], S["geo"]["lng"], S["geo"]["lat"], S["geo"]["lng"],
               pre, CSS, lds, JS_VER)

# ---------- шапка / подвал ----------
def logo_html():
    if os.path.exists(os.path.join(ASSETS, "logo.webp")):
        return '<a class="logo" href="/" aria-label="Manipuliator.kz — на главную"><img src="/assets/logo.webp?v=%s" width="892" height="275" alt="Manipuliator.kz"></a>' % file_ver(os.path.join(ASSETS, "logo.webp"))
    return '<a class="logo" href="/" aria-label="Manipuliator.kz — на главную">MANIPULIATOR<b>.KZ</b></a>'

def header(active=""):
    svc_links = "".join('<a href="/uslugi/%s/">%s</a>' % (s["slug"], t(s["card"])) for s in SERVICES)
    typ_links = "".join('<a href="/tehnika/%s/">%s</a>' % (x["slug"], t(x["name"])) for x in TYPES)
    def cur(k):
        return ' aria-current="page"' if active == k else ""
    nav = """<nav aria-label="Основное меню"><ul class="nav">
<li><button type="button" aria-expanded="false" aria-haspopup="true">Услуги%s</button><div class="drop">%s<a class="all" href="/uslugi/">Все услуги</a></div></li>
<li><button type="button" aria-expanded="false" aria-haspopup="true">Техника%s</button><div class="drop one">%s<a class="all" href="/tehnika/">Все виды техники</a></div></li>
<li><a href="/ceny/"%s>Цены</a></li><li><a href="/rayony/"%s>Районы</a></li><li><a href="/stati/"%s>Статьи</a></li><li><a href="/kontakty/"%s>Контакты</a></li>
</ul></nav>""" % (ic("chev"), svc_links, ic("chev"), typ_links, cur("ceny"), cur("rayony"), cur("stati"), cur("kontakty"))
    right = '<div class="hdr-r">%s%s%s<button class="ico burger" type="button" aria-label="Открыть меню" aria-expanded="false" aria-controls="mm">%s</button></div>' % (
        tel_a("hdr-tel", esc(S["phone_display"])),
        wa_a("btn btn-y hdr-wa", ic("wa") + "WhatsApp", "Здравствуйте! Нужен манипулятор"),
        tel_a("ico hdr-call", ic("phone"), "Позвонить"),
        ic("menu"))
    mm_svc = "".join('<li><a href="/uslugi/%s/">%s</a></li>' % (s["slug"], t(s["h1"].replace(" в Алматы", ""))) for s in SERVICES)
    mm_typ = "".join('<li><a href="/tehnika/%s/">%s</a></li>' % (x["slug"], t(x["name"])) for x in TYPES)
    mm = """<div class="mm" id="mm" role="dialog" aria-modal="true" aria-label="Меню"><div class="mm-top">%s<button class="ico mm-x" type="button" aria-label="Закрыть меню">%s</button></div>
<div class="mm-body"><details class="mm-g"><summary>Услуги%s</summary><ul>%s<li><a href="/uslugi/">Все услуги</a></li></ul></details>
<details class="mm-g"><summary>Техника%s</summary><ul>%s<li><a href="/tehnika/">Все виды техники</a></li></ul></details>
<a class="mm-l" href="/ceny/">Цены</a><a class="mm-l" href="/rayony/">Районы</a><a class="mm-l" href="/stati/">Статьи</a><a class="mm-l" href="/kontakty/">Контакты</a><a class="mm-l mm-app" href="/prilozhenie/">Установить приложение</a></div>
<div class="mm-foot">%s%s</div></div>""" % (logo_html(), ic("x"), ic("chev"), mm_svc, ic("chev"), mm_typ,
        tel_a("btn btn-y", ic("phone") + "Позвонить"), wa_a("btn btn-o", ic("wa") + "WhatsApp", "Здравствуйте! Нужен манипулятор"))
    return '<a class="skip" href="#main">К содержимому</a><header class="hdr"><div class="wrap">%s%s%s</div></header>%s' % (logo_html(), nav, right, mm)

def footer(wa_msg, home=False):
    svc = "".join('<li><a href="/uslugi/%s/">%s</a></li>' % (s["slug"], t(s["card"])) for s in SERVICES)
    typ = "".join('<li><a href="/tehnika/%s/">%s</a></li>' % (x["slug"], t(x["name"])) for x in TYPES)
    info = "".join('<li><a href="%s">%s</a></li>' % (u, n) for n, u in [("Цены", "/ceny/"), ("Районы Алматы", "/rayony/"), ("Статьи", "/stati/"), ("Контакты", "/kontakty/"), ("Приложение", "/prilozhenie/"), ("Политика конфиденциальности", "/politika/")])
    extra = ""
    if S["address"]:
        extra += "<p>%s</p>" % t("Алматы, " + S["address"])
    if S["hours"]:
        extra += "<p>%s</p>" % t(S["hours"])
    f = """<div class="hz" aria-hidden="true"></div><footer class="ftr"><div class="wrap"><div class="f-g">
<div class="f-brand">%s<p>%s</p>%s%s</div>
<div><h2>Услуги</h2><ul>%s</ul></div><div><h2>Техника</h2><ul>%s</ul></div><div><h2>Информация</h2><ul>%s</ul></div></div>
<div class="f-app" data-install-box hidden><div><b>Приложение Manipuliator.kz</b><span>Иконка на экране телефона: звонок и заявка в одно касание</span></div><div class="btns"><button class="btn btn-y" type="button" data-install>Установить</button><a class="btn btn-o" href="/prilozhenie/">Подробнее</a></div></div><div class="f-bot"><span>© %s %s</span><span>Разработка и продвижение сайта — <a href="%s" target="_blank" rel="noopener">%s</a></span></div></div></footer>""" % (
        logo_html(), t("Услуги манипулятора в Алматы: перевозка и подъём грузов. " + FACTS["fleet"] + "."), extra,
        tel_a("ftel", esc(S["phone_display"])), svc, typ, info, YEAR, esc(S["brand"]), S["developer_url"], S["developer_name"])
    fl = """<div class="bar">%s%s</div>
<div class="fl fl-l"><button class="fb back" type="button" aria-label="Назад"%s>%s</button></div>
<div class="fl fl-r"><button class="fb top" type="button" aria-label="Наверх" hidden>%s</button><button class="fb chat" type="button" aria-label="ИИ-консультант: задать вопрос">%s</button></div>""" % (
        tel_a("btn btn-y", ic("phone") + "Позвонить"), wa_a("btn btn-o", ic("wa") + "WhatsApp", wa_msg),
        " hidden" if home else "", ic("left"), ic("up"), ic("bot"))
    return f + fl

# ---------- секции ----------
def sec_head(h2, p=None):
    return '<div class="head"><h2>%s</h2>%s</div>' % (t(h2), ("<p>%s</p>" % t(p)) if p else "")

def services_grid(exclude=None, h=3):
    cards = []
    for s in SERVICES:
        if s["slug"] == exclude:
            continue
        cards.append('<a class="sc" href="/uslugi/%s/"><div class="pic">%s</div><div><h%d>%s</h%d><p>%s</p></div></a>' % (
            s["slug"], pic(s["img"], s["card"] + " — чертёж манипулятора", "(min-width:1500px) 280px, (min-width:600px) 45vw, 160px"),
            h, t(s["card"]), h, t(s["short"])))
    return '<div class="svc">%s</div>' % "".join(cards)

def sec_services(title="Услуги манипулятора", p="Каждая задача — своя машина. Выберите груз, чтобы посмотреть подробности.", cls="grid-d", exclude=None):
    return '<section class="sec %s" id="uslugi"><div class="wrap">%s%s</div></section>' % (cls, sec_head(title, p), services_grid(exclude))

def types_table(types=None):
    types = types or TYPES
    rows = "".join('<tr><th scope="row"><a href="/tehnika/%s/">%s</a></th><td>%s</td><td>%s</td></tr>' % (x["slug"], t(x["name"]), t(x["tasks"]), t(x["where"])) for x in types)
    cards = "".join('<a class="tc" href="/tehnika/%s/"><h3>%s</h3><dl><div><dt>Что возит</dt><dd>%s</dd></div><div><dt>Где удобен</dt><dd>%s</dd></div></dl></a>' % (x["slug"], t(x["name"]), t(x["tasks"]), t(x["where"])) for x in types)
    return '<div class="tt-wrap"><table class="tt"><thead><tr><th scope="col">Манипулятор</th><th scope="col">Что возит</th><th scope="col">Где удобен</th></tr></thead><tbody>%s</tbody></table></div><div class="tcards">%s</div>' % (rows, cards)

def sec_types(title="Виды манипуляторов", p=None, cls="grid-l"):
    if p is None:
        p = FACTS["fleet"] + ": от малых машин для узких дворов до тяжёлых, с люлькой и вездеходы."
    return '<section class="sec %s" id="tehnika"><div class="wrap">%s%s</div></section>' % (cls, sec_head(title, p), types_table())

def sec_steps(cls="grid-d"):
    st = "".join('<div class="st"><h3>%s</h3><p>%s</p></div>' % (t(a), t(b)) for a, b in STEPS)
    return '<section class="sec %s"><div class="wrap">%s<div class="steps">%s</div></div></section>' % (cls, sec_head("Как мы работаем", "От заявки до установки груза на место."), st)

def rows(items):
    return '<div class="rows">%s</div>' % "".join('<div><b>%s</b><span>%s</span></div>' % (t(a), t(b)) for a, b in items)

def cta_box(title, text, msg, chips=None):
    ch = ""
    if chips:
        ch = '<p style="margin-top:22px;color:#fff;font-weight:600">%s</p><div class="chips" style="margin-top:10px">%s</div>' % chips
    return '<aside class="cta-box"><h3>%s</h3><p>%s</p>%s%s</aside>' % (t(title), t(text), cta_btns(msg), ch)

def sec_price(msg, cls="grid-l"):
    return '<section class="sec %s" id="cena"><div class="wrap"><div class="two"><div>%s%s</div>%s</div></div></section>' % (
        cls, sec_head("От чего зависит цена", "Точную стоимость назовём до выезда — по фото груза и адресам."), rows(PRICE_FACTORS),
        cta_box("Пришлите фото — назовём цену", "Напишите, что везём, вес, откуда и куда. Приложите фото груза и площадки.", msg))

def sec_districts(cls="dark2"):
    links = "".join('<a href="/rayony/%s/">%s</a>' % (slug, t(name + " район")) for slug, name, _, _ in DISTRICTS)
    return '<section class="sec %s"><div class="wrap">%s<nav class="dist" aria-label="Районы Алматы">%s</nav></div></section>' % (
        cls, sec_head("Работаем по всему Алматы", "Подаём манипулятор в любой район города."), links)

def faq_html(faq):
    return '<div class="faq">%s</div>' % "".join('<details><summary>%s%s</summary><p>%s</p></details>' % (t(q), ic("plus"), t(a)) for q, a in faq)

def sec_faq(faq, cls="grid-l", title="Частые вопросы"):
    return '<section class="sec %s" id="faq"><div class="wrap">%s%s</div></section>' % (cls, sec_head(title), faq_html(faq))

def sec_form(pre_service="", cls="grid-d", msg="Здравствуйте! Нужен манипулятор"):
    opts = "".join('<option%s>%s</option>' % (" selected" if s["card"] == pre_service else "", esc(s["card"])) for s in SERVICES) + "<option>Другое</option>"
    dist = "".join("<option>%s</option>" % esc(n + " район") for _, n, _, _ in DISTRICTS) + "<option>Другой адрес</option>"
    return """<section class="sec %s" id="zayavka"><div class="wrap"><div class="form-g"><div>%s%s</div>
<form class="form" id="lead" novalidate><div class="row2"><label>Что везём<select name="svc"><option value="">Выберите</option>%s</select></label>
<label>Район<select name="dist"><option value="">Выберите</option>%s</select></label></div>
<label>Описание груза<textarea name="desc" placeholder="Например: контейнер 20 футов, с Рыскулова на Алгабас"></textarea></label>
<div class="row2"><label>Имя<input name="name" autocomplete="name"></label><label>Телефон<input name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+7" required></label></div>
<p class="err" role="alert"></p><button class="btn btn-y" type="submit">%sОтправить в WhatsApp</button>
<p class="note">Заявка откроется в WhatsApp. Отправляя её, вы соглашаетесь с <a href="/politika/">политикой конфиденциальности</a>.</p></form></div></div></section>""" % (
        cls, sec_head("Заявка на манипулятор", "Заполните форму — заявка уйдёт в WhatsApp, ответим и назовём цену. Или позвоните."),
        '<div style="margin-top:8px">%s</div>' % cta_btns(msg), opts, dist, ic("wa"))

def sec_articles(cls="grid-l", exclude=None):
    cards = "".join('<a class="ac" href="/stati/%s/"><h3>%s</h3><p>%s</p></a>' % (a["slug"], t(a["title"]), t(a["desc"])) for a in ARTICLES if a["slug"] != exclude)
    return '<section class="sec %s"><div class="wrap">%s<div class="arts">%s</div></div></section>' % (cls, sec_head("Полезно знать"), cards)

ANN = """<svg class="ann" viewBox="0 0 1680 936" aria-hidden="true">
<circle cx="930" cy="232" r="7"/><line x1="930" y1="232" x2="930" y2="120"/><line x1="930" y1="120" x2="1040" y2="120"/><text x="944" y="106">Стрела</text>
<circle cx="1290" cy="560" r="7"/><line x1="1290" y1="560" x2="1290" y2="420"/><line x1="1290" y1="420" x2="1380" y2="420"/><text x="1304" y="406">Борт</text>
<circle cx="1528" cy="430" r="7"/><line x1="1528" y1="430" x2="1528" y2="330"/><line x1="1528" y1="330" x2="1640" y2="330"/><text x="1542" y="316">Крюк</text>
<circle cx="1452" cy="800" r="7"/><line x1="1452" y1="800" x2="1452" y2="880"/><line x1="1452" y1="880" x2="1300" y2="880"/><text x="1300" y="920">Опоры</text>
</svg>"""

# ---------- страницы ----------
PAGES = []
def page(path, title, desc, body, active="", ld_=None, preload="", wa_msg="Здравствуйте! Нужен манипулятор", noindex=False, article=False, home=False, prio="0.7"):
    PAGES.append(dict(path=path, title=title, desc=desc, body=body, active=active, ld=[org_ld()] + (ld_ or []), preload=preload,
                      wa_msg=wa_msg, noindex=noindex, article=article, home=home, prio=prio))

def phero(crumbs, h1, lead, msg, img=None, alt=""):
    pic_html = ""
    if img:
        pic_html = '<div class="phero-pic">%s</div>' % pic(img, alt, "(min-width:900px) 50vw, 100vw", eager=True)
    return '<section class="phero grid-d"><div class="wrap">%s<div class="phero-g"><div><h1>%s</h1><p class="lead">%s</p>%s</div>%s</div></div></section>' % (
        crumbs_html(crumbs), t(h1), t(lead), cta_btns(msg), pic_html)

HERO_SIZES = "(min-width:1180px) 58vw, 100vw"
PH_SIZES = "(min-width:900px) 50vw, 100vw"

# Главная
facts = [("Более 10", "манипуляторов в парке"), ("Все виды", "от малых до тяжёлых"), ("С люлькой", "для высотных работ"), ("Вездеходы", "для бездорожья")]
home_body = """<section class="hero grid-d"><div class="wrap"><div class="hero-g"><div>
<h1>Услуги <em>манипулятора</em> в&nbsp;Алматы</h1>
<p class="lead">%s</p>%s</div>
<div class="hero-pic">%s%s</div></div>
<div class="facts">%s</div></div></section><div class="hz" aria-hidden="true"></div>""" % (
    t("Перевозим и поднимаем грузы краном-манипулятором по всему Алматы: контейнеры, бытовки, ЖБИ, спецтехника, оборудование. " + FACTS["fleet"] + " — подберём машину под ваш груз."),
    cta_btns("Здравствуйте! Нужен манипулятор"), pic("obshchiy", "Чертёж крана-манипулятора на базе трёхосного грузовика", HERO_SIZES, eager=True), ANN,
    "".join("<div><b>%s</b><span>%s</span></div>" % (t(a), t(b)) for a, b in facts))
home_body += sec_services(cls="dark") + sec_types() + sec_steps() + sec_price("Здравствуйте! Хочу узнать цену на манипулятор") + sec_districts() + sec_faq(HOME_FAQ) + sec_form() + sec_articles(cls="grid-l")
page("/", "Манипулятор в Алматы — услуги и аренда | Manipuliator.kz",
     "Услуги манипулятора в Алматы: перевозка контейнеров, бытовок, ЖБИ, спецтехники и оборудования. Более 10 машин всех видов. Цена по фото в WhatsApp.",
     home_body, ld_=[faq_ld(HOME_FAQ), {"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": S["brand"], "inLanguage": "ru-KZ", "publisher": {"@id": ORG_ID}}],
     preload=preload_img("obshchiy", HERO_SIZES), home=True, prio="1.0")

# Услуги — индекс
cr = [("Главная", "/"), ("Услуги", "/uslugi/")]
body = phero(cr, "Услуги манипулятора в Алматы", "Перевозка и подъём грузов краном-манипулятором: контейнеры, бытовки, ЖБИ, стройматериалы, авто, спецтехника, оборудование, длинномеры и киоски.", "Здравствуйте! Нужен манипулятор")
body += sec_services("Выберите задачу", None, cls="dark") + sec_price("Здравствуйте! Хочу узнать цену на манипулятор") + sec_faq(HOME_FAQ[:4]) + sec_form()
page("/uslugi/", "Услуги манипулятора в Алматы — все виды работ | Manipuliator.kz",
     "Все услуги манипулятора в Алматы: перевозка контейнеров, бытовок, ЖБИ, авто, спецтехники, оборудования и длинномеров, подъём грузов.",
     body, ld_=[crumbs_ld(cr), faq_ld(HOME_FAQ[:4])], prio="0.9")

# Страницы услуг
for s in SERVICES:
    cr = [("Главная", "/"), ("Услуги", "/uslugi/"), (s["card"], "/uslugi/%s/" % s["slug"])]
    chips = ('Обычно подходят', "".join('<a href="/tehnika/%s/">%s</a>' % (x, t(TYPES_BY[x]["name"])) for x in s["types"]))
    body = phero(cr, s["h1"], s["lead"], s["wa"], s["img"], s["h1"] + " — чертёж")
    body += '<section class="sec grid-l"><div class="wrap"><div class="two"><div>%s%s</div>%s</div></div></section>' % (
        sec_head("Что перевозим", None), rows(s["items"]),
        cta_box("Подберём манипулятор по фото", "Пришлите фото груза, вес и адреса — скажем, какая машина нужна и сколько это стоит.", s["wa"], chips))
    body += sec_steps()
    body += '<section class="sec grid-l"><div class="wrap"><div class="two" style="grid-template-columns:1fr"><div>%s%s</div><div>%s%s</div></div></div></section>' % (
        sec_head("Как подготовиться", None), rows(PREP), sec_head("От чего зависит цена", None), rows(PRICE_FACTORS))
    body += sec_faq(s["faq"], cls="grid-l", title="Вопросы о перевозке")
    body += sec_services("Другие услуги", None, cls="dark", exclude=s["slug"]) + sec_form(s["card"], cls="dark2", msg=s["wa"])
    svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": s["h1"], "serviceType": s["card"], "description": s["desc"],
              "provider": {"@id": ORG_ID}, "areaServed": {"@type": "City", "name": "Алматы"}, "url": BASE + "/uslugi/%s/" % s["slug"]}
    page("/uslugi/%s/" % s["slug"], s["title"] + " | Manipuliator.kz", s["desc"], body, ld_=[crumbs_ld(cr), svc_ld, faq_ld(s["faq"])],
         preload=preload_img(s["img"], PH_SIZES), wa_msg=s["wa"], prio="0.9")

# Техника — индекс
cr = [("Главная", "/"), ("Техника", "/tehnika/")]
body = phero(cr, "Виды манипуляторов в Алматы", FACTS["types"] + ". " + FACTS["fleet"] + " — подберём машину под вес, длину груза и подъезд.", "Здравствуйте! Нужен манипулятор, помогите подобрать")
body += sec_types("Какой манипулятор выбрать", "Сравнение по задачам и месту работы. Не уверены — пришлите фото груза, подберём сами.")
body += sec_services(cls="dark") + sec_form()
page("/tehnika/", "Виды манипуляторов в Алматы — от 3 до 20 т | Manipuliator.kz",
     "Виды манипуляторов в Алматы: малые до 3 т, 5, 7, 10, 15 и 20 т, с люлькой и вездеходы. Подбор машины под груз по фото.",
     body, ld_=[crumbs_ld(cr)], prio="0.9")

# Страницы техники
for x in TYPES:
    cr = [("Главная", "/"), ("Техника", "/tehnika/"), (x["card"], "/tehnika/%s/" % x["slug"])]
    msg = "Здравствуйте! Нужен " + x["name"][0].lower() + x["name"][1:]
    used = [s for s in SERVICES if x["slug"] in s["types"]]
    faq = [("Что возит %s?" % x["name"].lower(), x["tasks"]),
           ("Где удобен %s?" % x["name"].lower(), x["where"]),
           ("Как заказать %s в Алматы?" % x["name"].lower(), "Позвоните или напишите в WhatsApp: что везём, вес, откуда и куда. Приложите фото груза и площадки — подтвердим, что машина подходит, и назовём цену."),
           ("Что если не знаю вес груза?", "Пришлите фото груза и его размеры, марку изделия или оборудования. Вес и подходящую машину определим сами.")]
    spec = '<div class="spec"><div><b>Что возит</b>%s</div><div><b>Где удобен</b>%s</div></div>' % (t(x["tasks"]), t(x["where"]))
    chips = ""
    if used:
        chips = '<h3 style="margin:32px 0 12px;font-size:18px">Услуги с этой машиной</h3><div class="chips">%s</div>' % "".join('<a href="/uslugi/%s/">%s</a>' % (s["slug"], t(s["card"])) for s in used)
    body = phero(cr, x["h1"], x["lead"], msg, x["img"], x["name"] + " — чертёж")
    body += '<section class="sec grid-l"><div class="wrap"><div class="two"><div>%s%s%s</div>%s</div></div></section>' % (
        sec_head("Для каких задач", None), spec, chips,
        cta_box("Подходит ли эта машина?", "Пришлите фото груза, вес и адреса — подтвердим или предложим другую машину из парка.", msg))
    body += sec_steps() + sec_faq(faq) + sec_types("Другие манипуляторы", "", cls="grid-l") + sec_form(cls="dark2", msg=msg)
    tld = {"@context": "https://schema.org", "@type": "Service", "name": x["h1"], "serviceType": x["name"], "description": x["desc"],
           "provider": {"@id": ORG_ID}, "areaServed": {"@type": "City", "name": "Алматы"}, "url": BASE + "/tehnika/%s/" % x["slug"]}
    page("/tehnika/%s/" % x["slug"], x["title"] + " | Manipuliator.kz", x["desc"], body, ld_=[crumbs_ld(cr), tld, faq_ld(faq)],
         preload=preload_img(x["img"], PH_SIZES), wa_msg=msg, prio="0.8")

# Цены
cr = [("Главная", "/"), ("Цены", "/ceny/")]
price_faq = [HOME_FAQ[0], ("Почему нельзя назвать цену сразу?", "Одна и та же перевозка может требовать малый манипулятор или тяжёлый — в зависимости от веса, вылета стрелы и подъезда. По фото мы назовём точную цену, без доплат на месте."),
             ("Что влияет на цену больше всего?", "Вес груза и вылет стрелы: от них зависит класс машины. Затем время работы и расстояние."), HOME_FAQ[5]]
body = phero(cr, "Цены на услуги манипулятора в Алматы", "Стоимость считаем под задачу: она зависит от веса груза, вылета стрелы, времени работы и расстояния. Пришлите фото груза и адреса в WhatsApp — назовём точную цену до выезда.", "Здравствуйте! Хочу узнать цену на манипулятор")
body += sec_price("Здравствуйте! Хочу узнать цену на манипулятор")
body += '<section class="sec grid-d"><div class="wrap">%s%s</div></section>' % (sec_head("Что прислать для точного расчёта", None), rows(PREP))
body += sec_faq(price_faq) + sec_form(cls="dark2")
page("/ceny/", "Цены на манипулятор в Алматы — расчёт по фото | Manipuliator.kz",
     "Сколько стоит манипулятор в Алматы: от чего зависит цена и как получить точный расчёт по фото груза в WhatsApp до выезда.",
     body, active="ceny", ld_=[crumbs_ld(cr), faq_ld(price_faq)], wa_msg="Здравствуйте! Хочу узнать цену на манипулятор", prio="0.8")

# Районы
cr = [("Главная", "/"), ("Районы", "/rayony/")]
body = phero(cr, "Манипулятор по районам Алматы", "Подаём манипулятор во все районы Алматы: от центра с узкими дворами до частного сектора и предгорий.", "Здравствуйте! Нужен манипулятор")
body += sec_districts("grid-d") + sec_services(cls="dark") + sec_form(cls="dark2")
page("/rayony/", "Манипулятор по районам Алматы | Manipuliator.kz",
     "Услуги манипулятора во всех районах Алматы: Алатауский, Алмалинский, Ауэзовский, Бостандыкский, Жетысуский, Медеуский, Наурызбайский, Турксибский.",
     body, active="rayony", ld_=[crumbs_ld(cr)], prio="0.7")

for slug, name, loc, about in DISTRICTS:
    cr = [("Главная", "/"), ("Районы", "/rayony/"), (name + " район", "/rayony/%s/" % slug)]
    h1 = "Манипулятор в %s районе Алматы" % loc
    msg = "Здравствуйте! Нужен манипулятор в %s районе" % loc
    lead = "Услуги манипулятора в %s районе Алматы: перевозка контейнеров, бытовок, ЖБИ, стройматериалов и оборудования. %s" % (loc, about)
    faq = [("Подаёте манипулятор в %s район?" % name, "Да, работаем во всех районах Алматы, включая %s район. Время подачи согласуем при заявке." % name),
           ("Какой манипулятор нужен для вашего двора?", "Пришлите фото подъезда и площадки: для узких дворов подойдёт малый манипулятор, для бездорожья — вездеход."),
           HOME_FAQ[0]]
    body = phero(cr, h1, lead, msg)
    body += sec_services("Что перевозим в районе", None, cls="dark") + sec_types(cls="grid-l") + sec_faq(faq, cls="grid-l") + sec_districts() + sec_form(cls="grid-d", msg=msg)
    page("/rayony/%s/" % slug, "Манипулятор в %s районе Алматы | Manipuliator.kz" % loc,
         "Манипулятор в %s районе Алматы: перевозка контейнеров, бытовок, ЖБИ и стройматериалов. Подбор техники по фото в WhatsApp." % loc,
         body, ld_=[crumbs_ld(cr), faq_ld(faq)], wa_msg=msg, prio="0.6")

# Статьи
cr = [("Главная", "/"), ("Статьи", "/stati/")]
body = phero(cr, "Статьи о манипуляторах", "Как выбрать технику, от чего зависит цена и как подготовить груз к перевозке.", "Здравствуйте! Есть вопрос по манипулятору")
body += sec_articles() + sec_form()
page("/stati/", "Статьи о манипуляторах | Manipuliator.kz", "Полезные статьи: цена манипулятора в Алматы, как выбрать технику, манипулятор или автокран, перевозка контейнеров.",
     body, active="stati", ld_=[crumbs_ld(cr)], prio="0.6")

for a in ARTICLES:
    cr = [("Главная", "/"), ("Статьи", "/stati/"), (a["h1"], "/stati/%s/" % a["slug"])]
    secs = "".join("<h2>%s</h2><p>%s</p>" % (t(h), t(p)) for h, p in a["body"])
    links = "".join('<a href="/uslugi/%s/">%s</a>' % (l, t(SVC_BY[l]["card"])) for l in a["links"])
    body = '<section class="phero grid-d"><div class="wrap">%s<h1>%s</h1><p class="lead">%s</p></div></section>' % (crumbs_html(cr), t(a["h1"]), t(a["lead"]))
    body += '<section class="sec grid-l"><div class="wrap"><article class="prose"><p class="meta">Обновлено <time datetime="%s">%s</time></p>%s<h2>Связанные услуги</h2><div class="chips">%s</div></article></div></section>' % (
        S["updated"], date.fromisoformat(S["updated"]).strftime("%d.%m.%Y"), secs, links)
    body += sec_articles(cls="grid-l", exclude=a["slug"]).replace('class="sec grid-l"', 'class="sec dark2"', 1).replace("<h2>Полезно знать</h2>", "<h2>Другие статьи</h2>") + sec_form()
    art = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"], "datePublished": S["updated"], "dateModified": S["updated"],
           "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID}, "mainEntityOfPage": BASE + "/stati/%s/" % a["slug"], "image": BASE + "/assets/og.png", "inLanguage": "ru-KZ"}
    page("/stati/%s/" % a["slug"], (a["title"] + " | Manipuliator.kz") if len(a["title"]) <= 42 else a["title"], a["desc"], body, ld_=[crumbs_ld(cr), art], article=True, prio="0.5")

# Приложение
cr = [("Главная", "/"), ("Приложение", "/prilozhenie/")]
app_faq = [("Это бесплатно?", "Да, приложение бесплатное, регистрация не нужна."),
           ("Нужно ли скачивать из Play Market или App Store?", "Нет, приложение ставится прямо с этой страницы за пару секунд и занимает меньше места, чем обычное."),
           ("Работает ли без интернета?", "Открытые раньше страницы загружаются и без интернета, а кнопка звонка работает всегда."),
           ("Как удалить приложение?", "Как любое другое: долгое нажатие на иконку и «Удалить».")]
how = [("Android", [("Нажмите «Установить»", "Кнопка на этой странице, в браузере Chrome."), ("Подтвердите", "В окне выберите «Установить» — иконка появится на экране телефона.")]),
       ("iPhone", [("Откройте в Safari", "Установка на iPhone работает только из Safari."), ("Нажмите «Поделиться»", "Квадрат со стрелкой вверх внизу экрана."), ("«На экран Домой»", "Выберите этот пункт и нажмите «Добавить».")]),
       ("Компьютер", [("Chrome или Edge", "Нажмите «Установить» на этой странице или значок установки справа в адресной строке.")])]
app_gets = [("Звонок в одно касание", "Номер всегда под рукой, искать сайт или контакт не нужно."),
            ("Заявка в WhatsApp", "Форма отправляет готовую заявку с описанием груза."),
            ("ИИ-консультант", "Подскажет, какой манипулятор нужен под ваш груз."),
            ("Все услуги и техника", "Контейнеры, бытовки, ЖБИ, спецтехника — с фото машин."),
            ("Открывается мгновенно", "Работает быстро даже при слабом интернете.")]
body = """<section class="phero grid-d"><div class="wrap">%s<div class="phero-g"><div><h1>Приложение Manipuliator.kz</h1><p class="lead">%s</p>
<div class="btns" style="margin-top:26px"><button class="btn btn-y" type="button" data-install hidden>%sУстановить приложение</button><p class="app-ok" data-installed hidden>Приложение уже установлено</p></div>
<p class="app-note">%s</p></div><div class="app-pic"><img src="/assets/icon-512.png" width="512" height="512" alt="Иконка приложения Manipuliator.kz" fetchpriority="high"></div></div></div></section>""" % (
    crumbs_html(cr), t("Заказать манипулятор в Алматы прямо с экрана телефона: звонок, заявка в WhatsApp и подбор техники в одно касание. Бесплатно, без Play Market и App Store."),
    ic("up").replace('d="M12 19V5M5 12l7-7 7 7"', 'd="M12 5v14M5 12l7 7 7-7"'), t("Android, iPhone и компьютер. Ставится за пару секунд."))
cards = "".join('<div><b>%s</b>%s</div>' % (esc(n), rows(st)) for n, st in how)
body += '<section class="sec grid-l"><div class="wrap">%s<div class="spec app-how">%s</div></div></section>' % (sec_head("Как установить", "Выберите своё устройство."), cards)
body += '<section class="sec grid-d"><div class="wrap">%s%s</div></section>' % (sec_head("Что есть в приложении", None), rows(app_gets))
body += sec_faq(app_faq) + sec_form(cls="dark2")
page("/prilozhenie/", "Приложение Manipuliator.kz — установить бесплатно", "Бесплатное приложение для заказа манипулятора в Алматы: звонок, заявка в WhatsApp и подбор техники в одно касание. Установка без Play Market.",
     body, active="prilozhenie", ld_=[crumbs_ld(cr), faq_ld(app_faq), {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Manipuliator.kz",
     "operatingSystem": "Android, iOS, Windows, macOS", "applicationCategory": "BusinessApplication", "url": BASE + "/prilozhenie/",
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KZT"}, "publisher": {"@id": ORG_ID}}], prio="0.5")

# Контакты
cr = [("Главная", "/"), ("Контакты", "/kontakty/")]
extra = ""
if S["address"]:
    extra += '<div><b>Адрес</b>%s</div>' % t("Алматы, " + S["address"])
if S["hours"]:
    extra += '<div><b>График</b>%s</div>' % t(S["hours"])
body = '<section class="phero grid-d"><div class="wrap">%s<h1>Контакты</h1><p class="lead">%s</p><div class="contacts" style="margin-top:28px">%s%s</div></div></section>' % (
    crumbs_html(cr), t("Звоните или пишите в WhatsApp — подберём манипулятор и назовём цену. Работаем по всему Алматы."),
    tel_a("big", esc(S["phone_display"])), cta_btns("Здравствуйте! Нужен манипулятор"))
maps = ""
if S["address"]:
    from urllib.parse import quote
    q = "Алматы, " + S["address"]
    maps = '<div class="chips" style="margin-top:20px"><a href="https://2gis.kz/almaty/search/%s" target="_blank" rel="noopener">Открыть в 2ГИС</a><a href="https://www.google.com/maps/search/?api=1&amp;query=%s" target="_blank" rel="noopener">Открыть в Google Картах</a></div>' % (quote(q), quote(q))
body += '<section class="sec grid-l"><div class="wrap"><div class="spec"><div><b>Телефон и WhatsApp</b>%s</div><div><b>Зона работы</b>Алматы, все районы</div>%s</div>%s</div></section>' % (esc(S["phone_display"]), extra, maps)
body += sec_form()
page("/kontakty/", "Контакты — манипулятор в Алматы | Manipuliator.kz", "Телефон и WhatsApp для заказа манипулятора в Алматы. Подбор техники и расчёт цены по фото груза.",
     body, active="kontakty", ld_=[crumbs_ld(cr)], prio="0.6")

# Политика
cr = [("Главная", "/"), ("Политика конфиденциальности", "/politika/")]
pol = [("Какие данные мы получаем", "Имя, номер телефона и описание задачи, которые вы сами указываете в форме заявки, в чате на сайте или в сообщении в WhatsApp."),
       ("Зачем", "Только чтобы ответить на заявку, подобрать технику и рассчитать стоимость. Мы не передаём данные третьим лицам и не используем их для рассылок."),
       ("Как отправляется заявка", "Форма на сайте не хранит данные на сервере: заявка открывается в WhatsApp, и вы сами решаете, отправлять ли сообщение."),
       ("ИИ-консультант", "Вопросы в чате на сайте обрабатываются автоматически, чтобы дать ответ. Не указывайте в чате лишних личных данных."),
       ("Аналитика", "Сайт может использовать сервисы Google для подсчёта посещений и нажатий на кнопки связи. Эти данные обезличены."),
       ("Связь", "По вопросам обработки данных напишите нам в WhatsApp или позвоните: %s." % S["phone_display"])]
body = '<section class="phero grid-d"><div class="wrap">%s<h1 class="h1s">Политика конфиденциальности</h1></div></section>' % crumbs_html(cr)
body += '<section class="sec grid-l"><div class="wrap"><div class="prose">%s</div></div></section>' % "".join("<h2>%s</h2><p>%s</p>" % (t(h), t(p)) for h, p in pol)
page("/politika/", "Политика конфиденциальности | Manipuliator.kz", "Как сайт manipuliator.kz обрабатывает имя, телефон и описание заявки.", body, ld_=[crumbs_ld(cr)], prio="0.2")

# 404
body = '<section class="e404 grid-d"><div class="wrap"><h1>Страница не найдена</h1><p class="lead" style="margin-top:16px;color:#C9CED4;max-width:560px">Возможно, адрес изменился. Перейдите на главную или напишите нам — подберём манипулятор.</p><div class="btns" style="margin-top:26px"><a class="btn btn-y" href="/">На главную</a>%s</div></div></section>' % wa_a("btn btn-o", ic("wa") + "WhatsApp", "Здравствуйте! Нужен манипулятор")
page("/404", "Страница не найдена | Manipuliator.kz", "Страница не найдена.", body, noindex=True)

# ---------- запись ----------
def build():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    # статика
    shutil.copytree(os.path.join(ASSETS, "fonts"), os.path.join(DIST, "assets", "fonts"))
    if os.path.isdir(IMG_DIR):
        shutil.copytree(IMG_DIR, os.path.join(DIST, "assets", "img"))
    for fn in ("og.png", "logo.webp", "favicon-32.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
        if os.path.exists(os.path.join(ASSETS, fn)):
            shutil.copy(os.path.join(ASSETS, fn), os.path.join(DIST, "assets", fn))
    if os.path.exists(os.path.join(ASSETS, "favicon.ico")):
        shutil.copy(os.path.join(ASSETS, "favicon.ico"), os.path.join(DIST, "favicon.ico"))
    shutil.copy(os.path.join(SRC, "app.js"), os.path.join(DIST, "assets", "app.js"))

    for p in PAGES:
        out = head(p) + '<body>' + header(p["active"]) + '<main id="main">' + p["body"] + "</main>" + footer(p["wa_msg"], p["home"]) + "</body></html>"
        out = re.sub(r">\s*\n\s*<", "><", out)
        if p["path"] == "/404":
            fp = os.path.join(DIST, "404.html")
        else:
            d = os.path.join(DIST, p["path"].strip("/"))
            os.makedirs(d, exist_ok=True)
            fp = os.path.join(d, "index.html")
        with open(fp, "w", encoding="utf-8") as f:
            f.write(out)

    # sitemap
    urls = "".join("<url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>" % (BASE, p["path"], S["updated"], p["prio"]) for p in PAGES if not p["noindex"])
    open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % urls)
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "anthropic-ai", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "Googlebot", "YandexBot", "DuckAssistBot", "Meta-ExternalAgent", "CCBot"]
    robots = "User-agent: *\nAllow: /\nDisallow: /api/\n\n" + "".join("User-agent: %s\nAllow: /\n\n" % b for b in bots) + "Sitemap: %s/sitemap.xml\n" % BASE
    open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8").write(robots)

    # llms.txt
    L = ["# %s — услуги манипулятора в Алматы" % S["brand"], "",
         "> Перевозка и подъём грузов краном-манипулятором в Алматы. %s. %s." % (FACTS["fleet"], FACTS["types"]), "",
         "Телефон и WhatsApp: %s. Сайт: %s/. Цены считаются под задачу по фото груза." % (S["phone_display"], BASE), "", "## Услуги"]
    L += ["- [%s](%s/uslugi/%s/): %s" % (s["h1"], BASE, s["slug"], s["lead"]) for s in SERVICES]
    L += ["", "## Виды манипуляторов"] + ["- [%s](%s/tehnika/%s/): %s" % (x["name"], BASE, x["slug"], x["tasks"]) for x in TYPES]
    L += ["", "## Районы Алматы"] + ["- [%s район](%s/rayony/%s/)" % (n, BASE, sl) for sl, n, _, _ in DISTRICTS]
    L += ["", "## Цена", "Цена зависит от: " + "; ".join("%s — %s" % (a, b.rstrip(".")) for a, b in PRICE_FACTORS) + ". Подробнее: %s/ceny/" % BASE]
    L += ["", "## Частые вопросы"] + ["- %s %s" % (q, a) for q, a in HOME_FAQ]
    L += ["", "## Статьи"] + ["- [%s](%s/stati/%s/)" % (a["title"], BASE, a["slug"]) for a in ARTICLES]
    open(os.path.join(DIST, "llms.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")

    man = {"id": "/", "name": "Manipuliator.kz — манипулятор в Алматы", "short_name": "Manipuliator", "start_url": "/?source=app", "scope": "/",
           "display": "standalone", "orientation": "portrait", "background_color": "#0E1013", "theme_color": "#0E1013", "lang": "ru", "dir": "ltr",
           "description": "Услуги манипулятора в Алматы: перевозка и подъём грузов. Звонок и заявка в WhatsApp в одно касание.",
           "categories": ["business", "utilities"],
           "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                     {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                     {"src": "/assets/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
           "shortcuts": [{"name": "Услуги", "url": "/uslugi/", "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192"}]},
                         {"name": "Цены", "url": "/ceny/", "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192"}]},
                         {"name": "Контакты", "url": "/kontakty/", "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192"}]}]}
    open(os.path.join(DIST, "site.webmanifest"), "w", encoding="utf-8").write(json.dumps(man, ensure_ascii=False))

    # офлайн-страница и service worker (приложение работает без интернета)
    off = head(dict(path="/offline/", title="Нет интернета | Manipuliator.kz", desc="Нет подключения к интернету.", ld=[], noindex=True)).replace('<link rel="canonical" href="%s/offline/">' % BASE, "")
    off += '<body><main id="main"><section class="e404 grid-d"><div class="wrap"><h1>Нет интернета</h1><p class="lead" style="margin-top:16px;color:#C9CED4;max-width:560px">%s</p><div style="margin-top:26px">%s</div></div></section></main></body></html>' % (
        t("Страница не загрузилась. Позвонить можно и без интернета — нажмите кнопку ниже."), tel_a("btn btn-y", ic("phone") + "Позвонить " + esc(S["phone_display"])))
    os.makedirs(os.path.join(DIST, "offline"), exist_ok=True)
    open(os.path.join(DIST, "offline", "index.html"), "w", encoding="utf-8").write(off)
    precache = ["/", "/offline/", "/kontakty/", "/uslugi/", "/ceny/", "/assets/app.js?v=" + JS_VER, "/assets/logo.webp", "/assets/icon-192.png",
                "/assets/fonts/unbounded-cyrillic-700-normal.woff2", "/assets/fonts/onest-cyrillic-400-normal.woff2", "/assets/fonts/onest-cyrillic-600-normal.woff2"]
    swv = hashlib.md5(("".join(sorted(p["path"] for p in PAGES)) + CSS + JS_VER + S["updated"] + S["phone_tel"]).encode()).hexdigest()[:10]
    sw_js = open(os.path.join(SRC, "sw.js"), encoding="utf-8").read().replace("__VER__", swv).replace("__PRECACHE__", json.dumps(precache))
    open(os.path.join(DIST, "sw.js"), "w", encoding="utf-8").write(sw_js)

    # база знаний чата
    kb = {"phone": S["phone_display"], "tel": S["phone_tel"], "wa": S["whatsapp"], "items": []}
    for s in SERVICES:
        kb["items"].append({"k": " ".join([s["card"], s["h1"], s["short"]] + [i[0] for i in s["items"]]), "a": s["lead"], "u": "/uslugi/%s/" % s["slug"], "n": s["card"], "m": s["wa"]})
        for q, a in s["faq"]:
            kb["items"].append({"k": q + " " + s["card"], "a": a, "u": "/uslugi/%s/" % s["slug"], "n": s["card"], "m": s["wa"]})
    for x in TYPES:
        kb["items"].append({"k": x["name"] + " " + x["card"] + " " + x["tasks"], "a": x["lead"] + " Что возит: " + x["tasks"], "u": "/tehnika/%s/" % x["slug"], "n": x["name"], "m": "Здравствуйте! Нужен " + x["name"].lower()})
    for q, a in HOME_FAQ:
        kb["items"].append({"k": q, "a": a, "u": "", "n": "", "m": ""})
    kb["items"].append({"k": "цена стоимость сколько стоит прайс тариф час", "a": "Цена зависит от веса груза, вылета стрелы, времени работы и расстояния. Пришлите фото груза и адреса в WhatsApp — назовём точную стоимость до выезда.", "u": "/ceny/", "n": "Цены", "m": "Здравствуйте! Хочу узнать цену на манипулятор"})
    kb["items"].append({"k": "подготовить подготовка что нужно опоры подъезд", "a": " ".join("%s: %s" % (a, b) for a, b in PREP), "u": "/ceny/", "n": "", "m": ""})
    for sl, n, loc, about in DISTRICTS:
        kb["items"].append({"k": n + " район " + about, "a": "Да, работаем в %s районе. %s" % (loc, about), "u": "/rayony/%s/" % sl, "n": n + " район", "m": "Здравствуйте! Нужен манипулятор в %s районе" % loc})
    kbj = json.dumps(kb, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(DIST, "kb.json"), "w", encoding="utf-8").write(kbj)
    # для серверной функции чата
    sysprompt = ("Ты — ИИ-консультант сайта %s (услуги манипулятора в Алматы). Отвечай коротко, по-русски, дружелюбно, 1–4 предложения. "
                 "Отвечай только по базе знаний ниже. Никогда не называй цены, сроки подачи, скидки и характеристики машин, которых нет в базе: "
                 "вместо этого предлагай прислать фото груза и адреса в WhatsApp или позвонить %s. Не обещай того, чего нет в базе. "
                 "Если вопрос не про манипуляторы и перевозку грузов — вежливо верни разговор к заказу.\n\nБАЗА ЗНАНИЙ:\n%s") % (
        S["brand"], S["phone_display"], open(os.path.join(DIST, "llms.txt"), encoding="utf-8").read() + "\n" + "\n".join("- %s: %s" % (a, b) for a, b in PREP + PRICE_FACTORS))
    os.makedirs(os.path.join(ROOT, "api"), exist_ok=True)
    open(os.path.join(ROOT, "api", "_kb.js"), "w", encoding="utf-8").write("export const SYSTEM = %s;\n" % json.dumps(sysprompt, ensure_ascii=False))
    print("OK: %d страниц -> dist/" % len(PAGES))

if __name__ == "__main__":
    build()
