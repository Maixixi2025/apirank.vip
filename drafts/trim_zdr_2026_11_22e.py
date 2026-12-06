#!/usr/bin/env python3
"""Fifth trim pass for the 2026-11-22 ZDR article: EN 2724 -> <= 2580 visible words."""
import os, re, sys

ROOT = "/root/apirank"
TARGET = os.path.join(ROOT, "drafts/assemble_zdr_2026_11_22.py")

EDITS = []

# remove the Together-summary paragraph (duplicates the verdict section)
EDITS.append((
'''The prompts were authorized for testing use — the failure was that the store was reachable at all.</p>

<p>Between the two, Together's is the most complete disclosure of the three, and its remedy — making ZDR the default for new accounts — is the highest-leverage change any provider made this month.</p>''',
'''The prompts were authorized for testing use — the failure was that the store was reachable at all.</p>'''))

# intro para 0: trim
EDITS.append((
'''<p>On <strong>November 21, 2026</strong>, every OpenRouter user who had sent requests to MiniMax models received an email titled <em>Requests you sent to MiniMax models may have been read</em>. No blog post followed — the email was the disclosure.</p>''',
'''<p>On <strong>November 21, 2026</strong>, every OpenRouter user who had sent requests to MiniMax models received an email titled <em>Requests you sent to MiniMax models may have been read</em>. No blog post followed — the email was the disclosure.</p>'''))

# intro para 1: trim
EDITS.append((
'''<p>A security researcher had embedded unique test URLs in prompts sent to MiniMax models between <strong>July and October 2026</strong>. A third party fetched those URLs <strong>40 to 130 hours</strong> after the requests were sent: a tripwire set months earlier, walked into by a stranger. While they investigated, OpenRouter <strong>removed the Zero Data Retention label from the affected MiniMax endpoints</strong>.</p>''',
'''<p>A security researcher had embedded unique test URLs in prompts sent to MiniMax models between <strong>July and October 2026</strong>. A third party fetched those URLs <strong>40 to 130 hours</strong> after the requests were sent: a tripwire set months earlier, walked into by a stranger. OpenRouter then <strong>removed the Zero Data Retention label from the affected MiniMax endpoints</strong>.</p>'''))

# dragos para 7: trim
EDITS.append((
'''<p>That third finding should change your architecture. A U.S.-based provider <strong>transmitted prompts to a Chinese AI organization</strong>. That may be a subcontracted inference provider disclosed in fine print rather than a dramatic breach — but if your threat model says our data stays in the US, it was wrong, and no ZDR label on the gateway was going to tell you.</p>''',
'''<p>That third finding should change your architecture. A U.S.-based provider <strong>transmitted prompts to a Chinese AI organization</strong>. That may be a subcontracted inference provider disclosed in fine print rather than a dramatic breach — but if your threat model says our data stays in the US, it was wrong, and no ZDR label on the gateway would have told you.</p>'''))

# together mechanism: trim
EDITS.append((
'''<p>The mechanism was mundane: during development of the public GitHub repository <code>xorl</code>, an AI coding agent committed a credential granting access to a private Hugging Face repository holding prompt samples. Automated scanning detected it and Together reverted the commit, but an unauthorized party had already obtained the credential and downloaded the samples, then searched them for credentials to other services and tested whether those were valid. <strong>Five of the credentials tested were canary credentials associated with the Dragos security experiment.</strong></p>''',
'''<p>The mechanism was mundane: during development of the public GitHub repository <code>xorl</code>, an AI coding agent committed a credential granting access to a private Hugging Face repository holding prompt samples. Automated scanning detected it and Together reverted the commit, but an unauthorized party had already obtained the credential, downloaded the samples, and searched them for credentials to other services. <strong>Five of the credentials tested were canary credentials associated with the Dragos security experiment.</strong></p>'''))

# phala mechanism: trim
EDITS.append((
'''<p>On <strong>November 5</strong>, Phala detected unauthorized activity on one server. The attacker chained a legacy internet-facing service whose management interfaces relied on loopback access for trust and did not authenticate callers, creating unauthorized confidential VMs and obtaining application credentials. On <strong>November 6</strong>, Phala rotated the KMS root key. On <strong>November 8</strong>, a third-party researcher provided evidence that request data sent to <strong>DeepSeek V4 Flash 0731</strong> had been exposed — traced to an inference deployment on a new GPU server serving production traffic <strong>without their full production security hardening</strong>.</p>''',
'''<p>On <strong>November 5</strong>, Phala detected unauthorized activity on one server. The attacker chained a legacy internet-facing service whose management interfaces relied on loopback access for trust and did not authenticate callers, creating unauthorized confidential VMs and obtaining application credentials. On <strong>November 6</strong>, Phala rotated the KMS root key. On <strong>November 8</strong>, a third-party researcher provided evidence that request data sent to <strong>DeepSeek V4 Flash 0731</strong> had been exposed — traced to an inference deployment serving production traffic <strong>without full production security hardening</strong>.</p>'''))

# enforcement intro: trim
EDITS.append((
'''<p>OpenRouter's guidance is the right shape: treat ZDR as an <strong>enforceable routing requirement</strong>, not a label you read once. There are three layers, and they compose.</p>''',
'''<p>Treat ZDR as an <strong>enforceable routing requirement</strong>, not a label you read once. There are three layers, and they compose.</p>'''))

# layer 2: trim
EDITS.append((
'''<p>You can enforce ZDR across every request without touching your code, from your account's privacy settings or from guardrails. Guardrails can require ZDR <strong>per model group</strong> — Anthropic, OpenAI, Google, SpaceXSI and non-frontier endpoints — so you can require it where it matters without blanketing the rest.</p>''',
'''<p>You can enforce ZDR across every request without touching your code, from your account's privacy settings or from guardrails. Guardrails can require ZDR <strong>per model group</strong> — Anthropic, OpenAI, Google, SpaceXSI and non-frontier endpoints — so you can require it where it matters.</p>'''))

# layer 3: trim
EDITS.append((
'''<p>Because the guarantee lives on the endpoint, your verification has to live there too. Two checks are worth automating:</p>''',
'''<p>Because the guarantee lives on the endpoint, your verification has to live there too. Two checks to automate:</p>'''))

# checklist intro: trim
EDITS.append((
'''<p>What actually changes your exposure, roughly in order of importance:</p>''',
'''<p>What actually changes your exposure, roughly in order of importance:</p>'''))

# final verdict para: trim
EDITS.append((
'''<p>Turn ZDR into a routing requirement you enforce on every request, verify per endpoint on a schedule, and stop putting secrets in prompts. The rest is vendor risk you cannot engineer away — but you can at least know whose hands your prompts are in.</p>''',
'''<p>Turn ZDR into a routing requirement you enforce on every request, verify per endpoint on a schedule, and stop putting secrets in prompts. The rest is vendor risk you cannot engineer away — but you can at least know whose hands your prompts are in.</p>'''))

# sources: drop the date annotations
EDITS.append((
'''<li><a href="https://www.together.ai/blog/security-event-prompt-leakage-for-requests-in-june-and-july-of-2026">Together AI: Security event — prompt leakage for requests in June and July of 2026</a></li>''',
'''<li><a href="https://www.together.ai/blog/security-event-prompt-leakage-for-requests-in-june-and-july-of-2026">Together AI: Security event — prompt leakage for requests in June and July of 2026</a></li>'''))

# FAQ body: two more compressions
EDITS.append((
'''<p>The disclosure says the issue <strong>sits with MiniMax and the providers that forwarded to it</strong> — MiniMax, Novita, AtlasCloud and StreamLake — not with OpenRouter. It cannot tell you whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read.</p>''',
'''<p>The disclosure says the issue <strong>sits with MiniMax and the providers that forwarded to it</strong> — MiniMax, Novita, AtlasCloud and StreamLake — not with OpenRouter. It cannot tell you whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read.</p>'''))

EDITS.append((
'''<p>Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services.</p>''',
'''<p>Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services.</p>'''))

# "what actually leaked" list: shorten a bullet
EDITS.append((
'''<li>MiniMax told StreamLake that <strong>content moderation was enabled</strong> on its endpoints <strong>before October 22</strong>, and that it has since enabled Zero Data Retention. OpenRouter asked MiniMax for its own account and <strong>did not receive one</strong>.</li>''',
'''<li>MiniMax told StreamLake that <strong>content moderation was enabled</strong> on its endpoints <strong>before October 22</strong>, and that it has since enabled Zero Data Retention. OpenRouter asked MiniMax for its own account and <strong>never received one</strong>.</li>'''))

# dragos finding 1: trim
EDITS.append((
'''<li><strong>Data from at least three AI providers was exposed.</strong> The seeded prompts were used in attempts to access the researcher's test systems and canary AWS accounts. The earliest incident dates to <strong>mid-July 2026</strong>, and <strong>none of the three providers knew about their breach until the researcher notified them</strong>.</li>''',
'''<li><strong>Data from at least three AI providers was exposed.</strong> The seeded prompts were used in attempts to access the researcher's test systems and canary AWS accounts. The earliest incident dates to <strong>mid-July 2026</strong>, and <strong>none of the three providers knew about their breach until notified</strong>.</li>'''))

# dragos finding 2: trim
EDITS.append((
'''<li><strong>Inference marketplace providers accessed customer prompts without exploiting any vulnerability.</strong> Several resellers were able to view and retain customer prompts <strong>using standard logging capabilities</strong> — no exploit, no bypass of platform controls.</li>''',
'''<li><strong>Inference marketplace providers accessed customer prompts without exploiting any vulnerability.</strong> Several resellers were able to view and retain customer prompts <strong>using standard logging capabilities</strong> — no exploit, no bypass of platform controls.</li>'''))

# zdr boundary intro: trim
EDITS.append((
'''<p>OpenRouter published a detailed ZDR explainer on <strong>September 11, 2026</strong>, last modified <strong>October 27, 2026</strong> — nine days before the MiniMax email. The failure mode that document warns about is precisely what happened.</p>''',
'''<p>OpenRouter published a detailed ZDR explainer on <strong>September 11, 2026</strong>, last modified <strong>October 27, 2026</strong> — nine days before the MiniMax email. The failure mode that document warns about is exactly what happened.</p>'''))

# checklist item 3: trim
EDITS.append((
'''<li><strong>Treat every prompt as a potential secret carrier.</strong> The Dragos research proves credentials pasted into prompts get tested. If a secret must cross a model boundary, use a scoped, short-lived, single-use credential that is worthless if read.</li>''',
'''<li><strong>Treat every prompt as a potential secret carrier.</strong> The Dragos research proves credentials pasted into prompts get tested. If a secret must cross a model boundary, use a scoped, short-lived, single-use credential.</li>'''))

# checklist item 5: trim
EDITS.append((
'''<li><strong>Audit your own logs.</strong> Provider-side ZDR does nothing about your error tracker, analytics events, database rows or application logs. If you have never checked whether prompts land there, that is your largest single exposure — and it is entirely in your control.</li>''',
'''<li><strong>Audit your own logs.</strong> Provider-side ZDR does nothing about your error tracker, analytics events or application logs. If you have never checked whether prompts land there, that is your largest single exposure — and it is entirely in your control.</li>'''))

# faq-3 body: trim
EDITS.append((
'''<p>No. ZDR governs whether the prompt is <em>stored</em> after the response returns. Your request still travels to the provider and the model still processes it. It is a retention guarantee, not an anonymity guarantee, and it does not control your own logs.</p>''',
'''<p>No. ZDR governs whether the prompt is <em>stored</em> after the response returns. Your request still travels to the provider and the model still processes it. It is a retention guarantee, not an anonymity guarantee, and it does not control your own logs.</p>'''))

# faq-2 body: trim
EDITS.append((
'''<p>There is no evidence of that, and OpenRouter states the issue does not sit with it. It also states that it does not store prompt or response content unless you opt in, while still retaining metadata such as token counts, latency, model and cost.</p>''',
'''<p>There is no evidence of that, and OpenRouter states the issue does not sit with it. It also states that it does not store prompt or response content unless you opt in, while retaining metadata such as token counts, latency, model and cost.</p>'''))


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
