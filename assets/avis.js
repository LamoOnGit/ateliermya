// ============================================================
// L'Atelier Mya — section avis de l'accueil
//  • Avis Google en direct (API Google Maps / Places, officielle) si la clé
//    et l'identifiant de la fiche sont renseignés dans assets/config.js.
//    Chargés seulement quand la section approche de l'écran.
//  • Avis Planity (ci-dessous) en complément, et seuls tant que Google
//    n'est pas configuré.
// ============================================================
(function () {
  'use strict';
  var CFG = window.MYA_CONFIG || {};
  var root = document.getElementById('avisApp');
  if (!root) return;

  // Avis Planity vérifiés (à compléter au fil des nouveaux avis)
  var PLANITY = [
    { text: "Un rdv magique. Myriam est une experte et je suis très contente de l'avoir rencontrée. Un massage crânien excellent et une ambiance cocooning garantie.", date: 'octobre 2026', soin: 'Head Spa' },
    { text: "Toujours un plaisir de me rendre à L'atelier MYA. Cette fois-ci pour tester la madéro, toujours très bien reçue et très bien conseillée par Myriam sur les soins qui me sont adaptés.", date: 'novembre 2026', soin: 'Madérothérapie' },
    { text: 'Kobido signature : une prestation que je ne regrette pas. Bel accueil, on ressort totalement détendue. Je conseille à 100 %.', date: 'août 2026', soin: 'Kobido' },
    { text: "Drainage lymphatique au top, des résultats visibles dès la première séance. Praticienne douce et à l'écoute.", date: 'juillet 2026', soin: 'Drainage lymphatique' },
    { text: "J'ai testé plusieurs soins et je suis à chaque fois ravie de la qualité des prestations, toujours un moment de détente, dans un cadre très apaisant, décoré avec soin.", date: 'septembre 2026', soin: 'Plusieurs soins' },
    { text: 'Séance super, soins de qualité et un accueil chaleureux.', date: 'novembre 2026', soin: '' }
  ];

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function initials(n) { return String(n || '').trim().split(/\s+/).slice(0, 2).map(function (w) { return w.charAt(0).toUpperCase(); }).join('') || '★'; }
  function stars(n) { var r = Math.round(n || 5); return '<span class="av-stars" role="img" aria-label="' + r + ' étoiles sur 5">' + '★★★★★'.slice(0, r) + '<span class="av-stars-off">' + '★★★★★'.slice(0, 5 - r) + '</span></span>'; }
  var G_ICON = '<svg class="av-g" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.6-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.6-.4-3.5z"/></svg>';

  var state = { reviews: PLANITY.map(function (r) { return { source: 'planity', text: r.text, author: 'Cliente vérifiée', when: r.date, soin: r.soin, rating: 5 }; }), google: null, i: 0, timer: null };

  function render() {
    var g = state.google;
    var planityUrl = CFG.planityUrl;
    var writeUrl = CFG.googlePlaceId ? 'https://search.google.com/local/writereview?placeid=' + encodeURIComponent(CFG.googlePlaceId) : null;
    root.innerHTML =
      '<div class="av-score reveal visible">' +
        '<div class="av-big">5,0</div>' + stars(5) +
        '<p class="av-count">Note parfaite sur <strong>69 avis vérifiés</strong></p>' +
        '<div class="av-badges">' +
          (g && g.rating ? '<a class="av-badge" href="' + esc(g.url) + '" target="_blank" rel="noopener">' + G_ICON + '<span><b>' + String(g.rating).replace('.', ',') + '</b> sur Google<small>' + g.count + ' avis</small></span></a>' : '') +
          '<a class="av-badge" href="' + esc(planityUrl) + '" target="_blank" rel="noopener"><span class="av-p">P</span><span><b>5,0</b> sur Planity<small>69 avis</small></span></a>' +
        '</div>' +
        '<div class="av-ctas">' +
          (g && g.url ? '<a class="btn btn-light" href="' + esc(g.url) + '" target="_blank" rel="noopener">Tous les avis Google ↗</a>' : '<a class="btn btn-light" href="' + esc(planityUrl) + '" target="_blank" rel="noopener">Lire les 69 avis ↗</a>') +
          (writeUrl ? '<a class="btn btn-outline-light" href="' + writeUrl + '" target="_blank" rel="noopener">Laisser un avis</a>' : '') +
        '</div>' +
      '</div>' +
      '<div class="av-stage">' +
        '<div class="av-track" id="avTrack">' + state.reviews.map(card).join('') + '</div>' +
        '<div class="av-nav">' +
          '<button type="button" class="av-arrow" data-dir="-1" aria-label="Avis précédent">←</button>' +
          '<div class="av-dots">' + state.reviews.map(function (_, i) { return '<button type="button" class="av-dot" data-i="' + i + '" aria-label="Avis ' + (i + 1) + '"></button>'; }).join('') + '</div>' +
          '<button type="button" class="av-arrow" data-dir="1" aria-label="Avis suivant">→</button>' +
        '</div>' +
      '</div>';
    bind();
    go(0, true);
  }

  function card(r) {
    var avatar = r.photo
      ? '<img class="av-avatar" src="' + esc(r.photo) + '" alt="" width="48" height="48" loading="lazy" referrerpolicy="no-referrer">'
      : '<span class="av-avatar av-initials">' + esc(r.source === 'google' ? initials(r.author) : '✿') + '</span>';
    var src = r.source === 'google' ? '<span class="av-src">' + G_ICON + 'Avis Google</span>' : '<span class="av-src"><span class="av-p av-p-sm">P</span>Avis Planity</span>';
    var name = r.authorUrl ? '<a href="' + esc(r.authorUrl) + '" target="_blank" rel="noopener">' + esc(r.author) + '</a>' : esc(r.author);
    var text = r.text.length > 420 ? r.text.slice(0, 417) + '…' : r.text;
    return '<figure class="av-card">' + stars(r.rating) +
      '<blockquote>« ' + esc(text) + ' »</blockquote>' +
      '<figcaption>' + avatar + '<span class="av-who"><b>' + name + '</b><small>' + esc(r.when || '') + (r.soin ? ' · ' + esc(r.soin) : '') + '</small></span>' + src + '</figcaption>' +
    '</figure>';
  }

  function go(i, instant) {
    var track = document.getElementById('avTrack'); if (!track) return;
    var n = state.reviews.length; state.i = (i + n) % n;
    var cardEl = track.children[state.i];
    track.scrollTo({ left: cardEl.offsetLeft - track.offsetLeft, behavior: instant ? 'auto' : 'smooth' });
    root.querySelectorAll('.av-dot').forEach(function (d, k) { d.setAttribute('aria-current', k === state.i ? 'true' : 'false'); });
  }

  function bind() {
    root.querySelectorAll('.av-arrow').forEach(function (b) { b.addEventListener('click', function () { go(state.i + Number(b.dataset.dir)); restart(); }); });
    root.querySelectorAll('.av-dot').forEach(function (b) { b.addEventListener('click', function () { go(Number(b.dataset.i)); restart(); }); });
    var track = document.getElementById('avTrack'), t;
    track.addEventListener('scroll', function () {
      clearTimeout(t);
      t = setTimeout(function () {
        var best = 0, d = Infinity;
        Array.prototype.forEach.call(track.children, function (c, k) { var x = Math.abs(c.offsetLeft - track.offsetLeft - track.scrollLeft); if (x < d) { d = x; best = k; } });
        state.i = best; root.querySelectorAll('.av-dot').forEach(function (dd, k) { dd.setAttribute('aria-current', k === best ? 'true' : 'false'); });
      }, 80);
    }, { passive: true });
    root.addEventListener('mouseenter', stop); root.addEventListener('mouseleave', restart);
    root.addEventListener('focusin', stop);
    restart();
  }
  function stop() { clearInterval(state.timer); state.timer = null; }
  function restart() {
    stop();
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    state.timer = setInterval(function () { if (!document.hidden) go(state.i + 1); }, 7000);
  }

  // ─── Avis Google (API Places, chargée à l'approche de la section) ───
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
        state.reviews = gr.concat(state.reviews);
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
    var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); loadGoogle(); } }, { rootMargin: '600px 0px' });
    io.observe(root);
  } else loadGoogle();
})();
