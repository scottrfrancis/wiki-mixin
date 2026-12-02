# Wiki Mix-in — Research and Plan

A drop-in Karpathy-pattern wiki capability for any project repo,
across whatever AI coding harness the user happens to be in.

This is the design record. Most of it is the research and plan for
v1.0, written in April 2026, and its open questions and first steps
date from then. The Roadmap in [README.md](./README.md) lists what has
shipped and what is next. Decisions made for v2.0 and v2.1 are under
[Decisions after v1.0](#decisions-after-v10).

## What the mix-in is

A small, self-contained set of files and conventions that, when
installed into an existing project, give that project a
**curated, LLM-compiled wiki** alongside its code. The wiki:

- lives in `wiki/` inside the project tree (or a configurable
  alternative)
- is curated by the user's existing AI coding agent (Claude Code,
  Cursor, Copilot, Droid — pick what you have)
- follows the Karpathy three-layer pattern: immutable raw inputs,
  LLM-compiled wiki pages, human-written schema
- supports the standard cycle: **ingest → compile → query → lint**

The user can drop the mix-in into a project on Monday and start
ingesting meeting notes, decisions, references, and post-mortems
the same day. There is no infrastructure to provision, no NAS to
mount, no Quartz to render.

## What we keep from `my-wiki`

The conceptual core. From [karpathy-wiki.md](../docs/karpathy-wiki.md)
and the load-bearing pieces it identifies:

- **Three layers**: `raw/` (immutable), `wiki/` (compiled), `schema/`
  (contract).
- **Cycle**: ingest, compile-during-ingest, query, lint.
- **Append-only `log.md`** as the cheap "what happened recently"
  shortcut.
- **Schema templates** for entities; **playbooks** for operations.
- **Canonical names + aliases** to canonicalize entity references.
- **Citations on every wiki claim** referencing a raw source.
- **Topic-vs-tag distinction** with a `tags.md` inventory ([ADR-0002](../docs/decisions/0002-schema-extensions.md)).
- **No-pre-generation discipline** — exports/redactions are
  deliberate acts (though most projects won't need exports at all).

## What we shed (from `my-wiki`'s topology)

The personal-life-spanning extensions are out of scope:

- **Multi-machine topology.** No NAS, no Mini, no compute fabric
  separation. The user's laptop is the world.
- **Two-repo split.** One repo (the project) is enough. Setup and
  content travel together because there's no public-vs-private
  asymmetry at the *system* level — the project's own privacy
  posture covers it.
- **Multi-inbox lifecycle with cron fan-in.** No `~/inbox/` →
  `~/in-process/` queue. Ingest happens when the user invokes it
  (paste content, drop a file in `wiki/raw/`, run a slash command).
- **Per-project export credentials, Caddy, basic-auth, transport
  blindness.** No serving layer at all in the mix-in. If the user
  wants to render their wiki, that's a separate concern with many
  options (Quartz, MkDocs, Docusaurus, plain GitHub-rendered
  markdown).
- **Cowork scheduling.** No 30-minute curation cron. The user
  curates when they're working.
- **Scott-as-hub identity model.** The project is the hub.

The strip-down is roughly 80% of the file count of `my-wiki` gone,
keeping the 20% that does the actual work.

## What gets installed

When `wiki-mixin` is dropped into a project (call it `~/proj/`),
the result looks something like:

```
~/proj/
├── (existing project files untouched)
├── AGENTS.md                       # wiki guidance appended (or stub created)
├── wiki/
│   ├── log.md                      # append-only ops log, newest at top
│   ├── tags.md                     # tag inventory (System Tags + Active)
│   ├── decisions/                  # default entity types
│   ├── meetings/
│   ├── topics/
│   ├── references/                 # external sources read (URLs, books, papers)
│   ├── raw/                        # gitignored by default; configurable
│   └── schema/
│       ├── playbooks/              # ingest, retag, query, lint, log
│       └── templates/              # decision, meeting, topic, reference
├── .cursor/rules/wiki.mdc          # if cursor enabled
├── .github/instructions/wiki.instructions.md   # if copilot enabled
├── .github/agents/wiki-*.md        # if copilot enabled
├── .claude/commands/wiki-*.md      # if claude enabled
└── (.factory/skills/wiki/ etc.)    # if droid enabled
```

Note `wiki/schema/` lives *inside* the wiki directory (not at
project root) to avoid colliding with project-side `schema/`
directories (JSON Schemas, GraphQL schemas, etc.). The cost is one
extra level; the benefit is namespace cleanliness.

## Cross-environment landscape

The five harnesses I'm aware of, with how each discovers
instructions and how the mix-in plugs in:

| Harness            | Discovery file(s)                                                      | Slash/agent surface                  | Mix-in shim                                      |
|--------------------|------------------------------------------------------------------------|--------------------------------------|--------------------------------------------------|
| **AGENTS.md**      | `AGENTS.md` (project root)                                             | n/a — it's the baseline              | Append a "Wiki section" to `AGENTS.md`           |
| **Claude Code**    | `CLAUDE.md` (→ symlink to `AGENTS.md`); `.claude/commands/*.md`        | `/wiki-ingest`, `/wiki-query`, etc.  | `.claude/commands/wiki-*.md` (skills)            |
| **Cursor**         | `.cursor/rules/*.mdc` (frontmatter: `description`, `globs`, `alwaysApply`); `AGENTS.md` | `@wiki-ingest` (custom mode)         | `.cursor/rules/wiki.mdc` (always-apply, scoped to wiki/) + `.cursor/modes.json` entry |
| **Copilot**        | `.github/copilot-instructions.md`; `.github/instructions/*.instructions.md` (frontmatter: `description`, `applyTo`); `.github/agents/*.md` | `@wiki-ingest` (custom agent)        | `.github/instructions/wiki.instructions.md` + `.github/agents/wiki-*.md` |
| **Droid (Factory)** | `AGENTS.md`; `~/.factory/skills/<name>/` (or per-project `.factory/`) | Droid invocation                     | `.factory/skills/wiki-*/` directories            |

Convergence is on **AGENTS.md as the lingua franca**. Anything an
agent needs to know that's not harness-specific lives there. The
per-harness shims are thin pointers and slash-command definitions.

(Aider, Continue, Cline, Goose, Roo Code, etc. exist but are out
of v1 scope. Each tends to read either `AGENTS.md` or
`CONVENTIONS.md`; documenting them as community contributions is
fine.)

## Distribution model

Scott's existing pattern across `dot-claude`/`dot-cursor`/`dot-droid`/
`dot-copilot` is:

- A **base-class repo** holding canonical content
- An **install script** per repo that copies/symlinks into a
  target project
- Per-tool **scoped shims** that all sit on the same shared content

The wiki mix-in should mirror this. Concretely:

- A **mix-in repo** (`wiki-mixin` or similar — name TBD) hosting
  canonical templates, playbooks, slash-command definitions, and
  the install script.
- An `install.sh` (or `make install PROJECT=...`) that asks:
  - Which harness(es)? (Claude / Cursor / Copilot / Droid; multi-select)
  - Which entity types? (defaults: decisions, meetings, topics,
    references; opt-in: people, projects, incidents)
  - Track wiki content in this repo, or gitignore? (default
    track for projects with private repos, gitignore for public)
- The script writes the runtime tree, the schema, the AGENTS.md
  block, and the per-harness shims for the chosen harnesses.
- Updates to the mix-in repo propagate via re-running install (or
  via symlinks for the harness-specific bits, matching `dot-copilot`
  pattern).

For now, the mix-in lives at `mix-in/` inside this `my-wiki` setup
repo. When the design is solid, it graduates to its own public repo.

## MVP slice

The smallest useful version. Ship:

1. **Runtime tree** — `wiki/`, `wiki/log.md`, `wiki/tags.md`,
   default entity dirs (decisions, meetings, topics, references),
   `wiki/raw/` (gitignored).
2. **Schema** — five templates (decision, meeting, topic,
   reference, plus `_template.md` for new types) and four
   playbooks (ingest, retag, query, lint). Plus `log.md` (the
   playbook describing log format).
3. **AGENTS.md block** — a self-contained section users can paste
   or symlink into their project's `AGENTS.md`. Anchors on the
   three layers, the cycle, and the no-pre-generate / cite-sources
   / canonical-names disciplines.
4. **One harness fully wired**: Claude Code. `.claude/commands/`
   with `wiki-ingest`, `wiki-query`, `wiki-retag`, `wiki-lint`.
5. **Install script** — `install.sh` (idempotent) that drops the
   above into a target project, with `--dry-run` support.
6. **Example project** — a small sample project showing wiki/
   populated with a few realistic pages (decisions, meeting notes,
   references), so a new user sees what "good" looks like.
7. **README + WHY doc** — what the pattern is, when to use it,
   when not to.

What's deferred to v1.1+:

- Cursor `.mdc` rules and `@wiki-ingest` mode
- Copilot `.instructions.md` + `.github/agents/wiki-*.md`
- Droid `.factory/skills/wiki-*/`
- A pre-commit hook that runs lint
- Anti-content-leak lint for projects with public origins
- Auto-detection of project domain to suggest entity types

## Open questions

A. **Naming.** Some candidates:
- `wiki-mixin` — descriptive, boring, fine
- `karpathy-wiki-kit` — explicit lineage, good for blog discovery
- `synth-wiki` or `synthwiki` — emphasizes the "compiled
  synthesis" angle vs. RAG
- `compiled-wiki` — same idea, more literal
- `project-wiki` — too generic; conflicts with many existing tools
- `kpwiki` — short and brand-forming but opaque

I lean **`karpathy-wiki-kit`** for the public release name (good
SEO for the blog post, signals lineage clearly) and **`wiki-mixin`**
for the directory name within this setup repo. Your call.

B. **Default tree location.** Top-level `wiki/` (discoverable, like
`docs/`) vs. hidden `.wiki/` (like 12-factor). I'd default to
top-level `wiki/` because the wiki is meant to be browsed, not
hidden. But `.wiki/` is a real option for users who want the
artifact present without making it the front-of-repo experience.

C. **Default entity set.** **Decided 2026-04-29**: ships
`decisions/`, `meetings/`, `topics/`, `references/`, **and
`people/`**. Scott's reasoning: "we often work with many
stakeholders and others who are not part of the active coding
part of the project." Codebase contributors are already tracked
by git; person pages capture the *non-coding* humans whose
context matters (sponsors, vendor PMs, decision-makers,
customer contacts). Opt-in additions remain `projects/`,
`incidents/`, `experiments/` — droppable by drop-a-template.

D. **Public-repo content-leak posture.** If the project repo is
public (open-source codebase), tracking `wiki/` there can leak
sensitive content (customer feedback, partner conversations,
internal decisions). Three options:

1. **Track-and-trust**: wiki is in the repo, user is responsible
   for not committing sensitive content (default).
2. **Gitignore-and-private**: `wiki/` is gitignored; user manages
   the content separately (separate private repo, encrypted
   bundle, etc.).
3. **Submodule**: `wiki/` is a git submodule pointing at a
   private companion repo. More complex but gives a clean
   public/private boundary.

The installer should ask. Default to (1) for projects whose origin
looks private (no `gh repo view` / private remote), (2) for public
repos. (3) as opt-in.

E. **Harness priority for v1.** I propose:
- v1.0: Claude Code + AGENTS.md (Scott's primary; AGENTS.md covers
  many secondary readers including Codex, Gemini, Cursor's baseline)
- v1.1: Cursor (`.mdc` rules + custom mode)
- v1.2: Copilot (`.instructions.md` + agents)
- v1.3: Droid (`.factory/skills/`)
- Beyond: community-contributed shims for Aider, Continue, etc.

F. **Slash command naming.** `/wiki-ingest`, `/wiki-query`,
`/wiki-retag`, `/wiki-lint` is one option. Alternatives:
`/ingest`, `/query`, `/retag`, `/lint` (shorter but more likely to
collide). `/w-ingest` (very short, namespaced). I lean
`/wiki-ingest` etc. — clear, namespaced, doesn't collide.

G. **Integration with Scott's `dot-*` setup.** Should the
wiki-mixin's harness shims integrate with the existing `dot-cursor`/
`dot-copilot`/`dot-droid` ecosystem (e.g., the dot-cursor installer
optionally drops `wiki.mdc`), or stand alone? I lean stand-alone,
with a doc page describing how power users (Scott) can wire it
into their own dot-* setups.

H. **Schema customization.** Users will want to add custom entity
types (a research lab might want `experiments/`, a product team
might want `interviews/`). The mix-in should ship a clean way to
add a new entity type:
- Drop a template at `wiki/schema/templates/<name>.md`
- The ingest playbook reads templates dynamically (no hardcoded
  list)
- `lint` checks templates exist for any subdirs that have content

I.e., schema discoverable from the filesystem, not from a manifest.
Confirm this approach.

I. **`raw/` as a directory or as a free-form dump?** Personal-wiki
has a strict lifecycle. Project-wiki probably wants something
looser:
- User pastes content directly into chat → ingest creates wiki
  pages without ever writing to `raw/`
- User drops a file in `wiki/raw/<somewhere>/` → ingest reads it
  and creates wiki pages, optionally citing the path
- Both modes supported; the cite-sources rule still holds (paste
  becomes `paste-<timestamp>.txt` in raw/, then cited)

This is a meaningful difference from `my-wiki` where everything
flows through inbox→in-process→raw. Confirm the looser model is
right for projects.

J. **The blog story.** What's the one-sentence pitch? Some
candidates:
- "Drop a Karpathy-style wiki into any project. Your AI coding
  agent does the curation; you do the queries."
- "Synthesis over retrieval. A compiled wiki for any project, in
  any AI coding harness."
- "Add a second brain to your codebase: an LLM-curated wiki that
  lives next to your code."

Useful for shaping the README and the eventual public repo's
landing page.

## Decision pivot — 2026-04-29: Copilot-first, email-bundle delivery

Scott confirmed the immediate dogfood target is **a client engagement
inside VSCode + GitHub Copilot (Opus 4.5)** with hard environment
constraints:

- **No external repo clone.** The mix-in cannot be installed by
  `git clone`-ing a public repo into the client's machine.
- **No shell scripts.** No bash, no `install.sh`. PowerShell is
  available but no admin rights.
- **Delivery channel: email with markdown attachments.** Whatever
  ships must be a small bundle of `.md` files Scott can attach to
  an email and the client can save into the project root.
- **"Install" is a lengthy prompt + a few skill files.** The agent
  does the install, not a script.
- **Harness**: Copilot in VSCode, Opus 4.5. Custom agents and
  instruction files are the surface.

This reorders harness priority and changes the install model
substantially. The shell-script `install.sh` and the public-repo
`git clone` model become **v1.1+** (for users without these
constraints). **v1.0 is the email-bundle Copilot-first path.**

### v1.0 deliverable shape (concrete) — single self-extracting markdown

Distribution is **one markdown file** the user receives by email.
This file contains:

1. **Human-readable manifest** at the top — what's inside, what
   the install will do, what files it'll create. For
   compliance/IT review before any paste happens.
2. **PowerShell extraction snippet** — a one-paste PowerShell
   block (no admin rights needed) that reads this same markdown
   file, decodes the base64-encoded zip embedded below, and
   expands it to `_wiki-mixin-staging/` in the project root.
3. **Copilot install prompt** — a separate paste-block the user
   pastes into Copilot Chat in VSCode. The Copilot agent (Opus
   4.5) reads the staged files, merges them into canonical paths
   with marker-block discipline, asks before clobbering anything
   that exists, deletes the staging dir, prints a summary.
4. **Base64-encoded zip blob** — the actual payload, opaque to
   email gateways, transparent to PowerShell.

The user's experience:

```
1. Receive email with one .md attachment
2. Save attachment to project root as wiki-mixin-INSTALL.md
3. Open PowerShell in project root, paste the extraction snippet
   from the file → produces _wiki-mixin-staging/
4. Open VSCode → Copilot Chat → paste the install prompt
   from the file → Copilot does the install
5. (Optional) Reload VSCode if custom Copilot agents need to register
```

Two pastes, one file, no admin, no clone, no shell scripts.

### Why base64-zip-in-markdown

Scott has used this pattern in prior client deliveries; it is the
proven path through corporate email gateways and content scanners.
- Single attachment defeats attachment-count limits.
- Base64 opacity defeats content scanners that mangle "agent prompt"
  text, dollar-sign expansions, or trigger SIEM heuristics.
- Self-extraction needs only PowerShell built-ins; no admin.
- Manifest at the top gives compliance reviewers a non-base64
  document to inspect.
- The agent never has to decode base64 itself — PowerShell handles
  the binary path; Copilot just reads the resulting `.md` files
  in `_wiki-mixin-staging/`.

### Inside the zip — bundle file list

```
_wiki-mixin-staging/
├── MANIFEST.md                              what will be installed where
├── schema/
│   ├── playbooks/
│   │   ├── ingest.md
│   │   ├── query.md
│   │   ├── retag.md
│   │   └── lint.md
│   └── templates/
│       ├── decision.md
│       ├── meeting.md
│       ├── topic.md
│       ├── reference.md
│       └── person.md
├── AGENTS-block.md                          for project's AGENTS.md
├── copilot-instructions-block.md            for .github/copilot-instructions.md
├── instructions-wiki.md                     for .github/instructions/wiki.instructions.md
├── prompts/                                 for .github/prompts/
│   ├── wiki-ingest.prompt.md
│   ├── wiki-query.prompt.md
│   ├── wiki-retag.prompt.md
│   └── wiki-lint.prompt.md
├── tags-starter.md                          for wiki/tags.md
└── log-starter.md                           for wiki/log.md
```

Files are split into one-purpose-per-file (no `<<file: path>>`
markers needed inside files). The install prompt directs Copilot
to `mv` each staging file to its canonical path.

### Install prompt — merge discipline

The install prompt instructs Copilot to follow these rules when
landing files:

- **Files that don't exist at the target path**: just create them.
- **Files that already exist** (`AGENTS.md`,
  `.github/copilot-instructions.md`, `wiki/log.md`, `.gitignore`,
  potentially `wiki/tags.md`): expand the staged version into a
  named tmp file (`<target>.wiki-mixin-incoming`) and ask the
  agent to **merge** them — preserving existing content, inserting
  the wiki-mixin block delimited by:
  ```
  <!-- wiki-mixin: begin v1.0 -->
  ...
  <!-- wiki-mixin: end -->
  ```
  Re-running install (e.g., for a v1.1 update) finds the marker
  block and replaces the contents in place, leaving the rest of
  the file untouched.
- **Empty `wiki/` runtime tree**: create `wiki/decisions/`,
  `wiki/meetings/`, `wiki/topics/`, `wiki/references/`,
  `wiki/raw/`, plus `wiki/schema/playbooks/` and
  `wiki/schema/templates/`.
- **`wiki/raw/` and `.gitignore`**: ask the user once whether to
  track raw inputs in git. Default: gitignore for repos with public
  origins, track for private. Update `.gitignore` accordingly.
- **Cleanup**: when the install is verified complete, delete
  `_wiki-mixin-staging/` and the original `wiki-mixin-INSTALL.md`.

### Concrete additions to the open questions

K. **Copilot subscription tier.** **Decided 2026-04-29**:
non-blocking for v1.0. Client is an EMU (Enterprise Managed Users)
instance — that puts the *org* on GitHub Enterprise Cloud but does
not determine the per-seat Copilot SKU (Business vs. Enterprise are
separately licensed on top of EMU). v1.0 ships **prompt files**
(`.github/prompts/wiki-*.prompt.md`) + **path-scoped instructions**
(`.github/instructions/wiki.instructions.md`), both available across
Copilot Business and Copilot Enterprise — so v1.0 works regardless
of the SKU. Custom agents (`.github/agents/*.md` + `@wiki-ingest`
mention) typically require Copilot Enterprise plus org enablement
and become a v1.1+ optional upgrade if we confirm the client has
that tier. Detection paths if/when we want certainty:

- `github.com/settings/copilot` shows the user's active plan name
- VSCode status-bar Copilot icon → entitlement / quota panel
- Feature probe in the project: drop `.github/prompts/test.prompt.md`
  with frontmatter `description: test`; if `/test` shows in chat,
  prompt files work. Then try `.github/agents/test.md`; if `@test`
  mention works, agents are enabled.
- Ask the EMU enterprise admin — visible in their Copilot policies
  page.

L. **Email payload size.** Aiming for ≤10 attachments and ≤500KB
total. **Status 2026-04-29**: dist `wiki-mixin-INSTALL.md` is ~51KB,
well under budget; one attachment, not ten. Resolved.

M. **VSCode Markdown rendering. Decided 2026-04-29**: client uses
plain vanilla VSCode — no markdown-mangling extensions assumed.
Standard GFM is fine.

N. **Project domain. Decided 2026-04-29**: keep the templates
**generic**. Scott intends to use the mix-in across many client
domains, so domain-tailored templates would be churn. The shipping
entity set (decisions, meetings, topics, references, people) covers
the common case; per question H, users add custom types by dropping
templates into `wiki/schema/templates/`.

O. **"Skill files" semantics. Resolved by K**: v1.0 ships Copilot
**prompts** at `.github/prompts/wiki-*.prompt.md`, not custom
agents. The install prompt and MANIFEST already reflect this.

P. **AGENTS.md / copilot-instructions.md presence.** **Resolved in
artifact**: bundle-header.md install-prompt steps 6 and 7 implement
the marker-and-append model. Cases (1) absent — create with full
content; (2) present — find/replace `<!-- wiki-mixin: begin VERSION -->`
... `<!-- wiki-mixin: end -->` block, append if absent. Case (3)
"file too large to append" deferred — current Copilot context
windows comfortably handle multi-thousand-line `AGENTS.md`; if it
becomes a problem, switch the install prompt to write a separate
`.github/instructions/wiki.instructions.md` (already produced) and
insert a one-line pointer in `AGENTS.md` instead of the full block.

Q. **Local git operations in the client env.** Open. Affects two
things: (a) whether `wiki/` content gets versioned (probably yes —
client repos are typically read/write for the engaged developer),
(b) whether the install line in `wiki/log.md` propagates back via
commit. Defaults are safe either way: install just writes files;
commits are user-driven. Lock when Scott confirms with the client.

R. **Re-install / upgrade path. Decided 2026-04-29**: harden the
install prompt for upgrade detection. Marker blocks already cover
AGENTS.md, copilot-instructions.md, and .gitignore. Gaps closed in
this pass:

- Pre-flight check #7: scan for prior-install signals (marker
  blocks in target files, an `installed wiki-mixin v` line in
  `wiki/log.md`). Report "Detected prior install: vX.Y" or "First
  install" before any writes.
- Step 2 (schema): when prior install detected, treat differing
  playbooks/templates as upgrade (default replace, list diffs).
  When NO prior install detected and a target file exists,
  treat as user-customized (default preserve, ask).
- Steps 4/5 (prompts, instructions-wiki): always overwrite with
  staged content (whole-file mix-in artifacts), report when
  content changed.
- Steps 6/7 (AGENTS.md, copilot-instructions.md): user edits
  *outside* the marker block survive; edits *inside* the marker
  block are mix-in-owned and replaced. Note this explicitly to
  the user before the replace.
- Step 9 (log line): if prior install detected, the new line
  reads `<YYYY-MM-DD> upgraded wiki-mixin to v1.0 (from vX.Y).`
- Hard rule added: upgrade-aware — schema and marker blocks are
  mix-in-owned; everything else is preserved.

Marker version semantics: the staged install prompt always emits
its own version's markers. Re-install regex matches any
`<!-- wiki-mixin: begin v\d+\.\d+ -->` and replaces in place, so
v1.0 → v1.1 upgrade works without prompt-script changes.

## Decisions after v1.0

### 2026-05-03: Claude Code ships alongside Copilot

Claude Code support moved from the v1.1+ list into v1.0: the
`CLAUDE.md` block, `wiki/CLAUDE.md` and four `.claude/commands/`.

### 2026-07-03 (v2.0): emit OKF-S v0.2 bundles

The installed `wiki/` is an OKF-S v0.2 bundle, so a project wiki can
be checked by the same linter as the `okf-knowledge` federation and
joined to it. Every page carries `type`, `visibility` and `domain`.
The kit ships `okf-lint.py`, `okf-scaffold.py` and `okf-render.py`,
standard-library Python only, into `.okf/`.

### 2026-12-01 (v2.1): fixes from a client dogfood

A client's install of v2.0 failed its own linter, and pages written
from the templates could not pass it. The client proposed the fixes
and Scott merged them in PR #4. They set these rules:

- `wiki/index.md` is the bundle root and holds the default
  `visibility` and `domain`. Pages copy both from it, and the linter
  rejects a `domain` left as a `<placeholder>`.
- Ingest creates decision, meeting and reference pages, which record
  the input itself. It flags new people, projects and topics for the
  user, who creates those pages.
- The user picks the `.gitignore` posture: Shared, Public repo or
  Local only. The install does not infer it from the remote.
- The install, every ingest and every lint pass run
  `python3 .okf/okf-lint.py wiki` and report its `RESULT:` line.
- `build-bundle.sh` holds the only version string and stamps it into
  every staged file, and two builds of one commit are byte-identical.

## Proposed first concrete steps (after questions answered)

**v1.0 path (Copilot-first, email-bundle):**

1. Lock the answers to questions A–R above (15-30 min of chat).
2. Build the canonical schema: 4 playbooks (ingest, retag, query,
   lint) and 4 templates (decision, meeting, topic, reference).
   Generic, no project coupling. — `mix-in/schema/`
3. Write the `AGENTS.md` block. — `mix-in/AGENTS-block.md`
4. Write the Copilot shim content: `.github/copilot-instructions.md`
   section, `.github/instructions/wiki.instructions.md`, and four
   `.github/agents/wiki-*.md` (or prompt-file equivalents,
   depending on Q).  — `mix-in/harnesses/copilot/`
5. Bundle the 10 attachment files with `<<file: path>>` markers
   and the `MANIFEST.md`. — `mix-in/bundle/`
6. Write the `INSTALL.md` install prompt. Lengthy, self-contained,
   handles append-or-create cases, idempotent re-install via
   markers. — `mix-in/bundle/wiki-mixin-INSTALL.md`
7. Write the `README.md` (this is the user-facing one in the
   bundle, plus the developer-facing one for the mix-in itself).
   — `mix-in/bundle/wiki-mixin-README.md` and `mix-in/README.md`
8. Dry-run dogfood: walk through the install prompt manually in
   a throwaway project, confirm each step works without surprise.
9. Send the bundle to the client engagement. Iterate based on
   what breaks.

**v1.1+ path (deferred until v1.0 ships):**

10. Add Claude Code support (`.claude/commands/wiki-*.md`) for
    Scott's primary harness.
11. Add Cursor support (`.cursor/rules/wiki.mdc` + `.cursor/modes.json`).
12. Add Droid support (`.factory/skills/wiki-*/`).
13. Add `install.sh` for users who can clone a public repo.
14. Build the example project.
15. Once stable, graduate `mix-in/` into its own public
    repo (`karpathy-wiki-kit`) and publish the blog post.

## Out of scope explicitly

So we don't drift into them:

- Quartz / MkDocs / Docusaurus rendering integration. The mix-in
  produces markdown; rendering is the user's choice.
- Multi-user collaboration on the wiki itself. Single-author
  semantics.
- Real-time agent-watches-filesystem ingestion. User-triggered.
- Cross-project federation. Each project's wiki is its own
  silo. (My-wiki is the *meta* wiki that crosses projects; the
  mix-in does not try to be that.)
- Vector search / embeddings. Karpathy pattern is grep-based; the
  mix-in stays grep-based.
