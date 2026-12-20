/* Ring product page: shape, metal, centre diamond, ring size and add to bag (snippets/as-ring.liquid).
   Diamonds come live from the diamond app's proxy (/apps/diamond-proxy); adding to the bag follows the
   app's own Ring Studio flow (create stone, create ring, add the ring variant with the ring size), so orders
   reach the supplier's fulfilment unchanged. */
(function () {
  var PROXY = '/apps/diamond-proxy/api';
  var SHAPE_CODES = { round: 'ROUND', princess: 'PRINCESS', cushion: 'CUSHION', oval: 'OVAL', pear: 'PEAR', emerald: 'EMERALD', heart: 'HEART', radiant: 'RADIANT', asscher: 'ASSCHER', marquise: 'MARQUISE' };
  var KARATS = ['9K', '14K', '18K'];
  var COLOURS = ['Yellow', 'White', 'Rose', 'Platinum']; // same order as the earrings
  // EU size (inner circumference in mm) with the usual US and UK equivalents
  var SIZE_TABLE = { 44: ['3', 'F½'], 45: ['3½', 'G'], 46: ['3½', 'G½'], 47: ['4', 'H½'], 48: ['4½', 'I½'], 49: ['5', 'J'], 50: ['5¼', 'J½'], 51: ['5¾', 'K½'], 52: ['6', 'L½'], 53: ['6½', 'M'], 54: ['7', 'N'], 55: ['7½', 'O'], 56: ['7¾', 'P'], 57: ['8', 'P½'], 58: ['8½', 'Q½'], 59: ['8¾', 'R½'], 60: ['9', 'S'], 61: ['9½', 'T'], 62: ['10', 'T½'], 63: ['10¼', 'U½'], 64: ['10½', 'V'] };
  var COPY = '<svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><rect x="5" y="5" width="9" height="9" fill="none" stroke="currentColor"/><path d="M11 5V2H2v9h3" fill="none" stroke="currentColor"/></svg>';
  var CLOSE = '<svg class="icon" viewBox="0 0 14 14" width="14" height="14" aria-hidden="true"><path d="M1 1l12 12M13 1L1 13" stroke="currentColor" stroke-width="1" fill="none"/></svg>';
  var ARROW = function (d) { return '<svg viewBox="0 0 10 18" width="9" height="16" aria-hidden="true"><path d="' + (d < 0 ? 'M9 1L1 9l8 8' : 'M1 1l8 8-8 8') + '" fill="none" stroke="currentColor"/></svg>'; };
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function fill(s, map) { return String(s || '').replace(/\[(\w+)\]/g, function (m, k) { return map[k] != null ? map[k] : m; }); }
  function num(x) { return window.AsI18n && AsI18n.n ? AsI18n.n(x) : String(x); }
  function shapeName(s) { return window.AsI18n && AsI18n.shapeName ? AsI18n.shapeName(s) : s; }
  function postJSON(url, body) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(function (r) { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); });
  }
  function getJSON(url) { return fetch(url, { headers: { 'Content-Type': 'application/json' } }).then(function (r) { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); }); }

  // Ring size systems: EU (circumference in mm, sent with the order), US, UK, inner diameter (Sweden) and Italy/Spain (EU − 40)
  var SYS_BY_COUNTRY = { US: 'us', CA: 'us', GB: 'uk', IE: 'uk', AU: 'uk', NZ: 'uk', ZA: 'uk', SE: 'dia', IT: 'it', ES: 'it' };
  function diaMm(s) { return Math.round(s / Math.PI * 4) / 4; }
  var GUIDE_RING = '<svg class="asr-guide__img" viewBox="0 0 120 80" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1"><circle cx="60" cy="40" r="26"/><circle cx="60" cy="40" r="21"/><path d="M39 40h42" stroke-dasharray="2 2"/><path d="M39 36v8M81 36v8"/></svg>';
  var GUIDE_STRIP = '<svg class="asr-guide__img" viewBox="0 0 120 80" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1"><ellipse cx="40" cy="28" rx="14" ry="6"/><path d="M10 50h100v10H10z"/><path d="M20 50v4M30 50v4M40 50v4M50 50v4M60 50v6M70 50v4M80 50v4M90 50v4M100 50v4"/><path d="M84 30v40" stroke-dasharray="2 2"/></svg>';

  function Ring(dataEl) {
    var cfg = JSON.parse(dataEl.textContent);
    this.cfg = cfg; this.sid = cfg.section;
    // Liquid's t filter HTML-escapes its output (couldn&#39;t); decode once, the strings are escaped again where they are used
    var dec = document.createElement('textarea'), tt = {};
    Object.keys(cfg.t).forEach(function (k) { dec.innerHTML = cfg.t[k]; tt[k] = dec.value; });
    this.t = tt;
    this.col = dataEl.closest('product-info') || dataEl.parentElement;
    this.section = this.col.closest('.shopify-section') || document;
    this.shapeEl = this.col.querySelector('[data-as-ring-shape]');
    this.optsEl = this.col.querySelector('[data-as-ring-opts]');
    this.cta = this.col.querySelector('[data-as-ring-cta]');
    this.err = this.col.querySelector('.as-ring-error');
    this.dlgHost = this.col.querySelector('[data-as-ring-dialogs]');
    this.gallery = this.section.querySelector('[data-as-ring-gallery]');
    // Diamond prices come in the shop currency: shown at Shopify's exchange rate times the diamond app's currency factor
    this.rate = (window.Shopify && Shopify.currency && Number(Shopify.currency.rate)) || 1;
    this.factor = this.rate;
    this.sys = this.sysHome = SYS_BY_COUNTRY[cfg.country] || 'eu';
    this.feeds = {}; this.details = {}; this.mins = {};
    // "From" price readiness: the page shows no price until the factor and the cheapest lab diamond are known (4 s at most)
    this.minDone = {}; this.waitOver = {}; this.shown = false; this.factorDone = !cfg.currency;
    this.inBag = {}; this.settingRaw = {}; this.metaP = null; // diamond ids already in the bag (one physical stone can only be bought once)
    this.base = {}; this.baseP = {}; this.M = null; this.same = false; this.noExact = false; // see ringCents
    this.pre = (window.AsRingPre || {})[cfg.section] || null; // lookups the snippet already started
    var iShape = -1, iMetal = -1;
    cfg.optionNames.forEach(function (n, i) { var k = String(n).toLowerCase(); if (k === 'shape') iShape = i; if (k === 'metal') iMetal = i; });
    this.iShape = iShape; this.iMetal = iMetal;
    var sel = cfg.variants.filter(function (v) { return v.id === cfg.selected; })[0] || cfg.variants[0];
    var m = this.parseMetal(sel.options[iMetal]);
    this.st = { shape: iShape >= 0 ? sel.options[iShape] : null, colour: m.colour, karat: m.karat || '14K', diamond: null, pending: null, dtype: null, ct: 'all', size: null, slide: 0, view: null, offset: {} };
    this.shapes = []; this.metals = [];
    var self = this;
    cfg.variants.forEach(function (v) {
      if (iShape >= 0 && self.shapes.indexOf(v.options[iShape]) < 0) self.shapes.push(v.options[iShape]);
      if (self.metals.indexOf(v.options[iMetal]) < 0) self.metals.push(v.options[iMetal]);
    });
    this.buildDialogs();
    this.bind();
    this.render();
    this.loadFactor(); this.loadMins(); this.refreshBag();
    if (typeof subscribe === 'function' && window.PUB_SUB_EVENTS) subscribe(PUB_SUB_EVENTS.cartUpdate, function () { self.refreshBag(); }); // in parallel: the diamond list comes in the shop currency, the factor only converts it
  }

  Ring.prototype.sysName = function (sys) { sys = sys || this.sys; return sys === 'dia' ? 'Ø mm' : sys === 'it' ? (this.cfg.country === 'ES' ? 'ES' : 'IT') : sys.toUpperCase(); };
  Ring.prototype.sizeLabel = function (s, sys) {
    sys = sys || this.sys; var r = SIZE_TABLE[s] || ['', ''];
    return sys === 'us' ? r[0] : sys === 'uk' ? r[1] : sys === 'dia' ? num(diaMm(s)) : sys === 'it' ? String(s - 40) : String(s);
  };
  Ring.prototype.sizeSub = function (s, sys) { sys = sys || this.sys; return sys === 'dia' ? num(s) + ' mm' : num(s) + ' mm · Ø ' + num(diaMm(s)); };
  Ring.prototype.parseMetal = function (v) {
    var s = String(v || '');
    if (/platinum/i.test(s)) return { colour: 'Platinum', karat: null };
    var k = (s.match(/(\d+)\s*K/i) || [])[1];
    var c = /rose/i.test(s) ? 'Rose' : /yellow/i.test(s) ? 'Yellow' : 'White';
    return { colour: c, karat: k ? k + 'K' : null };
  };
  Ring.prototype.metalValue = function () {
    var st = this.st, want = st.colour === 'Platinum' ? null : st.karat, self = this;
    return this.metals.filter(function (m) { var p = self.parseMetal(m); return p.colour === st.colour && (want == null || p.karat === want); })[0];
  };
  Ring.prototype.metalLabel = function () {
    var t = this.t, st = this.st;
    if (st.colour === 'Platinum') { var raw = this.metalValue() || ''; var n = (raw.match(/\d+/) || [''])[0]; return (n ? n + ' ' : '') + t.platinum; }
    return st.karat + ' ' + t[st.colour.toLowerCase() + '_gold'];
  };
  Ring.prototype.variant = function () {
    var mv = this.metalValue(), st = this.st, iS = this.iShape, iM = this.iMetal;
    return this.cfg.variants.filter(function (v) { return v.options[iM] === mv && (iS < 0 || v.options[iS] === st.shape); })[0] || null;
  };
  Ring.prototype.money = function (amount, inShopCurrency) {
    var cents = inShopCurrency ? this.diaCents(amount) : Math.round(amount);
    return typeof formatMoney === 'function' ? formatMoney(cents, (window.theme && theme.settings && theme.settings.money_with_currency_format) || this.cfg.moneyFormat) : (cents / 100).toFixed(0);
  };
  Ring.prototype.setPrice = function () { var v = this.variant(); return v ? v.price : 0; };
  Ring.prototype.diaPrice = function (d) { return this.diaCents(d.price); };

  // ---------- Prices that match the cart ----------
  // At add to bag the diamond app creates the stone as a product in the shop currency: its list price is in
  // FEED_CURRENCY and is converted with the Currency.rates this page sends (rounded to whole units). The ring
  // product (setting + stone, shop currency) is then converted by Shopify like any product: market rate, minus
  // the included VAT in tax-exclusive markets, rounded up to whole units. Prices are worked out the same way so the
  // page, the button and the cart agree. Calibrated on the setting's own price; if that check ever fails the
  // old estimate (rate x the app's currency factor) is used instead.
  var FEED_CURRENCY = 'USD';
  var VAT_EXCL = 1 / 1.25; // Swedish VAT removed in markets that show prices without tax
  Ring.prototype.stoneShop = function (feedPrice) {
    var r = window.Currency && Currency.rates, f = Number(r && r[FEED_CURRENCY]), s = Number(r && r[this.cfg.shopCurrency]);
    return f > 0 && s > 0 ? Math.round(Number(feedPrice) * f / s) : null;
  };
  Ring.prototype.conv = function (shopAmount) { return this.same ? Math.round(shopAmount * 100) : Math.ceil(shopAmount * this.M - 1e-6) * 100; };
  Ring.prototype.exact = function () { return !this.noExact && this.M != null; };
  Ring.prototype.diaCents = function (feedPrice) {
    var st = this.exact() ? this.stoneShop(feedPrice) : null;
    return st != null ? this.conv(st) : Math.round(Number(feedPrice) * this.factor) * 100;
  };
  Ring.prototype.ringCents = function (feedPrice) {
    var v = this.variant(); if (!v) return 0;
    var b = this.base[v.id], st = this.exact() && typeof b === 'number' ? this.stoneShop(feedPrice) : null;
    return st != null ? this.conv(b + st) : v.price + Math.round(Number(feedPrice) * this.factor * 100);
  };
  Ring.prototype.calibrate = function (v, b) {
    if (this.noExact) return;
    var p = v.price, self = this;
    var ok = function (M, same) { var o = { M: M, same: same }; return self.conv.call(o, b) === p; };
    if (this.M == null) {
      if (this.cfg.currency === this.cfg.shopCurrency && ok(1, true)) { this.M = 1; this.same = true; return; }
      var c = [this.rate, this.rate * VAT_EXCL].filter(function (m) { return ok(m, false); })[0];
      if (c) { this.M = c; this.same = false; } else this.noExact = true;
    } else if (!ok(this.M, this.same)) this.noExact = true;
    if (this.noExact && window.console) console.warn('[as-ring] price check failed, showing estimated prices', v.id, b, p);
  };
  Ring.prototype.loadBase = function () {
    var v = this.variant(), self = this;
    if (!v || v.id in this.baseP) return;
    var url = PROXY + '/setting/' + v.id;
    var pre = this.pre && this.pre.setting && this.pre.vid === v.id ? this.pre.setting : null; if (pre) this.pre.setting = null;
    this.baseP[v.id] = (pre ? pre.catch(function () { return getJSON(url); }) : getJSON(url))
      .then(function (r) {
        var b = Number(r && r.data && r.data.productVariant && r.data.productVariant.price);
        if (!(b > 0) || (r.shopCurrencyCode && r.shopCurrencyCode !== self.cfg.shopCurrency)) throw new Error('setting price');
        self.base[v.id] = b; self.settingRaw[v.id] = r; self.calibrate(v, b);
      })
      .catch(function () { self.base[v.id] = false; })
      .then(function () { self.renderOpts(); self.renderPrice(); self.renderCta(); });
  };

  Ring.prototype.loadFactor = function () {
    var self = this;
    if (!this.cfg.currency) return Promise.resolve();
    var url = PROXY + '/currency-factor?currencyCode=' + encodeURIComponent(this.cfg.currency) + (this.cfg.country ? '&country=' + encodeURIComponent(this.cfg.country) : '');
    var pre = this.pre && this.pre.factor; if (pre) this.pre.factor = null;
    return (pre ? pre.catch(function () { return getJSON(url); }) : getJSON(url))
      .then(function (r) { if (r && r.factor) self.factor = self.rate * (Number(r.factor) || 1); })
      .catch(function () {})
      .then(function () { self.factorDone = true; self.renderOpts(); self.renderPrice(); });
  };

  // ---------- Diamond feed ----------
  Ring.prototype.query = function (type) {
    var c = this.cfg, st = this.st, ct = st.ct;
    var from = Number(c.caratsMin) || 0.5, to = Number(c.caratsMax) || 5;
    if (ct !== 'all') { var a = parseFloat(ct); var steps = [0.5, 1, 1.5, 2, 3, 5]; var b = steps.filter(function (x) { return x > a; })[0] || to; from = Math.max(from, a); to = Math.min(to, b - 0.01); }
    var code = SHAPE_CODES[String(st.shape || 'round').toLowerCase()] || String(st.shape || '').toUpperCase();
    return { labgrown: type === 'lab', shapes: [code], sizes: [{ from: from, to: to }], color: c.colours, clarity: c.clarities, certificate_lab: type === 'lab' ? c.labsLab : c.labsNatural };
  };
  Ring.prototype.parse = function (x) {
    var d = {}; String(x.description || '').replace(/<li>([^:<]+):\s*([^<]+)<\/li>/g, function (m, k, v) { d[k.trim()] = v.trim(); });
    var cert = x.certificate || {}, v = cert.v360 || {};
    var top = x.topImage || '';
    return {
      id: x.id, title: x.detailPageTitle || x.title, raw: x, price: Number(x.price) || 0, days: x.maxBusinessDays,
      nat: !/lab/i.test(d.Type || '') && !cert.labgrown, type: d.Type, ct: parseFloat(d.Carat || cert.carats) || 0,
      colour: d.Colour || cert.color, clarity: d.Clarity || cert.clarity, cut: d.Cut || null, polish: d.Polish, sym: d.Symmetry,
      fluo: d.Fluorescence, mm: d.Measurements, ratio: d['L/W Ratio'], table: d.Table, depth: d.Depth, lab: d.Certificate || cert.lab,
      img: top, frames: Number(v.frame_count) || 0, topIndex: Number(v.top_index) || 0, base: top.replace(/\/[^/]*$/, '')
    };
  };
  Ring.prototype.feed = function (type, more) {
    var key = type + '|' + this.st.shape + '|' + this.st.ct, self = this;
    var cache = this.feeds[key] || (this.feeds[key] = { items: [], offset: 0, done: false, p: null });
    if (cache.p) return cache.p;
    if (cache.items.length && !more) return Promise.resolve(cache);
    var body = { callFrom: 'ring_builder_sws', query: this.query(type), offset: cache.offset, order: { type: 'price', direction: 'ASC' }, showTarrifFreeFeeds: false };
    // the first lab page for the page's own shape was already requested by the snippet
    var pre = type === 'lab' && !cache.offset && this.st.ct === 'all' && this.pre && this.pre.lab && this.pre.shape === this.st.shape ? this.pre.lab : null;
    if (pre) this.pre.lab = null;
    cache.p = (pre ? pre.catch(function () { return postJSON(PROXY + '/v2/feed', body); }) : postJSON(PROXY + '/v2/feed', body))
      .then(function (list) {
        list = Array.isArray(list) ? list : [];
        list.map(self.parse.bind(self)).forEach(function (d) { if (d.img && !cache.items.some(function (x) { return x.id === d.id; })) cache.items.push(d); });
        cache.offset += list.length; cache.done = list.length < 20; cache.p = null; return cache;
      })
      .catch(function (e) { cache.p = null; throw e; });
    return cache.p;
  };
  Ring.prototype.loadMins = function () {
    var self = this, shape = this.st.shape;
    ['lab', 'nat'].forEach(function (type) {
      var key = type + '|' + shape;
      if (self.mins[key] != null) return;
      self.mins[key] = 0;
      var saved = self.st.ct; self.st.ct = 'all';
      self.feed(type).then(function (c) { if (c.items.length) self.mins[key] = c.items[0].price; }).catch(function () {})
        .then(function () { self.minDone[key] = true; self.renderOpts(); self.renderPrice(); });
      self.st.ct = saved;
    });
  };
  Ring.prototype.detail = function (d) {
    var self = this;
    if (this.details[d.id]) return this.details[d.id];
    this.details[d.id] = getJSON(PROXY + '/v2/feed/' + encodeURIComponent(d.id) + '?callFrom=ring_builder_sws&tariff_free=false')
      .then(function (full) {
        var desc = String((full && full.description) || '');
        var no = (desc.match(/Certificate Number:\s*([^<]+)/) || [])[1];
        var url = (desc.match(/Certificate PDF:.*?href="([^"]+)"/) || [])[1];
        // The link to the lab's report shows only when main product > Rings > Show View certificate link is on
        d.certNo = no ? no.trim() : ''; d.certUrl = self.cfg.certLink ? url || '' : '';
        return d;
      })
      .catch(function () { return d; });
    return this.details[d.id];
  };

  // ---------- Rendering ----------
  Ring.prototype.render = function () { this.loadBase(); this.renderGallery(); this.renderShape(); this.renderOpts(); this.renderPrice(); this.renderCta(); this.syncUrl(); this.fit(); };
  Ring.prototype.fit = function () { window.dispatchEvent(new Event('resize')); };
  Ring.prototype.syncUrl = function () {
    var v = this.variant(); if (!v || !window.history || !history.replaceState) return;
    var u = new URL(location.href); u.searchParams.set('variant', v.id); history.replaceState(history.state, '', u.toString());
  };
  Ring.prototype.slides = function () {
    var v = this.variant(), s = [];
    // Large or high-density screens get the 2880 px file (shown at about 55% of the screen width on desktop)
    var hd = (window.innerWidth * (window.devicePixelRatio || 1)) > 2000;
    if (v && v.image) s.push({ src: (hd && v.imageHd) || v.image, k: 'ring' });
    if (this.cfg.front && (!v || this.cfg.front !== v.image)) s.push({ src: (hd && this.cfg.frontHd) || this.cfg.front, k: 'ring front' });
    return s;
  };
  Ring.prototype.renderGallery = function () {
    if (!this.gallery) return;
    var s = this.slides(), st = this.st, t = this.t, g = this.gallery, self = this;
    if (st.slide >= s.length) st.slide = 0;
    var key = s.map(function (x) { return x.src; }).join('|'), cur = g.querySelector('.rg-stage:not(.is-next)');
    // Same photos (arrows): only move between them
    if (cur && cur._key === key) {
      cur.querySelectorAll('.rg-img').forEach(function (im, i) { if (i === st.slide) im.loading = 'eager'; im.classList.toggle('is-on', i === st.slide); });
      var cnt = cur.querySelector('.rg-count'); if (cnt) cnt.textContent = (st.slide + 1) + '/' + s.length;
      return;
    }
    var stage = document.createElement('div'); stage.className = 'rg-stage'; stage._key = key;
    stage.innerHTML = s.map(function (x, i) { return '<img class="rg-img ' + x.k + (i === st.slide ? ' is-on' : '') + '" src="' + esc(x.src) + '" alt="" ' + (i !== st.slide ? 'loading="lazy"' : '') + '>'; }).join('') +
      (s.length > 1 ? '<button type="button" class="rg-arrow rg-prev" data-rg="-1" aria-label="' + esc(t.previous) + '">' + ARROW(-1) + '</button><button type="button" class="rg-arrow rg-next" data-rg="1" aria-label="' + esc(t.next) + '">' + ARROW(1) + '</button>' : '') +
      '<span class="rg-count">' + (st.slide + 1) + '/' + s.length + '</span>';
    var on = stage.querySelector('.rg-img.is-on'), tok = this._gTok = (this._gTok || 0) + 1;
    this.preload();
    if (!cur || !on) { g.innerHTML = ''; g.appendChild(stage); return; }
    // The current photo stays until the new one is decoded, then the new one fades in over it: no empty stage
    g.querySelectorAll('.rg-stage.is-next').forEach(function (x) { x.remove(); });
    stage.classList.add('is-next'); g.appendChild(stage);
    var shown = false, show = function () {
      if (shown || tok !== self._gTok) return; shown = true;
      stage.classList.add('is-in');
      setTimeout(function () { if (tok !== self._gTok) return; g.querySelectorAll('.rg-stage').forEach(function (x) { if (x !== stage) x.remove(); }); stage.classList.remove('is-next', 'is-in'); }, reduceMotion ? 0 : 300);
    };
    (on.decode ? on.decode() : Promise.resolve()).then(show, show);
    setTimeout(show, 4000);
  };
  // Photos of the other metals for this shape and the other shapes in this metal load quietly, so switching is instant
  Ring.prototype.preload = function () {
    var self = this, v = this.variant(); if (!v || this._pre === v.id) return; this._pre = v.id;
    var go = function () {
      self._preImgs = self._preImgs || {};
      self.cfg.variants.forEach(function (x) {
        if (!x.image || x === v || self._preImgs[x.image]) return;
        var o = x.options, near = o[self.iMetal] === v.options[self.iMetal] || (self.iShape >= 0 && o[self.iShape] === v.options[self.iShape]);
        if (!near) return;
        var im = new Image(); im.decoding = 'async'; im.src = ((window.innerWidth * (window.devicePixelRatio || 1)) > 2000 && x.imageHd) || x.image; self._preImgs[x.image] = im;
      });
    };
    var idle = function () { if (window.requestIdleCallback) requestIdleCallback(go, { timeout: 2000 }); else setTimeout(go, 600); };
    if (document.readyState !== 'complete') window.addEventListener('load', idle, { once: true }); else idle();
  };
  Ring.prototype.renderShape = function () {
    if (!this.shapeEl) return;
    var st = this.st, cfg = this.cfg, t = this.t;
    if (this.iShape < 0 || !this.shapes.length) { this.shapeEl.hidden = true; return; }
    this.shapeEl.innerHTML = '<div class="as-lab"><span class="as-lab__name">' + esc(t.shape_label) + '</span><span class="as-lab__value">' + esc(shapeName(st.shape)) + '</span></div>' +
      '<div class="as-shapes" style="--as-shape-cols: 5;">' + this.shapes.map(function (s) {
        var on = s === st.shape, icon = cfg.icons[String(s).toLowerCase()] || cfg.icons.round;
        return '<button type="button" class="as-shape' + (on ? ' is-on' : '') + '" aria-pressed="' + on + '" data-shape="' + esc(s) + '">' + icon + '<span>' + esc(shapeName(s)) + '</span></button>';
      }).join('') + '</div>';
  };
  Ring.prototype.renderOpts = function () {
    if (!this.optsEl) return;
    var st = this.st, t = this.t, self = this;
    var colours = COLOURS.filter(function (c) { return self.metals.some(function (m) { return self.parseMetal(m).colour === c; }); });
    var karats = KARATS.filter(function (k) { return self.metals.some(function (m) { var p = self.parseMetal(m); return p.colour === st.colour && p.karat === k; }); });
    var d = st.diamond, mLab = this.mins['lab|' + st.shape], mNat = this.mins['nat|' + st.shape];
    var dCard = d
      ? '<button type="button" class="as-card is-first is-on" data-act="open"><span class="as-card__title">' + esc(num(d.ct.toFixed(2))) + ' ct ' + esc(shapeName(st.shape)) + '</span><span class="as-card__price">' + this.money(d.price, true) + '</span><span class="as-card__text">' + esc(d.nat ? t.natural : t.lab_grown) + ' · ' + esc(this.grades(d)) + ' · ' + esc(d.lab || '') + '</span><span class="as-card__change">' + esc(t.change) + '</span></button>'
      : '<button type="button" class="as-card is-first" data-act="open"><span class="as-card__title">' + esc(t.choose_diamond) + '</span><span class="as-card__price">' + esc(fill(t.carat_range, { min: num(this.cfg.caratsMin), max: num(this.cfg.caratsMax) })) + '</span><span class="as-card__text">' + (mLab && mNat ? esc(fill(t.diamond_from, { lab: this.money(mLab, true), natural: this.money(mNat, true) })) : esc(t.lab_or_natural)) + '</span></button>';
    var sz = st.size;
    var sCard = sz == null
      ? '<button type="button" class="as-card is-first" data-act="size"><span class="as-card__title">' + esc(t.choose_size) + '</span><span class="as-card__price">' + esc(this.sysName()) + '</span><span class="as-card__text">' + esc(t.size_hint) + '</span></button>'
      : '<button type="button" class="as-card is-first is-on" data-act="size"><span class="as-card__title">' + esc(fill(t.size_title, { size: this.sizeLabel(sz) })) + '</span><span class="as-card__price">' + esc(this.sysName()) + '</span><span class="as-card__text">' + esc(this.sizeSub(sz)) + '</span><span class="as-card__change">' + esc(t.change) + '</span></button>';
    this.optsEl.innerHTML =
      '<fieldset class="js product-form__input as-metal"><legend class="visually-hidden">' + esc(t.metal_label) + '</legend><div class="as-lab"><span class="as-lab__name">' + esc(t.metal_label) + '</span><span class="as-lab__value">' + esc(this.metalLabel()) + '</span></div>' +
      '<div class="as-metal__row"><div class="as-metal__colours" role="group" aria-label="' + esc(t.metal_label) + '">' + colours.map(function (c) {
        var on = c === st.colour; return '<button type="button" class="as-swatch' + (on ? ' is-on' : '') + '" aria-pressed="' + on + '" data-colour="' + c + '"><span class="as-dot as-dot--' + c.toLowerCase() + '" aria-hidden="true"></span>' + esc(t[c.toLowerCase()]) + '</button>';
      }).join('') + '</div>' +
      (st.colour !== 'Platinum' && karats.length ? '<div class="as-seg" role="group" aria-label="Karat">' + karats.map(function (k) { var on = k === st.karat; return '<button type="button" class="as-seg__item' + (on ? ' is-on' : '') + '" aria-pressed="' + on + '" data-karat="' + k + '">' + k + '</button>'; }).join('') + '</div>' : '') +
      '</div></fieldset>' +
      '<fieldset class="js product-form__input as-cards-field as-ring-card"><legend class="visually-hidden">' + esc(t.centre_diamond) + '</legend><div class="as-lab as-lab--link"><span class="as-lab__name">' + esc(t.centre_diamond) + '</span><button type="button" class="as-lab__link" data-dialog="xp">' + esc(t.lab_or_natural) + '</button></div><div class="as-cards">' + dCard + '</div></fieldset>' +
      '<fieldset class="js product-form__input as-cards-field as-ring-card"><legend class="visually-hidden">' + esc(t.ring_size) + '</legend><div class="as-lab as-lab--link"><span class="as-lab__name">' + esc(t.ring_size) + '</span><button type="button" class="as-lab__link" data-act="guide">' + esc(t.size_guide) + '</button></div><div class="as-cards">' + sCard + '</div></fieldset>';
  };
  Ring.prototype.grades = function (d) { var t = this.t; return [d.colour, d.clarity, this.val(d.cut || d.polish)].filter(Boolean).join(' · '); };
  Ring.prototype.val = function (v) {
    var t = this.t, k = String(v || '').toLowerCase().replace(/\s+/g, '_');
    var map = { excellent: 'v_excellent', ex: 'v_excellent', very_good: 'v_very_good', vg: 'v_very_good', good: 'v_good', gd: 'v_good', fair: 'v_fair', ideal: 'v_ideal', id: 'v_ideal', none: 'v_none', faint: 'v_faint', medium: 'v_medium', strong: 'v_strong', very_strong: 'v_very_strong' };
    return map[k] ? t[map[k]] : v;
  };
  Ring.prototype.renderPrice = function () {
    var sp = this.setPrice(), d = this.st.diamond, t = this.t, mLab = this.mins['lab|' + this.st.shape];
    var text = d ? this.money(this.ringCents(d.price)) : (mLab ? fill(t.from, { price: this.money(this.ringCents(mLab)) }) : this.money(sp));
    // Without a chosen diamond the price waits for the factor and the shape's cheapest lab diamond, so the
    // setting-only price never shows first. Before the first answer the price stays hidden (CSS in main-product);
    // after a shape change the previous price stays until the new one is known. 4 s at most, then the setting price.
    var v = this.variant(), mk = 'lab|' + this.st.shape, wk = mk + '|' + (v && v.id), self = this;
    var baseWait = !!v && this.base[v.id] == null && !this.noExact;
    if ((baseWait || !d) && !(wk in this.waitOver)) { this.waitOver[wk] = false; setTimeout(function () { self.waitOver[wk] = true; self.renderPrice(); self.renderCta(); }, 4000); }
    var wait = (baseWait || (!d && !(this.factorDone && this.minDone[mk]))) && !this.waitOver[wk];
    if (!(wait && this.shown)) this.section.querySelectorAll('#price-' + this.sid + ' .price-item, [data-as-over-price="' + this.sid + '"] .price-item').forEach(function (el) { if (!el.closest('s')) el.textContent = text; });
    if (!wait) this.shown = true;
    this.section.querySelectorAll('#price-' + this.sid + ', [data-as-over-price="' + this.sid + '"]').forEach(function (el) { el.toggleAttribute('data-asr-ok', self.shown); });
    var eta = this.col.querySelector('.as-eta__t');
    if (eta) eta.textContent = d ? fill(t.eta_ready, { days: d.days }) : t.eta_pending;
    // the page's own certificate card, never the small one inside the diamond pop-up
    var card = [].filter.call(this.col.querySelectorAll('.as-cert'), function (c) { return !c.closest('dialog'); })[0];
    var ct = card && card.querySelector('.as-cert__title'), cx = card && card.querySelector('.as-cert__text');
    if (ct && cx) {
      var lab = card.querySelector('.as-cert__lab');
      if (!this.certDefault) this.certDefault = [ct.textContent, cx.textContent, lab ? lab.innerHTML : '', lab ? lab.className : ''];
      if (lab) { if (d && d.lab) { lab.className = 'as-cert__lab as-cert__lab--logo'; lab.innerHTML = this.labMark(d); } else { lab.className = this.certDefault[3]; lab.innerHTML = this.certDefault[2]; } }
      if (d && d.certNo) { ct.textContent = fill(t.certificate, { lab: d.lab }) + ' ' + d.certNo; cx.innerHTML = d.certUrl ? '<a class="asr-link" href="' + esc(d.certUrl) + '" target="_blank" rel="noopener noreferrer">' + esc(t.view_certificate) + '</a> · ' + esc(t.cert_default) : esc(t.cert_default); }
      // lab known before its number arrives (detail call still loading): name the right lab straight away
      else if (d && d.lab) { ct.textContent = fill(t.certificate, { lab: d.lab }); cx.textContent = t.cert_default; this.loadCert(d); }
      else { ct.textContent = this.certDefault[0]; cx.textContent = t.cert_default; }
    }
  };
  Ring.prototype.step = function () { return !this.st.diamond ? 'diamond' : this.st.size == null ? 'size' : 'done'; };
  // ---------- Bag ----------
  Ring.prototype.refreshBag = function () {
    var self = this;
    return getJSON((window.routes && routes.cart_url ? routes.cart_url : '/cart') + '.js').then(function (c) {
      self.cartTotal = c.total_price || 0;
      var m = {}; (c.items || []).forEach(function (it) { var id = it.properties && it.properties._stone_id; if (id) m[id] = true; });
      self.inBag = m; self.renderCta(); return m;
    }).catch(function () { return self.inBag; });
  };
  Ring.prototype.openBag = function () {
    var cart = document.querySelector('cart-drawer');
    if (cart && typeof cart.open === 'function') { if (cart.classList.contains('is-empty')) cart.classList.remove('is-empty'); cart.open(this.cta); }
    else location.href = (window.routes && routes.cart_url) || '/cart';
  };
  Ring.prototype.renderCta = function () {
    var s = this.step(), t = this.t, sp = this.setPrice(), d = this.st.diamond;
    if (s === 'done' && d && this.inBag[d.id] && !this.busy) { this.cta.innerHTML = '<span>' + esc(t.in_bag) + '</span>'; return; }
    this.cta.innerHTML = '<span>' + esc(s === 'diamond' ? t.choose_diamond : s === 'size' ? t.cta_size : t.cta_add) + ' </span>' + (s === 'done' ? '<span class="buttonPrice">— ' + this.money(this.ringCents(d.price)) + '</span>' : '');
  };

  // ---------- Dialogs ----------
  Ring.prototype.buildDialogs = function () {
    var t = this.t, sid = this.sid;
    this.dlgHost.innerHTML =
      '<dialog class="as-sz as-pdp as-szc asr-dlg asr-dia" id="AsRingDia-' + sid + '" aria-labelledby="AsRingDiaT-' + sid + '"><div class="as-sz__box">' +
      '<button type="button" class="as-sz__close" data-close aria-label="' + esc(t.close) + '">' + CLOSE + '</button>' +
      '<p class="sub-heading as-sz__eyebrow">' + esc(t.centre_diamond) + '</p><h2 class="as-sz__title h4" id="AsRingDiaT-' + sid + '">' + esc(t.choose_diamond) + '</h2>' +
      '<p class="as-sz__intro" data-intro></p><div data-body></div><div class="asr-foot" data-foot></div></div></dialog>' +
      '<dialog class="as-sz as-pdp as-szc asr-dlg asr-size" id="AsRingSize-' + sid + '" aria-labelledby="AsRingSizeT-' + sid + '"><div class="as-sz__box">' +
      '<button type="button" class="as-sz__close" data-close aria-label="' + esc(t.close) + '">' + CLOSE + '</button>' +
      '<p class="sub-heading as-sz__eyebrow">' + esc(t.ring_size) + '</p><h2 class="as-sz__title h4" id="AsRingSizeT-' + sid + '">' + esc(t.choose_size) + '</h2>' +
      '<div class="asr-szhead"><p class="as-sz__intro">' + esc(t.size_pick_intro) + ' <button type="button" class="as-lab__link" data-act="howto">' + esc(t.size_how) + '</button></p><div class="as-seg asr-sys" role="group" aria-label="' + esc(t.sys_label) + '" data-sys></div></div>' +
      '<div class="as-szc__grid asr-sizes" data-sizes></div>' +
      '<section class="asr-guide" data-guide aria-labelledby="AsRingGuideT-' + sid + '"><h3 class="asr-guide__t h5" id="AsRingGuideT-' + sid + '">' + esc(t.guide_title) + '</h3><ol class="asr-guide__steps">' +
      '<li>' + GUIDE_RING + '<div><p class="asr-guide__h"><span class="asr-guide__n">1</span>' + esc(t.guide_m1_t) + '</p><p class="asr-guide__x">' + esc(t.guide_m1_x) + '</p></div></li>' +
      '<li>' + GUIDE_STRIP + '<div><p class="asr-guide__h"><span class="asr-guide__n">2</span>' + esc(t.guide_m2_t) + '</p><p class="asr-guide__x">' + esc(t.guide_m2_x) + '</p></div></li></ol>' +
      '<p class="asr-guide__tip">' + esc(t.guide_tip) + '</p></section></div></dialog>' +
      '<dialog class="as-sz as-pdp as-cmp asr-dlg asr-small" id="AsRingXp-' + sid + '" aria-labelledby="AsRingXpT-' + sid + '"><div class="as-sz__box">' +
      '<button type="button" class="as-sz__close" data-close aria-label="' + esc(t.close) + '">' + CLOSE + '</button>' +
      '<div data-xp></div></div></dialog>';
    this.dDia = this.dlgHost.querySelector('.asr-dia'); this.dSize = this.dlgHost.querySelector('.asr-size'); this.dXp = this.dlgHost.querySelector('.asr-small');
    // Lab-grown or natural: reuse the theme's own comparison pop-up content when the page has it
    var tpl = this.col.querySelector('template[data-as-ring-xp]'), cmp = document.querySelector('dialog.as-cmp:not(.asr-dlg) .as-sz__box');
    var xp = this.dXp.querySelector('[data-xp]');
    if (tpl) xp.appendChild(tpl.content.cloneNode(true));
    else if (cmp) { var c = cmp.cloneNode(true); var cl = c.querySelector('.as-sz__close'); if (cl) cl.remove(); xp.innerHTML = c.innerHTML; }
    else xp.innerHTML = '<h2 class="as-sz__title h4" id="AsRingXpT-' + sid + '">' + esc(t.lab_or_natural) + '</h2><p class="as-sz__intro">' + esc(t.both_real) + '</p>';
  };
  Ring.prototype.openXp = function () {
    var row = this.dXp.querySelector('[data-xp-price]'), sp = this.setPrice(), t = this.t;
    var mLab = this.mins['lab|' + this.st.shape], mNat = this.mins['nat|' + this.st.shape];
    if (row) {
      row.hidden = !(mLab && mNat);
      if (mLab && mNat) {
        row.querySelector('[data-xp-lab]').textContent = fill(t.from, { price: this.money(this.ringCents(mLab)) });
        row.querySelector('[data-xp-nat]').textContent = fill(t.from, { price: this.money(this.ringCents(mNat)) });
      }
    }
    this.dXp.showModal();
  };
  // Add to bag needs the setting's metafields from the app: asked for once, as soon as the customer starts choosing
  Ring.prototype.metaReq = function () {
    var self = this;
    return this.metaP || (this.metaP = postJSON(PROXY + '/setting-metafields', { gid: this.cfg.productGid, language: this.cfg.locale, country: this.cfg.country })
      .catch(function (e) { self.metaP = null; throw e; }));
  };
  Ring.prototype.openDia = function () {
    this.metaReq().catch(function () {});
    var st = this.st, t = this.t;
    st.pending = st.diamond; st.view = null;
    if (st.diamond) st.dtype = st.diamond.nat ? 'nat' : 'lab';
    var shp = shapeName(st.shape); if (this.cfg.locale !== 'de') shp = String(shp).toLowerCase();
    this.dDia.querySelector('[data-intro]').textContent = fill(t.dialog_intro, { shape: shp });
    this.renderDia();
    if (!this.dDia.open) { this.dDia.showModal(); var cl = this.dDia.querySelector('[data-close]'); if (cl) cl.focus({ preventScroll: true }); }
  };
  Ring.prototype.labMark = function (d) {
    var src = this.cfg.logos[d.lab];
    return src ? '<img src="' + esc(src) + '" alt="' + esc(d.lab) + '" loading="lazy">' : '<span class="asr-labtxt">' + esc(d.lab || '') + '</span>';
  };
  Ring.prototype.certLine = function (d) {
    var t = this.t;
    return '<span class="asr-ccert" data-cert="' + esc(d.id) + '">' + this.labMark(d) + '<span class="asr-ccert__t">' + esc(d.certNo || '') + (d.certNo ? '<button type="button" class="asr-copy" data-copy="' + esc(d.certNo) + '" aria-label="' + esc(t.copy) + '">' + COPY + '</button>' : '') + '</span></span>';
  };
  Ring.prototype.card = function (d) {
    var t = this.t, st = this.st, on = st.pending && st.pending.id === d.id, shp = shapeName(st.shape);
    return '<div class="as-szc__i asr-card' + (on ? ' is-on' : '') + '" data-card="' + esc(d.id) + '">' +
      '<button type="button" class="asr-card__pick" data-dia="' + esc(d.id) + '" aria-label="' + esc(fill(t.dia_alt, { carat: num(d.ct.toFixed(2)), shape: shp })) + ', ' + this.money(d.price, true) + '"></button>' +
      '<span class="as-szc__fig asr-fig">' + this.figure(d) + '<span class="asr-tag">' + esc(d.nat ? t.natural : t.lab_grown) + '</span></span>' +
      '<span class="as-szc__l">' + esc(num(d.ct.toFixed(2))) + ' ct</span><span class="as-szc__e">' + esc(this.grades(d)) + '</span>' +
      '<span class="asr-price">' + this.money(d.price, true) + ' <small>' + esc(t.diamond_only) + '</small></span>' +
      this.certLine(d) +
      '<span class="asr-links"><a class="as-lab__link asr-certlink" data-certlink="' + esc(d.id) + '" href="' + esc(d.certUrl || '#') + '" target="_blank" rel="noopener noreferrer"' + (d.certUrl ? '' : ' hidden') + '>' + esc(t.view_certificate) + '</a><button type="button" class="as-lab__link asr-more" data-view="' + esc(d.id) + '">' + esc(t.details) + '</button></span>' +
      '<span class="as-szc__mark">' + esc(t.selected) + '</span></div>';
  };
  Ring.prototype.figure = function (d, big) {
    return '<img class="asr-fig__img" crossorigin="anonymous" src="' + esc(d.img) + '" alt="" loading="lazy"' + (d.frames && this.cfg.spin ? ' data-spin="' + esc(d.id) + '"' : '') + '>' + (d.frames && this.cfg.spin ? '<span class="asr-360" aria-hidden="true">360°</span>' : '');
  };
  Ring.prototype.renderDia = function () {
    var st = this.st, t = this.t, self = this, body = this.dDia.querySelector('[data-body]');
    this.stopSpins();
    if (st.view) { body.innerHTML = this.detailHTML(st.view); this.foot(); this.watch(); return; }
    if (!st.dtype) {
      var mLab = this.mins['lab|' + st.shape], mNat = this.mins['nat|' + st.shape];
      body.innerHTML = '<p class="asr-choose__q">' + esc(t.type_prompt) + '</p><div class="asr-choose">' +
        '<button type="button" class="asr-type" data-dtype="lab"><span class="sub-heading as-sz__eyebrow">' + esc(t.lab_grown) + '</span><span class="asr-type__t">' + esc(t.lab_title) + '</span><span class="asr-type__x">' + esc(t.lab_text) + '</span>' + '<span class="asr-type__foot">' + (mLab ? '<span class="asr-type__p">' + esc(fill(t.from, { price: this.money(mLab, true) })) + '</span>' : '') + '<span class="btn btn-primary asr-type__cta"><span>' + esc(t.see_lab) + '</span>' + ' <svg class="asr-type__arrow" width="14" height="10" viewBox="0 0 14 10" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.2"><path d="M0 5h12.5M8.5 1l4 4-4 4"/></svg>' + '</span></span></button>' +
        '<button type="button" class="asr-type" data-dtype="nat"><span class="sub-heading as-sz__eyebrow">' + esc(t.natural) + '</span><span class="asr-type__t">' + esc(t.nat_title) + '</span><span class="asr-type__x">' + esc(t.nat_text) + '</span>' + '<span class="asr-type__foot">' + (mNat ? '<span class="asr-type__p">' + esc(fill(t.from, { price: this.money(mNat, true) })) + '</span>' : '') + '<span class="btn btn-primary asr-type__cta"><span>' + esc(t.see_nat) + '</span>' + ' <svg class="asr-type__arrow" width="14" height="10" viewBox="0 0 14 10" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.2"><path d="M0 5h12.5M8.5 1l4 4-4 4"/></svg>' + '</span></span></button>' +
        '</div><p class="asr-choose__n">' + esc(t.both_real) + ' <button type="button" class="as-lab__link" data-dialog="xp">' + esc(t.compare_link) + '</button></p>';
      this.foot(); return;
    }
    var steps = [0.5, 1, 1.5, 2, 3].filter(function (x) { return x >= Math.floor((Number(self.cfg.caratsMin) || 0.5) * 2) / 2 && x < (Number(self.cfg.caratsMax) || 5); });
    var filters = '<div class="asr-filters"><div class="as-seg" role="group" aria-label="' + esc(t.lab_or_natural) + '"><button type="button" class="as-seg__item' + (st.dtype === 'lab' ? ' is-on' : '') + '" data-dtype="lab">' + esc(t.lab_grown) + '</button><button type="button" class="as-seg__item' + (st.dtype === 'nat' ? ' is-on' : '') + '" data-dtype="nat">' + esc(t.natural) + '</button></div>' +
      '<div class="as-seg" role="group" aria-label="ct"><button type="button" class="as-seg__item' + (st.ct === 'all' ? ' is-on' : '') + '" data-ct="all">' + esc(t.all) + '</button>' + steps.map(function (s) { return '<button type="button" class="as-seg__item' + (st.ct === String(s) ? ' is-on' : '') + '" data-ct="' + s + '">' + esc(num(s)) + ' ct</button>'; }).join('') + '</div>' +
      '<span class="asr-count" data-count></span></div>';
    body.innerHTML = filters + '<div class="as-szc__grid asr-grid' + (this.cfg.colsMobile >= 3 ? ' asr-grid--compact' : '') + '" style="--asr-cols-m: ' + (this.cfg.colsMobile || 2) + '" data-grid><p class="asr-empty">' + esc(t.loading) + '</p></div><div class="asr-more-wrap" data-morewrap hidden><p class="asr-more-note" data-morenote hidden>' + esc(t.loading) + '</p><button type="button" class="btn btn-outline asr-loadmore" data-act="more" hidden>' + esc(t.load_more) + '</button></div>';
    this.foot();
    var type = st.dtype, key = st.shape + st.ct + type;
    this.feed(type).then(function (c) { if (st.dtype === type && st.shape + st.ct + st.dtype === key && !st.view) self.fillGrid(c); })
      .catch(function () { var g = body.querySelector('[data-grid]'); if (g) g.innerHTML = '<p class="asr-empty">' + esc(t.load_error) + '</p>'; });
  };
  Ring.prototype.fillGrid = function (c) {
    var body = this.dDia.querySelector('[data-body]'), grid = body.querySelector('[data-grid]'), t = this.t, self = this;
    if (!grid) return;
    grid.innerHTML = c.items.length ? c.items.map(function (d) { return self.card(d); }).join('') : '<p class="asr-empty">' + esc(t.empty) + '</p>';
    var cnt = body.querySelector('[data-count]'); if (cnt) cnt.textContent = fill(t.count, { count: c.items.length + (c.done ? '' : '+') });
    this.watch();
    this.moreState(); this.prefetch();
  };
  // ---------- Endless list ----------
  // The next 20 diamonds load in the background as soon as a batch is shown; they are added to the grid while the
  // customer is still well above the end (about two screens), and the batches after that keep loading so two
  // batches (40 diamonds) are always ready in reserve, even on a fast fling on a phone. Nobody waits.
  var BUFFER = 40;
  Ring.prototype.gridKey = function () { return this.st.dtype + '|' + this.st.shape + '|' + this.st.ct; };
  Ring.prototype.gridCache = function () { return this.feeds[this.gridKey()]; };
  Ring.prototype.scroller = function () {
    var box = this.dDia.querySelector('.as-sz__box');
    return box && /(auto|scroll)/.test(getComputedStyle(box).overflowY) && box.scrollHeight > box.clientHeight + 1 ? box : this.dDia;
  };
  Ring.prototype.nearEnd = function () {
    var grid = this.dDia.querySelector('[data-grid]'); if (!grid || !this.dDia.open) return false;
    var sc = this.scroller(), gr = grid.getBoundingClientRect(), sr = sc.getBoundingClientRect();
    return gr.bottom - sr.bottom < Math.max(1600, sr.height * 2.5);
  };
  Ring.prototype.moreState = function (failed) {
    var mw = this.dDia.querySelector('[data-morewrap]'), c = this.gridCache(); if (!mw || !c) return;
    var grid = this.dDia.querySelector('[data-grid]'), shown = grid ? grid.querySelectorAll('.asr-card').length : 0;
    var more = !c.done || c.items.length > shown;
    mw.hidden = !more || !shown;
    mw.querySelector('[data-morenote]').hidden = !!failed || !c.p || !this.nearEnd();
    mw.querySelector('[data-act="more"]').hidden = !failed;
    var cnt = this.dDia.querySelector('[data-count]'); if (cnt) cnt.textContent = fill(this.t.count, { count: c.items.length + (c.done ? '' : '+') });
  };
  Ring.prototype.appendMore = function () {
    var grid = this.dDia.querySelector('[data-grid]'), c = this.gridCache(), self = this;
    if (!grid || !c || this.st.view) return;
    var shown = grid.querySelectorAll('.asr-card').length;
    if (c.items.length > shown && shown) {
      grid.insertAdjacentHTML('beforeend', c.items.slice(shown).map(function (d) { return self.card(d); }).join(''));
      this.watch();
    }
    this.moreState(); this.prefetch();
  };
  Ring.prototype.prefetch = function () {
    var key = this.gridKey(), c = this.feeds[key], self = this;
    if (!c || c.done || c.p) return;
    var grid = this.dDia.querySelector('[data-grid]'), shown = grid ? grid.querySelectorAll('.asr-card').length : 0;
    if (c.items.length - shown >= BUFFER) return;
    this.feed(this.st.dtype, true).then(function () {
      if (self.gridKey() !== key || self.st.view) return;
      if (self.nearEnd()) self.appendMore(); else { self.moreState(); self.prefetch(); }
    }).catch(function () { if (self.gridKey() === key) self.moreState(true); });
    this.moreState();
  };
  Ring.prototype.detailHTML = function (d) {
    var t = this.t, st = this.st, self = this, shp = shapeName(st.shape);
    var row = function (k, v) { return v ? '<tr><th scope="row">' + esc(k) + '</th><td>' + v + '</td></tr>' : ''; };
    var scale = function (key) {
      var v, items, k, note;
      if (key === 'colour') { v = d.colour; k = t.s_colour; items = ['D', 'E', 'F', 'G', 'H', 'I', 'J', 'K']; note = /^[DEF]$/.test(v) ? t.n_colourless : /^[GHIJ]$/.test(v) ? t.n_near : t.n_faint; }
      else if (key === 'clarity') { v = d.clarity; k = t.s_clarity; items = ['FL', 'IF', 'VVS1', 'VVS2', 'VS1', 'VS2', 'SI1', 'SI2']; note = /^(FL|IF)$/.test(v) ? t.n_fl : /^VVS/.test(v) ? t.n_vvs : /^VS/.test(v) ? t.n_vs : t.n_si; }
      else if (d.cut) { v = self.val(d.cut); k = t.s_cut; items = [t.v_ideal, t.v_excellent, t.v_very_good, t.v_good]; note = /excellent|ideal|^ex$|^id$/i.test(d.cut) ? t.n_cut_top : /very|vg/i.test(d.cut) ? t.n_cut_vg : t.n_cut_good; }
      else { v = self.val(d.polish); k = t.s_polish; items = [t.v_excellent, t.v_very_good, t.v_good]; note = /excellent|^ex$/i.test(d.polish || '') ? t.n_polish_ex : t.n_polish_other; }
      if (!v) return '';
      return '<div class="asr-scale"><p class="sub-heading as-sz__eyebrow">' + esc(k) + '</p><p class="asr-scale__v">' + esc(v) + '</p><div class="as-seg asr-scale__seg" aria-hidden="true">' + items.map(function (i) { return '<span class="as-seg__item' + (i === v ? ' is-on' : '') + '">' + esc(i) + '</span>'; }).join('') + '</div><p class="asr-scale__n">' + esc(note) + '</p></div>';
    };
    var ring = this.money(this.ringCents(d.price));
    return '<button type="button" class="as-lab__link asr-back" data-act="back">← ' + esc(t.back) + '</button>' +
      '<div class="asr-detail"><div class="asr-detail__fig asr-fig">' + this.figure(d, true) + '<span class="asr-tag">' + esc(d.nat ? t.natural : t.lab_grown) + '</span></div>' +
      '<div class="asr-detail__info"><p class="sub-heading as-sz__eyebrow">' + esc(d.nat ? t.detail_nat : t.detail_lab) + '</p><h3 class="h4 asr-detail__t">' + esc(num(d.ct.toFixed(2))) + ' ct ' + esc(shp) + '</h3>' +
      '<p class="asr-detail__p">' + this.money(d.price, true) + '<span>' + esc(fill(t.ring_with, { ring: ring })) + '</span></p>' +
      '<div class="as-cert asr-cert"><div class="as-cert__lab as-cert__lab--logo">' + this.labMark(d) + '</div><div><span class="as-cert__title">' + esc(fill(t.certified, { lab: d.lab })) + '</span>' +
      '<span class="as-cert__text">' + this.certLine(d) + '<a class="asr-link" data-certlink="' + esc(d.id) + '" href="' + esc(d.certUrl || '#') + '" target="_blank" rel="noopener noreferrer"' + (d.certUrl ? '' : ' hidden') + '>' + esc(t.view_certificate) + '</a></span></div></div>' +
      '<table class="as-specs asr-specs"><tbody>' + row(t.s_type, esc(d.nat ? t.detail_nat : t.detail_lab)) + row(t.s_shape, esc(shp)) + row(t.s_carat, esc(num(d.ct.toFixed(2)))) + row(t.s_colour, esc(d.colour)) + row(t.s_clarity, esc(d.clarity)) +
      row(t.s_cut, esc(this.val(d.cut))) + row(t.s_polish, esc(this.val(d.polish))) + row(t.s_symmetry, esc(this.val(d.sym))) + row(t.s_fluorescence, esc(this.val(d.fluo))) + row(t.s_measurements, esc(num(d.mm || ''))) + row(t.s_ratio, esc(num(d.ratio || ''))) +
      row(t.s_table, esc(num(d.table || ''))) + row(t.s_depth, esc(num(d.depth || ''))) + row(t.s_certificate, esc(d.lab)) + '<tr data-certrow' + (d.certNo ? '' : ' hidden') + '><th scope="row">' + esc(t.s_cert_number) + '</th><td data-certno>' + esc(d.certNo || '') + '</td></tr>' +
      row(t.s_ready, esc(fill(t.ready_days, { days: d.days }))) + '</tbody></table></div></div>' +
      '<div class="asr-about"><h3 class="h5 asr-about__t">' + esc(t.about) + '</h3><div class="asr-about__grid">' + scale('colour') + scale('clarity') + scale('cut') + '</div></div>';
  };
  Ring.prototype.foot = function () {
    var st = this.st, p = st.pending, t = this.t, el = this.dDia.querySelector('[data-foot]');
    this.dDia.querySelectorAll('.asr-card').forEach(function (c) { var on = !!(p && c.getAttribute('data-card') === p.id); c.classList.toggle('is-on', on); });
    el.hidden = !st.dtype && !st.view;
    if (!p) { el.innerHTML = '<p class="asr-hint">' + esc(t.foot_hint) + '</p>'; return; }
    var shp = shapeName(st.shape);
    el.innerHTML = '<div class="as-cert asr-cert asr-cert--foot"><div class="as-cert__lab as-cert__lab--logo">' + this.labMark(p) + '</div><div><span class="as-cert__title">' + esc(num(p.ct.toFixed(2))) + ' ct ' + esc(shp) + ' · ' + esc(this.grades(p)) + '</span>' +
      '<span class="as-cert__text">' + this.certLine(p) + '<a class="asr-link" data-certlink="' + esc(p.id) + '" href="' + esc(p.certUrl || '#') + '" target="_blank" rel="noopener noreferrer"' + (p.certUrl ? '' : ' hidden') + '>' + esc(t.view_certificate) + '</a></span>' +
      '<span class="as-cert__text asr-foot__more"><button type="button" class="as-lab__link" data-view="' + esc(p.id) + '">' + esc(t.details) + '</button></span>' +
      '<span class="as-cert__text asr-cert__p">' + esc(fill(t.foot_prices, { diamond: this.money(p.price, true), ring: this.money(this.ringCents(p.price)) })) + '</span></div></div>' +
      '<button type="button" class="product-form__submit btn btn-primary" data-act="confirm"><span>' + esc(t.select_diamond) + '</span> <span class="buttonPrice">— ' + this.money(p.price, true) + '</span></button>';
    this.loadCert(p);
  };
  // Certificate numbers come from each stone's detail call: loaded for cards as they come into view
  Ring.prototype.loadCert = function (d) {
    var self = this;
    if (d.certNo !== undefined && d.certUrl !== undefined) return this.applyCert(d);
    this.detail(d).then(function () { self.applyCert(d); });
  };
  Ring.prototype.applyCert = function (d) {
    var t = this.t, self = this;
    this.dDia.querySelectorAll('[data-cert="' + d.id + '"]').forEach(function (el) { el.outerHTML = self.certLine(d); });
    this.dDia.querySelectorAll('[data-certlink="' + d.id + '"]').forEach(function (a) { if (d.certUrl) { a.href = d.certUrl; a.hidden = false; } });
    // the chosen diamond's number arrived after it was picked: refresh the certificate card on the page
    if (this.st.diamond && this.st.diamond.id === d.id && d.certNo) this.renderPrice();
    this.dDia.querySelectorAll('[data-certno]').forEach(function (td) { if (self.st.view && self.st.view.id === d.id && d.certNo) { td.textContent = d.certNo; td.parentElement.hidden = false; } });
  };
  // 360 view: the stone's own video frames, played while the card is on screen
  Ring.prototype.watch = function () {
    var self = this;
    if (this.io) this.io.disconnect();
    this.io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        var card = e.target, id = card.getAttribute('data-card') || card.getAttribute('data-detail');
        var d = self.find(id); if (!d) return;
        if (e.isIntersecting) self.loadCert(d);
      });
    }, { root: this.dDia, threshold: 0.25 });
    this.dDia.querySelectorAll('.asr-card, .asr-detail').forEach(function (c) {
      if (c.classList.contains('asr-detail') && self.st.view) c.setAttribute('data-detail', self.st.view.id);
      self.io.observe(c);
    });
  };
  // ---------- 360° by hand ----------
  // Nothing turns on its own: a diamond turns while the customer handles it (drag sideways on touch, move the
  // mouse across it on desktop). Its frames load when it is first touched or hovered.
  Ring.prototype.turnFrames = function (fig, d) {
    if (fig._turn) return fig._turn;
    var n = Math.min(48, d.frames), self = this, imgs = [], loaded = 0;
    var tr = fig._turn = { imgs: imgs, n: n, k: 0 };
    // spread-out order (every 8th frame first, then halves): a rough turn works at once, then it gets smooth
    var order = [], seen = {};
    [8, 4, 2, 1].forEach(function (st) { for (var q = 0; q < n; q += st) if (!seen[q]) { seen[q] = 1; order.push(q); } });
    for (var i = 0; i < n; i++) imgs.push(null);
    order.forEach(function (i) {
      var im = new Image(); im.crossOrigin = 'anonymous';
      im.onload = im.onerror = function () { if (++loaded === n && fig._m) { self.frameTurn(fig, imgs); self.turnTo(fig, tr.k); } };
      im.src = d.base + '/' + ((d.topIndex + Math.round(i * d.frames / n)) % d.frames) + '.webp';
      imgs[i] = im;
    });
    return tr;
  };
  Ring.prototype.turnTo = function (fig, k) {
    var tr = fig._turn; if (!tr) return;
    k = ((k % tr.n) + tr.n) % tr.n;
    for (var o = 0; o < tr.n; o++) {
      var im = tr.imgs[(k + (o % 2 ? (o + 1) / 2 : -o / 2) + tr.n) % tr.n];
      if (im && im.complete && im.naturalWidth) { tr.k = k; if (fig._m) this.paint(fig, im); else fig.querySelector('.asr-fig__img').src = im.src; return; }
    }
  };
  Ring.prototype.bindTurn = function () {
    var self = this, dlg = this.dDia, g = null;
    var figOf = function (e) {
      var host = e.target.closest('.asr-card, .asr-detail__fig'); if (!host || !dlg.contains(host)) return null;
      var fig = host.classList.contains('asr-fig') ? host : host.querySelector('.asr-fig'), img = fig && fig.querySelector('img[data-spin]');
      if (!img) return null;
      // on cards, only the photo area turns the stone
      var r = fig.getBoundingClientRect(); if (e.clientY < r.top || e.clientY > r.bottom || e.clientX < r.left || e.clientX > r.right) return null;
      var d = self.find(img.getAttribute('data-spin')); return d && d.frames && d.base ? { fig: fig, d: d, r: r, card: host } : null;
    };
    dlg.addEventListener('dragstart', function (e) { if (e.target.closest && e.target.closest('.asr-fig')) e.preventDefault(); });
    dlg.addEventListener('pointerdown', function (e) {
      var f = figOf(e); if (!f) return;
      if (e.pointerType === 'mouse') e.preventDefault();
      var tr = self.turnFrames(f.fig, f.d);
      g = { f: f, x: e.clientX, y: e.clientY, k: tr.k, id: e.pointerId, moved: false, mouse: e.pointerType === 'mouse' };
    });
    dlg.addEventListener('pointermove', function (e) {
      if (g && g.id === e.pointerId) {
        var dx = e.clientX - g.x;
        if (!g.moved && Math.abs(dx) > 4 && Math.abs(dx) >= Math.abs(e.clientY - g.y) * 0.8) g.moved = true;
        // the stone follows the finger; one full turn per width and a half of the photo
        if (g.moved) self.turnTo(g.f.fig, g.k - Math.round(dx / (g.f.r.width * 1.5) * g.f.fig._turn.n));
        return;
      }
      if (e.pointerType !== 'mouse') return;
      // desktop: the stone follows the mouse across the photo
      var f = figOf(e); if (!f) return;
      var tr = self.turnFrames(f.fig, f.d);
      self.turnTo(f.fig, Math.round((f.r.right - e.clientX) / f.r.width * tr.n));
    });
    // Touch on a photo: the browser does not scroll there (touch-action: none); the first few pixels decide.
    // Mostly sideways turns the diamond and the page stays still; up or down scrolls the list from here,
    // with a glide after a flick, so swiping over photos still scrolls naturally.
    var lock = null, glide = 0;
    var scrollerOf = function (el) {
      for (; el && el !== dlg.parentElement; el = el.parentElement) { var cs = getComputedStyle(el); if (/(auto|scroll)/.test(cs.overflowY) && el.scrollHeight > el.clientHeight + 1) return el; }
      return dlg;
    };
    dlg.addEventListener('touchstart', function (e) {
      cancelAnimationFrame(glide);
      var t0 = e.touches[0], f = e.touches.length === 1 ? figOf({ target: e.target, clientX: t0.clientX, clientY: t0.clientY }) : null;
      lock = f ? { x: t0.clientX, y: t0.clientY, ly: t0.clientY, lt: e.timeStamp, v: 0, dir: null, card: f.card, sc: scrollerOf(f.fig) } : null;
    }, { passive: true });
    dlg.addEventListener('touchmove', function (e) {
      if (!lock) return;
      var t0 = e.touches[0], ax = Math.abs(t0.clientX - lock.x), ay = Math.abs(t0.clientY - lock.y);
      if (!lock.dir && ax + ay > 4) lock.dir = ax >= ay * 0.8 ? 'x' : 'y';
      if (lock.dir === 'y') {
        var dy = t0.clientY - lock.ly, dt = Math.max(1, e.timeStamp - lock.lt);
        lock.sc.scrollTop -= dy; lock.v = 0.6 * lock.v + 0.4 * (dy / dt); lock.ly = t0.clientY; lock.lt = e.timeStamp;
      }
      if (e.cancelable) e.preventDefault();
    }, { passive: false });
    var unlock = function () {
      if (!lock) return;
      if (lock.dir) lock.card._dragged = Date.now();
      if (lock.dir === 'y' && Math.abs(lock.v) > 0.05) {
        var sc = lock.sc, v = lock.v * 16;
        var step = function () { sc.scrollTop -= v; v *= 0.95; if (Math.abs(v) > 0.4) glide = requestAnimationFrame(step); };
        glide = requestAnimationFrame(step);
      }
      lock = null;
    };
    dlg.addEventListener('touchend', unlock, { passive: true }); dlg.addEventListener('touchcancel', unlock, { passive: true });
    var end = function (e) { if (g && g.id === e.pointerId) { if (g.moved) g.f.card._dragged = Date.now(); g = null; } };
    dlg.addEventListener('pointerup', end); dlg.addEventListener('pointercancel', end);
    // a drag is not a tap: it does not pick the diamond
    dlg.addEventListener('click', function (e) { var c = e.target.closest('.asr-card'); if (c && c._dragged && Date.now() - c._dragged < 400) { e.stopPropagation(); e.preventDefault(); } }, true);
  };
  Ring.prototype.stopSpins = function () { if (this.io) this.io.disconnect(); };
  Ring.prototype.find = function (id) {
    for (var k in this.feeds) { var f = this.feeds[k].items.filter(function (x) { return x.id === id; })[0]; if (f) return f; }
    return this.st.diamond && this.st.diamond.id === id ? this.st.diamond : null;
  };
  Ring.prototype.renderSizes = function () {
    var self = this, c = this.cfg, st = this.st, html = '';
    for (var s = c.sizeMin; s <= c.sizeMax; s++) {
      if (!SIZE_TABLE[s]) continue;
      var on = st.size === s;
      html += '<button type="button" class="as-szc__i' + (on ? ' is-on' : '') + '" data-size="' + s + '" aria-pressed="' + on + '"><span class="as-szc__l">' + esc(self.sizeLabel(s)) + '</span><span class="as-szc__e">' + esc(self.sizeSub(s)) + '</span>' + (on ? '<span class="as-szc__mark">' + esc(self.t.selected) + '</span>' : '') + '</button>';
    }
    this.dSize.querySelector('[data-sizes]').innerHTML = html;
    var systems = [this.sysHome]; ['eu', 'us', 'uk'].forEach(function (x) { if (systems.indexOf(x) < 0) systems.push(x); });
    this.dSize.querySelector('[data-sys]').innerHTML = systems.map(function (x) { var on = x === self.sys; return '<button type="button" class="as-seg__item' + (on ? ' is-on' : '') + '" aria-pressed="' + on + '" data-sys="' + x + '">' + esc(self.sysName(x)) + '</button>'; }).join('');
  };

  // ---------- Add to bag (the diamond app's ring flow) ----------
  Ring.prototype.orderMoney = function (amount) {
    var fmt = this.cfg.moneyFormatCur || '{{amount}}';
    var n = Math.round(Number(amount)).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 });
    var key = (/{{\s*(\w+)\s*}}/.exec(fmt) || [])[1];
    return key ? fmt.replace('{{' + key + '}}', n).replace(/{{\s*\w+\s*}}/, n) : n;
  };
  // The bag opens the moment Add to bag is pressed, with a "Preparing your ring" line; the diamond app then builds
  // the ring (a few seconds) and the bag's own render replaces that line with the real one
  Ring.prototype.showPrep = function (drawer, v, d, size) {
    var inner = drawer && typeof drawer.open === 'function' && drawer.querySelector('.drawer__inner'), head = inner && inner.querySelector('.drawer__header');
    if (!head) return null;
    var old = inner.querySelector('[data-asr-prep]'); if (old) old.parentNode.removeChild(old);
    var t = this.t, img = v.image || this.cfg.front, el = document.createElement('div');
    el.className = 'asr-prep'; el.setAttribute('data-asr-prep', ''); el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite');
    el.innerHTML = (img ? '<img class="asr-prep__img" src="' + esc(img) + '" alt="" width="90" height="90">' : '') +
      '<div class="asr-prep__body"><p class="asr-prep__title">' + esc(this.cfg.title) + '</p>' +
      '<p class="asr-prep__meta">' + esc(this.metalLabel()) + ' · ' + esc(d.title) + ' · ' + esc(this.sizeLabel(size)) + ' (' + esc(this.sysName()) + ')</p>' +
      '<p class="asr-prep__state"><span class="asr-prep__spin" aria-hidden="true"></span><span>' + esc(t.preparing) + '</span></p></div>' +
      '<p class="asr-prep__price">' + this.money(this.ringCents(d.price)) + '</p>';
    // same side spacing as the bag's own lines, so nothing shifts when the real line replaces this one
    var form = inner.querySelector('#CartDrawer-Form'), fs = form && getComputedStyle(form);
    if (fs) { el.style.paddingLeft = fs.paddingLeft; el.style.paddingRight = fs.paddingRight; el.style.paddingTop = fs.paddingTop; }
    head.parentNode.insertBefore(el, head.nextSibling);
    // the bag's footer (estimated total, checkout, payment icons) shows as usual: new total, checkout disabled until
    // the ring is really in the bag; all of it is redrawn by the bag's own render, or restored if the add fails
    var tv = inner.querySelector('.totals__total-value'), co = inner.querySelector('#CartDrawer-Checkout');
    el._restore = { empty: drawer.classList.contains('is-empty'), tv: tv, tvText: tv && tv.textContent, co: co, coDis: co && co.disabled };
    if (tv) { var cur = /[A-Z]{3}\s*$/.test(tv.textContent) ? ' ' + this.cfg.currency : ''; tv.textContent = this.money((this.cartTotal || 0) + this.ringCents(d.price)) + cur; }
    if (co) co.disabled = true;
    drawer.classList.remove('is-empty');
    drawer.classList.add('asr-preparing');
    drawer.open(this.cta);
    return el;
  };
  Ring.prototype.prepFailed = function (drawer, prep) {
    if (!prep) return;
    prep.classList.add('is-error');
    var st = prep.querySelector('.asr-prep__state'); if (st) st.textContent = this.t.add_error;
    setTimeout(function () {
      var r = prep._restore || {};
      if (prep.parentNode) prep.parentNode.removeChild(prep);
      if (r.tv) r.tv.textContent = r.tvText; if (r.co) r.co.disabled = r.coDis;
      if (drawer) { drawer.classList.remove('asr-preparing'); if (r.empty) drawer.classList.add('is-empty'); }
    }, 6000);
  };
  Ring.prototype.add = function () {
    var self = this, t = this.t, st = this.st, v = this.variant(), d = st.diamond, size = st.size;
    if (!v || !d || size == null || this.busy) return;
    // The chosen diamond is already in the bag: show the bag instead of building a second ring with the same stone
    // (checked against the live cart, in case it was removed in the meantime)
    if (this.inBag[d.id]) { this.refreshBag().then(function (m) { if (m[d.id]) self.openBag(); else self.add(); }); return; }
    this.busy = true; this.err.hidden = true;
    this.cta.setAttribute('aria-disabled', 'true'); this.cta.classList.add('is-adding'); // not the theme's .loading: that hides the text and expects a spinner this button doesn't have
    this.cta.querySelector('span').textContent = t.adding + ' ';
    var region = 'Europe', ringSize = Number(size).toFixed(2);
    var setting;
    var drawer = document.querySelector('cart-drawer'), prep = this.showPrep(drawer, v, d, size);
    Promise.all([
      this.metaReq(),
      this.settingRaw[v.id] ? Promise.resolve(this.settingRaw[v.id]) : getJSON(PROXY + '/setting/' + v.id)
    ]).then(function (r) {
      var g = r[0] && r[0].data && r[0].data.product, m = r[1] && r[1].data && r[1].data.productVariant;
      if (!g || !m) throw new Error('setting');
      setting = {
        id: m.id, sku: m.sku, image: (m.image && m.image.url) || (g.images && g.images.edges[0] && g.images.edges[0].node.url), title: g.title, handle: g.handle,
        price: m.price, variant: m.title, variantSelectedOptions: m.selectedOptions,
        shapes: m.metafield && m.metafield.reference && m.metafield.reference.handle ? SHAPE_CODES[m.metafield.reference.handle] || m.metafield.reference.handle.toUpperCase() : (g.supportedShapes && g.supportedShapes.value),
        caratsMin: (g.caratsMin && g.caratsMin.value) || self.cfg.caratsMin, caratsMax: (g.caratsMax && g.caratsMax.value) || self.cfg.caratsMax,
        shopCurrencyCode: r[1].shopCurrencyCode, productId: self.cfg.productId
      };
      return postJSON(PROXY + '/diamond', { is_set_in_jewellery_mount: false, product_id: d.id, rates: (window.Currency && Currency.rates) || {}, tags: (d.raw && d.raw.tags) || [] });
    }).then(function (stone) {
      var s = {}; for (var k in setting) s[k] = setting[k];
      s.price = self.orderMoney(setting.price); s.ringSizeRegion = region; s.ringSize = ringSize;
      var stoneOut = {}; for (var j in stone) stoneOut[j] = stone[j]; stoneOut.stoneViewId = d.id;
      return postJSON(PROXY + '/ring', { setting: s, stone: stoneOut });
    }).then(function (ring) {
      if (!ring || !ring.ringVariantId) throw new Error('ring');
      var props = { '_Ring Size Region': region, '_Ring Size': ringSize, '_detail_page_url': location.pathname + location.search, '_as_item': String(v.id), '_stone_id': String(d.id) };
      props[t.prop_region] = region; props[t.prop_size] = ringSize; props[t.prop_setting] = setting.title; props[t.prop_variant] = setting.variant; props[t.prop_diamond] = d.title;
      var cart = document.querySelector('cart-drawer') || document.querySelector('cart-notification');
      var body = { items: [{ id: ring.ringVariantId, quantity: 1, properties: props }] };
      if (cart && cart.getSectionsToRender) { body.sections = cart.getSectionsToRender().map(function (s) { return s.section || s.id; }); body.sections_url = location.pathname; }
      return fetch((window.routes && routes.cart_add_url ? routes.cart_add_url : '/cart/add') + '.js', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok || j.status) throw new Error(j.description || 'cart'); return { j: j, cart: cart }; }); });
    }).then(function (res) {
      // Tell Meta which catalog ring was added (the cart line itself is the diamond app's one-off product)
      if (window.AsMeta) {
        var it = res.j && res.j.items && res.j.items[0], ev = { content_ids: [String(v.id)], content_type: 'product', num_items: 1 };
        if (it && it.final_line_price != null) { ev.value = it.final_line_price / 100; ev.currency = self.cfg.currency; }
        AsMeta.custom('RingAddToCart', ev);
      }
      self.inBag[d.id] = true;
      if (typeof publish === 'function' && window.PUB_SUB_EVENTS) publish(PUB_SUB_EVENTS.cartUpdate, { source: 'as-ring', cartData: res.j });
      if (res.cart && res.cart.renderContents && res.j.sections) { if (res.cart.classList.contains('is-empty')) res.cart.classList.remove('is-empty'); res.cart.classList.remove('asr-preparing'); res.cart.renderContents(res.j); }
      else location.href = (window.routes && routes.cart_url) || '/cart';
    }).catch(function (e) {
      console.error('[as-ring] add to bag', e);
      self.prepFailed(drawer, prep);
      self.err.textContent = t.add_error; self.err.hidden = false;
    }).then(function () {
      self.busy = false; self.cta.removeAttribute('aria-disabled'); self.cta.classList.remove('is-adding'); self.renderCta();
    });
  };

  // ---------- Events ----------
  Ring.prototype.bind = function () {
    var self = this, st = this.st;
    this.col.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b || !self.col.contains(b)) return;
      var d = b.dataset;
      if (b === self.cta) { var s = self.step(); if (s === 'diamond') self.openDia(); else if (s === 'size') self.openSize(); else self.add(); return; }
      if (b.closest('dialog')) return;
      if (d.shape != null) { if (st.shape !== d.shape) { st.shape = d.shape; st.diamond = null; st.pending = null; st.slide = 0; self.loadMins(); } }
      else if (d.colour) { st.colour = d.colour; if (d.colour !== 'Platinum' && !self.metalValue()) { var p = self.metals.map(self.parseMetal.bind(self)).filter(function (m) { return m.colour === d.colour; })[0]; if (p) st.karat = p.karat; } st.slide = 0; }
      else if (d.karat) st.karat = d.karat;
      else if (d.act === 'open') { self.openDia(); return; }
      else if (d.act === 'size') { self.openSize(); return; }
      else if (d.act === 'guide') { self.openSize(true); return; }
      else if (d.dialog === 'xp') { self.openXp(); return; }
      else return;
      self.render();
    });
    if (this.gallery) this.gallery.addEventListener('click', function (e) {
      var b = e.target.closest('[data-rg]'); if (!b) return;
      var n = self.slides().length; st.slide = (st.slide + Number(b.getAttribute('data-rg')) + n) % n; self.renderGallery();
    });
    this.dlgHost.addEventListener('click', function (e) {
      var dlg = e.target.closest('dialog');
      if (e.target.tagName === 'DIALOG') { e.target.close(); return; }
      var a = e.target.closest('a[data-certlink]'); if (a && a.getAttribute('href') === '#') { e.preventDefault(); return; }
      // the photo sits above the card's pick button (so it can own touch gestures): a tap on it picks the diamond
      var pf = e.target.closest('.asr-card .asr-fig');
      var b = e.target.closest('button') || (pf && pf.closest('.asr-card').querySelector('.asr-card__pick')); if (!b) return;
      var d = b.dataset;
      if ('close' in d) { dlg.close(); return; }
      if (d.copy) {
        var done = function () { b.innerHTML = '✓'; setTimeout(function () { b.innerHTML = COPY; }, 1500); };
        try { navigator.clipboard.writeText(d.copy).then(done, done); } catch (err) { done(); }
        return;
      }
      if (d.dialog === 'xp') { self.openXp(); return; }
      if (dlg === self.dSize && d.sys) { self.sys = d.sys; self.renderSizes(); self.renderOpts(); return; }
      if (dlg === self.dSize && d.act === 'howto') { self.dSize.querySelector('[data-guide]').scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' }); return; }
      if (dlg === self.dSize && d.size) { st.size = Number(d.size); self.renderSizes(); setTimeout(function () { self.dSize.close(); self.render(); }, 220); return; }
      if (dlg !== self.dDia) return;
      if (d.dia) { st.pending = self.find(d.dia); self.foot(); return; }
      if (d.view) { st.view = self.find(d.view); st.pending = st.view; self.dDia.querySelector('.as-sz__box').scrollTop = 0; self.dDia.scrollTop = 0; }
      else if (d.act === 'back') st.view = null;
      else if (d.act === 'more') { self.prefetch(); return; }
      else if (d.act === 'confirm') { st.diamond = st.pending; self.dDia.close(); self.render(); return; }
      else if (d.ct) st.ct = d.ct;
      else if (d.dtype) { st.dtype = d.dtype; st.ct = 'all'; }
      else return;
      self.renderDia();
    });
    this.dDia.addEventListener('close', function () { self.stopSpins(); });
    this.bindTurn();
    var moreTick = 0;
    this.dDia.addEventListener('scroll', function () { if (moreTick) return; moreTick = requestAnimationFrame(function () { moreTick = 0; if (!st.view && self.nearEnd()) self.appendMore(); }); }, true);
    [this.dDia, this.dSize, this.dXp].forEach(function (d) {
      new MutationObserver(function () { document.documentElement.classList.toggle('as-sz-open', !!document.querySelector('dialog.asr-dlg[open]')); }).observe(d, { attributes: true, attributeFilter: ['open'] });
    });
    // Diamond photos: framed and centred once loaded (see Diamond photo framing)
    this.dDia.addEventListener('load', function (e) { if (e.target.classList && e.target.classList.contains('asr-fig__img')) self.frame(e.target); }, true);
    var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { if (!self.dDia.open) return; self.dDia.querySelectorAll('.asr-fig.is-framed').forEach(function (f) { self.paint(f, f._last); }); }, 150); });
  };
  // ---------- Diamond photo framing ----------
  // Diamond suppliers film on their own backdrops, some with black letterbox bars, each at its own zoom and
  // position. Each photo is measured once: the bars are dropped, the stone is found (not its holder), and it is
  // drawn centred at the same size in every tile, with the photo's edges fading into its own backdrop colour.
  var FEATHER = 0.09;
  function lum(p) { return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]; }
  Ring.prototype.measure = function (im) {
    var W = 96, H = Math.max(16, Math.round(W * im.naturalHeight / im.naturalWidth));
    var c = document.createElement('canvas'); c.width = W; c.height = H;
    var x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, W, H);
    var px = x.getImageData(0, 0, W, H).data; // throws without CORS: the plain photo stays
    var at = function (cx, cy) { var i = (cy * W + cx) * 4; return [px[i], px[i + 1], px[i + 2]]; };
    var dark = function (a0, a1, fixed, horiz) { var sum = 0, max = 0, n = 0; for (var t = a0; t <= a1; t++) { var l = lum(horiz ? at(t, fixed) : at(fixed, t)); sum += l; if (l > max) max = l; n++; } return sum / n < 22 && max < 70; };
    var y0 = 0, y1 = H - 1, x0 = 0, x1 = W - 1;
    while (y0 < H / 3 && dark(0, W - 1, y0, true)) y0++;
    while (y1 > H * 2 / 3 && dark(0, W - 1, y1, true)) y1--;
    while (x0 < W / 3 && dark(y0, y1, x0, false)) x0++;
    while (x1 > W * 2 / 3 && dark(y0, y1, x1, false)) x1--;
    if (y0 > 0) y0 += 1; if (y1 < H - 1) y1 -= 1; if (x0 > 0) x0 += 1; if (x1 < W - 1) x1 -= 1;
    // backdrop: median of the top edge and the upper sides of the picture
    var samp = [], y, i;
    for (i = x0; i <= x1; i++) { samp.push(at(i, y0)); samp.push(at(i, y0 + 1)); }
    for (y = y0; y <= y0 + (y1 - y0) * 0.6; y++) { samp.push(at(x0, y)); samp.push(at(x1, y)); }
    var med = function (k) { var a = samp.map(function (p) { return p[k]; }).sort(function (u, v) { return u - v; }); return a[a.length >> 1]; };
    var bg = [med(0), med(1), med(2)], lb = lum(bg);
    var bb = this.stone(at, x0, x1, y0, y1, bg, lb);
    if (!bb) return null;
    return { v: [x0 / W, y0 / H, (x1 + 1) / W, (y1 + 1) / H], b: [bb[0] / W, bb[1] / H, (bb[2] + 1) / W, (bb[3] + 1) / H], bg: bg, W: W, H: H };
  };
  // Bounding box of the stone: pixels clearly off the backdrop, holder (dark, low in the picture) left out, specks ignored
  Ring.prototype.stone = function (at, x0, x1, y0, y1, bg, lb) {
    var rows = {}, cols = {}, y, i, low = y0 + (y1 - y0) * 0.78;
    for (y = y0; y <= y1; y++) for (i = x0; i <= x1; i++) {
      var p = at(i, y), d = Math.abs(p[0] - bg[0]) + Math.abs(p[1] - bg[1]) + Math.abs(p[2] - bg[2]);
      if (d < 42) continue;
      if (y > low && lum(p) < lb - 45) continue;
      rows[y] = (rows[y] || 0) + 1; cols[i] = (cols[i] || 0) + 1;
    }
    var ys = Object.keys(rows).filter(function (k) { return rows[k] >= 2; }).map(Number), xs = Object.keys(cols).filter(function (k) { return cols[k] >= 2; }).map(Number);
    if (ys.length < 3 || xs.length < 3) return null;
    return [Math.min.apply(null, xs), Math.min.apply(null, ys), Math.max.apply(null, xs), Math.max.apply(null, ys)];
  };
  Ring.prototype.frameTurn = function (fig, imgs) {
    var m = fig._m, self = this, b = m.b.slice();
    [0, 1, 2, 3, 4, 5, 6, 7].forEach(function (q) {
      var im = imgs[Math.floor(q * imgs.length / 8)]; if (!im || !im.naturalWidth) return;
      try { var r = self.measure(im); if (r) { b[0] = Math.min(b[0], r.b[0]); b[1] = Math.min(b[1], r.b[1]); b[2] = Math.max(b[2], r.b[2]); b[3] = Math.max(b[3], r.b[3]); } } catch (e) {}
    });
    m.b = b;
  };
  Ring.prototype.frame = function (img) {
    var fig = img.parentElement; if (!fig || fig._m || fig._nofit) return;
    try { var m = this.measure(img); if (!m) { fig._nofit = true; return; } fig._m = m; this.paint(fig, img); }
    catch (err) { fig._nofit = true; }
  };
  Ring.prototype.paint = function (fig, im) {
    var m = fig._m, T = fig.clientWidth; if (!m || !im || !im.naturalWidth || !T) return;
    fig._last = im;
    var cv = fig._cv;
    if (!cv) { cv = fig._cv = document.createElement('canvas'); cv.className = 'asr-fig__cv'; cv.setAttribute('aria-hidden', 'true'); fig.insertBefore(cv, fig.firstChild); fig.classList.add('is-framed'); }
    var S = Math.round(T * Math.min(2, window.devicePixelRatio || 1));
    if (cv.width !== S) { cv.width = S; cv.height = S; }
    var iw = im.naturalWidth, ih = im.naturalHeight, b = m.b, v = m.v;
    var bw = (b[2] - b[0]) * iw, bh = (b[3] - b[1]) * ih, cx = (b[0] + b[2]) / 2 * iw, cy = (b[1] + b[3]) / 2 * ih;
    var k = Math.min(S * ((this.cfg.fit || 68) / 100) / Math.max(bw, bh, 1), S * 1.6 / Math.min(iw, ih));
    var sx = v[0] * iw, sy = v[1] * ih, sw = (v[2] - v[0]) * iw, sh = (v[3] - v[1]) * ih;
    var dx = S / 2 + (sx - cx) * k, dy = S / 2 + (sy - cy) * k, dw = sw * k, dh = sh * k;
    var bg = 'rgb(' + m.bg.join(',') + ')';
    var o = fig._o || (fig._o = document.createElement('canvas'));
    if (o.width !== S) { o.width = S; o.height = S; }
    var oc = o.getContext('2d');
    oc.globalCompositeOperation = 'source-over'; oc.clearRect(0, 0, S, S);
    oc.drawImage(im, sx, sy, sw, sh, dx, dy, dw, dh);
    // fade every picture edge that falls inside the tile into the backdrop colour
    var f = S * FEATHER; oc.globalCompositeOperation = 'destination-out';
    var fade = function (x0, y0, x1, y1, rx, ry, rw, rh) { var g = oc.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); oc.fillStyle = g; oc.fillRect(rx, ry, rw, rh); };
    if (dx > 0) fade(dx, 0, dx + f, 0, dx, 0, f, S);
    if (dx + dw < S) fade(dx + dw, 0, dx + dw - f, 0, dx + dw - f, 0, f, S);
    if (dy > 0) fade(0, dy, 0, dy + f, 0, dy, S, f);
    if (dy + dh < S) fade(0, dy + dh, 0, dy + dh - f, 0, dy + dh - f, S, f);
    var ctx = cv.getContext('2d');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, S, S); ctx.drawImage(o, 0, 0);
  };
  Ring.prototype.openSize = function (guide) {
    this.metaReq().catch(function () {});
    this.renderSizes(); this.dSize.showModal();
    // From the Size guide link the guide comes first; from the size card or button the sizes do
    var g = this.dSize.querySelector('[data-guide]'), grid = this.dSize.querySelector('[data-sizes]'), head = this.dSize.querySelector('.asr-szhead');
    if (guide) head.parentNode.insertBefore(g, head); else grid.parentNode.insertBefore(g, grid.nextSibling);
    g.classList.toggle('is-first', !!guide);
    this.dSize.querySelector('.as-sz__box').scrollTop = 0; this.dSize.scrollTop = 0;
  };

  function init() {
    document.querySelectorAll('script[id^="AsRingData-"]').forEach(function (el) { if (!el._ring) el._ring = new Ring(el); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  document.addEventListener('shopify:section:load', init);
})();
