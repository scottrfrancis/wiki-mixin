#!/usr/bin/env python3
"""TDD suite for okf-lint OKF-S v0.2 (dependency-free; run: python3 test_okf_lint.py).

Exercises the profile hardening over OKF v0.1:
  - `type` must be in the vocabulary (not merely present),
  - `visibility` required and in {public, family, private, sensitive},
  - `domain` required (non-empty),
  - secrets gate preserved,
  - reserved index.md / log.md rules preserved.
Tests invoke the real CLI (subprocess) and assert exit code + reason substrings.
"""
import os, subprocess, sys, tempfile, textwrap

LINT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "okf-lint.py")

def run(files):
    """Write {relpath: content} into a temp bundle, run the linter, return (rc, out)."""
    d = tempfile.mkdtemp(prefix="okf-test-")
    for rel, content in files.items():
        p = os.path.join(d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(textwrap.dedent(content))
    r = subprocess.run([sys.executable, LINT, d], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)

# minimal valid reserved files present in every fixture
INDEX = '---\nokf_version: "0.1"\ntitle: t\ndescription: d\n---\n# i\n'
LOG = "# log\n## 2026-07-01\n- x\n"

def concept(type_="system", vis="private", dom="infra", body="# c\n", extra=""):
    fm = f"type: {type_}\n"
    if vis is not None: fm += f"visibility: {vis}\n"
    if dom is not None: fm += f"domain: {dom}\n"
    fm += extra
    return f"---\n{fm}---\n{body}"

CASES = []
def case(name, files, want_pass, needle=None):
    CASES.append((name, files, want_pass, needle))

# --- PASS cases ---
case("valid concept", {"index.md": INDEX, "log.md": LOG, "c.md": concept()}, True)
case("sensitive is a valid visibility",
     {"index.md": INDEX, "log.md": LOG, "h.md": concept(type_="record", vis="sensitive", dom="health")}, True)
case("placeholder is not a secret",
     {"index.md": INDEX, "log.md": LOG, "c.md": concept(body="token = <YOUR_TOKEN_HERE>\n")}, True)
case("root index needs no type/visibility/domain",
     {"index.md": INDEX, "log.md": LOG}, True)
case("nested bundle-root index.md (okf_version) is allowed",
     {"index.md": INDEX, "log.md": LOG, "sub/index.md": INDEX}, True)
case("meta files (README/AGENTS) are ignored, not concepts",
     {"index.md": INDEX, "log.md": LOG, "README.md": "# readme\n", "AGENTS.md": "# agents\n"}, True)

# --- FAIL cases ---
case("missing type", {"index.md": INDEX, "log.md": LOG,
     "c.md": "---\nvisibility: private\ndomain: infra\n---\n# c\n"}, False, "type")
case("type not in vocabulary",
     {"index.md": INDEX, "log.md": LOG, "c.md": concept(type_="banana")}, False, "vocab")
case("missing visibility",
     {"index.md": INDEX, "log.md": LOG, "c.md": concept(vis=None)}, False, "visibility")
case("invalid visibility value",
     {"index.md": INDEX, "log.md": LOG, "c.md": concept(vis="topsecret")}, False, "visibility")
case("missing domain",
     {"index.md": INDEX, "log.md": LOG, "c.md": concept(dom=None)}, False, "domain")
case("secret leak (AWS key)",
     {"index.md": INDEX, "log.md": LOG, "c.md": concept(body="key AKIA1234567890ABCDEF\n")}, False, "SECRET")
case("non-root index must not have frontmatter",
     {"index.md": INDEX, "log.md": LOG, "sub/index.md": '---\ntype: system\n---\n# x\n'}, False, "index")

# --- wiki-mixin v2.1: template-shaped pages ---
case("GIVEN inline YAML comments WHEN linting THEN values are read without the comment",
     {"index.md": INDEX, "log.md": LOG,
      "c.md": "---\ntype: meeting   # meeting\nvisibility: private   # public | private\n"
              "domain: infra   # bundle domain\n---\n# c\n"}, True)
case("GIVEN an unfilled <placeholder> domain WHEN linting THEN conformance fails",
     {"index.md": INDEX, "log.md": LOG, "c.md": concept(dom="<project-domain>")}, False, "placeholder")
case("GIVEN a saved lint report WHEN linting THEN it is skipped as meta",
     {"index.md": INDEX, "log.md": LOG, "lint-report-2026-11-30.md": "# lint report\n"}, True)
case("GIVEN quoted values with trailing comments WHEN linting THEN quotes and comment are both removed",
     {"index.md": INDEX, "log.md": LOG,
      "c.md": "---\ntype: \"meeting\"  # meeting\nvisibility: 'private'  # public | private\n"
              "domain: \"client:acme\"  # bundle domain\n---\n# c\n"}, True)
case("GIVEN a quoted <placeholder> domain with a trailing comment WHEN linting THEN conformance fails",
     {"index.md": INDEX, "log.md": LOG,
      "c.md": concept(dom='"<project-domain>"  # copy from wiki/index.md')}, False, "placeholder")
case("GIVEN a # inside a quoted value and a trailing comment WHEN linting THEN only the comment is dropped",
     {"index.md": INDEX, "log.md": LOG, "c.md": concept(dom='"<team # 2>"  # note')}, False, "<team # 2>")

def main():
    fails = 0
    for name, files, want_pass, needle in CASES:
        rc, out = run(files)
        got_pass = (rc == 0)
        ok = (got_pass == want_pass) and (needle is None or needle.lower() in out.lower())
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            fails += 1
            print(f"        want_pass={want_pass} got_pass={got_pass} needle={needle!r}")
    print(f"\n{len(CASES)-fails}/{len(CASES)} passed")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
