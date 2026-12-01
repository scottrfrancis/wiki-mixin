# Template — reference

An external source you read or watched: an article, paper, book
chapter, internal RFC from another team, talk, podcast, vendor
doc. The wiki page captures what's worth remembering and why it
matters here.

## Filename

`wiki/references/<slug>.md`

Example: `wiki/references/martin-fowler-polyglot-persistence.md`

## Frontmatter

```yaml
---
id: REFERENCE-<slug>
type: reference
status: draft           # draft | accepted | stale | archived
visibility: private     # public | family | private | sensitive; default from wiki/index.md
domain: <project-domain> # copy from wiki/index.md, e.g. client:acme
date_read: 2026-04-29   # when this was added to the wiki
url: ~                  # source URL if applicable
authors: []
publication: ~          # journal, blog name, podcast name, internal team
year: ~                 # publication year if applicable
tags: []                # filter labels (must exist in wiki/tags.md)
sources: []             # raw paths if a copy is preserved (e.g., raw/<file>.pdf)
projects: []            # which projects this reference informs
topics: []              # which topics this reference contributes to
---
```

Required: `id`, `type`, `status`, `visibility`, `domain`, `date_read`. Plus enough source
metadata to find the original (`url` or `sources`).

## Body structure

```markdown
# <Reference title>

**Authors**: <comma-separated>
**Publication**: <if applicable>
**URL**: <if applicable>
**Read on**: 2026-04-29

## TL;DR

<Three sentences max. The "if-someone-asks-what-this-is" answer.>

## Why this matters here

<One paragraph: how this connects to the project. What problem
it speaks to, what decision it informs, what topic it advances.>

## Highlights

<Quoted passages or key claims. Each one cited so a reader can
verify against the source.>

> <quote> — [§ 3.2]

> <quote> — [§ 5]

## Notes

<Your synthesis: what you take from this beyond the quotes.>

## Cross-links

<Wiki pages that should reference this.>

- [topics/database-choice.md](../topics/database-choice.md)
- [decisions/2026-04-29-postgres-over-mongo.md](../decisions/2026-04-29-postgres-over-mongo.md)
```

## Conventions

- **TL;DR is a hard three-sentence cap.** Forces precision and
  makes references skimmable on hover.
- **"Why this matters here" is mandatory.** A reference page
  with no project-relevant connection is a bookmarks app, not a
  wiki. If the connection is "I'll come back to this," that's a
  todo, not a wiki page.
- **Highlights cite the source location.** Section number, page
  number, timestamp — whatever lets the next reader find the
  passage. Without it, the wiki page becomes the source of
  truth, which defeats provenance.
- **Preserve the source if possible.** Save the PDF, archive the
  URL, transcribe the talk — store at `wiki/raw/<filename>` and
  cite. URLs rot.
- **Reference pages are durable.** Unlike meetings (event-shaped),
  references age well — they remain useful as long as the source
  remains useful. `status: stale` is for references whose subject
  has been overtaken; rare.
- **Don't create reference pages during ingest unless the source
  is genuinely substantive.** A passing mention of an article in
  a meeting doesn't earn a reference page. Reading the article
  and finding it informs project decisions does.
