---
description: Ingest a paste, file, or URL into the project wiki at wiki/. Identifies entity type (decision/meeting/topic/reference/person), creates a draft wiki page, cross-links, and appends a log line.
---

Read and follow the operating contract at `wiki/schema/playbooks/ingest.md`. The contract is non-negotiable; this command is a thin entry point, not a re-statement.

**Source material:** $ARGUMENTS

If `$ARGUMENTS` is empty, ask the user what to ingest (a paste, a file path, or a URL).

**Before producing any wiki page:**

1. Read `wiki/schema/playbooks/ingest.md` end-to-end.
2. Read the relevant entity template at `wiki/schema/templates/<type>.md` once you've identified the artifact type.
3. Read `wiki/tags.md` to see what tags already exist before introducing new ones.

**Hard rules to respect** (from the AGENTS.md baseline):

- Cite sources on every claim. `sources:` frontmatter is mandatory.
- `status: draft` on every new page — never `accepted`.
- Raw is immutable. Save pastes to `wiki/raw/paste-<ISO8601>.md` before producing a synthesis page.
- Do **not** create new `person` or `topic` pages during ingest — flag them for the user instead. (`decision`, `meeting`, `reference` pages are fine to create from the source itself.)
- Match person names against existing `display_name` / `aliases`. Auto-correct silently when matched. Flag unknowns.
- Append a one-line entry at the **top** of `wiki/log.md` describing what was ingested.

**Report back:** what page(s) you created, what existing pages you updated (timeline rows, cross-link sections), and any entities you flagged as unknown for follow-up.
