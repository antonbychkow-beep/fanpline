/* Фанплайн — общий скрипт всех страниц: анимации и интерактив.
   Зависимости (локально): GSAP 3 + ScrollTrigger, Lenis.
   В WordPress: wp_enqueue_script('fanpline-main', ..., ['gsap','scrolltrigger','lenis'], null, true) */
(function () {
  'use strict';

  var doc = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var hasGsap = typeof window.gsap !== 'undefined';
  if (hasGsap && !reduce) doc.classList.add('js');

  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };

  /* ---------- Разбивка слов на буквы ---------- */
  $$('[data-split-chars]').forEach(function (el) {
    var t = el.textContent;
    el.textContent = '';
    t.split('').forEach(function (ch) {
      var s = document.createElement('span');
      s.className = 'ch';
      s.textContent = ch;
      el.appendChild(s);
    });
  });

  /* ---------- Хотспоты деталей на плитках каталога ---------- */
  $$('[data-hotspots]').forEach(function (tile) {
    var media = $('.tile__media', tile);
    var list;
    try { list = JSON.parse(tile.getAttribute('data-hotspots')); } catch (e) { return; }
    list.forEach(function (h, i) {
      var d = document.createElement('span');
      d.className = 'hotspot' + (h.x > 62 ? ' is-left' : '');
      d.style.left = h.x + '%';
      d.style.top = h.y + '%';
      d.style.setProperty('--i', i);
      var label = document.createElement('span');
      label.textContent = h.t;
      d.appendChild(label);
      media.appendChild(d);
    });
  });

  /* ---------- Плавный скролл ---------- */
  var lenis = null;
  if (!reduce && typeof window.Lenis !== 'undefined') {
    lenis = new window.Lenis({ duration: 1.15, smoothWheel: true });
    if (hasGsap) {
      lenis.on('scroll', window.ScrollTrigger ? window.ScrollTrigger.update : function () {});
      window.gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
      window.gsap.ticker.lagSmoothing(0);
    } else {
      var raf = function (t) { lenis.raf(t); requestAnimationFrame(raf); };
      requestAnimationFrame(raf);
    }
    $$('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var id = a.getAttribute('href');
        if (id.length < 2) return;
        var target = $(id);
        if (!target) return;
        e.preventDefault();
        lenis.scrollTo(target, { offset: -90 });
      });
    });
  }

  /* ---------- Шапка + прогресс ---------- */
  var header = $('[data-header]');
  var bar = $('.progress span');
  var lastY = window.scrollY;
  function onScroll() {
    var y = window.scrollY;
    var max = document.documentElement.scrollHeight - window.innerHeight;
    if (bar) bar.style.transform = 'scaleX(' + (max > 0 ? y / max : 0) + ')';
    header.classList.toggle('is-scrolled', y > 60);
    if (y > 400 && y > lastY + 4) header.classList.add('is-hidden');
    else if (y < lastY - 4 || y < 400) header.classList.remove('is-hidden');
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- Мобильное меню ---------- */
  var burgerBtn = $('[data-burger]'), mmenu = $('[data-mmenu]');
  if (burgerBtn && mmenu) {
    var toggleMenu = function (open) {
      burgerBtn.setAttribute('aria-expanded', open);
      mmenu.classList.toggle('is-open', open);
      mmenu.setAttribute('aria-hidden', !open);
      document.body.classList.toggle('is-locked', open);
      if (lenis) { if (open) lenis.stop(); else lenis.start(); }
    };
    burgerBtn.addEventListener('click', function () { toggleMenu(burgerBtn.getAttribute('aria-expanded') !== 'true'); });
    $$('a', mmenu).forEach(function (a) { a.addEventListener('click', function () { toggleMenu(false); }); });
  }

  /* ---------- Плитки: мягкий 3D-наклон, линии под курсором, параллакс станка ---------- */
  if (finePointer && !reduce) {
    $$('[data-tilt]').forEach(function (tile) {
      var media = $('.tile__media', tile);
      tile.addEventListener('pointermove', function (e) {
        var r = tile.getBoundingClientRect();
        var px = (e.clientX - r.left) / r.width;
        var py = (e.clientY - r.top) / r.height;
        tile.style.setProperty('--px', (px * 100) + '%');
        tile.style.setProperty('--py', (py * 100) + '%');
        tile.style.setProperty('--ry', ((px - 0.5) * 4) + 'deg');
        tile.style.setProperty('--rx', ((0.5 - py) * 4) + 'deg');
        media.style.setProperty('--mx2', ((px - 0.5) * -14) + 'px');
        media.style.setProperty('--my2', ((py - 0.5) * -10) + 'px');
      });
      tile.addEventListener('pointerleave', function () {
        ['--rx', '--ry'].forEach(function (p) { tile.style.setProperty(p, '0deg'); });
        media.style.setProperty('--mx2', '0px');
        media.style.setProperty('--my2', '0px');
      });
    });

  }
  /* карточки товаров: поворот станка вслед за курсором и «прожектор» линий.
     bindCards(root) вызывается и для карточек, которые позже дорисовывает shop.js */
  function bindCards(root) {
    if (!finePointer || reduce) return;
    $$('.product', root).forEach(function (card) {
      if (card.__bound) return; card.__bound = true;
      var img = $('.product__image img', card);
      card.addEventListener('pointermove', function (e) {
        var r = card.getBoundingClientRect();
        var px = (e.clientX - r.left) / r.width - 0.5;
        var py = (e.clientY - r.top) / r.height - 0.5;
        img.style.setProperty('--iy', (px * 16) + 'deg');
        img.style.setProperty('--ix', (py * -8) + 'deg');
      });
      card.addEventListener('pointerleave', function () {
        img.style.setProperty('--iy', '0deg');
        img.style.setProperty('--ix', '0deg');
      });
    });

    $$('.service__card, .more, .product__image, [data-spot]', root).forEach(function (el) {
      if (el.__spot) return; el.__spot = true;
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty('--px', (e.clientX - r.left) + 'px');
        el.style.setProperty('--py', (e.clientY - r.top) + 'px');
      });
    });
  }
  bindCards(document);

  /* ---------- Слово FANPLINE: буквы как листы фанеры ----------
     Каждая буква получает «торец» из слоёв шпона (стек text-shadow).
     Под курсором буквы приподнимаются: слоёв больше, торец уходит от курсора
     и окрашивается в фирменные зелёные. Без курсора — лёгкий рельеф. */
  function plyWord(el, opt) {
    if (!el) return;
    var text = el.textContent;
    el.textContent = '';
    var letters = text.split('').map(function (ch) {
      var s = document.createElement('span');
      s.className = 'ch';
      s.textContent = ch;
      el.appendChild(s);
      return { el: s, d: opt.rest, gx: 0.55, gy: 0.85, x: 0.55, y: 0.85, t: 0, gt: 0, gd: opt.rest };
    });
    function mix(a, b, t) { return 'rgb(' + [0, 1, 2].map(function (i) { return Math.round(a[i] + (b[i] - a[i]) * t); }).join(',') + ')'; }
    function shadow(L) {
      var n = Math.max(0, Math.round(L.d)), out = [];
      for (var i = 1; i <= n; i++) {
        var odd = i % 2 === 1;
        var c = mix(odd ? opt.restA : opt.restB, odd ? opt.hotA : opt.hotB, L.t);
        out.push((L.x * i * opt.step).toFixed(1) + 'px ' + (L.y * i * opt.step).toFixed(1) + 'px 0 ' + c);
      }
      return out.join(',') || 'none';
    }
    function paintAll() { letters.forEach(function (L) { L.el.style.textShadow = shadow(L); }); }
    paintAll();
    /* на тачскрине курсора нет: по слову периодически пробегает волна «приподнятых» букв */
    if (!finePointer && !reduce && opt.auto) {
      var visible = true, t0 = performance.now(), n = letters.length;
      if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { visible = en[0].isIntersecting; if (visible) requestAnimationFrame(wave); }, { threshold: 0 }).observe(el);
      var wave = function (now) {
        if (!visible) return;
        var pos = ((now - t0) / 190) % (n + 12) - 6;
        letters.forEach(function (L, i) {
          var f = Math.max(0, 1 - Math.abs(i - pos) / 5); f = f * f * (3 - 2 * f);
          var d = opt.rest + f * (opt.max - opt.rest);
          L.d += (d - L.d) * 0.12; L.t += (f - L.t) * 0.12;
          L.x += (0.55 + (-0.7 - 0.55) * f - L.x) * 0.12; L.y += (0.85 + (0.5 - 0.85) * f - L.y) * 0.12;
        });
        paintAll();
        requestAnimationFrame(wave);
      };
      requestAnimationFrame(wave);
    }
    if (!finePointer || reduce) return;
    var zone = opt.zone || el, running = false;
    function tick() {
      var moving = false;
      letters.forEach(function (L) {
        L.d += (L.gd - L.d) * 0.14; L.t += (L.gt - L.t) * 0.14;
        L.x += (L.gx - L.x) * 0.18; L.y += (L.gy - L.y) * 0.18;
        if (Math.abs(L.gd - L.d) > 0.05 || Math.abs(L.gt - L.t) > 0.01 || Math.abs(L.gx - L.x) > 0.01 || Math.abs(L.gy - L.y) > 0.01) moving = true;
      });
      paintAll();
      if (moving) requestAnimationFrame(tick); else running = false;
    }
    function kick() { if (!running) { running = true; requestAnimationFrame(tick); } }
    zone.addEventListener('pointermove', function (e) {
      letters.forEach(function (L) {
        var r = L.el.getBoundingClientRect();
        var cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        var dx = cx - e.clientX, dy = cy - e.clientY, dist = Math.hypot(dx, dy) || 1;
        var f = Math.max(0, 1 - dist / opt.radius);
        f = f * f * (3 - 2 * f); // smoothstep
        L.gd = opt.rest + f * (opt.max - opt.rest);
        L.gt = f;
        // торец уходит от курсора; вблизи — направление по вектору, вдали — по умолчанию
        L.gx = 0.55 + ((dx / dist) - 0.55) * f;
        L.gy = 0.85 + ((dy / dist) * 0.6 + 0.4 - 0.85) * f;
      });
      kick();
    });
    zone.addEventListener('pointerleave', function () {
      letters.forEach(function (L) { L.gd = opt.rest; L.gt = 0; L.gx = 0.55; L.gy = 0.85; });
      kick();
    });
  }
  plyWord($('.hero__word'), {
    zone: $('[data-hero]'), auto: true, rest: 3, max: 10, step: 1.6, radius: 420,
    restA: [216, 221, 208], restB: [202, 208, 192], hotA: [120, 208, 32], hotB: [20, 145, 74]
  });
  plyWord($('.footer__word'), {
    zone: $('[data-footer]'), auto: true, rest: 0, max: 9, step: 1.6, radius: 380,
    restA: [24, 52, 34], restB: [20, 44, 29], hotA: [120, 208, 32], hotB: [20, 145, 74]
  });

  /* API для shop.js (избранное, корзина, поиск живут там) */
  window.FP = { bindCards: bindCards, lenis: function () { return lenis; } };

  /* ---------- Форма заявки (демо). В WordPress — CF7/WPForms ---------- */

  /* Маска телефона: +7 (999) 123-45-67 */
  function phoneMask(input) {
    /* цифры номера с кодом страны 7; набранные первыми 8 или 7 считаются кодом страны */
    function digits(v) {
      var d = v.replace(/\D/g, '');
      var local = /^\s*\+7/.test(v) ? d.slice(1) : d;
      if (/^[78]/.test(local) && (local.length === 1 || local.length === 11)) local = local.slice(1);
      return local ? ('7' + local).slice(0, 11) : (/^\s*\+7/.test(v) ? '7' : '');
    }
    function format(d) {
      if (!d) return '';
      var r = '+7';
      if (d.length > 1) r += ' (' + d.slice(1, 4);
      if (d.length >= 4) r += ')';
      if (d.length > 4) r += ' ' + d.slice(4, 7);
      if (d.length > 7) r += '-' + d.slice(7, 9);
      if (d.length > 9) r += '-' + d.slice(9, 11);
      return r;
    }
    input.addEventListener('input', function () {
      var atEnd = input.selectionStart === input.value.length;
      input.value = format(digits(input.value));
      if (atEnd) input.setSelectionRange(input.value.length, input.value.length);
    });
    input.addEventListener('focus', function () { if (!input.value) input.value = '+7 ('; });
    input.addEventListener('blur', function () { if (digits(input.value).length <= 1) input.value = ''; });
    input.addEventListener('keydown', function (e) {
      /* Backspace по скобке/пробелу/дефису удаляет цифру перед ним */
      if (e.key === 'Backspace' && input.selectionStart === input.selectionEnd && input.selectionStart === input.value.length) {
        var d = digits(input.value);
        if (/[^\d]$/.test(input.value) && d.length > 1) { e.preventDefault(); input.value = format(d.slice(0, -1)); }
      }
    });
    input.isComplete = function () { return digits(input.value).length === 11; };
  }
  $$('input[type="tel"]').forEach(phoneMask);

  $$('[data-form]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = true;
      $$('.field', form).forEach(function (f) {
        var input = $('input, textarea', f);
        var bad = !!((input.required && !input.value.trim()) || (input.isComplete && input.value && !input.isComplete()));
        f.classList.toggle('is-error', bad);
        if (bad) ok = false;
      });
      var check = $('.check', form);
      if (check) {
        var agree = $('input', check).checked;
        check.classList.toggle('is-error', !agree);
        if (!agree) ok = false;
      }
      if (ok) { form.classList.add('is-sent'); form.dispatchEvent(new CustomEvent('fp:sent', { bubbles: true })); }
    });
  });

  /* ================== GSAP-сцены ================== */
  if (!hasGsap || reduce) return;
  var gsap = window.gsap;
  if (window.ScrollTrigger) gsap.registerPlugin(window.ScrollTrigger);
  var ST = window.ScrollTrigger;

  /* Интро героя: слово поднимается, заголовок проявляется. Станок стоит на месте при скролле */
  if ($('[data-hero]')) gsap.timeline({ defaults: { ease: 'expo.out' } })
    .from('.hero__word .ch', { yPercent: 40, opacity: 0, duration: 1.3, stagger: 0.05 })
    .from('.hero__title .line > span', { yPercent: 110, duration: 1.1, stagger: 0.1 }, 0.25)
    .from('[data-hero-fade]', { opacity: 0, duration: 1, stagger: 0.1 }, 0.55)
    .from('.hero__machine img', { opacity: 0, duration: 1.4 }, 0.35);

  if (!ST) return;

  /* Сцена «От бревна до листа фанеры»: закреплённый горизонтальный проход по линии */
  (function flowScene() {
    var flow = $('[data-flow]');
    if (!flow) return;
    var track = $('[data-flow-track]', flow);
    var panels = $$('.flow__panel', flow);
    var dots = $$('[data-flow-dot]', flow);
    var counter = $('[data-flow-count]', flow);
    var rail = $('.flow__rail', flow);
    var n = panels.length, current = -1;
    function step() { return panels[0].offsetWidth; }
    function setStage(i) {
      if (i === current) return;
      current = i;
      counter.textContent = (i + 1 < 10 ? '0' : '') + (i + 1);
      gsap.fromTo(counter, { yPercent: 30, opacity: 0 }, { yPercent: 0, opacity: 1, duration: 0.5, ease: 'expo.out' });
      dots.forEach(function (d, k) { d.classList.toggle('is-on', k === i); d.classList.toggle('is-done', k < i); });
      /* на телефоне строка этапов прокручивается так, чтобы активный был по центру */
      var bar = dots[i].closest('.flow__dots');
      if (bar.scrollWidth > bar.clientWidth) {
        var x = dots[i].getBoundingClientRect().left - bar.getBoundingClientRect().left + bar.scrollLeft - (bar.clientWidth - dots[i].offsetWidth) / 2;
        bar.scrollLeft = Math.max(0, x); /* плавность — scroll-behavior в mobile.css */
      }
    }
    function paint(p) {
      var pos = p * (n - 1);
      panels.forEach(function (el, k) {
        var d = Math.min(1, Math.abs(pos - k));
        el.style.setProperty('--o', (1 - d * 0.7).toFixed(3));
        el.style.setProperty('--s', (1 - d * 0.1).toFixed(3));
        el.style.setProperty('--ix', ((k - pos) * -24).toFixed(1) + 'px');
      });
      rail.style.setProperty('--p', p.toFixed(4));
      setStage(Math.round(pos));
    }
    var tween = gsap.to(track, {
      x: function () { return -step() * (n - 1); },
      ease: 'none',
      scrollTrigger: {
        trigger: flow, pin: true, start: 'top top',
        end: function () { return '+=' + step() * (n - 1) * (window.innerWidth < 760 ? 0.75 : 1.1); },
        scrub: 0.8, invalidateOnRefresh: true,
        onUpdate: function (self) { paint(self.progress); }
      }
    });
    paint(0);
    dots.forEach(function (d, k) {
      d.addEventListener('click', function () {
        var st = tween.scrollTrigger;
        var y = st.start + (st.end - st.start) * (k / (n - 1));
        if (lenis) lenis.scrollTo(y); else window.scrollTo({ top: y, behavior: 'smooth' });
      });
    });
  })();

  /* Инжиниринг: шестерни чертежа крутятся при скролле (передаточное 2:1), шестигранники «чертятся» */
  (function () {
    var gears = $$('.eng__gear [data-gear]');
    if (!gears.length) return;
    var base = gears.map(function (g) { return parseFloat(g.style.getPropertyValue('--g0')) || 0; });
    ScrollTrigger.create({
      trigger: '.eng', start: 'top bottom', end: 'bottom top',
      onUpdate: function (st) {
        var a = st.progress * 140;
        gears.forEach(function (g, i) {
          g.style.transform = 'rotate(' + (base[i] + a * parseFloat(g.getAttribute('data-gear'))) + 'deg)';
        });
      }
    });
  })();
  if ($('.steps')) $$('.step__hex').forEach(function (h, i) {
    h.style.setProperty('--dash', 140);
    gsap.to(h, {
      '--dash': 0, duration: 1.4, ease: 'power2.inOut', delay: 0.15 + i * 0.09,
      scrollTrigger: { trigger: '.steps', start: 'top 82%' }
    });
  });

  /* Заявка: годовые кольца, параллакс */
  if ($('.lead')) gsap.to('.lead__rings--lg', { rotate: -25, y: -60, ease: 'none', scrollTrigger: { trigger: '.lead', start: 'top bottom', end: 'bottom top', scrub: true } });
  if ($('.lead')) gsap.to('.lead__rings--sm', { rotate: 160, y: 110, ease: 'none', scrollTrigger: { trigger: '.lead', start: 'top bottom', end: 'bottom top', scrub: true } });

  window.addEventListener('load', function () { ST.refresh(); });
  var rt;
  $$('img[loading="lazy"]').forEach(function (img) {
    if (!img.complete) img.addEventListener('load', function () { clearTimeout(rt); rt = setTimeout(function () { ST.refresh(); }, 150); });
  });
})();
