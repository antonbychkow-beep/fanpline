#!/usr/bin/env python3
"""Импорт товаров с действующего fanpline.ru (WooCommerce Store API) в tools/products.json.

    python3 tools/import_products.py

Забирает название, цену, категорию, описание и характеристики. Фото кладутся
отдельно в assets/img/p/<id>_<n>.webp (белый фон, обрезка, ≤1000px); размеры
читаются из готовых файлов. Дальше tools/build_pages.py строит из products.json
страницы категорий и карточки товаров.
"""
import html, json, os, re, urllib.request
from bs4 import BeautifulSoup
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT_SLUG = {
    'Линии раскряжевки и распиловки бревен': 'linii-raspilovki', 'Окорочные станки': 'okorka',
    'Стопоукладчики': 'stopoukladchik', 'Сушилки шпона': 'sushilki', 'Шлифование': 'shlifovanie',
    'Лущение шпона': 'luchenie', 'Латофлекс': 'latofleks', 'Прессование фанеры': 'pressovanie-faneri',
    'Гнутоклееные пресса': 'gnutokleenie-pressa', 'Ремонт шпона': 'remont-shpona',
    'Дробление отходов': 'drobilki', 'Клеенанесение': 'kleenanesenie', 'Форматно обрезные станки': 'obrezka-faneri',
    'Линии ДСП': 'linii-dsp', 'Ламинирование плит': 'laminirovanie', 'Станки с ЧПУ': 'stanki-s-chpu',
    'Станки "шип-паз"': 'stanki-ship-paz', 'Гидравлические подъемники': 'gidro-podemniki',
}
# id, который уже использован на главной и в макете
ALIAS = {1966: 'angular', 1946: 'sf40', 1953: 'raskr-line', 1949: 'pila', 1948: 'kryazh', 1964: 'mjf142',
         1965: 'mjf142g', 1962: 'mj141', 240342: 'shpon2600', 240402: 'by215', 240411: 'mm5613', 240489: 'art1515'}
SHORT = r'(?:в|и|с|к|о|у|а|я|на|по|для|об|от|до|из|за|не|но|при|под|без|над|или|со|во|ко)'

def nb(t):
    t = re.sub(r'(?<![\w-])(' + SHORT + r') (?=\S)', r'\1 ', t, flags=re.I)
    t = t.replace(' — ', ' — ').replace(' – ', ' – ')
    return re.sub(r'(\d) (₽|шт|мм|м|%)', r'\1 \2', t)

def clean_html(src):
    soup = BeautifulSoup(src or '', 'html.parser')
    for t in soup.find_all(True):
        if t.name not in ('p', 'ul', 'ol', 'li', 'strong', 'b', 'em', 'i', 'br', 'sup', 'sub', 'h2', 'h3', 'h4', 'a', 'span', 'div'):
            t.unwrap(); continue
        t.attrs = {k: v for k, v in t.attrs.items() if t.name == 'a' and k == 'href'}
    for t in soup.find_all(['span', 'div']):
        t.unwrap()
    for t in soup.find_all(['h2', 'h3', 'h4']):
        t.name = 'h3'
    for t in soup.find_all('a'):
        t.unwrap()
    for t in soup.find_all(['p', 'li']):
        if not t.get_text(strip=True):
            t.decompose()
    for s in soup.find_all(string=True):
        s.replace_with(nb(str(s)))
    out = str(soup).replace('\xa0', '&nbsp;').replace(' ', '&nbsp;')
    return re.sub(r'\s*\n\s*', ' ', out).strip()

def parse_specs(short):
    soup = BeautifulSoup(short or '', 'html.parser')
    specs, notes = [], []
    for p in soup.select('.js-store-prod-charcs'):
        for line in p.get_text('\n').split('\n'):
            line = html.unescape(line).strip()
            if not line:
                continue
            if ':' in line:
                k, v = line.split(':', 1)
                specs.append([nb(k.strip()), nb(v.strip())])
            else:
                notes.append(nb(line))
    return specs, notes

def main():
    data, page = [], 1
    while True:
        u = 'https://fanpline.ru/wp-json/wc/store/v1/products?per_page=100&page=%d' % page
        d = json.load(urllib.request.urlopen(u, timeout=40))
        data += d
        if len(d) < 100:
            break
        page += 1
    out = []
    for p in data:
        pid = p['id']
        cats = [c['name'] for c in p['categories']]
        cat = CAT_SLUG.get(cats[0]) if cats else 'gidro-podemniki'  # «Кантователь», «Подъёмные столы» — без категории на сайте
        imgs = []
        for n in range(len(p['images'][:6])):
            name = 'p/%d_%d' % (pid, n)
            f = os.path.join(ROOT, 'assets/img', name + '.webp')
            if os.path.exists(f):
                w, h = Image.open(f).size
                imgs.append([name, w, h])
        specs, notes = parse_specs(p['short_description'])
        title = html.unescape(p['name']).replace('крыжевания', 'кряжевания')
        out.append({
            'id': ALIAS.get(pid, 'p%d' % pid), 'site_id': pid, 'title': nb(title).replace(' ', ' '),
            'price': int(p['prices']['price']) // 100, 'cat': cat, 'imgs': imgs,
            'desc': clean_html(p['description']), 'specs': specs, 'notes': notes,
        })
    json.dump(out, open(os.path.join(ROOT, 'tools/products.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(out), 'товаров')

if __name__ == '__main__':
    main()
