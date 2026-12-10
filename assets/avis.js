// ============================================================
// L'Atelier Mya — section avis de l'accueil (version animée)
//  • Note qui défile de 0,0 à 5,0, étoiles qui s'allument, badges en cascade
//  • Pile de cartes : l'avis suivant dépasse derrière, la carte du dessus
//    s'envole ; barre de progression sur le point actif (pause au survol)
//  • Glisser au doigt, flèches du clavier, bandeau d'extraits qui défile
//  • Avis Google en direct (API Google Maps / Places) si configurés dans
//    assets/config.js ; sinon avis Google recopiés dans _outils/avis_google.py
//    (→ assets/avis-data.js). Avis Google uniquement.
// ============================================================
(function () {
  'use strict';
  var CFG = window.MYA_CONFIG || {};
  var root = document.getElementById('avisApp');
  if (!root) return;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var DUREE = 7000; // ms par avis

  var DATA = window.MYA_AVIS || { avis: [] };

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function initials(n) { return String(n || '').trim().split(/\s+/).slice(0, 2).map(function (w) { return w.charAt(0).toUpperCase(); }).join('') || '★'; }
  function stars(n, cls) {
    var r = Math.round(n || 5), h = '';
    for (var i = 0; i < 5; i++) h += '<span class="av-star' + (i < r ? '' : ' off') + '" style="--i:' + i + '">★</span>';
    return '<span class="av-stars ' + (cls || '') + '" role="img" aria-label="' + r + ' étoiles sur 5">' + h + '</span>';
  }
  var G_ICON = '<svg class="av-g" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.6-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.6-.4-3.5z"/></svg>';

  var state = {
    reviews: (DATA.avis || []).map(function (r) { return { source: 'google', text: r.texte, author: r.auteur, when: r.date, soin: r.soin, rating: r.note || 5 }; }),
    google: null, i: 0, paused: false, shown: false
  };

  function card(r, k) {
    var avatar = r.photo
      ? '<img class="av-avatar" src="' + esc(r.photo) + '" alt="" width="48" height="48" loading="lazy" referrerpolicy="no-referrer">'
      : '<span class="av-avatar av-initials">' + esc(initials(r.author)) + '</span>';
    var src = '<span class="av-src">' + G_ICON + 'Avis Google</span>';
    var name = r.authorUrl ? '<a href="' + esc(r.authorUrl) + '" target="_blank" rel="noopener">' + esc(r.author) + '</a>' : esc(r.author);
    var text = r.text.length > 360 ? r.text.slice(0, 357) + '…' : r.text;
    return '<figure class="av-card" data-k="' + k + '" aria-hidden="true">' + stars(r.rating) +
      '<blockquote>« ' + esc(text) + ' »</blockquote>' +
      '<figcaption>' + avatar + '<span class="av-who"><b>' + name + '</b><small>' + esc(r.when || '') + (r.soin ? ' · ' + esc(r.soin) : '') + '</small></span>' + src + '</figcaption>' +
    '</figure>';
  }

  function note() { var g = state.google || {}; return { rating: g.rating || DATA.note, count: g.count || DATA.nombre, url: g.url || DATA.fiche || CFG.googleMapsUrl }; }
  function fr(n) { return Number(n).toFixed(1).replace('.', ','); }

  function render() {
    var n = note();
    var writeUrl = DATA.laisser || (CFG.googlePlaceId ? 'https://search.google.com/local/writereview?placeid=' + encodeURIComponent(CFG.googlePlaceId) : null);
    var score = n.rating
      ? '<div class="av-big" aria-label="Note ' + fr(n.rating) + ' sur 5 sur Google"><span class="av-num">' + (state.shown || reduce ? fr(n.rating) : '0,0') + '</span></div>' + stars(n.rating, 'av-stars-big') +
        '<p class="av-count av-in" style="--d:1">Note Google' + (n.count ? ' sur <strong>' + n.count + ' avis</strong>' : '') + '</p>'
      : '<div class="av-big av-big-g" aria-hidden="true">' + G_ICON + '</div><p class="av-count av-in" style="--d:1">Les avis de nos clientes <strong>sur Google</strong></p>';
    var ctas = '<div class="av-ctas av-in" style="--d:4">' +
        (n.url ? '<a class="btn btn-light" href="' + esc(n.url) + '" target="_blank" rel="noopener">Tous les avis Google ↗</a>' : '') +
        (writeUrl ? '<a class="btn btn-outline-light" href="' + writeUrl + '" target="_blank" rel="noopener">Laisser un avis</a>' : '') +
      '</div>';
    var deck = state.reviews.length
      ? '<div class="av-stage" tabindex="0" aria-label="Avis : flèches gauche et droite pour naviguer">' +
          '<div class="av-deck" id="avDeck" aria-live="polite">' + state.reviews.map(card).join('') + '</div>' +
          '<div class="av-nav">' +
            '<button type="button" class="av-arrow" data-dir="-1" aria-label="Avis précédent">←</button>' +
            '<div class="av-dots">' + state.reviews.map(function (_, k) { return '<button type="button" class="av-dot" data-i="' + k + '" aria-label="Avis ' + (k + 1) + '"><i></i></button>'; }).join('') + '</div>' +
            '<button type="button" class="av-arrow" data-dir="1" aria-label="Avis suivant">→</button>' +
          '</div>' +
        '</div>'
      : '';
    root.classList.toggle('av-empty', !state.reviews.length);
    root.innerHTML = '<div class="av-score">' + score + ctas + '</div>' + deck;
    if (state.shown) root.classList.add('av-shown');
    if (state.reviews.length) { bind(); go(state.i, true); }
  }

  function go(i, instant) {
    var deck = document.getElementById('avDeck'); if (!deck) return;
    var n = state.reviews.length, prev = state.i;
    state.i = (i % n + n) % n;
    var fwd = instant || ((state.i - prev + n) % n) <= n / 2;
    var moved = !instant && state.i !== prev;
    // Glissement par animations CSS (pas de mesure de la page en JavaScript)
    Array.prototype.forEach.call(deck.children, function (c, k) {
      c.className = 'av-card' + (k === state.i ? ' p0' + (moved ? (fwd ? ' in-r' : ' in-l') : '') : (moved && k === prev ? (fwd ? ' out-l' : ' out-r') : ''));
      c.setAttribute('aria-hidden', k === state.i ? 'false' : 'true');
    });
    root.querySelectorAll('.av-dot').forEach(function (d, k) {
      var was = d.getAttribute('aria-current') === 'true';
      d.setAttribute('aria-current', k === state.i ? 'true' : 'false');
      // Même point resélectionné : on change le nom d'animation pour relancer la barre
      if (k === state.i && was) d.toggleAttribute('data-alt');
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
    var num = root.querySelector('.av-num'), target = note().rating;
    if (!num || !target) return;
    if (reduce) { num.textContent = fr(target); return; }
    var t0 = null, D = 1300;
    function step(t) {
      if (!t0) t0 = t; var p = Math.min(1, (t - t0) / D), e = 1 - Math.pow(1 - p, 3);
      num.textContent = fr(target * e);
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  // Bandeau d'extraits qui défile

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
        if (gr.length) { state.reviews = gr; state.i = 0; }
        render();
      } catch (e) { console.warn('Avis Google indisponibles :', e && e.message); }
    };
    var s = document.createElement('script');
    s.src = 'https://maps.googleapis.com/maps/api/js?key=' + encodeURIComponent(CFG.googleMapsKey) + '&v=weekly&libraries=places&loading=async&language=fr&callback=' + cb;
    s.async = true; s.onerror = function () { console.warn('API Google Maps non chargée'); };
    document.head.appendChild(s);
  }

  render();
  if ('IntersectionObserver' in window) {
    var near = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { near.disconnect(); loadGoogle(); } }, { rootMargin: '600px 0px' });
    near.observe(root);
    var seen = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { seen.disconnect(); reveal(); } }, { threshold: 0.35 });
    seen.observe(root);
  } else { reveal(); loadGoogle(); }
})();
