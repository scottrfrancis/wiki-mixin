---
description: Answer a question by walking the project wiki at wiki/, filtering by frontmatter, and citing sources on every claim. Pass --save to file the answer back as a wiki page.
---

Read and follow the operating contract at `wiki/schema/playbooks/query.md`.

**Question:** $ARGUMENTS

If `$ARGUMENTS` is empty, ask the user what they want to know.

**Workflow** (per the playbook):

1. Parse the question — identify topic, time scope, type filter, output shape.
2. Filter by frontmatter first — walk `wiki/<entity>/` directories matching the type filter; read frontmatter only; skip pages whose frontmatter excludes them.
3. Read full bodies of survivors in dependency order (decisions → meetings → topics → references).
4. Synthesize. Cite every factual claim with `[wiki/<entity>/<file>.md]` or `[wiki/raw/<file>]`.
5. Surface contradictions — name both sides if pages disagree; do not silently pick.
6. Surface gaps — say so when the wiki has nothing on the question, and offer to ingest fresh material.
7. If `--save` was passed (or the question explicitly asks to save), file the synthesis as a new page (`wiki/topics/<question-slug>.md` typically) with `derived_from:` frontmatter listing pages consulted, `status: draft`.

**Hard rules to respect:**

- **Cite every claim.** Uncited synthesis is forbidden. If you can't cite it, you don't know it from the wiki — say so.
- **Frontmatter filter before body read.** Don't open every page.
- **Don't paraphrase raw.** Quote the wiki page summaries; if a summary is wrong, that's an ingest fix, not a query fix.
- **Filing back is opt-in only.** Don't create wiki pages from queries unless explicitly asked.
- **`status: draft` on filed-back pages.** Never `accepted`.

**Report back:** answer first; then list the pages consulted (one line each).
