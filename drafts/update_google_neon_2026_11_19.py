#!/usr/bin/env python3
"""Add Gemini 4 Neon to the `google` provider entry in providers.json (skill §7l).

The provider entry was stale: it listed Hydrogen, Decision 1, Carbon and Argon but not
Neon, so the /providers/google/ page would have contradicted the new tutorial article.
"""
import json

P = "/root/apirank/src/data/providers.json"
raw = open(P, encoding="utf-8").read()
data = json.loads(raw)

g = [x for x in data if x.get("id") == "google"][0]

NEON_MODEL = ("Gemini 4 Neon (frontier, GA 2026-11-18, $3/$15 flat with no expiry, "
              "1M unified context, 4 thinking levels incl. xhigh)")

# 1) models[] — insert Neon right after Hydrogen so the Gemini 4 tier order reads
#    Hydrogen -> Neon -> Carbon -> Argon (Google's own "sits between" ordering).
models = g["models"]
if not any(m.startswith("Gemini 4 Neon") for m in models):
    idx = next(i for i, m in enumerate(models) if m.startswith("Gemini 4 Hydrogen")) + 1
    models.insert(idx, NEON_MODEL)
g["modelCount"] = len(models)

# 2) pricing.input / output / cacheRead — add Neon to both ZH and EN strings.
g["pricing"]["input"] = (
    "Gemini 4 Hydrogen: $1.50/M (flat, no expiry); Gemini 4 Neon: $3.00/M (flat, no expiry; "
    "cheaper than Carbon from 2026-12-01); Gemini Decision 1: $0.10/M (0 output tokens, Decisions API v1beta); "
    "Gemini 4 Carbon/Argon: $2/M intro (to 2026-11-30), $4/M from 2026-12-01; "
    "2.5 Pro: $1.25-10/M, 2.5 Flash: $0.15-1.25/M, 2.0 Flash: $0.10/M"
)
g["pricing"]["output"] = (
    "Gemini 4 Hydrogen: $7.50/M (flat, no expiry); Gemini 4 Neon: $15.00/M (flat, no expiry; "
    "cheaper than Carbon from 2026-12-01); Gemini Decision 1: $0/M (no output tokens by design); "
    "Gemini 4 Carbon/Argon: $10/M intro, $20/M from 2026-12-01; "
    "2.5 Pro: $5-40/M, 2.5 Flash: $0.30-5/M, 2.0 Flash: $0.40/M"
)
g["pricing"]["cacheRead"] = (
    "Gemini 4 Hydrogen: 95% off input ($0.075/M, implicit only, 4,096-token minimum); "
    "Gemini 4 Neon: 95% off input ($0.15/M, implicit only, 4,096-token minimum); "
    "Gemini Decision 1: no context caching; "
    "Gemini 4 Carbon/Argon: 95% off input ($0.10/M intro, $0.20/M from 2026-12-01)"
)

g["pricingEN"]["input"] = (
    "Gemini 4 Neon: $3.00/M (flat, no expiry); Gemini Decision 1: $0.10/M (0 output tokens, Decisions API v1beta); "
    "Gemini 4 Carbon/Argon: $2/M intro (to 2026-11-30), $4/M from 2026-12-01; "
    "2.5 Pro: $1.25-10/M, 2.5 Flash: $0.15-1.25/M, 2.0 Flash: $0.10/M"
)
g["pricingEN"]["output"] = (
    "Gemini 4 Neon: $15.00/M (flat, no expiry); Gemini Decision 1: $0/M (no output tokens by design); "
    "Gemini 4 Carbon/Argon: $10/M intro, $20/M from 2026-12-01; "
    "2.5 Pro: $5-40/M, 2.5 Flash: $0.30-5/M, 2.0 Flash: $0.40/M"
)
g["pricingEN"]["cacheRead"] = (
    "Gemini 4 Neon: 95% off input ($0.15/M, implicit only, 4,096-token minimum); "
    "Gemini Decision 1: no context caching; "
    "Gemini 4 Carbon/Argon: 95% off input ($0.10/M intro, $0.20/M from 2026-12-01)"
)

# 3) free tier — Neon has none, say so explicitly.
g["freeTier"] = (
    "Gemini 4 Hydrogen 免费层可用（免费但限速，是 Gemini 4 前沿档中唯一有免费层的）；"
    "Gemini 4 Neon 无免费层（仅付费档）；"
    "Gemini Decision 1 免费层 200 RPM / 50K TPM / 10K RPD（按 $0.10/M 计费，额度在价格上而非请求数）；"
    "Gemini 4 Carbon/Argon 均无免费层；2.5 Pro/Flash 有免费 Rate Limit（15-30 RPM）"
)
g["freeTierEN"] = (
    "No free tier for Gemini 4 Neon (paid tier only); "
    "Gemini Decision 1 free tier 200 RPM / 50K TPM / 10K RPD (billed at $0.10/M; allocation applies to price, not request count); "
    "no free tier for Gemini 4 Carbon/Argon; 2.5 Pro/Flash keep free rate limits (15-30 RPM)"
)

# 4) highlights — add the Neon inversion (highest-value highlight) to both lists.
g["highlights"].insert(0, "Gemini 4 Neon（2026-11-18 发布）：$3/$15 每百万 token 价格固定不涨价，12 月 1 日起反而比 Carbon 便宜 25%")
g["highlightsEN"].insert(0, "Gemini 4 Neon (released 2026-11-18): $3/$15 per 1M tokens at a flat price, 25% cheaper than Carbon from December 1, 2026")

# 5) cons — the Neon-specific traps.
g["cons"].insert(0, "Gemini 4 Neon 无免费层、仅付费档；默认思考等级为 high（Carbon 为 medium），未显式设置 thinking_level 的迁移会更慢更贵；不支持显式缓存、图像生成、音频生成与 Live API；background=true 但不设 max_output_tokens 会在 64K 处静默截断")
g["consEN"].insert(0, "Gemini 4 Neon has no free tier (paid only); default thinking level is high vs Carbon's medium, so an untuned migration gets slower and more expensive; no explicit caching, image generation, audio generation or Live API; background=true without max_output_tokens silently truncates at 64K")

# 6) bestFor — place Neon between Carbon and Argon.
g["bestFor"] = (
    "Gemini Decision 1：分类、路由、评分、合规检查等结构化决策负载（输出 token 恒为 0）；"
    "Gemini 4 Neon：高频复杂任务（复杂软件工程、知识工作、科学工作流），12 月 1 日起比 Carbon 便宜；"
    "Gemini 4 Carbon：复杂软件工程、深度推理与长解码（12/1 涨价后需重算成本）；"
    "Argon：超长文档处理与代码迁移；2.5 Flash：高并发低成本场景"
)
g["bestForEN"] = (
    "Gemini Decision 1: classification, routing, scoring, and compliance-check workloads where structured probabilities replace text (zero output tokens by design); "
    "Gemini 4 Neon: high-frequency complex tasks (complex software engineering, knowledge work, science workflows), cheaper than Carbon from December 1, 2026; "
    "Gemini 4 Carbon: complex software engineering, deep reasoning and long-decode work (recompute cost after the Dec 1 hike); "
    "Argon: ultra-long documents and code migration; 2.5 Flash: high-volume low-cost workloads"
)

out = json.dumps(data, ensure_ascii=False, indent=2)
# Repo convention: json.dumps(..., indent=2) with NO trailing newline.
open(P, "w", encoding="utf-8").write(out)

# verify
raw2 = open(P, encoding="utf-8").read()
assert json.loads(raw2) == data
print("providers.json updated. models:", len(g["models"]), "| modelCount:", g["modelCount"])
print("has Neon:", any(m.startswith("Gemini 4 Neon") for m in g["models"]))
print("trailing newline:", raw2.endswith("\n"))
print("bytes:", len(raw2))
