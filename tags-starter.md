# Tags

Inventory of every tag used in this project's wiki frontmatter.
Maintained by the agent during `ingest` and `retag` operations.
The inventory is what prevents tag drift (`q2-review` vs
`Q2-Review` vs `q2review`).

## System Tags

Tags with hardcoded behavior in the schema. **User-edited only**;
the agent never adds or removes these. (None ship by default for
the project mix-in. The personal-wiki variant adds `private` here
to drive export routing — not relevant in a single-project
context.)

*(none)*

## Active

Tags currently in use, alphabetical, one line each:
`` - `tag-name` — short description ``

*(none — tags are added here as ingest and retag introduce them)*

## Deprecated

Tags retired or renamed. Format:
`` - <YYYY-MM-DD> — `old-name` — reason / replacement ``

*(none)*

---

## Convention reminders

- **Tag vs topic.** A tag is a one-word filter label. A topic
  warrants a prose page at `wiki/topics/<slug>.md`. Tags can
  graduate to topics; lint surfaces promotion candidates.
- **Naming.** Use `kebab-case`. Avoid abbreviations; if a tag
  needs disambiguation by year, include the year (e.g.,
  `2026-q2-review` not `q2-review`).
- **Description.** Keep one-line. If you find yourself writing
  more, the tag may want a topic page.
