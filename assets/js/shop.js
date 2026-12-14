/* =========================================================
   Фанплайн — магазинная логика статической вёрстки:
   избранное и корзина (localStorage), карточки товаров,
   фильтры каталога и категории, поиск, страница товара,
   аккордеон, оглавление, анимации шапок страниц.
   В WordPress заменяется на WooCommerce (+ YITH Wishlist / свой
   AJAX-обработчик «Запросить КП»); разметка карточек та же.
   ========================================================= */
(function () {
  'use strict';

  var D = window.FP_DATA || { products: [], cats: {}, seedFav: [], seedCart: {} };
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var byId = {};
  D.products.forEach(function (p) { byId[p.id] = p; });

  function money(v) { return String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' ₽'; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function plural(n, a, b, c) { var m = n % 10, h = n % 100; return n + ' ' + (m === 1 && h !== 11 ? a : m >= 2 && m <= 4 && (h < 12 || h > 14) ? b : c); }
  function nb(s) { return esc(s).replace(/(^|\s)(в|и|с|к|о|у|а|на|по|для|от|до|из|за|не|под|без)\s/gi, '$1$2 '); }
  function refreshST() { if (window.ScrollTrigger) window.ScrollTrigger.refresh(); }

  /* ---------------- хранилище ---------------- */
  var store = {
    get: function (k, def) {
      try { var v = localStorage.getItem('fp-' + k); return v === null ? def : JSON.parse(v); } catch (e) { return def; }
    },
    set: function (k, v) {
      try { localStorage.setItem('fp-' + k, JSON.stringify(v)); } catch (e) { /* приватный режим */ }
      document.dispatchEvent(new CustomEvent('fp:' + k));
    },
    raw: function (k) { try { return localStorage.getItem('fp-' + k); } catch (e) { return '[]'; } }
  };
  var page = (document.body.className.match(/page--([\w-]+)/) || [])[1] || 'home';

  /* демо-наполнение: на страницах «Избранное» и «Корзина» при первом визите */
  if (page === 'favorites' && store.raw('fav') === null) store.set('fav', D.seedFav.slice());
  if (page === 'cart' && store.raw('cart') === null) store.set('cart', JSON.parse(JSON.stringify(D.seedCart)));

  function favs() { return store.get('fav', []).filter(function (id) { return byId[id]; }); }
  function cart() { var c = store.get('cart', {}), o = {}; Object.keys(c).forEach(function (id) { if (byId[id] && c[id] > 0) o[id] = c[id]; }); return o; }

  /* ---------------- избранное ---------------- */
  function syncFavCount(bump) {
    var n = favs().length;
    $$('[data-fav-count]').forEach(function (el) {
      el.textContent = n;
      var btn = el.closest('.fav-btn');
      if (bump && btn) { btn.classList.remove('is-bump'); void btn.offsetWidth; btn.classList.add('is-bump'); }
    });
  }
  function syncFavButtons(root) {
    var f = favs();
    $$('[data-fav]', root).forEach(function (b) {
      var id = favId(b), on = f.indexOf(id) > -1;
      b.classList.toggle('is-on', on);
      b.setAttribute('aria-pressed', on);
      b.setAttribute('aria-label', on ? 'Убрать из избранного' : 'В избранное');
      var t = $('span', b);
      if (t) t.textContent = on ? 'В избранном' : 'В избранное';
    });
  }
  function favId(b) {
    var host = b.closest('[data-id]') || b.closest('[data-product]');
    return host ? host.getAttribute('data-id') || host.getAttribute('data-product') : null;
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-fav]');
    if (!b) return;
    e.preventDefault();
    var id = favId(b); if (!id) return;
    var f = favs(), i = f.indexOf(id), on = i < 0;
    if (on) f.push(id); else f.splice(i, 1);
    store.set('fav', f);
    b.classList.remove('is-pop'); void b.offsetWidth; b.classList.add('is-pop');
    syncFavButtons(); syncFavCount(on);
    if (page === 'favorites' && !on) {
      var card = b.closest('.product');
      if (card) { card.style.transition = 'opacity .4s, transform .5s'; card.style.opacity = '0'; card.style.transform = 'scale(.96)'; setTimeout(renderFavs, 400); }
    }
  });

  /* ---------------- карточка товара (как в разметке) ---------------- */
  function cardHTML(p) {
    return '<li class="product" data-id="' + p.id + '" data-price="' + p.price + '" data-title="' + esc(p.title) + '">' +
      '<div class="product__image"><span class="grain" aria-hidden="true"></span>' +
      '<img src="assets/img/' + p.img + '.webp" width="' + p.w + '" height="' + p.h + '" alt="' + esc(p.title) + '" loading="lazy">' +
      '<button class="product__fav" type="button" aria-label="В избранное" data-fav><svg class="ic ic--16"><use href="#i-heart"/></svg></button></div>' +
      '<div class="product__body"><span class="product__cat">' + nb(D.cats[p.cat] || '') + '</span>' +
      '<a class="product__title" href="product.html?id=' + p.id + '">' + nb(p.title) + '</a>' +
      '<span class="product__price">' + money(p.price) + '</span>' +
      '<a class="btn-more" href="product.html?id=' + p.id + '"><span>Подробнее</span><i><svg class="ic ic--18"><use href="#i-right"/></svg></i></a></div></li>';
  }
  function fill(list, items) {
    list.innerHTML = items.map(cardHTML).join('');
    syncFavButtons(list);
    if (window.FP) window.FP.bindCards(list);
    refreshST();
  }

  /* сортировка карточек в списке (промо-карточка остаётся последней) */
  function sortList(list, mode) {
    var cards = $$('.product', list);
    if (!cards.length) return;
    if (!list.__order) list.__order = cards.slice();
    var arr = mode ? cards.slice().sort(function (a, b) {
      if (mode === 'name') return a.dataset.title.localeCompare(b.dataset.title, 'ru');
      var d = +a.dataset.price - +b.dataset.price;
      return mode === 'price-asc' ? d : -d;
    }) : list.__order.filter(function (c) { return c.parentNode === list; });
    var promo = $('.promo', list);
    arr.forEach(function (c) { list.insertBefore(c, promo); });
  }

  /* ---------------- каталог: группы + поиск ---------------- */
  var catalog = $('[data-catalog]');
  if (catalog) {
    var group = 'all', q = '';
    var cInput = $('[data-cat-search]', catalog);
    var cApply = function () {
      var shown = 0;
      $$('.ccard', catalog).forEach(function (c) {
        var ok = (group === 'all' || c.dataset.group === group) && (!q || c.dataset.name.indexOf(q) > -1);
        c.hidden = !ok; if (ok) shown++;
      });
      var promo = $('.promo', catalog); if (promo) promo.hidden = !!q && !shown;
      $('[data-cat-empty]', catalog).hidden = shown > 0;
      animateIn($$('.ccard:not([hidden])', catalog));
      refreshST();
    };
    $$('[data-filter]', catalog).forEach(function (b) {
      b.addEventListener('click', function () {
        $$('[data-filter]', catalog).forEach(function (x) { x.classList.toggle('is-on', x === b); x.setAttribute('aria-selected', x === b); });
        group = b.dataset.filter; cApply();
      });
    });
    cInput.addEventListener('input', function () { q = cInput.value.trim().toLowerCase(); cApply(); });
  }
  /* мягкое появление отфильтрованных карточек (без «выезда» блоков при скролле) */
  function animateIn(els) {
    if (reduce) return;
    els.forEach(function (el, i) {
      el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 380, delay: Math.min(i, 8) * 35, easing: 'ease-out', fill: 'backwards' });
    });
  }

  /* ---------------- категория: цена, поиск, сортировка ---------------- */
  var shop = $('[data-shop]');
  if (shop) {
    var grid = $('[data-shop-grid]', shop);
    var MIN = +shop.dataset.min, MAX = +shop.dataset.max;
    var lo = $('[data-range-lo]', shop), hi = $('[data-range-hi]', shop);
    var from = $('[data-range-from]', shop), to = $('[data-range-to]', shop);
    var rfill = $('[data-range-fill]', shop);
    var sInput = $('[data-shop-search]', shop);
    var range = [MIN, MAX];
    var num = function (s) { return +String(s).replace(/[^\d]/g, '') || 0; };
    var fmt = function (v) { return String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); };
    var drawRange = function () {
      var a = +lo.value, b = +hi.value;
      rfill.parentNode.style.setProperty('--a', ((a - MIN) / (MAX - MIN) * 100) + '%');
      rfill.parentNode.style.setProperty('--b', (100 - (b - MIN) / (MAX - MIN) * 100) + '%');
    };
    var fromSliders = function (e) {
      if (+lo.value > +hi.value) { if (e && e.target === lo) lo.value = hi.value; else hi.value = lo.value; }
      from.value = fmt(lo.value); to.value = fmt(hi.value); drawRange();
    };
    var fromInputs = function () {
      var a = Math.max(MIN, Math.min(MAX, num(from.value))), b = Math.max(MIN, Math.min(MAX, num(to.value) || MAX));
      if (a > b) { var t = a; a = b; b = t; }
      lo.value = a; hi.value = b; from.value = fmt(a); to.value = fmt(b); drawRange();
    };
    var apply = function () {
      var q = sInput.value.trim().toLowerCase(), shown = 0, cards = $$('.product', grid);
      cards.forEach(function (c) {
        var p = +c.dataset.price;
        var ok = p >= range[0] && p <= range[1] && (!q || c.dataset.title.toLowerCase().indexOf(q) > -1);
        c.hidden = !ok; if (ok) shown++;
      });
      $('[data-shop-count]', shop).textContent = shown === cards.length ? 'Показаны все (' + shown + ')' : 'Показано ' + shown + ' из ' + cards.length;
      $('[data-shop-empty]', shop).hidden = shown > 0;
      animateIn($$('.product:not([hidden])', grid));
      refreshST();
    };
    lo.addEventListener('input', fromSliders); hi.addEventListener('input', fromSliders);
    from.addEventListener('change', fromInputs); to.addEventListener('change', fromInputs);
    [from, to].forEach(function (inp) {
      inp.addEventListener('input', function () { var c = inp.selectionStart, l = inp.value.length; inp.value = fmt(num(inp.value) || ''); try { inp.setSelectionRange(c + inp.value.length - l, c + inp.value.length - l); } catch (e) {} });
      inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { fromInputs(); range = [+lo.value, +hi.value]; apply(); } });
    });
    $('[data-range-apply]', shop).addEventListener('click', function () { fromInputs(); range = [+lo.value, +hi.value]; apply(); });
    $$('[data-range-reset]', shop).forEach(function (b) {
      b.addEventListener('click', function () { lo.value = MIN; hi.value = MAX; sInput.value = ''; fromSliders(); range = [MIN, MAX]; apply(); });
    });
    sInput.addEventListener('input', apply);
    drawRange();
    var toggle = $('[data-side-toggle]', shop);
    toggle.addEventListener('click', function () {
      var side = toggle.closest('.side'), open = !side.classList.contains('is-open');
      side.classList.toggle('is-open', open); toggle.setAttribute('aria-expanded', open);
      setTimeout(refreshST, 550);
    });
  }
  $$('[data-sort]').forEach(function (sel) {
    sel.addEventListener('change', function () {
      var list = $('[data-shop-grid], [data-search-grid], [data-fav-grid]');
      if (list) { sortList(list, sel.value); animateIn($$('.product:not([hidden])', list)); }
    });
  });

  /* ---------------- страница товара ---------------- */
  var pcard = $('[data-product]');
  if (pcard) {
    var pid = new URLSearchParams(location.search).get('id');
    var p = byId[pid] || byId[pcard.dataset.product];
    pcard.dataset.product = p.id;
    $$('[data-p="title"]').forEach(function (el) { el.textContent = p.title; });
    $$('[data-p="price"]').forEach(function (el) { el.textContent = money(p.price); });
    $$('[data-p="cat"]').forEach(function (el) { el.textContent = D.cats[p.cat]; });
    $$('.pbar .crumbs a[href="category.html"]').forEach(function (el) { el.textContent = D.cats[p.cat]; });
    $$('[data-p="model"]').forEach(function (el) { el.textContent = p.model; });
    document.title = p.title + ' — Фанплайн';
    $$('.gallery img').forEach(function (img) { img.src = 'assets/img/' + p.img + '.webp'; img.width = p.w; img.height = p.h; img.alt = p.title; });
    var frame = $('[data-gallery-main]');
    var mainImg = $('img', frame);
    $$('[data-thumb]').forEach(function (t) {
      t.addEventListener('click', function () {
        if (t.classList.contains('is-on')) return;
        $$('[data-thumb]').forEach(function (x) { x.classList.toggle('is-on', x === t); });
        frame.classList.add('is-swap');
        setTimeout(function () { mainImg.className = 'v' + t.dataset.thumb; frame.classList.remove('is-swap'); }, 260);
      });
    });
    $('[data-to-cart]').addEventListener('click', function () {
      var c = cart(); c[p.id] = (c[p.id] || 0) + 1; store.set('cart', c);
      location.href = 'cart.html';
    });
    /* другое оборудование: та же категория, затем остальные */
    var other = $('.popular .products');
    if (other) {
      var same = D.products.filter(function (x) { return x.id !== p.id && x.cat === p.cat; });
      var rest = D.products.filter(function (x) { return x.id !== p.id && x.cat !== p.cat; });
      fill(other, same.concat(rest).slice(0, 4));
    }
    /* вкладки: подсветка активной и бегунок */
    var tabs = $$('.tabs__link'), bar = $('[data-tabs-bar]');
    var moveBar = function (a) {
      tabs.forEach(function (t) { t.classList.toggle('is-on', t === a); });
      bar.style.width = a.offsetWidth + 'px'; bar.style.transform = 'translateX(' + a.offsetLeft + 'px)';
    };
    tabs.forEach(function (t) { t.addEventListener('click', function () { moveBar(t); }); });
    window.addEventListener('load', function () { moveBar($('.tabs__link.is-on')); });
    window.addEventListener('resize', function () { moveBar($('.tabs__link.is-on')); });
    moveBar(tabs[0]);
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (en) {
        en.forEach(function (x) { if (x.isIntersecting) { var a = $('.tabs__link[href="#' + x.target.id + '"]'); if (a) moveBar(a); } });
      }, { rootMargin: '-40% 0px -55% 0px' });
      ['desc', 'specs', 'pay'].forEach(function (id) { var el = document.getElementById(id); if (el) io.observe(el); });
    }
  }

  /* ---------------- избранное ---------------- */
  var favWrap = $('[data-favs]');
  function renderFavs() {
    if (!favWrap) return;
    var f = favs(), list = $('[data-fav-grid]', favWrap);
    fill(list, f.map(function (id) { return byId[id]; }));
    var word = plural(f.length, 'товар', 'товара', 'товаров');
    $$('[data-fav-tag]').forEach(function (el) { el.textContent = word; });
    $('[data-fav-saved]', favWrap).textContent = 'Сохранено ' + plural(f.length, 'позиция', 'позиции', 'позиций');
    $('[data-fav-empty]', favWrap).hidden = f.length > 0;
    list.hidden = !f.length;
    $('.shop__bar', favWrap).hidden = !f.length;
    var sel = $('[data-sort]'); if (sel && sel.value) sortList(list, sel.value);
  }
  if (favWrap) {
    renderFavs();
    $('[data-fav-clear]', favWrap).addEventListener('click', function () { store.set('fav', []); renderFavs(); syncFavCount(); });
    $('[data-fav-quote]', favWrap).addEventListener('click', function () {
      var c = cart(); favs().forEach(function (id) { c[id] = c[id] || 1; }); store.set('cart', c); location.href = 'cart.html';
    });
  }

  /* ---------------- корзина ---------------- */
  var cartEl = $('[data-cart]');
  function renderCart() {
    var c = cart(), ids = Object.keys(c), list = $('[data-cart-list]', cartEl);
    list.innerHTML = ids.map(function (id) {
      var p = byId[id];
      return '<li class="citem" data-id="' + id + '">' +
        '<div class="citem__prod"><a class="citem__img" href="product.html?id=' + id + '"><img src="assets/img/' + p.img + '.webp" width="' + p.w + '" height="' + p.h + '" alt=""></a>' +
        '<div class="citem__info"><small>' + nb(D.cats[p.cat]) + '</small><a href="product.html?id=' + id + '">' + nb(p.title) + '</a><span>Доступно для предзаказа</span></div></div>' +
        '<div class="qty"><button type="button" data-qty="-1" aria-label="Меньше"><svg class="ic"><use href="#i-minus"/></svg></button><output>' + c[id] + '</output><button type="button" data-qty="1" aria-label="Больше"><svg class="ic"><use href="#i-plus"/></svg></button></div>' +
        '<b class="citem__price">' + money(p.price * c[id]) + '</b>' +
        '<button class="citem__del" type="button" data-del aria-label="Удалить"><svg class="ic"><use href="#i-close"/></svg></button></li>';
    }).join('');
    cartTotals();
  }
  function cartTotals() {
    var c = cart(), ids = Object.keys(c), n = 0, sum = 0;
    ids.forEach(function (id) { n += c[id]; sum += byId[id].price * c[id]; });
    $('[data-cart-qty]').textContent = n + ' шт.';
    $('[data-cart-total]').textContent = money(sum);
    $$('[data-cart-tag]').forEach(function (el) { el.textContent = plural(ids.length, 'позиция', 'позиции', 'позиций'); });
    cartEl.hidden = !ids.length;
    $('[data-cart-empty]').hidden = !!ids.length;
    refreshST();
  }
  if (cartEl) {
    renderCart();
    cartEl.addEventListener('click', function (e) {
      var row = e.target.closest('.citem'); if (!row) return;
      var id = row.dataset.id, c = cart();
      var q = e.target.closest('[data-qty]');
      if (q) {
        c[id] = Math.max(1, Math.min(99, c[id] + +q.dataset.qty)); store.set('cart', c);
        $('output', row).textContent = c[id];
        var pr = $('.citem__price', row); pr.textContent = money(byId[id].price * c[id]);
        if (!reduce) pr.animate([{ color: 'var(--green)' }, { color: 'inherit' }], { duration: 700 });
        cartTotals();
      }
      if (e.target.closest('[data-del]')) {
        delete c[id]; store.set('cart', c);
        row.classList.add('is-out');
        setTimeout(function () { row.remove(); cartTotals(); }, reduce ? 0 : 420);
      }
    });
    $('[data-cart-clear]').addEventListener('click', function () { store.set('cart', {}); renderCart(); });
    $('[data-cart-form]').addEventListener('fp:sent', function () { store.set('cart', {}); setTimeout(function () { $('[data-cart-list]').innerHTML = ''; }, 3000); });
  }

  /* ---------------- поиск ---------------- */
  var search = $('[data-search]');
  if (search) {
    var sq = (new URLSearchParams(location.search).get('s') || '').trim();
    $$('input[name="s"]').forEach(function (i) { i.value = sq; });
    var STOP = ['для', 'и', 'на', 'в', 'с', 'по', 'из', 'от', 'до', 'под', 'мм'];
    var stem = function (w) { return w.length > 6 ? w.slice(0, w.length - 2) : w.length > 4 ? w.slice(0, w.length - 1) : w; };
    var tokens = sq.toLowerCase().replace(/ё/g, 'е').split(/[^a-zа-я0-9]+/).filter(function (w) { return w && STOP.indexOf(w) < 0; }).map(stem);
    var hay = function (p) { return (p.title + ' ' + p.model + ' ' + D.cats[p.cat]).toLowerCase().replace(/ё/g, 'е'); };
    var found = D.products.map(function (p) {
      var h = hay(p), s = 0;
      tokens.forEach(function (t) { if (h.indexOf(t) > -1) s += t.length > 3 ? 2 : 1; });
      return { p: p, s: tokens.length ? s : 1 };
    }).filter(function (x) { return x.s > 0; }).sort(function (a, b) { return b.s - a.s; });
    /* лучшие совпадения + товары тех же категорий, где совпало хотя бы одно слово */
    var best = found.length ? found[0].s : 0, topCats = {};
    found.forEach(function (x) { if (x.s === best) topCats[x.p.cat] = 1; });
    found = found.filter(function (x) { return x.s === best || topCats[x.p.cat]; }).map(function (x) { return x.p; });
    var sgrid = $('[data-search-grid]', search);
    fill(sgrid, found);
    var cats = {};
    found.forEach(function (p) { cats[p.cat] = (cats[p.cat] || 0) + 1; });
    var ck = Object.keys(cats);
    $('[data-search-catlist]', search).innerHTML = ck.map(function (k) { return '<a class="chip" href="category.html">' + nb(D.cats[k]) + ' <b>' + cats[k] + '</b></a>'; }).join('');
    $('[data-search-catwrap]', search).hidden = !ck.length;
    $$('[data-search-tag]').forEach(function (el) { el.textContent = (found.length ? 'Найдено ' : 'Ничего не найдено') + (found.length ? plural(found.length, 'товар', 'товара', 'товаров') : ''); });
    $$('[data-search-cats]').forEach(function (el) { el.textContent = plural(ck.length, 'категория', 'категории', 'категорий'); });
    if (sq) document.title = '«' + sq + '» — поиск — Фанплайн';
    if (!found.length) sgrid.insertAdjacentHTML('afterend', '<p class="empty-note">По запросу «' + esc(sq) + '» ничего нет. Проверьте написание или <a class="link-u c-green" href="catalog.html">откройте каталог</a>.</p>');
    /* подсветка совпадений в названиях */
    if (tokens.length) $$('.product__title', sgrid).forEach(function (a) {
      var re = new RegExp('((?:' + tokens.map(function (t) { return t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|') + ')[а-яёa-z0-9]*)', 'gi');
      a.innerHTML = a.innerHTML.replace(re, '<mark class="mark">$1</mark>');
    });
  }

  /* ---------------- аккордеон ---------------- */
  $$('[data-acc] .acc__head').forEach(function (h) {
    h.addEventListener('click', function () {
      var item = h.parentNode, open = !item.classList.contains('is-open');
      item.classList.toggle('is-open', open); h.setAttribute('aria-expanded', open);
      setTimeout(refreshST, 550);
    });
  });

  /* ---------------- оглавление политики ---------------- */
  var doc = $('[data-doc]');
  if (doc) {
    var links = $$('.doc__toc a', doc), secs = $$('.doc__sec', doc), cur = -1;
    var spy = function () {
      var line = innerHeight * 0.35, k = 0;
      secs.forEach(function (s, i) { if (s.getBoundingClientRect().top < line) k = i; });
      if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) k = secs.length - 1;
      if (k !== cur) { cur = k; links.forEach(function (a, i) { a.classList.toggle('is-on', i === k); }); }
    };
    addEventListener('scroll', spy, { passive: true }); spy();
  }

  /* ---------------- когда блок в зоне видимости ---------------- */
  function onView(el, fn, margin) {
    if (!el) return;
    if (!('IntersectionObserver' in window)) return fn();
    var o = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { o.disconnect(); fn(); } }, { rootMargin: margin || '0px 0px -15% 0px' });
    o.observe(el);
  }
  /* маршрут доставки: линия прорисовывается слева направо */
  var route = $('[data-route]');
  onView(route, function () { route.style.setProperty('--route', 1); });
  /* счётчик в «О компании» */
  $$('[data-count]').forEach(function (el) {
    var end = +el.dataset.count;
    if (reduce) return;
    el.textContent = '0';
    onView(el, function () {
      var t0 = performance.now();
      (function tick(t) {
        var k = Math.min(1, (t - t0) / 1400), e = 1 - Math.pow(1 - k, 3);
        el.textContent = Math.round(end * e);
        if (k < 1) requestAnimationFrame(tick);
      })(t0);
    });
  });

  /* ---------------- шапки страниц: параллакс иллюстрации ---------------- */
  /* прорисовка линий — CSS-анимация (pages.css, задержки проставлены при сборке) */
  var hero = $('[data-phero]');
  if (hero && finePointer && !reduce) {
    var ill = $('.phero__ill', hero), tx = 0, ty = 0, cx = 0, cy = 0, raf = 0;
    var loop = function () {
      cx += (tx - cx) * 0.08; cy += (ty - cy) * 0.08;
      ill.style.transform = 'translate(' + cx.toFixed(2) + 'px,' + cy.toFixed(2) + 'px)';
      raf = Math.abs(tx - cx) + Math.abs(ty - cy) > 0.05 ? requestAnimationFrame(loop) : 0;
    };
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      tx = ((e.clientX - r.left) / r.width - 0.5) * -22; ty = ((e.clientY - r.top) / r.height - 0.5) * -14;
      if (!raf) raf = requestAnimationFrame(loop);
    });
    hero.addEventListener('pointerleave', function () { tx = 0; ty = 0; if (!raf) raf = requestAnimationFrame(loop); });
  }

  /* ---------------- 404: цифры и станок следуют за курсором ---------------- */
  var nf = $('[data-nf]');
  if (nf && finePointer && !reduce) {
    var dg = $('[data-nf-digits]', nf), mc = $('[data-nf-machine]', nf);
    nf.addEventListener('pointermove', function (e) {
      var x = e.clientX / innerWidth - 0.5, y = e.clientY / innerHeight - 0.5;
      dg.style.setProperty('--dx', (x * 30) + 'px'); dg.style.setProperty('--dy', (y * 20) + 'px');
      mc.style.setProperty('--mx', (x * -40) + 'px'); mc.style.setProperty('--my', (y * -26) + 'px'); mc.style.setProperty('--mr', (-4 + x * 6) + 'deg');
    });
  }

  /* ---------------- общая синхронизация ---------------- */
  syncFavButtons(); syncFavCount();
  window.addEventListener('storage', function (e) {
    if (e.key === 'fp-fav') { syncFavButtons(); syncFavCount(); if (favWrap) renderFavs(); }
    if (e.key === 'fp-cart' && cartEl) renderCart();
  });
})();
