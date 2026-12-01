# Playbook — lint

Walk the wiki and report problems. Never auto-fix; the user
decides.

## Trigger

- User invokes `/wiki-lint` (Copilot prompt).
- User asks conversationally for a wiki health check.
- (Future, optional) git pre-commit hook runs lint and surfaces
  warnings.

## Inputs

- None required.
- Optional flags: `--type <type>` (only check one entity type),
  `--since <date>` (only check pages updated since), `--strict`
  (treat warnings as errors).

## Outputs

A markdown report that starts with the OKF linter's `RESULT:`
line and then lists each problem found, grouped by category. The
report can be saved to
`wiki/lint-report-<YYYY-MM-DD>.md` or shown inline.

## Steps

0. **Run the OKF linter.** From the project root, run
   `python3 .okf/okf-lint.py wiki` and keep its output. Its
   conformance and secrets findings are errors; its broken-link
   findings are warnings. If `.okf/okf-lint.py` or `python3` is
   missing, report an installation error and continue with the
   steps below.

1. **Walk all pages.** Read every `.md` file under `wiki/` (skip
   `wiki/raw/`, `wiki/schema/`, `wiki/log.md`,
   `wiki/tags.md`, `wiki/lint-report-*.md`).

2. **Validate frontmatter.** For each page:
   - Required fields present? (`id`, `type`, `status`, plus type-
     specific fields per template)
   - Field values valid? (`status` ∈ {draft, accepted, stale,
     archived}; `type` matches a known template; dates parseable)
   - `id` unique across the corpus?

3. **Validate citations.** For each page's `sources:` field:
   - Path exists?
   - URLs resolve? (optional; expensive — flag if not done)

4. **Validate cross-links.** For each markdown link to another
   wiki page:
   - Target file exists?
   - If link includes a heading anchor, does that heading exist?

5. **Find orphans.** Pages with zero inbound links from any other
   wiki page. (Some types are intentionally orphan-prone, e.g.,
   one-off references — but pages that ought to be cross-
   referenced and aren't are signal.)

6. **Find stale drafts.** Pages with `status: draft` and `updated`
   (or file mtime if no `updated` field) older than 14 days.
   Configurable threshold via `wiki/schema/lint.config.md` if
   present.

7. **Validate tag inventory.** For every tag used in any
   frontmatter:
   - Is it in `wiki/tags.md` Active (or System Tags)?
   - Conversely: tags in inventory's Active section that no page
     uses → demotion candidates.

8. **Find tag promotion candidates.** Tags in Active section
   that appear on more than ~10 pages → consider whether they
   warrant a topic page. Report as suggestion only.

9. **Find empty entity dirs.** Subdirs of `wiki/` that match a
   template type but contain no pages (only `.gitkeep`). Either
   the type is unused (consider removing) or it's seeded for
   future use (fine).

10. **Find templates without dirs.** Templates in
    `wiki/schema/templates/` whose corresponding `wiki/<type>/`
    dir doesn't exist.

11. **Surface contradictions.** Pages with frontmatter or body
    text that contradicts another page on the same subject. This
    is heuristic — agent flags suspicious patterns ("decision A
    says X; decision B on the same project says not-X"); user
    decides.

12. **Compose the report.** Start with the linter's `RESULT:`
    line from step 0, then group findings by category:
    - Errors: things that violate hard rules, including every
      okf-lint conformance or secrets finding
    - Warnings: things that need attention
    - Suggestions: things to consider
    - Stats: total page count, by type, by status

## Hard rules

- **Never auto-fix.** Lint reports; humans decide. This holds
  for okf-lint findings too.
- **okf-lint conformance and secrets findings are errors.** Its
  broken-link findings are warnings.
- **`status: draft` past threshold is a warning, not an error.**
  The user may have a reason.
- **No-source pages are an error**, not a warning. Cite-on-every-
  claim is non-negotiable.
- **Inventory desync is an error.** Tags in use without an
  inventory line should not survive a lint pass without being
  fixed.
- **Don't open `wiki/raw/`.** Raw is opaque; lint cares about
  the wiki layer's references to raw, not raw's contents.

## Report shape

```markdown
RESULT: FAIL ✗  (python3 .okf/okf-lint.py wiki)

# Wiki lint — 2026-04-29

## Stats
- 47 pages total
- decisions: 12 | meetings: 18 | topics: 7 | references: 10
- draft: 5 | accepted: 41 | stale: 1 | archived: 0

## Errors (4)

- okf-lint: `meetings/2026-04-23-pricing.md` — missing required `domain`
- `meetings/2026-04-22-vendor-call.md` — missing `sources:` field
- `decisions/2026-03-15-arch-shift.md` — broken link to
  `meetings/2026-03-14-arch-discussion.md` (target file missing)
- `wiki/tags.md` desync — tag `legacy` used by 4 pages but
  not in inventory

## Warnings (2)

- `decisions/2026-04-01-vendor-pick.md` — `status: draft`,
  18 days old (threshold 14)
- `topics/observability-stance.md` — orphan (zero inbound links)

## Suggestions (1)

- Tag `compliance` appears on 14 pages — consider promoting to
  a topic page at `wiki/topics/compliance.md`

## Findings list (full)
[expanded versions of above]
```

## Examples

### Standard lint

User: `/wiki-lint`

Agent:
1. Runs `python3 .okf/okf-lint.py wiki`: `RESULT: FAIL ✗` with
   one conformance failure.
2. Walks 47 pages.
3. Finds 4 errors (one from okf-lint), 2 warnings, 1 suggestion
   (as above).
4. Reports inline with the `RESULT:` line first. Asks if user
   wants the report saved to `wiki/lint-report-2026-04-29.md`.

### Scoped lint

User: `/wiki-lint --type decision --strict`

Agent:
1. Walks only `wiki/decisions/`.
2. Treats warnings as errors.
3. Reports failures; suggests no-fix actions.

## Failure modes

| Failure | What to do |
|---------|------------|
| Tag inventory file is missing | Hard error; user must restore or recreate. |
| A template references a field not in the page | Warning; user may have customized template after pages were written. |
| `.okf/okf-lint.py` or `python3` is missing | Report an installation error at the top of the report; continue with the other steps. |
| Lint runs in a partially-installed mix-in | Detect missing schema dirs; report as installation issue, not corpus issue. |
| User wants auto-fix | Refuse; explain that auto-fix is out of scope. Suggest `/wiki-retag` for taxonomic fixes. |
