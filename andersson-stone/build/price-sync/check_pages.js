// Opens live ring pages in Sweden and Germany: the hidden price must equal the price shoppers see (0.3% allowed). Exit 1 if not.
const { chromium } = require('playwright');
const P = [['SE','/sv','solitaire-ring-1'],['SE','/sv','three-stone-with-pave-band'],['SE','/sv','the-emerald-twist-pave-ring'],['DE','/de','solitaire-ring-1'],['DE','/de','solitaire-ring-3'],['DE','/de','trilogy-oval']];
const num = s => { const t = (s || '').replace(/[^\d.,]/g, ''), m = t.match(/^(.*?)[.,](\d{2})$/); return m ? +m[1].replace(/\D/g, '') + m[2] / 100 : +t.replace(/\D/g, ''); };
(async () => { const b = await chromium.launch(); let bad = 0; const todo = P.slice();
  await Promise.all([0, 1, 2].map(async () => { while (todo.length) { const [c, l, h] = todo.shift(); const x = await b.newContext(), p = await x.newPage();
    try { await p.goto(`https://anderssonstone.com${l}/products/${h}?country=${c}`, { waitUntil: 'domcontentloaded', timeout: 60000 }); await p.waitForTimeout(9000);
      const r = await p.evaluate(() => { const id = String(JSON.parse(document.querySelector('script[id^="AsRingData-"]').textContent).selected);
        const j = [...document.querySelectorAll('script[type="application/ld+json"]')].map(e => { try { return JSON.parse(e.textContent); } catch (e) { return {}; } }).find(x => x['@type'] === 'ProductGroup');
        return { vis: document.querySelector('.price-item--regular').textContent.trim(), hid: +j.hasVariant.find(v => v['@id'].includes(id)).offers.price }; });
      const ok = Math.abs(num(r.vis) - r.hid) <= r.hid * 0.003; if (!ok) bad++; console.log(ok ? 'OK' : 'MISMATCH', c, h, r.vis, r.hid);
    } catch (e) { bad++; console.log('ERROR', c, h, e.message.split('\n')[0]); } await x.close(); } }));
  await b.close(); process.exit(bad ? 1 : 0); })();
