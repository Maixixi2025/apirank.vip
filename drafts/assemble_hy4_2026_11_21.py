#!/usr/bin/env python3
"""Assemble the Tencent Hunyuan Hy4 EN + ZH .astro tutorial files.

Follows the house template from assemble_neon_2026_11_19.py:
  - backtick body const (const enBody = `...`;)
  - single-brace set:html={enBody}   (gates §15)
  - locale={locale} in the BaseLayout invocation (gates §16)
  - exactly 2 `---` fences (gates §7p)
"""
import json, os, re

REPO = "/root/apirank"
SLUG = "tencent-hy4-flash-api-pricing-2026"
DATE = "2026-11-21"

EN_BODY = open(f"{REPO}/src/_drafts_broken/enbody_hy4.html", encoding="utf-8").read()
ZH_BODY = open(f"{REPO}/src/_drafts_broken/zhbody_hy4.html", encoding="utf-8").read()

EN_TITLE = "Tencent Hunyuan Hy4 flash API Review: $0.035/M"
EN_DESC = ("Tencent Hunyuan Hy4 flash API review: $0.035 per 1M input tokens, native 1M context, "
           "and the license changed from Apache 2.0.")
ZH_TITLE = "腾讯混元 Hy4 flash API 评测：每百万输入 0.035 美元"
ZH_DESC = ("腾讯混元 Hy4 flash API 评测：每百万输入 0.035 美元，原生 100 万上下文；"
           "许可证已从 Apache 2.0 改为含 MaaS 商业条款的 Tencent Hy License。")

FAQ = [
    (
        "How much does Tencent Hunyuan Hy4 flash cost per 1M tokens?",
        "Hy4 flash costs $0.035 per million input tokens and $0.1405 per million output tokens on OpenRouter, "
        "with a cached-read rate of $0.0015 per million. Those are promotional rates carrying a 50% discount on "
        "a list price of $0.07 input, $0.281 output, and $0.003 cached read. Neither OpenRouter nor Tencent's "
        "model card states an end date for the discount. There is no free tier: OpenRouter's live catalog "
        "carries twelve free models in total and none of them are Hy4. The flagship Hy4 is $0.417 input and "
        "$1.2505 output on promotion, $0.834 and $2.501 at list, with the same 1,048,576-token context window.",
    ),
    (
        "Is Hy4 flash cheaper than Claude Haiku 5.5?",
        "Yes, on both directions. At the promotional rate, Hy4 flash input is 65% cheaper than Claude Haiku 5.5's "
        "$0.10 per million, and output is 72% cheaper than its $0.50 per million. At the list rate the gap is "
        "30% cheaper on input and 44% cheaper on output, with cached reads at $0.003 against $0.010. "
        "A request with one million input and one million output tokens costs $18.00 on Gemini 4 Neon, "
        "$0.351 on Hy4 flash at list price, and $0.1755 on the promotional rate. That is a 51x difference on the "
        "same workload, which is why the model you reach for first on high-volume long-context work should not "
        "be your most expensive one.",
    ),
    (
        "What license are Hy4 and Hy4 flash released under?",
        "Hy4 and Hy4 flash ship under the Tencent Hy License, Version 1.0, a modified Apache license. Hy4 preview, "
        "released August 28, 2026, shipped under Apache License 2.0. The Tencent Hy License adds Section 10, "
        "which requires a separate written license from Tencent if you operate a model-as-a-service business "
        "whose aggregate worldwide gross revenue exceeds US$50 million in any consecutive 12-month period, "
        "whether or not that revenue derives from the model, or if you use the model in or for a product or "
        "service with more than 100 million monthly active users in any calendar month. Purely internal use is "
        "exempted under Section 10.3, and the contact address is hy_partners@tencent.com.",
    ),
    (
        "What is the difference between Hy4 and Hy4 flash?",
        "They are different architectures sharing a name, not cut-down versions of one model. Hy4 is 770B total "
        "parameters with 49B active per token, 78 layers, 256 routed experts plus 1 shared expert with the top 8 "
        "routed experts activated, and Gated DeepSeek Sparse Attention with IndexCache. Hy4 flash is 220B total "
        "parameters including 64B of Engram, with 12B active per token, 42 layers, 512 routed experts plus 1 "
        "shared with 16 activated, a hybrid sparse and sliding-window attention layout, and a LatentMoE design "
        "where experts operate in a lower-dimensional latent space. Its KV cache is one twenty-fourth of Hy3 and "
        "one-sixth of Hy4. Both have 1,048,576-token context, a 65,536-token output ceiling, and take text plus "
        "image input.",
    ),
    (
        "How much does it cost to self-host Hy4 flash?",
        "The Hy4 flash BF16 checkpoint is 440.5 GB across 200 files, and the FP8 release used for serving is "
        "287.1 GB, which fits on eight 80 GB H100s. A Q4_K_M GGUF build from AngelSlim is 168.3 GB. The "
        "flagship is much heavier: 1,548.9 GB in BF16 and 786.3 GB in FP8, with a 470.2 GB Q4_K_M GGUF. Tencent "
        "ships an official vLLM image at vllm/vllm-openai:hy4-flash launched with --tensor-parallel-size 8 and "
        "--speculative-config '{\"num_speculative_tokens\":5,\"method\":\"dfly\"}', and a matching SGLang image at "
        "lmsysorg/sglang:hy4-flash with --speculative-algorithm DFLY.",
    ),
    (
        "Can I call Hy4 flash with the OpenAI SDK?",
        "Yes. Both models expose an OpenAI-compatible endpoint, so only the base URL and model slug change. "
        "The recommended sampling is temperature=0.9 and top_p=1.0, and the default reasoning effort is the "
        "deep chain-of-thought mode, so pass reasoning_effort \"no_think\" through "
        "extra_body.chat_template_kwargs for direct responses. Hy4 flash self-hosting additionally requires "
        "--tool-call-parser hy_v4 and --reasoning-parser hy_v4 on the vLLM command line. The OpenRouter "
        "endpoint supports tools, tool_choice, structured outputs, response_format, reasoning, and "
        "include_reasoning; the Together-hosted Hy4 endpoint additionally supports top_p, top_k, logprobs, seed, "
        "and min_p.",
    ),
    (
        "What are the limitations of Hy4 and Hy4 flash?",
        "Three worth planning around. First, Hy4 flash is served by exactly one provider on OpenRouter, Tencent "
        "Cloud, with 99.76% uptime over the last day, so there is no failover path today; Hy4 has two, Tencent "
        "Cloud and Together. Second, neither model is currently available through EU in-region routing, which "
        "matters for European data-residency requirements. Third, the output ceiling is 65,536 tokens against a "
        "1M context window, so long-context reading is fine but very long generation is capped. Tencent's own "
        "model card also names known issues: Hy4 preview ships with a tendency to spend longer than necessary "
        "reasoning through complex tasks and to over-verify its own work, and Hy4's card states a notable gap "
        "remains versus top proprietary models on research-level mathematics, long-horizon coding, model "
        "self-improvement, and advanced visual question answering.",
    ),
    (
        "How does Hy4 flash compare to Gemini 4 and DeepSeek?",
        "Hy4 flash is dramatically cheaper than Google's frontier tier: Gemini 4 Neon is $3.00 input and $15.00 "
        "output per million, Gemini 4 Hydrogen is $1.50 and $7.50, and Gemini 3.5 Flash-Lite is $0.30 and $2.50. "
        "Against the closest open-weight peers at 1M context with image input, DeepSeek-V4.1 Flash batch is "
        "$0.035 input and $0.149 output, GLM-5.3 Flash is $0.0399 and $0.0784, and GLM-5.3 Flash batch is "
        "$0.023 and $0.068, so the field below $0.05 input is crowded and the differentiation is output price and "
        "tooling rather than input price alone. Tencent's own WorkIndex benchmark puts Hy4 flash at 42.1 versus "
        "Hy4 preview's 39.7, at one thirteenth the cost per task, though that is a vendor-reported internal "
        "benchmark rather than independent verification.",
    ),
    (
        "Does Hy4 flash reduce output tokens?",
        "Yes, and it is a token-efficiency gain rather than a price gain. Tencent's model card states that "
        "post-training reinforcement learning cuts average end-to-end output tokens by 50%, and that combining "
        "megakernels, 4-bit quantization, and the DFly2 speculative drafter pushes decoding speed past 150 "
        "tokens per second. This matters for comparisons because if a rival model emits twice as many output "
        "tokens for the same answer, the difference shows up in the output column of any cost calculation for "
        "reasons that have nothing to do with the rate card. It also means leaving the default deep reasoning "
        "mode on for high-volume traffic is the easiest way to give back most of the price advantage.",
    ),
    (
        "Where can I access Hy4 and Hy4 flash?",
        "On OpenRouter, Hy4 flash is served only by Tencent Cloud, and Hy4 by Tencent Cloud plus Together. "
        "DeepInfra separately serves tencent/Hy4-preview on its own OpenAI-compatible API at $0.834 input and "
        "$2.501 output per million with a $0.042 cached-read rate, matching the rate OpenRouter lists for the "
        "preview checkpoint, so it is a genuine second provider rather than a reseller of the same endpoint. "
        "OpenRouter also notes that neither model is currently available through EU in-region routing. You can "
        "also self-host either model from Hugging Face, ModelScope, or GitCode weights with vLLM or SGLang.",
    ),
]


def build_jsonld(lang, title, desc):
    if lang == "en":
        home = "https://apirank.vip"
        tutorials = "https://apirank.vip/tutorials"
        item = f"https://apirank.vip/tutorials/{SLUG}/"
        main_id = item
        in_lang = "en-US"
    else:
        home = "https://apirank.vip"
        tutorials = "https://apirank.vip/zh/tutorials"
        item = f"https://apirank.vip/zh/tutorials/{SLUG}/"
        main_id = item
        in_lang = "zh-CN"

    article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "datePublished": DATE,
        "dateModified": DATE,
        "inLanguage": in_lang,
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
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in FAQ
        ],
    }
    return article, breadcrumb, faq


def render(lang, title, desc, body):
    article, breadcrumb, faq = build_jsonld(lang, title, desc)
    body_const = "enBody" if lang == "en" else "zhBody"
    if lang == "en":
        canonical = f"https://apirank.vip/tutorials/{SLUG}/"
        en_canonical = f"https://apirank.vip/zh/tutorials/{SLUG}/"
        locale = "en"
    else:
        canonical = f"https://apirank.vip/zh/tutorials/{SLUG}/"
        en_canonical = f"https://apirank.vip/tutorials/{SLUG}/"
        locale = "zh"

    imp = ("../../layouts/BaseLayout.astro" if lang == "en" else "../../../layouts/BaseLayout.astro")
    title_const = "enTitle" if lang == "en" else "zhTitle"
    desc_const = "enDescription" if lang == "en" else "zhDescription"
    other_const = "enCanonicalUrl" if lang == "en" else "zhCanonicalUrl"

    parts = []
    parts.append("---")
    parts.append(f"import BaseLayout from '{imp}'")
    parts.append("")
    parts.append(f"const slug = '{SLUG}';")
    parts.append(f"const {title_const} = {json.dumps(title, ensure_ascii=False)};")
    parts.append(f"const {desc_const} = {json.dumps(desc, ensure_ascii=False)};")
    parts.append(f"const date = '{DATE}';")
    parts.append(f"const locale = '{locale}';")
    parts.append(f"const canonicalUrl = `{canonical}`;")
    parts.append(f"const {other_const} = `{en_canonical}`;")
    parts.append("")
    parts.append("const articleJsonLd = " + json.dumps(article, ensure_ascii=False, indent=2) + ";")
    parts.append("")
    parts.append("const breadcrumbJsonLd = " + json.dumps(breadcrumb, ensure_ascii=False, indent=2) + ";")
    parts.append("")
    parts.append("const faqJsonLd = " + json.dumps(faq, ensure_ascii=False, indent=2) + ";")
    parts.append("")
    parts.append(f"const {body_const} = `{body}`;")
    parts.append("---")
    parts.append(
        f"<BaseLayout title={{{title_const}}} description={{{desc_const}}} canonicalUrl={{canonicalUrl}} ogType=\"article\" "
        f"datePublished={{date}} {other_const}={{{other_const}}} locale={{locale}} type=\"article\">"
    )
    parts.append('  <script type="application/ld+json" set:html={JSON.stringify(articleJsonLd)} />')
    parts.append('  <script type="application/ld+json" set:html={JSON.stringify(breadcrumbJsonLd)} />')
    parts.append('  <script type="application/ld+json" set:html={JSON.stringify(faqJsonLd)} />')
    parts.append(f'  <div set:html={{{body_const}}} />')
    parts.append("</BaseLayout>")
    parts.append("")
    return "\n".join(parts)


en_out = f"{REPO}/src/pages/tutorials/{SLUG}.astro"
zh_out = f"{REPO}/src/pages/zh/tutorials/{SLUG}.astro"

open(en_out, "w", encoding="utf-8").write(render("en", EN_TITLE, EN_DESC, EN_BODY))
open(zh_out, "w", encoding="utf-8").write(render("zh", ZH_TITLE, ZH_DESC, ZH_BODY))

for p in (en_out, zh_out):
    print(f"wrote {p}  {os.path.getsize(p)} bytes")

# ---- self-checks (gates §13 / §15 / §16) ----
for p, bc in ((en_out, "enBody"), (zh_out, "zhBody")):
    c = open(p, encoding="utf-8").read()
    assert len(re.findall(r"^---$", c, re.M)) == 2, f"{p}: fence count != 2"
    assert f"const {bc} = `" in c, f"{p}: missing backtick body const"
    inner = c.split(f"const {bc} = `")[1].split("`;\n---")[0]
    assert inner.count("`") == 0, f"{p}: backtick inside body"
    assert c.count("`") == 6, f"{p}: expected 6 backticks (body const pair + 2 canonical pairs), got {c.count('`')}"
    assert open(p, "rb").read().count(b"\xef\xbf\xbd") == 0, f"{p}: U+FFFD"
    m = re.search(r"<div set:html=(.*?)\s*/>", c)
    assert m and m.group(1) == "{" + bc + "}", f"{p}: set:html form = {m.group(1) if m else None}"
    lm = re.search(r"locale=\{([^}]*)\}", c)
    assert lm and lm.group(1) == "locale", f"{p}: locale prop = {lm.group(1) if lm else None}"
    assert c.count("application/ld+json") == 3, f"{p}: ld+json count"
    assert "<h1" in inner, f"{p}: no h1 in body"
    assert len(re.findall(r'<h2 id="[^"]+">', inner)) == 10, f"{p}: h2 count"
    print(f"  OK {os.path.basename(p)}: fences=2 body-const=backtick set:html={{{bc}}} locale={{locale}} h2=10")
