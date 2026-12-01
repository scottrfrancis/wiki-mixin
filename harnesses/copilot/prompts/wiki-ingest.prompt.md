---
description: "Ingest a paste, file, or URL into the project wiki"
mode: agent
---

You are operating the wiki mix-in's `ingest` operation.

**Read the playbook first**: open and follow
`wiki/schema/playbooks/ingest.md` precisely. It covers
identification, template selection, cross-linking, the
`status: draft` rule, the no-creation-of-cross-cutting-entities
rule, the canonical-names discipline, the tag inventory, and the
log-line format.

**Read the relevant template**: pick from
`wiki/schema/templates/<type>.md` based on the artifact type you
identify. Frontmatter required fields are non-negotiable.

**Read `wiki/index.md`**: copy the `visibility` and `domain`
defaults from its frontmatter into every page you write. Never
leave the `<project-domain>` placeholder in a page.

**The user's input follows.** It may be:
- Pasted content (a transcript, a note, an article)
- A path to a file in `wiki/raw/` or elsewhere in the project
- A URL

If pasted, save the paste to
`wiki/raw/paste-<ISO8601-UTC>.md` so wiki pages can cite it.
Skip this only if the user says "ephemeral" or similar.

**Output**: produce one or more wiki pages, cross-link to
existing entities, append a log line at the top of
`wiki/log.md`, then run `python3 .okf/okf-lint.py wiki` and fix
conformance failures on the pages you wrote. Report back with:
1. Pages created (paths)
2. Pages updated (paths + what changed)
3. New people/projects/topics flagged for the user to create
   deliberately (do not create them during ingest)
4. Any required-field gaps you couldn't fill from the input
5. The linter's `RESULT:` line, and any failure you did not fix

Tasked input:

${input}
