#!/usr/bin/env python3
"""okf-scaffold — create a new OKF-S v0.2 bundle skeleton that passes okf-lint.

Usage:  python3 okf-scaffold.py <bundle_dir> <domain> [--visibility private]
Emits:  index.md (bundle root w/ okf_version) · 00-start-here.md (orientation) · log.md
Property: the output is lint-clean by construction (see tests/test_okf_scaffold.py).
"""
import argparse, datetime, os, sys

VISIBILITIES = {"public", "family", "private", "sensitive"}

INDEX = '''---
okf_version: "0.1"
title: {domain} — bundle root
description: OKF-S v0.2 bundle for the {domain} domain.
---

# {domain}

Start at [00-start-here.md](00-start-here.md). Change history in [log.md](log.md).
'''

START = '''---
type: orientation
title: Start here — {domain}
description: Cold-start orientation for the {domain} bundle.
domain: {domain}
visibility: {visibility}
verified: {date}
volatility: durable
---

# Start here — {domain}

> If you only read one thing: what this bundle is, and where to look first.

*(scaffolded {date} — replace this with the real orientation.)*
'''

LOG = '''# {domain} — change log

## {date}
- **Scaffold** — created the {domain} bundle (OKF-S v0.2).
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle_dir")
    ap.add_argument("domain")
    ap.add_argument("--visibility", default="private")
    args = ap.parse_args()

    if args.visibility not in VISIBILITIES:
        print(f"error: --visibility must be one of {sorted(VISIBILITIES)}")
        return 2

    date = datetime.date.today().isoformat()
    ctx = {"domain": args.domain, "visibility": args.visibility, "date": date}
    os.makedirs(args.bundle_dir, exist_ok=True)
    for name, tmpl in (("index.md", INDEX), ("00-start-here.md", START), ("log.md", LOG)):
        path = os.path.join(args.bundle_dir, name)
        if os.path.exists(path):
            print(f"skip (exists): {path}")
            continue
        open(path, "w", encoding="utf-8").write(tmpl.format(**ctx))
        print(f"created: {path}")
    print(f"\nBundle '{args.domain}' scaffolded at {args.bundle_dir} (visibility={args.visibility}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
