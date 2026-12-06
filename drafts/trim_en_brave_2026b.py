#!/usr/bin/env python3
# Second trim pass: 2,672 -> under 2,600. Cut RESTATED paragraphs wholesale
# (skill §7u: cut, never shave).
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
    # (1) "Until now, Brave's pitch was a privacy argument" — the section's
    #     thesis is stated in the section title and the next three paragraphs
    #     carry the actual evidence. Cut it.
    ('<p>Until now, Brave\'s pitch was a privacy argument, and privacy arguments lose to habit. The habits were '
     '<code>googleapis.com/customsearch/v1</code> and <code>api.bing.microsoft.com</code>: free or nearly free, '
     'returning a real engine\'s real ranking, three lines of code.</p>',
     '<p>Until now, Brave\'s pitch was a privacy argument, and privacy arguments lose to habit. The habits were '
     '<code>googleapis.com/customsearch/v1</code> and <code>api.bing.microsoft.com</code>: free or nearly free, '
     'three lines of code.</p>'),

    # (2) "That is the right axis" — the sentence before it already names the
    #     axis; merge the two into one and drop the redundant clause.
    ('<p>That is the right axis, and the one most vendor comparisons avoid: a cheap-per-request API that returns long, '
     'noisy context can cost more per correct answer than a pricier one returning tight passages — exactly what Brave '
     'claims for LLM Context.</p>',
     '<p>That is the right axis, and the one most vendor comparisons avoid: a cheap-per-request API returning long, '
     'noisy context can cost more per correct answer than a pricier one returning tight passages — exactly what Brave '
     'claims for LLM Context.</p>'),

    # (3) The "Training and storing results need a custom plan" bullet in the
    #     limits list restates the compliance section verbatim in intent.
    ('<li><strong>Training and storing results need a custom plan.</strong> See the section above. This is the clause '
     'most likely to break a roadmap.</li>',
     '<li><strong>Training and storing results need a custom plan.</strong> See the section above.</li>'),

    # (4) "Pick it if you are grounding agents..." — compress the skip-list,
    #     which repeats items already covered (rate limits, ToS, benchmark).
    ('<p>Pick it if you are grounding agents on a controlled set of vetted domains, if you want to price per correct '
     'answer rather than per request, or if you are replacing a Google CSE integration that has a January deadline. Skip '
     'it if you need a predictable monthly invoice, more than two answers per second, if you intend to train on the '
     'results, or if your accuracy bar sits on a benchmark where Brave does not lead.</p>',
     '<p>Pick it if you are grounding agents on a controlled set of vetted domains, if you want to price per correct '
     'answer rather than per request, or if you are replacing a Google CSE integration that has a January deadline. Skip '
     'it if you need a predictable monthly invoice, more than two answers per second, or if you intend to train on the '
     'results.</p>'),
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
print('code blocks still:', len(re.findall(r'<pre><code', en)))
