#!/usr/bin/env python3
"""Smoke test for okf-render (port). Renders a small OKF-S bundle and checks the key outputs:
   .html files created, index.html present, visibility badge rendered, .md links → .html."""
import os, subprocess, sys, tempfile, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
RENDER = os.path.join(HERE, "..", "okf-render.py")

def build_bundle():
    d = tempfile.mkdtemp(prefix="okf-render-")
    files = {
        "index.md": '---\nokf_version: "0.1"\ntitle: root\ndescription: d\n---\n# root\n[hosts](hosts.md)\n',
        "log.md": "# log\n## 2026-07-01\n- x\n",
        "hosts.md": '---\ntype: system\ntitle: Hosts\ndomain: infra\nvisibility: sensitive\ntags: [a, b]\n---\n# Hosts\nSee [databases](databases.md).\n',
    }
    for rel, c in files.items():
        open(os.path.join(d, rel), "w").write(textwrap.dedent(c))
    return d

def main():
    src = build_bundle()
    out = tempfile.mkdtemp(prefix="okf-site-")
    r = subprocess.run([sys.executable, RENDER, src, out, "My KB"], capture_output=True, text=True)
    checks = []
    checks.append(("render exits 0", r.returncode == 0))
    checks.append(("index.html created", os.path.isfile(os.path.join(out, "index.html"))))
    checks.append(("hosts.html created", os.path.isfile(os.path.join(out, "hosts.html"))))
    hosts = open(os.path.join(out, "hosts.html")).read() if os.path.isfile(os.path.join(out, "hosts.html")) else ""
    checks.append(("visibility badge rendered", 'class="vis vis-sensitive"' in hosts and ">sensitive<" in hosts))
    checks.append(("domain shown in meta", "domain:" in hosts))
    checks.append((".md link rewritten to .html", 'href="databases.html"' in hosts))
    checks.append(("site title applied", "My KB" in hosts))
    fails = sum(1 for _, ok in checks if not ok)
    for name, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"\n{len(checks)-fails}/{len(checks)} passed")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
