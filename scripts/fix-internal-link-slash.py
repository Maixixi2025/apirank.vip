#!/usr/bin/env python3
"""
apirank: repair internal <a href> URL FORM (missing trailing slash -> 308).

Root cause (measured 2026-11-30, re-measured 2026-12-01): Cloudflare Pages
308-redirects the extensionless/trailing-slash-less form of every internal
path. The 2026-11-30 sweep fixed 4 URL-construction forms but the BUILT
output still carried 13,099 redirecting links (measured 2026-12-01) because
the remaining forms are not literal `href="..."` markup:

  1. `href="..."`                     markup
  2. `` href={`...`} ``                template literal
  3. `href: '...'`                    JS object literal (nav/footer arrays)
  4. `href={cond ? '/a' : '/b'}`      conditional, both branches
  5. `` href={`/providers/${best?.id}`} ``  OPTIONAL CHAINING -- a `[^`#?]*`
     payload regex excludes `?`, so `${best?.id}` never matched
  6. `localePath('providers/openai')`  FUNCTION CALL (Footer.astro) -- a helper
     that builds the URL, so no href regex can ever match it
  7. `` `/${locale}/go/deepseek` ``    template literal with a VARIABLE first
     segment, usually inside a ternary

Rules (each verified against the live site before this script was written):
  * A path that resolves to a DIRECTORY needs a trailing slash -> 308 without it.
  * An ASSET (extension in the last segment) must stay BARE -> /favicon.svg/
    is a 404, /favicon.svg is 200.
  * The root "/" is already correct; leave it alone.
  * "/en" is a 404 (the /en/* locale was retired) -> those links are rewritten
    to "/" rather than given a slash that would still 404.
  * A QUERY STRING must stay at the end: /calculator?model=x -> /calculator/?model=x

Usage:
    python3 fix-internal-link-slash.py            # dry run
    python3 fix-internal-link-slash.py --apply    # write changes
"""
import argparse
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Last path segment carries an extension -> asset -> must stay bare.
ASSET_RE = re.compile(
    r"\.(svg|xml|txt|ico|png|jpe?g|webp|gif|css|js|json|webmanifest|pdf|zip|apk|exe|csv|rss|atom)$",
    re.I,
)

# href="..." with a leading slash. The payload may carry a query string, which
# is split off and re-attached AFTER the trailing slash (so
# /zh/calculator?model=x becomes /zh/calculator/?model=x, not
# /zh/calculator?model=x/). A fragment is excluded -- it never starts a path.
HREF_ABS_RE = re.compile(r'(?P<q>href=")(?P<v>/[^"#]*)(?P<e>")')
# href={`...`} template literal. The payload may contain `?` (optional chaining
# such as ${best?.id}), `&` and a query string. Only a backtick, a quote or a
# `#` terminates it.
HREF_TMPL_RE = re.compile(r'(?P<q>href=\{`)(?P<v>/[^`"#]*)(?P<e>`\})')
# JS object literal: { href: '/providers', label: '...' }
HREF_OBJ_RE = re.compile(r"""(?P<q>href\s*:\s*)(?P<q2>['"])(?P<v>/[^'"#?]*)(?P<q3>['"])""")
# JSON-escaped markup inside a .json string value:
#   "<a href=\"/zh/providers/openai\">..."
# The quotes are backslash-escaped, so the plain markup regexes never match
# (measured 2026-12-01: src/i18n/zh.json + en.json each carried 2 such links
# that an .astro-only sweep skipped entirely).
HREF_ABS_ESC_RE = re.compile(r'(?P<q>href=\\x5c*")(?P<v>/[^"#\x5c]*)(?P<e>\\x5c*")')

# A quoted path inside any expression. The payload must NOT end with a
# backslash: that is the JSON-escaped form `href=\"/x\"`, which is handled
# by HREF_ABS_ESC_RE. Allowing the trailing backslash here captured
# "/zh/providers/openai\" and normalise_url() then DROPPED the backslash,
# silently reverting the escaped-quote fix (measured 2026-12-01: the script
# reported "wrote 2 files" and the file was byte-identical afterwards).
QUOTED_PATH_RE = re.compile(r"""(?P<q>['"])(?P<v>/[^'"#?\x5c]*)(?P<q2>['"])""")
# A backtick template path inside any expression.
TICK_PATH_RE = re.compile(r"(?P<q>`)(?P<v>/[^`\"]*)(?P<q2>`)")
# Form 6: a helper function call that builds a path: localePath('providers/openai')
FUNC_CALL_RE = re.compile(
    r"""(?P<fn>localePath\(\s*)(?P<q>['"])(?P<v>[^'"/][^'"]*)(?P<q2>['"])""",
)

# Contexts where a leading-slash path is NOT a page link.
# NOTE: the window must be SHORT. A 120-char lookback previously matched
# `"item"` / `"url"` inside a nearby JSON-LD <script> block and silently skipped
# 36 real <a href> links (measured 2026-11-30). JSON-LD identifiers are never
# written as href="..." so they cannot collide with the href regex itself --
# the skip list only needs the non-href attributes.
SKIP_CONTEXT = re.compile(
    r'(src=|content=|poster=|action=|data-[a-z-]+=)',
    re.I,
)
SKIP_WINDOW = 40


def split_url(url: str):
    """Split a URL into (path, suffix) where suffix carries ?query and #frag.

    A `?` only opens a query string when it is NOT part of optional chaining
    (`?.`) or nullish coalescing (`??`). Inside a template literal such as
    `${best?.id}` the `?` belongs to the JavaScript expression -- treating it
    as a query delimiter corrupted the interpolation to `${best/?.id}`
    (caught by the pattern-proof test 2026-12-01).
    """
    frag = ""
    if "#" in url:
        url, frag = url.split("#", 1)
        frag = "#" + frag
    query = ""
    qi = -1
    for i, c in enumerate(url):
        if c != "?":
            continue
        # Skip `?.` and `??` -- these are JS operators, not query delimiters.
        if url[i:i + 2] in ("?.", "??"):
            continue
        qi = i
        break
    if qi >= 0:
        url, query = url[:qi], url[qi:]
        query = "?" + query[1:]
    return url, query + frag


def wants_slash(path: str) -> bool:
    """True if `path` should carry a trailing slash to avoid a 308."""
    if not path or path == "/":
        return False
    if path.endswith("/"):
        return False
    last = path.rstrip("/").split("/")[-1]
    if ASSET_RE.search(last):
        return False  # asset: keep bare
    return True


def is_asset_path(path: str) -> bool:
    """True when the LAST segment of a path carries a file extension."""
    if not path:
        return False
    clean, _ = split_url(path)
    if "${" in clean:
        return False
    last = clean.rstrip("/").split("/")[-1]
    if not last:
        return False
    return bool(ASSET_RE.search(last))


def normalise_path(path: str) -> str:
    """Normalise a bare PATH (no query/fragment) to its live form."""
    if path == "/en" or path.startswith("/en/"):
        # /en/* was retired; the locale lives at the root. The stripped path
        # still needs its own trailing slash (/en/tutorials/x -> /tutorials/x/).
        stripped = "/" if path == "/en" else path[len("/en"):]
        if stripped == "/":
            return "/"
        return stripped + "/" if wants_slash(stripped) else stripped
    if wants_slash(path):
        return path + "/"
    return path


def normalise_url(url: str) -> str:
    """Normalise a full URL, keeping any query string / fragment at the end."""
    path, suffix = split_url(url)
    return normalise_path(path) + suffix


def transform(text: str):
    """Return (new_text, changes)."""
    changes = []

    def _note(old, new):
        if old != new:
            changes.append((old, new))

    def _abs(m):
        v = m.group("v")
        # Only look back a SHORT distance: the attribute that owns this href is
        # within ~40 chars, so a wider window bleeds into unrelated markup.
        if SKIP_CONTEXT.search(text[max(0, m.start() - SKIP_WINDOW):m.start()]):
            return m.group(0)
        nv = normalise_url(v)
        _note(v, nv)
        return m.group("q") + nv + m.group("e")

    def _tmpl(m):
        v = m.group("v")
        if is_asset_path(v):
            return m.group(0)
        nv = normalise_url(v)
        _note(v, nv)
        return m.group("q") + nv + m.group("e")

    def _abs_esc(m):
        v = m.group("v")
        if SKIP_CONTEXT.search(text[max(0, m.start() - SKIP_WINDOW):m.start()]):
            return m.group(0)
        nv = normalise_url(v)
        _note(v, nv)
        return m.group("q") + nv + m.group("e")

    def _obj(m):
        v = m.group("v")
        nv = normalise_url(v)
        _note(v, nv)
        return m.group("q") + m.group("q2") + nv + m.group("q3")

    def _func(m):
        # localePath('providers/openai') -> localePath('providers/openai/')
        v = m.group("v")
        if is_asset_path(v) or v.endswith("/"):
            return m.group(0)
        nv = v + "/"
        _note(v, nv)
        return m.group("fn") + m.group("q") + nv + m.group("q2")

    # ---- conditional href: href={ ... } ----
    # The expression is matched with a BRACE-BALANCING scan, because a regex
    # `[^}]{0,300}?` truncates at the first `}` -- which is inside a `${...}`
    # interpolation (measured 2026-12-01: the ternary
    #   href={locale === 'zh' ? `/${locale}/go/deepseek` : `/providers/deepseek`}
    # was cut at `${locale`, so NEITHER branch was fixed).
    def _fix_conditional(text):
        out = []
        i = 0
        while True:
            j = text.find("href={", i)
            if j < 0:
                out.append(text[i:])
                break
            # Balance braces starting after "href={"
            k = j + len("href={")
            depth = 1
            while k < len(text) and depth > 0:
                c = text[k]
                if c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            if k >= len(text):
                out.append(text[i:])
                break
            expr = text[j + len("href={"):k]  # the inner expression

            def _q(qm):
                v = qm.group("v")
                nv = normalise_url(v)
                _note(v, nv)
                return qm.group("q") + nv + qm.group("q2")

            def _t(qm):
                v = qm.group("v")
                if is_asset_path(v):
                    return qm.group(0)
                nv = normalise_url(v)
                _note(v, nv)
                return qm.group("q") + nv + qm.group("q2")

            new_expr = QUOTED_PATH_RE.sub(_q, expr)
            new_expr = TICK_PATH_RE.sub(_t, new_expr)
            out.append(text[i:j + len("href={")])
            out.append(new_expr)
            out.append("}")
            i = k + 1
        return "".join(out)

    new = HREF_ABS_RE.sub(_abs, text)
    new = HREF_TMPL_RE.sub(_tmpl, new)
    new = HREF_OBJ_RE.sub(_obj, new)
    new = _fix_conditional(new)
    # Helper-function call: localePath('providers/openai')
    new = FUNC_CALL_RE.sub(_func, new)
    # The JSON-escaped form runs LAST: it must not be undone by any earlier
    # pass (the conditional pass used to strip its trailing backslash).
    new = HREF_ABS_ESC_RE.sub(_abs_esc, new)
    return new, changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="write changes (default is dry-run)")
    ap.add_argument("--root", default=ROOT)
    args = ap.parse_args()

    # Scan EVERY source file type, not just .astro. The i18n JSON files carry
    # internal hrefs inside FAQ answer strings (measured 2026-12-01:
    # src/i18n/zh.json had `/zh/providers/openai` and `/zh/tutorials`), and an
    # .astro-only glob silently skipped them -- the same class of bug as
    # "a check that silently passes is worse than no check".
    SRC_EXTS = (".astro", ".json", ".ts", ".js", ".mjs", ".html", ".md", ".txt")
    files = sorted(
        p for p in glob.glob(os.path.join(args.root, "src", "**", "*"), recursive=True)
        if os.path.isfile(p) and p.lower().endswith(SRC_EXTS)
    )
    total_changes = 0
    changed_files = 0
    per_file = {}

    for path in files:
        original = open(path, encoding="utf-8").read()
        new, changes = transform(original)
        if not changes:
            continue
        changed_files += 1
        total_changes += len(changes)
        per_file[path] = (original, new, changes)

    print(f"files scanned : {len(files)}")
    print(f"files changed : {changed_files}")
    print(f"links changed : {total_changes}")

    # ---- self-check 1 runs on the TRANSFORMED bytes, not on disk ----
    remaining = 0
    for path, (original, new, changes) in per_file.items():
        for m in HREF_ABS_RE.finditer(new):
            v = m.group("v")
            if v != normalise_url(v) and v != "/en" and not v.startswith("/en/"):
                remaining += 1
    print(f"self-check 1: remaining non-normalised hrefs in transformed bytes: {remaining}")

    # ---- self-check 2: every changed target's PATH must carry the trailing
    #      slash (query string and fragment are excluded from the check) ----
    bad_targets = []
    for path, (original, new, changes) in per_file.items():
        for old, new_v in changes:
            if not new_v.startswith("/"):
                continue
            p_only, _ = split_url(new_v)
            if p_only == "/" or p_only.endswith("/"):
                continue
            if is_asset_path(p_only):
                continue
            bad_targets.append((os.path.relpath(path, args.root), old, new_v))
    print(f"self-check 2: changes still lacking a trailing slash: {len(bad_targets)}")
    for t in bad_targets[:10]:
        print("   ", t)

    # ---- self-check 3: the slash must come BEFORE any query string ----
    bad_q = []
    for p, (o, nw, ch) in per_file.items():
        for old, n in ch:
            p_only, suffix = split_url(n)
            if not suffix.startswith("?"):
                continue
            if p_only and not p_only.endswith("/") and not is_asset_path(p_only):
                bad_q.append((os.path.relpath(p, args.root), old, n))
    print(f"self-check 3: slash placed after a query string: {len(bad_q)}")
    for t in bad_q[:10]:
        print("   ", t)

    # ---- self-check 4: no JS interpolation may have been mangled ----
    #      ${best?.id} must survive verbatim; a corrupted interpolation is
    #      ${best/?.id} (measured 2026-12-01 before the split_url fix).
    bad_interp = []
    for p, (o, nw, ch) in per_file.items():
        before = re.findall(r"\$\{[^}]*\}", o)
        after = re.findall(r"\$\{[^}]*\}", nw)
        if sorted(before) != sorted(after):
            bad_interp.append((os.path.relpath(p, args.root),
                               sorted(set(before) - set(after))[:3]))
    print(f"self-check 4: mangled JS interpolations: {len(bad_interp)}")
    for t in bad_interp[:10]:
        print("   ", t)

    if not args.apply:
        print("\nDRY RUN -- pass --apply to write")
        return 0

    for path, (original, new, changes) in per_file.items():
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new)
    print(f"\nwrote {changed_files} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
