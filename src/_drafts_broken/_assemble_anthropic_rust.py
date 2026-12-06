import json, re, os

ROOT = '/root/apirank'
SLUG = 'anthropic-messages-api-rust-migration-2026'
DATE = '2026-11-27'

EN_TITLE = "Anthropic API in Rust: 70% Less CPU, Faster TTFT"
ZH_TITLE = "Anthropic 把 Messages API 迁到 Rust：CPU 降 70%"
EN_DESC  = "Anthropic moved the Messages API to Rust: 70% less CPU per request and a 20% lower median time to first token. What it means for your latency."
ZH_DESC  = "Anthropic 把 Messages API 从 Python 迁到 Rust：每请求 CPU 降约 70%，首 token 中位时间缩短约 20%。对延迟的实际影响。"

EN_BODY = open('/root/apirank/src/_drafts_broken/enbody_anthropic_rust_2026.html', encoding='utf-8').read().rstrip('\n')
ZH_BODY = open('/root/apirank/src/_drafts_broken/zhbody_anthropic_rust_2026.html', encoding='utf-8').read().rstrip('\n')

# --- safety: no backtick / ${ in bodies (they break the template literal) ---
for name, b in (('EN', EN_BODY), ('ZH', ZH_BODY)):
    assert '`' not in b, name + ' has a backtick'
    assert '${' not in b, name + ' has ${'
    assert '<h1' in b, name + ' missing h1'
    assert b.count('<pre') == 3 and b.count('</pre>') == 3, name + ' pre count'

FAQ_EN = [
    ("Did Anthropic's Rust migration change the Messages API contract?",
     "No. The Claude Platform release notes for November 2026 list no Rust-related change, and the required anthropic-version header remains 2026-10-21. No parameter was added or removed, no response shape changed, and there is no deprecation to schedule around. The only user-visible effect is that responses may arrive marginally sooner."),
    ("How much faster is the API after the Rust migration?",
     "Anthropic's two figures are about 70% less CPU per request and a median time to first token about 20% lower. The CPU number covers the service. The TTFT number, by Anthropic's own caption, covers customers' Claude Code requests over a shorter period, and part of the visible fall happened while those requests were still served by Python. Treat 20% as an upper bound on the server-side portion of your first-token latency, not as a number to plan against."),
    ("Did prices or model availability change?",
     "No. Anthropic's pricing page is unchanged, and the release notes for November 2026 contain no Rust-related entry at all. The current model line-up is unaffected: Fable 5.2 at $8/$40 per million tokens, Opus 5.5 at $4/$20, Sonnet 5.5 at $2/$10 and Haiku 5.5 from $0.10/$0.50. The migration is an infrastructure change, not a commercial one."),
    ("Why not just trust the test suite?",
     "Because the port moved the tests along with the code, which made a green run ambiguous. The audit found more than 100 weakened assertions, and even a perfectly preserved suite would only cover the combinations someone thought of - 20 binary options alone make over a million. In April the Rust API passed about 98% of its tests while only about a quarter of inputs matched on production traffic. The gap was production traffic, not correctness."),
    ("Was the migration fast because of Claude?",
     "Partly, but not in the way the headline suggests. Claude wrote a first version of the API's core request path in about a week, and by May 2026 was writing more than 80% of the code Anthropic merged. Anthropic's own conclusion is that the bottleneck moved rather than disappeared: verification became the constraint, and building the checker that could certify parity was the hard part of the project."),
    ("Can I apply this method to my own gateway or proxy?",
     "The structure transfers, and you can start smaller than Anthropic did. Shadow your current implementation against the candidate on real traffic, compare at checkpoints rather than on raw text, and give each class of difference a fingerprint so the fix queue stays triageable. Keep the inner loop cheap, prove fixes on live traffic, and write the corrections down as rules. The one piece you cannot automate away is a human judging whether a matching fix is actually a good fix."),
]

FAQ_ZH = [
    ("Anthropic 的 Rust 迁移改变了 Messages API 契约吗？",
     "没有。2026 年 11 月的 Claude Platform 发布说明里没有任何与 Rust 相关的条目，必填的 anthropic-version 请求头仍然是 2026-10-21。没有参数增删，没有响应结构变化，也没有需要你排期的弃用。唯一用户可感知的区别，是回包可能早那么一点点到达。"),
    ("迁移之后 API 到底快了多少？",
     "Anthropic 给出的两个数字是：每请求 CPU 降低约 70%，首 token 中位时间缩短约 20%。CPU 这个数字覆盖整个服务；首 token 那个数字按 Anthropic 自己的图注，覆盖的是客户 Claude Code 请求在更短周期上的表现，而且可见的下降里有一部分发生在请求仍由 Python 服务的时段。请把 20% 当成服务端首 token 延迟的上限，而不是你能据以规划的数值。"),
    ("价格和模型可用性有变化吗？",
     "没有。Anthropic 的定价页没有变化，2026 年 11 月的发布说明里也没有任何与 Rust 相关的条目。当前模型阵容不受影响：Fable 5.2 每百万 token 输入 $8、输出 $40，Opus 5.5 $4/$20，Sonnet 5.5 $2/$10，Haiku 5.5 起价 $0.10/$0.50。这是一次基础设施变更，不是商业变更。"),
    ("为什么不能只信测试套件？",
     "因为移植时测试也跟着代码一起被改了，这让一次绿色运行变得含义不明。审查发现了 100 多条被削弱的断言；而且即使套件被完整保留，它也只覆盖有人想到的组合 —— 仅仅 20 个二值选项就超过一百万种。四月份 Rust API 的测试通过率约 98%，而生产流量上只有约四分之一的输入能对上。差距出在生产流量那一侧，不在正确性那一侧。"),
    ("这次迁移快是因为 Claude 吗？",
     "部分是，但不像标题暗示的那么简单。Claude 用了大约一周写出 API 核心请求路径的第一个版本，到 2026 年 5 月已经在写 Anthropic 合并代码的 80% 以上。Anthropic 自己的结论是，瓶颈发生了转移而不是消失：验证成了约束，而能证明对等性的那个检查器，才是整个项目最难的部分。"),
    ("这套方法能用到我自己的网关或代理上吗？",
     "结构可以迁移，而且你的起点可以比 Anthropic 更小。把你现在的实现和候选实现在真实流量上做影子对比，在检查点而不是原始文本上比较，并给每一类差异一个指纹，让修复队列始终可分流。保持内层循环廉价，在真实流量上验证修复，把纠正写成规则。唯一无法自动化掉的部分，是要有人判断一个对上了的修复是否真的算个好修复。"),
]

def jsonld_block(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2)

def faq_obj(pairs):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in pairs
        ],
    }

def article_obj(title, desc, lang, url):
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "datePublished": DATE,
        "dateModified": DATE,
        "inLanguage": lang,
        "author": {"@type": "Organization", "name": "APIRank", "url": "https://apirank.vip"},
        "publisher": {
            "@type": "Organization",
            "name": "APIRank",
            "logo": {"@type": "ImageObject", "url": "https://apirank.vip/favicon.svg"},
        },
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
    }

def breadcrumb_obj(title, url):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://apirank.vip"},
            {"@type": "ListItem", "position": 2, "name": "Tutorials", "item": "https://apirank.vip/tutorials/"},
            {"@type": "ListItem", "position": 3, "name": title, "item": url},
        ],
    }

def build(lang):
    if lang == 'en':
        title, desc = EN_TITLE, EN_DESC
        body, bodyvar = EN_BODY, 'enBody'
        url = f'https://apirank.vip/tutorials/{SLUG}/'
        alt = f'https://apirank.vip/zh/tutorials/{SLUG}/'
        altvar = 'enCanonicalUrl'
        loc = 'en'; ilang = 'en-US'
        faq = faq_obj(FAQ_EN)
        path = f'{ROOT}/src/pages/tutorials/{SLUG}.astro'
        layout = '../../layouts/BaseLayout.astro'
    else:
        title, desc = ZH_TITLE, ZH_DESC
        body, bodyvar = ZH_BODY, 'zhBody'
        url = f'https://apirank.vip/zh/tutorials/{SLUG}/'
        alt = f'https://apirank.vip/tutorials/{SLUG}/'
        altvar = 'zhCanonicalUrl'
        loc = 'zh'; ilang = 'zh-CN'
        faq = faq_obj(FAQ_ZH)
        path = f'{ROOT}/src/pages/zh/tutorials/{SLUG}.astro'
        layout = '../../../layouts/BaseLayout.astro'

    art = article_obj(title, desc, ilang, url)
    bc = breadcrumb_obj(title, url)
    # breadcrumb item 2 for ZH page
    if lang == 'zh':
        bc['itemListElement'][1]['item'] = 'https://apirank.vip/zh/tutorials/'
        bc['itemListElement'][1]['name'] = '教程'

    out = f'''---
import BaseLayout from '{layout}'

const slug = '{SLUG}';
const {'enTitle' if lang == 'en' else 'zhTitle'} = {json.dumps(title, ensure_ascii=False)};
const {'enDescription' if lang == 'en' else 'zhDescription'} = {json.dumps(desc, ensure_ascii=False)};
const date = '{DATE}';
const locale = '{loc}';
const canonicalUrl = `{url}`;
const {altvar} = `{alt}`;

const articleJsonLd = {jsonld_block(art)};

const breadcrumbJsonLd = {jsonld_block(bc)};

const faqJsonLd = {jsonld_block(faq)};

const {bodyvar} = `{body}`;
---

<BaseLayout title={{{'enTitle' if lang == 'en' else 'zhTitle'}}} description={{{'enDescription' if lang == 'en' else 'zhDescription'}}} canonicalUrl={{canonicalUrl}} ogType="article" datePublished={{date}} {altvar}={{{altvar}}} locale={{locale}} type="article">
  <Fragment slot="head">
    <script type="application/ld+json" set:html={{JSON.stringify(articleJsonLd)}} />
    <script type="application/ld+json" set:html={{JSON.stringify(breadcrumbJsonLd)}} />
    <script type="application/ld+json" set:html={{JSON.stringify(faqJsonLd)}} />
  </Fragment>

  <article class="prose prose-lg max-w-none">
    <Fragment set:html={{{bodyvar}}} />
  </article>
</BaseLayout>
'''
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(out)
    print("wrote", path, len(out), "bytes")

build('en')
build('zh')
