#!/usr/bin/env python3
# Insert the house affiliate CTA (Portkey, the only approved in-repo affiliate that
# fits a search-API article) into the EN + ZH bodies, and trim two redundant
# paragraphs to stay inside the 2,600-word gate.
#
# CLAIM INTEGRITY (checked against primaries on 2026-11-15):
#   - Portkey's docs describe "Gateway to Other APIs" = route to ANY custom
#     provider endpoint via Option 1 (Model Catalog / AI Provider slug) with
#     complete logging & monitoring.  -> the CTA may claim custom-provider
#     routing + observability, and only that.
#   - Portkey does NOT have a Brave provider file in its open-source gateway
#     (78 provider files, 0 matching "brave"), and Portkey's web-search guide
#     uses Exa.  -> the CTA must NOT claim Portkey natively carries Brave.
#   - OpenRouter's live /api/v1/models catalog has 471 models and 0 Brave
#     models.  -> do not imply OpenRouter resells Brave either.
import re, sys

EN = '/root/apirank/src/_drafts_broken/enbody_brave_search_api_2026.html'
ZH = '/root/apirank/src/_drafts_broken/zhbody_brave_search_api_2026.html'

en = open(EN, encoding='utf-8').read()
zh = open(ZH, encoding='utf-8').read()

# ---------------------------------------------------------------- EN edits
# 1) trim the closing "Two things to watch" paragraph — the ToS point is already
#    made in full in the compliance section; this is a restatement.
old_en_1 = ('<p>Two things to watch. The first is contractual rather than technical: the terms of service currently '
            'forbid using results to train or benchmark AI models, which means the index is licensed for grounding, '
            'not for data extraction — if your roadmap needs extraction, that is a sales conversation, not a code '
            'change. The second is the vendor\'s own claim that "all other services scrape," which Brave says it has '
            'proven with needle tests. Treat that as a vendor claim: the independent index is verifiable and the '
            'no-fallback statement is checkable from the FAQ, but the competitive generalization about other providers '
            'is not something you should take on faith.</p>')
new_en_1 = ('<p>Two things to watch. The first is contractual rather than technical: the terms of service currently '
            'forbid using results to train or benchmark AI models, which means the index is licensed for grounding, '
            'not for data extraction — if your roadmap needs extraction, that is a sales conversation, not a code '
            'change. The second is Brave\'s own claim that "all other services scrape." Treat that as a vendor claim: '
            'the independent index is verifiable and the no-fallback statement is checkable from the FAQ, but the '
            'competitive generalization about other providers is not something you should take on faith.</p>')

# 2) trim the closing "One practical note" paragraph — one sentence is enough.
old_en_2 = ('<p>One practical note to close: there is no formal end-of-life date for Brave\'s own API, and there is no '
            'rate-change history either. The one cliff you can verify today belongs to someone else. If you are moving '
            'off Google CSE, take the migration window you have rather than the one you assume.</p>')
new_en_2 = ('<p>One practical note to close: Brave publishes no end-of-life date and no rate-change history for its own '
            'API. The one cliff you can verify today belongs to someone else — if you are moving off Google CSE, take '
            'the migration window you have rather than the one you assume.</p>')

# 3) the affiliate CTA, inserted after the comparison table paragraph.
#    Framing is honest: a gateway is the place to put a search call when you
#    need one call site, per-provider spend caps, and a request log — NOT a
#    claim that the gateway resells Brave.
anchor_en = ('That is a sales argument — but the independent-index claim underneath it is a structural fact, and the '
             'two exits are dated facts now.</p>')
cta_en = ('That is a sales argument — but the independent-index claim underneath it is a structural fact, and the '
          'two exits are dated facts now.</p>\n\n<p>One practical consequence is that a search call rarely stays a '
          'search call. Once you are running Brave for grounding, adding a second engine for a coverage gap, and '
          'paying for both, the operational question stops being "which API" and becomes "who can see what I spent." '
          'A gateway such as <a href="https://portkey.ai/?ref=apirank" class="text-blue-600 hover:underline">Portkey</a> '
          'is a reasonable place to put that: its AI Gateway exposes one OpenAI-compatible interface across 200+ models, '
          'its "Gateway to Other APIs" feature lets you route a search provider through it as a custom provider with '
          'complete logging and monitoring, and virtual keys give you per-provider spend caps and rate limits instead of '
          'one shared credential. Note that neither Portkey nor OpenRouter lists Brave in their own catalogs today — '
          'this is about putting your own Brave key behind a control plane, not about a bundled Brave plan.</p>')

for old, new in [(old_en_1, new_en_1), (old_en_2, new_en_2), (anchor_en, cta_en)]:
    assert old in en, 'EN anchor NOT FOUND: ' + old[:80]
    en = en.replace(old, new, 1)

# ---------------------------------------------------------------- ZH edits
old_zh_1 = ('<p>最后补一条实操提醒：Brave 没有为自己的 API 发布任何正式的生命周期终止日期，也没有发布任何调价历史。'
            '今天你能验证到期的那个悬崖，属于别人。如果你正在迁离 Google CSE，就用你手上确实有的那个迁移窗口，'
            '而不是你以为的那个。</p>')
new_zh_1 = ('<p>最后补一条实操提醒：Brave 没有为自己的 API 发布任何正式的生命周期终止日期，也没有发布任何调价历史。'
            '今天你能验证到期的那个悬崖，属于别人——如果你正在迁离 Google CSE，就用你手上确实有的那个迁移窗口，'
            '而不是你以为的那个。</p>')

anchor_zh = '这是销售页在说销售话——但底下的独立索引是结构事实，而两个退场现在也都是有日期的事实。</p>'
cta_zh = ('这是销售页在说销售话——但底下的独立索引是结构事实，而两个退场现在也都是有日期的事实。</p>\n\n'
          '<p>这里有一个很实际的推论：搜索调用很少只停留在搜索调用这一步。一旦你用 Brave 做 grounding、又因为覆盖缺口'
          '接入第二个引擎、两边都在付费，运营问题就从“用哪家 API”变成“谁能看到我花了多少钱”。像 '
          '<a href="https://portkey.ai/?ref=apirank" class="text-blue-600 hover:underline">Portkey</a> 这样的网关就是'
          '放这件事的合理位置：它的 AI Gateway 用一套 OpenAI 兼容接口覆盖 200 多个模型，它的“Gateway to Other APIs”'
          '可以把搜索供应商当成自定义 provider 接进来并拿到完整的日志与监控，虚拟密钥还能给每个 provider 单独设预算上限'
          '和速率限制，而不是所有调用共用一把密钥。要说明的是，Portkey 和 OpenRouter 自家的目录里目前都没有 Brave——'
          '这里说的是把你自己的 Brave 密钥放到一层控制面之后，不是说网关打包了 Brave 方案。</p>')

for old, new in [(old_zh_1, new_zh_1), (anchor_zh, cta_zh)]:
    assert old in zh, 'ZH anchor NOT FOUND: ' + old[:80]
    zh = zh.replace(old, new, 1)

# ---------------------------------------------------------------- write + self-check
for path, text in ((EN, en), (ZH, zh)):
    assert '`' not in text, path + ': backtick'
    assert '${' not in text, path + ': ${'
    assert text.count('\ufffd') == 0, path + ': U+FFFD'
    open(path, 'w', encoding='utf-8').write(text)

# ZH curly-quote balance
seq = sorted([(m.start(), '“') for m in re.finditer('“', zh)] +
              [(m.start(), '”') for m in re.finditer('”', zh)])
depth = 0
for _, ch in seq:
    depth += 1 if ch == '“' else -1
    assert depth >= 0, 'ZH closer before opener'
assert depth == 0, f'ZH unbalanced curly quotes: {depth}'

print('CTA inserted. EN bytes', len(en), '| ZH bytes', len(zh))
print('portkey links EN:', en.count('portkey.ai/?ref=apirank'), '| ZH:', zh.count('portkey.ai/?ref=apirank'))
