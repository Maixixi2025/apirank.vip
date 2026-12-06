#!/usr/bin/env python3
"""Cron runner: executes the apirank update scripts with the Hermes .env injected.

The node scripts read MINIMAX_CN_API_KEY / MINIMAX_CN_BASE_URL from process.env
but never load /root/.hermes/.env themselves, so the LLM fallback silently
no-ops when run from a plain shell. This runner injects them.
"""
import os
import subprocess
import sys
import time


def load_env(path="/root/.hermes/.env"):
    env = {}
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def build_env():
    env = os.environ.copy()
    src = load_env()
    for key in ("MINIMAX_CN_API_KEY", "MINIMAX_API_KEY"):
        if src.get(key):
            env[key] = src[key]
    # The default in scripts/lib/llm_extract.cjs is https://minimaxi.com/anthropic
    # which is missing the "api." subdomain and 404s.
    env["MINIMAX_CN_BASE_URL"] = "https://api.minimaxi.com/anthropic"
    env["MINIMAX_CN_MODEL"] = os.environ.get("MINIMAX_CN_MODEL", "MiniMax-M3")
    return env


def main():
    script = sys.argv[1]
    extra = sys.argv[2:]
    log_path = os.environ.get("CRON_LOG", "/tmp/apirank-cron-run.log")
    env = build_env()
    t0 = time.time()
    with open(log_path, "ab") as log:
        log.write(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} "
                  f"node {script} {' '.join(extra)} =====\n".encode())
        log.flush()
        proc = subprocess.Popen(
            ["node", script] + extra,
            cwd="/root/apirank", env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        for line in iter(proc.stdout.readline, b""):
            log.write(line)
            log.flush()
        proc.wait()
        log.write(f"===== exit={proc.returncode} elapsed={time.time()-t0:.1f}s =====\n".encode())
        log.flush()
    print(f"exit={proc.returncode} elapsed={time.time()-t0:.1f}s log={log_path}")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
