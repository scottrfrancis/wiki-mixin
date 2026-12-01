# Template — project

A body of work with a goal, an owner and an end state: a workstream, an engagement phase, a
migration. Other pages point here through their `projects:` field.

Compare to **topic**: a topic is an idea that develops over time. A project is work that
starts, runs and finishes, with people and decisions attached.

## Filename

`wiki/projects/<slug>.md`

Example: `wiki/projects/billing-migration.md`

## Frontmatter

```yaml
---
id: PROJECT-<slug>
type: project
status: draft           # draft | accepted | stale | archived
visibility: private     # public | family | private | sensitive; default from wiki/index.md
domain: <project-domain> # copy from wiki/index.md, e.g. client:acme
display_name: ""        # how the project is referred to in wiki prose
aliases: []             # code names, ticket prefixes, older names
phase: ~                # e.g. discovery | build | run | closed
owner: ~                # canonical display_name of the accountable person
people: []              # person pages involved
topics: []              # topic pages this project engages
tags: []                # filter labels (must exist in wiki/tags.md)
sources: []             # raw paths, URLs, or other wiki pages
---
```

Required: `id`, `type`, `status`, `visibility`, `domain`, `display_name`.

## Body structure

```markdown
# <Project name>

## Goal

<One paragraph: what done looks like and why it matters.>

## Status

<Current phase and the latest meaningful change, with a citation.>

## Decisions

- [DECISION-2026-04-29-postgres-over-mongo](../decisions/2026-04-29-postgres-over-mongo.md)

## Timeline

<Dated entries, newest first. Each cites the meeting or source.>

- 2026-04-29: <event> ([meetings/2026-04-29-vendor-sync.md](../meetings/2026-04-29-vendor-sync.md))

## Open questions
```

## Conventions

- **Don't create projects during ingest.** Ingest flags a new project name and the user
  creates the page, the same as for people and topics.
- **Canonical names with aliases.** Match incoming mentions against `display_name` and
  `aliases`, as for person pages.
- **Timeline is append-only by convention.** Correct a wrong entry in place and cite the
  correcting source.
