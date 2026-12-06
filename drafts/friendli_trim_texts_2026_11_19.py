#!/usr/bin/env python3
"""Trim the friendli-ai core text to the 80-130 EN word spec and tighten China Access.

Only replaces reviewSections[2].text/.textZh and reviewSections[3].text/.textZh.
Every other byte of providers.json must stay identical.
"""
import json

PROVIDERS = "/root/apirank/src/data/providers.json"
TARGET = "friendli-ai"

CORE_EN = (
    "FriendliAI is unusual among open-model hosts: the same Friendli Engine serves both a "
    "serverless pay-per-token product and a dedicated pay-per-GPU-second product. Serverless is "
    "the front door - five curated models, one call, no deployment, billed on processed tokens "
    "with cached reads at roughly a fifth of the input rate. Dedicated Endpoints hand that same "
    "engine a dedicated card, and there it exposes the stack serverless abstracts away: online "
    "4-bit and 8-bit quantization at deploy time, speculative decoding via a draft model or "
    "N-gram prediction, multi-LoRA serving, host KV cache beyond VRAM limits, request queueing "
    "with a 429 timeout, and endpoint versioning with one-click rollback. The scheduling and "
    "cluster-control work underneath traces to Orca and Garen, published with Seoul National "
    "University. The catch is catalog size: five serverless models, one already retired, "
    "against the 644,132 Hugging Face models the marketing numbers advertise."
)

CORE_ZH = (
    "FriendliAI 在开放模型托管商里比较少见的一点是：同一套 Friendli Engine 同时支撑「按 token 付费」的 "
    "serverless 产品和「按 GPU 秒付费」的专属端点产品。Serverless 是入口——5 个精选模型、一次调用、"
    "无需部署，按实际处理 token 计费，缓存读取约为输入价的五分之一。Dedicated Endpoints 则是同一套引擎"
    "分配独享显卡，在那里暴露出 serverless 所抽象掉的底层能力：部署时在线量化到 4-bit 与 8-bit、"
    "基于草稿模型或 N-gram 的推测解码、多 LoRA 服务、突破显存上限的主机 KV cache、带 429 超时的请求排队，"
    "以及支持一键回滚的端点版本管理。底层的调度与集群控制能力源自与首尔国立大学合作发表的 Orca 与 Garen。"
    "代价是目录规模：serverless 只有 5 个模型，其中一个已进入退役流程，与营销数字所宣称的 644,132 个 "
    "Hugging Face 模型相去甚远。"
)

CHINA_EN = (
    "There is no mainland-China region and no ICP filing: FriendliAI Corp is registered in Redwood "
    "City, California with a hub in Seoul, and its own privacy policy states that visitors outside "
    "the United States connect through and to servers located in the US. Every endpoint resolves to "
    "AWS infrastructure: api.friendli.ai sits behind AWS Global Accelerator (15.197.205.95 and "
    "3.33.246.183, both anycast, AS16509) and the site and docs on 216.150.1.1 and 216.150.1.129. "
    "Measured from Alibaba Cloud Malaysia (47.250.95.173, AS45102), friendli.ai answers in "
    "57-211ms with a median of 80ms, the /serverless/v1/models catalog in 413-437ms with a median of "
    "428ms, and an unauthenticated POST to /serverless/v1/chat/completions returns 401 in "
    "143-150ms, median 147ms, which proves the API path is reachable rather than blocked. TLS "
    "handshake is the expensive part at roughly 145ms while edge RTT is only 1.3-2.1ms, so the "
    "overhead sits on the path to the accelerator, not in the last hop. Budget about 300-500ms for "
    "a first token from mainland China plus a stable cross-border proxy, and treat the "
    "1,048,576-token context as impractical at that latency. Two compliance points matter more than "
    "the latency: the terms of service bind customers to US, EU, UK, UN and Australian export and "
    "sanctions rules, and Model APIs are prepaid in USD with no RMB billing. If either blocks you, "
    "the dedicated path is the escape hatch - Enterprise can contract for custom region deployments, "
    "VPC or on-prem placement, and BYOG runs the stack on GPUs you already own."
)

CHINA_ZH = (
    "没有中国大陆区域，也没有 ICP 备案：FriendliAI Corp 注册在美国加州 Redwood City，在首尔设有研发枢纽，"
    "其隐私政策明确写明美国以外的访客「连接并指向位于美国的服务器」。所有域名都解析到 AWS 基础设施："
    "api.friendli.ai 位于 AWS Global Accelerator 之后（15.197.205.95 与 3.33.246.183，均为 anycast，"
    "AS16509），官网与文档站位于 216.150.1.1 与 216.150.1.129。在阿里云马来西亚（47.250.95.173，AS45102）"
    "实测：friendli.ai 首页 57–211ms、中位数 80ms；/serverless/v1/models 模型目录 413–437ms、"
    "中位数 428ms；未带密钥 POST /serverless/v1/chat/completions 返回 401，耗时 143–150ms、"
    "中位数 147ms，证明 API 链路可达而非被封。其中 TLS 握手是最贵的一段，约 145ms；边缘 RTT 仅 "
    "1.3–2.1ms，开销在于通往加速器的主路径而非最后一跳。从中国大陆访问应按首 token 约 300–500ms 预估，"
    "并配一条稳定的跨境代理；在这个延迟下，1,048,576 的上下文长度实际上不可用。有两点合规问题比延迟更关键："
    "服务条款要求客户遵守美国、欧盟、英国、联合国与澳大利亚的出口管制和制裁法规，且 Model APIs 仅支持美元预付费、"
    "不提供人民币结算。若任一条构成阻碍，专属端点是出路——Enterprise 可按合同约定自定义区域部署、VPC 或"
    "本地化部署，BYOG 则让你在自有司法辖区内的自有 GPU 上跑同一套推理栈。"
)


def main():
    raw = open(PROVIDERS, "rb").read()
    data = json.loads(raw)
    assert json.dumps(data, indent=2, ensure_ascii=False).encode() == raw, "round-trip mismatch"

    before = [json.dumps(p, ensure_ascii=False, sort_keys=True) for p in data]
    hits = [p for p in data if p.get("id") == TARGET]
    assert len(hits) == 1
    rs = hits[0]["reviewSections"]
    assert len(rs) == 4

    rs[2]["text"] = CORE_EN
    rs[2]["textZh"] = CORE_ZH
    rs[3]["text"] = CHINA_EN
    rs[3]["textZh"] = CHINA_ZH

    diff_idx = [
        i for i, p in enumerate(data)
        if json.dumps(p, ensure_ascii=False, sort_keys=True) != before[i]
    ]
    assert diff_idx == [70], f"changed indices {diff_idx}"
    assert data[70].get("id") == TARGET

    out = json.dumps(data, indent=2, ensure_ascii=False).encode()
    open(PROVIDERS, "wb").write(out)

    reloaded = json.loads(open(PROVIDERS, "rb").read())
    r = [p for p in reloaded if p["id"] == TARGET][0]["reviewSections"]
    print("core EN words:", len(r[2]["text"].split()), "| ZH chars:", len(r[2]["textZh"]))
    print("china EN words:", len(r[3]["text"].split()), "| ZH chars:", len(r[3]["textZh"]))
    print("file size:", len(out))


if __name__ == "__main__":
    main()
