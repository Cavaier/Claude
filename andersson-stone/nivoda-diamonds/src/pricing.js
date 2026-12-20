import { config } from './config.js';
// Retail price = Nivoda price (USD) × multiplier for its bracket.
// Brackets: [upToUsd, multiplier]; first bracket whose upToUsd >= cost applies; null = no upper limit.
// Copied from Nivoda → Markups → "By price" (USD), 20 Dec 2026. Override with MARKUPS_JSON.
export const DEFAULT_MARKUPS = {
  lab: [[300, 2.30], [500, 2.10], [1000, 1.90], [2000, 1.75], [3000, 1.65], [5000, 1.55],
        [10000, 1.40], [15000, 1.28], [30000, 1.26], [100000, 1.25], [null, 1.25]],
  natural: [[300, 2.90], [500, 2.70], [1000, 2.50], [2000, 2.35], [3000, 2.25], [5000, 2.10],
            [10000, 1.85], [15000, 1.50], [30000, 1.35], [100000, 1.30], [null, 1.27]],
};
export function multiplier(costUsd, lab, markups = config.markups || DEFAULT_MARKUPS) {
  const table = markups[lab ? 'lab' : 'natural'];
  for (const [upTo, m] of table) if (upTo == null || costUsd <= upTo) return m;
  return table[table.length - 1][1];
}
// Smoothed bracket price: a straight line between the middle points of the owner's brackets, so a
// dearer stone never sells for less than a cheaper one (the raw table jumps down at each boundary,
// e.g. lab $299 -> $688 but $301 -> $632). In the middle of every bracket the price is exactly
// cost × that bracket's multiplier; near boundaries it blends. Cheapest bracket below its top end,
// and stones above 1.5 × the last boundary, use the plain multiplier.
function anchors(table) {
  const pts = []; let lo = 0;
  for (const [hi, m] of table) {
    const x = hi == null ? lo * 1.5 : (lo + hi) / 2;
    pts.push([x, x * m]); lo = hi;
  }
  return pts;
}
export function retailExact(cost, lab, markups = config.markups || DEFAULT_MARKUPS) {
  const table = markups[lab ? 'lab' : 'natural'], a = anchors(table);
  if (cost <= a[0][0]) return cost * table[0][1];
  for (let i = 1; i < a.length; i++) {
    if (cost <= a[i][0]) {
      const [x0, y0] = a[i - 1], [x1, y1] = a[i];
      return y0 + (cost - x0) * (y1 - y0) / (x1 - x0);
    }
  }
  return cost * table[table.length - 1][1];
}
// Whole USD, like the old app feed price.
export function retailUsd(costCents, lab, markups) {
  return Math.round(retailExact(costCents / 100, lab, markups));
}
// Same formula the ring page uses: round(usd × rates.USD / rates.EUR) in shop currency.
export function toShopCurrency(usd, rates, shopCurrency = 'EUR') {
  return Math.round(usd * rates.USD / rates[shopCurrency]);
}
