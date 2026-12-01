---
description: "Wiki mix-in — Karpathy-pattern compiled-knowledge discipline for wiki/** edits"
applyTo: "wiki/**"
---

# Wiki edits — discipline

When editing files under `wiki/`, you are operating the project's
Karpathy-pattern compiled wiki. Follow these rules; the schema is
the operating contract.

## Read these before acting

- `wiki/schema/playbooks/<operation>.md` — the procedure for
  each operation. The four canonical ones are `ingest`, `query`,
  `retag`, and `lint`.
- `wiki/schema/templates/<type>.md` — the shape of each entity
  type. Frontmatter required fields are non-negotiable.
- `wiki/tags.md` — the tag inventory. Canonical for filtering.
- `wiki/log.md` — the append-only operations log.

## Hard rules

1. **Cite sources.** Every wiki page's `sources:` frontmatter
   points at raw paths, URLs, or other wiki pages. No uncited
   claims.
2. **`wiki/raw/` is immutable.** Read freely. Ingest may add new files (saved pastes); never modify, rename or delete existing ones.
3. **`status: draft`** on every new page; the user promotes.
4. **No new `person`, `project`, or `topic` pages during ingest.** Flag them for the user, who creates them deliberately. Decision, meeting and reference pages may be created during ingest because they record the input itself.
5. **Canonicalize names.** Match `display_name`, `full_name`,
   `aliases` — auto-correct silently when matched, flag unknowns.
6. **No paraphrase on read.** Wiki pages summarize once. Re-
   summarizing on the fly during query destroys provenance.
7. **Tag inventory is canonical.** Add an entry in `wiki/tags.md`
   when introducing any new tag.
8. **Append a log line** after every substantive operation —
   newest at top, format
   `<YYYY-MM-DD> <verb> <object>; <side effect>.`
9. **Every page carries `visibility` and `domain`.** Copy both from the frontmatter of `wiki/index.md`, the bundle root, unless the source calls for a stricter visibility. `python3 .okf/okf-lint.py wiki` fails any page without them.

## When unsure

Ask the user. Do not invent entity types, do not guess at
canonical names, do not silently create cross-cutting entity
pages.

## File-create heuristics

- Filename for date-scoped types (`meeting`, `decision`):
  `<YYYY-MM-DD>-<slug>.md`.
- Filename for name-scoped types (`topic`, `reference`,
  `person`, `project`): `<slug>.md`. Slugs are lowercase, hyphenated, no
  spaces.
- New entity dirs: only if a corresponding template exists at
  `wiki/schema/templates/<type>.md`. The schema is filesystem-
  discoverable; missing templates are explicit gaps.
