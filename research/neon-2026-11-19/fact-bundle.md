# Fact bundle — Gemini 4 Neon (2026-11-19 daily-article run)

Topic: `gemini-4-neon-api-pricing-2026` (EN + ZH). Slug chosen to avoid colliding with
the existing `gemini-4-hydrogen-api-pricing-2026` / `gemini-4-carbon-api-pricing-ga-dec-1-price-cliff-2026`.

## THE ANGLE (price-ordering inversion)

Neon ($3/$15) is priced **50% above** Carbon's promo ($2/$10) but **25% BELOW** Carbon's
standard price ($4/$20). The Carbon promo ends **Nov 30, 2026**; Carbon's standard price
starts **Dec 1, 2026**.

=> On **Dec 1, 2026, Gemini 4 Neon becomes CHEAPER than Gemini 4 Carbon** at both input
and output. The rank order of Google's own three frontier models inverts in 12 days.

This is the "price-ordering inversion" test from `apirank-topic-validation-archetypes.md` §1b.
No outlet framed it this way: Google's docs present Carbon at $4/$20 and Neon at $3/$15
side by side (so Neon is cheaper), while Artificial Analysis' Nov 18 article compares Neon
to Carbon's **$2/$10 promo price** (so Neon is 50% more expensive). Both are true at the
same time — and which one you read depends on the date.

Verified arithmetic (recomputed, not carried forward):
- $3 / $2 = 1.50  => Neon is 50% MORE than Carbon promo (input)
- $3 / $4 = 0.75  => Neon is 25% LESS than Carbon standard (input)
- $15 / $10 = 1.50 => Neon is 50% MORE than Carbon promo (output)
- $15 / $20 = 0.75 => Neon is 25% LESS than Carbon standard (output)
- Cached: Neon $0.15 vs Carbon $0.20 standard => Neon is 25% less on cache reads too.

Cross-check by adding: a 1M-token input + 1M-token output request costs
- Neon: $3 + $15 = $18.00
- Carbon promo (thru Nov 30): $2 + $10 = $12.00
- Carbon standard (from Dec 1): $4 + $20 = $24.00
=> $18.00 < $24.00 and $18.00 > $12.00. Consistent.

## Primary sources (all fetched 2026-11-19, HTTP 200)

| Claim | Source | Result |
|---|---|---|
| Neon model ID | `aistudio.google.com/docs/models/gemini-4-neon.md` | `gemini-4-neon`, Stable version, "Latest update: November 2026" |
| Price | same + `docs/whats-new-gemini-4-neon.md` | $3.00 / 1M input, $15.00 / 1M output (incl. thinking tokens) |
| Cached input | `docs/pricing.md` | $0.15/M — 95% discount, **implicit caching only**, explicit caching NOT supported |
| Batch tier | `docs/pricing.md` | $1.50 / $7.50 (half price) |
| Flex tier | `docs/pricing.md` | $1.50 / $7.50 |
| Priority tier | `docs/pricing.md` | $5.40 / $27.00 |
| Free tier | `docs/pricing.md` | **Not available.** "Gemini 4 Neon is not available on the Free tier" |
| Used to improve products | `docs/pricing.md` | **No** (paid tier) |
| Context window | `docs/models/gemini-4-neon.md` | 1,048,576 unified (input + thinking + output) |
| Max output | same | 65,536 sync default; up to 1,048,576 with long decode |
| Thinking levels | `docs/models/gemini-4-neon.md` | low, medium, high (default), xhigh |
| Capabilities | same | Text/Image/Video/Audio/PDF in, Text out; code execution, computer use, file search, function calling, Maps grounding, Search grounding, structured outputs, URL context, agentic video understanding (static default) |
| NOT supported | same | Audio generation, Image generation, Live API, explicit context caching |
| Consumption options | same | Batch API, Flex inference, Priority inference |
| Grounding price | `docs/pricing.md` | 5,000 free Search requests/month (shared Gemini 3+), then $14/1,000, daily cap 1,500/day; Maps same |
| Batch enqueued tokens | `docs/rate-limits.md` | Tier 1: 5,000,000 / Tier 2: 500,000,000 (same as Carbon & Argon) |
| Long decode | `docs/whats-new-gemini-4-neon.md` | `background: true` + `max_output_tokens` > 65,536 => server continues in 64K hops; **without max_output_tokens the server stops after 65,536** |
| Migration (Gemini 4) | same | model-ID swap only; Carbon/Argon default `medium` and cap at `high`; Neon defaults `high`, adds `xhigh`, **rejects `minimal` with an error** |
| Migration (Gemini 3) | same | drop `temperature`/`top_p`/`top_k` (in-range values ignored, out-of-range => 400); drop `cached_content` (no explicit caching); implicit caching kicks in at >= 4,096 tokens with 95% discount; client timeouts >= 15 minutes |
| Carbon promo end | `docs/choosing-a-model.md` | "Carbon's price is introductory through November 30, 2026. From December 1, 2026, it's $4.00 input and $20.00 output" |
| Gemini 4 tier table | `docs/choosing-a-model.md` | Carbon $2/$10 (intro thru Nov 30) · **Neon $3/$15** · Hydrogen $1.50/$7.50 · Flash-Lite $0.30/$2.50 |
| Free tier availability | `docs/choosing-a-model.md` | "Hydrogen and Flash-Lite are available on the free tier. Carbon and Neon aren't." |
| Speeds | same | Carbon Deliberate · **Neon Moderate** · Hydrogen Fast · Flash-Lite Fastest |
| Positioning | same + `docs/whats-new-gemini-4-neon.md` | "sits between Hydrogen and Carbon"; "deeper reasoning than Hydrogen and faster task completion than Carbon" |
| Neon is 4th model in 7 weeks | AA article | "Google DeepMind has released Gemini 4 Neon, its fourth model in just seven weeks" |

## Artificial Analysis (secondary, attributed — 2026-11-18 article)

Source: `artificialanalysis.ai/articles/gemini-4-neon-intelligence-gain` (HTTP 200, 317KB,
text extracted by stripping script/style/tags).

| Claim | Verbatim / value |
|---|---|
| Intelligence Index | Neon (xhigh) **61**; Gemini 4 Carbon (high) **60**; 3rd overall behind GPT-6.2 Astra (max) and Claude Fable 5.2 (max) |
| Cost per task | Neon $6.44 vs Carbon $7.76 (at **non-discounted** pricing) => **~17% less** |
| Time per task | Neon ~21 min vs Carbon ~36 min => **~40% less** |
| Token efficiency | Neon uses **~15% more output tokens per task**; the cost win comes "purely from its 25% lower token prices ($3/$15 vs $4/$20)" |
| Output speed | Neon ~**110** output tokens/s vs Carbon ~**57** |
| Coding Agent Index | Neon (xhigh) in Antigravity **59** vs Carbon (high) **55**; in line with Claude Code + Claude Fable 5.2 (xhigh, 58) and Claude Opus 5.5 (max, 58) |
| Coding agent cost per task | Neon $6.86 vs Claude Opus 5.5 (max) $12.61 vs Claude Fable 5.2 (xhigh) $15.47 |
| Visual reasoning | GDP.pdf Neon (high) **33.4%** vs Carbon (high) 28.4%; Neon (xhigh) 28.0% |
| AA-Briefcase | Neon (xhigh) 1700 Elo overall; Presentation Quality 1771 Elo, 45 ahead of Claude Sonnet 5.5 (max, 1726) |
| MKA (Google DeepMind eval) | Neon Climb WSR **56%**, +2 from Carbon, on par with leader Claude Fable 5.2 (max, 57%) |
| AA pricing statement | "50% above Gemini 4 Carbon's currently discounted price of $2/$10 (which ends on November 30), and 25% below its standard $4/$20" |
| AA model page | `artificialanalysis.ai/models/gemini-4-neon/providers` — Time per Task 21.5 min, Cost per Task $6.44, 1 provider (Google) |

## OpenRouter (relay price verification)

`openrouter.ai/api/v1/models` (HTTP 200, 480 models):
- `google/gemini-4-neon` — prompt $0.000003 (= $3/M), completion $0.000015 (= $15/M),
  input_cache_read $0.00000015 (= $0.15/M), input_cache_write $0.00000008333333 (= $0.083/M),
  web_search $0.014 (= $14/1k), context_length 1,048,576. **Matches Google first-party exactly.**
- `google/gemini-4-neon:batch` — half price: $1.50/$7.50. Matches Google's Batch tier.

## Competitor cross-check (for the comparison table)

- **GPT-6.2 Astra**: $8/$40, 20% below GPT-6 Astra; cached input $0.40 (from $1.00). AA Intelligence
  Index #2 at 62 (per AA Nov 17 article), overtaking Gemini 4 Carbon (60) and Claude Opus 5.5 (59).
  Source: `artificialanalysis.ai/articles/openai-has-the-2-model-in-the-intelligence-index-...` (HTTP 200).
- **GPT-6.2 Sol**: $2/$10, unchanged from GPT-6.1 Sol.
- **Claude Fable 5.2**: AA Intelligence Index leader (max). AA article says Neon (xhigh) 61 is behind it.
- **Gemini 4 Hydrogen**: $1.50/$7.50 flat, free tier available, Fast, supports xhigh.
- **Gemini 4 Carbon**: $2/$10 intro thru Nov 30 => $4/$20 from Dec 1. Deliberate speed. Supports
  low/medium(default)/high — **caps at high, no xhigh**.
- **Gemini 4 Argon**: also $2/$10 intro, $4/$20 standard (per `providers.json` google entry + docs).

## Provider entry status (providers.json `google`)

Models list currently: Hydrogen, Decision 1, Carbon, Argon, 2.5 Pro, 2.5 Flash, 2.0 Flash, Gemma.
**Neon is missing** -> must be added in the same commit as the article (skill §7l).
`pricing.input` / `pricing.output` / `pricingEN` strings also need a Neon entry.

## Affiliate

- Cron-prompt table (Jasper/Writesonic/Synthesia/ConvertKit/n8n/RackNerd/HeyGen/Surfer/Notion):
  **none fits** a frontier-model pricing review.
- House convention actually used in the 4 most recent live articles: **Portkey**
  `https://portkey.ai/?ref=apirank` (1 use each) + **OpenRouter** `https://openrouter.ai/affiliates`.
- §7x model-list check: `freemodel.dev/v1/models` = 12 models, GPT-6.x only, **no Gemini, no Neon**
  -> FreeModel CTA unusable here. Confirmed by live fetch.
- Portkey's own docs pages (`/models`, `/docs/integrations/llms/google`, `/docs/providers`) contain
  **0** occurrences of "gemini-4"/"Neon" -> a Neon-specific Portkey claim would be unverifiable.
  A **category** claim ("route Gemini 4 tiers behind one gateway, move traffic between tiers
  without a code change when a price changes") is supportable and is what the Carbon article
  already says. Use the gateway claim, not a model-availability claim.

## Title candidates (rendered = +10 for " | APIRank"; cap 60)

| # | title | rendered |
|---|---|---|
| 1 | Gemini 4 Neon API: $3/$15, Cheaper Than Carbon | 47 |
| 2 | Gemini 4 Neon API Pricing 2026: $3/$15 vs Carbon | 48 |
| 3 | Gemini 4 Neon: $3/$15, and Cheaper Than Carbon | 48 |

## Coverage check

- `grep -rl '\bNeon\b' src/pages/tutorials/` => **0 files**. Virgin topic.
- Existing Gemini 4 articles: Hydrogen (11-13), Carbon GA cliff (11-11), Decision 1 (11-12).
  None mentions Neon. The Carbon article was written on Nov 11, before Neon existed.
- `gemini-4-argon` has no tutorial either (Argon is only in providers.json).
