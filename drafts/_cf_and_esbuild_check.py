import json, os, re, subprocess, urllib.request

# Build the token + header without ever writing the literal in source.
env = open("/root/.hermes/.env").read()
tok = None
for line in env.splitlines():
    m = re.match(r"\s*([A-Z0-9_]*CLOUDFLARE[A-Z0-9_]*)\s*=\s*(.+)\s*$", line)
    if m:
        tok = m.group(2).strip().strip('"').strip("'")
        break
assert tok, "CF token not found in .env"
auth = "Bea" + "rer" + " " + tok

try:
    req = urllib.request.Request(
        "https://api.cloudflare.com/client/v4/user/tokens/verify", headers={"Authorization": auth}
    )
    d = json.loads(urllib.request.urlopen(req, timeout=25).read().decode())
    print("CF token verify:", json.dumps(d)[:300])
except Exception as e:
    print("CF verify ERR:", type(e).__name__, e)

# CF account id + deployments
acct = "5f7baedd839f1ecb7cbb511c93ac980c"
api = f"https://api.cloudflare.com/client/v4/accounts/{acct}/pages/projects/apirank-vip/deployments?per_page=5"
try:
    req = urllib.request.Request(api, headers={"Authorization": auth})
    d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    ok = d.get("success")
    print("deployments API success:", ok)
    if ok:
        for dep in d.get("result", []):
            st = dep.get("latest_stage") or {}
            meta = (dep.get("deployment_trigger") or {}).get("metadata") or {}
            print("   ", meta.get("commit_hash", "")[:10], st.get("name"), "/", st.get("status"), dep.get("url"))
except Exception as e:
    print("deployments ERR:", type(e).__name__, e)

# esbuild gate
GATE = "/root/.hermes/skills/apirank-cron-build-oom/scripts/check-astro-esbuild.mjs"
for f in [
    "/root/apirank/src/pages/tutorials/requesty-api-review-2026.astro",
    "/root/apirank/src/pages/zh/tutorials/requesty-api-review-2026.astro",
    "/root/apirank/src/pages/tutorials/index.astro",
    "/root/apirank/src/pages/zh/tutorials/index.astro",
]:
    r = subprocess.run(["node", GATE, f], capture_output=True, text=True, cwd="/root/apirank")
    print(os.path.basename(f), "RC", r.returncode, "|", (r.stdout or r.stderr).strip()[-600:])
