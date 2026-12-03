// GET /api/leads — lista as respostas (precisa do token do login)
const L = require('./_lib');

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'GET') return res.status(405).json({ ok: false });
  if (!L.authed(req)) return res.status(401).json({ ok: false, error: 'login' });
  try {
    const ids = await L.redis(['ZREVRANGE', 'leads', 0, 4999]);
    if (!ids || !ids.length) return res.status(200).json({ ok: true, leads: [] });
    const leads = [];
    for (let i = 0; i < ids.length; i += 500) {
      const chunk = ids.slice(i, i + 500);
      const vals = await L.redis(['MGET'].concat(chunk.map(id => 'lead:' + id)));
      vals.forEach(v => { if (v) { try { leads.push(JSON.parse(v)); } catch (e) {} } });
    }
    return res.status(200).json({ ok: true, leads });
  } catch (e) {
    return res.status(500).json({ ok: false, error: e.message === 'DB_NOT_CONFIGURED' ? 'db' : 'erro' });
  }
};
