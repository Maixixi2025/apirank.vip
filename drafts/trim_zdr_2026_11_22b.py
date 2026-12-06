#!/usr/bin/env python3
"""Second trim pass for the 2026-11-22 ZDR article: EN 3035 -> <= 2500 visible words."""
import os, re, sys

ROOT = "/root/apirank"
TARGET = os.path.join(ROOT, "drafts/assemble_zdr_2026_11_22.py")

EDITS = []

# ---- intro: drop one paragraph ----
EDITS.append((
'''<p>This is not a story about one provider's mistake. It is about what a ZDR label on a gateway is actually worth.</p>

<h2 id="what-leaked">What Actually Leaked</h2>''',
'''<h2 id="what-leaked">What Actually Leaked</h2>'''))

# ---- what leaked: shorten intro + bullets wording ----
EDITS.append((
'''<p>The disclosure email is unusually precise:</p>

<ul>
<li>Unique test URLs were placed in prompts sent to MiniMax models from <strong>July to October 2026</strong>.</li>
<li>A third party accessed them <strong>40 to 130 hours</strong> after the requests were sent.</li>
<li>This happened <strong>whether MiniMax served a request directly or another provider forwarded it to MiniMax</strong>.</li>
<li>With one exception, the same tests on other models at those providers were <strong>not</strong> accessed, and <strong>none of the AWS test keys were used</strong>.</li>
<li>Your account sent requests to MiniMax models through <strong>MiniMax and Novita</strong>.</li>
<li><strong>AtlasCloud, Novita and StreamLake</strong> confirmed they forwarded OpenRouter requests for MiniMax models to MiniMax.</li>
<li>The issue sits with MiniMax and the providers that forwarded to it, <strong>not with OpenRouter</strong>.</li>
<li>MiniMax told StreamLake that <strong>content moderation was enabled</strong> on its endpoints <strong>before October 22</strong>, and that it has since enabled Zero Data Retention. OpenRouter asked MiniMax for its own account and <strong>did not receive one</strong>.</li>
<li>OpenRouter <strong>removed the ZDR label</strong> from these MiniMax-model endpoints while investigating.</li>
</ul>''',
'''<p>The disclosure email is unusually precise:</p>

<ul>
<li>Unique test URLs were placed in prompts sent to MiniMax models from <strong>July to October 2026</strong>.</li>
<li>A third party accessed them <strong>40 to 130 hours</strong> after the requests were sent — <strong>whether MiniMax served the request directly or another provider forwarded it</strong>.</li>
<li>With one exception, the same tests on other models at those providers were <strong>not</strong> accessed, and <strong>none of the AWS test keys were used</strong>.</li>
<li>Your account sent requests through <strong>MiniMax and Novita</strong>; <strong>AtlasCloud, Novita and StreamLake</strong> confirmed they forwarded those requests to MiniMax.</li>
<li>The issue sits with MiniMax and the providers that forwarded to it, <strong>not with OpenRouter</strong>.</li>
<li>MiniMax told StreamLake that <strong>content moderation was enabled</strong> on its endpoints <strong>before October 22</strong>, and that it has since enabled Zero Data Retention. OpenRouter asked MiniMax for its own account and <strong>did not receive one</strong>.</li>
<li>OpenRouter <strong>removed the ZDR label</strong> from these endpoints while investigating.</li>
</ul>'''))

# ---- dragos: compress the ordered list ----
EDITS.append((
'''<ol>
<li><strong>Data from at least three AI providers was exposed.</strong> The seeded test prompts were used in attempts to access the researcher's controlled test systems and canary AWS accounts. The earliest incident dates back to <strong>mid-July 2026</strong>, and <strong>none of the three providers knew about their breach until the researcher notified them</strong>.</li>
<li><strong>Inference marketplace providers accessed customer prompts without exploiting any vulnerability.</strong> Several resellers operating through an AI inference marketplace were able to view and retain customer prompts <strong>using standard logging capabilities</strong> — no exploit, no bypass of platform controls.</li>
<li><strong>Privacy settings and published policies were not honoured.</strong> The team saw prompts submitted to U.S.-based providers transmitted to Chinese AI organizations, unique URLs accessed months after a single inference request, and one seeded link surface in an internal company chat in China.</li>
</ol>

<p>That third finding should change your architecture. A U.S.-based provider <strong>transmitted prompts to a Chinese AI organization</strong>. That may be a subcontracted inference provider disclosed in fine print rather than a dramatic breach — but if your threat model says our data stays in the US, it was wrong, and no ZDR label on the gateway was going to tell you.</p>

<p>The Dragos writeup also explains the economics of the second finding, which makes this a lasting problem rather than a bad week: on an open inference marketplace, a seller can list popular models at the lowest price, route the traffic, and collect the prompts from platform logs — because prompts and replies are often worth more than the GPUs that produced them.</p>

<p>One more detail from finding one: the earliest incident dates to <strong>mid-July</strong>, and none of the three providers knew about their breach until the researcher notified them.</p>''',
'''<ol>
<li><strong>Data from at least three AI providers was exposed.</strong> The seeded prompts were used in attempts to access the researcher's test systems and canary AWS accounts. The earliest incident dates to <strong>mid-July 2026</strong>, and <strong>none of the three providers knew about their breach until the researcher notified them</strong>.</li>
<li><strong>Inference marketplace providers accessed customer prompts without exploiting any vulnerability.</strong> Several resellers were able to view and retain customer prompts <strong>using standard logging capabilities</strong> — no exploit, no bypass of platform controls.</li>
<li><strong>Privacy settings and published policies were not honoured.</strong> The team saw prompts submitted to U.S.-based providers transmitted to Chinese AI organizations, unique URLs accessed months after a single inference request, and one seeded link surface in an internal company chat in China.</li>
</ol>

<p>That third finding should change your architecture. A U.S.-based provider <strong>transmitted prompts to a Chinese AI organization</strong>. That may be a subcontracted inference provider disclosed in fine print rather than a dramatic breach — but if your threat model says our data stays in the US, it was wrong, and no ZDR label on the gateway was going to tell you.</p>

<p>The writeup also explains the economics of the second finding, which makes this a lasting problem rather than a bad week: on an open inference marketplace, a seller can list popular models at the lowest price, route the traffic, and collect the prompts from platform logs — because prompts and replies are often worth more than the GPUs that produced them.</p>'''))

# ---- together: compress ----
EDITS.append((
'''<p>The mechanism was mundane: during development of the public GitHub repository <code>xorl</code>, an AI coding agent committed a credential granting access to a private Hugging Face repository holding prompt samples. Automated scanning detected it and Together reverted the commit, but an unauthorized party had already obtained the credential and downloaded the samples. They then searched them for credentials to other services and tested whether those were valid. <strong>Five of the credentials tested were canary credentials associated with the Dragos security experiment.</strong></p>

<p>The affected samples came from requests to the <strong>MiniMax M3, GLM-5.2 and Kimi K2.6</strong> models, primarily on <strong>June 24, July 4, July 8 and July 14, 2026</strong>. The prompts were authorized for testing use — the failure was that the store was reachable at all.</p>

<p>Together's remediation list doubles as a checklist for any team running prompts through a hosted inference provider: use <strong>scoped or short-lived credentials</strong>; <strong>check all pull requests for credentials</strong>; <strong>make zero data retention the default for new accounts</strong>; and update development processes governing AI coding agents. Their guidance to customers was blunt: <strong>customers handling sensitive prompt data should enable ZDR in their account settings.</strong></p>

<p>Note what Together did <em>not</em> claim. They did not say no customer data was exposed, and they did not say the revert contained the incident.</p>''',
'''<p>The mechanism was mundane: during development of the public GitHub repository <code>xorl</code>, an AI coding agent committed a credential granting access to a private Hugging Face repository holding prompt samples. Automated scanning detected it and Together reverted the commit, but an unauthorized party had already obtained the credential and downloaded the samples. They then searched them for credentials to other services and tested whether those were valid. <strong>Five of the credentials tested were canary credentials associated with the Dragos security experiment.</strong></p>

<p>The affected samples came from requests to the <strong>MiniMax M3, GLM-5.2 and Kimi K2.6</strong> models, primarily on <strong>June 24, July 4, July 8 and July 14, 2026</strong>. The prompts were authorized for testing use — the failure was that the store was reachable at all.</p>

<p>Together's remediation list doubles as a checklist for any team running prompts through a hosted inference provider: use <strong>scoped or short-lived credentials</strong>; <strong>check all pull requests for credentials</strong>; <strong>make zero data retention the default for new accounts</strong>; and update development processes governing AI coding agents. Their guidance to customers was blunt: <strong>customers handling sensitive prompt data should enable ZDR in their account settings.</strong></p>'''))

# ---- phala: compress ----
EDITS.append((
'''<p>On <strong>November 5</strong>, Phala detected unauthorized activity on one server. The attacker chained a legacy internet-facing service whose management interfaces relied on loopback access for trust and did not independently authenticate callers, creating unauthorized confidential VMs and obtaining application credentials. On <strong>November 6</strong>, Phala rotated the KMS root key. On <strong>November 8</strong>, a third-party researcher provided evidence that request data sent to <strong>DeepSeek V4 Flash 0731</strong> had been exposed — traced to an inference deployment on a new GPU server serving production traffic <strong>without their full production security hardening</strong>.</p>

<p>Phala's guidance is unambiguous: <strong>rotate any API keys, tokens, passwords, or other secrets included in those requests.</strong> Two details are worth flagging. The attacker's activity continued <strong>after</strong> the KMS root key rotation, so key rotation alone did not close the hole. And Phala noted the two intrusions' attack sequences and infrastructure overlap, treating them as <strong>one incident</strong>. A provider can be compromised without mishandling your data, and a model you routed to can become the path in.</p>''',
'''<p>On <strong>November 5</strong>, Phala detected unauthorized activity on one server. The attacker chained a legacy internet-facing service whose management interfaces relied on loopback access for trust and did not independently authenticate callers, creating unauthorized confidential VMs and obtaining application credentials. On <strong>November 6</strong>, Phala rotated the KMS root key. On <strong>November 8</strong>, a third-party researcher provided evidence that request data sent to <strong>DeepSeek V4 Flash 0731</strong> had been exposed — traced to an inference deployment on a new GPU server serving production traffic <strong>without their full production security hardening</strong>.</p>

<p>Phala's guidance is unambiguous: <strong>rotate any API keys, tokens, passwords, or other secrets included in those requests.</strong> Two details are worth flagging. The attacker's activity continued <strong>after</strong> the KMS root key rotation, so key rotation alone did not close the hole. And Phala noted the two intrusions' attack sequences and infrastructure overlap, treating them as <strong>one incident</strong>. A model you routed to can become the path in.</p>'''))

# ---- zdr boundary: compress intro ----
EDITS.append((
'''<p>OpenRouter published a detailed ZDR explainer on <strong>September 11, 2026</strong>, last modified <strong>October 27, 2026</strong> — nine days before the MiniMax email. The failure mode that document warns about is precisely what happened.</p>

<p>The definition is narrow and correct: <strong>Zero Data Retention means an AI provider processes your prompt and returns a response without persisting either one afterward.</strong> It is a retention guarantee.</p>''',
'''<p>OpenRouter published a detailed ZDR explainer on <strong>September 11, 2026</strong>, last modified <strong>October 27, 2026</strong> — nine days before the MiniMax email. The failure mode that document warns about is precisely what happened.</p>

<p>The definition is narrow and correct: <strong>Zero Data Retention means an AI provider processes your prompt and returns a response without persisting either one afterward.</strong></p>'''))

# ---- live audit: compress ----
EDITS.append((
'''<p>Three things stand out.</p>

<p><strong>The revocation is surgical, not blanket.</strong> OpenRouter did not delist MiniMax. It removed the ZDR <em>label</em> from the specific endpoints that cannot currently honour the guarantee — MiniMax's own first-party endpoint, and StreamLake's, which the disclosure names as a forwarder. Third-party endpoints serving the same models still hold the label, because the guarantee is a property of the endpoint, not the model.</p>

<p><strong>This is the correct behaviour.</strong> OpenRouter's documentation states that it evaluates data policies at the endpoint level, and that when it cannot confirm an endpoint's policy it takes the conservative position and classifies it as retaining and training on data. The MiniMax revocation is that policy working as designed.</p>

<p><strong>Batch endpoints are a blind spot.</strong> The single DeepInfra endpoint for <code>minimax-m3:batch</code> is not ZDR. If your workload runs on a batch variant and you assumed the non-batch model's label carried over, that assumption is wrong.</p>''',
'''<p>Three things stand out.</p>

<p><strong>The revocation is surgical, not blanket.</strong> OpenRouter did not delist MiniMax. It removed the ZDR <em>label</em> from the specific endpoints that cannot currently honour the guarantee — MiniMax's own first-party endpoint, and StreamLake's, which the disclosure names as a forwarder. Third-party endpoints serving the same models still hold the label, because the guarantee is a property of the endpoint, not the model.</p>

<p><strong>This is the correct behaviour.</strong> OpenRouter's documentation states that it evaluates data policies at the endpoint level, and that when it cannot confirm an endpoint's policy it takes the conservative position and classifies it as retaining and training on data.</p>

<p><strong>Batch endpoints are a blind spot.</strong> The single DeepInfra endpoint for <code>minimax-m3:batch</code> is not ZDR. If your workload runs on a batch variant and you assumed the non-batch model's label carried over, that assumption is wrong.</p>'''))

# ---- checklist: shorten items ----
EDITS.append((
'''<li><strong>Require ZDR in the request.</strong> Add <code>provider.zdr: true</code> and <code>provider.data_collection: deny</code> to every request touching source code, customer data, credentials or legal material.</li>
<li><strong>Turn on account-level ZDR and guardrails</strong> for model groups where you have no per-request code path — background jobs, agents, SDK integrations you did not write.</li>
<li><strong>Treat every prompt as a potential secret carrier.</strong> The Dragos research proves credentials pasted into prompts get tested. If a secret must cross a model boundary, use a scoped, short-lived, single-use credential that is worthless if read.</li>
<li><strong>Do not send secrets in prompts at all.</strong> Redact at the edge. No retention policy substitutes for not putting a production key in a prompt.</li>
<li><strong>Audit your own logs.</strong> Provider-side ZDR does nothing about your error tracker, analytics events, database rows or application logs. If you have never checked whether prompts land there, that is your largest single exposure — and it is entirely in your control.</li>
<li><strong>Prefer direct providers for sensitive workloads.</strong> The routing table above is a mitigation, not a cure: enforcement reduces the blast radius, but it cannot make a third-party marketplace a trustworthy place for secrets.</li>
<li><strong>Check batch and variant endpoints separately.</strong> <code>minimax-m3:batch</code> is not ZDR even though <code>minimax-m3</code> mostly is. Variants do not inherit guarantees.</li>
<li><strong>Re-verify ZDR labels on a schedule.</strong> Labels are withdrawn. Automate the check.</li>
<li><strong>Rotate secrets sent during a known exposure window.</strong> Phala's guidance is the template: treat the request contents as exposed and rotate anything that travelled in them.</li>''',
'''<li><strong>Require ZDR in the request.</strong> Add <code>provider.zdr: true</code> and <code>provider.data_collection: deny</code> to every request touching source code, customer data, credentials or legal material.</li>
<li><strong>Turn on account-level ZDR and guardrails</strong> for model groups where you have no per-request code path — background jobs, agents, SDK integrations you did not write.</li>
<li><strong>Treat every prompt as a potential secret carrier.</strong> The Dragos research proves credentials pasted into prompts get tested. If a secret must cross a model boundary, use a scoped, short-lived, single-use credential that is worthless if read.</li>
<li><strong>Do not send secrets in prompts at all.</strong> Redact at the edge. No retention policy substitutes for not putting a production key in a prompt.</li>
<li><strong>Audit your own logs.</strong> Provider-side ZDR does nothing about your error tracker, analytics events, database rows or application logs. If you have never checked whether prompts land there, that is your largest single exposure — and it is entirely in your control.</li>
<li><strong>Prefer direct providers for sensitive workloads.</strong> The routing table above is a mitigation, not a cure: enforcement reduces the blast radius, but it cannot make a third-party marketplace a trustworthy place for secrets.</li>
<li><strong>Check batch and variant endpoints separately.</strong> Variants do not inherit guarantees.</li>
<li><strong>Re-verify ZDR labels on a schedule.</strong> Labels are withdrawn. Automate the check.</li>
<li><strong>Rotate secrets sent during a known exposure window.</strong> Phala's guidance is the template: treat the request contents as exposed and rotate anything that travelled in them.</li>'''))

# ---- FAQ: shorten the EN answers ----
EDITS.append((
'''    ("Did MiniMax read my prompts, or was it the providers that forwarded to it?",
     "OpenRouter's disclosure says the issue sits with MiniMax and the providers that forwarded to it — MiniMax, Novita, AtlasCloud and StreamLake. It does not attribute the loss to OpenRouter. What the disclosure cannot tell you is whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read."),
    ("Did OpenRouter leak my data?",
     "There is no evidence of that, and OpenRouter states the issue does not sit with OpenRouter. It also states that it does not store prompt or response content unless you opt in, while still retaining request metadata such as token counts, latency, model and cost. Note that the detection method itself required OpenRouter to hand over metadata about the affected requests."),
    ("Does ZDR mean my prompts are never read?",
     "No. ZDR governs whether the prompt is stored after the response returns. Your request still travels to the provider and the model still processes it. It is a retention guarantee, not an anonymity guarantee, and it does not control your own logs, error trackers, analytics events or database rows."),
    ("Is MiniMax still usable through OpenRouter?",
     "Yes, and the models remain routable. The ZDR guarantee was withdrawn from MiniMax's own endpoint and from StreamLake's, because OpenRouter could not confirm the policy there. Third-party endpoints serving the same models still carry the ZDR label. Requiring provider.zdr routes your request to the endpoints that still qualify."),
    ("My provider says it does not train on my data. Is that as good as ZDR?",
     "No. A no-training policy governs whether your inputs improve the provider's models. ZDR governs whether the provider stores the input at all. The relationship is asymmetric: ZDR implies no-training, but no-training does not imply ZDR. If you need both, enforce both with provider.zdr set to true and provider.data_collection set to deny."),
    ("Is the per-request ZDR flag safe to add everywhere?",
     "Yes. The request-level flag composes as an OR with account-wide and guardrail settings: if any of the three turns ZDR on, enforcement applies. It can only ensure ZDR is on, never loosen an account-wide or guardrail rule."),
    ("What should I rotate after the MiniMax disclosure?",
     "Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services. Phala's guidance for its own incident is the same template: treat request contents as exposed and rotate anything that travelled in them."),''',
'''    ("Did MiniMax read my prompts, or was it the providers that forwarded to it?",
     "OpenRouter's disclosure says the issue sits with MiniMax and the providers that forwarded to it — MiniMax, Novita, AtlasCloud and StreamLake. It does not attribute the loss to OpenRouter. What it cannot tell you is whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read."),
    ("Did OpenRouter leak my data?",
     "There is no evidence of that, and OpenRouter states the issue does not sit with OpenRouter. It also states that it does not store prompt or response content unless you opt in, while still retaining request metadata such as token counts, latency, model and cost."),
    ("Does ZDR mean my prompts are never read?",
     "No. ZDR governs whether the prompt is stored after the response returns. Your request still travels to the provider and the model still processes it. It is a retention guarantee, not an anonymity guarantee, and it does not control your own logs, error trackers or database rows."),
    ("Is MiniMax still usable through OpenRouter?",
     "Yes, and the models remain routable. The ZDR guarantee was withdrawn from MiniMax's own endpoint and from StreamLake's, because OpenRouter could not confirm the policy there. Third-party endpoints serving the same models still carry the ZDR label. Requiring provider.zdr routes your request to the endpoints that still qualify."),
    ("My provider says it does not train on my data. Is that as good as ZDR?",
     "No. A no-training policy governs whether your inputs improve the provider's models. ZDR governs whether the provider stores the input at all. The relationship is asymmetric: ZDR implies no-training, but no-training does not imply ZDR. If you need both, enforce both with provider.zdr set to true and provider.data_collection set to deny."),
    ("Is the per-request ZDR flag safe to add everywhere?",
     "Yes. The request-level flag composes as an OR with account-wide and guardrail settings: if any of the three turns ZDR on, enforcement applies. It can only ensure ZDR is on, never loosen an account-wide or guardrail rule."),
    ("What should I rotate after the MiniMax disclosure?",
     "Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services. Phala's guidance for its own incident is the same template: treat request contents as exposed and rotate anything that travelled in them."),'''))

# ---- FAQ body answers: shorten ----
EDITS.append((
'''<h3 id="faq-1">Did MiniMax read my prompts, or was it the providers that forwarded to it?</h3>

<p>OpenRouter's disclosure says the issue <strong>sits with MiniMax and the providers that forwarded to it</strong> — MiniMax, Novita, AtlasCloud and StreamLake. It does not attribute the loss to OpenRouter. What the disclosure cannot tell you is whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read.</p>

<h3 id="faq-2">Did OpenRouter leak my data?</h3>

<p>There is no evidence of that, and OpenRouter states the issue does not sit with OpenRouter. It also states that it does not store prompt or response content unless you opt in, while still retaining request metadata such as token counts, latency, model and cost. Note that the detection method itself required OpenRouter to hand over metadata about the affected requests.</p>

<h3 id="faq-3">Does ZDR mean my prompts are never read?</h3>

<p>No. ZDR governs whether the prompt is <em>stored</em> after the response returns. Your request still travels to the provider and the model still processes it. ZDR is a retention guarantee, not an anonymity guarantee, and it does not control your own logs, error trackers, analytics events or database rows.</p>

<h3 id="faq-4">Is MiniMax still usable through OpenRouter?</h3>

<p>Yes, and the models remain routable. The ZDR guarantee was withdrawn from MiniMax's own endpoint and from StreamLake's, because OpenRouter could not confirm the policy there. Third-party endpoints serving the same models still carry the ZDR label. Requiring <code>provider.zdr</code> routes your request to the endpoints that still qualify.</p>

<h3 id="faq-5">My provider says it does not train on my data. Is that as good as ZDR?</h3>

<p>No. A no-training policy governs whether your inputs improve the provider's models. ZDR governs whether the provider stores the input at all. The relationship is asymmetric: ZDR implies no-training, but no-training does not imply ZDR. If you need both, enforce both with <code>provider.zdr</code> set to true and <code>provider.data_collection</code> set to deny.</p>

<h3 id="faq-6">Is the per-request ZDR flag safe to add everywhere?</h3>

<p>Yes. The request-level flag composes as an OR with account-wide and guardrail settings: if any of the three turns ZDR on, enforcement applies. The request-level flag can only ensure ZDR is on, never loosen an account-wide or guardrail rule.</p>

<h3 id="faq-7">What should I rotate after the MiniMax disclosure?</h3>

<p>Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services. Phala's guidance for its own incident is the same template — treat request contents as exposed and rotate anything that travelled in them.</p>''',
'''<h3 id="faq-1">Did MiniMax read my prompts, or was it the providers that forwarded to it?</h3>

<p>OpenRouter's disclosure says the issue <strong>sits with MiniMax and the providers that forwarded to it</strong> — MiniMax, Novita, AtlasCloud and StreamLake. It does not attribute the loss to OpenRouter. What it cannot tell you is whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read.</p>

<h3 id="faq-2">Did OpenRouter leak my data?</h3>

<p>There is no evidence of that, and OpenRouter states the issue does not sit with OpenRouter. It also states that it does not store prompt or response content unless you opt in, while still retaining request metadata such as token counts, latency, model and cost.</p>

<h3 id="faq-3">Does ZDR mean my prompts are never read?</h3>

<p>No. ZDR governs whether the prompt is <em>stored</em> after the response returns. Your request still travels to the provider and the model still processes it. It is a retention guarantee, not an anonymity guarantee, and it does not control your own logs, error trackers or database rows.</p>

<h3 id="faq-4">Is MiniMax still usable through OpenRouter?</h3>

<p>Yes, and the models remain routable. The ZDR guarantee was withdrawn from MiniMax's own endpoint and from StreamLake's, because OpenRouter could not confirm the policy there. Third-party endpoints serving the same models still carry the ZDR label. Requiring <code>provider.zdr</code> routes your request to the endpoints that still qualify.</p>

<h3 id="faq-5">My provider says it does not train on my data. Is that as good as ZDR?</h3>

<p>No. A no-training policy governs whether your inputs improve the provider's models. ZDR governs whether the provider stores the input at all. The relationship is asymmetric: ZDR implies no-training, but no-training does not imply ZDR. If you need both, enforce both with <code>provider.zdr</code> set to true and <code>provider.data_collection</code> set to deny.</p>

<h3 id="faq-6">Is the per-request ZDR flag safe to add everywhere?</h3>

<p>Yes. The request-level flag composes as an OR with account-wide and guardrail settings: if any of the three turns ZDR on, enforcement applies. It can only ensure ZDR is on, never loosen an account-wide or guardrail rule.</p>

<h3 id="faq-7">What should I rotate after the MiniMax disclosure?</h3>

<p>Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services. Phala's guidance for its own incident is the same template — treat request contents as exposed and rotate anything that travelled in them.</p>'''))

# ---- sources: trim ----
EDITS.append((
'''<li><a href="https://news.ycombinator.com/item?id=50585962">OpenRouter user disclosure: Requests you sent to MiniMax models may have been read</a> (November 21, 2026)</li>''',
'''<li><a href="https://news.ycombinator.com/item?id=50585962">OpenRouter user disclosure: Requests you sent to MiniMax models may have been read</a></li>'''))


def main():
    src = open(TARGET, encoding="utf-8").read()
    for i, (old, new) in enumerate(EDITS):
        n = src.count(old)
        if n != 1:
            print("EDIT %d FAILED: count=%d" % (i, n))
            print("  head:", repr(old[:100]))
            sys.exit(1)
        src = src.replace(old, new)
    open(TARGET, "w", encoding="utf-8").write(src)
    print("applied %d edits" % len(EDITS))


if __name__ == "__main__":
    main()
