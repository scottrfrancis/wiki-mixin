# wiki-mixin

A drop-in [Karpathy-pattern wiki](https://karpathy.bearblog.dev/my-llm-codex/)
for any project repo, delivered as a single self-extracting markdown
file. Your AI coding agent does the curation; you do the queries.

> Synthesis over retrieval. A compiled wiki that lives next to your code.

---

## For users — what you get

After install, your project carries a `wiki/` directory with six
default entity types and the operating discipline to keep them
useful:

```
wiki/
├── index.md            # bundle root: okf_version, default visibility and domain
├── log.md              # append-only ops log, newest at top
├── tags.md             # canonical tag inventory
├── decisions/          # ADR-style material decisions
├── meetings/           # conversations producing wiki pages
├── people/             # stakeholders, sponsors, vendors
├── projects/           # bodies of work with a goal, an owner and an end state
├── references/         # external sources read (URLs, papers, books)
├── topics/             # recurring subjects with developing prose
├── raw/                # immutable inputs; binaries ignored under the Shared posture
└── schema/
    ├── playbooks/      # ingest, query, retag, lint contracts
    └── templates/      # entity shapes
```

Plus the slash commands `/wiki-ingest`, `/wiki-query`, `/wiki-retag`
and `/wiki-lint` for both harnesses (Copilot prompts in
`.github/prompts/`, Claude Code commands in `.claude/commands/`),
and the `.okf/` toolchain. `python3 .okf/okf-lint.py wiki` checks
that every page is OKF-S v0.2 conformant and carries no secrets;
the install runs it as its last step.

The pattern: **immutable raw inputs → LLM-compiled wiki pages →
human-edited schema**. Cite every claim. Never paraphrase on read.
Append-only log. See `AGENTS-block.md` for the full rule set the
agent follows.

### Install (Copilot, VSCode)

You receive `wiki-mixin-INSTALL.md` by email. The whole flow is two
pastes, one file, no admin, no clone, no shell scripts:

1. Save the attachment to your project root.
2. Open PowerShell in that directory and paste the extraction
   snippet from the file. This produces `_wiki-mixin-staging/`.
3. Open Copilot Chat (agent mode) in VSCode and paste the install
   prompt from the same file. The agent reads the staged files,
   merges them into canonical paths with marker-block discipline,
   asks before clobbering anything, and prints a summary.
4. Reload VSCode so the slash prompts register.

The install is **idempotent and upgrade-aware**: every block written
into existing files is bracketed by `<!-- wiki-mixin: begin vX.Y -->`
markers, so re-running with a newer version replaces the block in
place without touching your edits.

### What's in the bundle

See [`MANIFEST.md`](./MANIFEST.md) for the full file list and
target paths.

---

## For developers — building and contributing

This repo holds the canonical mix-in content. The deliverable is
`dist/wiki-mixin-INSTALL.md`: a single markdown file containing a
human-readable manifest, a PowerShell extraction snippet, a Copilot
install prompt, and a base64-encoded zip payload.

### Repo layout

```
.
├── PLAN.md                 # design rationale, open questions, decisions
├── MANIFEST.md             # what's in the bundle and where it installs
├── AGENTS-block.md         # cross-tool agent rules (lands in AGENTS.md)
├── bundle-header.md        # the user-facing install prompt + PowerShell
├── index-starter.md        # initial wiki/index.md, the bundle root
├── log-starter.md          # initial wiki/log.md content
├── tags-starter.md         # initial wiki/tags.md content
├── schema/
│   ├── okf-lint.py         # OKF-S conformance + secrets gate (ships as .okf/)
│   ├── okf-scaffold.py     # new-bundle generator (ships as .okf/)
│   ├── okf-render.py       # static HTML renderer (ships as .okf/)
│   ├── OKF-S-v0.2.md       # the profile spec (ships as .okf/)
│   ├── playbooks/          # ingest, query, retag, lint
│   ├── templates/          # decision, meeting, person, project, reference, topic
│   └── tests/              # test_*.py, one script per component
├── harnesses/
│   ├── copilot/            # Copilot-specific shims (instructions, prompts)
│   └── claude-code/        # Claude Code shims (CLAUDE.md, slash commands)
├── build-bundle.sh         # builds dist/wiki-mixin-INSTALL.md
└── dist/
    └── wiki-mixin-INSTALL.md   # the email-attachable deliverable
```

`_staging/` and `dist/*.zip` are build outputs and gitignored.
`dist/wiki-mixin-INSTALL.md` is committed.

### Build

```bash
./build-bundle.sh
```

Requires `bash`, `zip`, `base64` (default on macOS / Linux; use WSL
or Git Bash on Windows). Produces `dist/wiki-mixin-INSTALL.md` plus
a debug zip in `dist/` for inspection.

The build:

1. Stages canonical content under `_staging/`.
2. Stamps the version into every staged `*.md`, then fails if any
   install marker names a version other than `VERSION`.
3. Zips the staging tree.
4. Base64-encodes the zip.
5. Embeds the encoded payload inside `bundle-header.md` between the
   `BASE64-ZIP-PAYLOAD-BEGIN` / `END` markers the PowerShell snippet
   looks for.

`VERSION` in `build-bundle.sh` is the only version source. Source
files carry the token `@VERSION@` wherever the install writes a
version (marker blocks, the log line, titles), and the build
replaces it in the staged files and in `bundle-header.md`. To cut a
release, change `VERSION` and rebuild.

The build is reproducible. Staged files get a fixed mtime, the zip
lists them in sorted order without extra attributes or directory
entries, and an unchanged source gives a byte-identical
`dist/wiki-mixin-INSTALL.md`. Check it with
`shasum -a 256 dist/wiki-mixin-INSTALL.md` across two builds.
`WIKI_MIXIN_STAGING` and `WIKI_MIXIN_DIST` redirect the staging and
output directories; the kit test uses them to build into temp dirs.

### Tests

```bash
for t in schema/tests/test_*.py; do python3 -B "$t" || exit 1; done
```

Each script is standalone, uses only the standard library and
prints `N/N passed`. pytest collects nothing from them, because
they define no `test_` functions. `test_kit.py` runs the build
twice; `test_templates.py` lints a page written from every
template.

### Dogfood / dry-run

Walk through the install in a throwaway project before sending the
bundle anywhere:

```bash
mkdir -p /tmp/test-project && cd /tmp/test-project && git init
cp <repo>/dist/wiki-mixin-INSTALL.md .
unzip <repo>/dist/wiki-mixin-v2.1-staging.zip -d _wiki-mixin-staging
# then paste the install prompt into Copilot Chat or Claude Code
python3 .okf/okf-lint.py wiki     # expect RESULT: PASS
```

### Roadmap

Shipped:

- **v1.0.** Copilot, AGENTS.md and Claude Code. Email-bundle delivery.
- **v2.0.** Emits OKF-S v0.2 and ships the `.okf/` toolchain.
- **v2.1** (current). Dogfood fixes: a fresh install passes
  `okf-lint`, templates carry `visibility` and `domain`, the
  install creates `wiki/index.md`, copies `.okf/` and lints at the
  end, a `project` template, three `.gitignore` postures, and a
  reproducible build with one version source.

Next:

- Cursor (`.cursor/rules/wiki.mdc` + custom mode).
- Droid (`.factory/skills/wiki-*/`).
- `install.sh` for users without the email-only constraint; an
  example project; graduate to a public `karpathy-wiki-kit` repo.

See [`PLAN.md`](./PLAN.md) for full design rationale, open
questions, and decision log.

## License

[MIT](./LICENSE).
