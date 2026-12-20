import { test } from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { retailUsd, toShopCurrency, multiplier } from '../src/pricing.js';
import { parseRates } from '../src/rates.js';

test('markup brackets', () => {
  const m = { lab: [[300, 2.3], [1000, 2.0], [null, 1.6]], natural: [[null, 1.4]] };
  assert.equal(multiplier(300, true, m), 2.3);
  assert.equal(multiplier(300.01, true, m), 2.0);
  assert.equal(multiplier(5000, true, m), 1.6);
  assert.equal(retailUsd(10000, true, m), 230);   // $100 cost
  assert.equal(retailUsd(10000, false, m), 140);
});

test('shop currency matches the ring page formula', () => {
  const rates = { USD: 1, EUR: 1.06697 };
  assert.equal(toShopCurrency(687, rates), Math.round(687 * 1 / 1.06697));
});

test('parses Shopify currencies.js', () => {
  const r = parseRates('var Currency={rates:{USD:1,EUR:1.06697,ARS:615303e-9,SEK:.094866},convert:function(){}}');
  assert.equal(r.EUR, 1.06697); assert.equal(r.SEK, 0.094866); assert.equal(r.ARS, 615303e-9);
});

test('webhook signature', async () => {
  process.env.SHOPIFY_CLIENT_SECRET = 'shh';
  const { verifyWebhook } = await import('../src/shopify.js');
  const body = Buffer.from('{"id":1}');
  const good = crypto.createHmac('sha256', 'shh').update(body).digest('base64');
  assert.equal(verifyWebhook(body, good), true);
  assert.equal(verifyWebhook(Buffer.from('{"id":2}'), good), false);
  assert.equal(verifyWebhook(body, undefined), false);
  assert.equal(verifyWebhook(body, 'short'), false);
});

test('owner brackets (Nivoda By price)', () => {
  assert.equal(multiplier(250, true), 2.30);
  assert.equal(multiplier(800, true), 1.90);
  assert.equal(multiplier(250, false), 2.90);
  assert.equal(multiplier(200000, false), 1.27);
  assert.equal(retailUsd(29900, true), 688);  // $299 lab -> $688
});
