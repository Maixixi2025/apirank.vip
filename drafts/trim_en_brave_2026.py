#!/usr/bin/env python3
# Trim the EN body back under the 2,600-word gate after the CTA insertion.
# Technique (skill §7u): cut a RESTATED paragraph wholesale, never shave words.
import re

EN = '/root/apirank/src/_drafts_broken/enbody_brave_search_api_2026.html'
en = open(EN, encoding='utf-8').read()

PRE = re.compile(r'<pre.*?</pre>', re.S)
TAB = re.compile(r'<table.*?</table>', re.S)


def wc(h):
    b = PRE.sub(" ", h)
    b = TAB.sub(" ", b)
    v = re.sub(r'<[^>]+>', ' ', b)
    return len([w for w in v.split() if re.search(r'[A-Za-z0-9]', w)])


CUTS = [
    # (1) CTA paragraph — tighten, keep every claim
    ('<p>One practical consequence is that a search call rarely stays a search call. Once you are running Brave for '
     'grounding, adding a second engine for a coverage gap, and paying for both, the operational question stops being '
     '"which API" and becomes "who can see what I spent." A gateway such as '
     '<a href="https://portkey.ai/?ref=apirank" class="text-blue-600 hover:underline">Portkey</a> is a reasonable place to '
     'put that: its AI Gateway exposes one OpenAI-compatible interface across 200+ models, its "Gateway to Other APIs" '
     'feature lets you route a search provider through it as a custom provider with complete logging and monitoring, and '
     'virtual keys give you per-provider spend caps and rate limits instead of one shared credential. Note that neither '
     'Portkey nor OpenRouter lists Brave in their own catalogs today — this is about putting your own Brave key behind a '
     'control plane, not about a bundled Brave plan.</p>',
     '<p>One practical consequence is that a search call rarely stays a search call. Once you run Brave for grounding, add '
     'a second engine for a coverage gap, and pay for both, the operational question stops being "which API" and becomes '
     '"who can see what I spent." A gateway such as '
     '<a href="https://portkey.ai/?ref=apirank" class="text-blue-600 hover:underline">Portkey</a> is a reasonable place to '
     'put that: one OpenAI-compatible interface across 200+ models, a "Gateway to Other APIs" feature that routes a '
     'search provider as a custom provider with full logging and monitoring, and virtual keys that give each provider its '
     'own spend cap and rate limit. Neither Portkey nor OpenRouter lists Brave in its own catalog today — this is about '
     'putting your Brave key behind a control plane, not about a bundled Brave plan.</p>'),

    # (2) answers-cost — this paragraph restates the axis the next paragraph already explains
    ('<p>That is the right axis, and the one most vendor comparisons avoid. A search API that is cheap per request but '
     'returns long, noisy context can cost more per correct answer than a pricier one returning tight passages — which is '
     'exactly what Brave claims for LLM Context: only what your model needs.</p>',
     '<p>That is the right axis, and the one most vendor comparisons avoid: a cheap-per-request API that returns long, '
     'noisy context can cost more per correct answer than a pricier one returning tight passages — exactly what Brave '
     'claims for LLM Context.</p>'),

    # (3) verdict — "Two things to watch" restates the compliance section, which already quotes both clauses
    ('<p>Two things to watch. The first is contractual rather than technical: the terms of service currently forbid '
     'using results to train or benchmark AI models, which means the index is licensed for grounding, not for data '
     'extraction — if your roadmap needs extraction, that is a sales conversation, not a code change. The second is Brave\'s '
     'own claim that "all other services scrape." Treat that as a vendor claim: the independent index is verifiable and '
     'the no-fallback statement is checkable from the FAQ, but the competitive generalization about other providers is '
     'not something you should take on faith.</p>',
     '<p>Two things to watch. The first is contractual, and covered above: the terms forbid training or benchmarking on '
     'the results, so the index is licensed for grounding, not data extraction — if your roadmap needs extraction, that is '
     'a sales conversation, not a code change. The second is Brave\'s own claim that "all other services scrape." Treat '
     'that as a vendor claim: the independent index and the no-fallback statement are checkable from the FAQ, but the '
     'competitive generalization about other providers is not something to take on faith.</p>'),

    # (4) compliance — the commercial-logic paragraph repeats the same conclusion the FAQ quote carries
    ('<p>This is not a quirk but the commercial logic of a vendor whose index is the asset: the API is licensed for '
     'grounding, not data extraction. Brave\'s FAQ confirms the escape hatch is contractual — "Can I store results or use '
     'them to train models? Yes, with a custom plan." A storage-rights plan grants permissions the general terms do not '
     'cover. Have that conversation before you need it, not after.</p>',
     '<p>That is the commercial logic of a vendor whose index is the asset: the API is licensed for grounding, not data '
     'extraction. Brave\'s FAQ confirms the escape hatch is contractual — "Can I store results or use them to train '
     'models? Yes, with a custom plan." Have that conversation before you need it, not after.</p>'),
]

before = wc(en)
for old, new in CUTS:
    assert old in en, 'ANCHOR NOT FOUND: ' + old[:90]
    en = en.replace(old, new, 1)

after = wc(en)
assert '`' not in en and '${' not in en and en.count('\ufffd') == 0
open(EN, 'w', encoding='utf-8').write(en)
print(f'words {before} -> {after} (cut {before - after})')
print('h2 sections still:', len(re.findall(r'<h2 id="', en)))
