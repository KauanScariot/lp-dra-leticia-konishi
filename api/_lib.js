// Utilitários compartilhados das funções /api (Vercel, Node 18+). Sem dependências.
const crypto = require('crypto');

const DB_URL = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
const DB_TOKEN = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;

async function redis(cmd) {
  if (!DB_URL || !DB_TOKEN) throw new Error('DB_NOT_CONFIGURED');
  const r = await fetch(DB_URL, {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + DB_TOKEN, 'Content-Type': 'application/json' },
    body: JSON.stringify(cmd.map(String)),
  });
  const j = await r.json();
  if (j.error) throw new Error(j.error);
  return j.result;
}

function body(req) {
  let b = req.body;
  if (typeof b === 'string') { try { b = JSON.parse(b); } catch (e) { b = {}; } }
  return b && typeof b === 'object' ? b : {};
}

function clean(s, n) {
  return typeof s === 'string' ? s.replace(/[\u0000-\u001f<>]/g, ' ').trim().slice(0, n) : '';
}

function ip(req) {
  return String(req.headers['x-forwarded-for'] || '').split(',')[0].trim() || 'local';
}

const hasDB = () => !!(DB_URL && DB_TOKEN);

async function allow(key, limit, seconds) {
  if (!hasDB()) return true;
  const k = 'rl:' + key;
  const n = await redis(['INCR', k]);
  if (n === 1) await redis(['EXPIRE', k, seconds]);
  return n <= limit;
}

// ---------- login do painel ----------
const ADMIN_USER = (process.env.ADMIN_USER || 'alavancahof').toLowerCase();
const ADMIN_PASS = process.env.ADMIN_PASS || 'Ezequias123';
const SECRET = process.env.ADMIN_SECRET ||
  crypto.createHash('sha256').update('lk-admin|' + ADMIN_PASS + '|' + (DB_TOKEN || '')).digest('hex');

function safeEq(a, b) {
  const x = Buffer.from(String(a)), y = Buffer.from(String(b));
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}
function checkLogin(user, pass) {
  return safeEq(String(user || '').trim().toLowerCase(), ADMIN_USER) & safeEq(String(pass || ''), ADMIN_PASS);
}
function sign(data) {
  const p = Buffer.from(JSON.stringify(data)).toString('base64url');
  return p + '.' + crypto.createHmac('sha256', SECRET).update(p).digest('base64url');
}
function verify(token) {
  const [p, s] = String(token || '').split('.');
  if (!p || !s) return null;
  if (!safeEq(s, crypto.createHmac('sha256', SECRET).update(p).digest('base64url'))) return null;
  try { const d = JSON.parse(Buffer.from(p, 'base64url').toString()); return d.exp > Date.now() ? d : null; }
  catch (e) { return null; }
}
function authed(req) {
  const h = String(req.headers.authorization || '');
  return verify(h.startsWith('Bearer ') ? h.slice(7) : '');
}

// ---------- notificação no WhatsApp ----------
// Opção A (grátis): CallMeBot -> CALLMEBOT_PHONE e CALLMEBOT_APIKEY (vários números: separe por vírgula, na mesma ordem)
// Opção B: qualquer webhook (Z-API, n8n, Make...) -> NOTIFY_WEBHOOK_URL recebe POST JSON { text, lead }
function leadText(lead, req) {
  const host = req.headers['x-forwarded-host'] || req.headers.host || '';
  const when = new Date(lead.createdAt).toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo', dateStyle: 'short', timeStyle: 'short' });
  const origem = [lead.utm.utm_source, lead.utm.utm_campaign].filter(Boolean).join(' / ') || 'direto';
  return [
    '🔔 *Novo questionário preenchido*',
    'LP Dra. Letícia Konishi',
    '',
    '• Nome: ' + (lead.name || '—'),
    '• WhatsApp: ' + (lead.phone || '—'),
    '• Unidade: ' + (lead.unit || '—'),
    '• O que mais incomoda: ' + lead.concern,
    '• Já fez procedimento: ' + (lead.procedure || '—'),
    '• Origem: ' + origem,
    '• Quando: ' + when,
    '',
    host ? 'Painel: https://' + host + '/admin' : '',
  ].join('\n').trim();
}

async function notify(text, lead) {
  const jobs = [];
  const phones = String(process.env.CALLMEBOT_PHONE || '').split(',').map(s => s.trim()).filter(Boolean);
  const keys = String(process.env.CALLMEBOT_APIKEY || '').split(',').map(s => s.trim());
  phones.forEach((phone, i) => {
    const key = keys[i] || keys[0];
    if (!key) return;
    const url = 'https://api.callmebot.com/whatsapp.php?phone=' + encodeURIComponent(phone) +
      '&apikey=' + encodeURIComponent(key) + '&text=' + encodeURIComponent(text);
    jobs.push(fetch(url, { signal: AbortSignal.timeout(8000) }));
  });
  if (process.env.NOTIFY_WEBHOOK_URL) {
    jobs.push(fetch(process.env.NOTIFY_WEBHOOK_URL, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, lead }), signal: AbortSignal.timeout(8000),
    }));
  }
  await Promise.allSettled(jobs);
}

// ---------- CRM (HofHub) ----------
// Webhook de leads da clínica da Dra. Letícia no HofHub: configure HOFHUB_WEBHOOK_URL na Vercel.
// Sem a variável, o lead NÃO vai para o CRM (fica só no painel /admin e no aviso).
const HOFHUB_URL = process.env.HOFHUB_WEBHOOK_URL || '';
const LP_NAME = 'LP Dra. Letícia Konishi';

async function sendToCRM(lead) {
  if (!HOFHUB_URL) { console.warn('[crm] HOFHUB_WEBHOOK_URL não configurada'); return { ok: false, status: 0 }; }
  const origem = [lead.utm.utm_source, lead.utm.utm_medium, lead.utm.utm_campaign].filter(Boolean).join(' / ') ||
    (lead.utm.fbclid ? 'Meta (anúncio)' : lead.utm.gclid ? 'Google (anúncio)' : 'Direto');
  const obs = [
    'Questionário da ' + LP_NAME,
    'Unidade: ' + (lead.unit || '—'),
    'O que mais incomoda: ' + lead.concern,
    'Já fez procedimento estético no rosto: ' + (lead.procedure || '—'),
    'Origem: ' + origem,
  ].join('\n');
  const payload = {
    nome: lead.name, name: lead.name,
    telefone: lead.phone, phone: lead.phone, whatsapp: lead.phone,
    origem: LP_NAME + (lead.unit ? ' · ' + lead.unit : ''),
    observacao: obs, mensagem: obs,
    utm_source: lead.utm.utm_source || '', utm_medium: lead.utm.utm_medium || '',
    utm_campaign: lead.utm.utm_campaign || '', utm_content: lead.utm.utm_content || '', utm_term: lead.utm.utm_term || '',
  };
  try {
    const r = await fetch(HOFHUB_URL, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload), signal: AbortSignal.timeout(10000),
    });
    const text = await r.text();
    if (!r.ok) console.error('[crm] HofHub recusou o lead', r.status, text.slice(0, 300));
    return { ok: r.ok, status: r.status };
  } catch (e) {
    console.error('[crm] falha ao enviar para o HofHub', e.message);
    return { ok: false, status: 0 };
  }
}

module.exports = { hasDB, sendToCRM, redis, body, clean, ip, allow, checkLogin, sign, authed, leadText, notify };
