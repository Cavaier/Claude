// All settings come from environment variables (Railway → service → Variables).
const env = process.env;
const NIVODA_URLS = {
  staging: 'https://intg-customer-staging.nivodaapi.net/api/diamonds',
  production: 'https://integrations.nivoda.net/api/diamonds',
};
export const config = {
  port: Number(env.PORT || 3000),
  nivoda: {
    env: env.NIVODA_ENV === 'production' ? 'production' : 'staging',
    get url() { return NIVODA_URLS[this.env]; },
    username: env.NIVODA_USERNAME || '',
    password: env.NIVODA_PASSWORD || '',
    // Delivery address for every order (the Hong Kong office). Required in production.
    destinationId: env.NIVODA_DESTINATION_ID || '',
    // Orders are only placed when this is "true".
    orderingEnabled: env.NIVODA_ORDERING_ENABLED === 'true',
    // 'hold' (default): paid orders put the stone on hold for the owner to review and buy on the supplier portal.
    // 'buy': paid orders buy the stone directly, delivered to destinationId (Hong Kong office).
    orderMode: env.NIVODA_ORDER_MODE === 'buy' ? 'buy' : 'hold',
  },
  shopify: {
    shop: env.SHOPIFY_SHOP || 'tdngxf-ev.myshopify.com',
    // Only for tests (a fake Shopify); normally https://<shop>.
    get baseUrl() { return env.SHOPIFY_BASE_URL || `https://${this.shop}`; },
    apiVersion: env.SHOPIFY_API_VERSION || '2025-07',
    get clientId() { return env.SHOPIFY_CLIENT_ID || ''; },
    get clientSecret() { return env.SHOPIFY_CLIENT_SECRET || ''; },
    shopCurrency: env.SHOP_CURRENCY || 'EUR',
    get configured() { return !!(this.clientId && this.clientSecret); },
  },
  // Retail markup brackets on Nivoda's USD price (see src/pricing.js). JSON, optional.
  markups: env.MARKUPS_JSON ? JSON.parse(env.MARKUPS_JSON) : null,
  allowedOrigins: (env.ALLOWED_ORIGINS || 'https://anderssonstone.com,https://www.anderssonstone.com,https://tdngxf-ev.myshopify.com')
    .split(',').map(s => s.trim()).filter(Boolean),
  adminKey: env.ADMIN_KEY || '',
  alertWebhookUrl: env.ALERT_WEBHOOK_URL || '',
};
