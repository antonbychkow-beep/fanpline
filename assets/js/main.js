/* Фанплайн — главная: анимации и интерактив.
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

  /* ---------- Курсор-пила над плитками ---------- */
  var cursor = $('.cursor');
  if (finePointer && cursor) {
    var cx = 0, cy = 0, tx = 0, ty = 0;
    window.addEventListener('pointermove', function (e) { tx = e.clientX; ty = e.clientY; }, { passive: true });
    (function loop() {
      cx += (tx - cx) * 0.22; cy += (ty - cy) * 0.22;
      cursor.style.left = cx + 'px';
      cursor.style.top = cy + 'px';
      requestAnimationFrame(loop);
    })();
    $$('[data-cursor="saw"]').forEach(function (el) {
      el.addEventListener('pointerenter', function () { cursor.classList.add('is-on'); });
      el.addEventListener('pointerleave', function () { cursor.classList.remove('is-on'); });
    });
  }

  /* ---------- Плитки: 3D-наклон, древесина под курсором, параллакс станка ---------- */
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

    /* карточки товаров — поворот станка вслед за курсором */
    $$('.product').forEach(function (card) {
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

    /* «прожектор» линий годовых колец на карточках и строках */
    $$('.service__card, .more, .product__image, .adv__row').forEach(function (el) {
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty('--px', (e.clientX - r.left) + 'px');
        el.style.setProperty('--py', (e.clientY - r.top) + 'px');
      });
    });
  }

  /* ---------- Прожектор древесины в словах FANPLINE (герой и подвал) ---------- */
  function woodSpot(zone, mark, radius, cssX, cssY, cssR) {
    if (!zone || !mark) return;
    var cur = { r: 0 }, goal = { x: 0, y: 0, r: 0 }, pos = { x: 0, y: 0 }, running = false;
    function tick() {
      pos.x += (goal.x - pos.x) * 0.16;
      pos.y += (goal.y - pos.y) * 0.16;
      cur.r += (goal.r - cur.r) * 0.1;
      mark.style.setProperty(cssX, pos.x + 'px');
      mark.style.setProperty(cssY, pos.y + 'px');
      mark.style.setProperty(cssR, cur.r + 'px');
      if (Math.abs(goal.r - cur.r) > 0.5 || Math.abs(goal.x - pos.x) > 0.5 || Math.abs(goal.y - pos.y) > 0.5) requestAnimationFrame(tick);
      else running = false;
    }
    function kick() { if (!running) { running = true; requestAnimationFrame(tick); } }
    zone.addEventListener('pointermove', function (e) {
      var r = mark.getBoundingClientRect();
      goal.x = e.clientX - r.left;
      goal.y = e.clientY - r.top;
      if (cur.r < 1) { pos.x = goal.x; pos.y = goal.y; }
      goal.r = radius;
      kick();
    });
    zone.addEventListener('pointerleave', function () { goal.r = 0; kick(); });
  }
  if (finePointer) {
    var hero = $('[data-hero]');
    woodSpot(hero, $('.hero__wordmark'), 230, '--mx', '--my', '--rr');
    var footer = $('[data-footer]');
    woodSpot(footer, footer, 420, '--fx', '--fy', '--fr');
    woodSpot(footer, $('.footer__wordmark'), 260, '--mx', '--my', '--rr');
  }

  /* ---------- Избранное ---------- */
  var favCount = $('[data-fav-count]');
  var favBtn = favCount ? favCount.parentElement : null;
  $$('[data-fav]').forEach(function (b) {
    b.addEventListener('click', function () {
      b.classList.toggle('is-on');
      b.classList.remove('is-pop'); void b.offsetWidth; b.classList.add('is-pop');
      var on = $$('[data-fav].is-on').length;
      if (favCount) favCount.textContent = on;
      if (favBtn) { favBtn.classList.remove('is-bump'); void favBtn.offsetWidth; favBtn.classList.add('is-bump'); }
      b.setAttribute('aria-pressed', b.classList.contains('is-on'));
    });
  });

  /* ---------- Форма заявки (демо). В WordPress — CF7/WPForms ---------- */
  var form = $('[data-form]');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = true;
      $$('.field', form).forEach(function (f) {
        var input = $('input', f);
        var bad = input.required && !input.value.trim();
        f.classList.toggle('is-error', bad);
        if (bad) ok = false;
      });
      var check = $('.check', form);
      var agree = $('input', check).checked;
      check.classList.toggle('is-error', !agree);
      if (!agree) ok = false;
      if (ok) form.classList.add('is-sent');
    });
  }

  /* ================== GSAP-сцены ================== */
  if (!hasGsap || reduce) return;
  var gsap = window.gsap;
  if (window.ScrollTrigger) gsap.registerPlugin(window.ScrollTrigger);
  var ST = window.ScrollTrigger;

  /* Интро героя */
  var intro = gsap.timeline({ defaults: { ease: 'expo.out' } });
  intro
    .from('.hero__wordmark', { clipPath: 'inset(100% 0 0 0)', yPercent: 18, duration: 1.5 })
    .from('.hero__title .line > span', { yPercent: 110, duration: 1.1, stagger: 0.1 }, 0.25)
    .from('[data-hero-fade]', { y: 24, opacity: 0, duration: 1, stagger: 0.1 }, 0.55)
    .from('.hero__machine img', { xPercent: 14, opacity: 0, duration: 1.6 }, 0.35);

  if (!ST) return;

  /* Скролл-сцена героя */
  gsap.to('.hero__machine', {
    yPercent: 14, xPercent: -4, ease: 'none',
    scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true }
  });
  gsap.to('.hero__wordmark', {
    yPercent: -30, opacity: 0.25, ease: 'none',
    scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true }
  });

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
        end: function () { return '+=' + step() * (n - 1) * 1.1; },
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

  /* Появления */
  $$('[data-reveal]').forEach(function (el) {
    gsap.to(el, {
      opacity: 1, y: 0, duration: 1.1, ease: 'expo.out',
      scrollTrigger: { trigger: el, start: 'top 88%' }
    });
  });
  ST.batch('[data-reveal-card]', {
    start: 'top 90%',
    onEnter: function (els) {
      gsap.to(els, { opacity: 1, y: 0, duration: 1.1, stagger: 0.1, ease: 'expo.out', clearProps: 'transform',
        onComplete: function () { els.forEach(function (el) { el.classList.add('is-in'); }); } });
    }
  });

  /* Бенто: плитки «собираются» */
  gsap.from('.bento > *', {
    y: 60, opacity: 0, scale: 0.96, duration: 1.1, ease: 'expo.out', stagger: 0.07,
    clearProps: 'transform,opacity',
    scrollTrigger: { trigger: '.bento', start: 'top 85%' }
  });

  /* Инжиниринг: куб вращается, шестигранники «чертятся» */
  gsap.to('.eng__cube', {
    rotate: 120, y: -120, ease: 'none',
    scrollTrigger: { trigger: '.eng', start: 'top bottom', end: 'bottom top', scrub: true }
  });
  gsap.from('.step', {
    y: 30, opacity: 0, duration: 1, ease: 'expo.out', stagger: 0.09,
    scrollTrigger: { trigger: '.steps', start: 'top 82%' }
  });
  $$('.step__hex').forEach(function (h, i) {
    h.style.setProperty('--dash', 140);
    gsap.to(h, {
      '--dash': 0, duration: 1.4, ease: 'power2.inOut', delay: 0.15 + i * 0.09,
      scrollTrigger: { trigger: '.steps', start: 'top 82%' }
    });
  });

  /* Преимущества: строки въезжают */
  gsap.from('.adv__row', {
    x: -40, opacity: 0, duration: 1, ease: 'expo.out', stagger: 0.1,
    scrollTrigger: { trigger: '.adv__list', start: 'top 85%' }
  });

  /* Заявка: кубы параллакс */
  gsap.to('.lead__cube--lg', { rotate: -40, y: -80, ease: 'none', scrollTrigger: { trigger: '.lead', start: 'top bottom', end: 'bottom top', scrub: true } });
  gsap.to('.lead__cube--sm', { rotate: 60, y: 60, ease: 'none', scrollTrigger: { trigger: '.lead', start: 'top bottom', end: 'bottom top', scrub: true } });

  /* Подвал: слово выезжает снизу */
  gsap.from('.footer__wordmark > .footer__word', {
    yPercent: 45, opacity: 0, duration: 1.4, ease: 'expo.out', clearProps: 'transform,opacity',
    scrollTrigger: { trigger: '.footer__wordmark', start: 'top bottom' }
  });

  window.addEventListener('load', function () { ST.refresh(); });
})();
