MANIPULIATOR.KZ — ЗАПУСК И ОБНОВЛЕНИЕ

1. ЧТО ПОМЕНЯТЬ ПЕРЕД ЗАПУСКОМ — файл src/data.py, блок SITE:
   phone_display, phone_tel, whatsapp — реальный номер клиента (сейчас стоит заглушка +7 700 000 00 00).
   address, hours — заполнить, только если клиент подтвердит; пустые поля на сайте не выводятся.
   gtm_id / ga_id / conversion_send_to — ID тегов Google, когда будет реклама.
   Все страницы, разметка, sitemap, llms.txt и чат берут данные отсюда — менять больше нигде не нужно.

2. GITHUB + VERCEL
   Залить всю папку в новый репозиторий GitHub → Vercel → Add New Project → импорт репозитория.
   Настройки сборки берутся из vercel.json (buildCommand: python3 src/build.py, outputDirectory: dist). Ничего не менять.

3. ДОМЕН manipuliator.kz
   Vercel → проект → Settings → Domains: добавить www.manipuliator.kz (основной) и manipuliator.kz с редиректом на www.
   У регистратора: A-запись @ → 76.76.21.21, CNAME www → cname.vercel-dns.com. Старые A/AAAA для @ и www удалить, MX и TXT не трогать.
   Редирект www настраивать только в Vercel → Domains, не в vercel.json.

4. ИИ-ЧАТ
   Без ключа работает встроенный автоответчик по базе сайта.
   Для умного режима: Vercel → Settings → Environment Variables → ANTHROPIC_API_KEY = ключ, затем Redeploy.

5. ИЗОБРАЖЕНИЯ
   Список и промпты — assets/orig/SPISOK-IZOBRAZHENIY.txt.
   PNG кладутся в assets/orig/, конвертация: python3 src/images.py (нужен Pillow). Готовые webp лежат в assets/img/ и коммитятся в репозиторий.
   Превью для мессенджеров и иконки: python3 src/og.py.

6. ПОСЛЕ ЗАПУСКА
   Search Console: добавить ресурс, отправить https://www.manipuliator.kz/sitemap.xml, запросить индексирование главной и услуг.
   Google Business Profile, 2ГИС, Instagram, WhatsApp Business — ссылка на сайт.
   Проверка скорости живого сайта с тегами: https://www.anuken.kz/skorost.html
