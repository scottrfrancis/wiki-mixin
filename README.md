# wiki-mixin

A drop-in [Karpathy-pattern wiki](https://karpathy.bearblog.dev/my-llm-codex/)
for any project repo, delivered as a single self-extracting markdown
file. Your AI coding agent does the curation; you do the queries.

> Synthesis over retrieval. A compiled wiki that lives next to your code.

---

## For users — what you get

After install, your project carries a `wiki/` directory with five
default entity types and the operating discipline to keep them
useful:

```
wiki/
├── log.md              # append-only ops log, newest at top
├── tags.md             # canonical tag inventory
├── decisions/          # ADR-style material decisions
├── meetings/           # conversations producing wiki pages
├── topics/             # recurring subjects with developing prose
├── references/         # external sources read (URLs, papers, books)
├── people/             # stakeholders, sponsors, vendors
├── raw/                # immutable inputs (gitignored by default)
└── schema/
    ├── playbooks/      # ingest, query, retag, lint contracts
    └── templates/      # entity shapes
```

Plus four Copilot slash prompts: `/wiki-ingest`, `/wiki-query`,
`/wiki-retag`, `/wiki-lint`.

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
├── log-starter.md          # initial wiki/log.md content
├── tags-starter.md         # initial wiki/tags.md content
├── schema/
│   ├── playbooks/          # ingest, query, retag, lint
│   └── templates/          # decision, meeting, topic, reference, person
├── harnesses/
│   ├── copilot/            # Copilot-specific shims (instructions, prompts)
│   └── claude-code/        # Claude Code shims (CLAUDE.md, slash commands)
├── build-bundle.sh         # builds dist/wiki-mixin-INSTALL.md
└── dist/
    └── wiki-mixin-INSTALL.md   # the email-attachable deliverable
```

`_staging/` and `dist/*.zip` are build outputs; gitignored.

### Build

```bash
./build-bundle.sh
```

Requires `bash`, `zip`, `base64` (default on macOS / Linux; use WSL
or Git Bash on Windows). Produces `dist/wiki-mixin-INSTALL.md` plus
a debug zip in `dist/` for inspection.

The build:

1. Stages canonical content under `_staging/`.
2. Zips the staging tree.
3. Base64-encodes the zip.
4. Embeds the encoded payload inside `bundle-header.md` between the
   `BASE64-ZIP-PAYLOAD-BEGIN` / `END` markers the PowerShell snippet
   looks for.

### Dogfood / dry-run

Walk through the install in a throwaway project before sending the
bundle anywhere:

```bash
cp dist/wiki-mixin-INSTALL.md /tmp/test-project/
cd /tmp/test-project
unzip dist/wiki-mixin-v1.0-staging.zip -d _wiki-mixin-staging
# then paste the install prompt into Copilot Chat
```

### Roadmap

- **v1.0** — Copilot + AGENTS.md + Claude Code (current). Email-bundle delivery.
- **v1.1** — Cursor (`.cursor/rules/wiki.mdc` + custom mode).
- **v1.2** — Droid (`.factory/skills/wiki-*/`).
- **v1.3+** — `install.sh` for users without the email-only constraint;
  example project; graduate to public `karpathy-wiki-kit` repo.

See [`PLAN.md`](./PLAN.md) for full design rationale, open
questions, and decision log.

## License

[MIT](./LICENSE).
