#!/usr/bin/env python3
# Assemble the ZH .astro for brave-search-api-review-2026 from the gated ZH body.
# Never uses write_file for the HTML itself (the 2026-11-10 corruption pitfall).
import json, os, re

SLUG = 'brave-search-api-review-2026'
DATE = '2026-11-14'
ZH_TITLE = "Brave Search API 2026 评测：$5/1K 起的独立索引"
ZH_DESC = ("Brave Search API 评测：每 1000 次请求 5 美元，自有搜索索引，提供 LLM Context 与 Goggles 重排序；"
           "必应搜索 API 已于 2025 年 8 月退役，Google CSE 将于 2027 年 1 月停服。")

BODY = '/root/apirank/src/_drafts_broken/zhbody_brave_search_api_2026.html'
OUT = '/root/apirank/src/pages/zh/tutorials/brave-search-api-review-2026.astro'

body = open(BODY, encoding='utf-8').read()

# (EN question, ZH question, ZH answer) — the answers restate only facts verified
# against Brave/Microsoft/Google primary sources on 2026-11-15.
FAQ = [
    ("How much does the Brave Search API cost?",
     "Brave Search API 怎么收费？",
     "Brave Search API 有三个自助产品，按不同的计价轴收费。Search 档是每 1,000 次请求 5 美元，容量上限每秒 50 次查询。Answers 档是每 1,000 次请求 4 美元，外加每百万输入输出 token 5 美元，容量上限每秒 2 次查询。Enterprise 走合同制，条款自定义。每个付费档位都包含每月 5 美元免费额度，自动抵扣到账户，可覆盖一千次 Search 查询。Brave 卖的是预付额度而不是订阅，所以自助档位没有月费；同时也接受 Base 上的 USDC x402 微支付，作为无卡片的替代方案。"),
    ("What happened to the Google and Bing search APIs?",
     "Google 和 Bing 的搜索 API 现在什么状态？",
     "两个第一方替代品都已经关闭或正在关闭。微软自己的开发者文档写明：“Public Bing Search and Bing Custom Search APIs were retired on 11th August 2025.”Bing Web Search 概览页现在带归档与退役标记。Google 则把 Custom Search JSON API 对新客户关闭，并声明定价“applies only to existing Custom Search JSON API customers until the service discontinuation on January 1, 2027”，即老客户每天 100 次免费查询，超出后每 1,000 次 5 美元，每天上限 1 万次。这就是为什么市场收窄到只剩一家仍在运营自己索引的厂商。"),
    ("What is the LLM Context endpoint and how do I use it?",
     "LLM Context 端点是什么，怎么调用？",
     "LLM Context 是 Brave 面向 agent 的端点，地址是 GET 或 POST https://api.search.brave.com/res/v1/llm/context，与面向人类的网页搜索端点 /res/v1/web/search 是两个不同产品。它不返回标题和摘要，而是返回为模型消费做过优化、排序过的预抽取片段，覆盖文本、表格、代码、JSON、论坛帖和视频字幕。鉴权用 X-Subscription-Token 头而不是 Authorization: Bearer，所以通用 OpenAI 兼容客户端需要一个改写头。你用 maximum_number_of_tokens 控制返回体量（1,024 到 32,768，默认 8,192），用 maximum_number_of_tokens_per_url 控制单 URL 上限（512 到 8,192，默认 4,096），用 context_threshold_mode 过滤相关性（strict、balanced、lenient 或 disabled），再用 enable_source_metadata 追加来源元数据，包括 fetched_content_timestamp。"),
    ("Can I train a model or store Brave Search API results?",
     "能用 Brave Search API 的结果训练模型或存储结果吗？",
     "默认条款下不可以。服务条款第 (i) 条禁止存储或缓存搜索结果，只有运行客户应用所必需的临时存储除外；第 (xiii) 条禁止“use the Search Results to create, evaluate, train, re-train, fine-tune, benchmark or otherwise improve artificial intelligence models or services offered by Customer or third parties”。所以你可以拿结果给模型做 grounding，但不能用它们构建数据集、微调，甚至拿来做模型基准。Brave 的 FAQ 给出出口：“Can I store results or use them to train models? Yes, with a custom plan.”也就是说这需要单独谈一份带存储权的合同。"),
    ("Is Brave Search API really private, and what does Zero Data Retention cover?",
     "Brave Search API 真的隐私吗？Zero Data Retention 覆盖什么？",
     "要分两层看。查询路径上是结构性的：每个查询都在 Brave 自己运营的端到端基础设施上完成，没有第三方可以留存。Brave 把这叫“架构级”ZDR，而不是合同补丁。但计费日志不是这样。隐私声明（2026 年 11 月 3 日更新）写明，通过客户账户提交的搜索查询记录“is retained for a maximum of 90 days for the purpose of billing Search API account holders and for troubleshooting”。完整的 Zero Data Retention 是可选项，隐私声明自己的数据表把它标为 Enterprise 客户专属，且“subject to Brave's legal obligations”。如果你的要求是包括 Brave 在内任何地方都不存在查询日志，你需要的是 Enterprise 档位。另外所有档位都必须提供支付信息，Brave 说这是“to help us safeguard against misuse of the service”；x402 微支付是替代路径，但交易会公开、永久地记录在 Base 链上。"),
    ("How does Brave Search API compare to Exa, Tavily, and Google CSE?",
     "和 Exa、Tavily、Google CSE 相比，Brave Search API 是什么水平？",
     "按每 1,000 次请求算：Search 档 5 美元，Answers 档 4 美元加每百万 token 5 美元；Exa 的基础价是 Lite 4 美元、Search 7 美元、Auto 12 美元每 1,000 次请求，超出 10 条结果后每条再加 1 美元；Tavily 是 1 credit 一次、每 credit 0.008 美元、每月免费 1,000 credits；Google CSE 每天 100 次免费，之后每 1,000 次 5 美元、每天上限 1 万次，但 2027 年 1 月 1 日停用。功能面上 Brave 有别的家没有的东西：LLM Context（1,024 到 32,768 token，含表格、代码、JSON 和字幕）、Goggles 按自定义域名集合重排序、MCP server 以及 x402 支付。检索质量上，Brave 自己的 FreshQA 基准是 85.3% 准确率、每 1,000 题全含成本 18 美元，对照 Parallel Advanced 79.0% / 49 美元、Exa 78.0% / 84 美元、Tavily 78.0% / 89 美元——这是厂商自跑基准，读的时候要记得这一点。"),
]

zh_faq_jsonld = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
        {"@type": "Question", "name": zq,
         "acceptedAnswer": {"@type": "Answer", "text": za}}
        for (_eq, zq, za) in FAQ
    ],
}

article = {
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": ZH_TITLE,
    "description": ZH_DESC,
    "datePublished": DATE,
    "dateModified": DATE,
    "inLanguage": "zh-CN",
    "author": {"@type": "Organization", "name": "APIRank", "url": "https://apirank.vip"},
    "publisher": {
        "@type": "Organization",
        "name": "APIRank",
        "logo": {"@type": "ImageObject", "url": "https://apirank.vip/favicon.svg"},
    },
    "mainEntityOfPage": {
        "@type": "WebPage",
        "@id": f"https://apirank.vip/zh/{SLUG}/",
    },
}

breadcrumb = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "首页", "item": "https://apirank.vip"},
        {"@type": "ListItem", "position": 2, "name": "教程", "item": "https://apirank.vip/zh/tutorials"},
        {"@type": "ListItem", "position": 3, "name": ZH_TITLE, "item": f"https://apirank.vip/zh/{SLUG}/"},
    ],
}

# --- safety assertions on the body before it becomes a template literal ---
assert '`' not in body, 'body contains a backtick'
assert '${' not in body, 'body contains ${'
assert body.count('\ufffd') == 0, 'body contains U+FFFD'
seq = sorted([(m.start(), '“') for m in re.finditer('“', body)] +
              [(m.start(), '”') for m in re.finditer('”', body)])
depth = 0
for _, ch in seq:
    depth += 1 if ch == '“' else -1
    assert depth >= 0, 'closer before opener'
assert depth == 0, f'unbalanced curly quotes, depth {depth}'

zh_faq_text = json.dumps(zh_faq_jsonld, ensure_ascii=False, indent=2)
assert '`' not in zh_faq_text and '${' not in zh_faq_text

out = f"""---
import BaseLayout from '../../../layouts/BaseLayout.astro'

const slug = '{SLUG}';
const zhTitle = {json.dumps(ZH_TITLE, ensure_ascii=False)};
const zhDescription = {json.dumps(ZH_DESC, ensure_ascii=False)};
const date = '{DATE}';
const locale = 'zh';
const canonicalUrl = `https://apirank.vip/zh/tutorials/${{slug}}/`;
const zhCanonicalUrl = `https://apirank.vip/tutorials/${{slug}}/`;

const articleJsonLd = {json.dumps(article, ensure_ascii=False, indent=2)};

const breadcrumbJsonLd = {json.dumps(breadcrumb, ensure_ascii=False, indent=2)};

const faqJsonLd = {zh_faq_text};

const zhBody = `{body}`;
---
<BaseLayout title={{zhTitle}} description={{zhDescription}} canonicalUrl={{canonicalUrl}} ogType="article" datePublished={{date}} zhCanonicalUrl={{zhCanonicalUrl}} locale={{locale}} type="article">
  <script type="application/ld+json" set:html={{JSON.stringify(articleJsonLd)}} />
  <script type="application/ld+json" set:html={{JSON.stringify(breadcrumbJsonLd)}} />
  <script type="application/ld+json" set:html={{JSON.stringify(faqJsonLd)}} />
  <div set:html={{zhBody}} />
</BaseLayout>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out)
raw = open(OUT, 'rb').read()
assert raw.count(b'\xef\xbf\xbd') == 0, 'U+FFFD in output'
assert len(re.findall(r'^---$', out, re.M)) == 2, 'frontmatter fence count != 2'
print('WROTE', OUT, len(out), 'bytes')
print('fences:', len(re.findall(r'^---$', out, re.M)), '| FFFD:', raw.count(b'\xef\xbf\xbd'),
      '| body backticks:', body.count('`'), '| ${:', body.count('${'))
print('zhTitle:', len(ZH_TITLE), '+10 =', len(ZH_TITLE) + 10)
print('zhDesc:', len(ZH_DESC))
print('FAQ questions:', len(zh_faq_jsonld['mainEntity']))
