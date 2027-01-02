// APIRank BYOK gateway waitlist — stores entries in KV (binding: WAITLIST).
// Read entries via Cloudflare API: list keys with prefix "waitlist:" in
// namespace APIRANK_WAITLIST, then GET each value.
export async function onRequestPost({ request, env }) {
  const json = (obj, status = 200) =>
    new Response(JSON.stringify(obj), {
      status,
      headers: { 'content-type': 'application/json' },
    });
  if (!env.WAITLIST) return json({ ok: false, error: 'storage_unavailable' }, 503);

  let body;
  try {
    body = await request.json();
  } catch {
    return json({ ok: false, error: 'bad_json' }, 400);
  }
  if (body.website) return json({ ok: true }); // honeypot

  const email = String(body.email || '').trim().toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || email.length > 254) {
    return json({ ok: false, error: 'bad_email' }, 400);
  }
  const clean = (v, max) => String(v || '').slice(0, max);
  const entry = {
    email,
    monthlySpend: clean(body.monthlySpend, 40),
    providers: clean(body.providers, 200),
    pain: clean(body.pain, 500),
    price: clean(body.price, 20),
    lang: body.lang === 'zh' ? 'zh' : 'en',
    ts: new Date().toISOString(),
    ua: clean(request.headers.get('user-agent'), 200),
  };
  const dedupeKey = `email:${email}`;
  const existing = await env.WAITLIST.get(dedupeKey);
  if (existing) return json({ ok: true, duplicate: true });
  const key = `waitlist:${entry.ts}:${Math.random().toString(36).slice(2, 10)}`;
  await env.WAITLIST.put(key, JSON.stringify(entry));
  await env.WAITLIST.put(dedupeKey, key);
  return json({ ok: true });
}
