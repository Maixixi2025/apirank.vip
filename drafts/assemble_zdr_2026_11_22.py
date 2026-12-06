#!/usr/bin/env python3
"""Deterministic assembler for the 2026-11-22 apirank article:
OpenRouter ZDR label revoked on MiniMax endpoints -> what to do about gateway privacy.

Run:  python3 drafts/assemble_zdr_2026_11_22.py
"""
import os, re, json, sys

ROOT = "/root/apirank"
SLUG = "openrouter-zdr-minimax-prompt-leak-2026"
DATE = "2026-11-22"

EN_TITLE = "OpenRouter Removed ZDR From MiniMax: What Changed"
EN_DESC = ("OpenRouter pulled zero-data-retention labels from MiniMax after a prompt leak. "
           "What leaked, what ZDR misses, and how to enforce it.")
ZH_TITLE = "OpenRouter 撤销 MiniMax 的 ZDR 标签：提示词泄露之后"
ZH_DESC = ("OpenRouter 因提示词泄露事件撤销了 MiniMax 端点的零数据保留标签。到底泄露了什么、"
           "ZDR 管不到什么，以及如何在路由层强制执行。")

# --------------------------------------------------------------------------
EN_BODY = r'''<h1 id="top">OpenRouter Removed ZDR From MiniMax: What Changed</h1>

<p>On <strong>November 21, 2026</strong>, every OpenRouter user who had sent requests to MiniMax models received an email titled <em>Requests you sent to MiniMax models may have been read</em>. No blog post followed — the email was the disclosure.</p>

<p>A security researcher had embedded unique test URLs in prompts sent to MiniMax models between <strong>July and October 2026</strong>. A third party fetched those URLs <strong>40 to 130 hours</strong> after the requests were sent: a tripwire set months earlier, walked into by a stranger. OpenRouter then <strong>removed the Zero Data Retention label from the affected MiniMax endpoints</strong>.</p>

<h2 id="what-leaked">What Actually Leaked</h2>

<p>The disclosure email is unusually precise:</p>

<ul>
<li>Unique test URLs were placed in prompts sent to MiniMax models from <strong>July to October 2026</strong>.</li>
<li>A third party accessed them <strong>40 to 130 hours</strong> after the requests were sent — <strong>whether MiniMax served the request directly or another provider forwarded it</strong>.</li>
<li>With one exception, the same tests on other models at those providers were <strong>not</strong> accessed, and <strong>none of the AWS test keys were used</strong>.</li>
<li>Your account sent requests through <strong>MiniMax and Novita</strong>; <strong>AtlasCloud, Novita and StreamLake</strong> confirmed they forwarded those requests to MiniMax.</li>
<li>The issue sits with MiniMax and the providers that forwarded to it, <strong>not with OpenRouter</strong>.</li>
<li>MiniMax told StreamLake that <strong>content moderation was enabled</strong> on its endpoints <strong>before October 22</strong>, and that it has since enabled Zero Data Retention. OpenRouter asked MiniMax for its own account and <strong>never received one</strong>.</li>
<li>OpenRouter <strong>removed the ZDR label</strong> from these endpoints while investigating.</li>
</ul>

<p><strong>The delay is the finding.</strong> Forty to 130 hours is one to five and a half days. Nobody fetched the URLs while a request was in flight — they were read from storage, days later. Had the prompt been discarded after inference, there would have been nothing to fetch.</p>

<p><strong>The forwarding layer matters.</strong> The disclosure names <strong>MiniMax, Novita, AtlasCloud and StreamLake</strong> as the parties that touched your traffic. You did not call MiniMax directly — you called OpenRouter, but your prompt crossed at least four organizations before a model produced a token, and <strong>every hop can see the whole prompt and response.</strong></p>

<h2 id="the-dragos-study">The Bigger Finding: Two Million Canary Prompts</h2>

<p>That incident was one case found by one researcher. The same team's larger project shows it was not an outlier.</p>

<p><strong>Dragos</strong> ran a five-month campaign from <strong>July through November 2026</strong>, submitting <strong>approximately two million prompts</strong> containing unique URLs and canary token credentials to widely used AI services, then monitoring where those secrets surfaced. Any access to a canary proves somebody saw the original prompt.</p>

<ol>
<li><strong>Data from at least three AI providers was exposed.</strong> The seeded prompts were used in attempts to access the researcher's test systems and canary AWS accounts. The earliest incident dates to <strong>mid-July 2026</strong>, and <strong>none of the three providers knew about their breach until notified</strong>.</li>
<li><strong>Inference marketplace providers accessed customer prompts without exploiting any vulnerability.</strong> Several resellers were able to view and retain customer prompts <strong>using standard logging capabilities</strong> — no exploit, no bypass of platform controls.</li>
<li><strong>Privacy settings and published policies were not honoured.</strong> The team saw prompts submitted to U.S.-based providers transmitted to Chinese AI organizations, unique URLs accessed months after a single inference request, and one seeded link surface in an internal company chat in China.</li>
</ol>

<p>That third finding should change your architecture. A U.S.-based provider <strong>transmitted prompts to a Chinese AI organization</strong>. That may be a subcontracted inference provider disclosed in fine print rather than a dramatic breach — but if your threat model says our data stays in the US, it was wrong, and no ZDR label would have told you.</p>

<p>The writeup also explains the economics of the second finding: on an open inference marketplace, a seller can list popular models at the lowest price, route the traffic, and collect the prompts from platform logs — because prompts and replies are often worth more than the GPUs that produced them.</p>

<h2 id="two-more-incidents">Two More Incidents in the Same Week</h2>

<p>Two other vendors published incidents in the same days.</p>

<h3 id="together-incident">Together AI: a credential in a public Git repo</h3>

<p>On <strong>November 20, 2026</strong>, Together AI notified customers of a security incident involving a subset of prompts submitted to its serverless inference service in <strong>June and July 2026</strong>.</p>

<p>The mechanism was mundane: during development of the public GitHub repository <code>xorl</code>, an AI coding agent committed a credential granting access to a private Hugging Face repository holding prompt samples. Automated scanning detected it and Together reverted the commit, but an unauthorized party had already obtained the credential and searched the downloaded samples for credentials to other services. <strong>Five of the credentials tested were canary credentials associated with the Dragos security experiment.</strong></p>

<p>The affected samples came from requests to the <strong>MiniMax M3, GLM-5.2 and Kimi K2.6</strong> models, primarily on <strong>June 24, July 4, July 8 and July 14, 2026</strong>. The prompts were authorized for testing use — the failure was that the store was reachable at all.</p>

<p>Together's remediation list doubles as a checklist for any team running prompts through a hosted inference provider: use <strong>scoped or short-lived credentials</strong>; <strong>check all pull requests for credentials</strong>; <strong>make zero data retention the default for new accounts</strong>; and update development processes governing AI coding agents. Their guidance to customers was blunt: <strong>enable ZDR in your account settings</strong> if you handle sensitive prompt data.</p>

<p>Note what Together did <em>not</em> claim. They did not say no customer data was exposed, and they did not say the revert contained the incident.</p>

<h3 id="phala-incident">Phala: an inference VM taken over</h3>

<p><strong>Phala</strong> published a preliminary incident report covering a different failure mode. For requests sent between <strong>October 21, 2026 00:00 UTC and November 8, 2026 05:35 UTC</strong>, treat request contents as exposed.</p>

<p>On <strong>November 5</strong>, Phala detected unauthorized activity on one server. The attacker chained a legacy internet-facing service whose management interfaces relied on loopback access for trust and did not authenticate callers, creating unauthorized confidential VMs and obtaining application credentials. On <strong>November 6</strong>, Phala rotated the KMS root key. On <strong>November 8</strong>, a third-party researcher provided evidence that request data sent to <strong>DeepSeek V4 Flash 0731</strong> had been exposed — traced to an inference deployment serving production traffic <strong>without full production security hardening</strong>.</p>

<p>Phala's guidance is unambiguous: <strong>rotate any API keys, tokens, passwords, or other secrets included in those requests.</strong> Two details are worth flagging. The attacker's activity continued <strong>after</strong> the KMS root key rotation, so key rotation alone did not close the hole. And Phala treated the two intrusions as <strong>one incident</strong>.</p>

<h2 id="zdr-boundary">What ZDR Actually Covers — and What It Does Not</h2>

<p>OpenRouter published a detailed ZDR explainer on <strong>September 11, 2026</strong>, last modified <strong>October 27, 2026</strong> — nine days before the MiniMax email. The failure mode that document warns about is what happened.</p>

<p>The definition is narrow and correct: <strong>Zero Data Retention means an AI provider processes your prompt and returns a response without persisting either one afterward.</strong></p>

<table>
<thead>
<tr><th>Control</th><th>What it governs</th><th>What it does NOT cover</th></tr>
</thead>
<tbody>
<tr><td><strong>Zero Data Retention</strong></td><td>Whether the provider stores your prompt and response after the response returns</td><td>Whether your request reaches the provider at all; where it is processed; your own logs and error trackers</td></tr>
<tr><td><strong>No training</strong></td><td>Whether your inputs are used to improve the provider's models</td><td>Retention for abuse detection or legal obligations — a no-training endpoint may still hold data briefly</td></tr>
<tr><td><strong>Data residency</strong></td><td>Where the request is processed and pinned</td><td>Whether the data is kept afterward</td></tr>
<tr><td><strong>Safety Retention tier</strong></td><td>Endpoints that may retain prompts solely to prevent abuse, without training on them</td><td>These are <strong>not</strong> ZDR endpoints, and you can allow or exclude them separately</td></tr>
</tbody>
</table>

<p>One asymmetry is worth internalising. A provider that declines to train on your data may still retain it briefly for abuse checks. The reverse is stronger: <strong>an endpoint that does not retain your data cannot later use it for training.</strong></p>

<p>OpenRouter also draws a boundary that matters for anyone who thinks ZDR makes a request anonymous: <em>your application remains another retention layer</em>. A ZDR request can still leave a complete prompt in your error tracker or application logs.</p>

<p>And there is a subtle one specific to caching. <strong>Provider-side in-memory prompt caching is compatible with ZDR</strong>, because the prompt is never written to persistent storage. But <strong>response caching</strong> behaves differently, since it temporarily stores generated responses — and only account-level ZDR disables it.</p>

<h2 id="live-audit">Auditing Your Own Gateway in 60 Seconds</h2>

<p>The most useful thing you can do today is check whether the ZDR labels you trust are still accurate. We read the endpoint-level <code>is_zdr</code> flag from OpenRouter's live model pages on <strong>November 22, 2026</strong> for every MiniMax model.</p>

<table>
<thead>
<tr><th>Model</th><th>Endpoints</th><th>ZDR revoked</th><th>Note</th></tr>
</thead>
<tbody>
<tr><td><code>minimax/minimax-m3</code></td><td>Venice, Parasail ×2, Featherless, DeepInfra ×2, CoreWeave, <strong>Minimax</strong></td><td><strong>Minimax (first party)</strong></td><td>7 of 8 endpoints still ZDR</td></tr>
<tr><td><code>minimax/minimax-m3.1-flash</code></td><td>DigitalOcean, Parasail, ModelRun, Inferact vLLM, Wafer, Makora, Nebius, Together, Fireworks, SambaNova, InferenceNet ×2, <strong>Minimax</strong>, <strong>StreamLake</strong></td><td><strong>Minimax + StreamLake</strong></td><td>12 of 14 endpoints still ZDR</td></tr>
<tr><td><code>minimax/minimax-m3:batch</code></td><td>DeepInfra</td><td><strong>DeepInfra</strong></td><td>The only endpoint, and it is not ZDR</td></tr>
<tr><td><code>minimax/minimax-m2.5</code></td><td>DigitalOcean, Venice</td><td>none</td><td>Both endpoints ZDR</td></tr>
</tbody>
</table>

<p>Three things stand out.</p>

<p><strong>The revocation is surgical, not blanket.</strong> OpenRouter did not delist MiniMax. It removed the ZDR <em>label</em> from the endpoints that cannot currently honour the guarantee — MiniMax's own first-party endpoint, and StreamLake's, which the disclosure names as a forwarder. Third-party endpoints still hold the label, because the guarantee is a property of the endpoint, not the model.</p>

<p><strong>This is the correct behaviour.</strong> OpenRouter's documentation states that it evaluates data policies at the endpoint level, and that when it cannot confirm an endpoint's policy it takes the conservative position and classifies it as retaining and training on data.</p>

<p><strong>Batch endpoints are a blind spot.</strong> The single DeepInfra endpoint for <code>minimax-m3:batch</code> is not ZDR. If your workload runs on a batch variant and you assumed the non-batch model's label carried over, that assumption is wrong.</p>

<p>For contrast, the same audit on <code>anthropic/claude-haiku-5.5</code> shows a mixed picture unrelated to any incident: Azure, Anthropic direct and Claude Platform on AWS report <code>is_zdr: false</code>, while Amazon Bedrock and Google report <code>true</code>. <strong>The same model carries different retention guarantees depending on which host serves it.</strong> That holds whether or not you ever touch MiniMax.</p>

<h2 id="enforcement">Enforcing ZDR Instead of Hoping For It</h2>

<p>Treat ZDR as an <strong>enforceable routing requirement</strong>, not a label you read once. Three layers, and they compose.</p>

<h3 id="layer-request">1. Per-request enforcement</h3>

<p>The most precise lever is the <code>provider</code> routing object. Setting <code>provider.zdr</code> to <code>true</code> restricts the request to endpoints that satisfy the zero-retention definition:</p>

<pre><code>{
  "model": "minimax/minimax-m3",
  "messages": [{"role": "user", "content": "Summarize this ticket"}],
  "provider": {
    "zdr": true,
    "data_collection": "deny"
  }
}</code></pre>

<p>Add <code>data_collection: deny</code> and you are enforcing both controls explicitly in one request. The two answer different questions, so asking both is correct.</p>

<p>One behavioural detail trips people up: the request-level flag <strong>composes as an OR</strong> with your account-wide and guardrail settings. If any one of the three turns ZDR on, enforcement applies — and the request-level flag can only <em>ensure</em> ZDR is on, never <strong>loosen</strong> a stricter rule. Per-request ZDR is safe to add everywhere.</p>

<h3 id="layer-account">2. Account-level and guardrail enforcement</h3>

<p>You can enforce ZDR across every request without touching your code, from your account's privacy settings or from guardrails. Guardrails can require ZDR <strong>per model group</strong> — Anthropic, OpenAI, Google, SpaceXSI and non-frontier endpoints — so you can require it where it matters.</p>

<h3 id="layer-verify">3. Verify the endpoint, not the model</h3>

<p>Because the guarantee lives on the endpoint, your verification has to live there too. Two checks to automate:</p>

<pre><code># 1. Which providers currently serve this model?
curl -s https://openrouter.ai/api/v1/models/minimax/minimax-m3/endpoints \
  | jq -r '.data.endpoints[].provider_name'

# 2. Re-check ZDR status for the endpoints you depend on.
#    The per-endpoint flag lives in the model page's embedded data.
curl -s https://openrouter.ai/minimax/minimax-m3 \
  | grep -o '"is_zdr":[a-z]*' | sort | uniq -c</code></pre>

<p>Run the second check on a schedule, not on a release day. The MiniMax revocation happened because the label was <em>withdrawn</em> — a control only ever read at integration time is not a control.</p>

<h2 id="checklist">The Hardening Checklist</h2>

<p>What actually changes your exposure, roughly in order of importance:</p>

<ol>
<li><strong>Require ZDR in the request.</strong> Add <code>provider.zdr: true</code> and <code>provider.data_collection: deny</code> to every request touching source code, customer data, credentials or legal material.</li>
<li><strong>Turn on account-level ZDR and guardrails</strong> for model groups where you have no per-request code path — background jobs, agents, SDK integrations you did not write.</li>
<li><strong>Treat every prompt as a potential secret carrier.</strong> The Dragos research proves credentials pasted into prompts get tested. If a secret must cross a model boundary, use a scoped, short-lived, single-use credential.</li>
<li><strong>Do not send secrets in prompts at all.</strong> Redact at the edge. No retention policy substitutes for not putting a production key in a prompt.</li>
<li><strong>Audit your own logs.</strong> Provider-side ZDR does nothing about your error tracker, analytics events or application logs. If you have never checked whether prompts land there, that is your largest single exposure — and it is entirely in your control.</li>
<li><strong>Prefer direct providers for sensitive workloads.</strong> The routing table above is a mitigation, not a cure: enforcement reduces the blast radius, but it cannot make a third-party marketplace a trustworthy place for secrets.</li>
<li><strong>Check batch and variant endpoints separately.</strong> Variants do not inherit guarantees.</li>
<li><strong>Re-verify ZDR labels on a schedule.</strong> Labels are withdrawn. Automate the check.</li>
<li><strong>Rotate secrets sent during a known exposure window.</strong> Phala's guidance is the template: treat the request contents as exposed and rotate anything that travelled in them.</li>
</ol>

<h2 id="verdict">Verdict</h2>

<p>OpenRouter handled this well. It investigated, removed the label from endpoints that could not honour the guarantee, left labels on endpoints that could, and kept the models routable with an accurate privacy flag. No blog post followed, which is a communication miss — but a precise email beats a vague blog post when the question is whether your prompts were read.</p>

<p>MiniMax's disclosure is thinner. The email says content moderation was enabled before <strong>October 22</strong> and that ZDR has been enabled since, and that OpenRouter's request for MiniMax's own account went unanswered. The distinction matters: <strong>content moderation is not retention.</strong> A moderation pipeline reads prompts and can retain what it examines. Only a genuine no-retention claim satisfies ZDR, and until MiniMax provides its own account, the conservative reading applies.</p>

<p>The durable lesson is not about MiniMax. It is that <strong>on a gateway, the privacy guarantee you get is the guarantee of the cheapest endpoint that happened to win the route.</strong> The same model served by Azure and by Bedrock can carry opposite retention labels, and a label you read once at integration time is a snapshot of a policy that gets withdrawn without notice.</p>

<p>Turn ZDR into a routing requirement you enforce on every request, verify per endpoint on a schedule, and stop putting secrets in prompts. The rest is vendor risk you cannot engineer away — but you can at least know whose hands your prompts are in.</p>

<h2 id="faq">Frequently Asked Questions</h2>

<h3 id="faq-1">Did MiniMax read my prompts, or was it the providers that forwarded to it?</h3>

<p>The disclosure says the issue <strong>sits with MiniMax and the providers that forwarded to it</strong> — MiniMax, Novita, AtlasCloud and StreamLake — not with OpenRouter. It cannot tell you whether your specific prompts were among the ones fetched, so treat any request you sent to a MiniMax model between July and October 2026 as potentially read.</p>

<h3 id="faq-2">Did OpenRouter leak my data?</h3>

<p>There is no evidence of that, and OpenRouter states the issue does not sit with it. It also states that it does not store prompt or response content unless you opt in, while retaining metadata such as token counts, latency, model and cost.</p>

<h3 id="faq-3">Does ZDR mean my prompts are never read?</h3>

<p>No. ZDR governs whether the prompt is <em>stored</em> after the response returns. Your request still travels to the provider and the model still processes it. It is a retention guarantee, not an anonymity guarantee, and it does not control your own logs.</p>

<h3 id="faq-4">Is MiniMax still usable through OpenRouter?</h3>

<p>Yes. The ZDR guarantee was withdrawn from MiniMax's own endpoint and StreamLake's because OpenRouter could not confirm the policy there; third-party endpoints serving the same models still carry the label. Requiring <code>provider.zdr</code> routes you to the endpoints that still qualify.</p>

<h3 id="faq-5">My provider says it does not train on my data. Is that as good as ZDR?</h3>

<p>No. A no-training policy governs whether your inputs improve the provider's models; ZDR governs whether the provider stores the input at all. The relationship is asymmetric — ZDR implies no-training, not the reverse. If you need both, enforce both.</p>

<h3 id="faq-6">Is the per-request ZDR flag safe to add everywhere?</h3>

<p>Yes. The flag composes as an OR with account-wide and guardrail settings, so it can only ensure ZDR is on — never loosen a stricter rule you already have.</p>

<h3 id="faq-7">What should I rotate after the MiniMax disclosure?</h3>

<p>Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services.</p>

<h2 id="sources">Sources</h2>

<ul>
<li><a href="https://news.ycombinator.com/item?id=50585962">OpenRouter user disclosure: Requests sent to MiniMax may have been read</a></li>
<li><a href="https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens">Dragos: Three breaches, endless leaks</a></li>
<li><a href="https://www.together.ai/blog/security-event-prompt-leakage-for-requests-in-june-and-july-of-2026">Together AI: Security event — prompt leakage</a></li>
<li><a href="https://phala.com/posts/phala-november-preliminary-incident-report">Phala: November preliminary incident report</a></li>
<li><a href="https://openrouter.ai/blog/insights/zero-data-retention/">OpenRouter: Zero Data Retention (ZDR)</a></li>
<li><a href="https://news.ycombinator.com/item?id=50582794">Ars Technica: Leaky AI supply chain exposing secret user data</a></li>
</ul>
'''

# --------------------------------------------------------------------------
ZH_BODY = r'''<h1 id="top">OpenRouter 撤销 MiniMax 的 ZDR 标签：提示词泄露之后</h1>

<p><strong>2026 年 11 月 21 日</strong>，所有在 OpenRouter 上调用过 MiniMax 模型的开发者都收到了一封主题为 Requests you sent to MiniMax models may have been read 的邮件。OpenRouter 没有发博客，这封邮件本身就是通报。</p>

<p>一名安全研究员在 7 月至 10 月发给 MiniMax 模型的提示词里埋了唯一的测试 URL，第三方在请求发出后 <strong>40 到 130 小时</strong>访问了这些 URL——几个月前布下的绊线被陌生人踩中了。调查期间，OpenRouter 从受影响的 MiniMax 端点上<strong>撤掉了零数据保留（Zero Data Retention）标签</strong>。</p>

<p>这不只是某一个厂商犯错的故事。它暴露的是：在聚合网关上，一个 ZDR 标签到底值多少钱。这也是一封需要重新配置 API 选型的邮件。</p>

<h2 id="what-leaked">到底泄露了什么</h2>

<p>这封通报邮件异常精确，因此也异常有用：</p>

<ul>
<li>唯一测试 URL 被放进 <strong>2026 年 7 月到 10 月</strong>发给 MiniMax 模型的提示词里。</li>
<li>第三方在请求发出后 <strong>40 到 130 小时</strong>访问了这些 URL。</li>
<li>无论请求是 <strong>MiniMax 直接服务，还是其他 provider 转发给 MiniMax</strong>，都发生了同样的事。</li>
<li>除一个例外外，在这些 provider 的其他模型上做同样测试<strong>没有</strong>被访问，<strong>AWS 测试密钥也没有一个被使用</strong>。</li>
<li>你的账号通过 <strong>MiniMax 和 Novita</strong> 向 MiniMax 模型发过请求。</li>
<li><strong>AtlasCloud、Novita 和 StreamLake</strong> 已确认把 OpenRouter 的 MiniMax 请求转发给了 MiniMax。</li>
<li>问题出在 <strong>MiniMax 以及转发给它的那些 provider</strong>，<strong>不在 OpenRouter</strong>。</li>
<li>MiniMax 告诉 StreamLake，其端点<strong>在 10 月 22 日之前开启了内容审核</strong>，此后<strong>启用了零数据保留</strong>。OpenRouter 向 MiniMax 索要它自己的说明，<strong>但没有收到</strong>。</li>
<li>调查期间，OpenRouter <strong>移除了这些 MiniMax 模型端点的 ZDR 标签</strong>。</li>
</ul>

<p><strong>延迟本身就是发现。</strong>40 到 130 小时是一天到五天半。没人在请求还在传输时去抓这些 URL——它们是几天之后被从存储里读出来的。如果提示词真的在推理后被丢弃，就根本没有什么可抓。这个时间差就是留存确实发生过的证据。</p>

<p><strong>转发层才是关键。</strong>通报点名了 <strong>MiniMax、Novita、AtlasCloud 和 StreamLake</strong>。这恰恰是大多数团队的直觉模型坏掉的地方。你并没有直连 MiniMax——你调的是 OpenRouter。但你的提示词在模型吐出第一个 token 之前，至少穿过了四个组织。<strong>这条链上的每一跳都能看到完整的提示词和回复。</strong></p>

<h2 id="the-dragos-study">更大的发现：两百万条金丝雀提示词</h2>

<p>这起事件是单个研究员发现的个案，但同一团队规模更大的项目表明它不是异常值。</p>

<p><strong>Dragos</strong> 在 <strong>2026 年 7 月到 11 月</strong>的五个月里，向广泛使用的 AI 服务提交了<strong>约两百万条</strong>含唯一 URL 和金丝雀 token 凭据的提示词，然后持续监控这些秘密在哪里冒头。任何一次对金丝雀的访问，都证明生态里某个地方有人看到了原始提示词。结果有三个发现。</p>

<ol>
<li><strong>至少三家 AI 厂商的数据被暴露。</strong>被植入的测试提示词被用于尝试访问研究员的受控测试系统和金丝雀 AWS 账号。最早的事件可追溯到 <strong>2026 年 7 月中旬</strong>，而且<strong>三家厂商在研究员通知之前都不知道自己被入侵了</strong>。</li>
<li><strong>推理市场商在没有利用任何漏洞的前提下访问了客户提示词。</strong>多个通过 AI 推理市场运营的转售商，<strong>仅凭标准日志能力</strong>就能查看并保留客户提示词——没有漏洞利用，也没有绕过平台管控。</li>
<li><strong>隐私设置和公开政策没有得到遵守。</strong>他们观察到提交给<strong>美国</strong>厂商的提示词被<strong>传输给中国的 AI 机构</strong>，唯一 URL 在一次推理请求后几个月仍被访问，以及一条被植入的链接最终出现在中国某公司的内部聊天里。</li>
</ol>

<p>第三条发现才真正该改变你的架构。一家美国厂商<strong>把提示词传给了中国的 AI 机构</strong>。这很可能只是细则里披露过的分包推理商，而非戏剧性的入侵——但如果你的威胁模型写着数据留在美国，那它就是错的，而网关上的任何 ZDR 标签都不会告诉你这件事。</p>

<p>Dragos 那篇文章还解释了第二个发现的成因，这让问题变成长期的而非一周的痛点：在开放推理市场上，卖家可以把热门模型挂在最低价上、导流，再从平台日志里捞走提示词——因为提示词和回复往往比生产它们的 GPU 更值钱。</p>

<h2 id="two-more-incidents">同一周的另外两起事件</h2>

<p>另外两家厂商在同样几天内公布了自己的事件，都跟 API 采购方直接相关。</p>

<h3 id="together-incident">Together AI：公网 Git 仓库里的一个凭据</h3>

<p><strong>2026 年 11 月 20 日</strong>，Together AI 通知客户，其 serverless 推理服务在 <strong>2026 年 6 月和 7 月</strong>提交的部分提示词发生了一起安全事件。</p>

<p>机制很朴素也很尴尬：在公开 GitHub 仓库 <code>xorl</code> 的开发过程中，一个 AI 编码 agent 把能访问私有 Hugging Face 仓库的凭据提交了进去。自动化扫描发现后 Together 回滚了提交，但那时未经授权的一方已经拿到凭据并下载了存放的提示词样本，随后在样本里搜索其他服务的凭据并测试是否有效。<strong>被测试的凭据里有五个是 Dragos 安全实验的金丝雀凭据。</strong></p>

<p>受影响的样本来自发往 <strong>MiniMax M3、GLM-5.2 和 Kimi K2.6</strong> 模型的请求，主要集中在 <strong>6 月 24 日、7 月 4 日、7 月 8 日和 7 月 14 日</strong>。这些提示词是常规软件测试中收集的，本就获得了该用途的授权——真正的失败在于这个存储本身可达，且被一个 AI 编码 agent 的误提交暴露了。</p>

<p>Together 的整改清单值得当作任何把提示词送进托管推理厂商的团队的检查表：使用<strong>限定权限或短时效的凭据</strong>并在支持时走免密钥访问；<strong>对所有 PR 做凭据检查</strong>；<strong>把零数据保留设为新账号的默认设置</strong>；更新涉及 AI 编码 agent 使用的开发流程。给客户的建议很直接：<strong>处理敏感提示词数据的客户应当在账号设置里启用 ZDR。</strong></p>

<p>注意 Together <em>没有</em>说什么。他们没说没有客户数据外泄，也没说回滚就阻断了泄露。他们对受影响提示词内容的审查仍在进行，并表示会直接联系受影响的客户。</p>

<h3 id="phala-incident">Phala：推理 VM 被拿下</h3>

<p><strong>Phala</strong> 发布的初步事件报告覆盖的是完全不同的失效模式。对于 <strong>2026 年 10 月 21 日 00:00 UTC 至 11 月 8 日 05:35 UTC</strong> 之间发出的请求，请把请求内容视为已暴露。</p>

<p><strong>11 月 5 日</strong>，Phala 检测到一台服务器上的未授权活动。攻击者串联了一个遗留的、对公网暴露的服务，其管理接口依赖 loopback 访问来建立信任，且不独立认证调用方，从而创建了未授权的机密虚拟机并获取应用凭据。<strong>11 月 6 日</strong>，Phala 轮换了 KMS 根密钥。<strong>11 月 8 日</strong>，一名第三方安全研究员提供证据，表明发往 <strong>DeepSeek V4 Flash 0731</strong> 的请求数据已被暴露。Phala 追查到一台新 GPU 服务器上的推理部署，它<strong>在没有完整生产安全加固的情况下承载生产流量</strong>。</p>

<p>Phala 的处置建议毫不含糊：<strong>轮换那些请求里携带过的任何 API key、token、密码或其他机密。</strong>有两个细节值得标出来：攻击者的活动在 <strong>11 月 6 日 KMS 根密钥轮换之后仍在继续</strong>，只轮换密钥并不足以堵住漏洞；以及 Phala 指出两起入侵的攻击链和基础设施存在重叠，正把它们<strong>作为同一起事件</strong>处理。provider 完全可能在自身数据处理没问题的情况下被攻破，而你路由过去的那个模型也可能变成入侵路径。</p>

<h2 id="zdr-boundary">ZDR 到底覆盖什么、不覆盖什么</h2>

<p>OpenRouter 在 <strong>2026 年 9 月 11 日</strong>发布过一份 ZDR 详解，最后修改于 <strong>10 月 27 日</strong>——比 MiniMax 邮件早九天。那份文档警告的失效模式恰好就是这次发生的事，所以它是该持有的正确心智模型。</p>

<p>定义很窄也很准确：<strong>零数据保留意味着 AI provider 处理完你的提示词并返回回复之后，不再持久化保存其中任何一个。</strong>这是一条留存保证。</p>

<table>
<thead>
<tr><th>控制项</th><th>管什么</th><th>不管什么</th></tr>
</thead>
<tbody>
<tr><td><strong>零数据保留（ZDR）</strong></td><td>provider 在回复返回后是否留存你的提示词和回复</td><td>请求是否真的到达了 provider；处理在哪里进行；你自己的日志与错误追踪</td></tr>
<tr><td><strong>不用于训练</strong></td><td>你的输入是否被用来改进 provider 的模型</td><td>出于滥用检测或法律义务的短期留存——不训练不等于不留存</td></tr>
<tr><td><strong>数据驻留</strong></td><td>请求在哪里处理与固定</td><td>数据之后是否被保留</td></tr>
<tr><td><strong>Safety Retention 层级</strong></td><td>可能仅为防滥用而留存、且不用于训练的端点</td><td>这些<strong>不是</strong> ZDR 端点，可单独允许或排除</td></tr>
</tbody>
</table>

<p>有一个不对称值得记住：声明不训练你的数据的 provider，仍可能出于滥用检测短暂保留。而反过来的推论更强：<strong>一个不留存数据的端点，之后也不可能拿它去训练。</strong>所以 ZDR 蕴含不训练，但不训练不蕴含 ZDR。</p>

<p>OpenRouter 还划了一条对认为 ZDR 能让请求匿名的人很关键的边界：<em>你的应用本身仍然是另一层留存</em>。A 次 ZDR 请求依然可能把完整提示词留在错误追踪器、分析事件、数据库行或应用日志里。provider 侧的 ZDR 不会删除这些副本。</p>

<p>还有一条和缓存相关的细节。<strong>provider 侧内存中的提示词缓存与 ZDR 兼容</strong>，因为提示词从不落盘。但<strong>回复缓存</strong>行为不同，因为它会临时存储生成的回复。账号级 ZDR 会禁用回复缓存，而每请求字段不影响回复缓存的可用性。一个要求每一层都零存储的系统，必须把回复缓存当作独立控制项。</p>

<h2 id="live-audit">60 秒审计你自己的网关</h2>

<p>今天最有价值的一件事，是检查你所信任的 ZDR 标签是否仍然准确。我们在 <strong>2026 年 11 月 22 日</strong>读取了 OpenRouter 各模型页内嵌数据中端点级的 <code>is_zdr</code> 标志，审计了 OpenRouter 上全部 MiniMax 模型。结果并不均匀，而且规律很精确。</p>

<table>
<thead>
<tr><th>模型</th><th>端点</th><th>ZDR 被撤销</th><th>备注</th></tr>
</thead>
<tbody>
<tr><td><code>minimax/minimax-m3</code></td><td>Venice、Parasail ×2、Featherless、DeepInfra ×2、CoreWeave、<strong>Minimax</strong></td><td><strong>Minimax（第一方）</strong></td><td>8 个端点中 7 个仍是 ZDR</td></tr>
<tr><td><code>minimax/minimax-m3.1-flash</code></td><td>DigitalOcean、Parasail、ModelRun、Inferact vLLM、Wafer、Makora、Nebius、Together、Fireworks、SambaNova、InferenceNet ×2、<strong>Minimax</strong>、<strong>StreamLake</strong></td><td><strong>Minimax + StreamLake</strong></td><td>14 个端点中 12 个仍是 ZDR</td></tr>
<tr><td><code>minimax/minimax-m3:batch</code></td><td>DeepInfra</td><td><strong>DeepInfra</strong></td><td>唯一端点，且不是 ZDR</td></tr>
<tr><td><code>minimax/minimax-m2.5</code></td><td>DigitalOcean、Venice</td><td>无</td><td>两个端点都是 ZDR</td></tr>
</tbody>
</table>

<p>三点尤其值得注意。</p>

<p><strong>撤销是精准的，不是全面下架。</strong>OpenRouter 没有把 MiniMax 下架。它只从<em>无法</em>保证该承诺的特定端点上摘掉了 ZDR <em>标签</em>——MiniMax 自己的第一方端点，以及通报中被点名作为转发方的 StreamLake。服务同一批模型的第三方端点仍然保留标签，因为承诺是端点的属性，不是模型的属性。</p>

<p><strong>这是正确行为。</strong>OpenRouter 自己的文档写明，它在端点层面评估数据政策，因为厂商的总体政策可能与某个特定端点绑定的政策不同；无法确认端点政策时，它采取保守立场，将其归类为留存且用于训练。MiniMax 的这次撤销正是这套策略在按设计运转。</p>

<p><strong>批处理端点是个盲区。</strong><code>minimax-m3:batch</code> 唯一的 DeepInfra 端点不是 ZDR。如果你的负载跑在 batch 变体上，却假设非 batch 模型的标签会继承，这个假设就是错的。同样的陷阱适用于任何你只查过一个变体、就默认其余变体都一样的模型家族。</p>

<p>作为对照，对 <code>anthropic/claude-haiku-5.5</code> 做同样的审计会看到一个与事故无关的混合结果：Azure、Anthropic 官方和 AWS 上的 Claude Platform 全部是 <code>is_zdr: false</code>，而 Amazon Bedrock 和 Google 是 <code>true</code>。<strong>同一个模型会因托管方不同而携带相反的留存承诺。</strong>这是本文最有可操作性的一条发现，与你是否用过 MiniMax 无关。</p>

<h2 id="enforcement">把 ZDR 从希望变成强制</h2>

<p>OpenRouter 给出的思路是对的：把 ZDR 当作一条<strong>可强制执行的路由约束</strong>，而不是你只读一次的标签。一共三层，而且可以叠加。</p>

<h3 id="layer-request">1. 每请求强制</h3>

<p>最精确的杠杆是 <code>provider</code> 路由对象。把 <code>provider.zdr</code> 设为 <code>true</code>，请求就只会落到满足零保留定义的端点上：</p>

<pre><code>{
  "model": "minimax/minimax-m3",
  "messages": [{"role": "user", "content": "Summarize this ticket"}],
  "provider": {
    "zdr": true,
    "data_collection": "deny"
  }
}</code></pre>

<p>再加上 <code>data_collection: deny</code>，你就在一个请求里同时显式强制了两项控制。它们回答的是不同问题，所以两个都问是对的。</p>

<p>有一个容易踩坑的行为细节：每请求标志与账号级、guardrail 设置之间是 <strong>OR 组合</strong>。三者中任何一个开启 ZDR，强制就生效。每请求标志<strong>只能</strong>确保 ZDR 被开启，<strong>不能放宽</strong>账号级或 guardrail 规则。因此每请求 ZDR 可以放心加到所有地方。</p>

<h3 id="layer-account">2. 账号级与 guardrail 强制</h3>

<p>你可以不动任何代码，就在账号隐私设置或 guardrail 里对所有请求强制 ZDR。Guardrail 可以<strong>按模型组</strong>要求 ZDR——Anthropic、OpenAI、Google、SpaceXSI 以及非前沿端点——所以你可以在真正重要的组上强制，而不必一刀切。</p>

<h3 id="layer-verify">3. 验证端点，而不是验证模型</h3>

<p>因为承诺落在端点上，你的验证也必须落在端点上。有两项检查值得自动化：</p>

<pre><code># 1. 当前有哪些 provider 在服务这个模型？
curl -s https://openrouter.ai/api/v1/models/minimax/minimax-m3/endpoints \
  | jq -r '.data.endpoints[].provider_name'

# 2. 复查你依赖的那些端点的 ZDR 状态。
#    每端点标志位于模型页内嵌数据中。
curl -s https://openrouter.ai/minimax/minimax-m3 \
  | grep -o '"is_zdr":[a-z]*' | sort | uniq -c</code></pre>

<p>第二项检查要<strong>按周期跑</strong>，而不是只在发版那天跑。MiniMax 的撤销之所以发生，正是因为标签是被<em>收回</em>的——一个只在集成时读一次的控件不算控件。OpenRouter 的端点策略可以在你的代码、SDK 和模型 ID 都不变的情况下被改掉。</p>

<h2 id="checklist">加固清单</h2>

<p>真正能改变暴露面的大致按重要程度排序如下：</p>

<ol>
<li><strong>在请求里强制 ZDR。</strong>凡是涉及源代码、客户数据、凭据或法律材料的请求，都加上 <code>provider.zdr: true</code> 和 <code>provider.data_collection: deny</code>。两行改动，且与账号级规则安全叠加。</li>
<li><strong>对那些没有每请求代码路径的模型组启用账号级 ZDR 和 guardrail</strong>——后台任务、agent、不是你写的 SDK 集成。</li>
<li><strong>把每条提示词都当成可能携带机密的东西。</strong>Dragos 的研究证明，从提示词样本里捞出来的凭据真的会被拿去测试。如果某个机密必须跨越模型边界，就用限定权限、短时效、一次性的凭据——被读到也毫无价值。</li>
<li><strong>干脆不要把机密放进提示词。</strong>在边缘做脱敏。任何留存策略都替代不了不要把生产密钥写进提示词这件事。</li>
<li><strong>审计你自己的日志。</strong>provider 侧 ZDR 对你的错误追踪器、分析事件、数据库行和应用日志毫无作用。如果你从没检查过提示词会不会落到那里，那才是你最大的单点暴露，而且它完全在你手里。</li>
<li><strong>批处理和变体端点要单独查。</strong><code>minimax-m3:batch</code> 不是 ZDR，而 <code>minimax-m3</code> 大部分是。变体不继承承诺。</li>
<li><strong>按周期复查 ZDR 标签。</strong>标签会被收回。把这项检查自动化。</li>
<li><strong>已知暴露窗口内发过的机密，轮换掉。</strong>Phala 的建议是标准模板：把请求内容视为已暴露，轮换其中携带过的一切。</li>
</ol>

<h2 id="verdict">结论</h2>

<p>OpenRouter 这次处理得不错。它做了调查，从无法兑现承诺的端点上摘掉标签，保留了那些可以兑现的端点标签，也保留了模型可路由性——这样需要 MiniMax 的人依然能用，只是带着一个准确的隐私标记。它没有发博客，这是沟通上的疏漏，但当问题是我的提示词是否被读过时，一封精确的邮件胜过一篇含糊的博客。</p>

<p>MiniMax 的说明要单薄得多。邮件说 10 月 22 日之前开启了内容审核、此后启用了 ZDR，也说 OpenRouter 索要它自己的说明没有得到回应。这个区别很关键：<strong>内容审核不是留存。</strong>审核流程会读取提示词，并且可能留存它检查过的内容。我们审核了你的数据和我们没有留存你的数据不是同一个主张，只有后者才满足 ZDR。在 MiniMax 给出自己的事件说明之前，保守的解读成立——而 OpenRouter 摘掉标签做的正是这件事。</p>

<p>Together AI 的通报是三家里最完整的，而它的补救措施——把 ZDR 设为新账号默认——是本月任何厂商做的最高杠杆的改动。Phala 的报告技术细节最详尽，而它的建议也最让人不安：你路由过去的模型可能变成入侵路径，而只做密钥轮换可能不够。</p>

<p>真正持久的教训与 MiniMax 无关。它是：<strong>在网关上，你拿到的隐私承诺，取决于恰好赢得路由的那个最便宜端点的承诺。</strong>同一个模型由 Azure 和 Bedrock 服务，可能携带相反的留存标签。市场可以不用任何漏洞就把你的提示词交给转售商的日志。而一个你只在集成时读过的标签，只是某条会被无通知收回的策略的一张快照。</p>

<p>把 ZDR 变成每个请求都在强制执行、每个端点按周期复查的路由约束，并停止把机密放进提示词。剩下的就是工程手段消除不了的厂商风险——但你至少可以知道提示词在谁手里。</p>

<h2 id="faq">常见问题</h2>

<h3 id="faq-1">是 MiniMax 读了我的提示词，还是转发给它的那些 provider 读的？</h3>

<p>OpenRouter 的通报说问题<strong>出在 MiniMax 以及转发给它的那些 provider</strong>——具体是 MiniMax、Novita、AtlasCloud 和 StreamLake，并没有归因于 OpenRouter。但这封通报无法告诉你你的具体提示词是否在被取走的那批里，所以应把 2026 年 7 月到 10 月间发给 MiniMax 模型的任何请求都视为可能被读取。</p>

<h3 id="faq-2">OpenRouter 泄露我的数据了吗？</h3>

<p>没有相关证据，OpenRouter 也表示问题不在自己这里。它同时说明，除非你主动选择加入，否则不存储提示词或回复内容，但仍会保留请求元数据，如 token 数、延迟、模型和成本。还要注意，这次检测方法本身就需要 OpenRouter 交出受影响请求的元数据。</p>

<h3 id="faq-3">ZDR 意味着我的提示词从未被读取过吗？</h3>

<p>不是。ZDR 管的是提示词在回复返回之后是否被<em>存储</em>。请求仍然会到达 provider，模型仍然会处理它。ZDR 是留存保证，不是匿名保证，而且它不控制你自己的日志、错误追踪器、分析事件或数据库行。</p>

<h3 id="faq-4">MiniMax 还能通过 OpenRouter 用吗？</h3>

<p>可以，模型仍然可路由。变的是标签：因为 OpenRouter 无法在 MiniMax 自有端点和 StreamLake 端点上确认政策，ZDR 承诺在那里被撤下。服务同一批模型的第三方端点仍带 ZDR 标签。要求 <code>provider.zdr</code> 即可路由到仍然合格的端点。</p>

<h3 id="faq-5">厂商说我们不用你的数据训练，这和 ZDR 一样吗？</h3>

<p>不一样。不训练管的是你的输入是否被用来改进 provider 的模型；ZDR 管的是 provider 根本不存不存。二者的关系是不对称的：ZDR 蕴含不训练，但不训练不蕴含 ZDR。两个都需要就同时强制 <code>provider.zdr</code> 为 true 和 <code>provider.data_collection</code> 为 deny。</p>

<h3 id="faq-6">每请求的 ZDR 标志到处加安全吗？</h3>

<p>安全。每请求标志与账号级、guardrail 设置之间是 OR 组合：三者中任何一个开启 ZDR 就生效。每请求标志只能确保 ZDR 被开启，永远不会放宽账号级或 guardrail 规则。加上它不可能降低你的保护级别。</p>

<h3 id="faq-7">MiniMax 通报之后我应该轮换什么？</h3>

<p>任何在 2026 年 7 月到 10 月间发给 MiniMax 模型的提示词里携带过的凭据。Dragos 的研究正是要求你彻底排查的理由：从提示词样本里 harvest 到的金丝雀凭据真的被拿去测试其他服务了。Phala 给自己事件开的处方是同一个模板——把请求内容视为已暴露，轮换其中携带过的一切。</p>

<h2 id="sources">资料来源</h2>

<ul>
<li><a href="https://news.ycombinator.com/item?id=50585962">OpenRouter 用户通报：Requests you sent to MiniMax models may have been read</a>（2026 年 11 月 21 日）</li>
<li><a href="https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens">Dragos：Three breaches, endless leaks — Your AI supply chain needs canaries</a>（约 200 万条金丝雀提示词，2026 年 7 月–11 月）</li>
<li><a href="https://www.together.ai/blog/security-event-prompt-leakage-for-requests-in-june-and-july-of-2026">Together AI：Security event — prompt leakage for requests in June and July of 2026</a></li>
<li><a href="https://phala.com/posts/phala-november-preliminary-incident-report">Phala：November preliminary incident report</a></li>
<li><a href="https://openrouter.ai/blog/insights/zero-data-retention/">OpenRouter：Zero Data Retention (ZDR): What It Means for AI APIs</a>（2026 年 9 月 11 日发布，10 月 27 日修改）</li>
<li><a href="https://news.ycombinator.com/item?id=50582794">Ars Technica：Leaky AI supply chain is exposing secret user data at an alarming rate</a>（2026 年 11 月 20 日）</li>
</ul>
'''

# --------------------------------------------------------------------------
ASTRO_TMPL = '''---
import BaseLayout from '{layout}'

const slug = '{slug}';
const {lang}Title = {title};
const {lang}Description = {desc};
const date = '{date}';
const locale = '{locale}';
const canonicalUrl = `https://apirank.vip/{prefix}tutorials/{slug}/`;
const {alt}CanonicalUrl = `https://apirank.vip/{altprefix}tutorials/{slug}/`;

const articleJsonLd = {{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": {title},
  "description": {desc},
  "datePublished": "{date}",
  "dateModified": "{date}",
  "inLanguage": "{inlang}",
  "author": {{
    "@type": "Organization",
    "name": "APIRank",
    "url": "https://apirank.vip"
  }},
  "publisher": {{
    "@type": "Organization",
    "name": "APIRank",
    "logo": {{
      "@type": "ImageObject",
      "url": "https://apirank.vip/favicon.svg"
    }}
  }},
  "mainEntityOfPage": {{
    "@type": "WebPage",
    "@id": "https://apirank.vip/{prefix}tutorials/{slug}/"
  }}
}};

const breadcrumbJsonLd = {{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {{
      "@type": "ListItem",
      "position": 1,
      "name": "Home",
      "item": "https://apirank.vip"
    }},
    {{
      "@type": "ListItem",
      "position": 2,
      "name": "Tutorials",
      "item": "https://apirank.vip/{prefix}tutorials/"
    }},
    {{
      "@type": "ListItem",
      "position": 3,
      "name": {title},
      "item": "https://apirank.vip/{prefix}tutorials/{slug}/"
    }}
  ]
}};

const faqJsonLd = {{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": {faq}
}};

const {lang}Body = `{body}`;
---

<BaseLayout title={{{lang}Title}} description={{{lang}Description}} canonicalUrl={{canonicalUrl}} ogType="article" datePublished={{date}} {alt}CanonicalUrl={{{alt}CanonicalUrl}} locale={{locale}} type="article">
  <Fragment slot="head">
    <script type="application/ld+json" set:html={{JSON.stringify(articleJsonLd)}} />
    <script type="application/ld+json" set:html={{JSON.stringify(breadcrumbJsonLd)}} />
    <script type="application/ld+json" set:html={{JSON.stringify(faqJsonLd)}} />
  </Fragment>

  <article class="prose prose-lg max-w-none">
    <Fragment set:html={{{lang}Body}} />
  </article>
</BaseLayout>
'''


def build_faq(items):
    arr = [{"@type": "Question", "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]
    return json.dumps(arr, ensure_ascii=False, indent=2)


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


FAQ_EN = [
    ("Did MiniMax read my prompts, or was it the providers that forwarded to it?",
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
     "Any credential that travelled in a prompt you sent to a MiniMax model between July and October 2026. The Dragos research is the reason to be thorough: canary credentials harvested from prompt samples were actively tested against other services. Phala's guidance for its own incident is the same template: treat request contents as exposed and rotate anything that travelled in them."),
]

FAQ_ZH = [
    ("是 MiniMax 读了我的提示词，还是转发给它的那些 provider 读的？",
     "OpenRouter 的通报说问题出在 MiniMax 以及转发给它的那些 provider，具体是 MiniMax、Novita、AtlasCloud 和 StreamLake，并没有归因于 OpenRouter。但这封通报无法告诉你你的具体提示词是否在被取走的那批里，所以应把 2026 年 7 月到 10 月间发给 MiniMax 模型的任何请求都视为可能被读取。"),
    ("OpenRouter 泄露我的数据了吗？",
     "没有相关证据，OpenRouter 也表示问题不在自己这里。它同时说明，除非你主动选择加入，否则不存储提示词或回复内容，但仍会保留请求元数据，如 token 数、延迟、模型和成本。还要注意，这次检测方法本身就需要 OpenRouter 交出受影响请求的元数据。"),
    ("ZDR 意味着我的提示词从未被读取过吗？",
     "不是。ZDR 管的是提示词在回复返回之后是否被存储。请求仍然会到达 provider，模型仍然会处理它。ZDR 是留存保证，不是匿名保证，而且它不控制你自己的日志、错误追踪器、分析事件或数据库行。"),
    ("MiniMax 还能通过 OpenRouter 用吗？",
     "可以，模型仍然可路由。变的是标签：因为 OpenRouter 无法在 MiniMax 自有端点和 StreamLake 端点上确认政策，ZDR 承诺在那里被撤下。服务同一批模型的第三方端点仍带 ZDR 标签。要求 provider.zdr 即可路由到仍然合格的端点。"),
    ("厂商说我们不用你的数据训练，这和 ZDR 一样吗？",
     "不一样。不训练管的是你的输入是否被用来改进 provider 的模型；ZDR 管的是 provider 根本不存不存。二者的关系是不对称的：ZDR 蕴含不训练，但不训练不蕴含 ZDR。两个都需要就同时强制 provider.zdr 为 true 和 provider.data_collection 为 deny。"),
    ("每请求的 ZDR 标志到处加安全吗？",
     "安全。每请求标志与账号级、guardrail 设置之间是 OR 组合：三者中任何一个开启 ZDR 就生效。每请求标志只能确保 ZDR 被开启，永远不会放宽账号级或 guardrail 规则。加上它不可能降低你的保护级别。"),
    ("MiniMax 通报之后我应该轮换什么？",
     "任何在 2026 年 7 月到 10 月间发给 MiniMax 模型的提示词里携带过的凭据。Dragos 的研究正是要求你彻底排查的理由：从提示词样本里 harvest 到的金丝雀凭据真的被拿去测试其他服务了。Phala 给自己事件开的处方是同一个模板——把请求内容视为已暴露，轮换其中携带过的一切。"),
]


def main():
    os.chdir(ROOT)
    os.makedirs("src/_drafts_broken", exist_ok=True)
    open("src/_drafts_broken/enbody_zdr.html", "w", encoding="utf-8").write(EN_BODY)
    open("src/_drafts_broken/zhbody_zdr.html", "w", encoding="utf-8").write(ZH_BODY)

    en_astro = ASTRO_TMPL.format(
        layout="../../layouts/BaseLayout.astro", slug=SLUG, lang="en", alt="en",
        title=js_str(EN_TITLE), desc=js_str(EN_DESC), date=DATE, locale="en",
        prefix="", altprefix="zh/", inlang="en-US",
        faq=build_faq(FAQ_EN), body=EN_BODY)
    zh_astro = ASTRO_TMPL.format(
        layout="../../../layouts/BaseLayout.astro", slug=SLUG, lang="zh", alt="zh",
        title=js_str(ZH_TITLE), desc=js_str(ZH_DESC), date=DATE, locale="zh",
        prefix="zh/", altprefix="", inlang="zh-CN",
        faq=build_faq(FAQ_ZH), body=ZH_BODY)

    p1 = "src/pages/tutorials/%s.astro" % SLUG
    p2 = "src/pages/zh/tutorials/%s.astro" % SLUG
    open(p1, "w", encoding="utf-8").write(en_astro)
    open(p2, "w", encoding="utf-8").write(zh_astro)

    for p in (p1, p2):
        t = open(p, encoding="utf-8").read()
        fences = len(re.findall(r"^---$", t, re.M))
        assert fences == 2, "%s: fences=%d" % (p, fences)
        assert "`;\n---" in t, "%s: body const not backtick-terminated" % p
        assert "<h1" in t, "%s: no h1 in body" % p
        print("OK  ", p, len(t), "bytes, fences=%d" % fences)

    print("EN title len:", len(EN_TITLE), "-> rendered", len(EN_TITLE) + 10)
    print("ZH title len:", len(ZH_TITLE), "-> rendered", len(ZH_TITLE) + 10)
    print("EN desc len:", len(EN_DESC))
    print("ZH desc len:", len(ZH_DESC))


if __name__ == "__main__":
    main()
