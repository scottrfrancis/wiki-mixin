---
description: Ingest a paste, file, or URL into the project wiki at wiki/. Identifies the entity type, creates a draft decision, meeting or reference page, cross-links, appends a log line, and runs okf-lint.
---

Read and follow the operating contract at `wiki/schema/playbooks/ingest.md`. The contract is non-negotiable; this command is a thin entry point, not a re-statement.

**Source material:** $ARGUMENTS

If `$ARGUMENTS` is empty, ask the user what to ingest (a paste, a file path, or a URL).

**Before producing any wiki page:**

1. Read `wiki/schema/playbooks/ingest.md` end-to-end.
2. Read the relevant entity template at `wiki/schema/templates/<type>.md` once you've identified the artifact type.
3. Read `wiki/tags.md` to see what tags already exist before introducing new ones.
4. Read the frontmatter of `wiki/index.md` for the default `visibility` and `domain`.

**Hard rules to respect** (from the AGENTS.md baseline):

- Cite sources on every claim. `sources:` frontmatter is mandatory.
- `status: draft` on every new page — never `accepted`.
- Raw is immutable. Save pastes to `wiki/raw/paste-<ISO8601>.md` before producing a synthesis page.
- Do **not** create new `person`, `project` or `topic` pages during ingest. Flag them for the user instead. (`decision`, `meeting`, `reference` pages are fine to create from the source itself.)
- Every page carries `visibility` and `domain`, copied from `wiki/index.md`. Never leave the `<project-domain>` placeholder in a page.
- Match person names against existing `display_name` / `aliases`. Auto-correct silently when matched. Flag unknowns.
- Append a one-line entry at the **top** of `wiki/log.md` describing what was ingested.
- After writing, run `python3 .okf/okf-lint.py wiki`. Fix conformance failures on the pages you wrote; report anything else without fixing it.

**Report back:** what page(s) you created, what existing pages you updated (timeline rows, cross-link sections), any entities you flagged as unknown for follow-up, and the linter's `RESULT:` line.
