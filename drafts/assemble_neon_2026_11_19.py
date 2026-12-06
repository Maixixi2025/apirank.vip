#!/usr/bin/env python3
"""Assemble the Gemini 4 Neon EN + ZH .astro tutorial files."""
import json, os, re

REPO = "/root/apirank"
SLUG = "gemini-4-neon-api-pricing-2026"
DATE = "2026-11-19"

EN_BODY = open(f"{REPO}/src/_drafts_broken/enbody_neon.html", encoding="utf-8").read()
ZH_BODY = open(f"{REPO}/src/_drafts_broken/zhbody_neon.html", encoding="utf-8").read()

EN_TITLE = "Gemini 4 Neon API: $3/$15, Cheaper Than Carbon"
EN_DESC = ("Gemini 4 Neon API review: $3/$15 per 1M tokens, unified 1M context, four thinking levels. "
           "From Dec 1, 2026 it costs 25% less than Gemini 4 Carbon.")
ZH_TITLE = "Gemini 4 Neon API 定价：$3/$15，12 月 1 日起比 Carbon 便宜"
ZH_DESC = ("Gemini 4 Neon API 评测：每 100 万 token 输入 3 美元、输出 15 美元，统一 1M 上下文与四档思考级别；"
           "2026 年 12 月 1 日起比 Gemini 4 Carbon 便宜 25%。")

FAQ = [
    (
        "What does Gemini 4 Neon cost per 1M tokens?",
        "On the Gemini API Standard tier, Gemini 4 Neon costs $3.00 per million input tokens and $15.00 per million output tokens, "
        "with cached input at $0.15 per million (a 95% discount on the input rate). Output pricing includes thinking tokens. "
        "Batch and Flex both charge half of Standard at $1.50 input and $7.50 output, and Priority charges 1.8x Standard at $5.40 and $27.00. "
        "There is no introductory price and no expiry date attached to Neon's rate, unlike Gemini 4 Carbon and Gemini 4 Argon, "
        "which both double from $2/$10 to $4/$20 on December 1, 2026.",
    ),
    (
        "Is Gemini 4 Neon cheaper than Gemini 4 Carbon?",
        "It depends on the date. Neon's $3/$15 is 50% more expensive than Carbon's promotional $2/$10, which runs through November 30, 2026. "
        "From December 1, 2026 Carbon's list price becomes $4/$20, and Neon at $3/$15 is then 25% cheaper on input, on output, and on cached input "
        "($0.15 versus $0.20). A request with one million input and one million output tokens costs $18.00 on Neon, $12.00 on Carbon today, "
        "and $24.00 on Carbon from December 1. The rank order of Google's own frontier models inverts twelve days after Neon launched.",
    ),
    (
        "Does Gemini 4 Neon have a free tier?",
        "No. Google's model tier table states that Hydrogen and Flash-Lite are available on the free tier while Carbon and Neon are not, "
        "and there is no rate-limited free allowance or trial credit for Neon specifically. Gemini 4 Hydrogen, which has the same unified "
        "1M-token context window, costs half as much and does have a free tier, so it is the model to prototype on. "
        "Pricing for Neon is also flat across the whole 1M context window, with no end date.",
    ),
    (
        "What thinking levels does Gemini 4 Neon support?",
        "Four: low, medium, high, and xhigh, with high as the default. Neon and Hydrogen are the only Gemini 4 models that offer xhigh; "
        "Carbon and Argon default to medium and cap at high. Neon rejects the minimal thinking level with an error rather than ignoring it. "
        "Thinking tokens are billed at the output rate, so the level materially affects both cost and latency, which is why Google's own "
        "migration guidance says to evaluate every level with max_output_tokens set to at least 65,536 and then pick the lowest level that "
        "passes your quality bar.",
    ),
    (
        "What changed when migrating to Gemini 4 Neon?",
        "Moving from another Gemini 4 model is a model-ID swap. Moving from Gemini 3 or earlier requires seven changes. The context budget is "
        "unified: Gemini 3.8 Flash separated a 1M input window from a 64K output window, while Neon shares one 1,048,576-token pool across input, "
        "thinking, and output, so hardcoded max_output_tokens below 65,536 must be raised. Explicit caching is not supported, so cached_content "
        "fields must be removed and implicit caching takes over at a 4,096-token minimum. temperature, top_p, and top_k are ignored by the server, "
        "with out-of-range values returning a 400 error. Tools must be declared natively or the call can return MALFORMED_FUNCTION_CALL. Thought "
        "signatures must be preserved across turns. Client timeouts need to be at least 15 minutes. And the default thinking level moved from "
        "medium to high, so a migration that does not set thinking_level explicitly gets slower and more expensive.",
    ),
    (
        "How do I generate more than 64K output tokens?",
        "Set background to true and set max_output_tokens above 65,536, up to 1,048,576 minus your input tokens, and the server continues in "
        "64K-token hops that you join from the interaction steps. The sharp edge is that if you set background to true without setting "
        "max_output_tokens, the server stops after 65,536 tokens and returns a silently truncated answer that looks complete. Client-side "
        "continuation in the Interactions API is the alternative when you need custom retry control or unstored interactions.",
    ),
    (
        "How does Gemini 4 Neon compare to GPT-6.2 Astra and Claude Fable 5.2?",
        "On third-party measurements, Artificial Analysis's November 18, 2026 analysis puts Gemini 4 Neon (xhigh) at 61 on the Intelligence Index, "
        "one point ahead of Gemini 4 Carbon (high) at 60, and third overall behind GPT-6.2 Astra (max) and Claude Fable 5.2 (max). On its coding "
        "agent index, Neon (xhigh) in Antigravity scores 59 against Carbon's 55, in line with Claude Code running Claude Fable 5.2 (58) and "
        "Claude Opus 5.5 (58), at $6.86 cost per task versus $12.61 and $15.47. On price, GPT-6.2 Astra costs $8/$40 per million tokens, so Neon "
        "is roughly 2.7 times cheaper on input than OpenAI's frontier offering.",
    ),
    (
        "Can I call Gemini 4 Neon through an aggregator?",
        "Yes. OpenRouter's live catalog lists google/gemini-4-neon at $3 per million input and $15 per million output with a $0.15 cached-input "
        "read, matching Google's first-party rate exactly, plus a :batch variant at half price that mirrors Google's Batch tier. A gateway such as "
        "Portkey can put Neon, Carbon, Argon, and non-Google models behind one routing and caching layer, which matters specifically during a "
        "price change because it lets you move traffic between tiers without changing application code.",
    ),
    (
        "When is Gemini 4 Neon not the right choice?",
        "Three cases. For high-volume classification, routing, and summarization, Gemini 3.5 Flash-Lite at $0.30 input and $2.50 output is far "
        "cheaper, and Gemini Decision 1 returns calibrated answers with zero output tokens. For system architecture, multi-file debugging against "
        "tests, formal proofs, and security audits, Gemini 4 Carbon spends more thinking tokens per turn to verify hypotheses and check fixes. "
        "And for everyday coding and interactive applications, Gemini 4 Hydrogen is half the price, has a free tier, and also supports xhigh. "
        "Neon also cannot generate images or audio, does not support the Live API, and has no explicit context caching.",
    ),
]


def build_jsonld(lang, title, desc, body):
    if lang == "en":
        main_id = f"https://apirank.vip/{SLUG}/"
        home = "https://apirank.vip"
        tutorials = "https://apirank.vip/tutorials"
        item = f"https://apirank.vip/{SLUG}/"
    else:
        main_id = f"https://apirank.vip/zh/{SLUG}/"
        home = "https://apirank.vip"
        tutorials = "https://apirank.vip/zh/tutorials"
        item = f"https://apirank.vip/zh/{SLUG}/"

    article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "datePublished": DATE,
        "dateModified": DATE,
        "inLanguage": "en-US" if lang == "en" else "zh-CN",
        "author": {"@type": "Organization", "name": "APIRank", "url": "https://apirank.vip"},
        "publisher": {
            "@type": "Organization",
            "name": "APIRank",
            "logo": {"@type": "ImageObject", "url": "https://apirank.vip/favicon.svg"},
        },
        "mainEntityOfPage": {"@type": "WebPage", "@id": main_id},
    }
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": home},
            {"@type": "ListItem", "position": 2, "name": "Tutorials", "item": tutorials},
            {"@type": "ListItem", "position": 3, "name": title, "item": item},
        ],
    }
    faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in FAQ
        ],
    }
    return article, breadcrumb, faq


def jdump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2)


def assemble(lang):
    body = EN_BODY if lang == "en" else ZH_BODY
    title = EN_TITLE if lang == "en" else ZH_TITLE
    desc = EN_DESC if lang == "en" else ZH_DESC
    article, breadcrumb, faq = build_jsonld(lang, title, desc, body)

    if lang == "en":
        import_path = "../../layouts/BaseLayout.astro"
        canonical = f"https://apirank.vip/tutorials/{SLUG}/"
        alt = f"https://apirank.vip/zh/tutorials/{SLUG}/"
        title_const, desc_const = "enTitle", "enDescription"
        body_const, canonical_const, alt_const = "enBody", "canonicalUrl", "enCanonicalUrl"
        locale = "en"
    else:
        import_path = "../../../layouts/BaseLayout.astro"
        canonical = f"https://apirank.vip/zh/tutorials/{SLUG}/"
        alt = f"https://apirank.vip/tutorials/{SLUG}/"
        title_const, desc_const = "zhTitle", "zhDescription"
        body_const, canonical_const, alt_const = "zhBody", "canonicalUrl", "zhCanonicalUrl"
        locale = "zh"

    assert "`" not in body and "${" not in body, "backtick / ${ in body breaks the template literal"

    parts = []
    parts.append("---")
    parts.append(f"import BaseLayout from '{import_path}'")
    parts.append("")
    parts.append(f"const slug = '{SLUG}';")
    parts.append(f"const {title_const} = {json.dumps(title, ensure_ascii=False)};")
    parts.append(f"const {desc_const} = {json.dumps(desc, ensure_ascii=False)};")
    parts.append(f"const date = '{DATE}';")
    parts.append(f"const locale = '{locale}';")
    parts.append(f"const {canonical_const} = `{canonical}`;")
    parts.append(f"const {alt_const} = `{alt}`;")
    parts.append("")
    parts.append(f"const articleJsonLd = {jdump(article)};")
    parts.append("")
    parts.append(f"const breadcrumbJsonLd = {jdump(breadcrumb)};")
    parts.append("")
    parts.append(f"const faqJsonLd = {jdump(faq)};")
    parts.append("")
    parts.append(f"const {body_const} = `{body}`;")
    parts.append("---")
    parts.append(
        f"<BaseLayout title={{{title_const}}} description={{{desc_const}}} canonicalUrl={{{canonical_const}}} "
        f"ogType=\"article\" datePublished={{date}} {alt_const}={{{alt_const}}} locale={{locale}} type=\"article\">"
    )
    parts.append('  <script type="application/ld+json" set:html={JSON.stringify(articleJsonLd)} />')
    parts.append('  <script type="application/ld+json" set:html={JSON.stringify(breadcrumbJsonLd)} />')
    parts.append('  <script type="application/ld+json" set:html={JSON.stringify(faqJsonLd)} />')
    parts.append(f"  <div set:html={{{{{body_const}}}}} />")
    parts.append("</BaseLayout>")
    parts.append("")
    return "\n".join(parts)


for lang, out in (("en", f"{REPO}/src/pages/tutorials/{SLUG}.astro"),
                  ("zh", f"{REPO}/src/pages/zh/tutorials/{SLUG}.astro")):
    content = assemble(lang)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(content)
    raw = open(out, "rb").read()
    text = raw.decode("utf-8")
    assert raw.count(b"\xef\xbf\xbd") == 0, f"U+FFFD in {out}"
    assert len(re.findall(r"^---$", text, re.M)) == 2, f"fence count != 2 in {out}"
    assert "`;;\n---" not in text, f"double semicolon in {out}"
    print(f"WROTE {out} bytes={len(raw)} fences=2 FFFD=0")
