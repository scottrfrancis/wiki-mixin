<!-- wiki-mixin: begin @VERSION@ -->
## Wiki — Karpathy-pattern compiled knowledge

This project carries a Karpathy-pattern wiki at `wiki/`. The wiki
captures meetings, decisions, references, topics, and stakeholders
as compiled markdown pages with YAML frontmatter — *synthesis of
raw inputs*, not a transcript dump.

The cross-tool baseline lives in [`AGENTS.md`](AGENTS.md) — read
that for the full discipline. This block is a Claude Code-specific
pointer to the slash commands and the path-scoped instruction file.

### Slash commands available

- `/wiki-ingest` — ingest a paste, file, or URL into the wiki
- `/wiki-query` — answer questions from the wiki with citations
- `/wiki-retag` — taxonomy operations on `tags:` and `wiki/tags.md`
- `/wiki-lint` — health-check report (orphans, stale drafts, tag
  desync, broken cross-links)

Definitions live in `.claude/commands/wiki-*.md`. Each command
delegates to the operating contract at
`wiki/schema/playbooks/<operation>.md`.

### Path-scoped guidance

When working anywhere under `wiki/`, also read
[`wiki/CLAUDE.md`](wiki/CLAUDE.md) — it carries the wiki-edit
discipline (cite sources, raw is immutable, draft-only on create,
no new cross-cutting entities during ingest, etc.). Claude Code
automatically loads `CLAUDE.md` files from the working directory
upward, so this happens without ceremony.

### Hard rules (non-negotiable)

1. **Cite sources** on every wiki claim. `sources:` frontmatter
   is mandatory.
2. **Raw is immutable** — never modify, rename, or delete files
   in `wiki/raw/`.
3. **`status: draft`** on every new wiki page. The user promotes
   to `accepted` after review.
4. **No paraphrase on read** — wiki pages summarize once at
   ingest.
5. **No new `person`, `project`, or `topic` pages during ingest.** Flag them for the user, who creates them deliberately. Decision, meeting and reference pages may be created during ingest because they record the input itself.
6. **Canonical names with aliases** — match `display_name`,
   `full_name`, or `aliases` from the entity's own page; auto-
   correct silently when matched; flag unknowns.
7. **Tag inventory is canonical** — every tag in any frontmatter
   must have an entry in `wiki/tags.md`. Never silently introduce.
8. **Append-only `wiki/log.md`** — newest line at the top, one
   line per substantive operation, dated.
9. **Every page carries `visibility` and `domain`.** Copy both from the frontmatter of `wiki/index.md`, the bundle root, unless the source calls for a stricter visibility. `python3 .okf/okf-lint.py wiki` fails any page without them.
<!-- wiki-mixin: end -->
