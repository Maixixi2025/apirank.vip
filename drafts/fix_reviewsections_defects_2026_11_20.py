#!/usr/bin/env python3
"""2026-11-20 P1-G: repair structurally-broken reviewSections.

Authoring backlog is complete (110/110 providers have reviewSections), so this run
fixes *rendering* defects found by a live probe of every EN+ZH provider page:

  SEVERE - sections render EMPTY on both EN and ZH (legacy schema, no `type`):
    chroma   (rank 22) - id/title/titleCn/sections|items|content schema
    ovhcloud (rank 41) - description_en/description_zh schema
  FM#17 title leakage:
    stepfun (6), black-forest-labs (11)   -> ZH title rendered on the EN page
    stability-ai (18)                    -> no titleZh at all
    upstage (30), thinkingmachines (16)  -> section 0 title is the ZH string
  Bundle fix (sibling cron 74aa76f6b770 left requesty uncommitted in the tree):
    requesty sec 2 used contentEn/contentZh -> template reads text/textZh -> empty

Scope: reviewSections only. No pricing/models/highlights/cons changes.
"""
import json, sys, copy

P = "/root/apirank/src/data/providers.json"

# ---------------------------------------------------------------- chroma (22)
CHROMA = [
    {
        "title": "💰 Pricing & Plans",
        "titleZh": "💰 价格与方案",
        "type": "table",
        "headers": ["Plan / Dimension", "Price", "What's included", "Best For"],
        "headersZh": ["套餐 / 计费维度", "价格", "包含内容", "最佳用途"],
        "rows": [
            ["Starter (Cloud)", "$0/month + usage",
             "10 databases, 10 team members, community Slack; new users get $5 in free credits",
             "Prototyping and small datasets before write and read volume is known"],
            ["Team (Cloud)", "$250/month + usage",
             "100 databases, 30 team members, $100 credits, Slack support, SOC II Type II, volume-based discounts",
             "Production teams that need shared governance and an audit posture"],
            ["Enterprise (Cloud)", "Custom",
             "Unlimited databases and team members, single-tenant clusters, dedicated support, SLAs",
             "Regulated or high-isolation workloads"],
            ["Writes", "$2.50 per logical GiB written",
             "Charged once per write (add, update or upsert) on the raw uncompressed size you send; background compaction and reindexing are not billed",
             "Bulk ingestion dominates the bill on the first load"],
            ["Reads", "$0.0075 per TiB queried + $0.09 per GiB returned",
             "One vector similarity query counts as one query; each metadata or full-text predicate adds one more; full-text and regex filters count as (N - 2) queries for an N-character search string",
             "Query-heavy RAG pays on the read side, not on storage"],
            ["Storage", "$0.33 per GiB per month, prorated by the hour",
             "Measured in GiB-hours against the logical amount written; internal SSD caches are not billed to you",
             "The steady-state cost of a corpus written once and queried often"],
            ["Collection forking", "$0.03 per fork request",
             "Copy-on-write: you only pay for incremental storage written after the fork",
             "Branching a collection for evaluation or per-tenant isolation"],
            ["Chroma Sync", "$0.04 per GiB processed, $0.01 per document page extracted, $0.01 per page scraped",
             "Covers S3 buckets, GitHub repositories and web crawling; the page charges apply to PDF, Office documents, images, ebooks and HTML conversion",
             "Keeping a corpus in step with a repository or a documentation site"],
            ["Chroma OSS (self-hosted)", "$0 - Apache 2.0 licence, no usage bill",
             "pip install chromadb; run it local, single-node or distributed on your own hardware with DuckDB and Parquet persistence",
             "Any mainland-China deployment, or any workload where data must not leave your account"],
        ],
        "rowsZh": [
            ["Starter（云）", "每月 $0 + 按量",
             "10 个数据库、10 名团队成员、社区 Slack；新用户另有 $5 免费额度",
             "写入与读取量还没摸清时的原型与小规模数据集"],
            ["Team（云）", "每月 $250 + 按量",
             "100 个数据库、30 名团队成员、$100 额度、Slack 技术支持、SOC II Type II、量大价优",
             "需要共享治理与审计合规的生产团队"],
            ["Enterprise（云）", "定制",
             "不限数据库与团队成员数、单租户集群、专属支持、SLA",
             "受监管或要求高隔离的工作负载"],
            ["写入", "每逻辑 GiB $2.50",
             "按你送进来的原始未压缩大小计费，每次写入（add / update / upsert）只收一次；后台 compaction 与重建索引不额外计费",
             "首次批量导入时写入项主导账单"],
            ["读取", "每查询 TiB $0.0075 + 每返回 GiB $0.09",
             "一次向量相似度查询算 1 次查询；每个元数据或全文条件再加 1 次；全文与正则过滤按（N - 2）次计算，N 为搜索串字符数",
             "查询密集的 RAG 成本落在读取端而不是存储端"],
            ["存储", "每 GiB 每月 $0.33，按小时折算",
             "按逻辑写入量以 GiB-小时计费；内部 SSD 缓存不向你收费",
             "一次写入、长期查询的语料的稳态成本"],
            ["Collection 分叉", "每次分叉请求 $0.03",
             "写时复制：分叉后只对新增写入的增量存储付费",
             "为评测或按租户隔离而分叉 collection"],
            ["Chroma Sync", "每处理 GiB $0.04，每抽取文档页 $0.01，每抓取网页 $0.01",
             "覆盖 S3 桶、GitHub 仓库与网页爬取；页面费用适用于 PDF、Office 文档、图片、电子书与 HTML 转换",
             "让语料跟着代码仓库或文档站自动更新"],
            ["Chroma OSS（自部署）", "$0 —— Apache 2.0 许可，无用量账单",
             "pip install chromadb；在自有硬件上跑本地、单节点或分布式，底层是 DuckDB 与 Parquet 持久化",
             "任何中国大陆部署场景，或数据不得离开自有账号的工作负载"],
        ],
    },
    {
        "title": "🔧 API & Developer Experience",
        "titleZh": "🔧 API 与开发者体验",
        "type": "list",
        "items": [
            {"label": "One API across three deployment modes",
             "value": "An embedded library on a laptop, a single-node server for a few million records, and Chroma Cloud's managed distributed deployment all expose the same collection API. Chroma Cloud is operated by the same database engineers who build the open-source project, so code written against chromadb moves between a notebook and production without a rewrite."},
            {"label": "First-party clients for Python, TypeScript and Rust",
             "value": "chromadb on PyPI is at 1.5.9 (Python 3.9+), the Rust client is chroma on crates.io, and Kotlin and Swift clients are in beta for on-device local vector search. Community clients cover the remaining languages."},
            {"label": "Cloud and local clients are one import",
             "value": "chromadb.CloudClient(tenant=..., database=..., api_key=...) resolves the tenant and database automatically when the key is scoped to a single database, and CHROMA_API_KEY / CHROMA_TENANT / CHROMA_DATABASE let you instantiate it with no arguments at all. chromadb.Client() starts an in-memory server and chromadb.PersistentClient(path=...) persists to disk. heartbeat() and reset() exist on every client - reset() is explicitly destructive and not reversible."},
            {"label": "Region selection is a hostname change",
             "value": "The default endpoint is api.trychroma.com (AWS us-east-1). The Belgium region is europe-west1.gcp.trychroma.com, set through cloud_host in Python or CHROMA_HOST in the dashboard's paste-ready .env snippet. A database stays in the region it was created in; moving to the EU means creating a new database and reindexing, not a migration toggle."},
            {"label": "Search API unifies query() and get()",
             "value": "Search().where(K(\"category\") == \"science\").limit(10).select(K.DOCUMENT, K.SCORE), ranked with Knn, replaces both methods with one typed, chainable interface. It adds hybrid search with RRF, custom ranking expressions and batch operations, and selecting exactly the fields you return cuts payload size. It is Chroma Cloud only for now; single-node support is planned."},
            {"label": "Embeddings API plus full-text and regex filters",
             "value": "POST /embed with x-chroma-token and x-chroma-embedding-model headers generates dense vectors (sparse is a separate route), so you can embed through the same key that stores the vectors. where_document supports $contains, $not_contains, $regex and $not_regex, composable with metadata filters through $and and $or. Full-text matching is case-sensitive."},
            {"label": "Sync, CLI and Search Agent are US-region only",
             "value": "Chroma Sync (S3, GitHub, web), the chroma db and chroma browse CLI, and the Chroma Search Agent are available in aws-us-east-1 only. The gcp-europe-west1 region offers the core API - collections, search and forking - but not ingestion automation. That asymmetry matters if your pipeline leans on Sync."},
        ],
        "itemsZh": [
            {"label": "一套 API 覆盖三种部署形态",
             "value": "笔记本上的嵌入式库、面向几百万条记录的��节点服务器，以及 Chroma Cloud 托管的分布式部署，共用同一套 collection API。Chroma Cloud 由构建开源项目的同一批数据库工程师运维，因此针对 chromadb 写的代码可以从 notebook 原样搬到生产环境，无需重写。"},
            {"label": "官方客户端覆盖 Python、TypeScript 与 Rust",
             "value": "PyPI 上的 chromadb 当前为 1.5.9（要求 Python 3.9+），Rust 客户端是 crates.io 上的 chroma，Kotlin 与 Swift 客户端处于 beta，用于端侧本地向量检索。其余语言由社区客户端覆盖。"},
            {"label": "云端与本地客户端同一个 import",
             "value": "chromadb.CloudClient(tenant=..., database=..., api_key=...) 在密钥只授权单个数据库时会自动解析出 tenant 与 database；设置 CHROMA_API_KEY / CHROMA_TENANT / CHROMA_DATABASE 三个环境变量后甚至可以零参数实例化。chromadb.Client() 启动内存服务，chromadb.PersistentClient(path=...) 落盘持久化。每个客户端都有 heartbeat() 与 reset()，其中 reset() 明确是破坏性且不可撤销的。"},
            {"label": "切换区域就是换一个主机名",
             "value": "默认端点是 api.trychroma.com（AWS us-east-1）。比利时区域是 europe-west1.gcp.trychroma.com，在 Python 里通过 cloud_host 设置，或直接用控制台生成的 .env 代码块里的 CHROMA_HOST。数据库始终留在创建时选定的区域；要迁到欧盟只能新建数据库再重建索引，没有迁移开关。"},
            {"label": "Search API 统一了 query() 与 get()",
             "value": "Search().where(K(\"category\") == \"science\").limit(10).select(K.DOCUMENT, K.SCORE) 配合 Knn 排序，用一套有类型、可链式调用的接口替代了两个旧方法，并加入 RRF 混合检索、自定义排序表达式与批量操作；只选需要返回的字段还能显著缩小响应体。目前仅 Chroma Cloud 可用，单节点版本在规划中。"},
            {"label": "Embeddings API 加上全文与正则过滤",
             "value": "POST /embed 带上 x-chroma-token 与 x-chroma-embedding-model 头即可生成稠密向量（稀疏向量是另一个路由），可以用与存储向量同一把密钥完成嵌入。where_document 支持 $contains、$not_contains、$regex 与 $not_regex，并可通过 $and、$or 与元数据过滤组合。全文匹配区分大小写。"},
            {"label": "Sync、CLI 与 Search Agent 仅限美国区域",
             "value": "Chroma Sync（S3、GitHub、网页）、chroma db 与 chroma browse 命令行工具，以及 Chroma Search Agent 只在 aws-us-east-1 提供。gcp-europe-west1 区域提供核心 API——collections、检索与分叉——但不含摄取自动化。如果你的流水线依赖 Sync，这一点很关键。"},
        ],
    },
    {
        "title": "🧩 One API, Three Deployment Modes, Apache 2.0 Core",
        "titleZh": "🧩 一套 API、三种部署形态、Apache 2.0 内核",
        "type": "text",
        "text": "Chroma's bet is that the vector store should not be a different API depending on where it runs. The same collection interface covers an embedded library on a laptop, a single-node server for a few million records, and Chroma Cloud's managed distributed deployment, operated by the same database engineers who build the open-source project. The open-source core is Apache 2.0, and the managed service adds a Rust execution engine, high-performance vector and full-text indexes, and an object-storage persistence layer that keeps production recall above 90% while staying far cheaper than comparable managed stores. Cloud also contributes an Embeddings API, a Search API with RRF hybrid ranking, and copy-on-write collection forking, so teams can experiment with a corpus without duplicating it.",
        "textZh": "Chroma 的赌注是：向量数据库不该因为跑在哪里就变成另一套 API。同一套 collection 接口同时覆盖笔记本上的嵌入式库、面向几百万条记录的单节点服务器，以及 Chroma Cloud 托管的分布式部署，而托管服务由构建开源项目的同一批数据库工程师运维。开源内核采用 Apache 2.0 许可，托管服务则额外提供 Rust 执行引擎、高性能向量与全文索引，以及基于对象存储的持久化层，在把生产召回率保持在 90% 以上的同时，成本远低于同类托管服务。Cloud 还额外提供 Embeddings API、带 RRF 混合排序的 Search API，以及写时复制的 collection 分叉，团队因此可以在不复制数据的前提下试验同一份语料。",
    },
    {
        "title": "🌐 China Access & Latency",
        "titleZh": "🌐 中国大陆访问与延迟",
        "type": "text",
        "text": "Chroma Cloud has no mainland-China region and no Asia-Pacific region at all: the only two are AWS us-east-1 in N. Virginia (api.trychroma.com) and GCP europe-west1 in Belgium (europe-west1.gcp.trychroma.com). Measured from an Alibaba Cloud Malaysia host (47.250.95.173, AS45102) on 2026-11-20, the v2 heartbeat returned HTTP 200 at a 733 ms median TTFB against Ashburn (AWS 52.86.129.243, AS14618) and 525 ms against Belgium (35.241.172.116), while the v1 path answered HTTP 410, so v2 is the only current API. From mainland China both paths should land in the 250-400 ms band with visible jitter and occasional loss on long-haul routes, and Belgium is the better of the two. The workable answer for Chinese teams is Chroma OSS self-hosted on Aliyun or Tencent - Apache 2.0, pip-installable, DuckDB-backed local persistence, zero cross-border latency, and no data leaving the account.",
        "textZh": "Chroma Cloud 既没有中国大陆区域，也没有亚太区域：目前只有两个，分别位于 AWS us-east-1（弗吉尼亚，api.trychroma.com）与 GCP europe-west1（比利时，europe-west1.gcp.trychroma.com）。2026-11-20 从阿里云马来西亚主机（47.250.95.173，AS45102）实测，v2 心跳接口对 Ashburn（AWS 52.86.129.243，AS14618）返回 HTTP 200、TTFB 中位数 733 毫秒，对比利时（35.241.172.116）为 525 毫秒；v1 路径返回 HTTP 410，说明 v2 是当前唯一可用接口。从中国大陆出发，两条路径的延迟大致落在 250-400 毫秒区间，长途路由上有明显的抖动与偶发丢包，其中比利时线路相对更好。对中国团队而言可行的做法是在阿里云或腾讯云上自部署 Chroma OSS——Apache 2.0 许可、pip 即可安装、底层是 DuckDB 本地持久化、跨境延迟为零，且数据不出自有账号。",
    },
]

# --------------------------------------------------------------- ovhcloud (41)
OVH = [
    {
        "title": "💰 Pricing & Plans",
        "titleZh": "💰 价格与方案",
        "type": "table",
        "headers": ["Plan / Dimension", "Price", "What's included", "Best For"],
        "headersZh": ["套餐 / 计费维度", "价格", "包含内容", "最佳用途"],
        "rows": [
            ["gpt-oss-120b (117B reasoning, 131K ctx)", "$0.09 input / $0.47 output per 1M tokens",
             "Function calling, reasoning and streaming; json_schema output; 131K context",
             "The cheapest 100B-plus reasoning endpoint on this list by a wide margin"],
            ["gpt-oss-20b (21B reasoning, 131K ctx)", "$0.05 / $0.18 per 1M tokens",
             "Same family at roughly a third of the price; output runs 3.6x input",
             "High-volume agent loops that need reasoning without a 100B-class bill"],
            ["Qwen3.5-397B-A17B (multimodal MoE, 262K ctx)", "$0.71 / $4.25 per 1M tokens",
             "Function calling, vision, reasoning and streaming; 397B total / 17B active; 262K context",
             "Frontier-class multimodal work where capability matters more than latency"],
            ["Qwen3.5-9B (multimodal, 262K ctx)", "$0.12 / $0.18 per 1M tokens",
             "9.7B parameters, Apache 2.0; added to the catalogue Apr 15 2026",
             "Cheap long-context multimodal summarisation and classification"],
            ["Qwen3.6-35B-A3B (NVFP4)", "$0.20 / $1.33 per 1M tokens",
             "NVIDIA NVFP4 quantised checkpoint with function calling and reasoning",
             "Mid-size coding and extraction at NVFP4 serving cost"],
            ["Meta-Llama-3.3-70B-Instruct (131K ctx)", "$0.74 / $0.74 per 1M tokens",
             "Symmetric input and output rates; function calling, reasoning and streaming",
             "General-purpose work where one predictable rate in both directions is easier to budget"],
            ["Embeddings - Qwen3-Embedding-8B / bge-m3", "$0.12 / $0.01 per 1M input tokens",
             "bge-m3 under an MIT licence at $0.01/M is the cost-efficient option; Qwen3-Embedding-8B at $0.12/M",
             "Vectorising documents at scale without a second vendor relationship"],
            ["Speech - whisper-large-v3 / -turbo", "$0.1626 / $0.05087 per hour of audio",
             "Turbo is roughly 3.2x cheaper; json, verbose_json and text output formats",
             "Transcribing long recordings where turbo quality is sufficient"],
            ["Batch API", "Free during the two-month Beta; 50% off the Base rate at GA",
             "Files up to 50,000 rows or 200 MB; only successfully processed requests are billed; a batch that misses the 24-hour window expires and is not retried automatically",
             "Large offline jobs - classification, vectorisation, dataset preparation"],
            ["Moderation, image generation and TTS", "$0 (Qwen3Guard 8B / 0.6B, Stable Diffusion XL base, nvr-tts)",
             "Listed at zero in the catalogue; Qwen3Guard is still Beta",
             "Guardrails and cheap asset generation served from the same base URL"],
            ["Playground and anonymous tier", "$0 - 2 requests/min per IP per model, no API key",
             "The playground covers every catalogue model, with LLM output capped at 1,024 tokens",
             "Evaluating the whole catalogue before creating an account"],
            ["EUR and USD price lists", "Both published for the same models",
             "EUR catalogue (gpt-oss-120b EUR 0.08/0.40) alongside the USD catalogue ($0.09/$0.47); contracts sit under Appendix 10, Specific Conditions for AI Endpoints, of the OVHcloud Public Cloud Special Conditions",
             "European procurement that can settle in EUR instead of taking a USD exposure"],
        ],
        "rowsZh": [
            ["gpt-oss-120b（117B 推理，131K 上下文）", "输入 $0.09 / 输出 $0.47 每百万 token",
             "支持 function calling、reasoning 与 streaming；输出格式含 json_schema；131K 上下文",
             "本列表中最便宜的百亿参数以上推理端点，优势相当明显"],
            ["gpt-oss-20b（21B 推理，131K 上下文）", "$0.05 / $0.18 每百万 token",
             "同一模型家族，价格约为三分之一量级；输出约为输入的 3.6 倍",
             "高频智能体循环，既需要推理又不想承担百亿模型的账单"],
            ["Qwen3.5-397B-A17B（多模态 MoE，262K 上下文）", "$0.71 / $4.25 每百万 token",
             "支持 function calling、vision、reasoning 与 streaming；397B 总参数 / 17B 激活；262K 上下文",
             "旗舰级多模态任务，能力优先于延迟的场景"],
            ["Qwen3.5-9B（多模态，262K 上下文）", "$0.12 / $0.18 每百万 token",
             "9.7B 参数，Apache 2.0；2026-04-15 上架目录",
             "低成本长上下文多模态摘要与分类"],
            ["Qwen3.6-35B-A3B（NVFP4）", "$0.20 / $1.33 每百万 token",
             "NVIDIA NVFP4 量化权重，支持 function calling 与 reasoning",
             "以 NVFP4 推理成本做中型代码与抽取任务"],
            ["Meta-Llama-3.3-70B-Instruct（131K 上下文）", "$0.74 / $0.74 每百万 token",
             "输入输出同价；支持 function calling、reasoning 与 streaming",
             "通用任务，双向同一个费率更容易做预算"],
            ["嵌入 - Qwen3-Embedding-8B / bge-m3", "$0.12 / $0.01 每百万输入 token",
             "bge-m3 为 MIT 许可、$0.01/M，是成本最优解；Qwen3-Embedding-8B 为 $0.12/M",
             "大规模文档向量化，无需再引入一家供应商"],
            ["语音 - whisper-large-v3 / -turbo", "每音频小时 $0.1626 / $0.05087",
             "turbo 约便宜 3.2 倍；输出格式为 json、verbose_json 与 text",
             "长录音转写，turbo 精度已够用的场景"],
            ["Batch API", "两个月 Beta 期间免费；正式版为基础费率的五折",
             "单文件最多 50,000 行或 200 MB；只对成功处理的请求计费；超过 24 小时窗口的批次会过期且不自动重试",
             "大批量离线任务——分类、向量化、数据集准备"],
            ["内容审核、图像生成与语音合成", "$0（Qwen3Guard 8B / 0.6B、Stable Diffusion XL base、nvr-tts）",
             "目录中标注为 0 元；Qwen3Guard 仍处 Beta",
             "护栏与低成本素材生成，与补全共用同一个 base URL"],
            ["Playground 与匿名档", "$0 —— 每 IP 每模型每分钟 2 次请求，无需密钥",
             "Playground 覆盖全部目录模型，大模型输出上限 1024 token",
             "注册账号之前先把整个目录试一遍"],
            ["欧元与美元两套价目表", "同一批模型两套公开价格",
             "欧元目录（gpt-oss-120b EUR 0.08/0.40）与美元目录（$0.09/$0.47）并存；合同依据 OVHcloud 公有云特别条款附录 10「AI Endpoints 专用条款」",
             "可用欧元结算的欧洲采购流程，避免承担美元敞口"],
        ],
    },
    {
        "title": "🔧 API & Developer Experience",
        "titleZh": "🔧 API 与开发者体验",
        "type": "list",
        "items": [
            {"label": "OpenAI-compatible surface",
             "value": "The base URL is https://endpoints.ai.cloud.ovh.net. Change base_url and the model name and the official OpenAI SDKs work unchanged - the catalogue pages also reference the per-model host pattern <model>.endpoints.kepler.ai.cloud.ovh.net."},
            {"label": "One price list, five model families",
             "value": "LLMs, embeddings, speech-to-text, moderation and TTS all sit in one catalogue under one Public Cloud contract, instead of five vendor relationships and five procurement cycles. Qwen3Guard, Stable Diffusion XL base and nvr-tts are served from the same base URL and priced at zero."},
            {"label": "Batch API with a real GA price",
             "value": "Files up to 50,000 rows or 200 MB, free during the two-month Beta and 50% off the base rate at GA. Only successfully processed requests are billed, and a batch that misses the 24-hour window expires rather than being silently retried - so you must poll and resubmit it yourself."},
            {"label": "Support metadata published per model",
             "value": "Each catalogue entry publishes its own Supported Features (function calling, reasoning, streaming, vision), Output Formats (raw_text, json_object, json_schema), context size, parameter count, licence, release date and catalogue-addition date. You can check whether a model supports what you need before writing a client, instead of discovering it from a 400 response."},
            {"label": "Open-weight models with published licences",
             "value": "gpt-oss-120b and 20b (Apache 2.0), Qwen3.5-9B (Apache 2.0), bge-m3 (MIT), Qwen3.5-397B-A17B, Llama 3.3 70B and whisper-large-v3 - every page links the Hugging Face weights, so you can run the same weights yourself if the hosted endpoint stops making sense."},
            {"label": "Playground with an anonymous tier",
             "value": "The playground covers every catalogue model, and the anonymous tier allows 2 requests per minute per IP per model with no API key, with LLM output capped at 1,024 tokens. That is enough to smoke-test a routing decision before creating an account or signing a contract."},
        ],
        "itemsZh": [
            {"label": "OpenAI 兼容接口",
             "value": "基础地址是 https://endpoints.ai.cloud.ovh.net。改一下 base_url 和模型名，官方 OpenAI SDK 就能原样工作——目录页面同时给出按模型区分的主机名模式 <model>.endpoints.kepler.ai.cloud.ovh.net。"},
            {"label": "一份价目表，五类模型",
             "value": "大模型、嵌入、语音转写、内容审核与语音合成全部在同一份目录、同一份公有云合同之下，不必再谈五家供应商、跑五轮采购流程。Qwen3Guard、Stable Diffusion XL base 与 nvr-tts 走同一个 base URL，目录标价 0 元。"},
            {"label": "Batch API 写明了正式价",
             "value": "单文件最多 50,000 行或 200 MB，两个月 Beta 期间免费，正式版为基础费率的五折。只对成功处理的请求计费，而超过 24 小时窗口的批次会直接过期、不会自动重试——所以你需要自己轮询并重新提交。"},
            {"label": "每个模型都公开能力元数据",
             "value": "每条目录记录都给出自己的 Supported Features（function calling、reasoning、streaming、vision）、Output Formats（raw_text、json_object、json_schema）、上下文长度、参数量、许可证、发布日期与上架日期。写客户端之前就能确认能力，不必等一个 400 报错才发现不支持。"},
            {"label": "开放权重模型并标注许可证",
             "value": "gpt-oss-120b 与 20b（Apache 2.0）、Qwen3.5-9B（Apache 2.0）、bge-m3（MIT）、Qwen3.5-397B-A17B、Llama 3.3 70B 与 whisper-large-v3——每个页面都链到对应的 Hugging Face 权重，托管端点不再划算时你可以自己跑同一份权重。"},
            {"label": "带匿名档的 Playground",
             "value": "Playground 覆盖全部目录模型；匿名档无需密钥，每 IP 每模型每分钟 2 次请求，大模型输出上限 1024 token。在注册账号或签署合同之前，这已经足够验证一次选型判断。"},
        ],
    },
    {
        "title": "🇪🇺 Sovereign Inference with One Public Price List",
        "titleZh": "🇪🇺 一份公开价目表支撑的主权推理",
        "type": "text",
        "text": "OVHcloud AI Endpoints is not a model lab with a thin API wrapper; it is a European public cloud that decided to sell inference the way it sells other capacity, with a price list anyone can read. The catalogue spans reasoning models (gpt-oss-120b and 20b), multimodal Qwen 3.5 models, Llama 3.3 70B, embeddings from bge-m3 and Qwen3-Embedding-8B, Whisper speech-to-text, Qwen3Guard moderation, and free image and TTS endpoints - all under a single contract appendix. The differentiator for enterprise buyers is that the arithmetic is published in euros and the silicon sits in Gravelines, France, which turns data residency from a negotiation into a line item. It is also the only large vendor here publishing per-model Supported Features and Output Formats next to the per-token rates.",
        "textZh": "OVHcloud AI Endpoints 不是「模型实验室 + 一层薄 API」；它是一家欧洲公有云，决定像卖其他算力那样卖推理——价目表公开可查。目录覆盖推理模型（gpt-oss-120b 与 20b）、多模态 Qwen 3.5 系列、Llama 3.3 70B、来自 bge-m3 与 Qwen3-Embedding-8B 的嵌入、Whisper 语音转写、Qwen3Guard 内容审核，以及免费的图像与语音合成端点，全部落在同一份合同附录之下。对企业买家真正的差异点在于：账目以欧元公开计价，芯片位于法国 Gravelines，数据驻留因此从一场谈判变成了一行账单项。同时，它也是本列表中唯一一家把每个模型的 Supported Features 与 Output Formats 和每 token 费率并列公布的厂商。",
    },
    {
        "title": "🌐 China Access & Latency",
        "titleZh": "🌐 中国大陆访问与延迟",
        "type": "text",
        "text": "OVHcloud AI Endpoints has no mainland-China presence and no Asian region at all. The API host endpoints.ai.cloud.ovh.net resolves to 51.68.117.147, hostname kepler.ai.cloud.ovh.net, AS16276 OVH SAS in Gravelines, Hauts-de-France - the same French facility that anchors the data-residency claim. Measured from an Alibaba Cloud Malaysia vantage point (47.250.95.173, AS45102) on 2026-11-20, the TLS handshake against that host terminated after 324 bytes were written and zero were read, while the marketing site www.ovhcloud.com answered HTTP 200 at a 413 ms median TTFB (356-549 ms across five samples). From mainland China the route to France should be materially worse than that, with high jitter and occasional loss, which rules out interactive chat and leaves overnight batch jobs as the realistic use. The practical path for a Chinese team is a mainland or Hong Kong relay in front of the endpoint, which is cheap here precisely because the API is OpenAI-compatible, or to keep this endpoint for EU-resident workloads and serve China-facing traffic from an Asia-local model.",
        "textZh": "OVHcloud AI Endpoints 完全没有中国大陆布局，也没有任何亚洲区域。API 主机 endpoints.ai.cloud.ovh.net 解析到 51.68.117.147，主机名 kepler.ai.cloud.ovh.net，属 AS16276 OVH SAS，位于法国上法兰西大区 Gravelines——正是支撑其数据驻留说法的那座法国机房。2026-11-20 从阿里云马来西亚 vantage point（47.250.95.173，AS45102）实测，对该主机的 TLS 握手在写出 324 字节、读入 0 字节后即被中断，而营销站 www.ovhcloud.com 返回 HTTP 200、TTFB 中位数 413 毫秒（5 次采样 356-549 毫秒）。从中国大陆到法国的路由应当明显更差，抖动大且偶发丢包，因此交互式对话基本不可行，现实可行的用法只剩隔夜批处理。对中国团队来说，实际做法是在端点前面放一个大陆或香港中继——这里成本之所以低，正是因为 API 是 OpenAI 兼容的，改 base_url 即可；另一种做法是把该端点留给欧盟合规负载，面向中国的流量改用亚洲本地模型。",
    },
]

# ------------------------------------------------------------- title repairs
TITLE_FIX = {
    # (provider id, section index) -> (new EN title, new ZH title or None to keep)
    "stepfun": {2: ("🧠 Step-2: Trillion-Parameter Multimodal Reasoning", None)},
    "black-forest-labs": {2: ("🎨 FLUX Image Generation Specialisation", None)},
    "stability-ai": {
        0: ("💰 Pricing & Plans", "💰 价格与方案"),
        1: ("🔧 API & Developer Experience", "🔧 API 与开发者体验"),
        2: ("🎨 Open-Weights Image, Audio & 3D Generation", "🎨 开放权重的图像、音频与 3D 生成"),
        3: ("🌐 China Access & Latency", "🌐 中国大陆访问与延迟"),
    },
    "upstage": {0: ("💰 Pricing & Plans", None)},
    "thinkingmachines": {0: ("💰 Pricing & Plans", None)},
}


def main():
    raw = open(P, encoding="utf-8").read()
    data = json.loads(raw)
    before = copy.deepcopy(data)
    by_id = {}
    for p in data:
        by_id.setdefault(p["id"], p)

    changed = []

    # --- full rewrites (legacy schema -> standard schema) ---
    for pid, new_sections in (("chroma", CHROMA), ("ovhcloud", OVH)):
        p = by_id[pid]
        assert "reviewSections" in p, pid
        p["reviewSections"] = new_sections
        changed.append(pid)

    # --- title repairs ---
    for pid, fixes in TITLE_FIX.items():
        p = by_id[pid]
        rs = p["reviewSections"]
        for idx, (en_t, zh_t) in fixes.items():
            old_en = rs[idx].get("title")
            old_zh = rs[idx].get("titleZh")
            rs[idx]["title"] = en_t
            if zh_t is not None:
                rs[idx]["titleZh"] = zh_t
            changed.append(f"{pid}[{idx}]")
            print(f"  title fix {pid}[{idx}]: {old_en!r} -> {en_t!r} | zh {old_zh!r} -> {rs[idx].get('titleZh')!r}")

    # --- requesty: contentEn/contentZh -> text/textZh (template reads text) ---
    rq = by_id.get("requesty")
    if rq is not None:
        for s in rq["reviewSections"]:
            if "contentEn" in s:
                s["text"] = s.pop("contentEn")
                s["textZh"] = s.pop("contentZh")
                changed.append("requesty[text-keys]")
            # ZH title for the comparison section
            if s.get("title", "").startswith("⚖️"):
                s["titleZh"] = "⚖️ Requesty vs OpenRouter vs Helicone 对比"
                changed.append("requesty[compare-titleZh]")

    # --- integrity assertions -------------------------------------------
    # Part 1 only guarantees ZH parity for the sections it rewrote; the
    # remaining providers are completed by fix_reviewsections_zh_parity (part 2).
    for pid in ("chroma", "ovhcloud"):
        p = by_id[pid]
        for i, s in enumerate(p["reviewSections"]):
            t = s.get("type")
            assert t in ("table", "list", "text"), (pid, i, s.get("title"), "bad type")
            assert s.get("titleZh"), (pid, i, "missing titleZh")
            if t == "table":
                assert s.get("headers") and s.get("rows"), (pid, i, "missing headers/rows")
                assert s.get("headersZh") and s.get("rowsZh"), (pid, i, "missing headersZh/rowsZh")
                assert len(s["headers"]) == len(s["headersZh"]), (pid, i, "header col mismatch")
                ncol = len(s["headers"])
                for r in s["rows"]:
                    assert len(r) == ncol, (pid, i, "row col mismatch", r)
                for r in s["rowsZh"]:
                    assert len(r) == ncol, (pid, i, "rowZh col mismatch", r)
                assert len(s["rows"]) == len(s["rowsZh"]), (pid, i, "row count mismatch")
            elif t == "list":
                assert s.get("items") and s.get("itemsZh"), (pid, i, "missing items/itemsZh")
                assert len(s["items"]) == len(s["itemsZh"]), (pid, i, "item count mismatch")
            else:
                assert s.get("text") and s.get("textZh"), (pid, i, "missing text/textZh")

    # no section anywhere may use a legacy schema (these render EMPTY)
    for p in data:
        for i, s in enumerate(p.get("reviewSections") or []):
            assert s.get("type") in ("table", "list", "text"), (p["id"], i, "legacy schema")
            t = s.get("type")
            if t == "table":
                assert s.get("headers") and s.get("rows"), (p["id"], i, "missing headers/rows")
            elif t == "list":
                assert s.get("items"), (p["id"], i, "missing items")
            else:
                assert s.get("text") or s.get("contentEn"), (p["id"], i, "missing text")

    # --- only the intended providers may differ -------------------------
    b = {p["id"] + "|" + str(i): p for i, p in enumerate(before)}
    a = {p["id"] + "|" + str(i): p for i, p in enumerate(data)}
    assert set(b) == set(a), ("provider set changed!", set(b) ^ set(a))
    diffs = []
    for k in b:
        if b[k] != a[k]:
            diffs.append(k.split("|")[0])
    expected = {"chroma", "ovhcloud", "stepfun", "black-forest-labs", "stability-ai",
                "upstage", "thinkingmachines"}
    if rq is not None:
        expected.add("requesty")
    assert set(diffs) <= expected, ("unexpected providers changed!", set(diffs) - expected)
    print("providers changed:", sorted(set(diffs)))

    out = json.dumps(data, indent=2, ensure_ascii=False)
    assert not out.endswith("\n")
    open(P, "w", encoding="utf-8").write(out)
    print("written:", P, len(out), "bytes;", len(data), "providers")


if __name__ == "__main__":
    main()
