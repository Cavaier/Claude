import { config } from './config.js';
// Retail price = Nivoda price (USD) × multiplier for its bracket.
// Brackets: [upToUsd, multiplier]; first bracket whose upToUsd >= cost applies; null = no upper limit.
// PLACEHOLDER brackets until the owner's Nivoda markup table is copied in (MARKUPS_JSON).
export const DEFAULT_MARKUPS = {
  lab: [[300, 2.3], [null, 2.3]],
  natural: [[null, 1.5]],
};
export function multiplier(costUsd, lab, markups = config.markups || DEFAULT_MARKUPS) {
  const table = markups[lab ? 'lab' : 'natural'];
  for (const [upTo, m] of table) if (upTo == null || costUsd <= upTo) return m;
  return table[table.length - 1][1];
}
// Whole USD, like the old app feed price.
export function retailUsd(costCents, lab, markups) {
  const cost = costCents / 100;
  return Math.round(cost * multiplier(cost, lab, markups));
}
// Same formula the ring page uses: round(usd × rates.USD / rates.EUR) in shop currency.
export function toShopCurrency(usd, rates, shopCurrency = 'EUR') {
  return Math.round(usd * rates.USD / rates[shopCurrency]);
}
