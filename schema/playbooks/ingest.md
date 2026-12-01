# Playbook — ingest

Read a new piece of raw input (a paste, a dropped file, an
attachment), identify what kind of artifact it is, produce one or
more wiki pages from it, cross-link them, and append a log line.

## Trigger

- User invokes `/wiki-ingest` (Copilot prompt) and pastes content
  in chat.
- User drops a file into `wiki/raw/` and asks the agent to ingest
  it.
- User names a file path or URL and asks the agent to ingest it.

## Inputs

- The raw content (text, file path, or URL).
- Optional: hints from the user about what kind of artifact it is
  (`"this is a meeting note"`, `"file this under decisions"`).

## Outputs

- One or more pages under `wiki/<type>/<filename>.md` with
  frontmatter, body, and citations.
- Updated cross-links on any existing wiki pages this content
  touches.
- A new line appended at the **top** of `wiki/log.md`.
- For pasted content: optionally a copy preserved at
  `wiki/raw/paste-<ISO8601>.md` so wiki pages can cite it.

## Steps

1. **Identify the artifact type.** Read the content. Decide which
   type fits. Ingest creates `decision`, `meeting` and
   `reference` pages, plus any custom types installed in
   `wiki/schema/templates/`. A new `person`, `project` or
   `topic` is flagged for the user, who creates it (step 5).
   If the type is ambiguous, **ask the user** before
   proceeding; do not guess.

2. **Preserve the source if it's a paste.** Pastes are lossy
   relative to a file drop because there's no provenance. Save
   the paste to `wiki/raw/paste-<ISO8601>.md` (using the current
   UTC timestamp) so wiki pages can cite it. Skip this step if
   the user explicitly asks for ephemeral ingestion.

3. **Read the matching template.** Open
   `wiki/schema/templates/<type>.md`. The frontmatter section
   defines required fields; the body section is the structure to
   produce.

4. **Generate the wiki page.**
   - Filename: for entities that scope by date (`meeting`,
     `decision`), use `<YYYY-MM-DD>-<slug>.md`. For entities that
     scope by name (`topic`, `reference`, `person`, `project`),
     use `<slug>.md`.
   - Frontmatter: fill all required fields. New pages start
     `status: draft`. Set `sources:` to the raw path or URL.
   - `visibility` and `domain`: copy both from the frontmatter
     of `wiki/index.md`, replacing the template's
     `<project-domain>` placeholder. Never leave the placeholder
     in a page. You may raise visibility when the source calls
     for it (`private` to `sensitive`); never lower it below the
     `wiki/index.md` default without asking the user.
   - Body: follow the template structure. Be terse; the page is
     the *compiled synthesis*, not the transcript.

5. **Cross-link aggressively.** If the content mentions other
   entities (people, projects, topics, prior decisions), find
   their existing wiki pages and link them. Update those pages'
   timelines/references where appropriate. Do **not** create new
   entity pages during ingest — flag them for the user instead.

6. **Canonicalize names.** Wiki pages use the canonical
   `display_name` from each entity's own page. Match
   `display_name`, `full_name`, or `aliases`. Auto-correct
   silently when matched. Flag unknowns for the user.

7. **Update tag inventory.** If the new page uses any tag, ensure
   that tag has an entry in `wiki/tags.md` (Active section). New
   tag → add a one-line description. Never silently introduce a
   tag without inventorying it.

8. **Append a log line.** At the top of `wiki/log.md`, prepend:
   ```
   <YYYY-MM-DD> ingested <artifact-id>; <one-line side effect>.
   ```
   Example:
   ```
   2026-04-29 ingested MEETING-2026-04-29-vendor-sync; cross-linked 3 people, 1 project, added 1 decision draft.
   ```

9. **Run the linter.** From the project root, run
   `python3 .okf/okf-lint.py wiki`. Fix conformance failures on
   pages written in this ingest. Report any other failure, such
   as a secrets finding or a page this ingest did not write,
   without fixing it. If `python3` or the script is missing,
   say so in the report.

10. **Report to the user.** Summarize: what page(s) were created,
    what existing pages were updated, what entities you flagged
    as unknown for follow-up, and the linter's `RESULT:` line.

## Hard rules

- **Cite the source on every claim.** Frontmatter `sources:`
  field is mandatory and points at the raw path or URL.
- **Never modify files in `wiki/raw/`.** Raw is immutable.
- **Never create `person`, `project`, or `topic` pages during
  ingest** if those entity types are configured. Flag them for
  follow-up; let the user create them deliberately. (Prevents
  typos and one-off mentions becoming orphan pages.) When the
  user explicitly asks in a follow-up turn — "create the person
  page for Sandra" — the agent creates it. The rule is
  no-creation-*during-ingest*, not no-creation-ever.

  This rule does **not** apply to `decision`, `meeting`, or
  `reference` pages — those are content artifacts produced from
  the input itself, not cross-cutting entity pointers.
- **`status: draft` on every new page.** The user promotes to
  `accepted` after review.
- **Every page carries `visibility` and `domain`**, copied from
  `wiki/index.md` (step 4).
- **One artifact may produce multiple pages.** A meeting can also
  produce a decision page if a decision was made; create both and
  cross-link. A reference with enough material for a topic page
  gets the topic flagged for the user, like any other topic.
- **If the artifact doesn't fit any configured type, ask.** Don't
  invent a new entity type; surface the question. The user may
  add a template later or decide the artifact belongs in raw-only.
- **Don't paraphrase raw on read.** The wiki summarizes once at
  ingest. If the summary is wrong, fix it; don't re-summarize on
  the fly during query.

## Examples

### Pasted meeting transcript

User: `/wiki-ingest`
Pastes a 2-page transcript of a vendor sync meeting.

Agent:
1. Saves paste to `wiki/raw/paste-2026-04-29T14-22-08.md`.
2. Identifies as `meeting` type.
3. Creates `wiki/meetings/2026-04-29-vendor-sync.md` with
   participants, projects, topics extracted, status: draft,
   `visibility` and `domain` copied from `wiki/index.md`,
   sources cite the paste.
4. Notices the meeting decided to switch from MongoDB to
   PostgreSQL. Creates `wiki/decisions/2026-04-29-postgres-over-mongo.md`
   draft, links from the meeting page.
5. Notices `Sandra Chen` — already in `wiki/people/sandra-chen.md`.
   Adds the meeting to her timeline. Notices `Marcus Wei` — new
   name, no person page. Flags for user: "Create a person page
   for `Marcus Wei`? (affiliation, role unknown — please confirm
   before I create.)"
6. Notices `Database migration` — no topic page yet (and `topic`
   is in the active type set). Flags for user: "Create a topic
   page for `database-migration`?"
7. Appends log line.
8. Runs `python3 .okf/okf-lint.py wiki` (`RESULT: PASS ✓`) and
   reports.

### File drop

User: drops `vendor-roadmap-2026.pdf` into `wiki/raw/` and says
"ingest this."

Agent:
1. Reads the PDF (or asks for OCR/extraction if needed).
2. Identifies as `reference` type — external document, not a
   meeting or a decision.
3. Creates `wiki/references/vendor-roadmap-2026.md` with TL;DR,
   why-it-matters-here, highlights with citations,
   `sources: [raw/vendor-roadmap-2026.pdf]`, status: draft.
4. Cross-links to any project pages mentioned.
5. Appends log line, runs the linter, reports.

## Failure modes

| Failure | What to do |
|---------|------------|
| Type ambiguous | Ask the user; do not guess. |
| Required template fields can't be filled from content | Leave them empty in frontmatter; flag in the report so the user can fill in. `visibility` and `domain` are the exception: they always come from `wiki/index.md`. |
| `wiki/index.md` is missing or has no `domain` | Ask the user for the domain; do not leave `<project-domain>` in a page. |
| Multiple entities collide on display_name (two `Sam`s) | Ask which one; update aliases on the chosen page. |
| Source is too long for one wiki page | Produce a TL;DR page and cite the raw; do not split into multiple pages just to avoid length. |
| Agent uncertain whether to create a new entity | Flag for user; do not create. |
