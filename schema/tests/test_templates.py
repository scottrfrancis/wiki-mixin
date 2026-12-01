#!/usr/bin/env python3
"""TDD for the wiki templates and bundle-root starter (run: python3 test_templates.py).

Key property: a fresh install plus one page written from any template's frontmatter must
PASS okf-lint. Placeholders are filled the way the ingest playbook says to fill them; a
page that keeps the `<project-domain>` placeholder must FAIL.
"""
import os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
TEMPLATES = os.path.join(ROOT, "schema", "templates")
LINT = os.path.join(ROOT, "schema", "okf-lint.py")
INDEX_STARTER = os.path.join(ROOT, "index-starter.md")
LOG_STARTER = os.path.join(ROOT, "log-starter.md")
TAGS_STARTER = os.path.join(ROOT, "tags-starter.md")

EXPECTED_TYPES = {"decision", "meeting", "person", "project", "reference", "topic"}
DOMAIN = "client:acme"
DOMAIN_PLACEHOLDER = "<project-domain>"


def frontmatter_block(path: str) -> str:
    """Return the frontmatter block from the template's ```yaml example, `---` fences included."""
    text = open(path, encoding="utf-8").read()
    m = re.search(r"(?ms)^```yaml\n(---\n.*?\n---\n)```", text)
    if not m:
        raise ValueError(f"{path}: no frontmatter block")
    return m.group(1)


def fresh_wiki() -> str:
    """Lay out a wiki the way the install prompt does, with the root domain filled in."""
    d = tempfile.mkdtemp(prefix="wiki-tmpl-")
    wiki = os.path.join(d, "wiki")
    os.makedirs(wiki)
    index = open(INDEX_STARTER, encoding="utf-8").read().replace(DOMAIN_PLACEHOLDER, DOMAIN)
    open(os.path.join(wiki, "index.md"), "w", encoding="utf-8").write(index)
    shutil.copy(LOG_STARTER, os.path.join(wiki, "log.md"))
    shutil.copy(TAGS_STARTER, os.path.join(wiki, "tags.md"))
    return wiki


def write_page(wiki: str, type_: str, fm: str) -> None:
    sub = os.path.join(wiki, f"{type_}s")
    os.makedirs(sub, exist_ok=True)
    open(os.path.join(sub, "example.md"), "w", encoding="utf-8").write(fm + "\n# Example\n")


def lint(wiki: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, LINT, wiki], capture_output=True, text=True)


CASES = []
def check(name: str, cond: bool, detail: str = "") -> None:
    CASES.append((name, bool(cond), detail))


def main() -> int:
    names = sorted(f[:-3] for f in os.listdir(TEMPLATES) if f.endswith(".md"))
    check("GIVEN the template dir WHEN listed THEN every wiki entity type has a template",
          set(names) == EXPECTED_TYPES, f"got {names}")
    r = lint(fresh_wiki())
    check("GIVEN a fresh install with no pages WHEN linting THEN it passes",
          r.returncode == 0, r.stdout)
    for name in names:
        fm = frontmatter_block(os.path.join(TEMPLATES, f"{name}.md"))
        check(f"GIVEN {name}.md WHEN read THEN it carries visibility and domain",
              re.search(r"(?m)^visibility:", fm) and re.search(r"(?m)^domain:", fm))
        filled = fm.replace("<slug>", "example").replace(DOMAIN_PLACEHOLDER, DOMAIN)
        wiki = fresh_wiki()
        write_page(wiki, name, filled)
        r = lint(wiki)
        check(f"GIVEN a {name} page filled per ingest WHEN linting THEN it passes",
              r.returncode == 0, r.stdout)
        wiki = fresh_wiki()
        write_page(wiki, name, fm.replace("<slug>", "example"))
        r = lint(wiki)
        check(f"GIVEN a {name} page with the domain placeholder left in WHEN linting THEN it fails",
              r.returncode != 0 and "placeholder" in r.stdout, r.stdout)

    fails = 0
    for name, ok, detail in CASES:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            fails += 1
            if detail:
                print("        " + detail.strip().replace("\n", "\n        "))
    print(f"\n{len(CASES)-fails}/{len(CASES)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
