# Requesty API Gateway — verified fact bundle (2026-11-20)

Run-record for cron `74aa76f6b770` (apirank add-provider daily slot).
Provider selected: **Requesty** (requesty.ai) — LLM gateway / router, NOT covered by any
existing apirank article (grep `requesty` over `src/pages/` → 0 hits; over `src/data/providers.json` → 0 hits).
Existing gateway coverage on apirank: openrouter, portkey, helicone, litellm, vercel-ai-gateway,
cloudflare-ai-gateway, bifrost-maxim, apikeyfun, aimlapi, ai-model-providers — Requesty is the gap.

## Angle (per skill: "did a competitor already ship this architecture?")

Not a launch post. Requesty is a **mature shipping gateway**, and the interesting story is
**three things competitors do not expose in their machine-readable catalog**:

1. **Per-model training/retention flags in the public model list.** `GET /v1/models` returns
   `data_retention`, `data_retention_days`, `data_used_for_training`, `privacy_comments`,
   `geolocation`, `open_weights` per model. OpenRouter's `/api/v1/models` (477 models) has
   **none** of these fields (verified: key list has no `data_retention`, no `data_used_for_training`,
   no `geolocation`). Helicone's `/v1/models` returns 200 but is a small legacy catalog.
   → Requesty is the only one of the four checked that answers "does this provider train on my data?"
   *before* you send the data.
2. **Training Permitted Model labeling.** The ToS (last updated 14 Aug 2026) defines
   "Training Permitted Model" (Section 5.9 / 6.2(a)): where a Model Provider trains on prompts,
   Requesty labels it, and **every model labeled that way is offered free of charge**.
   Live catalog corroborates exactly: the 5 models with `data_used_for_training=true` are ALL
   priced $0/$0, all NVIDIA, and all carry `privacy_comments` = "NVIDIA API Trial Terms of Service apply."
   The other 3 zero-price models (gemma-4-31b-it, leanstral-1-5, novita ling-3.1-flash) are
   zero-price but NOT training-permitted → confirms "free" ≠ "trained on", the flag is orthogonal to price.
3. **A Decisions endpoint that unifies the decision-model family apirank already covered separately.**
   `POST /v1/systemone` returns typed/probabilistic answers. Supported: `typesafe/jev-1.14.0`,
   `cloudflare/clef`, `perplexity/pplx-decider-v1-27b`, `openai/gpt-6-luna`, `azure/decision-1`.
   apirank already published a Gemini Decision 1 article (2026-11-12) and the OpenRouter price-index
   article — this is the *aggregation* view of that family, and Requesty's catalog prices them all:
   `azure/decision-1` $0.042/M in, `typesafe/jev-1.14.0` $0.042/M in, `cloudflare/clef` $0.24/M in,
   `cloudflare/clef-flash` $0.09/M in, `perplexity/pplx-decider-v1-27b` $0.04/M in — **all output $0**
   (they are classifiers; the typed answer is the product).

## Verified facts (all from primary sources, 2026-11-20)

### Catalog / scale
- `GET https://router.requesty.ai/v1/models` → 200, **787 model entries**, 41 distinct provider prefixes
  (vertex, azure, openai, bedrock, deepinfra, novita, nebius, anthropic, fireworks, tencent, google,
  together, mistral, xai, nvidia, groq, scaleway, zai, alibaba, typesafe, perplexity, cloudflare, ...).
- `GET https://router.requesty.ai/v1/models/managed` → 200, **182 managed policy names**
  (`gemini-4-neon`, `gpt-6.2-astra`, `claude-fable-5`, `kimi-k3.1-pro`, ...), i.e. Requesty picks the
  provider and fails over automatically; `provider/model` pins one.
- Marketing claim on requesty.ai/pricing + docs/llms.txt: "600+ models", "30+ providers",
  "70,000+ developers", "90+ billion tokens daily". (Vendor-reported; the live catalog says 787.)
- Region tags in the catalog: `@eu` on 105 models, `@us` on 83; concrete infra suffixes include
  eastus2 (22), swedencentral (20), francecentral (19), germanywestcentral (16), westeurope (16),
  eu-north-1 (13), us-east-1 (13), eu-central-1 (12), eu-west-1 (12).

### Pricing
- **5% markup, no hidden fees.** Pricing page FAQ (verbatim, from the page's own JSON-LD):
  "We add 5% to the base model provider cost. For example, if a model costs $10/1M tokens, you pay
  $10.50/1M tokens. No hidden fees."
- Free plan: $0, "Access to all free models", **200 requests/day**, routing/caching/fallbacks/spend
  tracking/EU residency, no credit card. PAYG: 5% markup, all 600+ models, BYOK, MCP Gateway,
  observability, email support. Enterprise: custom, SSO (Okta/Azure AD/Google Workspace/custom OIDC),
  full RBAC + audit logs, approved-models whitelist, guardrails + PII detection, service accounts, SLA.
- No per-seat pricing, no minimum commitment ("Pay as you go has no minimum commitment").
- **BYOK**: supported for OpenAI, Anthropic, Google AI Studio, Vertex AI (service account), Mistral AI,
  xAI; one key per provider; usable inside fallback policies. (docs/features/bring-your-own-keys.md)
  ⚠️ The pricing page does NOT state that BYOK is exempt from the 5% markup — treat "markup applies"
  as the published model and BYOK as unstated, not as a verified zero-markup path.
- Free models (docs/features/free-models.md): 13 listed, e.g. `nvidia/nemotron-3-ultra-550b-a55b`,
  `google/gemma-4-31b-it`, `mistral/leanstral-1-5`, `novita/ling-3.1-flash`, `poolside/laguna-m.1`.
  Free-model limits: new orgs 200 req/day + 20 req/min; paying orgs 1,000 req/day + 60 req/min.
  Live catalog shows 8 zero-price entries (5 NVIDIA training-permitted + gemma-4-31b-it +
  leanstral-1-5 + novita ling-3.1-flash). Doc list ≠ live catalog: `nvidia/nemotron-3-super-120b-a12b`,
  `poolside/laguna-xs.2`, `poolside/laguna-m.1`, `nvidia/nemotron-3.5-content-safety`,
  `novita/inclusionai/ling-3.0-tiny` are in the docs but not in the live `/v1/models` payload.
  → The catalog is the ground truth for availability; the docs list is stale.
- **EU routing carries a 10% premium on most models.** Of 18 model pairs where both a global and an
  `@eu` id exist, **17 price EU at exactly 1.10x the global rate** (e.g. `vertex/gemini-4-neon`
  global $3/$15 per 1M → `@eu` $3.30/$16.50; `vertex/gemini-4-carbon` $2/$10 → $2.20/$11;
  `vertex/gemini-4-hydrogen` $1.50/$7.50 → $1.65/$8.25). One exception: `vertex/gemini-3.1-flash-image`
  is 1.0x. → 10%, not "EU costs the same".

### EU data residency (three-layer model — the doc's own warning)
- Requesty processing: EU endpoint `https://router.eu.requesty.ai/v1`, gateway hosted in Frankfurt
  (AWS eu-central-1). Logging default stores data encrypted in the EU for up to **30 days**.
- **Model inference is a separate layer**: the EU endpoint alone does NOT keep data in the EU.
  docs/features/eu-routing.md: "Using the EU endpoint alone only guarantees that Requesty's processing
  stays in the EU. To ensure your data never leaves the EU, you must also use an EU model."
- Zero Data Retention: org-wide, **on written request**, enforced server side, disables Requesty-side
  caching. Privacy policy: ZDR "stops us logging or caching your inputs; it does not stop a model
  provider retaining or training on them, because that depends on the model you choose."

### Training posture (ToS, last updated 14 Aug 2026)
- "Requesty does not train machine learning models on your prompts, outputs or other content... On any
  paid plan this is absolute: Requesty never trains on your data, for any model in the catalogue, in
  any configuration."
- Where a Model Provider trains on prompts, Requesty labels that model a **Training Permitted Model**
  and every such model is offered free of charge. Requesty's own training use is limited to free plan
  accounts; admins can exclude those models org-wide via Approved Models.
- Sections 5.9 / 6.2(a) added 14 Aug 2026, effective 15 Sep 2026 for pre-existing customers.
- Logging enabled by default on self-serve plans, per-API-key toggle, 30-day retention.

### Feature set
- Auto Routing (beta): a decision model reads the FIRST message of a conversation and picks a route.
  Claimed "Up to 43% lower cost" and "Up to 30% lower latency" on coding tasks, **in early internal
  Requesty benchmarks** — vendor-reported, must be attributed. Classifier runs once per conversation,
  pinned for the session (so prompt caches keep working). Screenshot in docs shows `typesafe/jev-1.14.0`
  as the classifier with a 50% confidence fallback threshold.
- Auto Caching: provider-level prompt caching, up to 90% savings; adds explicit cache breakpoints for
  Anthropic-style providers; **not** server-side response storage — you still send full history.
- Spend limits per API key / service account; in-flight rate limits (not requests-per-minute);
  routing policies for provider 429 failover; MCP Gateway; service accounts for CI/CD.
- Decisions endpoint `POST /v1/systemone`; docs say it is the only API supporting every decision model
  (`openai/gpt-6-luna` and `azure/decision-1` only answer there).

### Live price samples (catalog, per 1M tokens)
- `anthropic/claude-fable-5.2` in $8 / out $40, cached $0.20, ctx 1,000,000, max out 128,000
- `azure/gpt-6.2-astra@eastus` in $8 / out $40, cached $0.40, ctx 1,050,000
- `vertex/gemini-4-neon` in $3 / out $15, cached $0.15, ctx 1,048,576, max out 65,536
- `vertex/gemini-4-carbon` in $2 / out $10, cached $0.10
- `vertex/gemini-4-hydrogen` in $1.50 / out $7.50, cached $0.075
- `azure/gpt-6-luna@eastus2` in $0.10 / out $0.50, cached $0.01, ctx 1,050,000
- decision models (output $0): `azure/decision-1` $0.042, `typesafe/jev-1.14.0` $0.042,
  `cloudflare/clef` $0.24, `cloudflare/clef-flash` $0.09, `perplexity/pplx-decider-v1-27b` $0.04

### Capability flags across 787 models
supports_tool_calling 756 · supports_reasoning 721 · supports_vision 631 · supports_output_json_schema 648
· supports_caching 656 · supports_web_search 179 · supports_image_generation 23 · open_weights 293
data_retention/training combos: (False,False) 678 · (True,False) 104 · (True,True) 5
retention_days values seen: 0, 30. All `api` values are `chat` (787/787).

## Competitor comparison table (for the article)
| Gateway | Public model count | Markup | Per-model training flag | EU region pricing |
|---|---|---|---|---|
| Requesty | 787 (`/v1/models`) | 5% | **yes** (`data_used_for_training` per model) | 10% premium on 17/18 pairs |
| OpenRouter | 477 (`/api/v1/models`) | 5.5% Standard / 8% Business, on credit purchase; first $25,000/mo list-price inference fee-free | **no** | n/a (no @eu tags in catalog) |
| Helicone | legacy `/v1/models` 200 | subscription $79/$799 per mo | no | n/a |
| Vercel AI Gateway | (credits model, no public catalog) | zero markup on tokens | no | n/a |

OpenRouter's fee mechanics (verbatim from openrouter.ai/pricing): "Inference is billed at the provider's
list price on every plan. OpenRouter's fee is charged when you buy credits, 5.5% on Standard and 8% on
Business, never on individual requests." and "$25,000 of list-price inference per month through BYOK with
no OpenRouter fee". → Requesty charges 5% on model cost; OpenRouter charges 5.5%/8% on credit purchases
and exempts the first $25,000/month of list-price inference through BYOK. For a BYOK-heavy team,
OpenRouter's fee-free allowance is worth more than Requesty's cheaper headline rate.

## Honest gaps (do NOT claim)
- Requesty has NO public affiliate/referral program found → `affiliateAvailable: false`, no CTA.
  (checked /affiliate, /partners, /affiliates — need one more verification; if none, no CTA at all.)
- The 43%/30% Auto Routing numbers are vendor-internal benchmarks, not third-party.
- "600+ models / 30+ providers / 70,000+ developers / 90+ billion tokens daily" are vendor marketing;
  the catalog counts (787 / 41) are the machine-checkable numbers. Report both, attributed.
- The docs free-models list is stale relative to the live catalog — do not present the docs list as current.
- Requesty does not self-host; there is no open-source edition (unlike LiteLLM).
- China mainland access: not verified. Do not assert.

## Sources
- https://www.requesty.ai/pricing (200, 248KB) — plans, 5% markup, FAQ JSON-LD
- https://router.requesty.ai/v1/models (200, 1.14MB) — 787 models w/ pricing + privacy flags
- https://router.requesty.ai/v1/models/managed (200, 254KB) — 182 managed policy names
- https://docs.requesty.ai/llms.txt (200) — index; every feature page has a clean `.md` twin
- https://docs.requesty.ai/features/{auto-routing,decisions,auto-caching,api-limits,eu-routing,bring-your-own-keys,free-models}.md (all 200)
- https://requesty.ai/privacy (200, 55KB) — ZDR, 30-day retention, no-training statement
- https://www.requesty.ai/terms via r.jina.ai (200, 46KB) — Training Permitted Model, Sections 5.9/6.2(a)
- https://www.requesty.ai/dpa (200, 80KB) — Frankfurt/EU gateway, ZDR on written request
- https://openrouter.ai/pricing (200) + https://openrouter.ai/api/v1/models (200, 477 models)
- https://www.helicone.ai/pricing (200) + https://api.helicone.ai/v1/models (200)
- https://portkey.ai/pricing/ (200, 1.6MB)
