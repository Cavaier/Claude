// Cheapest in-stock lab diamond per shape, converted the way the ring page (assets/as-ring.js) does it,
// in cents for each currency. Fast (about 20 s): reads one ring page per market.
// Usage: node diamond_mins.js <out.json>
const { chromium } = require('playwright');
const MARKETS = { SE:'SEK', DE:'EUR', DK:'DKK', CH:'CHF', NO:'NOK', GB:'GBP', US:'USD', CA:'CAD', AU:'AUD', NZ:'NZD' };
const SHAPES = ['Round','Princess','Cushion','Oval','Pear','Emerald','Heart','Radiant','Asscher','Marquise'];
(async () => {
  const b = await chromium.launch(); const factors = {}; let mins = null;
  const one = async c => {
    const ctx = await b.newContext({ locale: 'en-GB' }); const p = await ctx.newPage();
    for (let i = 0; ; i++) {
      await p.goto(`https://anderssonstone.com/products/solitaire-ring-1?country=${c}`, { waitUntil: 'domcontentloaded', timeout: 60000 });
      await p.waitForTimeout(3000);
      if (await p.$('script[id^="AsRingData-"]')) break;
      if (i === 3) throw new Error('ring page did not load: ' + c);
      await p.waitForTimeout(8000 * (i + 1));
    }
    const m = await p.evaluate(async () => {
      const cfg = JSON.parse(document.querySelector('script[id^="AsRingData-"]').textContent);
      const r = await (await fetch('/apps/diamond-proxy/api/currency-factor?currencyCode=' + cfg.currency + '&country=' + cfg.country)).json();
      return { currency: cfg.currency, active: Shopify.currency.active, rate: Number(Shopify.currency.rate), pf: Number(r.factor), caratsMin: cfg.caratsMin, caratsMax: cfg.caratsMax, colours: cfg.colours, clarities: cfg.clarities, labs: cfg.labsLab };
    });
    if (m.currency !== MARKETS[c] || m.active !== MARKETS[c] || !(m.rate > 0) || !(m.pf > 0)) throw new Error(c + ' unexpected market data ' + JSON.stringify(m));
    factors[m.currency] = m.rate * m.pf;
    if (c === 'DE') mins = await p.evaluate(async ({ SHAPES, m }) => {
      const out = {};
      for (const s of SHAPES) {
        const query = { labgrown: true, shapes: [s.toUpperCase()], sizes: [{ from: Number(m.caratsMin), to: Number(m.caratsMax) }], color: m.colours, clarity: m.clarities, certificate_lab: m.labs };
        const r = await fetch('/apps/diamond-proxy/api/v2/feed', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ callFrom: 'ring_builder_sws', query, offset: 0, order: { type: 'price', direction: 'ASC' }, showTarrifFreeFeeds: false }) });
        if (!r.ok) throw new Error('diamond list ' + s + ' ' + r.status);
        const l = await r.json(), d = (Array.isArray(l) ? l : []).find(x => x.topImage);   // the page skips stones without a picture
        out[s.toLowerCase()] = d ? Number(d.price) : null;
      }
      return out;
    }, { SHAPES, m });
    await ctx.close();
  };
  const todo = Object.keys(MARKETS); await Promise.all([0, 1, 2].map(async () => { while (todo.length) await one(todo.shift()); }));
  const value = { at: new Date().toISOString() };
  for (const [cur, f] of Object.entries(factors)) { value[cur] = {}; for (const [s, p] of Object.entries(mins)) if (p) value[cur][s] = Math.round(p * f * 100); }
  require('fs').writeFileSync(process.argv[2], JSON.stringify({ value, mins, factors }, null, 1)); await b.close();
})().catch(e => { console.error('FAILED', e.message); process.exit(1); });
