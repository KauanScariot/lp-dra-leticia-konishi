// POST /api/login — { user, pass } -> { token } válido por 7 dias
const L = require('./_lib');

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') return res.status(405).json({ ok: false });
  try {
    if (!(await L.allow('login:' + L.ip(req), 10, 900))) return res.status(429).json({ ok: false, error: 'tentativas' });
  } catch (e) { /* sem banco: segue sem limite de tentativas */ }
  const b = L.body(req);
  if (!L.checkLogin(b.user, b.pass)) return res.status(401).json({ ok: false, error: 'login' });
  return res.status(200).json({ ok: true, token: L.sign({ u: 'admin', exp: Date.now() + 7 * 24 * 3600 * 1000 }) });
};
