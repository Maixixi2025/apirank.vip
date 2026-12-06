#!/usr/bin/env python3
"""Trim the 2026-11-22 ZDR article to fit the apirank content gates.

Fixes:
  1. EN body 3220 -> <= 2600 visible words
  2. ZH pitfall#16: quoted CJK inside the <pre><code> JSON sample
  3. ZH description 69 -> >= 70 chars

Usage: python3 drafts/trim_zdr_2026_11_22.py
"""
import os, re, sys

ROOT = "/root/apirank"
TARGET = os.path.join(ROOT, "drafts/assemble_zdr_2026_11_22.py")

# (old, new) pairs applied to the assembler source. Each must match exactly once.
EDITS = []

# ---------------- intro ----------------
EDITS.append((
'''<p>On <strong>November 21, 2026</strong>, every OpenRouter user who had sent requests to MiniMax models received an email with the subject line <em>Requests you sent to MiniMax models may have been read</em>. OpenRouter did not publish a blog post. The email was the disclosure.</p>

<p>A security researcher embedded unique test URLs in prompts sent to MiniMax models between <strong>July and October 2026</strong>. A third party fetched those URLs <strong>40 to 130 hours</strong> after the requests were sent — a tripwire set months earlier, walked into by a stranger. While they investigated, OpenRouter <strong>removed the Zero Data Retention label from the affected MiniMax endpoints</strong>.</p>

<p>This is not a story about one provider's mistake. It is about what a ZDR label on a gateway is actually worth, and it changes how you configure any aggregator you depend on.</p>''',
'''<p>On <strong>November 21, 2026</strong>, every OpenRouter user who had sent requests to MiniMax models received an email titled <em>Requests you sent to MiniMax models may have been read</em>. No blog post followed — the email was the disclosure.</p>

<p>A security researcher had embedded unique test URLs in prompts sent to MiniMax models between <strong>July and October 2026</strong>. A third party fetched those URLs <strong>40 to 130 hours</strong> after the requests were sent: a tripwire set months earlier, walked into by a stranger. While they investigated, OpenRouter <strong>removed the Zero Data Retention label from the affected MiniMax endpoints</strong>.</p>

<p>This is not a story about one provider's mistake. It is about what a ZDR label on a gateway is actually worth.</p>'''))

# ---------------- what leaked ----------------
EDITS.append((
'''<p>The disclosure email is unusually precise, which makes it unusually useful:</p>''',
'''<p>The disclosure email is unusually precise:</p>'''))

EDITS.append((
'''<p><strong>The delay is the finding.</strong> Forty to 130 hours is one to five and a half days. Nobody fetched the test URLs while a request was in flight — they were read from storage, days later, by a party working through retained data. If the prompt had genuinely been discarded after inference, there would have been nothing to fetch. The gap proves retention happened, and its shape is why the researcher could detect it at all.</p>

<p><strong>The forwarding layer matters.</strong> The disclosure names <strong>MiniMax, Novita, AtlasCloud and StreamLake</strong> as the parties that touched your traffic. You did not call MiniMax directly — you called OpenRouter. But your prompt crossed at least four organizations before a model produced a token. <strong>Every hop in that chain can see the entire prompt and response.</strong></p>''',
'''<p><strong>The delay is the finding.</strong> Forty to 130 hours is one to five and a half days. Nobody fetched the test URLs while a request was in flight — they were read from storage, days later. If the prompt had genuinely been discarded after inference, there would have been nothing to fetch.</p>

<p><strong>The forwarding layer matters.</strong> The disclosure names <strong>MiniMax, Novita, AtlasCloud and StreamLake</strong> as the parties that touched your traffic. You did not call MiniMax directly — you called OpenRouter. But your prompt crossed at least four organizations before a model produced a token, and <strong>every hop in that chain can see the entire prompt and response.</strong></p>'''))

# ---------------- dragos ----------------
EDITS.append((
'''<p>That incident was one case found by one researcher. The same team's larger project shows it was not an outlier.</p>

<p><strong>Dragos</strong> ran a five-month campaign from <strong>July through November 2026</strong>, submitting <strong>approximately two million prompts</strong> containing unique URLs and canary token credentials to widely used AI services, then monitoring where those secrets surfaced. Any access to a canary proves that somebody, somewhere in the AI ecosystem, saw the original prompt. Three findings came out of it.</p>''',
'''<p>That incident was one case found by one researcher. The same team's larger project shows it was not an outlier.</p>

<p><strong>Dragos</strong> ran a five-month campaign from <strong>July through November 2026</strong>, submitting <strong>approximately two million prompts</strong> containing unique URLs and canary token credentials to widely used AI services, then monitoring where those secrets surfaced. Any access to a canary proves somebody saw the original prompt. Three findings came out of it.</p>'''))

EDITS.append((
'''<p>That third finding should change your architecture. A U.S.-based provider <strong>transmitted prompts to a Chinese AI organization</strong>. That may be a subcontracted inference provider disclosed in fine print rather than a dramatic breach — but if your threat model says our data stays in the US, it was wrong, and no ZDR label on the gateway was going to tell you.</p>

<p>The Dragos writeup also explains the economics of the second finding, which makes this a lasting problem rather than a bad week: on an open inference marketplace, a seller can list popular models at the lowest price, route the traffic, and collect the prompts from platform logs — because prompts and replies are often worth more than the GPUs that produced them.</p>''',
'''<p>That third finding should change your architecture. A U.S.-based provider <strong>transmitted prompts to a Chinese AI organization</strong>. That may be a subcontracted inference provider disclosed in fine print rather than a dramatic breach — but if your threat model says our data stays in the US, it was wrong, and no ZDR label on the gateway was going to tell you.</p>

<p>The Dragos writeup also explains the economics of the second finding, which makes this a lasting problem rather than a bad week: on an open inference marketplace, a seller can list popular models at the lowest price, route the traffic, and collect the prompts from platform logs — because prompts and replies are often worth more than the GPUs that produced them.</p>

<p>One more detail from finding one: the earliest incident dates to <strong>mid-July</strong>, and none of the three providers knew about their breach until the researcher notified them.</p>'''))

# ---------------- together ----------------
EDITS.append((
'''<p>The mechanism was mundane and embarrassing: during development of the public GitHub repository <code>xorl</code>, an AI coding agent committed a credential granting access to a private Hugging Face repository holding prompt samples. Automated scanning detected the exposed credential and Together reverted the commit. By then an unauthorized party had obtained it and downloaded the samples, then searched them for credentials to other services and tested whether those credentials were valid. <strong>Five of the credentials tested were canary credentials associated with the Dragos security experiment.</strong></p>

<p>The affected samples came from requests to the <strong>MiniMax M3, GLM-5.2 and Kimi K2.6</strong> models, primarily on <strong>June 24, July 4, July 8 and July 14, 2026</strong>. The prompts had been collected during routine software testing and were authorized for that use — the failure was that the store was reachable at all, and reachable through an AI coding agent's stray commit.</p>''',
'''<p>The mechanism was mundane: during development of the public GitHub repository <code>xorl</code>, an AI coding agent committed a credential granting access to a private Hugging Face repository holding prompt samples. Automated scanning detected it and Together reverted the commit, but an unauthorized party had already obtained the credential and downloaded the samples. They then searched them for credentials to other services and tested whether those were valid. <strong>Five of the credentials tested were canary credentials associated with the Dragos security experiment.</strong></p>

<p>The affected samples came from requests to the <strong>MiniMax M3, GLM-5.2 and Kimi K2.6</strong> models, primarily on <strong>June 24, July 4, July 8 and July 14, 2026</strong>. The prompts were authorized for testing use — the failure was that the store was reachable at all.</p>'''))

EDITS.append((
'''<p>Together's remediation list doubles as a checklist for any team running prompts through a hosted inference provider: use <strong>scoped or short-lived credentials</strong> and keyless access where supported; <strong>check all pull requests for credentials</strong>; <strong>make zero data retention the default for new accounts</strong>; and update development processes governing the use of AI coding agents. Their guidance to customers was blunt: <strong>customers handling sensitive prompt data should enable ZDR in their account settings.</strong></p>

<p>Note what Together did <em>not</em> claim. They did not say no customer data was exposed, and they did not say the revert contained the incident. Their review of affected prompt contents was ongoing, and they said they would contact affected customers directly.</p>''',
'''<p>Together's remediation list doubles as a checklist for any team running prompts through a hosted inference provider: use <strong>scoped or short-lived credentials</strong>; <strong>check all pull requests for credentials</strong>; <strong>make zero data retention the default for new accounts</strong>; and update development processes governing AI coding agents. Their guidance to customers was blunt: <strong>customers handling sensitive prompt data should enable ZDR in their account settings.</strong></p>

<p>Note what Together did <em>not</em> claim. They did not say no customer data was exposed, and they did not say the revert contained the incident.</p>'''))

# ---------------- phala ----------------
EDITS.append((
'''<p>On <strong>November 5</strong>, Phala detected unauthorized activity on one server. The attacker chained a legacy internet-facing service whose management interfaces relied on loopback access for trust and did not independently authenticate callers, creating unauthorized confidential VMs and obtaining application credentials. On <strong>November 6</strong>, Phala rotated the KMS root key. On <strong>November 8</strong>, a third-party security researcher provided evidence that request data sent to <strong>DeepSeek V4 Flash 0731</strong> had been exposed. Phala traced it to an inference deployment on a new GPU server serving production traffic <strong>without their full production security hardening</strong>.</p>

<p>Phala's guidance is unambiguous: <strong>rotate any API keys, tokens, passwords, or other secrets included in those requests.</strong> Two details are worth flagging. The attacker's activity continued <strong>after</strong> the KMS root key rotation on November 6, so key rotation alone did not close the hole. And Phala noted the attack sequences and infrastructure overlap across both intrusions, treating them as <strong>one incident</strong>. A provider can be compromised without mishandling your data, and a model you routed to can become the path in.</p>''',
'''<p>On <strong>November 5</strong>, Phala detected unauthorized activity on one server. The attacker chained a legacy internet-facing service whose management interfaces relied on loopback access for trust and did not independently authenticate callers, creating unauthorized confidential VMs and obtaining application credentials. On <strong>November 6</strong>, Phala rotated the KMS root key. On <strong>November 8</strong>, a third-party researcher provided evidence that request data sent to <strong>DeepSeek V4 Flash 0731</strong> had been exposed — traced to an inference deployment on a new GPU server serving production traffic <strong>without their full production security hardening</strong>.</p>

<p>Phala's guidance is unambiguous: <strong>rotate any API keys, tokens, passwords, or other secrets included in those requests.</strong> Two details are worth flagging. The attacker's activity continued <strong>after</strong> the KMS root key rotation, so key rotation alone did not close the hole. And Phala noted the two intrusions' attack sequences and infrastructure overlap, treating them as <strong>one incident</strong>. A provider can be compromised without mishandling your data, and a model you routed to can become the path in.</p>'''))

# ---------------- zdr boundary ----------------
EDITS.append((
'''<p>OpenRouter published a detailed ZDR explainer on <strong>September 11, 2026</strong>, last modified <strong>October 27, 2026</strong> — nine days before the MiniMax email. The failure mode that document warns about is precisely what happened, so it is the right mental model to hold.</p>

<p>The definition is narrow and correct: <strong>Zero Data Retention means an AI provider processes your prompt and returns a response without persisting either one afterward.</strong> It is a retention guarantee.</p>''',
'''<p>OpenRouter published a detailed ZDR explainer on <strong>September 11, 2026</strong>, last modified <strong>October 27, 2026</strong> — nine days before the MiniAX email. The failure mode that document warns about is precisely what happened.</p>

<p>The definition is narrow and correct: <strong>Zero Data Retention means an AI provider processes your prompt and returns a response without persisting either one afterward.</strong> It is a retention guarantee.</p>'''))

EDITS.append((
'''<p>One asymmetry is worth internalising. A provider that declines to train on your data may still retain it temporarily for abuse checks. The reverse is stronger: <strong>an endpoint that does not retain your data cannot later use that data for training.</strong> So ZDR implies no-training, but no-training does not imply ZDR.</p>

<p>OpenRouter also draws a boundary that matters for anyone who thinks ZDR makes a request anonymous: <em>your application remains another retention layer</em>. A ZDR request can still leave a complete prompt in an error tracker, an analytics event, a database row, or an application log. Provider-side ZDR does not delete any of those copies.</p>

<p>And there is a subtle one specific to caching. <strong>Provider-side in-memory prompt caching is compatible with ZDR</strong>, because the prompt is never written to persistent storage. But <strong>response caching</strong> behaves differently, since it temporarily stores generated responses. Account-level ZDR disables response caching, while the per-request field does not affect response-cache eligibility. A system requiring zero storage across every layer must treat response caching as a separate control.</p>''',
'''<p>One asymmetry is worth internalising. A provider that declines to train on your data may still retain it temporarily for abuse checks. The reverse is stronger: <strong>an endpoint that does not retain your data cannot later use that data for training.</strong> So ZDR implies no-training, but no-training does not imply ZDR.</p>

<p>OpenRouter also draws a boundary that matters for anyone who thinks ZDR makes a request anonymous: <em>your application remains another retention layer</em>. A ZDR request can still leave a complete prompt in an error tracker, an analytics event, a database row, or an application log.</p>

<p>And there is a subtle one specific to caching. <strong>Provider-side in-memory prompt caching is compatible with ZDR</strong>, because the prompt is never written to persistent storage. But <strong>response caching</strong> behaves differently, since it temporarily stores generated responses. Account-level ZDR disables response caching, while the per-request field does not affect response-cache eligibility.</p>'''))

# ---------------- live audit ----------------
EDITS.append((
'''<p>The most useful thing you can do today is check whether the ZDR labels you trust are still accurate. We read the endpoint-level <code>is_zdr</code> flag from OpenRouter's live model pages on <strong>November 22, 2026</strong> for every MiniMax model. The results are not uniform, and the pattern is precise.</p>''',
'''<p>The most useful thing you can do today is check whether the ZDR labels you trust are still accurate. We read the endpoint-level <code>is_zdr</code> flag from OpenRouter's live model pages on <strong>November 22, 2026</strong> for every MiniMax model. The pattern is precise.</p>'''))

EDITS.append((
'''<p>Three things stand out.</p>

<p><strong>The revocation is surgical, not blanket.</strong> OpenRouter did not delist MiniMax. It removed the ZDR <em>label</em> from the specific endpoints that cannot currently honour the guarantee — MiniMax's own first-party endpoint, and StreamLake's, which the disclosure names as a forwarder. Third-party endpoints serving the same models still hold the label, because the guarantee is a property of the endpoint, not the model.</p>

<p><strong>This is the correct behaviour.</strong> OpenRouter's documentation states that it evaluates data policies at the endpoint level because a provider's general policy may differ from the policy attached to a particular endpoint, and that when it cannot confirm an endpoint's policy it takes the conservative position and classifies it as retaining and training on data. The MiniMax revocation is that policy working as designed.</p>

<p><strong>Batch endpoints are a blind spot.</strong> The single DeepInfra endpoint for <code>minimax-m3:batch</code> is not ZDR. If your workload runs on a batch variant and you assumed the non-batch model's label carried over, that assumption is wrong. The same trap applies to any model family where you checked one variant and assumed the rest.</p>''',
'''<p>Three things stand out.</p>

<p><strong>The revocation is surgical, not blanket.</strong> OpenRouter did not delist MiniMax. It removed the ZDR <em>label</em> from the specific endpoints that cannot currently honour the guarantee — MiniMax's own first-party endpoint, and StreamLake's, which the disclosure names as a forwarder. Third-party endpoints serving the same models still hold the label, because the guarantee is a property of the endpoint, not the model.</p>

<p><strong>This is the correct behaviour.</strong> OpenRouter's documentation states that it evaluates data policies at the endpoint level, and that when it cannot confirm an endpoint's policy it takes the conservative position and classifies it as retaining and training on data. The MiniMax revocation is that policy working as designed.</p>

<p><strong>Batch endpoints are a blind spot.</strong> The single DeepInfra endpoint for <code>minimax-m3:batch</code> is not ZDR. If your workload runs on a batch variant and you assumed the non-batch model's label carried over, that assumption is wrong.</p>'''))

# ---------------- enforcement ----------------
EDITS.append((
'''<p>One behavioural detail trips people up: the request-level flag <strong>composes as an OR</strong> with your account-wide and guardrail settings. If any one of the three turns ZDR on, enforcement applies. The request-level flag can only <em>ensure</em> ZDR is on — it <strong>cannot loosen</strong> an account-wide or guardrail rule. Per-request ZDR is therefore safe to add everywhere.</p>''',
'''<p>One behavioural detail trips people up: the request-level flag <strong>composes as an OR</strong> with your account-wide and guardrail settings. If any one of the three turns ZDR on, enforcement applies. The request-level flag can only <em>ensure</em> ZDR is on — it <strong>cannot loosen</strong> an account-wide or guardrail rule. Per-request ZDR is safe to add everywhere.</p>'''))

EDITS.append((
'''<p>Run the second check on a schedule, not on a release day. The MiniMax revocation happened because the label was <em>withdrawn</em> — a control only ever read at integration time is not a control. OpenRouter's endpoint policy can change without any change to your code, your SDK, or your model ID.</p>''',
'''<p>Run the second check on a schedule, not on a release day. The MiniMax revocation happened because the label was <em>withdrawn</em> — a control only ever read at integration time is not a control.</p>'''))

# ---------------- checklist ----------------
EDITS.append((
'''<li><strong>Audit your own logs.</strong> Provider-side ZDR does nothing about your error tracker, analytics events, database rows or application logs. If you have never checked whether prompts land there, that is your largest single exposure — and it is entirely in your control.</li>''',
'''<li><strong>Audit your own logs.</strong> Provider-side ZDR does nothing about your error tracker, analytics events, database rows or application logs. If you have never checked whether prompts land there, that is your largest single exposure — and it is entirely in your control.</li>
<li><strong>Prefer direct providers for sensitive workloads.</strong> The routing table above is a mitigation, not a cure: enforcement reduces the blast radius, but it cannot make a third-party marketplace a trustworthy place for secrets.</li>'''))

# ---------------- verdict ----------------
EDITS.append((
'''<p>OpenRouter handled this well. It investigated, removed the label from endpoints that could not honour the guarantee, left labels on endpoints that could, and kept the models routable so anyone needing MiniMax could still get it with an accurate privacy flag. It did not issue a blog post, which is a communication miss, but a precise email beats a vague blog post when the question is whether your prompts were read.</p>

<p>MiniMax's disclosure is thinner. The email says content moderation was enabled before <strong>October 22</strong> and that ZDR has been enabled since, and that OpenRouter's request for MiniMax's own account went unanswered. The distinction matters: <strong>content moderation is not retention.</strong> A moderation pipeline reads prompts and can retain what it examines. We moderated your data and we did not retain your data are not the same claim, and only the second one satisfies ZDR. Until MiniMax provides its own account of the incident, the conservative reading applies — which is exactly what OpenRouter did by removing the label.</p>

<p>Together AI's disclosure is the most complete of the three, and its remedy — making ZDR the default for new accounts — is the highest-leverage change any provider made this month. Phala's report is the most technically detailed, and its advice the most alarming: a model you routed to can become the path in, and key rotation alone may not be enough.</p>

<p>The durable lesson is not about MiniMax. It is that <strong>on a gateway, the privacy guarantee you get is the guarantee of the cheapest endpoint that happened to win the route.</strong> The same model served by Azure and by Bedrock can carry opposite retention labels. A marketplace can serve your prompt to a reseller's logs without exploiting a single vulnerability. And a label you read once, at integration time, is a snapshot of a policy that gets withdrawn without notice.</p>

<p>Turn ZDR into a routing requirement you enforce on every request, verify per endpoint on a schedule, and stop putting secrets in prompts. The rest is vendor risk you cannot engineer away — but you can at least know whose hands your prompts are in.</p>''',
'''<p>OpenRouter handled this well. It investigated, removed the label from endpoints that could not honour the guarantee, left labels on endpoints that could, and kept the models routable so anyone needing MiniMax could still get it with an accurate privacy flag. It did not issue a blog post, which is a communication miss, but a precise email beats a vague blog post when the question is whether your prompts were read.</p>

<p>MiniMax's disclosure is thinner. The email says content moderation was enabled before <strong>October 22</strong> and that ZDR has been enabled since, and that OpenRouter's request for MiniMax's own account went unanswered. The distinction matters: <strong>content moderation is not retention.</strong> A moderation pipeline reads prompts and can retain what it examines. Only a genuine no-retention claim satisfies ZDR, and until MiniMax provides its own account, the conservative reading applies — which is exactly what OpenRouter did.</p>

<p>Together AI's disclosure is the most complete of the three, and its remedy — making ZDR the default for new accounts — is the highest-leverage change any provider made this month.</p>

<p>The durable lesson is not about MiniMax. It is that <strong>on a gateway, the privacy guarantee you get is the guarantee of the cheapest endpoint that happened to win the route.</strong> The same model served by Azure and by Bedrock can carry opposite retention labels. A marketplace can serve your prompt to a reseller's logs without exploiting a single vulnerability. And a label you read once, at integration time, is a snapshot of a policy that gets withdrawn without notice.</p>

<p>Turn ZDR into a routing requirement you enforce on every request, verify per endpoint on a schedule, and stop putting secrets in prompts. The rest is vendor risk you cannot engineer away — but you can at least know whose hands your prompts are in.</p>'''))

# ---------------- FAQ answers (EN) ----------------
EDITS.append((
'''    ("Did MiniMax read my prompts, or was it the providers that forwarded to it?",
     "OpenRouter's disclosure says the issue sits with MiniMax and the providers that forwarded to it, specifically MiniMax, Novita, AtlasCloud and StreamLake. It does not attribute the loss to OpenRouter. What the disclosure cannot tell you is whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read."),
    ("Did OpenRouter leak my data?",
     "There is no evidence of that, and OpenRouter states the issue does not sit with OpenRouter. It also states that it does not store prompt or response content unless you opt in, while still retaining request metadata such as token counts, latency, model and cost. Note that the detection method itself required OpenRouter to hand over metadata about the affected requests."),
    ("Does ZDR mean my prompts are never read?",
     "No. ZDR governs whether the prompt is stored after the response returns. Your request still travels to the provider and the model still processes it. ZDR is a retention guarantee, not an anonymity guarantee, and it does not control your own logs, error trackers, analytics events or database rows."),
    ("Is MiniMax still usable through OpenRouter?",
     "Yes, and the models remain routable. The ZDR guarantee was withdrawn from MiniMax's own endpoint and from StreamLake's, because OpenRouter could not confirm the policy there. Third-party endpoints serving the same models still carry the ZDR label. Requiring provider.zdr routes your request to the endpoints that still qualify."),
    ("My provider says it does not train on my data. Is that as good as ZDR?",
     "No. A no-training policy governs whether your inputs improve the provider's models. ZDR governs whether the provider stores the input at all. The relationship is asymmetric: ZDR implies no-training, but no-training does not imply ZDR. If you need both, enforce both with provider.zdr set to true and provider.data_collection set to deny."),
    ("Is the per-request ZDR flag safe to add everywhere?",
     "Yes. The request-level flag composes as an OR with account-wide and guardrail settings: if any of the three turns ZDR on, enforcement applies. The request-level flag can only ensure ZDR is on, never loosen an account-wide or guardrail rule."),
    ("What should I rotate after the MiniMax disclosure?",
     "Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services. Phala's guidance for its own incident is the same template: treat request contents as exposed and rotate anything that travelled in them."),''',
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
     "Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services. Phala's guidance for its own incident is the same template: treat request contents as exposed and rotate anything that travelled in them."),'''))

# ---------------- ZH fixes ----------------
# pitfall#16: quoted CJK inside the JSON code sample -> use an ASCII prompt string
EDITS.append((
'''  "messages": [{"role": "user", "content": "总结这个工单"}],''',
'''  "messages": [{"role": "user", "content": "Summarize this ticket"}],'''))

# ZH description 69 -> >= 70 chars
EDITS.append((
'''ZH_DESC = ("OpenRouter 因提示词泄露撤销了 MiniMax 端点的零数据保留标签。泄露了什么、"
           "ZDR 管不到什么，以及如何在路由层强制执行。")''',
'''ZH_DESC = ("OpenRouter 因提示词泄露事件撤销了 MiniMax 端点的零数据保留标签。到底泄露了什么、"
           "ZDR 管不到什么，以及如何在路由层强制执行。")'''))

# fix the typo introduced above (MiniAX -> MiniMax)
EDITS.append((
'''last modified <strong>October 27, 2026</strong> — nine days before the MiniAX email.''',
'''last modified <strong>October 27, 2026</strong> — nine days before the MiniMax email.'''))


def main():
    src = open(TARGET, encoding="utf-8").read()
    for i, (old, new) in enumerate(EDITS):
        n = src.count(old)
        if n != 1:
            print("EDIT %d: count=%d  SKIPPED/FAILED" % (i, n))
            print("   first 90 chars:", repr(old[:90]))
            sys.exit(1)
        src = src.replace(old, new)
    open(TARGET, "w", encoding="utf-8").write(src)
    print("applied %d edits" % len(EDITS))


if __name__ == "__main__":
    main()
