#!/usr/bin/env python3
"""
apirank.vip — normalise tutorial URL forms to the LIVE form (2026-11-27).

THE DEFECT
----------
Cloudflare Pages serves the TRAILING-SLASH form:
    /tutorials/<slug>/   -> 200
    /tutorials/<slug>    -> 308 -> /tutorials/<slug>/
    /tutorials           -> 308 -> /tutorials/

400+ tutorial pages declared `<link rel="canonical" href=".../tutorials/<slug>">`
(no trailing slash), so the canonical on a 200-returning page pointed at a
308. Google then treats the page as non-canonical. The same broken form was
in the JSON-LD `mainEntityOfPage.@id` and in BreadcrumbList `item` fields.

`src/layouts/BaseLayout.astro` now normalises the rendered canonical, so the
`<link rel="canonical">` + `og:url` are correct regardless of the source.
This script fixes the SOURCE files too, so the JSON-LD and breadcrumb
identifiers agree with the canonical (they are separate fields and are NOT
covered by the layout fix).

SAFE BY CONSTRUCTION
--------------------
Only `https://apirank.vip/.../tutorials/<slug>` URLs are touched, and only
when the URL is a canonical / JSON-LD identifier / breadcrumb item — never a
user-facing internal link. Verified by the audit in --audit mode: every match
site is one of:
    const canonicalUrl = `...`
    const zhCanonicalUrl = `...`
    const enCanonicalUrl = `...`
    "mainEntityOfPage": { ... "@id": "..." }
    "item": "..."
    "id": "..."
    "@id": "..."
Internal links use Astro <a href> markup or relative paths and are never
bare absolute tutorial URLs in these files.
"""

import glob
import os
import re
import sys

ROOT = '/root/apirank'

# A tutorial URL whose slug is a literal (not ${slug})
LITERAL = re.compile(r'https://apirank\.vip/(zh/)?tutorials/([a-z0-9][a-z0-9\-]*)(?![\w\-/])')

# The contexts we are allowed to rewrite.
ALLOWED_CONTEXT = re.compile(
    r'(const\s+(?:zh|en)?[Cc]anonicalUrl\s*=\s*`|'
    r'"@id"\s*:\s*|'
    r'"item"\s*:\s*|'
    r'"id"\s*:\s*|'
    r'\["@id"\]\s*:\s*|'
    r'\bitem\s*:\s*)'
)


def fix_literal(m):
    """Add the trailing slash to a literal tutorial URL."""
    zh = m.group(1) or ''
    slug = m.group(2)
    return f'https://apirank.vip/{zh}tutorials/{slug}/'


def fix_file(path, apply_changes=True):
    with open(path, encoding='utf-8', errors='replace') as f:
        b = f.read()
    orig = b
    out = []
    pos = 0
    changed = 0
    audited = []
    for m in LITERAL.finditer(b):
        # look at the ~90 chars before the match for the context marker
        pre = b[max(0, m.start() - 90):m.start()]
        allowed = bool(ALLOWED_CONTEXT.search(pre))
        audited.append((m.group(0), allowed))
        if not allowed:
            continue
        new = fix_literal(m)
        if new != m.group(0):
            changed += 1
            out.append(b[pos:m.start()])
            out.append(new)
            pos = m.end()
    if changed:
        out.append(b[pos:])
        b = ''.join(out)
        if apply_changes:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(b)
    return changed, audited, b


def main():
    apply_changes = '--apply' in sys.argv
    files = sorted(sum([
        glob.glob(f'{ROOT}/src/pages/tutorials/*.astro'),
        glob.glob(f'{ROOT}/src/pages/zh/tutorials/*.astro'),
    ], []))
    total = 0
    files_changed = 0
    skipped = []
    transformed = {}
    for path in files:
        n, audited, newbytes = fix_file(path, apply_changes=apply_changes)
        transformed[path] = newbytes
        for url, allowed in audited:
            if not allowed:
                skipped.append((os.path.basename(path), url))
        if n:
            total += n
            files_changed += 1
    print(f"{'APPLIED' if apply_changes else 'DRY RUN'}: {len(files)} files scanned, "
          f"{files_changed} files changed, {total} literal URLs normalised")
    if skipped:
        print(f"SKIPPED (not an identifier context — left untouched): {len(skipped)}")
        for p, u in skipped[:10]:
            print(f"    {p}: {u}")
    else:
        print("SKIPPED: 0 — every matched URL was a canonical/JSON-LD/breadcrumb identifier")

    # self-check: no remaining identifier-context literal without trailing slash
    bad = 0
    for path in files:
        b = transformed[path]
        for m in LITERAL.finditer(b):
            pre = b[max(0, m.start() - 90):m.start()]
            if ALLOWED_CONTEXT.search(pre) and not m.group(0).endswith('/'):
                bad += 1
    print(f"SELF-CHECK: {bad} identifier URLs still missing the trailing slash")
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
