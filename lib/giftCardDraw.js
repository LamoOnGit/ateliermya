/*
 * Dessin de la carte cadeau L'Atelier Mya, sur le modèle de la carte papier
 * de l'institut (assets/carte-cadeau-fond.webp, tiré du PDF de Myriam) :
 * on remplit simplement les cases « Pour », « De la part de », « Soin »,
 * « Message », « Valable jusqu'au », et on ajoute le code de la carte.
 *
 * Utilisé par carte-cadeau.html (aperçu) et carte-cadeau-succes.html
 * (téléchargement / impression) via <script src="lib/giftCardDraw.js">.
 *
 * data = {
 *   soinName, soinFamily, soinDuration,   // un seul soin
 *   items: [{nom, famille, duree}],        // plusieurs soins sur la même carte
 *   recipientName, buyerName, message, code, expiresAt
 * }
 * MyaGiftCard.render(canvas, data, { bg: 'assets/carte-cadeau-fond.webp', font: '"Bricolage Grotesque", sans-serif' })
 *   → Promise (charge le fond une seule fois, puis dessine)
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MyaGiftCard = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  var W = 1400, H = 995;
  var INK = '#2B211A', MUTED = '#7A5D4D';
  var RIGHT = 888; // bord droit utile des cases blanches

  // Cases du modèle (coordonnées sur l'image 1400 × 995)
  var F = {
    pour: { x: 196, y: 462 },
    dePart: { x: 330, y: 502 },
    soin: { x: 188, top: 550, bottom: 612 },
    message: { x: 246, top: 622, bottom: 760, label: 710 },
    valable: { x: 390, y: 808 }
  };

  function setFont(ctx, weight, size, family) { ctx.font = weight + ' ' + size + 'px ' + family; }

  // Taille de police réduite jusqu'à ce que le texte tienne
  function fit(ctx, text, maxW, weight, family, max, min) {
    var s = max;
    for (; s > min; s -= 1) { setFont(ctx, weight, s, family); if (ctx.measureText(text).width <= maxW) return s; }
    setFont(ctx, weight, min, family);
    return min;
  }

  function lines(ctx, text, maxW) {
    var words = String(text).split(/ +/), line = '', out = [];
    for (var i = 0; i < words.length; i++) {
      var t = line ? line + ' ' + words[i] : words[i];
      if (ctx.measureText(t).width > maxW && line) { out.push(line); line = words[i]; } else line = t;
    }
    if (line) out.push(line);
    return out;
  }

  function ellipsis(ctx, text, maxW) {
    while (ctx.measureText(text + '…').width > maxW && text.length) text = text.slice(0, -1);
    return text + '…';
  }

  function soinsText(data) {
    var items = Array.isArray(data.items) ? data.items : [];
    if (items.length > 1) return items.map(function (i) {
      // Nom seul, sauf quand il ne dit pas de quel soin il s'agit (« Cure 10 séances »)
      var nomBas = String(i.nom).toLowerCase(), fam = String(i.famille || '');
      var explicite = !/^cure|^en option|^séance/.test(nomBas) || nomBas.indexOf(fam.toLowerCase().split(' ')[0]) >= 0;
      return explicite ? i.nom : i.nom + ' (' + fam + ')';
    }).join(' + ');
    var it = items[0] || { nom: data.soinName, famille: data.soinFamily, duree: data.soinDuration };
    if (!it.nom) return '';
    return it.nom + (it.famille && it.famille !== it.nom ? ' · ' + it.famille : '') + (it.duree ? ' (' + it.duree + ')' : '');
  }

  function draw(ctx, data, opts) {
    opts = opts || {};
    var font = opts.font || '"Bricolage Grotesque", sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    if (opts.bgImage) ctx.drawImage(opts.bgImage, 0, 0, W, H);
    else { ctx.fillStyle = '#F5F1EA'; ctx.fillRect(0, 0, W, H); }
    ctx.fillStyle = INK;

    // Pour / De la part de
    if (data.recipientName) { fit(ctx, data.recipientName, RIGHT - F.pour.x, '600', font, 32, 20); ctx.fillText(data.recipientName, F.pour.x, F.pour.y); }
    if (data.buyerName) { fit(ctx, data.buyerName, RIGHT - F.dePart.x, '600', font, 32, 20); ctx.fillText(data.buyerName, F.dePart.x, F.dePart.y); }

    // Soin(s) : une ligne, sinon deux lignes plus petites
    var soin = soinsText(data);
    if (soin) {
      var maxW = RIGHT - F.soin.x, mid = (F.soin.top + F.soin.bottom) / 2;
      var s = fit(ctx, soin, maxW, '600', font, 30, 21);
      if (ctx.measureText(soin).width <= maxW) ctx.fillText(soin, F.soin.x, mid + s * 0.36);
      else {
        var sz = 20, ls;
        for (; sz >= 16; sz--) { setFont(ctx, '600', sz, font); ls = lines(ctx, soin, maxW); if (ls.length <= 2) break; }
        if (ls.length > 2) ls = [ls[0], ellipsis(ctx, ls.slice(1).join(' '), maxW)];
        ctx.fillText(ls[0], F.soin.x, mid - sz * 0.2);
        ctx.fillText(ls[1], F.soin.x, mid + sz * 1.05);
      }
    }

    // Message : jusqu'à 4 lignes, centré verticalement dans la case
    if (data.message) {
      var msg = '« ' + String(data.message).replace(/\s+/g, ' ').trim() + ' »';
      var mw = RIGHT - F.message.x, size = 27, lh, ml;
      for (; size >= 19; size -= 1) {
        setFont(ctx, '400', size, font); lh = Math.round(size * 1.25);
        ml = lines(ctx, msg, mw);
        if (ml.length * lh <= F.message.bottom - F.message.top - 16) break;
      }
      lh = Math.round(size * 1.25);
      var maxLines = Math.floor((F.message.bottom - F.message.top - 16) / lh);
      if (ml.length > maxLines) { ml = ml.slice(0, maxLines); ml[maxLines - 1] = ellipsis(ctx, ml[maxLines - 1], mw); }
      var y0 = (F.message.top + F.message.bottom) / 2 - (ml.length * lh) / 2 + size * 0.85;
      if (ml.length === 1) y0 = F.message.label; // un message court : sur la ligne de « Message : »
      ml.forEach(function (l, i) { ctx.fillText(l, F.message.x, y0 + i * lh); });
    }

    // Valable jusqu'au … et code de la carte, à droite de la même case
    var expires = data.expiresAt
      ? new Date(data.expiresAt).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Paris' })
      : '6 mois après l’achat';
    // Code à droite, puis la date dans la place qui reste
    var code = data.code || 'MYA-XXXX-XXXX';
    ctx.textAlign = 'right';
    setFont(ctx, '650', 26, font);
    ctx.fillText(code, RIGHT, F.valable.y);
    var cw = ctx.measureText(code).width;
    setFont(ctx, '400', 16, font);
    ctx.fillStyle = MUTED;
    ctx.fillText('CODE', RIGHT - cw - 10, F.valable.y - 1);
    var codeLeft = RIGHT - cw - 10 - ctx.measureText('CODE').width;
    ctx.textAlign = 'left';
    ctx.fillStyle = INK;
    fit(ctx, expires, codeLeft - 24 - F.valable.x, '600', font, 30, 20);
    ctx.fillText(expires, F.valable.x, F.valable.y);
    ctx.textAlign = 'left';
  }

  var bgCache = {};
  function loadBg(src) {
    if (!bgCache[src]) bgCache[src] = new Promise(function (ok) {
      var im = new Image();
      im.onload = function () { ok(im); };
      im.onerror = function () { ok(null); }; // sans fond : la carte reste lisible
      im.src = src;
    });
    return bgCache[src];
  }

  function render(canvas, data, opts) {
    opts = opts || {};
    var fonts = (typeof document !== 'undefined' && document.fonts && document.fonts.load)
      ? Promise.all([document.fonts.load('600 30px "Bricolage Grotesque"'), document.fonts.load('400 27px "Bricolage Grotesque"')]).catch(function () {})
      : Promise.resolve();
    return Promise.all([loadBg(opts.bg || 'assets/carte-cadeau-fond.webp'), fonts]).then(function (r) {
      if (canvas.width !== W) canvas.width = W;
      if (canvas.height !== H) canvas.height = H;
      draw(canvas.getContext('2d'), data, { bgImage: r[0], font: opts.font });
    });
  }

  return { draw: draw, render: render, W: W, H: H };
});
