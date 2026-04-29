---
description: "Answer a question from the project wiki with citations"
mode: agent
---

You are operating the wiki mix-in's `query` operation.

**Read the playbook**: `wiki/schema/playbooks/query.md`. Key
rules: filter by frontmatter before reading bodies; cite every
factual claim with a wiki page or raw path; surface
contradictions instead of silently picking; surface gaps when the
wiki has no coverage.

**Mode**: read-only by default. If the user includes `--save` in
the question, file the synthesis back as a new wiki page
(typically a topic) with `status: draft` and `derived_from:`
listing the pages consulted. Otherwise do not write to the wiki.

**Output**: answer first; then a "Pages consulted" list, one
line per page.

User question:

${input}
