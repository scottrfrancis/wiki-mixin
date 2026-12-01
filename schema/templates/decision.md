# Template — decision

A material decision worth its own page. Comparable in spirit to an
ADR (Architecture Decision Record), but broader: includes product
decisions, process decisions, vendor selections, scope cuts.

## Filename

`wiki/decisions/<YYYY-MM-DD>-<slug>.md`

Example: `wiki/decisions/2026-04-29-postgres-over-mongo.md`

## Frontmatter

```yaml
---
id: DECISION-2026-04-29-<slug>
type: decision
status: draft           # draft | accepted | superseded | reversed
visibility: private     # public | family | private | sensitive; default from wiki/index.md
domain: <project-domain> # copy from wiki/index.md, e.g. client:acme
date: 2026-04-29
deciders: []            # who participated in the decision
participants: []        # broader list, including informants
projects: []            # which project pages this affects
topics: []              # which topic pages this contributes to
tags: []                # filter labels (must exist in wiki/tags.md)
sources: []             # raw paths, URLs, or other wiki pages
supersedes: ~           # decision id this replaces
superseded_by: ~        # decision id that replaces this
---
```

Required: `id`, `type`, `status`, `visibility`, `domain`, `date`, `sources`. Others optional
but encouraged.

## Body structure

```markdown
# <Decision title — short, declarative>

## Context

<Why this decision was needed. The forces in play. The constraints.
Two to four sentences. Cite the meeting or reference that surfaced
the need.>

## Decision

<What was decided. One paragraph; declarative voice.>

## Rationale

<Why this and not the alternatives. Two to four sentences. Cite
sources.>

## Consequences

<What changes as a result. Code paths, processes, downstream
decisions. Bullets are fine.>

## Alternatives considered

<A short table or list of options that were on the table and why
they weren't chosen. One line per alternative.>

| Alternative | Why not |
|-------------|---------|
| <option A>  | <reason> |
| <option B>  | <reason> |

## Follow-ups

<Concrete actions this decision triggers — migrations, doc
updates, communications, deprecations. Owner + due date if known.>

- [ ] <action> — <owner> — <due>
```

## Conventions

- **One decision per page.** If a meeting produces three
  decisions, that's three decision pages, all linked from the
  meeting page.
- **Title is declarative.** "Postgres over Mongo for transactional
  services" — not "Database Decision" or "Q2 DB Discussion."
- **Status starts `draft`.** User promotes to `accepted` after
  review. `superseded` and `reversed` reflect later history.
- **Cite sources.** A decision without sources is a hallucination
  risk. Even "as discussed in standup" is better than nothing.
- **Cross-link from meetings.** When ingest produces a decision
  from a meeting, the meeting page lists it under "Decisions
  made," and the decision page cites the meeting in `sources:`.
- **Supersession is a chain, not a delete.** When a decision is
  reversed or replaced, set `superseded_by:` on the old page and
  `supersedes:` on the new. Don't delete the old.
