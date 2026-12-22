#!/usr/bin/env python3
"""check-article-layout.py — apirank article centering regression gate (2026-12-22).

Root cause guarded: tutorial template `<article class="prose prose-lg max-w-none">`
direct under <main> (BaseLayout main has no container) + no @tailwindcss/typography
plugin => prose is a dead class, max-w-none cancels width limit => flush-left full width.
Fix lives in src/styles/global.css: `main > article { max-width:56rem; margin auto }`
plus `main > article.max-w-none` override. This gate fails publish if:
  1. global.css centering rule (main > article + max-width + margin auto) is missing, or
  2. a tutorial .astro uses prose/max-w-none article while rule 1 is missing, or
  3. a tutorial .astro has <article> with inline style width:100%/max-width:none.
Usage: python3 check-article-layout.py [root]   (default /root/apirank)
Exit 0 = pass, 1 = regression risk. Run before build/deploy in publish flow.
"""
import glob, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else "/root/apirank"
css_path = os.path.join(root, "src/styles/global.css")
css = open(css_path, encoding="utf-8", errors="ignore").read() if os.path.exists(css_path) else ""
rule = re.search(r"main\s*>\s*article[^{]*\{([^}]*)\}", css)
rule_ok = bool(rule and "max-width" in rule.group(1) and re.search(r"margin[^;]*auto", rule.group(1)))
override_ok = bool(re.search(r"main\s*>\s*article\.max-w-none\s*\{[^}]*max-width", css))

hits, prose_files = [], 0
for pat in ("src/pages/tutorials/*.astro", "src/pages/zh/tutorials/*.astro"):
    for f in glob.glob(os.path.join(root, pat)):
        t = open(f, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r"<article\b[^>]*>", t):
            tag = m.group(0)
            if "prose" in tag or "max-w-none" in tag:
                prose_files += 1
                if not (rule_ok and override_ok):
                    hits.append(f"{f}: prose/max-w-none article but global.css centering rule missing: {tag[:90]}")
            if re.search(r'style="[^"]*(width:\s*100%|max-width:\s*none)', tag):
                hits.append(f"{f}: article inline full-width style: {tag[:90]}")

if not rule_ok:
    hits.append(f"{css_path}: missing 'main > article {{ max-width + margin auto }}' centering rule")
if prose_files and not override_ok:
    hits.append(f"{css_path}: missing 'main > article.max-w-none' max-width override ({prose_files} prose articles rely on it)")

if hits:
    print("LAYOUT GATE FAIL:")
    [print(" -", h) for h in hits[:20]]
    sys.exit(1)
print(f"LAYOUT GATE PASS: centering rule + max-w-none override present, {prose_files} prose articles covered")
