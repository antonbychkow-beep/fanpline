#!/usr/bin/env python3
"""Сборка внутренних страниц Фанплайн из общих блоков главной.

Шапка, подвал, форма заявки, блоки «Доставка/оплата/гарантия», «Инжиниринг»
и «Преимущества» берутся из index.html (между комментариями-маркерами),
поэтому правятся в одном месте. Запуск из корня репозитория:

    python3 tools/build_pages.py

Скрипт также пишет assets/js/products.js (данные товаров для shop.js)
и проставляет на главной ссылки на внутренние страницы.
В WordPress каждый фрагмент соответствует шаблону темы — см. README.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from heroes import render as _hero  # noqa: E402

def hero_svg(name):
    # pathLength=1 — для прорисовки линий (stroke-dashoffset 1 → 0) в shop.js
    svg = _hero(name)
    n = [0]
    def add(m):
        d = min(n[0] * 0.05, 1.2); n[0] += 1
        return '<%s pathLength="1" style="--d:%.2fs"' % (m.group(1), d)
    return re.sub(r'<(path|circle|rect|line|polyline)(?![^>]*ill__dash)', add, svg)

def read(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def write(p, s): open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(s)

# ---------------------------------------------------------------- данные
# Категории: slug, название, картинка, группа для фильтра каталога, ярлык на карточке
CATS = [
    ('linii-raspilovki', 'Линии раскряжевки и распиловки бревен', 'sawline', 'saw', 'Распиловка'),
    ('okorka', 'Окорочные станки', 'debarker', 'saw', 'Распиловка'),
    ('stopoukladchik', 'Стопоукладчики', 'stacker', 'aux', 'Вспомогательное'),
    ('sushilki', 'Сушилки шпона', 'dryer', 'veneer', 'Шпон'),
    ('shlifovanie', 'Шлифование', 'sander', 'proc', 'Обработка'),
    ('luchenie', 'Лущение шпона', 'lathe', 'veneer', 'Шпон'),
    ('latofleks', 'Латофлекс', 'latoflex', 'ply', 'Фанера'),
    ('pressovanie-faneri', 'Прессование фанеры', 'press', 'ply', 'Фанера'),
    ('gnutokleenie-pressa', 'Гнутоклееные пресса', 'bentpress', 'ply', 'Фанера'),
    ('remont-shpona', 'Ремонт шпона', 'patch', 'veneer', 'Шпон'),
    ('drobilki', 'Дробление отходов', 'chipper', 'aux', 'Вспомогательное'),
    ('kleenanesenie', 'Клеенанесение', 'glue', 'ply', 'Фанера'),
    ('obrezka-faneri', 'Форматно обрезные станки', 'trimsaw', 'proc', 'Обработка'),
    ('linii-dsp', 'Линии ДСП', 'dsp', 'board', 'Плиты'),
    ('laminirovanie', 'Ламинирование плит', 'laminate', 'board', 'Плиты'),
    ('stanki-s-chpu', 'Станки с ЧПУ', 'cnc', 'proc', 'Обработка'),
    ('stanki-ship-paz', 'Станки «шип-паз»', 'tenoner', 'proc', 'Обработка'),
    ('gidro-podemniki', 'Гидравлические подъемники', 'lift', 'aux', 'Вспомогательное'),
]
GROUPS = [('all', 'Все категории'), ('saw', 'Распиловка и окорка'), ('veneer', 'Шпон'), ('ply', 'Фанера'),
          ('board', 'Плиты и ДСП'), ('proc', 'Обработка и ЧПУ'), ('aux', 'Вспомогательное')]
CAT_NAME = {c[0]: c[1] for c in CATS}

# Размеры картинок (assets/img/*.webp) — для width/height и пропорций
IMG = {
    'angular': (1400, 908), 'bentpress': (1257, 981), 'chipper': (1400, 743), 'cnc': (1400, 940),
    'debarker': (1400, 700), 'dryer': (805, 1013), 'dsp': (1400, 702), 'glue': (1400, 786),
    'hero-line': (1400, 619), 'laminate': (1400, 895), 'lathe': (1400, 748), 'latoflex': (862, 1015),
    'lift': (1260, 899), 'logsaw': (1097, 961), 'multirip': (1400, 894), 'patch': (804, 1022),
    'press': (1351, 985), 'sander': (920, 992), 'sawline': (1400, 854), 'stacker': (1400, 850),
    'tenoner': (1400, 745), 'trimsaw': (1400, 696),
}

# Товары: id, название, цена, картинка, категория, модель
PRODUCTS = [
    ('angular', 'Двухдисковая угловая пилорама', 571500, 'angular', 'linii-raspilovki', 'MJ-2D'),
    ('sf40', 'Линия для кряжевания леса SF 40', 2349500, 'sawline', 'linii-raspilovki', 'SF 40'),
    ('raskr-line', 'Линия раскряжевки и распиловки бревен', 2240280, 'sawline', 'linii-raspilovki', 'SF 30'),
    ('pila', 'Пила распиловочная для бревна', 1651000, 'logsaw', 'linii-raspilovki', 'MJ-1000'),
    ('kryazh', 'Станок для кряжевания леса', 650000, 'logsaw', 'linii-raspilovki', 'MJ-800'),
    ('mjf142', 'Станок для производства бруса MJF142', 317500, 'multirip', 'linii-raspilovki', 'MJF142'),
    ('mjf142g', 'Станок для распиловки бруса MJF142G-0624', 381000, 'multirip', 'linii-raspilovki', 'MJF142G-0624'),
    ('mj141', 'Станок для распиловки доски MJ141-0450', 381000, 'multirip', 'linii-raspilovki', 'MJ141-0450'),
    ('shpon2600', 'Линия для изготовления шпона на 2600 мм', 13000000, 'hero-line', 'luchenie', '2600'),
    ('by215', 'Горячий пресс для фанеры BY215x5, 2440×1220', 4850000, 'press', 'pressovanie-faneri', 'BY215x5'),
    ('mm5613', 'Двухсторонний шлифовальный станок MM5613', 7366000, 'sander', 'shlifovanie', 'MM5613'),
    ('art1515', 'Станок 5-осевой с ЧПУ ART 1515 A-5', 10366629, 'cnc', 'stanki-s-chpu', 'ART 1515 A-5'),
    ('lathe2600', 'Станок для лущения шпона 2600 мм', 1560000, 'lathe', 'luchenie', 'BXQ1826'),
]
PROD = {p[0]: p for p in PRODUCTS}

# ---------------------------------------------------------------- типографика
SHORT = r'(?:в|и|с|к|о|у|а|я|на|по|для|об|от|до|из|за|не|но|при|под|без|над|или|со|во|ко)'

def nb(html):
    """Неразрывный пробел после коротких слов и перед тире — только в тексте, не в тегах и скриптах."""
    parts = re.split(r'(<script\b.*?</script>|<svg\b.*?</svg>|<[^>]+>)', html, flags=re.S | re.I)
    for i in range(0, len(parts), 2):
        t = parts[i]
        t = re.sub(r'(?<![\w-])(' + SHORT + r') (?=\S)', r'\1&nbsp;', t, flags=re.I)
        t = t.replace(' — ', '&nbsp;— ').replace(' – ', '&nbsp;– ')
        t = re.sub(r'(\d) (₽|шт|мм|м|%)', r'\1&nbsp;\2', t)
        t = re.sub(r'\b([A-Z]{1,4}) (?=\d)', r'\1&nbsp;', t)
        parts[i] = t
    return ''.join(parts)

def price(v):
    return '{:,}'.format(v).replace(',', ' ') + ' ₽'

# ---------------------------------------------------------------- общие блоки из index.html
INDEX = read('index.html')

LINKS = [
    ('https://fanpline.ru/shop/', 'catalog.html'),
    ('https://fanpline.ru/about/', 'about.html'),
    ('https://fanpline.ru/contact/', 'contacts.html'),
    ('https://fanpline.ru/wishlist/', 'favorites.html'),
    ('https://fanpline.ru/privacy-policy/', 'privacy.html'),
    ('href="#engineering">Инжиниринг', 'href="engineering.html">Инжиниринг'),
    ('href="#service">Доставка', 'href="delivery.html">Доставка'),
    ('action="https://fanpline.ru/" method="get"', 'action="search.html" method="get"'),
    ('\n        <input type="hidden" name="post_type" value="product">', ''),
]

def relink(s):
    for a, b in LINKS:
        s = s.replace(a, b)
    s = re.sub(r'https://fanpline\.ru/product-category/[a-z0-9-]+/', 'category.html', s)
    return s

def between(s, a, b, keep_end=False):
    i = s.index(a); j = s.index(b, i)
    return s[i:j + (len(b) if keep_end else 0)]

HEADER = relink(between(INDEX, '<!-- Иконки (спрайт)', '<!-- ============ /header.php ============ -->', True))
ENG = relink(between(INDEX, '<!-- 4. Проектирование и инжиниринг -->', '<!-- 5. Доставка, оплата, гарантия -->'))
SERVICE = relink(between(INDEX, '<!-- 5. Доставка, оплата, гарантия -->', '<!-- 6. Наши преимущества -->'))
ADV = relink(between(INDEX, '<!-- 6. Наши преимущества -->', '<!-- 7. Заявка'))
LEAD = relink(between(INDEX, '<!-- 7. Заявка', '</main>'))
FOOTER = relink(between(INDEX, '<!-- ============ footer.php ============ -->', '<!-- ============ /footer.php ============ -->', True))

# дополнительные иконки для внутренних страниц
EXTRA_ICONS = '''  <symbol id="i-check" viewBox="0 0 18 18"><circle cx="9" cy="9" r="9" fill="currentColor"/><path d="M5.5 9.2l2.3 2.3 4.7-4.9" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-truck" viewBox="0 0 26 26"><path d="M1.1 6A1.6 1.6 0 0 1 2.7 4.3h10.8a1.6 1.6 0 0 1 1.7 1.7v11.3H1.1zM16.3 8.7h3.9c.5 0 1 .2 1.3.6l3.1 4.3c.2.3.3.6.3 1v2.8h-8.6z" fill="currentColor"/><circle cx="6.5" cy="19" r="2.8" fill="currentColor"/><circle cx="19" cy="19" r="2.8" fill="currentColor"/></symbol>
  <symbol id="i-shield" viewBox="0 0 26 26"><path d="M13 2.2L4.3 5.4V13c0 5.4 3.7 9.2 8.7 10.8 5-1.6 8.7-5.4 8.7-10.8V5.4z" fill="currentColor"/><path d="M9.2 13l2.7 2.7 4.9-5.4" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-card" viewBox="0 0 26 26"><path d="M4.9 5.4h16.2a2.7 2.7 0 0 1 2.7 2.7v1.6H2.2V8.1a2.7 2.7 0 0 1 2.7-2.7zM2.2 12.5h21.6v5.4a2.7 2.7 0 0 1-2.7 2.7H4.9a2.7 2.7 0 0 1-2.7-2.7z" fill="currentColor"/></symbol>
  <symbol id="i-close" viewBox="0 0 16 16"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></symbol>
  <symbol id="i-plus" viewBox="0 0 16 16"><path d="M8 3v10M3 8h10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
  <symbol id="i-minus" viewBox="0 0 16 16"><path d="M3 8h10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
  <symbol id="i-down" viewBox="0 0 16 16"><path d="M4 6l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-left" viewBox="0 0 18 18"><path d="M14.25 9H3.75M8.25 4.5L3.75 9l4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-mail" viewBox="0 0 18 18"><rect x="2" y="3.5" width="14" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M2.5 5l6.5 5 6.5-5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></symbol>
  <symbol id="i-pin" viewBox="0 0 18 18"><path d="M9 16.5s5.25-4.5 5.25-9A5.25 5.25 0 0 0 3.75 7.5c0 4.5 5.25 9 5.25 9z" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="9" cy="7.5" r="1.9" fill="none" stroke="currentColor" stroke-width="1.6"/></symbol>
  <symbol id="i-clock" viewBox="0 0 18 18"><circle cx="9" cy="9" r="7" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M9 5v4.2l2.6 1.6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></symbol>
  <symbol id="i-cart" viewBox="0 0 24 24"><path d="M2.5 3.5h2.6l2.2 11h10.5l2.3-7.5H6.3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><circle cx="9" cy="19" r="1.6" fill="currentColor"/><circle cx="17" cy="19" r="1.6" fill="currentColor"/></symbol>
  <symbol id="i-doc" viewBox="0 0 16 16"><path d="M4 1.8h5.2L12.5 5v9.2H4z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M9 1.8V5h3.5M6 8.5h4.5M6 11h4.5" fill="none" stroke="currentColor" stroke-width="1.5"/></symbol>
'''
HEADER = HEADER.replace('</svg>\n\n<div class="progress"', EXTRA_ICONS + '</svg>\n\n<div class="progress"', 1)

HEAD = '''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="assets/icons/logo.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Onest:wght@400;500;600;700&family=Oswald:wght@500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/main.css">
<link rel="stylesheet" href="assets/css/pages.css">
<link rel="stylesheet" href="assets/css/mobile.css" media="(max-width: 760px)">
<link rel="stylesheet" href="assets/css/pages-mobile.css" media="(max-width: 760px)">
</head>
<body class="page page--{slug}">

'''
SCRIPTS = '''
<script src="assets/vendor/gsap.min.js" defer></script>
<script src="assets/vendor/ScrollTrigger.min.js" defer></script>
<script src="assets/vendor/lenis.min.js" defer></script>
<script src="assets/js/main.js" defer></script>
<script src="assets/js/products.js" defer></script>
<script src="assets/js/shop.js" defer></script>
</body>
</html>
'''

def ic(name, cls='ic--16'):
    return '<svg class="ic %s"><use href="#i-%s"/></svg>' % (cls, name)

ARROW = ic('arrow')
RIGHT = '<i>' + ic('right', 'ic--18') + '</i>'

def crumbs(items):
    out = ['<a href="./">Главная</a>']
    for href, t in items[:-1]:
        out.append('<a href="%s">%s</a>' % (href, t))
    out.append('<span aria-current="page">%s</span>' % items[-1][1])
    return '<nav class="crumbs" aria-label="Хлебные крошки">' + '<i>/</i>'.join(out) + '</nav>'

def phero(slug, title, tags, items, extra='', short=False):
    """Шапка внутренней страницы: крошки, заголовок, теги и линейная иллюстрация (анимируется)."""
    tg = ''.join('<span class="tag%s">%s</span>' % (' tag--dark' if i == 0 else '', t) for i, t in enumerate(tags))
    return '''<section class="phero%s" data-phero>
  <div class="container phero__inner">
    <div class="phero__text">
      %s
      <h1 class="phero__title">%s</h1>
      %s
      <div class="phero__tags">%s</div>
    </div>
    <div class="phero__ill" aria-hidden="true">%s</div>
  </div>
</section>
''' % (' phero--short' if short else '', crumbs(items), title, extra, tg, hero_svg(slug))

def img(name, alt, lazy=True, cls=''):
    w, h = IMG[name]
    return '<img%s src="assets/img/%s.webp" width="%d" height="%d" alt="%s"%s>' % (
        ' class="%s"' % cls if cls else '', name, w, h, alt, ' loading="lazy"' if lazy else '')

def product_card(pid, extra_cls=''):
    """Карточка товара — та же, что на главной (product__*). shop.js рисует такую же из products.js."""
    p = PROD[pid]
    return '''<li class="product%s" data-id="%s" data-price="%d" data-title="%s">
        <div class="product__image">
          <span class="grain" aria-hidden="true"></span>
          %s
          <button class="product__fav" type="button" aria-label="В избранное" data-fav>%s</button>
        </div>
        <div class="product__body">
          <span class="product__cat">%s</span>
          <a class="product__title" href="product.html?id=%s">%s</a>
          <span class="product__price">%s</span>
          <a class="btn-more" href="product.html?id=%s"><span>Подробнее</span>%s</a>
        </div>
      </li>''' % (extra_cls, pid, p[2], p[1], img(p[3], p[1]), ic('heart'), CAT_NAME[p[4]], pid, p[1], price(p[2]), pid, RIGHT)

def promo(title, text, btn, href='contacts.html#feedback', cls=''):
    return '''<li class="promo %s" data-spot>
        <span class="grain" aria-hidden="true"></span>
        <span class="promo__q" aria-hidden="true">?</span>
        <span class="eyebrow c-lime">Под&nbsp;заказ</span>
        <b class="promo__title">%s</b>
        <p>%s</p>
        <a class="btn btn--lime btn--sm" href="%s"><span>%s</span>%s</a>
      </li>''' % (cls, title, text, href, btn, ic('right'))

def page(slug, title, desc, body, lead=True, service=False, header_lead='#lead'):
    head = HEAD.format(title=title + ' — Фанплайн', desc=desc, slug=slug)
    hdr = HEADER
    if header_lead != '#lead':
        hdr = hdr.replace('href="#lead"', 'href="%s"' % header_lead)
    html = head + hdr + '\n\n<main>\n\n' + body + (SERVICE if service else '') + (LEAD if lead else '') + '</main>\n\n' + FOOTER + SCRIPTS
    html = nb(html)
    write(slug + '.html', html)
    print('  ', slug + '.html')

# ================================================================ страницы
def catalog():
    chips = ''.join('<button class="chip%s" type="button" data-filter="%s">%s</button>' % (' is-on' if k == 'all' else '', k, t) for k, t in GROUPS)
    cards = []
    for slug, name, im, grp, label in CATS:
        cards.append('''<li class="ccard" data-group="%s" data-name="%s">
        <a class="ccard__link" href="category.html" data-spot>
          <span class="ccard__media"><span class="grain" aria-hidden="true"></span>%s<span class="ccard__label">%s</span></span>
          <span class="ccard__body"><b>%s</b><span class="ccard__more">Смотреть оборудование<i>%s</i></span></span>
        </a>
      </li>''' % (grp, name.lower(), img(im, name), label, name, ic('right', 'ic--16')))
    cards.append(promo('Не нашли нужное оборудование?', 'Поставляем станки и линии под ваш проект от проверенных заводов Китая. Опишите задачу — подберём и пришлём КП.', 'Подобрать оборудование', '#lead', 'promo--wide'))
    body = phero('catalog', 'Список <br>оборудования', ['18 категорий', 'Поставка из Китая', 'Доставка по всей России'], [('', 'Список оборудования')]) + '''
<section class="section catalog" data-catalog>
  <div class="container">
    <div class="toolbar">
      <div class="chips" role="tablist" aria-label="Группы оборудования">%s</div>
      <label class="finder finder--grey">%s<input type="search" placeholder="Найти категорию или модель" data-cat-search aria-label="Найти категорию"></label>
    </div>
    <ul class="cgrid" data-cat-grid>
      %s
    </ul>
    <p class="empty-note" data-cat-empty hidden>Ничего не нашли. Попробуйте другое слово или <a class="link-u c-green" href="#lead">оставьте заявку</a>&nbsp;— подберём сами.</p>
  </div>
</section>
''' % (chips, ic('search'), '\n      '.join(cards))
    page('catalog', 'Список оборудования', 'Каталог: 18 категорий деревообрабатывающего оборудования из Китая — от раскряжёвки бревен до ЧПУ.', body, service=True)

def category():
    ids = ['angular', 'sf40', 'raskr-line', 'pila', 'kryazh', 'mjf142', 'mjf142g', 'mj141']
    side = ''.join('<li><a href="category.html"%s>%s</a></li>' % (' class="is-on" aria-current="page"' if s == 'linii-raspilovki' else '', n)
                   for s, n in sorted(CAT_NAME.items(), key=lambda x: x[1].replace('«', '')))
    lo, hi = min(PROD[i][2] for i in ids), max(PROD[i][2] for i in ids)
    body = phero('category', 'Линии раскряжевки <br>и распиловки бревен', ['8 позиций', 'от ' + price(lo), 'Доставка по всей России'],
                 [('catalog.html', 'Список оборудования'), ('', 'Линии раскряжевки и распиловки бревен')]) + '''
<section class="section shop" data-shop data-min="%d" data-max="%d">
  <div class="container shop__inner">
    <aside class="side" data-side>
      <button class="side__toggle" type="button" data-side-toggle aria-expanded="false">Фильтры и категории %s</button>
      <div class="side__body"><div class="side__inner">
        <label class="finder finder--grey">%s<input type="search" placeholder="Поиск товаров" data-shop-search aria-label="Поиск товаров"></label>
        <div class="side__block">
          <h2 class="side__title">Список оборудования</h2>
          <ul class="side__list">%s</ul>
        </div>
        <div class="side__block">
          <h2 class="side__title">Цена, ₽</h2>
          <div class="range" data-range>
            <div class="range__inputs">
              <label>от <input type="text" inputmode="numeric" data-range-from value="%s"></label>
              <label>до <input type="text" inputmode="numeric" data-range-to value="%s"></label>
            </div>
            <div class="range__track"><i data-range-fill></i>
              <input type="range" min="%d" max="%d" step="500" value="%d" data-range-lo aria-label="Цена от">
              <input type="range" min="%d" max="%d" step="500" value="%d" data-range-hi aria-label="Цена до">
            </div>
            <div class="range__btns">
              <button class="btn btn--green btn--sm" type="button" data-range-apply><span>Применить</span></button>
              <button class="btn btn--grey btn--sm" type="button" data-range-reset><span>Сбросить</span></button>
            </div>
          </div>
        </div>
        <div class="consult" data-spot>
          <span class="grain" aria-hidden="true"></span>
          <b>Нужна консультация?</b>
          <a href="tel:+78002500851">+7 800 250 08 51</a>
          <small>09:00–20:00</small>
        </div>
      </div></div>
    </aside>
    <div class="shop__main">
      <div class="shop__bar">
        <span class="c-muted" data-shop-count>Показаны все (8)</span>
        <label class="select"><select data-sort aria-label="Сортировка">
          <option value="">Исходная сортировка</option>
          <option value="price-asc">Сначала дешевле</option>
          <option value="price-desc">Сначала дороже</option>
          <option value="name">По названию</option>
        </select>%s</label>
      </div>
      <ul class="products products--3" data-shop-grid>
        %s
        %s
      </ul>
      <p class="empty-note" data-shop-empty hidden>В этом диапазоне цен ничего нет. <button class="link-u c-green" type="button" data-range-reset>Сбросить фильтр</button></p>
    </div>
  </div>
</section>
''' % (lo, hi, ic('down'), ic('search'), side, price(lo)[:-2], price(hi)[:-2], lo, hi, lo, lo, hi, hi, ic('down'),
       '\n        '.join(product_card(i) for i in ids),
       promo('Не нашли нужную линию?', 'Подберём оборудование под вашу задачу и отправим коммерческое предложение.', 'Подобрать оборудование', '#lead', 'promo--tall'))
    page('category', 'Линии раскряжевки и распиловки бревен', 'Линии раскряжевки и распиловки бревен из Китая: цены, характеристики, доставка по России.', body, service=True)

def product():
    p = PROD['sf40']
    thumbs = ''.join('<button class="gallery__thumb%s" type="button" data-thumb="%d" aria-label="Фото %d">%s</button>' % (' is-on' if k == 0 else '', k, k + 1, img('sawline', '', True, 'v%d' % k)) for k in range(4))
    specs = [('Модель', 'SF 40', 'model'), ('Категория', 'Линии раскряжевки и распиловки бревен', 'cat'),
             ('Диаметр бревна', 'до 400 мм', ''), ('Длина бревна', 'до 6 м', ''), ('Мощность пилы', '15 кВт', ''), ('Производительность', 'до 40 м³ в смену', '')]
    rows = ''.join('<tr><th>%s</th><td%s>%s</td></tr>' % (a, ' data-p="%s"' % k if k else '', b) for a, b, k in specs)
    others = ['raskr-line', 'pila', 'kryazh', 'angular']
    body = '''<section class="pbar">
  <div class="container">%s</div>
</section>

<section class="section pcard" data-product="sf40">
  <div class="container pcard__inner">
    <div class="gallery" data-gallery>
      <div class="gallery__main" data-spot>
        <span class="grain" aria-hidden="true"></span>
        <span class="gallery__frame" data-gallery-main>%s</span>
      </div>
      <div class="gallery__thumbs">%s</div>
    </div>
    <div class="pinfo">
      <a class="eyebrow c-green pinfo__cat" href="category.html" data-p="cat">%s</a>
      <h1 class="pinfo__title" data-p="title">%s</h1>
      <div class="pinfo__price"><b data-p="price">%s</b><span>Ориентировочная цена</span></div>
      <div class="pinfo__actions">
        <button class="btn-more pinfo__buy" type="button" data-to-cart><span>Оставить заявку</span>%s</button>
        <button class="btn btn--grey pinfo__fav" type="button" data-fav>%s<span>В избранное</span></button>
      </div>
      <p class="pinfo__note">Оборудование поставляется под заказ из Китая. После заявки менеджер свяжется с вами и пришлёт коммерческое предложение со сроками и стоимостью доставки.</p>
      <ul class="pinfo__feats">
        <li>%s<b>Доставка по всей России</b><span>по тарифам транспортной компании</span></li>
        <li>%s<b>Расширенная гарантия</b><span>на всё поставляемое оборудование</span></li>
        <li>%s<b>Оплата</b><span>для юридических лиц, ИП и физических лиц</span></li>
      </ul>
      <div class="pinfo__ask">
        <div><small>Вопросы по этой линии?</small><a href="tel:+78002500851">+7 800 250 08 51</a></div>
        <div class="pinfo__msg">
          <a class="pill pill--light" href="https://wa.me/79842733818" target="_blank" rel="noopener">%s WhatsApp</a>
          <a class="pill pill--light" href="https://t.me/DmitryiZA" target="_blank" rel="noopener">%s Telegram</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section section--tight ptabs" data-tabs>
  <div class="container">
    <nav class="tabs" aria-label="Разделы товара">
      <a class="tabs__link is-on" href="#desc">Описание</a>
      <a class="tabs__link" href="#specs">Характеристики</a>
      <a class="tabs__link" href="#pay">Доставка и оплата</a>
      <i class="tabs__bar" data-tabs-bar></i>
    </nav>
    <div class="ptabs__grid">
      <div id="desc" class="ptabs__col">
        <h2 class="h3">Описание</h2>
        <div class="note-box">
          <b>Здесь — текст описания из карточки товара на текущем сайте</b>
          <p>Назначение линии, состав оборудования, производительность, комплектация. Текст переносится из WooCommerce без изменений смысла.</p>
        </div>
        <div id="pay" class="ptabs__pay">
          <h2 class="h3">Доставка и оплата</h2>
          <p>Доставляем по всей России, стоимость — по тарифу транспортной компании. Работаем с юрлицами, ИП и физлицами, возможна поэтапная оплата и лизинг. <a class="link-u c-green" href="delivery.html">Подробнее о доставке и оплате</a></p>
        </div>
      </div>
      <div id="specs" class="ptabs__col">
        <h2 class="h3">Характеристики</h2>
        <table class="specs">%s</table>
      </div>
    </div>
  </div>
</section>

%s
<section class="popular section">
  <div class="container">
    <div class="section-head section-head--row">
      <h2 class="h2">Другое оборудование категории</h2>
      <a class="btn btn--grey btn--sm" href="category.html"><span>Вся категория</span>%s</a>
    </div>
    <ul class="products">
      %s
    </ul>
  </div>
</section>
''' % (crumbs([('catalog.html', 'Список оборудования'), ('category.html', 'Линии раскряжевки и распиловки бревен'), ('', '<span data-p="title">Линия для кряжевания леса SF 40</span>')]),
       img('sawline', p[1], False), thumbs, CAT_NAME[p[4]], p[1], price(p[2]), RIGHT, ic('heart'),
       ic('truck', 'ic--18'), ic('shield', 'ic--18'), ic('card', 'ic--18'), ic('whatsapp'), ic('telegram'), rows, ENG, ARROW,
       '\n      '.join(product_card(i) for i in others))
    page('product', 'Линия для кряжевания леса SF 40', 'Линия для кряжевания леса SF 40 — цена, характеристики, доставка по России. Поставка из Китая.', body)

def engineering():
    eng = ENG.replace('<h2 class="h2 c-white">Проектирование <br>и&nbsp;инжиниринг</h2>', '<h2 class="h2 c-white">Полный цикл <br>работ</h2>')
    steps = [('Аудит и техзадание', 'Изучаем сырьё, объёмы, площадку и бюджет. Фиксируем требования к продукции.'),
             ('Подбор поставщиков', 'Предлагаем варианты заводов и степень автоматизации под ваш бюджет.'),
             ('Проект и расстановка', 'Технологическая схема, планировка цеха, требования к фундаментам и энергетике.'),
             ('Инспекция в Китае', 'Проверяем оборудование на заводе до отгрузки: комплектация, пробный запуск.'),
             ('Доставка и таможня', 'Организуем логистику, растаможку и доставку до вашей площадки.'),
             ('Пусконаладка и обучение', 'Шеф-монтаж, запуск линии, обучение персонала и выход на мощность.')]
    cards = ''.join('<li class="pstep" data-spot><span class="grain" aria-hidden="true"></span><span class="num%s">%02d</span><h3>%s</h3><p>%s</p></li>' % (' num--green' if i == 5 else '', i + 1, t, d) for i, (t, d) in enumerate(steps))
    gets = ['Бизнес-план с расчётом окупаемости', 'Технологическую схему линии', 'Планировку цеха с расстановкой оборудования',
            'Спецификацию оборудования и коммерческое предложение', 'Требования к фундаментам, электрике и теплоносителю', 'График поставки, монтажа и запуска']
    body = phero('engineering', 'Проектирование <br>и инжиниринг', ['Под ключ', 'От бизнес-плана до запуска', 'Шеф-монтаж и обучение'], [('', 'Инжиниринг')]) + eng + '''
<section class="section">
  <div class="container">
    <div class="shead">
      <div><span class="eyebrow c-green">Этапы</span><h2 class="h2">Как проходит проект</h2></div>
      <p>Ведём проект от идеи производства до выхода линии на проектную мощность. На каждом этапе — один ответственный инженер.</p>
    </div>
    <ol class="psteps">%s</ol>
  </div>
</section>

<section class="section section--flush">
  <div class="container getwrap">
    <div class="gets">
      <span class="eyebrow c-green">Результат</span>
      <h2 class="h2">Что вы получаете</h2>
      <ul class="checks">%s</ul>
    </div>
    <div class="darkcard" data-spot>
      <span class="grain" aria-hidden="true"></span>
      <span class="eyebrow c-lime">Бесплатная консультация</span>
      <h2 class="h2 c-white">Обсудим ваш <br>будущий цех</h2>
      <p>Расскажите, что хотите производить и в каком объёме — инженер подготовит предварительную схему линии и бюджет.</p>
      <a class="darkcard__phone" href="tel:+78002500851">+7 800 250 08 51</a>
      <a class="btn btn--lime btn--sm" href="#lead"><span>Обсудить проект</span>%s</a>
    </div>
  </div>
</section>
''' % (cards, ''.join('<li>%s%s</li>' % (ic('check', 'ic--18'), g) for g in gets), ic('right'))
    page('engineering', 'Проектирование и инжиниринг', 'Проектирование деревообрабатывающих производств под ключ: бизнес-план, подбор оборудования, шеф-монтаж, пусконаладка.', body)

def delivery():
    route = [('Завод в Китае', 'Инспекция, упаковка и маркировка оборудования перед отгрузкой'),
             ('Таможня', 'Оформляем документы и растаможиваем груз — вы получаете товар с НДС'),
             ('Транспортная компания', 'Доставка в ваш регион. Стоимость — по тарифу ТК, рассчитаем заранее'),
             ('Ваша площадка', 'Разгрузка, шеф-монтаж и пусконаладка по согласованию')]
    rt = ''.join('<li class="route__item"><span class="num%s">%02d</span><h3>%s</h3><p>%s</p></li>' % (' num--green' if i == 3 else '', i + 1, t, d) for i, (t, d) in enumerate(route))
    legal = ['Безналичный расчёт по счёту с НДС', 'Поэтапная оплата по договору поставки', 'Закрывающие документы и счёт-фактура', 'Работа с лизинговыми компаниями']
    person = ['Оплата по счёту через банк', 'Поэтапная оплата по договору', 'Чек и полный пакет документов', 'Консультация по подбору без оплаты']
    warr = [('Гарантия завода', 'Гарантийные обязательства завода-изготовителя на станки и линии.'),
            ('Запчасти', 'К станкам и линиям прилагаются комплекты быстроизнашивающихся запчастей.'),
            ('Сервис', 'Удалённая поддержка инженеров и выезд специалистов при необходимости.')]
    faq = [('Сколько идёт доставка из Китая?', 'Срок зависит от готовности оборудования на заводе и маршрута. Точные сроки указываем в коммерческом предложении и фиксируем в договоре.'),
           ('Кто оплачивает доставку в мой регион?', 'Доставку из Китая до границы включаем в цену. Отправку в регион оплачивает покупатель по тарифу транспортной компании — рассчитаем стоимость заранее.'),
           ('Можно ли купить оборудование в лизинг?', 'Да, работаем с лизинговыми компаниями. Подготовим документы и спецификацию для одобрения.'),
           ('Как проходит инспекция оборудования?', 'Наш специалист проверяет комплектацию на заводе, проводит пробный запуск и присылает фото- и видеоотчёт до отгрузки.'),
           ('Что входит в гарантию?', 'Гарантия завода-изготовителя на станки и линии, комплект быстроизнашивающихся запчастей и удалённая поддержка инженеров.')]
    fq = ''.join('<div class="acc__item%s"><button class="acc__head" type="button" aria-expanded="%s">%s<i>%s%s</i></button><div class="acc__body"><p>%s</p></div></div>' % (
        ' is-open' if i == 0 else '', 'true' if i == 0 else 'false', q, ic('plus'), ic('minus'), a) for i, (q, a) in enumerate(faq))
    body = phero('delivery', 'Доставка <br>и оплата', ['По всей России', 'Юрлица, ИП и физлица', 'Гарантия завода'], [('', 'Доставка и оплата')]) + '''
<section class="section">
  <div class="container">
    <div class="shead">
      <div><span class="eyebrow c-green">Доставка</span><h2 class="h2">Из Китая до вашего цеха</h2></div>
      <p>Отправляем оборудование в любой регион России. Доставку в регионы оплачивает покупатель по тарифам транспортной компании.</p>
    </div>
    <ol class="route" data-route>%s</ol>
  </div>
</section>

<section class="section section--grey">
  <div class="container">
    <div class="shead">
      <div><span class="eyebrow c-green">Оплата</span><h2 class="h2">Удобные способы оплаты</h2></div>
      <p>Работаем по договору поставки. Цена фиксируется в коммерческом предложении — в рублях, с учётом доставки до границы.</p>
    </div>
    <div class="pays">
      <div class="pay pay--dark" data-spot><span class="grain" aria-hidden="true"></span><h3>Для юридических лиц и ИП</h3><ul class="checks checks--lime">%s</ul></div>
      <div class="pay" data-spot><span class="grain" aria-hidden="true"></span><h3>Для физических лиц</h3><ul class="checks">%s</ul></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="shead">
      <div><span class="eyebrow c-green">Гарантия</span><h2 class="h2">Гарантия и сервис</h2></div>
      <p>Предоставляем расширенную гарантию на всё поставляемое оборудование.</p>
    </div>
    <div class="wcards">%s</div>
    <div class="faq">
      <div><span class="eyebrow c-green">Вопросы</span><h2 class="h2">Частые <br>вопросы</h2></div>
      <div class="acc" data-acc>%s</div>
    </div>
  </div>
</section>
''' % (rt, ''.join('<li>%s%s</li>' % (ic('check', 'ic--18'), t) for t in legal), ''.join('<li>%s%s</li>' % (ic('check', 'ic--18'), t) for t in person),
       ''.join('<div class="wcard"><h3>%s</h3><p>%s</p></div>' % w for w in warr), fq)
    page('delivery', 'Доставка и оплата', 'Доставка оборудования из Китая по всей России, способы оплаты для юрлиц, ИП и физлиц, гарантия и сервис.', body)

def about():
    stats = [('18', 'категорий оборудования в каталоге', True), ('РФ + СНГ', 'география поставок', False),
             ('Под ключ', 'от проекта до запуска линии', False), ('Гарантия', 'завода-изготовителя на всё оборудование', False)]
    st = ''.join('<li class="stat%s">%s<span>%s</span></li>' % (' stat--green' if g else '', '<b data-count="18">18</b>' if v == '18' else '<b>%s</b>' % v, t) for v, t, g in stats)
    doing = [('Подберут варианты поставщиков', 'Сравним заводы по цене, срокам и качеству'),
             ('Определят степень автоматизации', 'Под ваш бюджет и требуемую производительность'),
             ('Подберут оборудование', 'Под сырьё, объёмы и площадь цеха'),
             ('Проведут инспекцию в Китае', 'Проверка комплектации и пробный запуск до отгрузки'),
             ('Организуют доставку', 'Логистика и таможня до вашей площадки'),
             ('Проведут пусконаладку и обучение', 'Шеф-монтаж, запуск и обучение персонала')]
    dg = ''.join('<li class="bcard" data-spot><span class="grain" aria-hidden="true"></span><span class="c-lime">%02d</span><h3>%s</h3><p>%s</p></li>' % (i + 1, t, d) for i, (t, d) in enumerate(doing))
    req = [('Полное наименование', 'ООО «ФАНПЛАЙН+»'), ('Юридический адрес', 'Республика Татарстан, Альметьевский р-н, г. Альметьевск, ул. Акзама Валиханова, д. 2'),
           ('ИНН', '1644110357'), ('КПП', '164401001'), ('ОГРН', '1251600031858')]
    rq = ''.join('<tr><th>%s</th><td>%s</td></tr>' % r for r in req)
    body = phero('about', 'О компании <br>Фанплайн', ['Поставка из Китая', 'Россия и СНГ', 'Гарантия завода'], [('', 'О компании')]) + '''
<section class="section">
  <div class="container">
    <div class="intro">
      <p class="intro__lead">Поставляем деревообрабатывающее оборудование из Китая для предприятий России и СНГ — от отдельных станков до линий полного цикла.</p>
      <div class="intro__text">
        <p>Работаем напрямую с заводами-изготовителями, поэтому на всё оборудование действует гарантия завода-поставщика, а запчасти и комплекты быстроизнашивающихся деталей поставляем вместе со станками.</p>
        <p>Инженеры компании подбирают оборудование под ваше сырьё и объёмы, проверяют его на заводе и сопровождают запуск.</p>
      </div>
    </div>
    <ul class="stats" data-stats>%s</ul>
    <div class="photos" data-spot>
      <span class="grain" aria-hidden="true"></span>
      <span class="photos__label">Здесь — реальное фото: склад, отгрузка или запуск линии у клиента</span>
      <div class="photos__row">%s%s%s</div>
    </div>
  </div>
</section>

<section class="section section--dark">
  <div class="container">
    <div class="shead shead--dark">
      <div><span class="eyebrow c-lime">Что мы делаем</span><h2 class="h2 c-white">Для вас специалисты <br>нашей компании</h2></div>
      <p>Берём на себя весь путь оборудования — от выбора завода до обучения ваших операторов.</p>
    </div>
    <ol class="bcards">%s</ol>
  </div>
</section>

%s
<section class="section section--flush">
  <div class="container">
    <div class="reqs">
      <div class="reqs__head">
        <span class="eyebrow c-green">Документы</span>
        <h2 class="h2">Реквизиты</h2>
        <a class="btn btn--outline btn--sm" href="#" download>%s<span>Скачать карточку компании (PDF)</span></a>
      </div>
      <table class="reqs__table">%s</table>
    </div>
  </div>
</section>
''' % (st, img('press', 'Горячий пресс для фанеры'), img('lathe', 'Станок для лущения шпона'), img('trimsaw', 'Форматно-обрезной станок'), dg, ADV, ic('doc'), rq)
    page('about', 'О компании', 'Фанплайн поставляет деревообрабатывающее оборудование из Китая для предприятий России и СНГ.', body)

def contacts():
    cards = [('phone', 'Телефон', '<a href="tel:+78002500851">+7 800 250 08 51</a>', 'Звонок по России бесплатный', True),
             ('mail', 'E-mail', '<a href="mailto:fanpline@gmail.com">fanpline@gmail.com</a>', 'Ответим в течение рабочего дня', False),
             ('pin', 'Адрес', 'г. Альметьевск', 'Республика Татарстан, ул. Акзама Валиханова, д. 2', False),
             ('clock', 'Часы работы', 'Пн–Пт 9:00–18:00', 'Сб 10:00–17:00, Вс — выходной', False)]
    cc = ''.join('<li class="ccontact" data-spot><span class="grain" aria-hidden="true"></span><span class="ccontact__ic%s">%s</span><small>%s</small><b>%s</b><p>%s</p></li>' % (
        ' is-green' if g else '', ic(i, 'ic--18'), t, v, d) for i, t, v, d, g in cards)
    body = phero('contacts', 'Контакты', ['Пн–Пт 9:00–18:00', 'Сб 10:00–17:00', 'Альметьевск, Татарстан'], [('', 'Контакты')], short=True) + '''
<section class="section">
  <div class="container contacts">
    <div class="contacts__left">
      <ul class="ccontacts">%s</ul>
      <div class="mbar">
        <b>Быстрее всего — в мессенджере</b>
        <div><a class="btn btn--lime btn--sm" href="https://wa.me/79842733818" target="_blank" rel="noopener"><span>WhatsApp</span></a><a class="btn btn--white btn--sm" href="https://t.me/DmitryiZA" target="_blank" rel="noopener"><span>Telegram</span></a></div>
      </div>
    </div>
    <a class="map" href="https://yandex.ru/maps/?text=%%D0%%90%%D0%%BB%%D1%%8C%%D0%%BC%%D0%%B5%%D1%%82%%D1%%8C%%D0%%B5%%D0%%B2%%D1%%81%%D0%%BA%%2C%%20%%D1%%83%%D0%%BB.%%20%%D0%%90%%D0%%BA%%D0%%B7%%D0%%B0%%D0%%BC%%D0%%B0%%20%%D0%%92%%D0%%B0%%D0%%BB%%D0%%B8%%D1%%85%%D0%%B0%%D0%%BD%%D0%%BE%%D0%%B2%%D0%%B0%%2C%%202" target="_blank" rel="noopener" aria-label="Открыть адрес на Яндекс Картах" data-map>
      <svg class="map__svg" viewBox="0 0 460 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <rect width="460" height="400" fill="#E6E8E1"/>
        <rect x="28" y="14" width="84" height="48" fill="#CFE5C4"/><rect x="352" y="292" width="70" height="78" fill="#CFE5C4"/>
        <rect x="200" y="120" width="56" height="44" fill="#D8DBD2"/><rect x="40" y="300" width="78" height="62" fill="#D8DBD2"/>
        <g class="map__roads" fill="none" stroke="#fff" stroke-linecap="round">
          <path d="M-10 92C120 84 300 96 470 110" stroke-width="10"/>
          <path d="M-10 196C150 184 300 200 470 190" stroke-width="7"/>
          <path d="M-10 290C120 286 340 300 470 280" stroke-width="7"/>
          <path d="M150 -10C146 120 160 260 150 410" stroke-width="10"/>
          <path d="M330 -10C334 140 318 280 330 410" stroke-width="7"/>
          <path d="M60 -10C80 140 40 300 70 410" stroke-width="4"/>
        </g>
      </svg>
      <span class="map__pin"><i></i><i></i>%s</span>
      <span class="map__card"><b>ООО «ФАНПЛАЙН+»</b><small>ул. Акзама Валиханова, д. 2</small></span>
      <span class="map__open">Открыть в Яндекс Картах %s</span>
    </a>
  </div>
</section>

<section class="section section--flush" id="feedback">
  <div class="container">
    <div class="fbox">
      <div class="fbox__text">
        <span class="eyebrow c-green">Обратная связь</span>
        <h2 class="h2">Оставьте нам <br>сообщение</h2>
        <p>Мы свяжемся с вами в течение одного рабочего дня. Если вопрос по конкретному станку — укажите его название или ссылку.</p>
      </div>
      <form class="bform" data-form novalidate>
        <label class="field field--box"><input type="text" name="name" placeholder=" " required><span>ФИО</span></label>
        <label class="field field--box"><input type="tel" name="phone" placeholder=" " inputmode="tel" autocomplete="tel" maxlength="18" required><span>Телефон</span></label>
        <label class="field field--box bform__wide"><input type="email" name="email" placeholder=" "><span>Электронный адрес</span></label>
        <label class="field field--box bform__wide"><textarea name="msg" placeholder=" " rows="4" required></textarea><span>Сообщение</span></label>
        <div class="bform__foot bform__wide">
          <label class="check check--dark"><input type="checkbox" name="agree" required><i></i>Согласен на обработку персональных данных</label>
          <button class="btn btn--green btn--sm" type="submit"><span>Отправить сообщение</span></button>
        </div>
        <div class="form__done" aria-live="polite"><b>Сообщение отправлено</b>Ответим в течение рабочего дня.</div>
      </form>
    </div>
  </div>
</section>
''' % (cc, ic('pin', 'ic--18'), ARROW)
    page('contacts', 'Контакты', 'Контакты Фанплайн: телефон, e-mail, адрес в Альметьевске, мессенджеры и форма обратной связи.', body, lead=False, header_lead='#feedback')

def cart():
    body = phero('cart', 'Товары <br>в корзине', ['<span data-cart-tag>3 позиции</span>', 'Цена фиксируется в КП'], [('', 'Корзина')]) + '''
<section class="section">
  <div class="container cart" data-cart>
    <div class="cart__main">
      <div class="cart__head"><span>Товар</span><span>Количество</span><span>Цена</span><span></span></div>
      <ul class="cart__list" data-cart-list></ul>
      <div class="cart__foot">
        <a class="link-arrow" href="catalog.html">%s Вернуться в каталог</a>
        <button class="link-u c-muted" type="button" data-cart-clear>Очистить корзину</button>
      </div>
    </div>
    <aside class="quote">
      <h2 class="h3">Запросить КП</h2>
      <p>Оформления оплаты на сайте нет: менеджер проверит наличие, сроки и доставку и пришлёт коммерческое предложение.</p>
      <dl class="quote__sum">
        <div><dt>Позиций</dt><dd data-cart-qty>0 шт.</dd></div>
        <div><dt>Доставка</dt><dd>рассчитаем по тарифу ТК</dd></div>
        <div class="quote__total"><dt>Ориентировочно</dt><dd data-cart-total>0 ₽</dd></div>
      </dl>
      <form class="qform" data-form data-cart-form novalidate>
        <label class="field field--box"><input type="text" name="name" placeholder=" " required><span>Имя</span></label>
        <label class="field field--box"><input type="tel" name="phone" placeholder=" " inputmode="tel" autocomplete="tel" maxlength="18" required><span>Телефон</span></label>
        <label class="field field--box"><input type="email" name="email" placeholder=" "><span>E-mail</span></label>
        <label class="field field--box"><input type="text" name="company" placeholder=" "><span>Компания / ИНН</span></label>
        <button class="btn-more qform__btn" type="submit"><span>Получить предложение</span>%s</button>
        <label class="check check--dark"><input type="checkbox" name="agree" required><i></i>Согласен на обработку персональных данных</label>
        <div class="form__done" aria-live="polite"><b>Запрос отправлен</b>Менеджер пришлёт КП в течение рабочего дня.</div>
      </form>
    </aside>
  </div>
  <div class="container">
    <div class="emptybox" data-cart-empty hidden>
      <span class="emptybox__ic">%s</span>
      <h2 class="h3">Ваша корзина пустая</h2>
      <p>Добавьте оборудование из каталога или отправьте заявку — подберём сами.</p>
      <div class="emptybox__btns">
        <a class="btn btn--green" href="catalog.html"><span>Перейти в каталог</span>%s</a>
        <a class="btn btn--outline" href="contacts.html#feedback"><span>Оставить заявку</span>%s</a>
      </div>
    </div>
  </div>
</section>
''' % (ic('left'), RIGHT, ic('cart', 'ic--18'), ic('right'), ic('right'))
    page('cart', 'Корзина — запрос КП', 'Корзина: соберите оборудование и запросите коммерческое предложение.', body, lead=False, header_lead='contacts.html#feedback')

def favorites():
    body = phero('favorites', 'Избранное', ['<span data-fav-tag>0 товаров</span>', 'Сохраняется в браузере'], [('', 'Избранное')], short=True) + '''
<section class="section">
  <div class="container" data-favs>
    <div class="shop__bar">
      <span class="c-muted" data-fav-saved>Сохранено 0 позиций</span>
      <div class="shop__btns">
        <button class="btn btn--outline btn--sm" type="button" data-fav-clear><span>Очистить список</span></button>
        <button class="btn btn--green btn--sm" type="button" data-fav-quote><span>Запросить КП на все</span>%s</button>
      </div>
    </div>
    <ul class="products" data-fav-grid></ul>
    <div class="emptybox" data-fav-empty hidden>
      <span class="emptybox__ic">%s</span>
      <h2 class="h3">В избранном пока пусто</h2>
      <p>Нажмите на сердечко на карточке станка — он появится здесь.</p>
      <div class="emptybox__btns"><a class="btn btn--green" href="catalog.html"><span>Перейти в каталог</span>%s</a></div>
    </div>
  </div>
</section>
''' % (ic('right'), ic('heart', 'ic--18'), ic('right'))
    page('favorites', 'Избранное', 'Избранное оборудование: сохранённые станки и линии.', body)

def search():
    body = phero('search', 'Результаты поиска', ['<span data-search-tag>Найдено 0 товаров</span>', '<span data-search-cats>0 категорий</span>'], [('', 'Поиск')], short=True,
                 extra='''<form class="bigsearch" action="search.html" method="get" role="search">%s<input type="search" name="s" placeholder="Название или модель" aria-label="Что ищем" data-search-input><button class="btn btn--green btn--sm" type="submit"><span>Найти</span></button></form>''' % ic('search', 'ic--18')) + '''
<section class="section">
  <div class="container" data-search>
    <div class="found" data-search-catwrap>
      <span class="eyebrow c-green">Найдено в категориях</span>
      <div class="found__cats" data-search-catlist></div>
    </div>
    <div class="shop__bar">
      <span class="eyebrow c-green">Товары</span>
      <label class="select"><select data-sort aria-label="Сортировка">
        <option value="">Исходная сортировка</option>
        <option value="price-asc">Сначала дешевле</option>
        <option value="price-desc">Сначала дороже</option>
        <option value="name">По названию</option>
      </select>%s</label>
    </div>
    <ul class="products" data-search-grid></ul>
    <div class="banner" data-spot>
      <span class="grain" aria-hidden="true"></span>
      <div><b>Не нашли нужную модель?</b><p>Напишите название или характеристики — подберём аналог у заводов-партнёров.</p></div>
      <a class="btn btn--lime btn--sm" href="contacts.html#feedback"><span>Подобрать оборудование</span></a>
    </div>
  </div>
</section>
''' % ic('down')
    page('search', 'Результаты поиска', 'Поиск по каталогу оборудования Фанплайн.', body, lead=False, header_lead='contacts.html#feedback')

def notfound():
    pop = [('Лущение шпона', 'category.html'), ('Прессование фанеры', 'category.html'), ('Линии ДСП', 'category.html'), ('Станки с ЧПУ', 'category.html')]
    body = '''<section class="nf" data-nf>
  <div class="container nf__inner">
    <div class="nf__text">
      <span class="eyebrow c-green">Ошибка 404</span>
      <h1 class="nf__title">Страница <br>не найдена</h1>
      <p>Возможно, товар сняли с продажи или ссылка устарела. Посмотрите каталог — там 18 категорий оборудования.</p>
      <div class="nf__btns">
        <a class="btn btn--green" href="catalog.html"><span>Перейти в каталог</span>%s</a>
        <a class="btn btn--grey" href="./"><span>На главную</span>%s</a>
      </div>
      <small>Популярные разделы:</small>
      <div class="nf__chips">%s</div>
    </div>
    <div class="nf__art" aria-hidden="true">
      <span class="nf__digits" data-nf-digits>404</span>
      <span class="nf__machine" data-nf-machine>%s</span>
    </div>
  </div>
</section>
''' % (ic('right'), ic('right'), ''.join('<a class="chip chip--grey" href="%s">%s</a>' % (h, t) for t, h in pop), img('patch', 'Станок для ремонта шпона', False))
    html_page = page('404', 'Страница не найдена', 'Страница не найдена.', body, lead=False, header_lead='contacts.html#feedback')
    # GitHub Pages отдаёт 404.html для любых несуществующих адресов, в т.ч. во вложенных папках —
    # поэтому пути к ресурсам делаем абсолютными от корня проекта
    s = read('404.html')
    s = s.replace('<head>\n', '<head>\n<base href="/fanpline/">\n', 1)
    write('404.html', s)
    return html_page

def privacy():
    secs = ['Общие положения', 'Какие данные мы собираем', 'Цели обработки', 'Передача третьим лицам', 'Хранение и защита', 'Права пользователя', 'Cookie', 'Контакты оператора']
    toc = ''.join('<li><a href="#s%d"%s><span>%02d</span>%s</a></li>' % (i + 1, ' class="is-on"' if i == 0 else '', i + 1, t) for i, t in enumerate(secs))
    txt = 'Здесь — текст раздела политики конфиденциальности. Переносится с текущей страницы /privacy-policy/ без изменений смысла: оператор персональных данных — ООО «ФАНПЛАЙН+», ИНН 1644110357.'
    arts = []
    for i, t in enumerate(secs):
        extra = ''
        if i == 1:
            extra = '<ul class="bullets"><li>Имя и фамилия</li><li>Номер телефона</li><li>Адрес электронной почты</li><li>Наименование компании и ИНН (при запросе КП)</li></ul>'
        if i == 7:
            extra = '<p>Вопросы по обработке данных: <a class="link-u c-green" href="mailto:fanpline@gmail.com">fanpline@gmail.com</a>, телефон <a class="link-u c-green" href="tel:+78002500851">+7 800 250 08 51</a>.</p>'
        arts.append('<section id="s%d" class="doc__sec"><h2>%d. %s</h2><p>%s</p>%s</section>' % (i + 1, i + 1, t, txt, extra))
    body = phero('privacy', 'Политика <br>конфиденциальности', ['Редакция от 01.12.2026'], [('', 'Политика конфиденциальности')]) + '''
<section class="section">
  <div class="container doc" data-doc>
    <aside class="doc__toc">
      <span class="eyebrow c-green">Содержание</span>
      <ol>%s</ol>
    </aside>
    <article class="doc__body">%s
      <p class="note-box note-box--grey">Вопросы по обработке данных: <a class="link-u" href="mailto:fanpline@gmail.com">fanpline@gmail.com</a></p>
    </article>
  </div>
</section>
''' % (toc, ''.join(arts))
    page('privacy', 'Политика конфиденциальности', 'Политика конфиденциальности ООО «ФАНПЛАЙН+».', body, lead=False, header_lead='contacts.html#feedback')

# ---------------------------------------------------------------- данные для JS и ссылки главной
def products_js():
    data = {
        'products': [{'id': p[0], 'title': p[1], 'price': p[2], 'img': p[3], 'w': IMG[p[3]][0], 'h': IMG[p[3]][1], 'cat': p[4], 'model': p[5]} for p in PRODUCTS],
        'cats': {c[0]: c[1] for c in CATS},
        'seedFav': ['angular', 'sf40', 'raskr-line', 'pila', 'kryazh', 'mjf142', 'mjf142g', 'mj141'],
        'seedCart': {'sf40': 1, 'by215': 1, 'lathe2600': 2},
    }
    write('assets/js/products.js', '/* Сгенерировано tools/build_pages.py — данные товаров для shop.js.\n   В WordPress заменяется на данные WooCommerce (REST API или wp_localize_script). */\nwindow.FP_DATA = '
          + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')

def relink_index():
    s = relink(INDEX)
    ids = {'Линия для&nbsp;изготовления шпона на&nbsp;2600 мм': 'shpon2600', 'Горячий пресс для&nbsp;фанеры BY215x5, 2440×1220': 'by215',
           'Двухсторонний шлифовальный станок MM5613': 'mm5613', 'Станок 5-осевой с&nbsp;ЧПУ ART 1515&nbsp;A-5': 'art1515'}
    for title, pid in ids.items():
        if 'data-id="%s"' % pid in s:
            continue
        s = s.replace('<a class="product__title" href="#">' + title, '<a class="product__title" href="product.html?id=%s">%s' % (pid, title))
        k = s.index('product.html?id=' + pid)
        j = s.index('<a class="btn-more" href="#">', k)
        s = s[:j] + '<a class="btn-more" href="product.html?id=%s">' % pid + s[j + len('<a class="btn-more" href="#">'):]
        li = s.rfind('<li class="product"', 0, k)
        s = s[:li] + '<li class="product" data-id="%s"' % pid + s[li + len('<li class="product"'):]
    if 'assets/js/shop.js' not in s:
        s = s.replace('<script src="assets/js/main.js" defer></script>',
                      '<script src="assets/js/main.js" defer></script>\n<script src="assets/js/products.js" defer></script>\n<script src="assets/js/shop.js" defer></script>')
    s = s.replace('href="https://fanpline.ru/shop/"', 'href="catalog.html"')
    write('index.html', s)

if __name__ == '__main__':
    print('Сборка страниц:')
    for f in (catalog, category, product, engineering, delivery, about, contacts, cart, favorites, search, notfound, privacy):
        f()
    products_js()
    relink_index()
    print('Готово')
