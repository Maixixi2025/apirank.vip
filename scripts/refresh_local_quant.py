#!/usr/bin/env python3
"""Refresh src/data/local-quant.json from OpenEvals HF Space (weekly).
On failure: keep old data, exit nonzero, print reason. Never invent numbers."""
import json, sys, urllib.request, datetime, pathlib
BASE = "https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard/resolve/main/"
OUT = pathlib.Path(__file__).resolve().parent.parent / "src/data/local-quant.json"
def fetch(name):
    req = urllib.request.Request(BASE + name, headers={"User-Agent": "apirank-refresh"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)
try:
    idx, res = fetch("index.json"), fetch("results.json")
    by = {r["model"]: r for r in res["rows"]}
    rows = []
    for r in idx["rows"]:
        m = by.get(r.get("deepswe_model")) or by.get(r["model"]) or {}
        rows.append({"model": r["model"], "status": r["status"], "index": r["index"],
            "ciLow": r["index_ci_low"], "ciHigh": r["index_ci_high"],
            "deepswe": r["deepswe"], "tb21": r["tb21"], "rank": r["rank"],
            "minVramGb": m.get("min_vram_gb"), "minUnifiedGb": m.get("min_unified_gb"),
            "fileGb": m.get("file_gb"), "engine": m.get("engine"), "quant": m.get("quant"),
            "agentMinutes": m.get("agent_minutes"), "costPerTask": m.get("cost_per_task"),
            "repo": m.get("repo")})
    rows.sort(key=lambda x: -x["index"])
    if len(rows) < 20:
        raise ValueError(f"only {len(rows)} rows, refusing to overwrite")
    meta = {m["label"]: m["value"] for m in idx.get("meta", [])}
    out = {"source": "OpenEvals local-llm-leaderboard (Hugging Face Space)",
           "sourceUrl": "https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard",
           "definition": meta.get("definition"), "updated": meta.get("updated"),
           "fetched": datetime.date.today().isoformat(), "rows": rows}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"OK {len(rows)} rows, updated={out['updated']}")
except Exception as e:
    print(f"REFRESH FAILED, old data kept: {e}", file=sys.stderr)
    sys.exit(1)
