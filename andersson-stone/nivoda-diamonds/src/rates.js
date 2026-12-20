// Exchange rates: the same file the storefront uses (window.Currency.rates), so page and cart agree.
const URL = 'https://cdn.shopify.com/s/javascripts/currencies.js';
let cache = { at: 0, rates: null };
export function parseRates(js) {
  const m = js.match(/rates:\s*\{([^}]*)\}/);
  if (!m) throw new Error('rates not found');
  const rates = {};
  for (const part of m[1].split(',')) {
    const [k, v] = part.split(':');
    if (k && v) rates[k.trim()] = Number(v);
  }
  if (!rates.USD || !rates.EUR) throw new Error('USD/EUR missing');
  return rates;
}
export async function getRates() {
  if (cache.rates && Date.now() - cache.at < 10 * 60 * 1000) return cache.rates;
  try {
    const r = await fetch(URL);
    cache = { at: Date.now(), rates: parseRates(await r.text()) };
  } catch (e) {
    if (!cache.rates) throw e; // keep last good rates if refresh fails
  }
  return cache.rates;
}
