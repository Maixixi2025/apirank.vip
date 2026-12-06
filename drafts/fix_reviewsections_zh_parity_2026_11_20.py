#!/usr/bin/env python3
"""2026-11-20 P1-G (part 2): restore ZH parity on list sections.

Live probe found 5 providers whose ZH provider page renders the EN body inside a
ZH-titled section (FM#17 leakage): openrouter, freemodel, twelve-labs, upstage,
thinkingmachines.  ibm-watsonx additionally ships a pricing table with headersZh
but no rowsZh, so the ZH page falls back to the EN rows.

This script adds the missing itemsZh / rowsZh / titleZh values.  reviewSections only.
"""
import json, copy

P = "/root/apirank/src/data/providers.json"

# (provider id, section index) -> list of {label, value} ZH items
ZH_ITEMS = {
    ("openrouter", 1): [
        {"label": "SDK 兼容性",
         "value": "完全 OpenAI 兼容——把 base URL 换成 openrouter.ai/api/v1，任何 OpenAI SDK（Python、Node、Go 等）都能直接用。"},
        {"label": "基础地址",
         "value": "https://openrouter.ai/api/v1——可直接替换 https://api.openai.com/v1。"},
        {"label": "鉴权",
         "value": "标准 Bearer token + API key（OPENROUTER_API_KEY）。可在控制台创建密钥，并为每个密钥设置 credits 上限。"},
        {"label": "重试与降级",
         "value": "内置限流/错误自动重试；模型 fallback 链可指定备用模型。"},
        {"label": "结构化输出",
         "value": "通过 JSON mode 与 structured output API 完整支持，兼容 OpenAI 的 response_format。"},
        {"label": "provider 选择",
         "value": "可手动指定 provider、使用 auto-exacto 模式，或按价格/延迟/可用性自动路由。"},
    ],
    ("freemodel", 1): [
        {"label": "SDK 兼容性",
         "value": "兼容任何 OpenAI 协议 SDK——只需把 base URL 改成 freemodel.dev/v1。"},
        {"label": "鉴权",
         "value": "标准 Bearer token + API key——没有 OAuth，也没有特殊授权流程。"},
        {"label": "基础地址",
         "value": "https://freemodel.dev/v1——可直接替换 api.openai.com。"},
        {"label": "支持的协议",
         "value": "Chat Completions、Streaming（SSE）、Embeddings（通过兼容模型）。"},
        {"label": "文档",
         "value": "见 freemodel.dev/docs，含基础接入指南与模型列表。"},
    ],
    ("twelve-labs", 1): [
        {"label": "接口形态",
         "value": "RESTful JSON API，地址 https://api.twelvelabs.io/v1.3，支持标准动词（GET / POST / PUT / DELETE）。通过 x-api-key 头鉴权，每个响应都会返回 X-Api-Version。任何能发 HTTP 请求的语言都能调用；官方 SDK 可省去样板代码。"},
        {"label": "官方 SDK",
         "value": "Python（PyPI 上的 twelvelabs-python）、Node.js、Go、Java，另有社区维护的 Ruby SDK。四款官方 SDK 都是同一套 REST 接口的薄封装，并附带索引、检索、嵌入三类任务的示例 notebook。"},
        {"label": "索引工作流",
         "value": "异步任务模型：POST /v1.3/tasks 上传视频（或引用已有素材）→ 轮询 GET /v1.3/tasks/{task_id} 直到状态为 ready → 对已索引视频调用 Search / Embed / Analyze。典型索引延迟：5 分钟片段约 30 秒；一小时级别内容需数分钟。"},
        {"label": "关键端点",
         "value": "POST /tasks（创建索引任务）、POST /search（跨索引任意到任意检索）、POST /embed（生成 Marengo 嵌入）、POST /analyze（对视频跑 Pegasus）、POST /gist（Pegasus 生成的自然语言摘要）、POST /knowledge-stores（研究预览阶段的跨视频问答）。"},
        {"label": "MCP 服务",
         "value": "TwelveLabs 在 https://docs.twelvelabs.io/_mcp/server 暴露 MCP server，Claude Code、Cursor 等智能体可以直接在对话中调用 Search / Analyze / Embed——在动手写集成代码之前先把 RAG 流水线原型跑起来。"},
        {"label": "限流",
         "value": "限流随月度消费额浮动（API 文档写明「Rate limits apply and scale with monthly spend」）。免费版并发上限很低，Developer 版更高，Enterprise 版另行协商。超限返回 429 并带 Retry-After 头。"},
        {"label": "错误处理",
         "value": "标准 HTTP 状态码（200 / 201 / 400 / 401 / 404 / 429）。错误体包含机器可读的 code 字段与人类可读的 message。SDK 会抛出带这些字段的类型化异常，调用方无需解析字符串即可按错误类型分支。"},
    ],
    ("upstage", 1): [
        {"label": "OpenAI 兼容的基础地址",
         "value": "Solar Pro 4 通过 OpenAI 兼容的 chat completions 接口暴露，模型名为 solar-pro4。如果你的技术栈本来就说 OpenAI 协议，整个迁移就是换基础地址加换模型名——不需要新 SDK，也不需要自定义请求格式。"},
        {"label": "默认开启推理",
         "value": "Solar Pro 4 默认进行推理，响应中会带回推理轨迹，因此它的心智模型更接近推理模型，而不是传统补全端点。客户端需要处理这段轨迹。"},
        {"label": "可调的推理强度",
         "value": "响应速度是一个可调的旋钮而非固定属性：高推理强度偏向深度分析，低强度面向实时交互，达到 Upstage 所说的日常聊天速度。对于每个任务要调用模型几十次的智能体循环，这是成本与延迟的主要调节杆。"},
        {"label": "上下文窗口",
         "value": "512K token 输入上下文，最多 128K 输出 token——足以把数份合同、报告与数据文件装进同一个会话而不必切分。OpenRouter 标注的上下文为 524,288。"},
        {"label": "语言支持",
         "value": "输入输出均支持英语、韩语与日语。日语指令遵循（IFEval JA 81.6）略低于同系列开放权重模型（82.5）。"},
        {"label": "分发渠道",
         "value": "Upstage Console（主 API）、SolarChat（免费浏览器 Playground，无需密钥）、OpenRouter（upstage/solar-pro4）、Hermes Agent、Upstage Studio（无代码文档智能体），以及专属 / 本地部署。"},
        {"label": "合规与采购",
         "value": "Upstage 通过 SOC 2 与 ISO 27001 认证；模型同时上架 AWS、Azure 与 Snowflake 市场，方便通过既有云账户采购的买家走流程，而不必新建供应商关系。"},
    ],
    ("upstage", 3): [
        {"label": "什么情况下选 Solar Pro 4",
         "value": "你的工作负载确实是多步骤且文档密集的：跨多份文件的合同审阅、在多份报表之间对账、按政策筛选候选人，或任何「一个数值出错就会传导到下游交付物」的流水线。512K 上下文免去了切分文档集的麻烦，而模型训练出的「主动标出无法核实的部分」这一习惯，恰恰是幻觉数字代价高昂时最需要的特性。"},
        {"label": "什么情况下要谨慎",
         "value": "你的工作以数学计算为主，或对日语指令高度敏感——AIME 2026 与日语 IFEval 相比 Solar Open 2 基本持平甚至略低，说明智能体层面的提升不会自动泛化。另外，如果你出于数据驻留原因必须自托管，Solar Pro 4 按设计就不是答案，应该看 Solar Open 2。"},
        {"label": "留意时间表",
         "value": "九折（90% off）阶段在 2026-09-10 23:59 UTC 结束，9 月 11 日降到七折，10 月 11 日回到标准价。同样一批 token，三天后大约贵 3 倍，五周后贵约 10 倍。这是官方公布的价格时间表，不是人为制造的紧迫感。"},
        {"label": "工作智能体与 cookbook",
         "value": "Upstage 在模型之外还发布了七个工作智能体（Excel 工作簿生成、基于证据的 Word 报告、带演讲备注的 PowerPoint 演示），每一个都附有系统提示词、真实产出与通过标准，并附上一份完整的英文作业示例，让你照着跑一遍而不是只能相信 demo。"},
    ],
    ("thinkingmachines", 1): [
        {"label": "机器可读的价目表",
         "value": "Thinking Machines 明确要求你不要抓取价格表页面，称其只是展示用途且随时可能变动，并指向两个公开的 JSON 文件。models.json 覆盖训练价目表，包含 name、tinker_id、context、size、params、active_params、arch、type、url 以及四个每百万 token 价格字符串；serverless.json 覆盖推理价目表，包含 input、cached_input 与 output。折扣模型还带有 original_prefill、original_cached_prefill、original_sample、original_train 以及一个 note 字段。"},
        {"label": "一家厂商，两个产品",
         "value": "Tinker 是训练 API，不是对话 API。它的接口只有四个函数：forward_backward 累积梯度，optim_step 应用梯度，sample 生成 token 用于评测或 RL 动作，save_state 保存检查点。推理是另一套按 token 计费的 serverless 接口。团队可以只采用其中一半而完全不用另一半。"},
        {"label": "训练基座不止自家权重",
         "value": "Tinker 微调的是八家厂商的检查点，不只是 Inkling：NVIDIA Nemotron 3.5-Lightning / 3-Nano / 3-Super / 3-Ultra、Z.AI GLM-5.3、Moonshot Kimi-K2.6、五个 Qwen 检查点（Qwen3.8-27B、Qwen3.6-35B-A3B、Qwen3.6-27B、Qwen3.5 系列、Qwen3-8B）、OpenAI GPT-OSS-120B 与 20B，以及 DeepSeek-V3.1。检查点提供 32K、64K、128K 与 256K 四档上下文，价格各不相同。"},
        {"label": "检查点可迁移",
         "value": "Tinker 提供 API 端点下载任意已保存的检查点，模型页面也直接链到 Hugging Face 上的开放权重。微调后的权重可以带离平台——如果你想在训练之后把推理搬回自己的 GPU，这很关键。"},
        {"label": "数据处理",
         "value": "FAQ 说明客户数据仅用于微调客户自己的模型，不会用于训练 Thinking Machines 自己的模型。微调方法是 LoRA：Tinker 训练一个精简的适配器而非更新全部基座权重，厂商称这样在学习效果上与全量微调相当，但所需算力更少。"},
        {"label": "多模态输入",
         "value": "两个 Inkling 模型都原生接受文本、图像与音频输入。模型表把两者都标为 Hybrid + Audio + Vision。Hybrid 意味着模型默认进行推理，但可以通过 renderer 或参数关闭思维链，以换取更快更便宜的直接回答。"},
        {"label": "需要留意的上下文口径差异",
         "value": "三个入口给出三个上下文数字。模型页面与发布公告宣传 1M token；serverless 推理文档写 256K；Tinker 训练提供 64K 与 256K 两档、价格不同。在按 1M 这个头条数字规划上下文预算之前，务必先确认实际计费档位。"},
    ],
    ("thinkingmachines", 3): [
        {"label": "API 用 Inkling-Small，不是 Inkling",
         "value": "它的输入价比 Inkling 便宜 3.3 倍、输出价便宜 3.4 倍，而 Thinking Machines 报告称 Inkling-Small 在推理与智能体编码上反而优于 Inkling。只有在知识覆盖与事实性上才值得为 975B 的模型付费，而那是相当窄的一类负载。"},
        {"label": "盯住缓存输入占比",
         "value": "Inkling-Small 的缓存输入价是输入价的五分之一，Inkling 还要优于六分之一。对于携带持久系统提示词或技能文件的智能体，缓存费率才是成本的主导变量——而这恰恰是大多数对比表里被省略的数字。"},
        {"label": "Tinker 值得单独采用",
         "value": "基座模型阵容横跨八家厂商，所以不管你对 Inkling 有没有兴趣，Tinker 本身就是一个「不自己买 GPU 也能微调」的独立答案。用训练价的四个计费项加上每 GB 月 $0.10 的存储，与你现有的技术栈做一次基准对比。"},
        {"label": "按原价而非促销价做预算",
         "value": "50% 的训练折扣是限时的。Inkling 的 64K 训练价在折扣结束后会从 $5.61 涨回 $11.22。机器可读的 JSON 之所以暴露 original_* 字段，正是为了让你能推演促销结束之后的情形。"},
        {"label": "先确认你在哪个计费面上",
         "value": "模型页面宣称 1M，serverless 是 256K，训练提供 64K 与 256K 两档。一个悄悄混用这些数字的成本估算，是最可能让你算错 2 倍的方式。"},
        {"label": "结论",
         "value": "一次结构上相当另类的发布：一小族开放权重模型配上一份可解析的价目表，挂在一个训练 API 上——而这个 API 的模型阵容远远超出它自己的权重。对同等参数量而言这些费率是有竞争力的，Inkling-Small 尤其如此，而缓存输入比例激进到足以影响长上下文智能体的账单。"},
    ],
}

# ibm-watsonx pricing table: headersZh exists, rowsZh missing
IBM_ROWS_ZH = [
    ["IBM Granite 4 H Small", "$0.06", "$0.25", "20K"],
    ["Granite Guardian 3.2 2B / Granite Vision 3.2 2B / Llama 3.2 1B", "$0.10", "$0.10", "8K-128K"],
    ["Llama 3.2 3B Instruct", "$0.15", "$0.15", "128K"],
    ["Granite 3 8B / Granite 3.3 8B / Granite Guardian 3.3 8B", "$0.20", "$0.20", "8K"],
    ["OpenAI gpt-oss-120B", "$0.15", "$0.60", "8K"],
    ["Llama 3.3 70B Instruct", "$0.71", "$0.71", "128K"],
    ["Llama 4 Maverick 17B", "$0.35", "$1.40", "128K"],
    ["Granite 13B Chat / 13B Instruct", "$0.60", "$0.60", "8K"],
    ["Mistral Small 2503 / Small 3.1 24B", "$0.10", "$0.30", "32K"],
    ["Mistral Large / Mistral Medium 2505", "$3.00", "$10.00", "128K-131K"],
]

# ZH titles that were equal to the EN string (openrouter section 0 is already ZH)
ZH_TITLES = {
    ("upstage", 0): "💰 价格与方案",
    ("upstage", 2): "📊 基准测试（Solar Pro 4 对比 Solar Open 2）",
    ("upstage", 3): "🎯 适用场景与结论",
    ("thinkingmachines", 0): "💰 价格与方案",
    ("thinkingmachines", 2): "📊 基准测试（Inkling-Small 对比 Inkling）",
    ("thinkingmachines", 3): "🎯 使用场景与结论",
    ("openrouter", 0): "📊 价格与价值",
    ("openrouter", 2): "🌐 国内访问与延迟",
    ("openrouter", 3): "🔐 企业级与隐私功能",
    ("freemodel", 0): "📊 价格分析",
    ("freemodel", 2): "🌐 国内访问详情",
    ("twelve-labs", 0): "💰 价格与方案",
    ("twelve-labs", 2): "🎥 视频理解能力",
    ("twelve-labs", 3): "🌐 区域可用性与延迟",
}


def main():
    raw = open(P, encoding="utf-8").read()
    data = json.loads(raw)
    before = copy.deepcopy(data)
    by_id = {}
    for p in data:
        by_id.setdefault(p["id"], p)

    changed = set()
    for (pid, idx), items in ZH_ITEMS.items():
        s = by_id[pid]["reviewSections"][idx]
        assert s.get("type") == "list", (pid, idx, s.get("type"))
        assert s.get("items") and not s.get("itemsZh"), (pid, idx, "itemsZh already present")
        assert len(items) == len(s["items"]), (pid, idx, len(items), len(s["items"]))
        s["itemsZh"] = items
        changed.add(pid)

    # ibm-watsonx rowsZh
    s = by_id["ibm-watsonx"]["reviewSections"][0]
    assert s.get("type") == "table" and s.get("headersZh") and not s.get("rowsZh")
    assert len(IBM_ROWS_ZH) == len(s["rows"]), (len(IBM_ROWS_ZH), len(s["rows"]))
    s["rowsZh"] = IBM_ROWS_ZH
    changed.add("ibm-watsonx")

    # ZH titles
    for (pid, idx), t in ZH_TITLES.items():
        s = by_id[pid]["reviewSections"][idx]
        if s.get("titleZh") != t:
            s["titleZh"] = t
            changed.add(pid)

    # --- integrity: every section now has full ZH parity ---
    for p in data:
        for i, s in enumerate(p.get("reviewSections") or []):
            t = s.get("type")
            assert s.get("titleZh"), (p["id"], i, "missing titleZh")
            if t == "table":
                assert s.get("headersZh") and s.get("rowsZh"), (p["id"], i, "missing ZH table data")
                assert len(s["rows"]) == len(s["rowsZh"]), (p["id"], i, "row count mismatch")
                ncol = len(s["headers"])
                assert len(s["headersZh"]) == ncol, (p["id"], i, "header col mismatch")
                for r in s["rowsZh"]:
                    assert len(r) == ncol, (p["id"], i, "rowsZh col mismatch")
            elif t == "list":
                assert s.get("itemsZh") and len(s["items"]) == len(s["itemsZh"]), (p["id"], i, "itemsZh")
            else:
                assert s.get("textZh"), (p["id"], i, "missing textZh")

    # --- only intended providers changed ---
    b = {p["id"] + "|" + str(i): p for i, p in enumerate(before)}
    a = {p["id"] + "|" + str(i): p for i, p in enumerate(data)}
    assert set(b) == set(a), ("provider set changed!", set(b) ^ set(a))
    diffs = {k.split("|")[0] for k in b if b[k] != a[k]}
    assert diffs <= changed, ("unexpected providers changed!", diffs - changed)
    print("providers changed:", sorted(diffs))

    out = json.dumps(data, indent=2, ensure_ascii=False)
    assert not out.endswith("\n")
    open(P, "w", encoding="utf-8").write(out)
    print("written:", P, len(out), "bytes;", len(data), "providers")


if __name__ == "__main__":
    main()
