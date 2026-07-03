#!/usr/bin/env python3
"""TDD for okf-scaffold — new-bundle generator (run: python3 test_okf_scaffold.py).

Key property: whatever okf-scaffold emits must PASS okf-lint (the standard is self-consistent).
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCAFFOLD = os.path.join(HERE, "..", "okf-scaffold.py")
LINT = os.path.join(HERE, "..", "okf-lint.py")

def scaffold(domain="infra", visibility="private"):
    d = tempfile.mkdtemp(prefix="okf-scaffold-")
    bundle = os.path.join(d, domain)
    r = subprocess.run([sys.executable, SCAFFOLD, bundle, domain, "--visibility", visibility],
                       capture_output=True, text=True)
    return bundle, r

def lint(path):
    return subprocess.run([sys.executable, LINT, path], capture_output=True, text=True)

CASES = []
def check(name, cond):
    CASES.append((name, bool(cond)))

def main():
    bundle, r = scaffold(domain="career", visibility="private")
    check("scaffold exits 0", r.returncode == 0)
    check("creates index.md", os.path.isfile(os.path.join(bundle, "index.md")))
    check("creates log.md", os.path.isfile(os.path.join(bundle, "log.md")))
    check("creates 00-start-here.md", os.path.isfile(os.path.join(bundle, "00-start-here.md")))

    idx = open(os.path.join(bundle, "index.md")).read() if os.path.isfile(os.path.join(bundle, "index.md")) else ""
    check("index.md is a bundle root (okf_version)", "okf_version" in idx)

    start = open(os.path.join(bundle, "00-start-here.md")).read() if os.path.isfile(os.path.join(bundle, "00-start-here.md")) else ""
    check("start-here carries domain", "domain: career" in start)
    check("start-here carries visibility", "visibility: private" in start)
    check("start-here type is orientation", "type: orientation" in start)

    lr = lint(bundle)
    check("*** scaffolded bundle PASSES okf-lint ***", lr.returncode == 0)

    # a sensitive-domain scaffold must also be lint-clean
    b2, _ = scaffold(domain="health", visibility="sensitive")
    check("sensitive scaffold passes okf-lint", lint(b2).returncode == 0)

    fails = 0
    for name, ok in CASES:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
        fails += 0 if ok else 1
    print(f"\n{len(CASES)-fails}/{len(CASES)} passed")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
