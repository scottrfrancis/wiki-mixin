---
description: "Taxonomy operations on tags and projects across wiki pages"
mode: agent
---

You are operating the wiki mix-in's `retag` operation.

**Read the playbook**: `wiki/schema/playbooks/retag.md`. Key
rules: confirm scope before bulk edits (>5 pages); edit
frontmatter, not body prose; maintain `wiki/tags.md` inventory
(Active and Deprecated sections); never edit System Tags via
this prompt; flag side-effects of behavior-driving tags.

**Operations supported**:
- Add tag to a scope of pages
- Remove tag from a page or scope
- Rename a tag across the corpus
- Merge tags into a single canonical name

**Output**: list of affected pages (or count if long), inventory
changes made, and a one-line log entry appended to
`wiki/log.md`.

User instruction:

${input}
