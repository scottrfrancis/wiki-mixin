#!/usr/bin/env python3
"""TDD for the wiki-mixin kit and its build (run: python3 test_kit.py).

Checks the properties a dogfood install depends on:
  - the build is reproducible and ships the .okf/ toolchain and the bundle-root starter,
  - every version string the install writes comes from VERSION in build-bundle.sh,
  - the install prompt names and installs .okf/ and wiki/index.md, and lints at the end,
  - the shared hard rules read identically in AGENTS-block.md and every harness file.
"""
import os, re, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
BUILD = os.path.join(ROOT, "build-bundle.sh")
HEADER = os.path.join(ROOT, "bundle-header.md")
AGENTS = os.path.join(ROOT, "AGENTS-block.md")
HARNESS_RULE_FILES = [
    "harnesses/claude-code/CLAUDE-block.md",
    "harnesses/claude-code/wiki-CLAUDE.md",
    "harnesses/copilot/copilot-instructions-block.md",
    "harnesses/copilot/instructions-wiki.md",
]
SHARED_RULE_OPENERS = ["**No new `person`, `project`, or `topic` pages during ingest.**",
                       "**Every page carries `visibility` and `domain`.**"]
MARKER = re.compile(r"wiki-mixin: begin (v\d+\.\d+)")


def read(rel: str) -> str:
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def build(out_dir: str) -> subprocess.CompletedProcess:
    env = dict(os.environ, WIKI_MIXIN_STAGING=os.path.join(out_dir, "staging"),
               WIKI_MIXIN_DIST=os.path.join(out_dir, "dist"))
    return subprocess.run(["bash", BUILD], capture_output=True, text=True, env=env)


def payload_zip(install_md: str, dest: str) -> zipfile.ZipFile:
    import base64
    m = re.search(r"<!-- BASE64-ZIP-PAYLOAD-BEGIN -->\n(.*?)\n<!-- BASE64-ZIP-PAYLOAD-END -->",
                  install_md, re.S)
    open(dest, "wb").write(base64.b64decode(re.sub(r"\s", "", m.group(1))))
    return zipfile.ZipFile(dest)


def rule_line(text: str, opener: str) -> str | None:
    """Return the numbered rule that starts with `opener`, minus its number, or None."""
    m = re.search(rf"(?m)^\d+\. ({re.escape(opener)}.*)$", text)
    return m.group(1).strip() if m else None


CASES = []
def check(name: str, cond: bool, detail: str = "") -> None:
    CASES.append((name, bool(cond), detail))


def main() -> int:
    version = re.search(r'(?m)^VERSION="(v\d+\.\d+)"', read("build-bundle.sh")).group(1)

    a, b = tempfile.mkdtemp(prefix="wm-a-"), tempfile.mkdtemp(prefix="wm-b-")
    ra, rb = build(a), build(b)
    check("GIVEN the kit WHEN built THEN the build succeeds", ra.returncode == 0, ra.stdout + ra.stderr)
    out_a = open(os.path.join(a, "dist", "wiki-mixin-INSTALL.md"), encoding="utf-8").read()
    out_b = open(os.path.join(b, "dist", "wiki-mixin-INSTALL.md"), encoding="utf-8").read()
    check("GIVEN an unchanged source WHEN built twice THEN dist/wiki-mixin-INSTALL.md is identical",
          out_a == out_b)

    z = payload_zip(out_a, os.path.join(a, "payload.zip"))
    names = set(z.namelist())
    for want in (".okf/okf-lint.py", ".okf/okf-scaffold.py", "index-starter.md",
                 "schema/templates/project.md"):
        check(f"GIVEN the payload WHEN unzipped THEN it contains {want}", want in names, str(sorted(names)))

    staged_text = out_a + "".join(z.read(n).decode("utf-8") for n in names if n.endswith(".md"))
    markers = set(MARKER.findall(staged_text))
    check(f"GIVEN the built bundle WHEN scanned THEN every begin marker is {version}",
          markers == {version}, f"markers {sorted(markers)}")
    check("GIVEN the built bundle WHEN scanned THEN no @VERSION@ token survives",
          "@VERSION@" not in staged_text)
    # OKF-S carries its own spec version (OKF-S v0.2, OKF-S-v0.2.md); everything else is ours.
    prompt = out_a.split("## Payload")[0]
    stale = sorted(set(re.findall(r"(?<!OKF-S )(?<![-\w])v[0-9]+\.[0-9]+\b", prompt)) - {version})
    check("GIVEN the install prompt WHEN built THEN it names no other wiki-mixin version",
          not stale, f"other versions: {stale}")
    check("GIVEN the install prompt WHEN built THEN the log line records the build version",
          f"installed wiki-mixin {version}." in out_a)

    header = read("bundle-header.md")
    inputs = header.split("== INPUTS ==")[1].split("== PRE-FLIGHT")[0]
    check("GIVEN the install prompt WHEN read THEN INPUTS lists .okf/ and index-starter.md",
          ".okf/" in inputs and "index-starter.md" in inputs)
    steps = header.split("== INSTALL STEPS ==")[1].split("== POST-INSTALL")[0]
    check("GIVEN the install steps WHEN read THEN they copy .okf/ to the project root",
          "_wiki-mixin-staging/.okf/" in steps)
    check("GIVEN the install steps WHEN read THEN they create wiki/index.md from the starter",
          "index-starter.md" in steps and "wiki/index.md" in steps)
    check("GIVEN the install steps WHEN read THEN they finish by running the linter",
          "python3 .okf/okf-lint.py wiki" in steps)
    check("GIVEN pre-flight WHEN checking for AGENTS.md THEN the match is case-insensitive",
          re.search(r"(?i)case-insensitive", header.split("== PRE-FLIGHT CHECKS ==")[1].split("== INSTALL")[0]))
    check("GIVEN the gitignore step WHEN read THEN it offers a local-only posture",
          "local only" in steps.lower())

    agents = read("AGENTS-block.md")
    templates = sorted(f[:-3] for f in os.listdir(os.path.join(ROOT, "schema", "templates")))
    listed = re.search(r"wiki/schema/templates/\{([^}]*)\}\.md", agents)
    check("GIVEN AGENTS-block.md WHEN listing templates THEN it names every template",
          listed and sorted(listed.group(1).split(",")) == templates,
          f"listed {listed.group(1) if listed else None}, have {templates}")
    for opener in SHARED_RULE_OPENERS:
        canonical = rule_line(agents, opener)
        check(f"GIVEN AGENTS-block.md WHEN read THEN it states rule {opener[:30]}...", canonical)
        for rel in HARNESS_RULE_FILES:
            got = rule_line(read(rel), opener)
            check(f"GIVEN {rel} WHEN read THEN rule {opener[:30]}... matches AGENTS-block.md word for word",
                  canonical and got == canonical, f"got {got!r}")

    fails = 0
    for name, ok, detail in CASES:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            fails += 1
            if detail:
                print("        " + detail.strip().replace("\n", "\n        ")[:600])
    print(f"\n{len(CASES)-fails}/{len(CASES)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
