// ============================================================
// L'Atelier Mya — section avis de l'accueil (version animée)
//  • Note qui défile de 0,0 à 5,0, étoiles qui s'allument, badges en cascade
//  • Pile de cartes : l'avis suivant dépasse derrière, la carte du dessus
//    s'envole ; barre de progression sur le point actif (pause au survol)
//  • Glisser au doigt, flèches du clavier, bandeau d'extraits qui défile
//  • Avis Google en direct (API Google Maps / Places) si configurés dans
//    assets/config.js ; avis Planity en complément.
// ============================================================
(function () {
  'use strict';
  var CFG = window.MYA_CONFIG || {};
  var root = document.getElementById('avisApp');
  if (!root) return;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var DUREE = 7000; // ms par avis

  // Avis Planity vérifiés (à compléter au fil des nouveaux avis)
  var PLANITY = [
    { text: "Un rdv magique. Myriam est une experte et je suis très contente de l'avoir rencontrée. Un massage crânien excellent et une ambiance cocooning garantie.", date: 'octobre 2026', soin: 'Head Spa' },
    { text: "Toujours un plaisir de me rendre à L'atelier MYA. Cette fois-ci pour tester la madéro, toujours très bien reçue et très bien conseillée par Myriam sur les soins qui me sont adaptés.", date: 'novembre 2026', soin: 'Madérothérapie' },
    { text: 'Kobido signature : une prestation que je ne regrette pas. Bel accueil, on ressort totalement détendue. Je conseille à 100 %.', date: 'août 2026', soin: 'Kobido' },
    { text: "Drainage lymphatique au top, des résultats visibles dès la première séance. Praticienne douce et à l'écoute.", date: 'juillet 2026', soin: 'Drainage lymphatique' },
    { text: "J'ai testé plusieurs soins et je suis à chaque fois ravie de la qualité des prestations, toujours un moment de détente, dans un cadre très apaisant, décoré avec soin.", date: 'septembre 2026', soin: 'Plusieurs soins' },
    { text: 'Séance super, soins de qualité et un accueil chaleureux.', date: 'novembre 2026', soin: '' },
    { text: 'Ce soin est juste incroyable…', date: 'novembre 2026', soin: '' },
    { text: 'Expérience très relaxante et très agréable !', date: 'novembre 2026', soin: '' }
  ];

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function initials(n) { return String(n || '').trim().split(/\s+/).slice(0, 2).map(function (w) { return w.charAt(0).toUpperCase(); }).join('') || '★'; }
  function stars(n, cls) {
    var r = Math.round(n || 5), h = '';
    for (var i = 0; i < 5; i++) h += '<span class="av-star' + (i < r ? '' : ' off') + '" style="--i:' + i + '">★</span>';
    return '<span class="av-stars ' + (cls || '') + '" role="img" aria-label="' + r + ' étoiles sur 5">' + h + '</span>';
  }
  var G_ICON = '<svg class="av-g" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.6-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.6-.4-3.5z"/></svg>';

  var state = {
    reviews: PLANITY.map(function (r) { return { source: 'planity', text: r.text, author: 'Cliente vérifiée', when: r.date, soin: r.soin, rating: 5 }; }),
    google: null, i: 0, paused: false, shown: false
  };

  function card(r, k) {
    var avatar = r.photo
      ? '<img class="av-avatar" src="' + esc(r.photo) + '" alt="" width="48" height="48" loading="lazy" referrerpolicy="no-referrer">'
      : '<span class="av-avatar av-initials">' + esc(r.source === 'google' ? initials(r.author) : '✿') + '</span>';
    var src = r.source === 'google' ? '<span class="av-src">' + G_ICON + 'Avis Google</span>' : '<span class="av-src"><span class="av-p av-p-sm">P</span>Avis Planity</span>';
    var name = r.authorUrl ? '<a href="' + esc(r.authorUrl) + '" target="_blank" rel="noopener">' + esc(r.author) + '</a>' : esc(r.author);
    var text = r.text.length > 360 ? r.text.slice(0, 357) + '…' : r.text;
    return '<figure class="av-card" data-k="' + k + '" aria-hidden="true">' + stars(r.rating) +
      '<blockquote>« ' + esc(text) + ' »</blockquote>' +
      '<figcaption>' + avatar + '<span class="av-who"><b>' + name + '</b><small>' + esc(r.when || '') + (r.soin ? ' · ' + esc(r.soin) : '') + '</small></span>' + src + '</figcaption>' +
    '</figure>';
  }

  function render() {
    var g = state.google;
    var writeUrl = CFG.googlePlaceId ? 'https://search.google.com/local/writereview?placeid=' + encodeURIComponent(CFG.googlePlaceId) : null;
    root.innerHTML =
      '<div class="av-score">' +
        '<div class="av-big" aria-label="Note 5,0 sur 5"><span class="av-num">' + (state.shown || reduce ? '5,0' : '0,0') + '</span></div>' + stars(5, 'av-stars-big') +
        '<p class="av-count av-in" style="--d:1">Note parfaite sur <strong>69 avis vérifiés</strong></p>' +
        '<div class="av-badges">' +
          (g && g.rating ? '<a class="av-badge av-in" style="--d:2" href="' + esc(g.url) + '" target="_blank" rel="noopener">' + G_ICON + '<span><b>' + String(g.rating).replace('.', ',') + '</b> sur Google<small>' + g.count + ' avis</small></span></a>' : '') +
          '<a class="av-badge av-in" style="--d:3" href="' + esc(CFG.planityUrl) + '" target="_blank" rel="noopener"><span class="av-p">P</span><span><b>5,0</b> sur Planity<small>69 avis</small></span></a>' +
        '</div>' +
        '<div class="av-ctas av-in" style="--d:4">' +
          (g && g.url ? '<a class="btn btn-light" href="' + esc(g.url) + '" target="_blank" rel="noopener">Tous les avis Google ↗</a>' : '<a class="btn btn-light" href="' + esc(CFG.planityUrl) + '" target="_blank" rel="noopener">Lire les 69 avis ↗</a>') +
          (writeUrl ? '<a class="btn btn-outline-light" href="' + writeUrl + '" target="_blank" rel="noopener">Laisser un avis</a>' : '') +
        '</div>' +
      '</div>' +
      '<div class="av-stage" tabindex="0" aria-label="Avis : flèches gauche et droite pour naviguer">' +
        '<div class="av-deck" id="avDeck" aria-live="polite">' + state.reviews.map(card).join('') + '</div>' +
        '<div class="av-nav">' +
          '<button type="button" class="av-arrow" data-dir="-1" aria-label="Avis précédent">←</button>' +
          '<div class="av-dots">' + state.reviews.map(function (_, k) { return '<button type="button" class="av-dot" data-i="' + k + '" aria-label="Avis ' + (k + 1) + '"><i></i></button>'; }).join('') + '</div>' +
          '<button type="button" class="av-arrow" data-dir="1" aria-label="Avis suivant">→</button>' +
        '</div>' +
      '</div>';
    if (state.shown) root.classList.add('av-shown');
    bind();
    layout();
    go(state.i, true);
  }

  // Hauteur de la pile = carte la plus haute
  function layout() {
    var deck = document.getElementById('avDeck'); if (!deck) return;
    var h = 0;
    Array.prototype.forEach.call(deck.children, function (c) { h = Math.max(h, c.offsetHeight); });
    deck.style.height = h + 'px';
  }

  function go(i, instant) {
    var deck = document.getElementById('avDeck'); if (!deck) return;
    var n = state.reviews.length, prev = state.i;
    state.i = (i % n + n) % n;
    var fwd = instant || ((state.i - prev + n) % n) <= n / 2;
    Array.prototype.forEach.call(deck.children, function (c, k) {
      var pos = (k - state.i + n) % n;
      c.className = 'av-card ' + (pos === 0 ? 'p0' : pos === 1 ? 'p1' : pos === 2 ? 'p2' : (k === prev && !instant ? (fwd ? 'pout' : 'pin') : 'phide'));
      c.setAttribute('aria-hidden', pos === 0 ? 'false' : 'true');
    });
    root.querySelectorAll('.av-dot').forEach(function (d, k) {
      d.setAttribute('aria-current', k === state.i ? 'true' : 'false');
      var bar = d.querySelector('i'); bar.style.animation = 'none'; void bar.offsetWidth; bar.style.animation = '';
    });
  }

  function bind() {
    root.querySelectorAll('.av-arrow').forEach(function (b) { b.addEventListener('click', function () { go(state.i + Number(b.dataset.dir)); }); });
    root.querySelectorAll('.av-dot').forEach(function (b) { b.addEventListener('click', function () { go(Number(b.dataset.i)); }); });
    // Avancée automatique pilotée par la barre de progression (pause = pause de l'animation)
    root.querySelectorAll('.av-dot i').forEach(function (bar) {
      bar.addEventListener('animationend', function () { if (bar.parentNode.getAttribute('aria-current') === 'true') go(state.i + 1); });
    });
    var stage = root.querySelector('.av-stage');
    stage.addEventListener('mouseenter', function () { root.classList.add('av-paused'); });
    stage.addEventListener('mouseleave', function () { root.classList.remove('av-paused'); });
    stage.addEventListener('focusin', function () { root.classList.add('av-paused'); });
    stage.addEventListener('focusout', function () { root.classList.remove('av-paused'); });
    stage.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); go(state.i + 1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(state.i - 1); }
    });
    // Glisser : au doigt (événements tactiles) et à la souris (pointeur)
    var x0 = null, y0 = null;
    function start(x, y, target) { if (target.closest('a,button')) return; x0 = x; y0 = y; }
    function end(x, y) {
      if (x0 === null) return; var dx = x - x0, dy = y - y0; x0 = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) go(state.i + (dx < 0 ? 1 : -1));
    }
    stage.addEventListener('touchstart', function (e) { var t = e.changedTouches[0]; start(t.clientX, t.clientY, e.target); }, { passive: true });
    stage.addEventListener('touchend', function (e) { var t = e.changedTouches[0]; end(t.clientX, t.clientY); }, { passive: true });
    stage.addEventListener('pointerdown', function (e) { if (e.pointerType === 'mouse') start(e.clientX, e.clientY, e.target); });
    stage.addEventListener('pointerup', function (e) { if (e.pointerType === 'mouse') end(e.clientX, e.clientY); });
  }

  // Entrée en scène : note qui défile, étoiles, badges
  function reveal() {
    if (state.shown) return; state.shown = true;
    root.classList.add('av-shown');
    var num = root.querySelector('.av-num');
    if (reduce) { num.textContent = '5,0'; return; }
    var t0 = null, D = 1300;
    function step(t) {
      if (!t0) t0 = t; var p = Math.min(1, (t - t0) / D), e = 1 - Math.pow(1 - p, 3);
      num.textContent = (5 * e).toFixed(1).replace('.', ',');
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  // Bandeau d'extraits qui défile
  function marquee() {
    var host = document.getElementById('avisMarquee'); if (!host) return;
    var items = state.reviews.map(function (r) {
      var t = r.text.split(/[.!…]\s/)[0]; if (t.length > 70) t = t.slice(0, 67) + '…';
      return '<span class="av-mq-item"><span class="av-mq-star">★</span> « ' + esc(t) + ' »</span>';
    }).join('');
    host.innerHTML = '<div class="av-mq-track">' + items + items + '</div>';
  }

  // Avis Google (API Places, chargée à l'approche de la section)
  function loadGoogle() {
    if (!CFG.googleMapsKey || !CFG.googlePlaceId) return;
    var cb = '__myaPlaces' + Date.now();
    window[cb] = async function () {
      try {
        var lib = await google.maps.importLibrary('places');
        var place = new lib.Place({ id: CFG.googlePlaceId, requestedLanguage: 'fr' });
        await place.fetchFields({ fields: ['rating', 'userRatingCount', 'reviews', 'googleMapsURI'] });
        var gr = (place.reviews || []).filter(function (r) { return r.text; }).map(function (r) {
          var a = r.authorAttribution || {};
          return { source: 'google', text: String(r.text), rating: r.rating, author: a.displayName || 'Client Google', authorUrl: a.uri, photo: a.photoURI, when: r.relativePublishTimeDescription };
        });
        state.google = { rating: place.rating, count: place.userRatingCount, url: place.googleMapsURI };
        state.reviews = gr.concat(state.reviews); state.i = 0;
        render(); marquee();
      } catch (e) { console.warn('Avis Google indisponibles :', e && e.message); }
    };
    var s = document.createElement('script');
    s.src = 'https://maps.googleapis.com/maps/api/js?key=' + encodeURIComponent(CFG.googleMapsKey) + '&v=weekly&libraries=places&loading=async&language=fr&callback=' + cb;
    s.async = true; s.onerror = function () { console.warn('API Google Maps non chargée'); };
    document.head.appendChild(s);
  }

  render(); marquee();
  window.addEventListener('resize', function () { clearTimeout(window.__avR); window.__avR = setTimeout(layout, 150); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);
  if ('IntersectionObserver' in window) {
    var near = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { near.disconnect(); loadGoogle(); } }, { rootMargin: '600px 0px' });
    near.observe(root);
    var seen = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { seen.disconnect(); reveal(); } }, { threshold: 0.35 });
    seen.observe(root);
  } else { reveal(); loadGoogle(); }
})();
