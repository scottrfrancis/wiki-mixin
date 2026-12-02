#!/usr/bin/env python3
"""okf-lint — conformance + secrets gate for an OKF-S v0.2 bundle (OKF v0.1 + Scott profile).

Dependency-free (no PyYAML) so it runs anywhere Python 3 exists. Lints a single bundle or a
federation of bundles (each bundle is a dir with a root index.md carrying `okf_version`).

Over OKF v0.1 this profile ADDS, as hard checks:
  - `type` must be in the vocabulary (not merely present),
  - `visibility` required and in {public, family, private, sensitive},
  - `domain` required (non-empty, not a whole-value `<placeholder>`; value is open-ended —
    client:<name> etc.),
kept from v0.1:
  - SECRETS GATE (hard fail) — no token-shaped secret values,
  - reserved files: index.md is a bundle root iff it has `okf_version`; an index.md with other
    frontmatter (no okf_version) is illegal; log.md is reserved,
  - link audit (warning only).
Frontmatter values are read as scalars: surrounding quotes and a trailing YAML ` # comment` are
stripped, so a template-shaped `visibility: private   # public | private` reads as `private`.
A `#` inside a quoted value belongs to the value.
Meta files (README/AGENTS/CLAUDE/CONTRIBUTING/ESTABLISH, tags.md, HARVEST-*, lint-report-*) and
the tooling/.okf/.git/raw/schema trees are not concepts and are skipped.

Usage:  python3 okf-lint.py [bundle_dir]   Exit: 0 = clean; 1 = secrets or non-conformant.
"""
import os, re, sys
from typing import Optional

RESERVED = {"index.md", "log.md"}
IGNORE_BASENAMES = {"README.md", "AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md", "ESTABLISH.md", "tags.md"}
IGNORE_PREFIXES = ("HARVEST", "lint-report-")
SKIP_DIRS = {".git", ".okf", "tooling", "node_modules", "raw", "_staging", "dist", "schema"}

TYPE_VOCAB = {
    "orientation", "system", "network", "application", "integration", "dataflow", "risk",
    "runbook", "credential-pointer", "contact", "location", "reference", "decision", "profile",
    # OKF-S v0.2 multi-domain additions:
    "service", "record", "note", "asset", "bundle-ref", "encounter",
    # Karpathy-wiki (G3) entity types accepted for federation re-flow
    # (`person`≈`contact`: prefer `contact` for ops bundles, `person` for wiki):
    "person", "meeting", "topic", "project",
}
VISIBILITY = {"public", "family", "private", "sensitive"}

PLACEHOLDER = re.compile(r"NEVER|<[^>]+>|x{4,}|\.\.\.|REDACTED|placeholder", re.I)
SECRET_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("JWT / HA long-lived token", re.compile(r"eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("AWS access key id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("bearer token", re.compile(r"Bearer\s+[A-Za-z0-9._\-]{20,}")),
    ("inline secret assignment", re.compile(
        r"(?i)\b(token|secret|api[_-]?key|password|passwd|client[_-]?secret)\b\s*[:=]\s*[\"']?([A-Za-z0-9._\-/+]{16,})[\"']?")),
]
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
INLINE_COMMENT = re.compile(r"\s+#.*$")
QUOTED = re.compile(r"""^(["'])(.*?)\1(?:\s+#.*)?$""")
UNFILLED = re.compile(r"^<[^>]*>$")


def frontmatter(text):
    if not text.startswith("---"):
        return False, text, ""
    end = text.find("\n---", 3)
    if end == -1:
        return False, text, ""
    return True, text[end + 4:], text[3:end].strip("\n")


def fm_get(fm: str, key: str) -> Optional[str]:
    """Return the scalar value of `key`, without quotes or a trailing YAML ` # comment`.

    A `#` inside a quoted value belongs to the value.
    """
    m = re.search(rf"(?m)^{re.escape(key)}:[ \t]*(.*?)\s*$", fm)
    if not m:
        return None
    raw = m.group(1)
    quoted = QUOTED.match(raw)
    if quoted:
        return quoted.group(2).strip() or None
    return INLINE_COMMENT.sub("", raw).strip().strip("\"'") or None


def scan_secrets(rel, text, fails):
    for line in text.splitlines():
        for label, pat in SECRET_PATTERNS:
            if pat.search(line) and not PLACEHOLDER.search(line):
                fails.append(f"SECRET [{label}] in {rel}: {line.strip()[:80]}")


def is_ignored(rel):
    base = os.path.basename(rel)
    if base in IGNORE_BASENAMES or base.startswith(IGNORE_PREFIXES):
        return True
    return any(part in SKIP_DIRS for part in rel.split(os.sep))


def lint_bundle(root):
    """Return (ok, {'secrets':[], 'conformance':[], 'warnings':[]}, n_files)."""
    conformance, secrets, warnings = [], [], []
    all_md = set()
    for dirpath, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for n in names:
            if n.endswith(".md"):
                all_md.add(os.path.relpath(os.path.join(dirpath, n), root))

    linted = 0
    for rel in sorted(all_md):
        if is_ignored(rel):
            continue
        linted += 1
        text = open(os.path.join(root, rel), encoding="utf-8").read()
        base = os.path.basename(rel)
        has_fm, body, fm = frontmatter(text)
        scan_secrets(rel, text, secrets)

        if base in RESERVED:
            if base == "index.md" and has_fm and not fm_get(fm, "okf_version"):
                conformance.append(f"{rel}: index.md has frontmatter but no okf_version "
                                   f"(a bundle-root index needs okf_version; a nav index needs none)")
        else:
            if not has_fm:
                conformance.append(f"{rel}: missing YAML frontmatter")
                continue
            t = fm_get(fm, "type")
            if not t:
                conformance.append(f"{rel}: frontmatter missing non-empty `type`")
            elif t not in TYPE_VOCAB:
                conformance.append(f"{rel}: `type: {t}` not in vocab (add to TYPE_VOCAB or fix)")
            vis = fm_get(fm, "visibility")
            if not vis:
                conformance.append(f"{rel}: missing required `visibility` (public|family|private|sensitive)")
            elif vis not in VISIBILITY:
                conformance.append(f"{rel}: `visibility: {vis}` invalid (public|family|private|sensitive)")
            dom = fm_get(fm, "domain")
            if not dom:
                conformance.append(f"{rel}: missing required `domain`")
            elif UNFILLED.match(dom):
                conformance.append(f"{rel}: `domain: {dom}` is an unfilled template placeholder")

        for target in LINK.findall(body):
            t = target.split("#")[0].strip()
            if not t or t.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (os.path.normpath(t.lstrip("/")) if t.startswith("/")
                        else os.path.normpath(os.path.join(os.path.dirname(rel), t)))
            if resolved.endswith(".md") and resolved not in all_md:
                warnings.append(f"{rel}: broken link -> {target}")

    ok = not secrets and not conformance
    return ok, {"secrets": secrets, "conformance": conformance, "warnings": warnings}, linted


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "home-ops"
    if not os.path.isdir(root):
        print(f"error: bundle dir not found: {root}")
        return 1
    ok, res, n = lint_bundle(root)
    print(f"OKF-S lint: {root}  ({n} concept files)\n")
    for key, header in (("secrets", "SECRETS GATE — FAILED:"),
                        ("conformance", "CONFORMANCE — FAILED:")):
        if res[key]:
            print(header)
            for x in res[key]:
                print("  " + x)
            print()
    if res["warnings"]:
        print(f"WARNINGS ({len(res['warnings'])}) — tolerated by OKF, review anyway:")
        for w in res["warnings"]:
            print("  " + w)
        print()
    print("RESULT:", "PASS ✓" if ok else "FAIL ✗")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
