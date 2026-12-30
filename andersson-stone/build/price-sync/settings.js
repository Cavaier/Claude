// Setting price of every ring variant in each market, exactly as the storefront serves it.
// Usage: node settings.js <handles.json> <out.json>
const { chromium } = require('playwright'); const fs = require('fs');
const MARKETS = { SE:'SEK', DE:'EUR', DK:'DKK', CH:'CHF', NO:'NOK', GB:'GBP', US:'USD', CA:'CAD', AU:'AUD', NZ:'NZD' };
const HS = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
(async () => {
  const b = await chromium.launch(); const out = {}; const todo = Object.entries(MARKETS);
  await Promise.all([0, 1, 2, 3].map(async () => { while (todo.length) {
    const [c, cur] = todo.shift(); const ctx = await b.newContext({ locale: 'en-GB' }); const p = await ctx.newPage();
    await p.goto('https://anderssonstone.com/products/solitaire-ring-1?country=' + c, { waitUntil: 'domcontentloaded', timeout: 60000 }); await p.waitForTimeout(2500);
    out[cur] = await p.evaluate(async ({ HS, cur }) => {
      if (Shopify.currency.active !== cur) throw new Error('currency ' + Shopify.currency.active + ' instead of ' + cur);
      const res = {};
      for (const h of HS) {
        let r; for (let i = 0; i < 8; i++) { r = await fetch('/products/' + h + '.js'); if (r.ok) break; await new Promise(z => setTimeout(z, 4000 * (i + 1))); }
        if (!r.ok) throw new Error(h + ' ' + r.status);
        for (const v of (await r.json()).variants) res[v.id] = [v.price, v.options[0], v.options[1], h];
        await new Promise(z => setTimeout(z, 150));
      }
      return res;
    }, { HS, cur });
    console.error(cur, Object.keys(out[cur]).length); await ctx.close();
  } }));
  fs.writeFileSync(process.argv[3], JSON.stringify(out)); await b.close();
})().catch(e => { console.error('FAILED', e.message); process.exit(1); });
