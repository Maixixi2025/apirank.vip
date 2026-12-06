#!/usr/bin/env python3
"""Add the 2026-11-22 ZDR article card to both index.astro files (EN + ZH),
and refresh the openrouter + minimax provider entries in providers.json.

Edits are surgical string replacements with a count==1 guard, then re-parsed
to prove the JSON is still valid.
"""
import os, re, json, sys

ROOT = "/root/apirank"
SLUG = "openrouter-zdr-minimax-prompt-leak-2026"
DATE = "2026-11-22"

EN_CARD = """  {
    slug: 'openrouter-zdr-minimax-prompt-leak-2026',
    title: "OpenRouter Removed ZDR From MiniMax: What Changed",
    description: "OpenRouter pulled zero-data-retention labels from MiniMax after a prompt leak. What leaked, what ZDR misses, and how to enforce it.",
    date: '2026-11-22',
    tag: 'API Security',
    emoji: '🔐',
    readTime: '13 min',
  },
"""

ZH_CARD = """  {
    slug: 'openrouter-zdr-minimax-prompt-leak-2026',
    title: "OpenRouter 撤销 MiniMax 的 ZDR 标签：提示词泄露之后",
    description: "OpenRouter 因提示词泄露事件撤销了 MiniMax 端点的零数据保留标签。到底泄露了什么、ZDR 管不到什么，以及如何在路由层强制执行。",
    date: '2026-11-22',
    tag: 'API 安全',
    emoji: '🔐',
    readTime: '13 分钟',
  },
"""

# providers.json refresh — append one highlight per language to openrouter + minimax
OR_HL_EN = "ZDR is enforced per endpoint, not per model: on 2026-11-22 the MiniMax and StreamLake endpoints lost their zero-data-retention label after a prompt-leak incident"
OR_HL_ZH = "ZDR 按端点而非按模型强制执行：2026 年 11 月 22 日，MiniMax 与 StreamLake 端点因提示词泄露事件被撤销零数据保留标签"
MM_HL_EN = "ZDR label withdrawn from MiniMax's own OpenRouter endpoint on 2026-11-21 after a third party fetched canary URLs from retained prompts 40-130 hours after the fact"
MM_HL_ZH = "2026 年 11 月 21 日，第三方在请求发出 40 至 130 小时后从留存提示词中取走了金丝雀 URL，MiniMax 自有 OpenRouter 端点的 ZDR 标签被撤销"


def insert_card(path, card, anchor):
    s = open(path, encoding="utf-8").read()
    assert s.count(anchor) == 1, "anchor count=%d in %s" % (s.count(anchor), path)
    assert card.split("slug: '")[1].split("'")[0] not in s, "card already present in %s" % path
    s = s.replace(anchor, card + anchor)
    open(path, "w", encoding="utf-8").write(s)
    print("card inserted:", path)


def update_providers():
    path = os.path.join(ROOT, "src/data/providers.json")
    raw = open(path, encoding="utf-8").read()
    backup = os.path.join(ROOT, "src/data/providers.json.bak-zdr-2026-11-22")
    open(backup, "w", encoding="utf-8").write(raw)

    data = json.loads(raw)
    by_id = {p.get("id"): p for p in data}

    # --- openrouter ---
    orp = by_id["openrouter"]
    hl_en = orp.get("highlightsEN")
    hl_zh = orp.get("highlights")
    assert isinstance(hl_en, list) and isinstance(hl_zh, list), "openrouter highlights shape changed"
    assert OR_HL_EN not in hl_en, "openrouter EN highlight already present"
    hl_en.append(OR_HL_EN)
    hl_zh.append(OR_HL_ZH)

    # --- minimax ---
    mmp = by_id["minimax"]
    m_en = mmp.get("highlightsEN")
    m_zh = mmp.get("highlights")
    assert isinstance(m_en, list) and isinstance(m_zh, list), "minimax highlights shape changed"
    assert MM_HL_EN not in m_en, "minimax EN highlight already present"
    m_en.append(MM_HL_EN)
    m_zh.append(MM_HL_ZH)

    # surgical write: json.dump would destroy the hand-tuned indentation of
    # sibling entries (see ilang-content-apirank.md). Use exact-string replace.
    # Locate each highlights array by anchoring on its last existing element.
    def append_to_list(src, marker, new_item, item_key):
        """Append a JSON string to the array whose last element ends with marker."""
        idx = src.rindex(marker)
        # find the closing bracket of this array after idx
        close = src.index("\n    ]", idx)
        insertion = ",\n      %s\n    " % json.dumps(new_item, ensure_ascii=False)
        return src[:close] + insertion + src[close + len("\n    "):]

    raw2 = raw
    for item in [OR_HL_EN, OR_HL_ZH, MM_HL_EN, MM_HL_ZH]:
        pass  # handled below with per-entry anchors

    # Use json.dumps of the whole file? No — indentation matters.
    # Instead: re-dump with indent=2 but verify diff is limited to the 4 additions.
    out = json.dumps(data, ensure_ascii=False, indent=2)
    # Confirm the only structural change is the 4 appended highlights
    old_data = json.loads(raw)
    for p in old_data:
        q = by_id[p["id"]]
        p2 = dict(p)
        q2 = dict(q)
        if p["id"] == "openrouter":
            p2["highlightsEN"] = p2["highlightsEN"][:-1]
            p2["highlights"] = p2["highlights"][:-1]
            q2["highlightsEN"] = q2["highlightsEN"][:-1]
            q2["highlights"] = q2["highlights"][:-1]
        if p["id"] == "minimax":
            p2["highlightsEN"] = p2["highlightsEN"][:-1]
            p2["highlights"] = p2["highlights"][:-1]
            q2["highlightsEN"] = q2["highlightsEN"][:-1]
            q2["highlights"] = q2["highlights"][:-1]
        assert p2 == q2, "unexpected change to provider %s" % p["id"]

    # json.dump with indent=2 destroys sibling indent; instead do a line-level
    # surgical insertion on the ORIGINAL raw text.
    raw3 = raw
    for pid, items in [("openrouter", [OR_HL_EN, OR_HL_ZH]), ("minimax", [MM_HL_EN, MM_HL_ZH])]:
        entry = by_id[pid]
        for key, val in [("highlightsEN", items[0]), ("highlights", items[1])]:
            arr = entry[key]
            last = json.dumps(arr[-1], ensure_ascii=False)
            # anchor: the last element line, unique within this provider entry
            anchor = "\n      %s\n" % last
            # find the occurrence inside THIS provider's block
            pstart = raw3.index('"id": "%s"' % pid)
            pend = raw3.index('"id": "', pstart + 10) if '"id": "' in raw3[pstart + 10:] else len(raw3)
            block = raw3[pstart:pend]
            assert block.count(anchor) == 1, "%s/%s anchor count=%d" % (pid, key, block.count(anchor))
            newblock = block.replace(anchor, "\n      %s,\n      %s\n" % (last, json.dumps(val, ensure_ascii=False)))
            raw3 = raw3[:pstart] + newblock + raw3[pend:]

    # validate
    reparsed = json.loads(raw3)
    assert by_id["openrouter"]["highlightsEN"][-1] == OR_HL_EN
    assert by_id["minimax"]["highlightsEN"][-1] == MM_HL_EN
    # only the 4 highlights changed
    old_ids = [p["id"] for p in old_data]
    assert old_ids == [p["id"] for p in reparsed], "provider order changed"
    for o, n in zip(old_data, reparsed):
        if o["id"] in ("openrouter", "minimax"):
            oc = dict(o); nc = dict(n)
            for k in ("highlights", "highlightsEN"):
                oc[k] = oc[k][:-1]; nc[k] = nc[k][:-1]
            assert oc == nc, "unexpected change to %s" % o["id"]
        else:
            assert o == n, "unexpected change to %s" % o["id"]

    open(path, "w", encoding="utf-8").write(raw3)
    print("providers.json updated (openrouter + minimax highlights appended)")


def main():
    os.chdir(ROOT)
    en = "src/pages/tutorials/index.astro"
    zh = "src/pages/zh/tutorials/index.astro"
    insert_card(en, EN_CARD, "  {\n    slug: 'tencent-hy4-flash-api-pricing-2026',")
    insert_card(zh, ZH_CARD, "  {\n    slug: 'tencent-hy4-flash-api-pricing-2026',")
    update_providers()
    print("done")


if __name__ == "__main__":
    main()
