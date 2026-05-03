---
description: Adjust tags or other taxonomic frontmatter on project wiki pages. Add, remove, rename, or merge tags; keeps wiki/tags.md in sync.
---

Read and follow the operating contract at `wiki/schema/playbooks/retag.md`.

**Instruction:** $ARGUMENTS

If `$ARGUMENTS` is empty, ask what taxonomy change is needed (add/remove/rename/merge, which tag(s), what scope).

**Workflow** (per the playbook):

1. Parse the operation — add tag, remove tag, rename tag, merge tags.
2. Resolve scope — translate "all decisions about X" into a concrete page list. **If scope is more than ~5 pages, list them and confirm with the user before editing.**
3. Edit frontmatter only — do not search-and-replace in body prose. Flag any prose mentions of renamed tags for the user to handle separately.
4. Update `wiki/tags.md` — keep `Active` and `Deprecated` sections in sync. New tag → ask the user for a one-line description before adding.
5. Append a log line at the top of `wiki/log.md`.

**Hard rules to respect:**

- **Confirm scope before bulk edits** (>5 pages).
- **Tags are frontmatter-only by default.**
- **The inventory is canonical.** Every tag in any frontmatter must resolve to an `Active` (or `System Tags`) line in `wiki/tags.md` after the operation.
- **System Tags are user-only.** Never add or remove System Tags via retag.
- **Behavior-driving tags** (e.g., `private`) — flag any side-effects in the report.

**Report back:** affected page list (or count if long), inventory changes, and any side-effects flagged.
