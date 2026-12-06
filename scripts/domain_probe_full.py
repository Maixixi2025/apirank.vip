#!/usr/bin/env python3
"""
Full-fidelity AI-API domain prober for apirank-domain-probe-cron.

Composes the canonical helpers from the skill's references/ directory with the
extra signal collectors required by the Nov-2026 pitfalls:

  Pitfall #59  gzip decompression (Content-Encoding: gzip -> identity fallback)
  Pitfall #60  full-page read (1.5MB cap) + base64 blob stripping BEFORE regex
  Pitfall #63a SPA catch-all detection (bogus path md5 vs homepage md5)
  Pitfall #63b keyword false-positive context inspection
  Pitfall #64a withdrawal / shutdown-notice detection
  Pitfall #64b/#64c migration + successor discovery
  Pitfall #65a New API panel backend (/api/pricing data[] length = live catalog)
  Pitfall #65b expiry notice hidden in the JS bundle
  Pitfall #65c 308/301/302 redirect classification
  contact   VERIFIED channels only (regex t.me / discord / email / panel support)

Stdlib only (PEP 668 safe). Usage:
    python3 domain_probe_full.py domain1.com domain2.com ...
    python3 domain_probe_full.py --json out.json domain1.com ...
"""

import argparse
import gzip
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

PATHS = ("/pricing", "/price", "/docs", "/api", "/models",
         "/about", "/register", "/login", "/dashboard")

BOGUS_PATH = "/__hermes_nonexistent_probe_zzz__"

KEYWORDS = {
    "relay_words": ["中转", "转发", "聚合", "分销", "分发",
                    "relay", "reseller", "aggregate"],
    "brands": ["claude", "gpt-4", "chatgpt", "gemini", "deepseek", "kimi",
               "moonshot", "qwen", "通义", "豆包", "doubao", "mistral",
               "hunyuan", "zhipu", "智谱", "minimax", "grok", "llama",
               "openai", "anthropic", "opus", "sonnet"],
    "pricing_words": ["价格", "计费", "pricing", "price", "¥", "$", "tokens",
                      "元/百万", "per million", "per 1k", "rate", "1k", "1m"],
    "contact": ["微信", "wechat", "telegram", "tg", "客服", "support",
                "contact@", "mailto:", "qq群", "wx", "discord"],
}

WITHDRAWN_RE = re.compile(
    r"(本站已经下线|网站已下线|站点已下线|已停止服务|停止服务|停止运营|已关站|"
    r"关站|站点已迁移|服务已迁移|永久关闭|停止接单|本服务已终止|不再提供服务)", re.I)

EXPIRY_RE = re.compile(
    r"(只持续到|持续到\s*20\d\d\s*年|过了这一天|停止服务|停止运营|永久关闭|"
    r"不再提供服务|停止接单|站点已迁移|服务已迁移)")

NON_AI_RE = re.compile(
    r"(vps\s*服务器|虚拟主机|云服务器租用|域名注册|主机购买|代充|游戏代练|"
    r"停车场|域名停放|域名出售|adsense|advertisement)", re.I)

EMAIL_RE = re.compile(
    r"[\w.+-]{1,40}@[\w-]{2,}\.(?:com|cn|net|org|io|cc|me|top|xyz|app|ai|"
    r"info|vip|co|shop|club|site|live|tech|pro|dev)\b")
TELEGRAM_RE = re.compile(r"https?://t\.me/[A-Za-z0-9_]{3,}")
DISCORD_RE = re.compile(
    r"https?://(?:www\.)?discord(?:\.gg|\.com/in)/[A-Za-z0-9_/]{5,}")
WECHAT_RE = re.compile(r"(微信|wechat|加v|vx|wx|客服)", re.I)
QQ_RE = re.compile(r"(qq\s*群|qq群|q\s*群)[:：]?\s*[\d]{6,}", re.I)

# --- STRICT contact patterns (2026-11-06 fix) --------------------------------
# The naive WECHAT_RE matched `wechat_oauth_enabled:false` (a config flag) and
# `wechat_qrcode` (an asset name) on panels that have NO WeChat channel at all,
# and matched a CSS filename `BVxezPou` via a loose "vx" pattern. Every contact
# channel must now be LABEL-ANCHORED (an explicit prefix) or be a real URL.
STRICT_CONTACT_PATTERNS = (
    ("t.me", re.compile(r"https?://t\.me/[A-Za-z0-9_]{3,}")),
    ("discord", re.compile(
        r"https?://(?:www\.)?discord(?:\.gg|\.com/in)/[A-Za-z0-9_/]{5,}")),
    ("email", EMAIL_RE),
    ("wechat_url", re.compile(
        r"https?://work\.weixin\.qq\.com/[A-Za-z0-9_/?=&.-]+")),
    # explicit labels only — never a bare "wechat" / "wx" token
    ("wechat_id", re.compile(
        r"(?:vx|vx号|微信号|wechat\s*id|微信)\s*[:：]\s*([A-Za-z0-9_-]{5,})", re.I)),
    ("qq", re.compile(r"(?:QQ群?|qq\s*群)\s*[:：]?\s*(\d{5,})", re.I)),
)
CF_EMAIL_RE = re.compile(r'data-cfemail="([0-9a-fA-F]+)"')

# Framework artifacts that fabricate pricing/contact keyword hits (Pitfall #63b)
# NOTE: the literal '<!--' must be escaped as '<\!--' or the regex parser treats
# it as a comment start -> "missing ), unterminated subpattern".
DOLLAR_ARTIFACT_RE = re.compile(r"(<\!--\s*/?\$\s*-->|\"\$undefined\"|\"\$[A-Za-z])")
SUPPORT_ARTIFACT_RE = re.compile(r"supports-\[|@supports")


def _get(url, timeout=12, cap=1_500_000, headers=None):
    """GET a URL. Returns (status, bytes, final_url). bytes='' on error."""
    hdrs = {"User-Agent": UA, "Accept-Encoding": "gzip",
            "Accept": "text/html,application/xhtml+xml,application/json,*/*"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read(cap)
            if r.headers.get("Content-Encoding", "identity") == "gzip":
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    pass
            return r.status, raw, r.geturl()
    except urllib.error.HTTPError as e:
        try:
            raw = e.read(cap)
            if e.headers.get("Content-Encoding", "identity") == "gzip":
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    pass
        except Exception:
            raw = b""
        return e.code, raw, url
    except Exception:
        return "fail", b"", url


def registrable(host):
    host = (host or "").split("//")[-1].split("/")[0].split(":")[0].lower()
    parts = host.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def _post_json(url, payload, timeout=20):
    """POST JSON. Returns (status, body_text). Used for the /v1/chat/completions
    liveness check — a 401 'Invalid API key' proves the serving path is wired."""
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        url, data=data, method="POST",
        headers={"User-Agent": UA, "Content-Type": "application/json",
                 "Authorization": "Bearer sk-probe-invalid-key"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read(200000)
            if r.headers.get("Content-Encoding", "identity") == "gzip":
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    pass
            return r.status, raw.decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        try:
            raw = e.read(200000)
            if e.headers.get("Content-Encoding", "identity") == "gzip":
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    pass
            return e.code, raw.decode("utf-8", "ignore")
        except Exception:
            return e.code, ""
    except Exception:
        return "fail", ""


def _strip_base64(text):
    """Pitfall #60: strip inline base64 blobs before any regex/keyword work."""
    return re.sub(r"base64,[A-Za-z0-9+/=]+", "base64,BLOB", text)


def _visible_text(html):
    """Crude visible-text extraction (drop script/style blocks)."""
    t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = re.sub(r"\\u([0-9a-fA-F]{4})", lambda g: chr(int(g.group(1), 16)), t)
    return re.sub(r"\s+", " ", t).strip()


def _collect_js_bundles(html, domain, limit=4):
    """Find script srcs and fetch up to `limit` bundles for deep grepping."""
    srcs = re.findall(r'<script[^>]+src=["\']([^"\']+\.js[^"\']*)', html, re.I)
    out = []
    for s in srcs[:limit]:
        url = s if s.startswith("http") else f"https://{domain}/{s.lstrip('/')}"
        st, raw, _ = _get(url, timeout=10, cap=2_500_000)
        if st == 200 and raw:
            out.append((url, raw.decode("utf-8", "ignore")))
    return out


def _verified_contacts(text, panel_support):
    """Verified contact channels only (Pitfall #65a 'tg' false-positive trap).

    2026-11-06: every pattern must be LABEL-ANCHORED. A bare "wechat" token
    matched `wechat_oauth_enabled:false` (config flag) and `wechat_qrcode`
    (asset name) on panels with no WeChat channel at all.
    """
    real = []
    for label, rx in STRICT_CONTACT_PATTERNS:
        m = rx.search(text)
        if m:
            real.append(f"{label}:{m.group(0)[:70]}")
    # Cloudflare-obfuscated footer emails
    for m in CF_EMAIL_RE.finditer(text):
        try:
            b = bytes.fromhex(m.group(1))
            real.append(f"email:{''.join(chr(c ^ b[0]) for c in b[1:])}")
        except Exception:
            pass
    if panel_support.get("customer_support_email"):
        real.append("support_email:" + str(panel_support["customer_support_email"])[:80])
    if panel_support.get("customer_support_weixin_link"):
        real.append("support_weixin")
    if panel_support.get("customer_support_phone"):
        real.append("support_phone")
    if panel_support.get("customer_support_telegram_link"):
        real.append("support_telegram")
    # dedupe, keep order
    seen, out = set(), []
    for r in real:
        if r not in seen:
            seen.add(r)
            out.append(r)
    return out


def _normalize_shell(html):
    """Strip nonce / build-id / version tokens so identical SPA shells compare
    equal (the raw bytes differ per request, the shell does not)."""
    s = re.sub(r'nonce="[^"]*"', "", html)
    s = re.sub(r'"nonce":"[^"]*"', "", s)
    s = re.sub(r'nonce=[\w-]+', "", s)
    s = re.sub(r'\b[0-9a-f]{16,}\b', "", s)
    s = re.sub(r'-[A-Za-z0-9_-]{8}\.(js|css|png|svg|jpg|webp)', "", s)
    s = re.sub(r'\?v=\d+', "", s)
    s = re.sub(r'\bv=\d{6,8}\b', "", s)
    s = re.sub(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', "", s)
    return re.sub(r"\s+", "", s)


def _strip_legal_boilerplate(html):
    """Remove the open-source project license / terms-of-service block that the
    New API fork bundles carry (Pitfall #63b class of false positives).

    Observed 2026-11-06 on blueapi.cn / geek2api.com: the JS bundle embeds the
    upstream project's '使用条款' / '责任隔离' legal markdown, which supplies
    the keywords '计费' / '套餐' / '付费调用' — none of which is a real price.
    """
    out = html
    for marker in ("非关联关系与责任隔离", "确认主体应独立承担", "## 三、"):
        i = out.find(marker)
        if i >= 0:
            j = out.find("## 六、", i)
            if j < 0:
                j = min(len(out), i + 8000)
            out = out[:i] + out[j:]
    return out


def _context_is_artifact(html, keyword):
    """Pitfall #63b: is the keyword hit a framework artifact rather than real?"""
    for mm in re.finditer(re.escape(keyword), html):
        ctx = html[max(0, mm.start() - 120): mm.start() + 120]
        if keyword == "$" and DOLLAR_ARTIFACT_RE.search(ctx):
            continue
        if keyword == "support" and SUPPORT_ARTIFACT_RE.search(ctx):
            continue
        if keyword == "price" and re.search(
                r"(sort_order|price_tag|original_price|unit_price|price_range)",
                ctx, re.I):
            continue
        if keyword == "rate" and re.search(r"(sort_order|accurate|generate|separate|"
                                           r"corporate|integrate|template)", ctx, re.I):
            continue
        if keyword == "tokens" and re.search(
                r"(sso_tokens|access_tokens|refresh_tokens|id_tokens)", ctx, re.I):
            continue
        if keyword in ("计费", "套餐", "付费调用") and re.search(
                r"(备案|许可证|承诺|义务|责任隔离|条款|合规|资质)", ctx):
            continue
        return False   # a non-artifact occurrence exists
    return True


def _get_text(url, timeout=12, cap=1_500_000):
    """GET a URL, return (status, text). Text is '' on error."""
    st, raw, _ = _get(url, timeout=timeout, cap=cap)
    if isinstance(raw, bytes):
        return st, raw.decode("utf-8", "ignore")
    return st, ""


def _get_json(url, timeout=12, cap=2_000_000):
    """GET a URL, return (status, parsed_json_or_None)."""
    st, text = _get_text(url, timeout=timeout, cap=cap)
    if st != 200 or not text or text.lstrip()[:1] not in "{[":
        return st, None
    try:
        return st, json.loads(text)
    except Exception:
        return st, None


def probe(domain):
    out = {"domain": domain}
    body = ""
    body_scan = ""

    # --- 1) homepage ------------------------------------------------------
    # Try https first, fall back to http only on a transport failure
    # (a real HTTP status like 403/404/5xx is already the answer).
    for scheme in ("https", "http"):
        st, raw, final = _get(f"{scheme}://{domain}/", timeout=12)
        if st == 200:
            out["homepage_status"] = 200
            out["homepage_url"] = final
            out["content_encoding"] = "gzip" if raw else "identity"
            out["body_len"] = len(raw)
            out["homepage_md5"] = hashlib.md5(raw).hexdigest()[:12]
            body = raw.decode("utf-8", "ignore")
            body_scan = _strip_base64(body)
            break
        if st == "fail":
            out["homepage_error"] = "transport fail"
            continue                      # try the next scheme
        out["homepage_status"] = st       # real HTTP status
        out["homepage_error"] = f"HTTP {st}"
        break

    if "homepage_status" not in out:
        out["homepage_status"] = "fail"
        out["homepage_error"] = out.get("homepage_error", "no response")
        return out

    if out["homepage_status"] != 200:
        return out

    # --- 2) title / description / canonical --------------------------------
    m = re.search(r"<title[^>]*>([^<]+)</title>", body_scan, re.I)
    out["title"] = m.group(1).strip()[:120] if m else ""
    m = re.search(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)',
                  body_scan, re.I)
    if not m:
        m = re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']description["\']',
                      body_scan, re.I)
    out["description"] = m.group(1).strip()[:200] if m else ""
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)',
                  body_scan, re.I)
    out["canonical_url"] = m.group(1)[:200] if m else ""

    # --- 3) nine key paths --------------------------------------------------
    for p in PATHS:
        st, _raw, _ = _get(f"https://{domain}{p}", timeout=9, cap=200_000)
        out[f"path_{p.strip('/')}_status"] = st

    # --- 4) SPA catch-all probe (Pitfall #63a) -----------------------------
    # Compare the NORMALIZED shell (nonce / build-id stripped) of a bogus path
    # against the homepage. The raw bytes differ per request (Vite injects a
    # fresh nonce), so a raw md5 comparison gives a FALSE NEGATIVE for SPA
    # catch-alls — this was the bug that let www.blueapi.cn / www.geek2api.com
    # / www.weelinking.com report spa_catchall_paths=False.
    bst, braw, _ = _get(f"https://{domain}{BOGUS_PATH}", timeout=9, cap=400_000)
    out["bogus_path_status"] = bst
    out["bogus_path_len"] = len(braw)
    out["bogus_path_md5"] = hashlib.md5(braw).hexdigest()[:12] if braw else ""
    home_md5 = out.get("homepage_md5", "")
    if bst == 200 and braw and out["bogus_path_md5"] == home_md5:
        out["spa_catchall_paths"] = True
        out["path_signal_is_artifact"] = True
    elif bst == 200 and braw:
        home_norm = _normalize_shell(body)
        bogus_norm = _normalize_shell(
            braw.decode("utf-8", "ignore") if isinstance(braw, bytes) else "")
        if home_norm and bogus_norm and home_norm == bogus_norm:
            out["spa_catchall_paths"] = True
            out["path_signal_is_artifact"] = True
            out["spa_catchall_evidence"] = (
                "normalized shell identical across / and a guaranteed-nonexistent "
                f"path ({len(home_norm)}B) -> single SPA shell, path 200 = catch-all")
    else:
        out["spa_catchall_paths"] = False

    # --- 5) keyword sweep --------------------------------------------------
    # Strip the bundled open-source legal/terms boilerplate BEFORE matching:
    # it carries '计费' / '套餐' / '付费调用' which are NOT real prices
    # (Pitfall #63b class — observed on blueapi.cn / geek2api.com).
    kw_scan = _strip_legal_boilerplate(body_scan)
    body_low = kw_scan.lower()
    for cat, words in KEYWORDS.items():
        hits = [w for w in words if w in body_low]
        out[f"has_{cat}"] = bool(hits)
        out[f"{cat}_hits"] = hits[:10]
    out["legal_boilerplate_stripped"] = len(body_scan) - len(kw_scan)

    # keyword false-positive forensics (Pitfall #63b)
    fp = {}
    for kw in ("$", "support", "price", "rate", "tokens", "计费", "套餐"):
        if kw in out.get("pricing_words_hits", []) or kw in out.get("contact_hits", []):
            if _context_is_artifact(kw_scan, kw):
                fp[kw] = ("framework artifact (RSC marker / Tailwind supports-[ / "
                          "column header / bundled legal boilerplate)")
    if fp:
        out["false_positive_keywords"] = fp

    out["is_cloneshell"] = out.get("title", "").lower().strip() == "new api"

    # --- 6) withdrawal / shutdown notice (Pitfall #64a) --------------------
    vis = _visible_text(body_scan)
    out["withdrawn_notice"] = bool(
        WITHDRAWN_RE.search(out.get("title", "")) or
        WITHDRAWN_RE.search(out.get("description", "")) or
        WITHDRAWN_RE.search(vis[:4000]))
    out["visible_text_len"] = len(vis)

    # --- 7) meta-refresh redirector (Pitfall #58c) -------------------------
    out["has_meta_refresh"] = False
    if re.search(r'<meta[^>]+http-equiv=["\']refresh["\']', body_scan, re.I):
        mr = re.search(r'<meta[^>]+http-equiv=["\']refresh["\'][^>]+content=["\']\d+;\s*url=([^"\']+)',
                       body_scan, re.I)
        if mr:
            out["meta_refresh_target"] = mr.group(1)[:200]
        out["has_meta_refresh"] = True
        t = out.get("title", "").lower()
        if any(s in t for s in ("redirecting", "跳转", "正在跳转", "please wait", "loading")):
            out["redirector_stub"] = True
    else:
        out["redirector_stub"] = False

    # --- 8) migration detection (Pitfall #58b/#64c/#65c) -------------------
    want_rd = registrable(domain)
    prob_rd = registrable(out.get("homepage_url", ""))
    if prob_rd and want_rd and prob_rd != want_rd:
        out["domain_migration_note"] = f"homepage redirects {domain} -> {out['homepage_url']}"
    if out.get("meta_refresh_target"):
        tgt = registrable(out["meta_refresh_target"])
        if tgt and want_rd and tgt != want_rd:
            out["domain_migration_note"] = (
                f"homepage is a meta-refresh redirector: {domain} -> "
                f"{out['meta_refresh_target']} (no content of its own)")

    # --- 8b) JS bundle scan: contact channels + expiry notice (#65b) -------
    bundle_text = ""
    bundles = _collect_js_bundles(body_scan, domain)
    for url, txt in bundles:
        bundle_text += "\n" + txt
    scan_text = body_scan + "\n" + bundle_text

    # --- 8c) panel-host discovery (must run BEFORE the panel probe) --------
    # A relay's real panel often lives on a DIFFERENT host than the landing
    # page (2026-11-06: www.weelinking.com -> api.weelinking.com, which serves
    # /api/pricing with 55 live models).
    panel_host = None
    m_cfg = re.search(r'window\.__APP_CONFIG__=(\{.*?\});', body_scan, re.S)
    if m_cfg:
        try:
            cfg = json.loads(m_cfg.group(1))
            base = cfg.get("api_base_url")
            if base:
                out["panel_api_base_url"] = base
                panel_host = base.split("//")[-1].split("/")[0]
        except Exception:
            pass
    if not panel_host:
        # config.js style: {api:{pricing:'https://api.host/...'}}
        m_cfgjs = re.search(
            r"pricing\s*:\s*['\"](https?://[^/'\"]+)", scan_text, re.S)
        if m_cfgjs:
            panel_host = m_cfgjs.group(1).split("//")[-1].split("/")[0]
            out["panel_api_base_url"] = m_cfgjs.group(1)

    probe_hosts = []
    for h in (domain, panel_host):
        if h and h not in probe_hosts:
            probe_hosts.append(h)
    out["panel_hosts_probed"] = probe_hosts

    # --- 9) New API panel backend (Pitfall #65a) --------------------------
    panel = {"panel_endpoints": {}, "panel_model_count": -1}
    for phost in probe_hosts:
        st, payload = _get_json(f"https://{phost}/api/pricing", timeout=14)
        panel["panel_endpoints"][f"{phost}/api/pricing"] = st
        if st == 200 and isinstance(payload, dict):
            data = payload.get("data")
            if isinstance(data, list):
                panel["panel_model_count"] = len(data)
                panel["panel_host"] = phost
                blob = json.dumps(data, ensure_ascii=False).lower()
                panel["panel_only_brands"] = [
                    w for w in ("claude", "gpt-4", "chatgpt", "gemini", "deepseek",
                                "kimi", "moonshot", "qwen", "doubao", "grok",
                                "openai", "anthropic", "opus") if w in blob][:10]
                panel["panel_only_pricing"] = [
                    w for w in ("价格", "pricing", "price", "¥", "$", "tokens",
                                "rate", "1k", "1m") if w in blob][:10]
                panel["panel_model_names"] = [
                    m.get("model_name") for m in data
                    if isinstance(m, dict) and m.get("model_name")][:60]

    support = {}
    for phost in probe_hosts:
        st, payload = _get_json(f"https://{phost}/api/status", timeout=14)
        panel["panel_endpoints"][f"{phost}/api/status"] = st
        if st == 200 and isinstance(payload, dict):
            d = payload.get("data") or {}
            if isinstance(d, dict):
                for k in ("customer_support_email", "customer_support_phone",
                          "customer_support_weixin_link",
                          "customer_support_telegram_link",
                          "customer_support_online_time", "system_name", "version"):
                    if d.get(k):
                        support[k] = str(d[k])[:140]
                anns = d.get("announcements") or []
                if anns:
                    dates = [a.get("publishDate", "") for a in anns
                             if isinstance(a, dict)]
                    support["announcements_count"] = len(anns)
                    support["announcements_latest"] = max(dates)[:10] if dates else ""
                panel["panel_support_fields"] = support
    panel.setdefault("panel_support_fields", support)

    for phost in probe_hosts:
        st, payload = _get_json(f"https://{phost}/api/notice", timeout=12,
                                 cap=600_000)
        panel["panel_endpoints"][f"{phost}/api/notice"] = st
        if st == 200 and isinstance(payload, dict):
            html = payload.get("data") or ""
            txt = _visible_text(html) if isinstance(html, str) else ""
            if txt:
                panel["panel_notice_text"] = txt[:900]
                panel["panel_notice_mentions_migration"] = bool(
                    re.search(r"(迁移|新站|新站点|停止充值|站点已迁移|过期|到期)", txt))

    if bundle_text:
        out["js_bundles_scanned"] = len(bundles)
        m = EXPIRY_RE.search(bundle_text)
        if m:
            out["service_expiry_notice"] = f"found in JS bundle (not raw HTML): {m.group(0)}"

    out["real_contact_channels"] = _verified_contacts(scan_text, support)
    out["contact_hits_verified_absent"] = not out["real_contact_channels"]
    out["has_contact"] = bool(out["real_contact_channels"])

    # --- 11) New API panel live-catalog verdict (#65a) ----------------------
    if panel["panel_model_count"] == 0:
        out["empty_model_catalog"] = True
        out["model_catalog_count"] = 0
        out["brand_hits_source"] = ("stale group_ratio config only — /api/pricing "
                                    "data[] is empty (0 live models)")
    elif panel["panel_model_count"] > 0:
        out["model_catalog_count"] = panel["panel_model_count"]

    # --- 11b) serving-path liveness (#65a endpoint table) -------------------
    # A 401 "Invalid API key" from /v1/chat/completions proves the
    # MODEL-SERVING path is wired up — it is NOT a liveness failure (unlike
    # a 404). 2026-11-06: blueapi.cn / geek2api.com / api.weelinking.com /
    # teamorouter.com all returned 401 → serving path confirmed live.
    serving = {}
    for h in probe_hosts:
        st, _raw = _post_json(f"https://{h}/v1/chat/completions",
                               {"model": "gpt-4o-mini",
                                "messages": [{"role": "user", "content": "hi"}],
                                "max_tokens": 4})
        serving[h] = st
    out["serving_path_status"] = serving
    out["serving_path_wired"] = any(v == 401 for v in serving.values())

    # --- 11c) Vue-panel public settings (2026-11-06) -----------------------
    # The blueapi/geek2api family (Vite + Vue fork of New API) exposes
    # /api/v1/settings/public (no auth) — the authoritative live config.
    for h in probe_hosts:
        st, payload = _get_json(f"https://{h}/api/v1/settings/public", timeout=12)
        if st == 200 and isinstance(payload, dict) \
                and isinstance(payload.get("data"), dict):
            out["public_settings"] = {
                k: payload["data"][k]
                for k in ("site_name", "site_subtitle", "api_base_url",
                          "contact_info", "registration_enabled",
                          "payment_enabled", "subscription_enabled",
                          "model_plaza_enabled", "version")
                if k in payload["data"]
            }
            break

    # --- 11d) alternate model-catalog endpoints for the Vue fork -----------
    # /api/v1/model-plaza is the public model catalog of this fork; an EMPTY
    # groups[] array with model_plaza_enabled=True means the catalog is
    # published-but-unpopulated (Pitfall #65a shape).
    for h in probe_hosts:
        st, payload = _get_json(f"https://{h}/api/v1/model-plaza", timeout=12)
        if st == 200 and isinstance(payload, dict):
            data = payload.get("data") or {}
            groups = data.get("groups") if isinstance(data, dict) else None
            if isinstance(groups, list):
                out["model_plaza_groups"] = len(groups)
                out["model_plaza_models"] = sum(
                    len(g.get("models") or []) for g in groups
                    if isinstance(g, dict))
                if not groups:
                    out["empty_model_catalog"] = True
                    out["model_catalog_count"] = 0
                    out["brand_hits_source"] = (
                        "provider config in the JS bundle only — "
                        "/api/v1/model-plaza groups[] is EMPTY")
            break

    # --- 12) content relevance (#63b mixed storefronts) ----------------------
    if NON_AI_RE.search(vis[:3000]):
        out["non_ai_reason"] = f"content relevance: {NON_AI_RE.search(vis[:3000]).group(0)}"

    out.update(panel)
    return out


def score(probe_data):
    """Canonical 7-signal mechanical score (mirrors references/deep_probe.py)."""
    if probe_data.get("homepage_status") in ("fail", None, 500, 502, 503, 504):
        return 0
    s = 0
    title = (probe_data.get("title") or "").lower().strip()
    if title and title not in ("new api", "loading...", "server error",
                               "404 not found", "just a moment...", ""):
        s += 2
    if not probe_data.get("is_cloneshell"):
        s += 2
    if probe_data.get("has_pricing_words"):
        s += 2
    if probe_data.get("has_brands"):
        s += 1
    if probe_data.get("real_contact_channels"):
        s += 1
    elif not probe_data.get("contact_hits_verified_absent"):
        s += 1
    if (probe_data.get("path_pricing_status") == 200
            or probe_data.get("path_price_status") == 200):
        s += 1
    if probe_data.get("path_docs_status") == 200:
        s += 1
    if probe_data.get("empty_model_catalog"):
        s = min(s, 3 if probe_data.get("real_contact_channels") else 2)
    return s


def verdict(probe_data, s):
    """Canonical verdict resolution (mirrors references/deep_probe.py)."""
    if probe_data.get("homepage_status") in ("fail", None, 500, 502, 503, 504):
        return "已不可达"
    if probe_data.get("is_cloneshell"):
        return "套壳跳过"
    if probe_data.get("redirector_stub"):
        return "备选"
    if probe_data.get("withdrawn_notice"):
        return "维护差跳过"
    if probe_data.get("non_ai_reason"):
        return "维护差跳过"
    if probe_data.get("empty_model_catalog"):
        s = min(s, 3 if probe_data.get("real_contact_channels") else 2)
    if s >= 6:
        return "值得收录"
    if s >= 3:
        return "备选"
    return "维护差跳过"


def probe_many(domains, workers=5):
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(probe, domains))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("domains", nargs="+")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    res = probe_many(a.domains)
    out = []
    for r in res:
        s = score(r)
        v = verdict(r, s)
        r["_score"] = s
        r["_verdict"] = v
        out.append(r)
        print(f"{r['domain']:<24} {s:>2}/10  {v:<8} "
              f"title={r.get('title','')[:50]!r} "
              f"cat={r.get('panel_model_count')} "
              f"spa={r.get('spa_catchall_paths')} "
              f"contact={r.get('real_contact_channels')}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print("wrote", a.json)


if __name__ == "__main__":
    main()
