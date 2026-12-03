// POST /api/lead — recebe o questionário da LP:
//  1) cadastra o lead no CRM do HofHub (não depende do banco);
//  2) guarda no banco para o painel /admin e avisa no WhatsApp (se o banco e o aviso estiverem configurados).
const L = require('./_lib');
const UTM_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'fbclid', 'gclid'];

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') return res.status(405).json({ ok: false });
  const b = L.body(req);
  const id = String(b.id || '');
  const concern = L.clean(b.concern, 120);
  const procedure = L.clean(b.procedure, 40);
  const unit = L.clean(b.unit, 40);
  const name = L.clean(b.name, 80);
  const phone = String(b.phone || '').replace(/\D/g, '').slice(0, 13);
  if (!/^[a-z0-9]{8,32}$/.test(id) || !concern) return res.status(400).json({ ok: false });

  try {
    if (!(await L.allow('lead:' + L.ip(req), 30, 600))) return res.status(429).json({ ok: false });
  } catch (e) { /* sem limite se o banco falhar */ }

  const now = Date.now();
  const utm = {};
  if (b.utm && typeof b.utm === 'object') UTM_KEYS.forEach(k => { const x = L.clean(b.utm[k], 120); if (x) utm[k] = x; });
  const ua = String(req.headers['user-agent'] || '');
  const lead = {
    id, v: 'v1', name, phone, concern, procedure, unit, utm,
    ref: L.clean(b.ref, 200),
    device: /mobi|android|iphone|ipad/i.test(ua) ? 'Celular' : 'Computador',
    createdAt: now, clickedAt: b.clicked ? now : null,
  };

  // 1) CRM — só no envio do formulário (o clique no WhatsApp não cadastra de novo)
  let crm = null;
  if (!b.clicked && name && phone.length >= 10) crm = await L.sendToCRM(lead);

  // 2) Banco do /admin + aviso no WhatsApp
  let saved = false;
  if (L.hasDB()) {
    try {
      const key = 'lead:' + id;
      const created = await L.redis(['SET', key, JSON.stringify(Object.assign({ crm: crm && crm.ok }, lead)), 'NX']);
      if (created === 'OK') {
        await L.redis(['ZADD', 'leads', now, id]);
        await L.notify(L.leadText(lead, req), lead);
      } else {
        const old = JSON.parse((await L.redis(['GET', key])) || '{}');
        const upd = Object.assign({}, old, { concern, procedure, updatedAt: now });
        if (unit) upd.unit = unit;
        if (name) upd.name = name;
        if (phone) upd.phone = phone;
        if (crm) upd.crm = crm.ok;
        if (b.clicked && !old.clickedAt) upd.clickedAt = now;
        await L.redis(['SET', key, JSON.stringify(upd)]);
      }
      saved = true;
    } catch (e) { console.error('[lead] falha ao salvar no banco', e.message); }
  } else if (!b.clicked) {
    await L.notify(L.leadText(lead, req), lead);
  }

  return res.status(200).json({ ok: true, crm: crm ? crm.ok : null, saved });
};
