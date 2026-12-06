#!/usr/bin/env python3
"""Third trim pass for the 2026-11-22 ZDR article: EN 2883 -> <= 2550 visible words.

The FAQ section (416 words) restates the same content as the FAQPage JSON-LD.
Compress the visible FAQ answers; keep the JSON-LD answers full length.
"""
import os, re, sys

ROOT = "/root/apirank"
TARGET = os.path.join(ROOT, "drafts/assemble_zdr_2026_11_22.py")

EDITS = []

# ---- FAQ body: compress each answer ----
EDITS.append((
'''<p>OpenRouter's disclosure says the issue <strong>sits with MiniMax and the providers that forwarded to it</strong> — MiniMax, Novita, AtlasCloud and StreamLake. It does not attribute the loss to OpenRouter. What it cannot tell you is whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read.</p>''',
'''<p>The disclosure says the issue <strong>sits with MiniMax and the providers that forwarded to it</strong> — MiniMax, Novita, AtlasCloud and StreamLake — not with OpenRouter. It cannot tell you whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read.</p>'''))

EDITS.append((
'''<p>There is no evidence of that, and OpenRouter states the issue does not sit with OpenRouter. It also states that it does not store prompt or response content unless you opt in, while still retaining request metadata such as token counts, latency, model and cost.</p>''',
'''<p>There is no evidence of that, and OpenRouter states the issue does not sit with it. It also states that it does not store prompt or response content unless you opt in, while still retaining metadata such as token counts, latency, model and cost.</p>'''))

EDITS.append((
'''<p>No. ZDR governs whether the prompt is <em>stored</em> after the response returns. Your request still travels to the provider and the model still processes it. It is a retention guarantee, not an anonymity guarantee, and it does not control your own logs, error trackers or database rows.</p>''',
'''<p>No. ZDR governs whether the prompt is <em>stored</em> after the response returns. Your request still travels to the provider and the model still processes it. It is a retention guarantee, not an anonymity guarantee, and it does not control your own logs.</p>'''))

EDITS.append((
'''<p>Yes, and the models remain routable. The ZDR guarantee was withdrawn from MiniMax's own endpoint and from StreamLake's, because OpenRouter could not confirm the policy there. Third-party endpoints serving the same models still carry the ZDR label. Requiring <code>provider.zdr</code> routes your request to the endpoints that still qualify.</p>''',
'''<p>Yes. The ZDR guarantee was withdrawn from MiniMax's own endpoint and StreamLake's because OpenRouter could not confirm the policy there; third-party endpoints serving the same models still carry the label. Requiring <code>provider.zdr</code> routes you to the endpoints that still qualify.</p>'''))

EDITS.append((
'''<p>No. A no-training policy governs whether your inputs improve the provider's models. ZDR governs whether the provider stores the input at all. The relationship is asymmetric: ZDR implies no-training, but no-training does not imply ZDR. If you need both, enforce both with <code>provider.zdr</code> set to true and <code>provider.data_collection</code> set to deny.</p>''',
'''<p>No. A no-training policy governs whether your inputs improve the provider's models; ZDR governs whether the provider stores the input at all. The relationship is asymmetric — ZDR implies no-training, not the reverse. If you need both, enforce both.</p>'''))

EDITS.append((
'''<p>Yes. The request-level flag composes as an OR with account-wide and guardrail settings: if any of the three turns ZDR on, enforcement applies. It can only ensure ZDR is on, never loosen an account-wide or guardrail rule.</p>''',
'''<p>Yes. The flag composes as an OR with account-wide and guardrail settings, so it can only ensure ZDR is on — never loosen a stricter rule you already have.</p>'''))

EDITS.append((
'''<p>Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services. Phala's guidance for its own incident is the same template — treat request contents as exposed and rotate anything that travelled in them.</p>''',
'''<p>Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services.</p>'''))

# ---- Two More Incidents: tighten the h3 lead-ins ----
EDITS.append((
'''<p>Two other vendors published incidents within the same days, both directly relevant to API buyers.</p>''',
'''<p>Two other vendors published incidents in the same days.</p>'''))

EDITS.append((
'''<p>The affected samples came from requests to the <strong>MiniMax M3, GLM-5.2 and Kimi K2.6</strong> models, primarily on <strong>June 24, July 4, July 8 and July 14, 2026</strong>. The prompts were authorized for testing use — the failure was that the store was reachable at all.</p>''',
'''<p>The affected samples came from requests to the <strong>MiniMax M3, GLM-5.2 and Kimi K2.6</strong> models, primarily on <strong>June 24, July 4, July 8 and July 14, 2026</strong>. The prompts were authorized for testing use — the failure was that the store was reachable at all.</p>

<p>Between the two, Together's is the most complete disclosure of the three, and its remedy — making ZDR the default for new accounts — is the highest-leverage change any provider made this month.</p>'''))

EDITS.append((
'''<p>Together's remediation list doubles as a checklist for any team running prompts through a hosted inference provider: use <strong>scoped or short-lived credentials</strong>; <strong>check all pull requests for credentials</strong>; <strong>make zero data retention the default for new accounts</strong>; and update development processes governing AI coding agents. Their guidance to customers was blunt: <strong>customers handling sensitive prompt data should enable ZDR in their account settings.</strong></p>''',
'''<p>Together's remediation list doubles as a checklist for any team running prompts through a hosted inference provider: use <strong>scoped or short-lived credentials</strong>; <strong>check all pull requests for credentials</strong>; <strong>make zero data retention the default for new accounts</strong>; and update development processes governing AI coding agents. Their guidance to customers was blunt: <strong>customers handling sensitive prompt data should enable ZDR in their account settings.</strong></p>

<p>Note what Together did <em>not</em> claim. They did not say no customer data was exposed, and they did not say the revert contained the incident.</p>'''))

# ---- Verdict: trim ----
EDITS.append((
'''<p>OpenRouter handled this well. It investigated, removed the label from endpoints that could not honour the guarantee, left labels on endpoints that could, and kept the models routable so anyone needing MiniMax could still get it with an accurate privacy flag. It did not issue a blog post, which is a communication miss, but a precise email beats a vague blog post when the question is whether your prompts were read.</p>''',
'''<p>OpenRouter handled this well. It investigated, removed the label from endpoints that could not honour the guarantee, left labels on endpoints that could, and kept the models routable so anyone needing MiniMax could still get it with an accurate privacy flag. No blog post followed, which is a communication miss — but a precise email beats a vague blog post when the question is whether your prompts were read.</p>'''))

EDITS.append((
'''<p>MiniMax's disclosure is thinner. The email says content moderation was enabled before <strong>October 22</strong> and that ZDR has been enabled since, and that OpenRouter's request for MiniMax's own account went unanswered. The distinction matters: <strong>content moderation is not retention.</strong> A moderation pipeline reads prompts and can retain what it examines. Only a genuine no-retention claim satisfies ZDR, and until MiniMax provides its own account, the conservative reading applies — which is exactly what OpenRouter did.</p>

<p>Together AI's disclosure is the most complete of the three, and its remedy — making ZDR the default for new accounts — is the highest-leverage change any provider made this month.</p>''',
'''<p>MiniMax's disclosure is thinner. The email says content moderation was enabled before <strong>October 22</strong> and that ZDR has been enabled since, and that OpenRouter's request for MiniMax's own account went unanswered. The distinction matters: <strong>content moderation is not retention.</strong> A moderation pipeline reads prompts and can retain what it examines. Only a genuine no-retention claim satisfies ZDR, and until MiniMax provides its own account, the conservative reading applies — which is exactly what OpenRouter did.</p>'''))

# ---- What leaked: trim one paragraph ----
EDITS.append((
'''<p><strong>The delay is the finding.</strong> Forty to 130 hours is one to five and a half days. Nobody fetched the test URLs while a request was in flight — they were read from storage, days later. If the prompt had genuinely been discarded after inference, there would have been nothing to fetch.</p>''',
'''<p><strong>The delay is the finding.</strong> Forty to 130 hours is one to five and a half days. Nobody fetched the URLs while a request was in flight — they were read from storage, days later. If the prompt had been discarded after inference, there would have been nothing to fetch.</p>'''))

# ---- ZDR boundary: trim ----
EDITS.append((
'''<p>One asymmetry is worth internalising. A provider that declines to train on your data may still retain it temporarily for abuse checks. The reverse is stronger: <strong>an endpoint that does not retain your data cannot later use that data for training.</strong> So ZDR implies no-training, but no-training does not imply ZDR.</p>''',
'''<p>One asymmetry is worth internalising. A provider that declines to train on your data may still retain it temporarily for abuse checks. The reverse is stronger: <strong>an endpoint that does not retain your data cannot later use that data for training.</strong></p>'''))

# ---- Enforcement: trim ----
EDITS.append((
'''<p>You can enforce ZDR across every request without touching your code, from your account's privacy settings or from guardrails. Guardrails can require ZDR <strong>per model group</strong> — Anthropic, OpenAI, Google, SpaceXSI and non-frontier endpoints — so you can require it where it matters and not blanket the rest.</p>''',
'''<p>You can enforce ZDR across every request without touching your code, from your account's privacy settings or from guardrails. Guardrails can require ZDR <strong>per model group</strong> — Anthropic, OpenAI, Google, SpaceXSI and non-frontier endpoints — so you can require it where it matters without blanketing the rest.</p>'''))

# ---- Sources: shorten labels ----
EDITS.append((
'''<li><a href="https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens">Dragos: Three breaches, endless leaks — Your AI supply chain needs canaries</a> (~2M canary prompts, July–November 2026)</li>''',
'''<li><a href="https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens">Dragos: Three breaches, endless leaks — Your AI supply chain needs canaries</a></li>'''))

EDITS.append((
'''<li><a href="https://openrouter.ai/blog/insights/zero-data-retention/">OpenRouter: Zero Data Retention (ZDR): What It Means for AI APIs</a> (published September 11, 2026; modified October 27, 2026)</li>''',
'''<li><a href="https://openrouter.ai/blog/insights/zero-data-retention/">OpenRouter: Zero Data Retention (ZDR): What It Means for AI APIs</a></li>'''))

EDITS.append((
'''<li><a href="https://news.ycombinator.com/item?id=50582794">Ars Technica: Leaky AI supply chain is exposing secret user data at an alarming rate</a> (November 20, 2026)</li>''',
'''<li><a href="https://news.ycombinator.com/item?id=50582794">Ars Technica: Leaky AI supply chain is exposing secret user data at an alarming rate</a></li>'''))


def main():
    src = open(TARGET, encoding="utf-8").read()
    for i, (old, new) in enumerate(EDITS):
        n = src.count(old)
        if n != 1:
            print("EDIT %d FAILED: count=%d" % (i, n))
            print("  head:", repr(old[:110]))
            sys.exit(1)
        src = src.replace(old, new)
    open(TARGET, "w", encoding="utf-8").write(src)
    print("applied %d edits" % len(EDITS))


if __name__ == "__main__":
    main()
