#!/usr/bin/env python3
"""Assemble EN + ZH .astro for the Requesty article (apirank add-provider 2026-11-20).

Deliberately uses str.replace / concatenation, NOT f-strings, for the Astro
template region (gates §16: `{{{locale}}}` renders `locale={en}`).
"""
import json, re, os

REPO = "/root/apirank"
SLUG = "requesty-api-review-2026"
DATE = "2026-11-20"

EN_T = "Requesty API Review: 787 Models, 5% Markup"
EN_D = "Requesty LLM gateway review: 787 models, 5% markup, 41 providers, EU residency. The only gateway exposing per-model training flags."
ZH_T = "Requesty API 评测：787 个模型、5% 加价与训练标志位"
ZH_D = "Requesty 中转站评测：787 个模型、41 家 provider、5% 加价、欧盟数据驻留，以及唯一公开逐模型训练标志位的 API 网关。"

EN_BODY = open(f"{REPO}/drafts/_req_en_body.html", encoding="utf-8").read()
ZH_BODY = open(f"{REPO}/drafts/_req_zh_body.html", encoding="utf-8").read()

FAQ_EN = [
    ("What does Requesty charge on top of model prices?",
     "Requesty adds a flat 5% to the base model provider cost. Its pricing page states: \"We add 5% to the base model provider cost. For example, if a model costs $10/1M tokens, you pay $10.50/1M tokens. No hidden fees.\" There is no per-seat pricing and no minimum commitment. OpenRouter, by contrast, charges 5.5% on Standard and 8% on Business when you buy credits, and exempts the first $25,000 per month of list-price inference routed through bring-your-own-keys."),
    ("How many models does Requesty actually offer?",
     "The live catalog at GET https://router.requesty.ai/v1/models returned 787 model entries across 41 provider prefixes when this review was written, including Vertex, Azure, Bedrock, DeepInfra, Novita, Nebius, Anthropic, Fireworks, Together, Mistral, xAI, NVIDIA, Groq, Scaleway, Zhipu, Alibaba, TypeSafe, Perplexity and Cloudflare. A separate endpoint, GET /v1/models/managed, lists 182 managed policy names that let Requesty pick the provider and fail over automatically. Requesty's own marketing uses the rounded figures of 600+ models and 30+ providers, and additionally claims 70,000+ developers and 90+ billion tokens daily."),
    ("Does Requesty train on my data?",
     "No. Requesty's terms of service state that on any paid plan it is absolute that Requesty never trains on your data, for any model in the catalogue, in any configuration. Requesty's own training use is limited to free plan accounts, and administrators can exclude the affected models org-wide with Approved Models. Where a model provider itself trains on prompts, Requesty labels that model a Training Permitted Model, and every model labeled that way is offered free of charge. Five models in the live catalog carry the data_used_for_training flag, all NVIDIA models priced at zero."),
    ("What is the difference between a free model and a Training Permitted Model?",
     "They are different categories, and the catalog keeps them separate. Eight models are priced at zero in the live catalog. Five of them, all NVIDIA models, are also flagged data_used_for_training, meaning their provider may train on your prompts under NVIDIA's API trial terms. The other three, google/gemma-4-31b-it, mistral/leanstral-1-5 and novita/ling-3.1-flash, are free but are not flagged for training. The flag is therefore independent of price, and the rule worth remembering is that free plus training-permitted is its own category, not a synonym for free."),
    ("Is EU data residency really free?",
     "Not quite. Requesty's gateway runs in Frankfurt on AWS eu-central-1, and the EU base URL keeps Requesty's own routing, logging, caching and analytics inside the EU. But the docs are explicit that the EU endpoint alone only guarantees Requesty's processing stays in the EU; to keep data from leaving the EU you must also route to an EU-hosted model such as the managed policy claude-sonnet-5-5@eu. That second layer is not free: of the 18 models that have both a global and an @eu id, 17 price the EU version at exactly 1.10 times the global rate, for example vertex/gemini-4-neon at $3/$15 per 1M tokens globally versus $3.30/$16.50 at @eu."),
    ("Does Requesty support decision models, and why is the output price zero?",
     "Yes. Requesty exposes decision models through POST https://router.requesty.ai/v1/systemone, which returns typed answers with probability distributions instead of prose. The catalog carries typesafe/jev-1.14.0 at $0.042 per 1M input tokens, azure/decision-1 at $0.042, perplexity/pplx-decider-v1-27b at $0.04, cloudflare/clef-flash at $0.09 and cloudflare/clef at $0.24. All of them have an output price of $0 because they are classifiers: the answer is a typed label plus a confidence distribution, so there is no generated text to bill for. For a classification pipeline, the input rate is the entire cost."),
]

FAQ_ZH = [
    ("Requesty 在模型价格之上收多少费用？",
     "Requesty 在基础模型 provider 成本上统一加 5%。价格页原话是：「我们在基础模型 provider 成本上加 5%。例如某模型每百万 token 10 美元，你付每百万 10.50 美元。没有隐藏费用。」不按人头收费，也没有最低消费承诺。OpenRouter 则是买 credits 时收费，Standard 5.5%、Business 8%，且每月前 25,000 美元官价推理通过自带密钥走时完全不收 OpenRouter 费用。"),
    ("Requesty 到底提供多少模型？",
     "本次评测当天，实时目录 GET https://router.requesty.ai/v1/models 返回 787 条记录，分布在 41 个 provider 前缀下，涵盖 Vertex、Azure、Bedrock、DeepInfra、Novita、Nebius、Anthropic、Fireworks、Together、Mistral、xAI、NVIDIA、Groq、Scaleway、智谱、阿里、TypeSafe、Perplexity、Cloudflare 等。另一个端点 GET /v1/models/managed 列出 182 个托管策略名，由 Requesty 自行挑选 provider 并自动故障转移。厂商宣传用的是「600+ 模型、30+ provider」的整数说法，另外还宣称 70,000+ 开发者、日均 90B+ token。"),
    ("Requesty 会拿我的数据去训练吗？",
     "不会。Requesty 服务条款明确写着：在任何付费套餐下，Requesty 无论目录中的任何模型、任何配置，都不会拿你的数据训练。Requesty 自身的训练用途仅限于免费套餐账户，管理员可用 Approved Models 在组织范围内排除相关模型。当模型厂商本身会在 prompt 上训练时，Requesty 会把该模型标记为「Training Permitted Model（允许训练模型）」，并且所有这样标记的模型一律免费提供。实时目录中有 5 个模型带 data_used_for_training 标志，全部是价格为零的 NVIDIA 模型。"),
    ("免费模型和允许训练的模型有什么区别？",
     "这是两类不同的东西，目录把它们分得很清楚。实时目录里价格为 0 的模型有 8 个，其中 5 个是 NVIDIA 模型，同时被标记 data_used_for_training，意味着其厂商可能依据 NVIDIA API 试用条款拿你的 prompt 训练；另外 3 个——google/gemma-4-31b-it、mistral/leanstral-1-5、novita/ling-3.1-flash——免费但没有被标记为允许训练。可见标志位与价格是正交的，真正的规则是：免费且允许训练本身就是单独的一类，而不是「免费」的同义词。"),
    ("欧盟数据驻留要额外付费吗？",
     "基本是的。Requesty 网关跑在法兰克福（AWS eu-central-1），EU 基础地址让 Requesty 自身的路由、日志、缓存与分析留在欧盟。但文档说得很清楚：只用 EU 端点只能保证 Requesty 的处理留在欧盟；要确保数据绝不离开欧盟，还必须路由到 EU 托管的模型，例如托管策略 claude-sonnet-5-5@eu。而这第二层并不免费：同时存在全局 ID 与 @eu ID 的 18 个模型中，有 17 个的 EU 版本价格恰好是全局价的 1.10 倍，例如 vertex/gemini-4-neon 全局 $3/$15，@eu 版本 $3.30/$16.50。"),
    ("Requesty 支持决策模型吗？为什么输出价是 0？",
     "支持。Requesty 用 POST https://router.requesty.ai/v1/systemone 暴露决策模型，返回带概率分布的结构化答案而不是散文。目录收录 typesafe/jev-1.14.0（每百万输入 0.042 美元）、azure/decision-1（0.042 美元）、perplexity/pplx-decider-v1-27b（0.04 美元）、cloudflare/clef-flash（0.09 美元）、cloudflare/clef（0.24 美元）。它们的输出价全是 $0，因为这些是分类器：产出是类型化标签加置信度分布，没有生成文本可计费。决策模型的「输出」是元数据，所以给分类流水线做预算时，输入费率就是全部成本。"),
]


def build_jsonld(title, desc, locale):
    canonical = f"https://apirank.vip/{'zh/' if locale == 'zh' else ''}tutorials/{SLUG}/"
    other = f"https://apirank.vip/{'' if locale == 'zh' else 'zh/'}tutorials/{SLUG}/"
    article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "datePublished": DATE,
        "dateModified": DATE,
        "inLanguage": "zh-CN" if locale == "zh" else "en-US",
        "author": {"@type": "Organization", "name": "APIRank", "url": "https://apirank.vip"},
        "publisher": {
            "@type": "Organization",
            "name": "APIRank",
            "logo": {"@type": "ImageObject", "url": "https://apirank.vip/favicon.svg"},
        },
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
    }
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://apirank.vip"},
            {"@type": "ListItem", "position": 2, "name": "Tutorials", "item": "https://apirank.vip/tutorials"},
            {"@type": "ListItem", "position": 3, "name": title, "item": canonical},
        ],
    }
    faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in (FAQ_ZH if locale == "zh" else FAQ_EN)
        ],
    }
    return article, breadcrumb, faq, canonical, other


def assemble(locale):
    is_zh = locale == "zh"
    title = ZH_T if is_zh else EN_T
    desc = ZH_D if is_zh else EN_D
    body = ZH_BODY if is_zh else EN_BODY
    body_const = "zhBody" if is_zh else "enBody"
    title_const = "zhTitle" if is_zh else "enTitle"
    desc_const = "zhDescription" if is_zh else "enDescription"
    loc_const = "zh" if is_zh else "en"
    canon_const = "zhCanonicalUrl" if is_zh else "enCanonicalUrl"
    # Canonical for THIS locale lives in canonicalUrl; the other locale in the alt const.
    article, breadcrumb, faq, canonical, other = build_jsonld(title, desc, locale)

    import_path = "../../../layouts/BaseLayout.astro" if is_zh else "../../layouts/BaseLayout.astro"

    out = []
    out.append("---")
    out.append("import BaseLayout from '" + import_path + "'")
    out.append("")
    out.append("const slug = '" + SLUG + "';")
    out.append("const " + title_const + " = " + json.dumps(title, ensure_ascii=False) + ";")
    out.append("const " + desc_const + " = " + json.dumps(desc, ensure_ascii=False) + ";")
    out.append("const date = '" + DATE + "';")
    out.append("const locale = '" + loc_const + "';")
    out.append("const canonicalUrl = `" + canonical + "`;")
    out.append("const " + canon_const + " = `" + other + "`;")
    out.append("")
    out.append("const articleJsonLd = " + json.dumps(article, ensure_ascii=False, indent=2) + ";")
    out.append("")
    out.append("const breadcrumbJsonLd = " + json.dumps(breadcrumb, ensure_ascii=False, indent=2) + ";")
    out.append("")
    out.append("const faqJsonLd = " + json.dumps(faq, ensure_ascii=False, indent=2) + ";")
    out.append("")
    out.append("const " + body_const + " = `" + body + "`;")
    out.append("---")
    # Template region built with concatenation (NOT f-strings) — gates §16.
    out.append(
        '<BaseLayout title={' + title_const + '} description={' + desc_const
        + '} canonicalUrl={canonicalUrl} ogType="article" datePublished={date} '
        + canon_const + '={' + canon_const + '} locale={locale} type="article">'
    )
    out.append('  <script type="application/ld+json" set:html={JSON.stringify(articleJsonLd)} />')
    out.append('  <script type="application/ld+json" set:html={JSON.stringify(breadcrumbJsonLd)} />')
    out.append('  <script type="application/ld+json" set:html={JSON.stringify(faqJsonLd)} />')
    out.append('  <div set:html={' + body_const + '} />')
    out.append("</BaseLayout>")
    out.append("")
    return "\n".join(out)


for loc, rel in (("en", f"src/pages/tutorials/{SLUG}.astro"), ("zh", f"src/pages/zh/tutorials/{SLUG}.astro")):
    src = assemble(loc)
    path = os.path.join(REPO, rel)
    open(path, "w", encoding="utf-8").write(src)
    # --- self checks (gates §13 / §15 / §16) ---
    c = open(path, encoding="utf-8").read()
    assert len(re.findall(r'^---$', c, re.M)) == 2, f"{path}: fence count"
    assert ("const " + ("zhBody" if loc == "zh" else "enBody") + " = `") in c, f"{path}: body const"
    body_name = "zhBody" if loc == "zh" else "enBody"
    seg = c.split("const " + body_name + " = `")[1].split("`;\n---")[0]
    assert seg.count("`") == 0, f"{path}: backtick inside body"
    assert "${" not in seg, f"{path}: ${{ inside body"
    assert open(path, "rb").read().count(b"\xef\xbf\xbd") == 0, f"{path}: U+FFFD"
    m = re.search(r'<div set:html=(.*?)\s*/>', c)
    assert m, f"{path}: no set:html div"
    assert m.group(1) == "{" + body_name + "}", f"{path}: DOUBLE-BRACE set:html -> {m.group(1)}"
    lm = re.search(r'locale=\{([^}]*)\}', c)
    assert lm and lm.group(1) == "locale", f"{path}: BROKEN locale prop -> {lm.group(1) if lm else None}"
    assert c.count('application/ld+json') == 3, f"{path}: jsonld count"
    print("OK", rel, len(c), "bytes")

# Compare BaseLayout invocation against a known-good deployed sibling
GOOD_EN = f"{REPO}/src/pages/tutorials/gemini-4-neon-api-pricing-2026.astro"
GOOD_ZH = f"{REPO}/src/pages/zh/tutorials/gemini-4-neon-api-pricing-2026.astro"
def layout(p):
    m = re.search(r'<BaseLayout[^>]*>', open(p, encoding="utf-8").read(), re.S)
    assert m, f"no BaseLayout tag in {p}"
    return m.group(0)
for good, p in (
    (GOOD_EN, f"{REPO}/src/pages/tutorials/{SLUG}.astro"),
    (GOOD_ZH, f"{REPO}/src/pages/zh/tutorials/{SLUG}.astro"),
):
    a, b = layout(good), layout(p)
    pa = dict(re.findall(r'(\w+)=\{([^}]*)\}', a))
    pb = dict(re.findall(r'(\w+)=\{([^}]*)\}', b))
    assert pa.keys() == pb.keys(), f"{p}: prop mismatch {pa.keys()} vs {pb.keys()}"
    assert pb["locale"] == "locale", f"{p}: locale prop is {pb['locale']!r}"
    print("PROPS", p.split("/")[-1], "OK ->", list(pb.keys()))
print("ASSEMBLE DONE")
