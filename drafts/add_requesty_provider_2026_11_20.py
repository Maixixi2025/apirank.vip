#!/usr/bin/env python3
"""Add the Requesty provider entry to apirank src/data/providers.json (2026-11-20).

Unicode-preserving write (ensure_ascii=False) per the 2026-08-31 rule.
Does NOT touch any other entry.
"""
import json, shutil, os

P = "/root/apirank/src/data/providers.json"
raw = open(P, encoding="utf-8").read()
provs = json.loads(raw)
assert isinstance(provs, list), "providers.json root must be a list"
assert not any(p.get("id") == "requesty" for p in provs), "requesty already present"

entry = {
    "id": "requesty",
    "name": "Requesty",
    "nameCn": "Requesty",
    "category": "aggregator",
    "website": "https://www.requesty.ai",
    "apiDocs": "https://docs.requesty.ai",
    "affiliateUrl": "",
    "affiliateAvailable": False,
    "models": [
        "OpenAI GPT-6.x / GPT-6.2 Astra / Sol / Luna",
        "Anthropic Claude Fable 5.1 / 5.2 / Sonnet 5.5 / Haiku 5.5",
        "Google Gemini 4 Neon / Carbon / Hydrogen / Argon",
        "Decision models: Jev 1.14, Cloudflare Clef, Perplexity Decider, Azure Decision 1",
        "Meta Llama / DeepSeek / Mistral / xAI Grok / Qwen / GLM / Kimi",
        "Open-weight models: NVIDIA Nemotron 3, Gemma 4, Mistral Leanstral",
        "787 model endpoints from 41 providers via one OpenAI-compatible API"
    ],
    "modelCount": 787,
    "pricing": {
        "input": "免费层: $0,每天 200 次请求(仅免费模型);按量付费: 模型官价 + 5% 加价,无按人头收费、无最低消费承诺",
        "output": "同输入计费规则;EU 模型多数加价 10%(如 Gemini 4 Neon $3/$15 → @eu $3.30/$16.50);决策模型输出价 $0"
    },
    "pricingEN": {
        "input": "Free tier: $0, 200 requests/day (free models only); Pay-as-you-go: model list price + 5% markup, no per-seat pricing, no minimum commitment",
        "output": "Same rules as input; EU model variants priced at a 10% premium on 17 of 18 priced pairs; decision models are $0 output",
        "markup": "5% on base model provider cost, no hidden fees",
        "freeTier": "$0, 200 requests/day",
        "enterprise": "Custom pricing; SSO, full RBAC, audit logs, approved-model whitelist, guardrails + PII detection, service accounts, custom SLAs"
    },
    "freeTier": "每天 200 次请求,仅限免费模型;无需信用卡;免费模型限新组织 200 次/天、20 次/分钟,付费组织 1,000 次/天、60 次/分钟",
    "freeTierEN": "200 requests/day on free models; no credit card required; new orgs 200 req/day + 20 req/min, paying orgs 1,000 req/day + 60 req/min",
    "paidModel": "按量付费 = 模型官价 + 5%(例: 官价 $10/M → 实付 $10.50/M);Enterprise 合同制",
    "paidModelEN": "Pay-as-you-go = model list price + 5% (e.g. $10/M list becomes $10.50/M); Enterprise contract",
    "availabilityCN": "⚠️ 需代理(纯托管 SaaS,无自部署版本;国内网络访问 router.requesty.ai 需代理)",
    "availabilityEN": "⚠️ Proxy required (hosted SaaS only, no self-hosted edition; mainland China needs a proxy to reach router.requesty.ai)",
    "speedRank": 4,
    "priceRank": 3,
    "overallRank": 9,
    "highlights": [
        "🎯 唯一在公开模型目录里逐模型标注训练/留存标志位的中转站:GET /v1/models 每条记录带 data_used_for_training、data_retention_days、privacy_comments",
        "787 个模型端点 / 41 家 provider,另提供 182 个托管策略名自动选路与故障转移",
        "5% 统一加价、无按人头收费、无最低消费承诺;OpenRouter 为买 credits 收 5.5%/8%",
        "欧盟数据驻留:网关在法兰克福(AWS eu-central-1),EU 端点 + EU 模型两层才构成完整驻留",
        "决策模型专用端点 POST /v1/systemone,同时支持 Jev / Clef / Perplexity Decider / GPT-6-Luna / Azure Decision 1",
        "Auto Routing(beta):决策模型读首条消息选路,会话内固定模型,厂商自报编码场景最高省 43% 成本",
        "自动缓存按 provider 层生效(Anthropic 类自动加缓存断点),官方称最高省 90% 输入费",
        "每 API key / 服务账号级月度消费上限 + 管理 API;限流按在途并发数而非每分钟请求数",
        "BYOK 支持 OpenAI / Anthropic / Google AI Studio / Vertex AI 服务账号 / Mistral / xAI,可放进 fallback 策略"
    ],
    "highlightsEN": [
        "🎯 The only gateway that publishes per-model training and retention flags: GET /v1/models returns data_used_for_training, data_retention_days and privacy_comments on every entry",
        "787 model endpoints from 41 providers, plus 182 managed policy names that pick the provider and fail over automatically",
        "Flat 5% markup, no per-seat pricing and no minimum commitment (OpenRouter charges 5.5%/8% on credit purchases)",
        "EU data residency: gateway hosted in Frankfurt (AWS eu-central-1); the EU endpoint plus an EU model are both required for end-to-end residency",
        "Dedicated decisions endpoint POST /v1/systemone covering Jev, Clef, Perplexity Decider, GPT-6-Luna and Azure Decision 1",
        "Auto Routing (beta): a decision model picks the route from the first message and pins it for the session; vendor reports up to 43% lower coding cost",
        "Auto caching operates at the provider level (adds cache breakpoints for Anthropic-style providers), vendor claims up to 90% input savings",
        "Monthly spend caps per API key and service account with a management API; rate limits expressed as in-flight concurrency, not requests per minute",
        "BYOK for OpenAI, Anthropic, Google AI Studio, Vertex AI service accounts, Mistral and xAI, usable inside fallback policies"
    ],
    "cons": [
        "闭源纯托管,没有开源自部署版本(需要自托管只能选 LiteLLM)",
        "EU 驻留的第二层要加价:18 对全球/EU 模型中 17 对的 EU 版本贵 10%",
        "BYOK 是否豁免 5% 加价,价格页与文档均未说明,自带密钥团队需向厂商确认",
        "免费模型文档页已过期:文档列 13 个,实时目录只有 8 个,5 个(池畔 Laguna 系列等)已不存在",
        "付费起步仍需自备 API key,免费层每天 200 次请求对生产远远不够",
        "Auto Routing 仍是 beta,其 43%/30% 降幅为厂商内部基准,无第三方复现"
    ],
    "consEN": [
        "Closed-source hosted SaaS with no open-source self-hosted edition (LiteLLM is the option if you must self-host)",
        "The second layer of EU residency costs extra: 17 of 18 global/EU model pairs price the EU variant 10% higher",
        "Whether BYOK traffic is exempt from the 5% markup is stated nowhere — teams bringing their own keys must ask",
        "The free-models documentation page is stale: it lists 13 models while the live catalog has 8, and 5 of them (including the poolside Laguna models) no longer exist",
        "Paid use still requires your own API key, and the 200 requests/day free tier is far below production volume",
        "Auto Routing is still beta, and its 43%/30% figures come from vendor-internal benchmarks with no third-party replication"
    ],
    "bestFor": "需要欧盟数据驻留且要有可审计模型表的团队;跨 provider 路由且愿意用统一元数据省下逐家合规尽调的团队;想把决策模型族收在一个端点后面的团队",
    "bestForEN": "Teams needing EU data residency with an auditable model table; teams routing across many providers who would rather read one metadata field than audit each vendor's terms; teams consolidating the decision-model family behind one endpoint",
    "status": "active",
    "addedDate": "2026-11-20",
    "source": "verified via https://www.requesty.ai/pricing, https://router.requesty.ai/v1/models (787 models), https://docs.requesty.ai/llms.txt and https://www.requesty.ai/terms (2026-11-20)",
    "reviewSections": [
        {
            "title": "💰 Pricing & Plans",
            "titleZh": "💰 价格与方案",
            "type": "table",
            "headers": ["Plan", "Price", "Key limits", "Best For"],
            "headersZh": ["方案", "价格", "关键额度", "最佳用途"],
            "rows": [
                ["Free", "$0", "200 requests/day on free models; no credit card; 20 req/min for new orgs, 60 req/min for paying orgs", "Evaluation, prototyping, zero-spend demos"],
                ["Pay as you go", "Model list price + 5%", "All 787 models; BYOK; routing policies, auto caching, fallbacks, MCP Gateway, observability, email support; no minimum commitment", "Production traffic on one API with failover and spend caps"],
                ["Enterprise", "Custom", "SSO (Okta / Azure AD / Google Workspace / custom OIDC), full RBAC + audit logs, approved-model whitelist, guardrails + PII detection, service accounts for CI/CD, custom SLAs", "Regulated teams that need model allowlists and audit trails"]
            ],
            "rowsZh": [
                ["免费版", "$0", "免费模型每天 200 次请求;无需信用卡;新组织每分钟 20 次、付费组织每分钟 60 次", "评估、原型、零成本演示"],
                ["按量付费", "模型官价 + 5%", "全部 787 个模型;BYOK;路由策略、自动缓存、故障转移、MCP Gateway、可观测性、邮件支持;无最低消费承诺", "生产流量,单一套 API 配故障转移与消费上限"],
                ["企业版", "合同报价", "SSO(Okta / Azure AD / Google Workspace / 自定义 OIDC)、完整 RBAC + 审计日志、可用模型白名单、Guardrails + PII 检测、CI/CD 服务账号、自定义 SLA", "需要模型白名单与审计追踪的受监管团队"]
            ]
        },
        {
            "title": "🔐 Privacy & Data Handling",
            "titleZh": "🔐 隐私与数据处理",
            "type": "table",
            "headers": ["Layer", "What Requesty controls", "What it does not control", "Verified source"],
            "headersZh": ["层级", "Requesty 能控制的", "它控制不了的", "核实来源"],
            "rows": [
                ["Gateway logging", "Per-API-key toggle; encrypted storage in the EU for up to 30 days on self-serve plans", "Retention by the upstream model provider", "Privacy notice + terms (14 Aug 2026)"],
                ["Training", "Never trains on paid-plan data for any model in any configuration; free-plan use limited to admin-excludable models", "Training done by the model provider itself — flagged per model as data_used_for_training", "Terms sections 5.9 and 6.2(a); /v1/models privacy flags"],
                ["Zero Data Retention", "Org-wide, enabled on written request, enforced server side; also disables Requesty-side caching", "A provider still retaining or training on the payload", "Privacy notice; DPA page"],
                ["EU residency", "Frankfurt gateway (AWS eu-central-1) keeps routing, logging, caching and analytics in the EU", "Inference — requires an EU model id as well, at a 10% price premium on 17 of 18 pairs", "EU routing docs; live catalog prices"]
            ],
            "rowsZh": [
                ["网关日志", "按 API key 开关;自助套餐默认开启,加密存储在欧盟最长 30 天", "上游模型厂商自身的留存", "隐私政策 + 服务条款(2026-08-14)"],
                ["训练", "付费套餐下任何模型任何配置都不训练;免费套餐的用途可由管理员排除", "模型厂商自己做的训练——目录里以 data_used_for_training 逐模型标记", "条款 5.9 与 6.2(a) 条;/v1/models 隐私字段"],
                ["零数据保留", "组织级,书面申请后启用,服务端强制;同时禁用 Requesty 侧缓存", "厂商仍然留存或训练 payload", "隐私政策;DPA 页面"],
                ["欧盟驻留", "法兰克福网关(AWS eu-central-1)让路由、日志、缓存与分析留在欧盟", "推理层——还需 EU 模型 ID,18 对中 17 对加价 10%", "EU 路由文档;实时目录价格"]
            ]
        },
        {
            "title": "⚙️ Routing, Caching & Auto Routing",
            "titleZh": "⚙️ 路由、缓存与 Auto Routing",
            "type": "text",
            "contentEn": "Auto Routing (beta) sends the first user message of a conversation to a decision model, which scores every route label and picks the winner, with a fallback route when no label clears the confidence threshold or the classifier errors. The choice is pinned for the session, so prompt caches keep working and the model never changes mid-task. The classifier runs once per conversation. Requesty reports up to 43% lower cost and up to 30% lower latency on coding tasks, and the documentation attributes both to early internal Requesty benchmarks — treat them as vendor-reported; no third-party benchmark was found. Auto caching is provider-level prompt caching: the router adds explicit cache breakpoints for providers that need them (Anthropic) and does nothing for providers that cache automatically. You still send the full message history every time — the payload does not shrink; the saving is that the provider bills the cached prefix at a fraction of the normal input rate. Spend limits are per API key and per service account, with a management API for programmatic checks. Rate limits are expressed as in-flight concurrency rather than requests per minute, and an upstream 429 is handled by routing policies that fail over to another provider.",
            "contentZh": "Auto Routing（beta）把对话的首条用户消息交给决策模型，由它给每个路由标签打分并选出胜者；当没有标签达到置信度阈值或分类器报错时走 fallback 路由。选中的模型在会话内固定，因此 prompt 缓存能继续命中，任务中途也不会换模型；分类器每次对话只跑一次。Requesty 宣称编码任务最高省 43% 成本、最高降 30% 延迟，文档注明这是「早期内部基准」，应按厂商自述看待，未找到第三方基准。自动缓存是 provider 层 prompt 缓存：路由器为需要显式缓存断点的 provider（如 Anthropic）自动添加断点，本来就自动缓存的则不干预。你每次仍然要发送完整消息历史，payload 不会变小；省下的是 provider 对已缓存前缀按折扣价计费。消费上限按 API key 与服务账号设置，并提供管理 API；限流用「在途并发数」表达而非每分钟请求数，上游 429 由路由策略切换 provider 处理。"
        },
        {
            "title": "⚖️ Requesty vs OpenRouter vs Helicone",
            "titleZh": "⚖️ Requesty vs OpenRouter vs Helicone",
            "type": "table",
            "headers": ["Gateway", "Public model count", "Fee model", "Per-model training flag", "EU region pricing"],
            "headersZh": ["中转站", "公开模型数", "收费方式", "逐模型训练标志位", "EU 区域定价"],
            "rows": [
                ["Requesty", "787 (/v1/models) + 182 managed policies", "5% on model cost, charged per request; no minimum", "Yes — data_used_for_training on every entry", "10% premium on 17 of 18 global/EU pairs"],
                ["OpenRouter", "477 (/api/v1/models)", "5.5% Standard / 8% Business on credit purchases; first $25,000/mo list-price inference fee-free via BYOK", "No — the field does not exist in the catalog", "Not modelled as region-tagged ids in the catalog"],
                ["Helicone", "Legacy /v1/models endpoint", "Subscription: $79/mo Pro, $799/mo Team", "No", "Not modelled"],
                ["Vercel AI Gateway", "Credits product, no public per-model catalog", "Zero markup on tokens, billed through AI Gateway Credits", "No", "Not modelled"]
            ],
            "rowsZh": [
                ["Requesty", "787(/v1/models)+ 182 个托管策略", "模型成本加 5%,按请求收;无最低消费", "有——每条记录都带 data_used_for_training", "18 对全球/EU 模型中 17 对加价 10%"],
                ["OpenRouter", "477(/api/v1/models)", "买 credits 时收 5.5% Standard / 8% Business;BYOK 每月前 25,000 美元官价推理免费", "无——目录里根本没有这个字段", "目录中未以区域标签 ID 建模"],
                ["Helicone", "旧版 /v1/models 端点", "订阅制:Pro $79/月,Team $799/月", "无", "未建模"],
                ["Vercel AI Gateway", "credits 产品,无公开逐模型目录", "token 零加价,通过 AI Gateway Credits 计费", "无", "未建模"]
            ]
        }
    ]
}

provs.append(entry)
new_raw = json.dumps(provs, ensure_ascii=False, indent=2)
# The file convention: indent=2, ensure_ascii=False, NO trailing newline.
# (Verified: json.dumps(loaded, indent=2, ensure_ascii=False) == original bytes.)
assert not new_raw.endswith("\n")
open(P, "w", encoding="utf-8").write(new_raw)

# verify round trip
back = json.load(open(P, encoding="utf-8"))
ids = [p.get("id") for p in back]
# NOTE: 'exa' and 'fal-ai' are duplicated at HEAD already (pre-existing, not ours).
assert ids.count("requesty") == 1, "requesty must appear exactly once"
assert len(back) == len(provs)
assert back[-1]["id"] == "requesty"
print("providers.json updated:", len(back), "entries; requesty appended at index", ids.index("requesty"))
print("pre-existing dup ids (unchanged by this run):", {k: ids.count(k) for k in ('exa', 'fal-ai')})
