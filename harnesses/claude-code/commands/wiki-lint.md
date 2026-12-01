---
description: Run okf-lint, then walk the project wiki at wiki/ and report problems — broken links, missing sources, stale drafts, tag desync, orphans. Never auto-fixes.
---

Read and follow the operating contract at `wiki/schema/playbooks/lint.md`.

**Flags from invocation:** $ARGUMENTS

Supported flags (per the playbook): `--type <type>` (limit to one entity type), `--since <date>` (only check pages updated since), `--strict` (treat warnings as errors).

**Workflow** (per the playbook):

0. Run `python3 .okf/okf-lint.py wiki` from the project root and keep its output. Conformance and secrets findings are errors; broken-link findings are warnings. If the script or `python3` is missing, report an installation error and continue.
1. Walk all `.md` files under `wiki/`, skipping `wiki/raw/`, `wiki/schema/`, `wiki/log.md`, `wiki/tags.md`, and any prior `wiki/lint-report-*.md`.
2. Validate frontmatter — required fields present, values valid, `id` unique across the corpus.
3. Validate citations — `sources:` paths exist.
4. Validate cross-links — every wiki-internal link's target exists; heading anchors resolve.
5. Find orphans — pages with zero inbound links (some types are intentionally orphan-prone; surface but don't always treat as error).
6. Find stale drafts — `status: draft` older than 14 days (configurable).
7. Validate tag inventory — every tag in any frontmatter has an `Active` (or `System Tags`) line in `wiki/tags.md`. Conversely: `Active` tags with zero uses are demotion candidates.
8. Find tag promotion candidates — tags on more than ~10 pages may warrant a topic page.
9. Find empty entity dirs and templates without dirs.
10. Surface contradictions — heuristic; flag suspicious patterns for the user to decide.
11. Compose the report: the linter's `RESULT:` line at the top, then Errors / Warnings / Suggestions / Stats. Include the linter's output.

**Hard rules to respect:**

- **Never auto-fix.** Lint reports; humans decide. Suggest `/wiki-retag` for taxonomic fixes.
- **No-source pages are an error.** Cite-on-every-claim is non-negotiable.
- **Inventory desync is an error.**
- **Don't open `wiki/raw/`.**

**Report back:** the lint report inline, `RESULT:` line first. Ask the user whether to save to `wiki/lint-report-<YYYY-MM-DD>.md`.
