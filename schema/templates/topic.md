# Template — topic

A recurring subject worth its own page — a place to accumulate
thinking that crosses meetings, decisions, and references.

Compare to **tag**: a tag is a one-word label for filtering. A
topic is a prose page where understanding develops over time.

## Filename

`wiki/topics/<slug>.md`

Example: `wiki/topics/database-choice.md`

## Frontmatter

```yaml
---
id: TOPIC-<slug>
type: topic
status: draft           # draft | accepted | stale | archived
visibility: private     # public | family | private | sensitive; default from wiki/index.md
domain: <project-domain> # copy from wiki/index.md, e.g. client:acme
created: 2026-04-29
updated: 2026-04-29
tags: []                # filter labels (must exist in wiki/tags.md)
sources: []             # raw paths, URLs, other wiki pages
derived_from: []        # if filed back from a query, list pages it synthesized
---
```

Required: `id`, `type`, `status`, `visibility`, `domain`, `created`, `updated`.

## Body structure

```markdown
# <Topic title>

## Summary

<One paragraph: what this topic is and why it matters in this
project. Updated as understanding evolves.>

## Notes

<Accumulating notes, ordered by date or by sub-topic. Each note
cites its source.>

### <Sub-heading or date>

<note text — [meetings/2026-04-29-vendor-sync.md]>

## Cross-links

<Pages that engage with this topic. Auto-maintained by ingest;
hand-edited as needed.>

- [decisions/2026-04-29-postgres-over-mongo.md](../decisions/2026-04-29-postgres-over-mongo.md)
- [references/martin-fowler-polyglot-persistence.md](../references/martin-fowler-polyglot-persistence.md)

## Open questions

<Questions about this topic that are still alive. Often seed
future decisions.>
```

## Conventions

- **Topics are about ideas, not events or artifacts.**
  "Database choice" is a topic. "Q2 vendor selection" is a
  meeting (or a decision). "PostgreSQL" is a reference (the
  technology) or a tag.
- **Don't create topics during ingest.** Ingest can flag
  candidates, but topic pages are deliberate — the human
  decides when there's enough material to warrant a prose page.
- **Tag promotion path.** A heavily-used tag with prose-worthy
  ideas earning a topic page is the upgrade path. Lint surfaces
  promotion candidates.
- **Summaries change.** The summary paragraph is the most
  edited part; it reflects the current understanding. The notes
  section is append-only by convention; old understandings are
  preserved.
- **Cross-links are the spine.** A topic page with no cross-
  links is an orphan. Lint flags this.
- **`derived_from:` for query-fed topics.** When `/wiki-query
  --save` files a synthesis as a topic, list the pages it drew
  from — preserves provenance through the synthesis layer.
