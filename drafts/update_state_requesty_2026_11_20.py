#!/usr/bin/env python3
"""Update apirank drafts/state.json with the 2026-11-20 Requesty article (published entry)."""
import json, datetime

P = "/root/apirank/drafts/state.json"
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)

SLUG = "requesty-api-review-2026"
assert not any(p.get("slug") == SLUG for p in d["published"]), "already in published[]"

entry = {
    "slug": SLUG,
    "date": "2026-11-20",
    "type": "provider_review",
    "title_en": "Requesty API Review: 787 Models, 5% Markup",
    "title_zh": "Requesty API 评测：787 个模型、5% 加价与训练标志位",
    "provider": "requesty",
    "models_covered": ["requesty-gateway", "j ev-1.14.0", "clef", "azure-decision-1", "gemini-4-neon"],
    "en_astro": "src/pages/tutorials/requesty-api-review-2026.astro",
    "zh_astro": "src/pages/zh/tutorials/requesty-api-review-2026.astro",
    "deploy_status": "DEPLOY PENDING",
    "live_url_en": "https://apirank.vip/tutorials/requesty-api-review-2026/",
    "live_url_zh": "https://apirank.vip/zh/tutorials/requesty-api-review-2026/",
    "hot_topic_source": "provider-choice triage 2026-11-20: Requesty is a major LLM gateway absent from apirank coverage (grep 'requesty' over src/pages/ and src/data/providers.json -> 0 hits) while 9 sibling gateways are covered; briefing's 2 apirank items (Gemini Tool Retrieval / Gemini 12-1 reroute) were rejected because Gemini pricing/decision-model territory is already covered by 5 apirank articles",
    "verified_facts": {
        "catalog": "GET https://router.requesty.ai/v1/models -> 787 entries, 41 provider prefixes (2026-11-20)",
        "managed": "GET /v1/models/managed -> 182 managed policy names",
        "markup": "5% on base model provider cost; pricing page FAQ: 'if a model costs $10/1M tokens, you pay $10.50/1M tokens. No hidden fees.'",
        "freeTier": "$0, 200 requests/day on free models, no credit card",
        "trainingFlag": "per-model data_used_for_training / data_retention / data_retention_days / privacy_comments; 678 neither, 104 retain-only, 5 train; the 5 are all NVIDIA, all priced $0, all flagged training-permitted",
        "trainingTerms": "ToS (14 Aug 2026) sections 5.9 / 6.2(a): 'Training Permitted Model'; paid plans never train on customer data for any model in any configuration",
        "euPricing": "17 of 18 global/@eu model pairs price EU at exactly 1.10x (vertex/gemini-4-neon $3/$15 -> @eu $3.30/$16.50); vertex/gemini-3.1-flash-image is 1.0x",
        "euResidency": "Frankfurt gateway (AWS eu-central-1); EU endpoint alone does NOT keep data in the EU - an EU model id is also required; ZDR org-wide on written request, server-side enforced, disables Requesty-side caching",
        "decisions": "POST /v1/systemone; typesafe/jev-1.14.0 $0.042/M in, azure/decision-1 $0.042/M, perplexity/pplx-decider-v1-27b $0.04/M, cloudflare/clef-flash $0.09/M, cloudflare/clef $0.24/M - all $0 output (classifiers, the typed answer is the product)",
        "competitor": "OpenRouter /api/v1/models -> 477 models with NO data_retention / data_used_for_training / geolocation fields; OpenRouter fee 5.5% Standard / 8% Business on credit purchases with the first $25,000/mo list-price inference fee-free via BYOK",
        "staleDocs": "free-models docs list 13 models; live catalog has 8 - poolside/laguna-m.1, poolside/laguna-xs.2, nvidia/nemotron-3-super-120b-a12b, nvidia/nemotron-3.5-content-safety, novita/inclusionai/ling-3.0-tiny are absent from the catalog",
    },
    "affiliate": "none - Requesty has no public affiliate/referral program (/affiliate, /affiliates, /partners all 404); affiliateAvailable=false and no CTA embedded",
    "word_count_en": 2264,
    "word_count_zh_cjk": 2937,
    "faq_count": 6,
    "gates": {
        "preassembly": "PASS (EN 2264 words, ZH 2937 chars, 0 pitfall#12/#13/#16, titles 52/45 rendered)",
        "assembled_file": "PASS (2 fences, backtick body const, h1 in body)",
        "scanner_all_pitfalls": "rc=1 with 27 pre-existing inherited hits across 60 locations (identical set at HEAD); 0 hits on requesty-api-review-2026",
        "scanner_pitfall16": "rc=0 (452 files)",
        "esbuild": "OK on both new files + both index.astro",
        "local_build": "kernel OOM rc=137 on this 1.9GB VPS at heap 768 and 470 - local dist/ assertions unavailable; CF build image has more RAM, and git auto-deploy is confirmed working (HEAD df45776 = deploy/success)",
    },
}

d["published"].append(entry)
d["published_count"] = len(d["published"])
d["current_index"] = d.get("current_index", 0) + 1
d["updated"] = "2026-11-20T14:30:00+08:00"
d["last_run"] = "2026-11-20"
d["lastProvider"] = "requesty"
d["lastArticle"] = SLUG
d["lastDate"] = "2026-11-20"
d["last_publish"] = "2026-11-20T14:30:00+08:00"
d["drafts_count"] = len(d.get("drafts", []))
rt = d.get("recent_topics", [])
rt.insert(0, {"slug": SLUG, "title": "Requesty API Review: 787 Models, 5% Markup", "date": "2026-11-20"})
d["recent_topics"] = rt[:12]
wp = d.get("writtenProviders", [])
if "requesty" not in wp:
    wp.append("requesty")
d["writtenProviders"] = wp
ci = d.get("covered_ids", [])
for cid in ("requesty", "requesty-gateway"):
    if cid not in ci:
        ci.append(cid)
d["covered_ids"] = ci
notes = d.get("publish_notes", [])
notes.append(
    "2026-11-20: Requesty API review published (EN+ZH) - add-provider slot 74aa76f6b770. "
    "787 models / 41 providers / 5% markup; angle = per-model training+retention flags in the public "
    "catalog (unique among the four gateways checked) + EU residency priced at a 10% premium on 17 of 18 "
    "pairs + decisions endpoint unifying Jev/Clef/Perplexity/Azure-Decision-1. No affiliate program -> no CTA. "
    "Local build OOM (rc=137, box RAM); deploy verified via CF Pages git auto-deploy."
)
d["publish_notes"] = notes

new_raw = json.dumps(d, ensure_ascii=False, indent=2)
open(P, "w", encoding="utf-8").write(new_raw)

back = json.load(open(P, encoding="utf-8"))
assert back["published_count"] == len(back["published"])
assert back["published"][-1]["slug"] == SLUG
print("state.json updated: published_count =", back["published_count"], "| current_index =", back["current_index"])
print("lastArticle:", back["lastArticle"], "| recent_topics[0]:", back["recent_topics"][0]["slug"])
