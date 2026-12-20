// End-to-end QC: for each market, open a ring page like a shopper, read the "From" price,
// choose the cheapest lab-grown diamond and a size, add to cart and read the cart total.
// Usage: node qc_cart.js <collect.json> <out.json> [variantsPerMarket=1] [--no-cart]
// NOTE: each add-to-cart makes the diamond app create a one-off "Completed Ring" product in Shopify.
const { chromium } = require('playwright');
const fs = require('fs');
const [cj, outPath, nArg] = process.argv.slice(2);
const N = Number(nArg) || 1, NO_CART = process.argv.includes('--no-cart');
const C = JSON.parse(fs.readFileSync(cj, 'utf8'));
const pick = (arr, n) => { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a.slice(0, n); };
const money = s => { if (!s) return null; const t = s.replace(/[^\d.,]/g, ''); // "12 515,82" / "1.079" / "1,056.69"
  const m = t.match(/^(.*?)([.,](\d{2}))?$/); let int = m[1], dec = m[3] || '00';
  if (!m[2] && /[.,]\d{3}$/.test(t)) { int = t; dec = '00'; }
  return Number(int.replace(/[.,]/g, '')) * 100 + Number(dec); };
async function step(p, fn, what) { try { await fn(); } catch (e) { throw new Error(what + ': ' + e.message.split('\n')[0]); } }
(async () => {
  const b = await chromium.launch(); const results = [];
  for (const [c, m] of Object.entries(C.markets)) {
    for (const vid of pick(Object.keys(m.variants), N)) {
      const v = m.variants[vid]; const ctx = await b.newContext({ viewport: { width: 1300, height: 1000 } }); const p = await ctx.newPage();
      const r = { market: c, currency: m.currency, variant: vid, handle: v.handle, options: v.options };
      try {
        await p.goto(`https://anderssonstone.com/products/${v.handle}?variant=${vid}&country=${c}`, { waitUntil: 'domcontentloaded', timeout: 90000 });
        await p.waitForSelector('[data-as-ring-cta]', { timeout: 60000 }); await p.waitForTimeout(7000);
        const priceSel = '.price__regular .price-item, .price-item--regular';
        r.pageFromText = (await p.textContent(priceSel)).trim(); r.pageFrom = money(r.pageFromText);
        if (!NO_CART) {
          await step(p, () => p.click('[data-as-ring-cta]'), 'open diamonds'); await p.waitForTimeout(2500);
          await step(p, () => p.click('dialog[open] [data-dtype="lab"]'), 'choose lab'); await p.waitForSelector('dialog[open] .asr-card__pick', { timeout: 30000 });
          r.diamond = await p.evaluate(() => { const b = document.querySelector('dialog[open] .asr-card__pick'); b.click(); return b.getAttribute('aria-label'); });
          await p.waitForTimeout(1500);
          await step(p, () => p.click('dialog[open] [data-act="confirm"]'), 'confirm diamond'); await p.waitForTimeout(2000);
          r.pageWithDiamondText = (await p.textContent(priceSel)).trim(); r.pageWithDiamond = money(r.pageWithDiamondText);
          await step(p, () => p.click('[data-as-ring-cta]'), 'open sizes'); await p.waitForSelector('dialog[open] [data-size]', { timeout: 30000 });
          await p.click('dialog[open] [data-size="54"]'); await p.waitForTimeout(1500);
          const conf = await p.$('dialog[open] [data-act="confirm"], dialog[open] [data-act="size-ok"]'); if (conf) { await conf.click(); await p.waitForTimeout(1500); }
          if (await p.$('dialog[open]')) { await p.evaluate(() => document.querySelectorAll('dialog[open]').forEach(d => d.close())); }
          r.ctaBeforeAdd = (await p.textContent('[data-as-ring-cta]')).trim();
          await step(p, () => p.click('[data-as-ring-cta]'), 'add to bag');
          let cart = null;
          for (let i = 0; i < 20 && !(cart && cart.item_count); i++) { await p.waitForTimeout(2000); cart = await p.evaluate(async () => (await fetch('/cart.js')).json()); }
          if (!cart || !cart.item_count) throw new Error('cart stayed empty; error text: ' + (await p.textContent('.as-ring-error').catch(() => '')));
          r.cartCurrency = cart.currency; r.cartTotal = cart.total_price;
          r.cartItem = { title: cart.items[0].product_title, handle: cart.items[0].handle, product_id: cart.items[0].product_id };
        }
        r.ok = true;
      } catch (e) { r.ok = false; r.error = e.message; await p.screenshot({ path: outPath + `.${c}.png` }).catch(() => {}); }
      results.push(r); console.error(JSON.stringify(r).slice(0, 300));
      await ctx.close();
    }
  }
  fs.writeFileSync(outPath, JSON.stringify(results, null, 1)); await b.close();
})();
