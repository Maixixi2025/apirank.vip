import re, os

ROOT = '/root/apirank'
SLUG = 'anthropic-messages-api-rust-migration-2026'
DATE = '2026-11-27'

EN_CARD = """  {
    slug: '%s',
    title: %s,
    description: %s,
    date: '%s',
    tag: 'News Analysis',
    emoji: '🦀',
    readTime: '13 min',
  },
""" % (SLUG,
       '"Anthropic API in Rust: 70% Less CPU, Faster TTFT"',
       '"Anthropic moved the Messages API to Rust: 70% less CPU per request and a 20% lower median time to first token. What it means for your latency."',
       DATE)

ZH_CARD = """  {
    slug: '%s',
    title: %s,
    description: %s,
    date: '%s',
    tag: '新闻分析',
    emoji: '🦀',
    readTime: '13 分钟',
  },
""" % (SLUG,
       '"Anthropic 把 Messages API 迁到 Rust：CPU 降 70%"',
       '"Anthropic 把 Messages API 从 Python 迁到 Rust：每请求 CPU 降约 70%，首 token 中位时间缩短约 20%。对延迟的实际影响。"',
       DATE)

def insert(path, card, anchor):
    b = open(path, encoding='utf-8').read()
    assert b.count(card) == 0, 'card already present in ' + path
    assert b.count(anchor) == 1, 'anchor count %d in %s' % (b.count(anchor), path)
    b = b.replace(anchor, card + anchor)
    open(path, 'w', encoding='utf-8').write(b)
    print('inserted into', path, '->', len(b), 'bytes')

EN_FILE = f'{ROOT}/src/pages/tutorials/index.astro'
ZH_FILE = f'{ROOT}/src/pages/zh/tutorials/index.astro'

en = open(EN_FILE, encoding='utf-8').read()
zh = open(ZH_FILE, encoding='utf-8').read()

# anchor = the first existing card (newest first ordering) -> insert BEFORE it
en_anchor = "  {\n    slug: 'vertex-ai-pricing-free-tier-2026',"
zh_anchor = "  {\n    slug: 'vertex-ai-pricing-free-tier-2026',"

assert en.count(en_anchor) == 1, en.count(en_anchor)
assert zh.count(zh_anchor) == 1, zh.count(zh_anchor)

insert(EN_FILE, EN_CARD, en_anchor)
insert(ZH_FILE, ZH_CARD, zh_anchor)

# verify
for p in (EN_FILE, ZH_FILE):
    b = open(p, encoding='utf-8').read()
    i = b.find(SLUG)
    print('---', p)
    print(b[max(0, i-260):i+420])
