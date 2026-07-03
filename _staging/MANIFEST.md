# Wiki mix-in v2.0 — Manifest

This is the file list inside the bundle, with target install paths.

**v2.0 emits OKF-S v0.2**: adds the `.okf/` toolchain (linter + scaffold + render + spec) so
every bundle scaffolded or re-flowed through the kit is OKF-S v0.2 conformant. v1.0 shipped
only the G3 Karpathy `wiki/`.

## Files in `_wiki-mixin-staging/` (after extraction)

| Staged path                                  | Target path in project                                            | Notes                                                |
|----------------------------------------------|--------------------------------------------------------------------|------------------------------------------------------|
| `MANIFEST.md`                                | (this file — for reference only, not installed)                   |                                                      |
| `.okf/okf-lint.py`                           | `.okf/okf-lint.py`                                                 | **v2.0** OKF-S conformance + secrets gate            |
| `.okf/okf-scaffold.py`                       | `.okf/okf-scaffold.py`                                             | **v2.0** new-bundle generator                        |
| `.okf/okf-render.py`                         | `.okf/okf-render.py`                                               | **v2.0** static HTML + visibility badges             |
| `.okf/OKF-S-v0.2.md`                         | `.okf/OKF-S-v0.2.md`                                               | **v2.0** the written spec                            |
| `AGENTS-block.md`                            | `AGENTS.md` (created or marker-block-merged)                      | Cross-tool baseline                                  |
| `copilot-instructions-block.md`              | `.github/copilot-instructions.md` (created or marker-block-merged) | Copilot project guidance                             |
| `instructions-wiki.md`                       | `.github/instructions/wiki.instructions.md`                        | Copilot path-scoped instruction (`applyTo: wiki/**`) |
| `prompts/wiki-ingest.prompt.md`              | `.github/prompts/wiki-ingest.prompt.md`                            | Copilot slash prompt `/wiki-ingest`                  |
| `prompts/wiki-query.prompt.md`               | `.github/prompts/wiki-query.prompt.md`                             | Copilot slash prompt `/wiki-query`                   |
| `prompts/wiki-retag.prompt.md`               | `.github/prompts/wiki-retag.prompt.md`                             | Copilot slash prompt `/wiki-retag`                   |
| `prompts/wiki-lint.prompt.md`                | `.github/prompts/wiki-lint.prompt.md`                              | Copilot slash prompt `/wiki-lint`                    |
| `CLAUDE-block.md`                            | `CLAUDE.md` (created or marker-block-merged)                       | Claude Code project guidance                         |
| `wiki-CLAUDE.md`                             | `wiki/CLAUDE.md`                                                   | Claude Code path-scoped instructions (auto-loaded under `wiki/`) |
| `commands/wiki-ingest.md`                    | `.claude/commands/wiki-ingest.md`                                  | Claude Code slash command `/wiki-ingest`             |
| `commands/wiki-query.md`                     | `.claude/commands/wiki-query.md`                                   | Claude Code slash command `/wiki-query`              |
| `commands/wiki-retag.md`                     | `.claude/commands/wiki-retag.md`                                   | Claude Code slash command `/wiki-retag`              |
| `commands/wiki-lint.md`                      | `.claude/commands/wiki-lint.md`                                    | Claude Code slash command `/wiki-lint`               |
| `schema/playbooks/ingest.md`                 | `wiki/schema/playbooks/ingest.md`                                  | Operating contract                                   |
| `schema/playbooks/query.md`                  | `wiki/schema/playbooks/query.md`                                   | Operating contract                                   |
| `schema/playbooks/retag.md`                  | `wiki/schema/playbooks/retag.md`                                   | Operating contract                                   |
| `schema/playbooks/lint.md`                   | `wiki/schema/playbooks/lint.md`                                    | Operating contract                                   |
| `schema/templates/decision.md`               | `wiki/schema/templates/decision.md`                                | Entity template                                      |
| `schema/templates/meeting.md`                | `wiki/schema/templates/meeting.md`                                 | Entity template                                      |
| `schema/templates/topic.md`                  | `wiki/schema/templates/topic.md`                                   | Entity template                                      |
| `schema/templates/reference.md`              | `wiki/schema/templates/reference.md`                               | Entity template                                      |
| `schema/templates/person.md`                 | `wiki/schema/templates/person.md`                                  | Entity template                                      |
| `tags-starter.md`                            | `wiki/tags.md` (created if absent; not overwritten if present)     | Tag inventory                                        |
| `log-starter.md`                             | `wiki/log.md` (created if absent; not overwritten if present)      | Operations log                                       |

## Directories created

```
wiki/
├── decisions/         (entity dir; .gitkeep added)
├── meetings/          (entity dir; .gitkeep added)
├── topics/            (entity dir; .gitkeep added)
├── references/        (entity dir; .gitkeep added)
├── people/            (entity dir; .gitkeep added)
├── raw/               (immutable inputs; gitignored unless project says otherwise)
└── schema/
    ├── playbooks/
    └── templates/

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
AGENTS.md   (or appended)         # Cross-tool baseline
```

Note: `wiki/CLAUDE.md` is also installed (Claude Code path-scoped
instructions; auto-loaded whenever the working directory is under
`wiki/`).

## .gitignore additions

The install asks the user about wiki-tracking posture:

- **Private project repo (default)** — tracks `wiki/` content;
  gitignores only `wiki/raw/` (binaries, large files, paste
  archives).
- **Public project repo** — gitignores all of `wiki/`. Content is
  managed separately (offline, private mirror, or a private
  companion repo per the user's choice).

Marker block:

```
# wiki-mixin: begin v1.0
wiki/raw/                 # immutable inputs; large/binary; not for source control
# wiki/                   # uncomment to gitignore all wiki content (public-repo posture)
# wiki-mixin: end
```

## What the install does NOT do

- Does **not** modify any project source code.
- Does **not** install any binaries or run any scripts (apart
  from the user-pasted PowerShell extraction).
- Does **not** make network calls.
- Does **not** require admin rights.
- Does **not** require a git remote — wiki/ works on a local-only
  project too.

## Idempotency

Every file the install creates or merges into is bracketed by:

```
<!-- wiki-mixin: begin v1.0 -->
...
<!-- wiki-mixin: end -->
```

Running install again (e.g., to apply a v1.1 update) finds the
markers and replaces the block in place, preserving the rest of
each target file. Files in `wiki/` (templates, playbooks, the
log, the tags inventory) are not bracketed but are checked
against the staged versions; the install asks before overwriting
anything that has user edits.
