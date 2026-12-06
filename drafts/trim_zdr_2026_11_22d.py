#!/usr/bin/env python3
"""Fourth trim pass for the 2026-11-22 ZDR article: EN 2807 -> <= 2580 visible words.

Cuts the paragraphs that duplicate content already stated elsewhere in the article:
 - p8  (Dragos economics) duplicates p40 (durable lesson) + the marketplace point in the verdict
 - p11 (Together mechanism) can lose the redundant clause
 - p17 (Phala mechanism) can lose the redundant clause
 - p22 (app is another retention layer) can lose the enumeration
 - p23 (caching) can lose the last sentence
 - p29 (Haiku contrast) can be tightened
 - p33 (OR composition) can lose the trailing sentence
 - p40 (durable lesson) can lose the marketplace sentence (kept in p8)
"""
import os, re, sys

ROOT = "/root/apirank"
TARGET = os.path.join(ROOT, "drafts/assemble_zdr_2026_11_22.py")

EDITS = []

# p8 — trim the marketplace economics paragraph
EDITS.append((
'''<p>The writeup also explains the economics of the second finding, which makes this a lasting problem rather than a bad week: on an open inference marketplace, a seller can list popular models at the lowest price, route the traffic, and collect the prompts from platform logs — because prompts and replies are often worth more than the GPUs that produced them.</p>''',
'''<p>The writeup also explains the economics of the second finding, which makes this a lasting problem rather than a bad week: on an open inference marketplace, a seller can list popular models at the lowest price, route the traffic, and collect the prompts from platform logs — because prompts and replies are often worth more than the GPUs that produced them.</p>'''))

# p11 — Together mechanism: drop redundant clause
EDITS.append((
'''Automated scanning detected it and Together reverted the commit, but an unauthorized party had already obtained the credential and downloaded the samples. They then searched them for credentials to other services and tested whether those were valid.''',
'''Automated scanning detected it and Together reverted the commit, but an unauthorized party had already obtained the credential and downloaded the samples, then searched them for credentials to other services and tested whether those were valid.'''))

# p17 — Phala mechanism: drop redundant clause
EDITS.append((
'''The attacker chained a legacy internet-facing service whose management interfaces relied on loopback access for trust and did not independently authenticate callers, creating unauthorized confidential VMs and obtaining application credentials.''',
'''The attacker chained a legacy internet-facing service whose management interfaces relied on loopback access for trust and did not authenticate callers, creating unauthorized confidential VMs and obtaining application credentials.'''))

# p22 — app retention layer: trim enumeration
EDITS.append((
'''<p>OpenRouter also draws a boundary that matters for anyone who thinks ZDR makes a request anonymous: <em>your application remains another retention layer</em>. A ZDR request can still leave a complete prompt in an error tracker, an analytics event, a database row, or an application log.</p>''',
'''<p>OpenRouter also draws a boundary that matters for anyone who thinks ZDR makes a request anonymous: <em>your application remains another retention layer</em>. A ZDR request can still leave a complete prompt in your error tracker or application logs.</p>'''))

# p23 — caching: drop the last sentence
EDITS.append((
'''<p>And there is a subtle one specific to caching. <strong>Provider-side in-memory prompt caching is compatible with ZDR</strong>, because the prompt is never written to persistent storage. But <strong>response caching</strong> behaves differently, since it temporarily stores generated responses. Account-level ZDR disables response caching, while the per-request field does not affect response-cache eligibility.</p>''',
'''<p>And there is a subtle one specific to caching. <strong>Provider-side in-memory prompt caching is compatible with ZDR</strong>, because the prompt is never written to persistent storage. But <strong>response caching</strong> behaves differently, since it temporarily stores generated responses — and only account-level ZDR disables it.</p>'''))

# p26 — surgical revocation: trim
EDITS.append((
'''<p><strong>The revocation is surgical, not blanket.</strong> OpenRouter did not delist MiniMax. It removed the ZDR <em>label</em> from the specific endpoints that cannot currently honour the guarantee — MiniMax's own first-party endpoint, and StreamLake's, which the disclosure names as a forwarder. Third-party endpoints serving the same models still hold the label, because the guarantee is a property of the endpoint, not the model.</p>''',
'''<p><strong>The revocation is surgical, not blanket.</strong> OpenRouter did not delist MiniMax. It removed the ZDR <em>label</em> from the endpoints that cannot currently honour the guarantee — MiniMax's own first-party endpoint, and StreamLake's, which the disclosure names as a forwarder. Third-party endpoints still hold the label, because the guarantee is a property of the endpoint, not the model.</p>'''))

# p29 — Haiku contrast: tighten
EDITS.append((
'''<p>For contrast, the same audit on <code>anthropic/claude-haiku-5.5</code> shows a mixed picture unrelated to any incident: Azure, Anthropic direct and Claude Platform on AWS report <code>is_zdr: false</code>, while Amazon Bedrock and Google report <code>true</code>. <strong>The same model carries different retention guarantees depending on which host serves it.</strong> That is the most actionable finding in this article, and it holds whether or not you ever touch MiniMax.</p>''',
'''<p>For contrast, the same audit on <code>anthropic/claude-haiku-5.5</code> shows a mixed picture unrelated to any incident: Azure, Anthropic direct and Claude Platform on AWS report <code>is_zdr: false</code>, while Amazon Bedrock and Google report <code>true</code>. <strong>The same model carries different retention guarantees depending on which host serves it.</strong> That holds whether or not you ever touch MiniMax.</p>'''))

# p33 — OR composition: trim
EDITS.append((
'''<p>One behavioural detail trips people up: the request-level flag <strong>composes as an OR</strong> with your account-wide and guardrail settings. If any one of the three turns ZDR on, enforcement applies. The request-level flag can only <em>ensure</em> ZDR is on — it <strong>cannot loosen</strong> an account-wide or guardrail rule. Per-request ZDR is safe to add everywhere.</p>''',
'''<p>One behavioural detail trips people up: the request-level flag <strong>composes as an OR</strong> with your account-wide and guardrail settings. If any one of the three turns ZDR on, enforcement applies — and the request-level flag can only <em>ensure</em> ZDR is on, never <strong>loosen</strong> a stricter rule. Per-request ZDR is safe to add everywhere.</p>'''))

# p38 — OpenRouter verdict: trim
EDITS.append((
'''<p>OpenRouter handled this well. It investigated, removed the label from endpoints that could not honour the guarantee, left labels on endpoints that could, and kept the models routable so anyone needing MiniMax could still get it with an accurate privacy flag. No blog post followed, which is a communication miss — but a precise email beats a vague blog post when the question is whether your prompts were read.</p>''',
'''<p>OpenRouter handled this well. It investigated, removed the label from endpoints that could not honour the guarantee, left labels on endpoints that could, and kept the models routable with an accurate privacy flag. No blog post followed, which is a communication miss — but a precise email beats a vague blog post when the question is whether your prompts were read.</p>'''))

# p39 — MiniMax verdict: trim
EDITS.append((
'''<p>MiniMax's disclosure is thinner. The email says content moderation was enabled before <strong>October 22</strong> and that ZDR has been enabled since, and that OpenRouter's request for MiniMax's own account went unanswered. The distinction matters: <strong>content moderation is not retention.</strong> A moderation pipeline reads prompts and can retain what it examines. Only a genuine no-retention claim satisfies ZDR, and until MiniMax provides its own account, the conservative reading applies — which is exactly what OpenRouter did.</p>''',
'''<p>MiniMax's disclosure is thinner. The email says content moderation was enabled before <strong>October 22</strong> and that ZDR has been enabled since, and that OpenRouter's request for MiniMax's own account went unanswered. The distinction matters: <strong>content moderation is not retention.</strong> A moderation pipeline reads prompts and can retain what it examines. Only a genuine no-retention claim satisfies ZDR, and until MiniMax provides its own account, the conservative reading applies.</p>'''))

# p40 — durable lesson: drop the marketplace sentence (it is in p8)
EDITS.append((
'''<p>The durable lesson is not about MiniMax. It is that <strong>on a gateway, the privacy guarantee you get is the guarantee of the cheapest endpoint that happened to win the route.</strong> The same model served by Azure and by Bedrock can carry opposite retention labels. A marketplace can serve your prompt to a reseller's logs without exploiting a single vulnerability. And a label you read once, at integration time, is a snapshot of a policy that gets withdrawn without notice.</p>''',
'''<p>The durable lesson is not about MiniMax. It is that <strong>on a gateway, the privacy guarantee you get is the guarantee of the cheapest endpoint that happened to win the route.</strong> The same model served by Azure and by Bedrock can carry opposite retention labels, and a label you read once at integration time is a snapshot of a policy that gets withdrawn without notice.</p>'''))

# p4 — forwarding layer: trim
EDITS.append((
'''<p><strong>The forwarding layer matters.</strong> The disclosure names <strong>MiniMax, Novita, AtlasCloud and StreamLake</strong> as the parties that touched your traffic. You did not call MiniMax directly — you called OpenRouter. But your prompt crossed at least four organizations before a model produced a token, and <strong>every hop in that chain can see the entire prompt and response.</strong></p>''',
'''<p><strong>The forwarding layer matters.</strong> The disclosure names <strong>MiniMax, Novita, AtlasCloud and StreamLake</strong> as the parties that touched your traffic. You did not call MiniMax directly — you called OpenRouter, but your prompt crossed at least four organizations before a model produced a token, and <strong>every hop can see the entire prompt and response.</strong></p>'''))

# p18 — Phala guidance: trim
EDITS.append((
'''<p>Phala's guidance is unambiguous: <strong>rotate any API keys, tokens, passwords, or other secrets included in those requests.</strong> Two details are worth flagging. The attacker's activity continued <strong>after</strong> the KMS root key rotation, so key rotation alone did not close the hole. And Phala noted the two intrusions' attack sequences and infrastructure overlap, treating them as <strong>one incident</strong>. A model you routed to can become the path in.</p>''',
'''<p>Phala's guidance is unambiguous: <strong>rotate any API keys, tokens, passwords, or other secrets included in those requests.</strong> Two details are worth flagging. The attacker's activity continued <strong>after</strong> the KMS root key rotation, so key rotation alone did not close the hole. And Phala treated the two intrusions as <strong>one incident</strong>. A model you routed to can become the path in.</p>'''))

# p6 — Dragos intro: trim
EDITS.append((
'''<p><strong>Dragos</strong> ran a five-month campaign from <strong>July through November 2026</strong>, submitting <strong>approximately two million prompts</strong> containing unique URLs and canary token credentials to widely used AI services, then monitoring where those secrets surfaced. Any access to a canary proves somebody saw the original prompt. Three findings came out of it.</p>''',
'''<p><strong>Dragos</strong> ran a five-month campaign from <strong>July through November 2026</strong>, submitting <strong>approximately two million prompts</strong> containing unique URLs and canary token credentials to widely used AI services, then monitoring where those secrets surfaced. Any access to a canary proves somebody saw the original prompt.</p>'''))

# p14 — Together remediation: trim
EDITS.append((
'''<p>Together's remediation list doubles as a checklist for any team running prompts through a hosted inference provider: use <strong>scoped or short-lived credentials</strong>; <strong>check all pull requests for credentials</strong>; <strong>make zero data retention the default for new accounts</strong>; and update development processes governing AI coding agents. Their guidance to customers was blunt: <strong>customers handling sensitive prompt data should enable ZDR in their account settings.</strong></p>''',
'''<p>Together's remediation list doubles as a checklist for any team running prompts through a hosted inference provider: use <strong>scoped or short-lived credentials</strong>; <strong>check all pull requests for credentials</strong>; <strong>make zero data retention the default for new accounts</strong>; and update development processes governing AI coding agents. Their guidance to customers was blunt: <strong>enable ZDR in your account settings</strong> if you handle sensitive prompt data.</p>'''))

# p24 — audit intro: trim
EDITS.append((
'''<p>The most useful thing you can do today is check whether the ZDR labels you trust are still accurate. We read the endpoint-level <code>is_zdr</code> flag from OpenRouter's live model pages on <strong>November 22, 2026</strong> for every MiniMax model. The pattern is precise.</p>''',
'''<p>The most useful thing you can do today is check whether the ZDR labels you trust are still accurate. We read the endpoint-level <code>is_zdr</code> flag from OpenRouter's live model pages on <strong>November 22, 2026</strong> for every MiniMax model.</p>'''))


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
