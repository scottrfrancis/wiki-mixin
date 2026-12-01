# Template — person

Anyone who matters to the project: stakeholders, decision-makers,
sponsors, advisors, vendor PMs, customer contacts, internal
partners outside the dev team. Not codebase contributors —
they're already tracked by git.

A person page accumulates the meetings they appeared in, the
decisions they influenced, the topics they care about, and the
project-relevant context (preferences, working style, history)
the agent should remember.

## Filename

`wiki/people/<slug>.md`

Example: `wiki/people/sandra-chen.md`

## Frontmatter

```yaml
---
id: PERSON-<slug>
type: person
status: draft           # draft | accepted | stale | archived
visibility: private     # public | family | private | sensitive; default from wiki/index.md
domain: <project-domain> # copy from wiki/index.md, e.g. client:acme
kind: human             # human | synthetic | fictitious
display_name: ""        # how this person is referred to in wiki prose
full_name: ""           # formal version if different from display_name
aliases: []             # nicknames, transcript transcription errors, prior names
affiliation: ""         # org or team they're with (e.g., "Acme Corp", "Internal — Platform Team")
role: ""                # their function (e.g., "VP Engineering", "Vendor PM", "Decision-maker")
projects: []            # project pages they're involved in
tags: []                # filter labels (must exist in wiki/tags.md)
sources: []             # raw paths or wiki pages where first mentioned
# contact:              # optional — uncomment if relevant; mind project sensitivity
#   email: ~
#   slack: ~
---
```

Required: `id`, `type`, `status`, `visibility`, `domain`, `kind`, `display_name`. Others
optional but encouraged for any active stakeholder.

## Body structure

```markdown
# <Display Name>

**Affiliation**: <org>
**Role**: <function>

## Summary

<One paragraph: who this person is in the context of this project,
why they matter, what they're decisive on. Updated as the
relationship evolves.>

## Timeline

<Auto-maintained by ingest. Each line: date — wiki page where
this person appeared — one-line summary of their contribution.>

- 2026-04-29 — [meetings/2026-04-29-vendor-sync.md](../meetings/2026-04-29-vendor-sync.md) — pushed for PostgreSQL adoption

## Notes

<Free-form: things to remember about working with this person —
preferences, working style, history, sensitivities, decisions
they own. The "second-brain" surface.>

## Cross-links

<Wiki pages that mention this person beyond the timeline —
decisions they're cited as deciders on, topics they advocate
for, references they authored.>
```

## Conventions on `kind`

- **`human`** (default) — actual people, real or potential. The
  vast majority of person pages.
- **`synthetic`** — AI assistants the project uses as recurring
  collaborators with their own personas. Set `affiliation` to
  the platform (e.g., "OpenAI / GPT-4o", "Anthropic / Claude").
  Useful when a project leans on a named AI agent enough to
  track its contributions distinctly.
- **`fictitious`** — Personas referenced in materials but not
  real (literary characters, hypothetical users in product
  design, story characters in scripts). Carries the same
  display-name/aliases discipline.

If `kind` is irrelevant to your project, set everyone to `human`
and ignore the field. The discipline only matters when synthetics
or fictitious personas are common enough to need tracking.

## Conventions

- **Display name is the canonical form.** Whatever Scott (or
  whoever the user is) actually calls the person in conversation
  — `Priya R.`, not `priya.raganathan@example.com`. Use this
  form everywhere in wiki prose.
- **Aliases catch transcript noise.** Pocket transcribes "Priya"
  as "Priscilla" sometimes; add `Priscilla` to aliases. The
  ingest playbook auto-corrects to display_name.
- **Affiliation when known, blank when not.** Stakeholders
  outside the host org are often best-known by their company;
  internal stakeholders by their team.
- **Don't create person pages during ingest.** Ingest of a
  meeting flags new people for the user to confirm and create
  deliberately. (This prevents typos and one-off mentions
  becoming orphan person pages.) The user can ask the agent to
  create the flagged page in a follow-up turn — that's
  user-directed, not ingest-driven.
- **Timeline is append-only.** Don't rewrite history; the
  timeline is a record of where this person showed up. If a
  meeting page is deleted, the timeline entry can be marked
  `(meeting page removed)` but not silently dropped.
- **Privacy posture.** Stakeholders' contact info is sensitive
  in many client contexts. Default template leaves
  `contact:` commented; uncomment per project. If the project
  repo is public-origin, treat any wiki/people page as
  potentially sensitive.
