# Template — meeting

A conversation, recorded or pasted, that produced a wiki page.
Captures what was discussed, what was decided, and what to do next.

## Filename

`wiki/meetings/<YYYY-MM-DD>-<slug>.md`

Example: `wiki/meetings/2026-04-29-vendor-sync.md`

## Frontmatter

```yaml
---
id: MEETING-2026-04-29-<slug>
type: meeting
status: draft           # draft | accepted | stale | archived
visibility: private     # public | family | private | sensitive; default from wiki/index.md
domain: <project-domain> # copy from wiki/index.md, e.g. client:acme
date: 2026-04-29
participants: []        # canonical names; new names → flag during ingest
projects: []            # project pages this meeting touched
topics: []              # topic pages this meeting touched
decisions: []           # ids of decision pages this meeting produced
tags: []                # filter labels (must exist in wiki/tags.md)
sources: []             # raw paths to transcripts, paste files, or notes
---
```

Required: `id`, `type`, `status`, `visibility`, `domain`, `date`, `sources`.

## Body structure

```markdown
# <Meeting title>

**Date**: 2026-04-29
**Participants**: <comma-separated canonical names>
**Context**: <one-line — why this meeting happened>

## Notes

<Bulleted takeaways, not transcript-style. The wiki page is the
*synthesis*, not the recording. Cite the raw source for the
transcript itself.>

- <Topic 1 covered: takeaway>
- <Topic 2 covered: takeaway>

## Decisions made

<List, with links to the full decision page(s) for each.>

- [DECISION-2026-04-29-postgres-over-mongo](../decisions/2026-04-29-postgres-over-mongo.md)

## Action items

<Concrete to-dos. Owner and due where known.>

- [ ] <action> — <owner> — <due>

## Open questions

<Questions surfaced but not resolved. These often seed future
meetings or topics.>
```

## Conventions

- **Title is descriptive.** "Vendor sync — pricing and rollout
  scope" — not "Meeting" or "Tuesday call."
- **Notes are synthesis, not transcript.** Transcript lives in
  `wiki/raw/`; the meeting page extracts what matters. If
  someone needs the transcript, the cite-source link gets them
  there.
- **Decisions are separate pages.** A meeting that decides
  something produces a decision page; the meeting page links to
  it under "Decisions made." Don't bury decisions in meeting
  prose where they're invisible to a decision-scoped query.
- **Action items as task list.** GitHub-flavored markdown
  checkboxes work in most renderers and are grep-able.
- **Cross-link participants and projects.** Participant names
  link to person pages (if `people/` is enabled); project names
  link to project pages.
- **Open questions are signal.** They flag work for future
  meetings or seed topic pages.
