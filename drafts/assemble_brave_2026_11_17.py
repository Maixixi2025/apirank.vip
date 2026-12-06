#!/usr/bin/env python3
"""Final recovery assembly for brave-search-api-review-2026 (2026-11-17).

The 2026-11-14 morning cron wrote complete EN+ZH bodies; the 2026-11-15 cron
trimmed EN and inserted the affiliate CTA into the scratch HTML but died before
re-assembling the .astro files. The scratch bodies are the NEWEST content
(trim + CTA); the .astro files on disk are the OLDER version (no CTA, pre-trim).

This script:
  1. cuts the EN scratch body from 2,642 words to <= 2,600 (house gate)
  2. re-assembles BOTH .astro files from the scratch bodies + JSON-LD
  3. runs the house pre-assembly gate on both scratch bodies

Everything is derived from the on-disk scratch bodies; no prose is authored here.
"""
import json, os, re, sys

ROOT = '/root/apirank'
SLUG = 'brave-search-api-review-2026'
DATE = '2026-11-14'

EN_BODY = f'{ROOT}/src/_drafts_broken/enbody_brave_search_api_2026.html'
ZH_BODY = f'{ROOT}/src/_drafts_broken/zhbody_brave_search_api_2026.html'
EN_OUT = f'{ROOT}/src/pages/tutorials/{SLUG}.astro'
ZH_OUT = f'{ROOT}/src/pages/zh/tutorials/{SLUG}.astro'

EN_TITLE = "Brave Search API 2026: $5/1K, An Independent Index"
EN_DESC = ("Brave Search API review: $5 per 1,000 requests, own search index, LLM Context and Goggles. "
           "Bing's search APIs retired Aug 2025; Google CSE closes Jan 2027.")
ZH_TITLE = "Brave Search API 2026 评测：$5/1K 起的独立索引"
ZH_DESC = ("Brave Search API 评测：每 1000 次请求 5 美元，自有搜索索引，提供 LLM Context 与 Goggles 重排序；"
           "必应搜索 API 已于 2025 年 8 月退役，Google CSE 将于 2027 年 1 月停服。")

PRE_BLOCK = re.compile(r"<pre.*?</pre>", re.S)
TABLE_BLOCK = re.compile(r"<table.*?</table>", re.S)


def en_words(html):
    b = PRE_BLOCK.sub(" ", html)
    b = TABLE_BLOCK.sub(" ", b)
    v = re.sub(r"<[^>]+>", " ", b)
    return len([w for w in v.split() if re.search(r"[A-Za-z0-9]", w)])


def zh_chars(html):
    v = re.sub(r"<[^>]+>", " ", html)
    return len([c for c in v if re.search(r"[一-鿿]", c)])


# ---------------------------------------------------------------- 1. EN trim
# Sectional cuts only (skill rule: cut, never shave word-by-word).
# Each anchor is a full paragraph from the 11-15 scratch body.
CUTS = [
    # (1) The comparison-table lead-in restates what the table already shows
    #     column by column. Keep the analytic half.
    (r'<p>Brave\'s FAQ frames the category as a vendor would:.*?</p>',
     '<p>Brave\'s FAQ frames the category as a vendor would: it can replace options with "smaller indexes '
     '(Tavily or Exa), higher latencies (SerpAPI or Serper), or more limited access (Google and Bing)," and '
     'complement localized options like Baidu, Naver, Yahoo, and Yandex. But the independent-index claim '
     'underneath it is a structural fact, and the two exits are dated facts now.</p>'),

    # (2) The "have that conversation before you need it" clause repeats the
    #     contractual point the paragraph already made.
    (r'<p>That is the commercial logic of a vendor whose index is the asset:.*?</p>',
     '<p>That is the commercial logic of a vendor whose index is the asset: the API is licensed for grounding, '
     'not for data extraction. Brave\'s FAQ confirms the escape hatch is contractual — "Can I store results or use '
     'them to train models? Yes, with a custom plan."</p>'),

    # (3) The verdict restates the compliance section and the benchmark caveat,
    #     both of which have their own paragraphs above.
    (r'<p>Two things to watch\..*?</p>',
     '<p>Two things to watch. The first is contractual, and covered above: the terms forbid training or '
     'benchmarking on the results, so if your roadmap needs extraction, that is a sales conversation, not a code '
     'change. The second is Brave\'s own claim that "all other services scrape." Treat that as a vendor claim — '
     'the independent index is verifiable, but the competitive generalization is not something to take on faith.</p>'),

    # (4) The habit paragraph sets up the migration context that the next three
    #     paragraphs already carry with dates and quotes.
    (r'<p>Until now, Brave\'s pitch was a privacy argument.*?</p>',
     '<p>Until now, Brave\'s pitch was a privacy argument, and privacy arguments lose to habit. The habits were '
     '<code>googleapis.com/customsearch/v1</code> and <code>api.bing.microsoft.com</code>: three lines of code.</p>'),

    # (5) The axis paragraph's last clause restates what the LLM Context
    #     section already argued.
    (r'<p>That is the right axis, and the one most vendor comparisons avoid:.*?</p>',
     '<p>That is the right axis, and the one most vendor comparisons avoid: a cheap-per-request API returning long, '
     'noisy context can cost more per correct answer than a pricier one returning tight passages.</p>'),
]

en = open(EN_BODY, encoding="utf-8").read()
before = en_words(en)
for old, new in CUTS:
    pat = old if old.startswith(r'<p>') else old
    m = re.search(pat, en, re.S)
    assert m, "EN ANCHOR NOT FOUND: " + old[:90]
    en = en[:m.start()] + new + en[m.end():]
after = en_words(en)
assert after <= 2600, f"EN still over gate: {after} > 2600"
assert '`' not in en and '${' not in en and en.count('�') == 0
open(EN_BODY, 'w', encoding='utf-8').write(en)
print(f"EN trim: {before} -> {after} words")

# ---------------------------------------------------------------- 2. ZH trim
zh = open(ZH_BODY, encoding="utf-8").read()
zh_before = zh_chars(zh)
assert zh_before <= 5200, f"ZH over gate: {zh_before}"
print(f"ZH body: {zh_before} CJK chars (gate 5200)")

# ---------------------------------------------------------------- 3. JSON-LD
# Extracted verbatim from the existing (gated, fact-checked) .astro files so the
# verified FAQ prose is preserved byte-for-byte.
def extract_jsonld(path):
    import subprocess
    r = subprocess.run(['node', f'{ROOT}/drafts/extract_jsonld.mjs', path],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, "extract failed: " + r.stderr[:400]
    return json.loads(r.stdout)


EN_LD = extract_jsonld(f'{ROOT}/src/pages/tutorials/{SLUG}.astro')
ZH_LD = extract_jsonld(f'{ROOT}/src/pages/zh/tutorials/{SLUG}.astro')
EN_FAQ = EN_LD["faqJsonLd"]
ZH_FAQ = ZH_LD["faqJsonLd"]
print("FAQ counts: EN", len(EN_FAQ["mainEntity"]), "| ZH", len(ZH_FAQ["mainEntity"]))


def article(headline, description, inlang, page_id):
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": headline,
        "description": description,
        "datePublished": DATE,
        "dateModified": DATE,
        "inLanguage": inlang,
        "author": {"@type": "Organization", "name": "APIRank", "url": "https://apirank.vip"},
        "publisher": {
            "@type": "Organization",
            "name": "APIRank",
            "logo": {"@type": "ImageObject", "url": "https://apirank.vip/favicon.svg"},
        },
        "mainEntityOfPage": {"@type": "WebPage", "@id": page_id},
    }


def breadcrumb(home, tut, tut_url, item_name, item_url):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": home, "item": "https://apirank.vip"},
            {"@type": "ListItem", "position": 2, "name": tut, "item": tut_url},
            {"@type": "ListItem", "position": 3, "name": item_name, "item": item_url},
        ],
    }


# ---------------------------------------------------------------- 4. assemble
def assemble(out_path, body, title, desc, canonical, alt_canonical, locale, jsonlds, layout_depth):
    art, bc, faq = jsonlds
    depth = layout_depth
    const_name = "enBody" if locale == "en" else "zhBody"
    alt_key = "enCanonicalUrl" if locale == "en" else "zhCanonicalUrl"
    t = json.dumps(title, ensure_ascii=False)
    d = json.dumps(desc, ensure_ascii=False)
    a = json.dumps(art, ensure_ascii=False, indent=2)
    b = json.dumps(bc, ensure_ascii=False, indent=2)
    f = json.dumps(faq, ensure_ascii=False, indent=2)
    src = f"""---
import BaseLayout from '{depth}layouts/BaseLayout.astro'

const slug = '{SLUG}';
const {locale}Title = {t};
const {locale}Description = {d};
const date = '{DATE}';
const locale = '{locale}';
const canonicalUrl = `https://apirank.vip/{'tutorials' if locale == 'en' else 'zh/tutorials'}/${{slug}}/`;
const {alt_key} = `{alt_canonical}`;

const articleJsonLd = {a};

const breadcrumbJsonLd = {b};

const faqJsonLd = {f};

const {const_name} = `{body}`;
---
<BaseLayout title={{{locale}Title}} description={{{locale}Description}} canonicalUrl={{canonicalUrl}} ogType="article" datePublished={{date}} {alt_key}={{{alt_key}}} locale={{locale}} type="article">
  <script type="application/ld+json" set:html={{JSON.stringify(articleJsonLd)}} />
  <script type="application/ld+json" set:html={{JSON.stringify(breadcrumbJsonLd)}} />
  <script type="application/ld+json" set:html={{JSON.stringify(faqJsonLd)}} />
  <div set:html={{{const_name}}} />
</BaseLayout>
"""
    # 6 backticks: canonicalUrl template + alt template + body template
    assert src.count('`') == 6, "unexpected backtick count: " + str(src.count('`'))
    assert body.count('`') == 0, "body contains a backtick"
    assert body.count('${') == 0, "body contains '${'"
    raw = src.encode("utf-8")
    assert raw.count(b"\xef\xbf\xbd") == 0, "U+FFFD in output"
    assert len(re.findall(r"^---$", src, re.M)) == 2, "frontmatter fence count != 2"
    open(out_path, "w", encoding="utf-8").write(src)
    print("WROTE", out_path, len(src), "bytes | fences:", len(re.findall(r"^---$", src, re.M)))


en_jsonlds = (
    article(EN_TITLE, EN_DESC, "en-US", f"https://apirank.vip/{SLUG}/"),
    breadcrumb("Home", "Tutorials", "https://apirank.vip/tutorials", EN_TITLE,
               f"https://apirank.vip/tutorials/{SLUG}/"),
    EN_FAQ,
)
zh_jsonlds = (
    article(ZH_TITLE, ZH_DESC, "zh-CN", f"https://apirank.vip/zh/{SLUG}/"),
    breadcrumb("首页", "教程", "https://apirank.vip/zh/tutorials", ZH_TITLE,
               f"https://apirank.vip/zh/tutorials/{SLUG}/"),
    ZH_FAQ,
)

assemble(EN_OUT, en, EN_TITLE, EN_DESC,
         f"https://apirank.vip/tutorials/{SLUG}/", f"https://apirank.vip/zh/tutorials/{SLUG}/",
         "en", en_jsonlds, "../../")
assemble(ZH_OUT, zh, ZH_TITLE, ZH_DESC,
         f"https://apirank.vip/zh/tutorials/{SLUG}/", f"https://apirank.vip/tutorials/{SLUG}/",
         "zh", zh_jsonlds, "../../../")

print("\nDONE")
