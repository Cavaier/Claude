import { config } from './config.js';
export function log(level, msg, extra = {}) {
  console.log(JSON.stringify({ t: new Date().toISOString(), level, msg, ...extra }));
}
// Something needs a human: log loudly and, if configured, post to a Slack/Discord-style webhook.
export async function alert(msg, extra = {}) {
  log('alert', msg, extra);
  if (!config.alertWebhookUrl) return;
  try {
    const text = `Andersson Stone diamonds: ${msg}\n${JSON.stringify(extra)}`;
    await fetch(config.alertWebhookUrl, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, content: text }),
    });
  } catch (e) { log('error', 'alert webhook failed', { error: String(e) }); }
}
