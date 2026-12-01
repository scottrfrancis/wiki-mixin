# Wiki mix-in @VERSION@: manifest

This is the file list inside the bundle, with the path each file installs to. The install lays
down a `wiki/` that is an OKF-S v0.2 bundle, rooted at `wiki/index.md`, and the `.okf/`
toolchain that checks it.

## Files in `_wiki-mixin-staging/` (after extraction)

| Staged path                                  | Target path in project                                                     | Notes                                                |
|----------------------------------------------|-----------------------------------------------------------------------------|------------------------------------------------------|
| `MANIFEST.md`                                | (this file, for reference only; not installed)                              |                                                      |
| `.okf/okf-lint.py`                           | `.okf/okf-lint.py`                                                          | OKF-S conformance and secrets gate; the install runs it |
| `.okf/okf-scaffold.py`                       | `.okf/okf-scaffold.py`                                                      | New-bundle generator                                 |
| `.okf/okf-render.py`                         | `.okf/okf-render.py`                                                        | Static HTML with visibility badges                   |
| `.okf/OKF-S-v0.2.md`                         | `.okf/OKF-S-v0.2.md`                                                        | The written spec                                     |
| `AGENTS-block.md`                            | `AGENTS.md`, or the existing agents file in any case (created or marker-block-merged) | Cross-tool baseline                       |
| `copilot-instructions-block.md`              | `.github/copilot-instructions.md` (created or marker-block-merged)          | Copilot project guidance                             |
| `instructions-wiki.md`                       | `.github/instructions/wiki.instructions.md`                                 | Copilot path-scoped instruction (`applyTo: wiki/**`) |
| `prompts/wiki-ingest.prompt.md`              | `.github/prompts/wiki-ingest.prompt.md`                                     | Copilot slash prompt `/wiki-ingest`                  |
| `prompts/wiki-query.prompt.md`               | `.github/prompts/wiki-query.prompt.md`                                      | Copilot slash prompt `/wiki-query`                   |
| `prompts/wiki-retag.prompt.md`               | `.github/prompts/wiki-retag.prompt.md`                                      | Copilot slash prompt `/wiki-retag`                   |
| `prompts/wiki-lint.prompt.md`                | `.github/prompts/wiki-lint.prompt.md`                                       | Copilot slash prompt `/wiki-lint`                    |
| `CLAUDE-block.md`                            | `CLAUDE.md` (created or marker-block-merged)                                | Claude Code project guidance                         |
| `wiki-CLAUDE.md`                             | `wiki/CLAUDE.md`                                                            | Claude Code path-scoped instructions (auto-loaded under `wiki/`) |
| `commands/wiki-ingest.md`                    | `.claude/commands/wiki-ingest.md`                                           | Claude Code slash command `/wiki-ingest`             |
| `commands/wiki-query.md`                     | `.claude/commands/wiki-query.md`                                            | Claude Code slash command `/wiki-query`              |
| `commands/wiki-retag.md`                     | `.claude/commands/wiki-retag.md`                                            | Claude Code slash command `/wiki-retag`              |
| `commands/wiki-lint.md`                      | `.claude/commands/wiki-lint.md`                                             | Claude Code slash command `/wiki-lint`               |
| `schema/playbooks/ingest.md`                 | `wiki/schema/playbooks/ingest.md`                                           | Operating contract                                   |
| `schema/playbooks/query.md`                  | `wiki/schema/playbooks/query.md`                                            | Operating contract                                   |
| `schema/playbooks/retag.md`                  | `wiki/schema/playbooks/retag.md`                                            | Operating contract                                   |
| `schema/playbooks/lint.md`                   | `wiki/schema/playbooks/lint.md`                                             | Operating contract                                   |
| `schema/templates/decision.md`               | `wiki/schema/templates/decision.md`                                         | Entity template                                      |
| `schema/templates/meeting.md`                | `wiki/schema/templates/meeting.md`                                          | Entity template                                      |
| `schema/templates/person.md`                 | `wiki/schema/templates/person.md`                                           | Entity template                                      |
| `schema/templates/project.md`                | `wiki/schema/templates/project.md`                                          | Entity template                                      |
| `schema/templates/reference.md`              | `wiki/schema/templates/reference.md`                                        | Entity template                                      |
| `schema/templates/topic.md`                  | `wiki/schema/templates/topic.md`                                            | Entity template                                      |
| `index-starter.md`                           | `wiki/index.md` (created if absent; never overwritten)                      | Bundle root: default `visibility` and `domain`       |
| `tags-starter.md`                            | `wiki/tags.md` (created if absent; not overwritten if present)              | Tag inventory                                        |
| `log-starter.md`                             | `wiki/log.md` (created if absent; not overwritten if present)               | Operations log                                       |

## Directories created

```
wiki/
├── index.md           (bundle root: okf_version, default visibility and domain)
├── decisions/         (entity dir; .gitkeep added)
├── meetings/          (entity dir; .gitkeep added)
├── people/            (entity dir; .gitkeep added)
├── projects/          (entity dir; .gitkeep added)
├── references/        (entity dir; .gitkeep added)
├── topics/            (entity dir; .gitkeep added)
├── raw/               (immutable inputs; see the .gitignore postures below)
└── schema/
    ├── playbooks/
    └── templates/

.okf/                             # OKF-S toolchain
├── okf-lint.py
├── okf-scaffold.py
├── okf-render.py
└── OKF-S-v0.2.md

.github/                          # Copilot harness
├── copilot-instructions.md   (or appended)
├── instructions/
│   └── wiki.instructions.md
└── prompts/
    ├── wiki-ingest.prompt.md
    ├── wiki-query.prompt.md
    ├── wiki-retag.prompt.md
    └── wiki-lint.prompt.md

.claude/                          # Claude Code harness
└── commands/
    ├── wiki-ingest.md
    ├── wiki-query.md
    ├── wiki-retag.md
    └── wiki-lint.md

CLAUDE.md   (or appended)         # Claude Code project guidance
AGENTS.md   (or appended)         # Cross-tool baseline; an existing agents.md keeps its name
```

The install also writes `wiki/CLAUDE.md`, the Claude Code path-scoped instructions that load
whenever the working directory is under `wiki/`.

## .gitignore postures

The install asks the user to choose one posture and writes it inside a marker block. It does
not guess the posture from the remote URL.

- **Shared**, the default for a private repo. Tracks the wiki text, including pastes saved
  under `wiki/raw/`, so citations resolve on any clone. Ignores binary and media files under
  `wiki/raw/`.
- **Public repo.** Ignores all of `wiki/`. Curate content privately and copy publishable
  subsets out later.
- **Local only.** Ignores `wiki/` and `.okf/` whatever the remote's visibility.

Git treats `#` as a comment only at the start of a line, so every comment below sits on its own
line. A trailing comment after a pattern would become part of the pattern.

Shared:

```
# wiki-mixin: begin @VERSION@
# Shared posture: wiki text is tracked; binaries under wiki/raw/ are not.
wiki/raw/**/*.pdf
wiki/raw/**/*.doc*
wiki/raw/**/*.ppt*
wiki/raw/**/*.xls*
wiki/raw/**/*.zip
wiki/raw/**/*.png
wiki/raw/**/*.jp*g
wiki/raw/**/*.mp3
wiki/raw/**/*.mp4
wiki/raw/**/*.m4a
wiki/raw/**/*.wav
# wiki-mixin: end
```

Public repo:

```
# wiki-mixin: begin @VERSION@
# Public-repo posture: wiki content stays out of source control.
wiki/
# wiki-mixin: end
```

Local only:

```
# wiki-mixin: begin @VERSION@
# Local-only posture: neither the wiki nor its toolchain is committed.
wiki/
.okf/
# wiki-mixin: end
```

## What the install does NOT do

- Does **not** modify any project source code.
- Copies three standard-library Python scripts into `.okf/` and runs only one of them, the
  linter (`python3 .okf/okf-lint.py wiki`), which reads `wiki/` and writes nothing. Apart from
  that and the user-pasted PowerShell extraction, it runs no scripts or binaries.
- Does **not** make network calls.
- Does **not** require admin rights.
- Does **not** require a git remote; `wiki/` works on a local-only project too.

## Idempotency

Every block the install merges into an existing file is bracketed by:

```
<!-- wiki-mixin: begin @VERSION@ -->
...
<!-- wiki-mixin: end -->
```

Running a newer install finds the markers, whatever version they carry, and replaces the block
in place, preserving the rest of each target file. Files in `wiki/` (templates, playbooks, the
log, the tags inventory, `index.md`) carry no markers. The install compares them with the
staged versions and asks before overwriting anything that has user edits.
