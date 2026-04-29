# Playbook — retag

Adjust `tags`, `projects`, or other taxonomic frontmatter on
existing wiki pages. Maintain `wiki/tags.md` as the inventory.

## Trigger

- User invokes `/wiki-retag` (Copilot prompt) with an instruction.
- User asks conversationally to add, remove, rename, or merge
  tags.

## Inputs

A natural-language instruction such as:
- `add tag urgent to all decisions about portal auth`
- `rename tag q2-review to 2026-q2-review`
- `merge tags db-migration and database-migration into database-migration`
- `remove tag draft-spike from references/notes-on-vector-dbs.md`

## Outputs

- Updated frontmatter on the affected pages.
- Updated `wiki/tags.md` inventory (new lines for new tags;
  Deprecated section entries for removed/renamed tags with date
  and reason).
- A new line in `wiki/log.md` describing the operation.

## Steps

1. **Parse the instruction.** Identify the operation:
   - **Add tag**: which tag, to which scope of pages?
   - **Remove tag**: which tag, from which pages?
   - **Rename tag**: from → to.
   - **Merge tags**: list → single canonical.

2. **Resolve the scope.** Translate "all decisions about portal
   auth" into a concrete page list using frontmatter and content
   matching. Confirm the list with the user before editing if
   the count is more than ~5 pages.

3. **Edit frontmatter, not body.** Tag changes are frontmatter-
   only. Don't rewrite prose. (Exception: if the operation is
   a rename and tags appear in body prose, flag them for the user
   to decide on a separate edit.)

4. **Update `wiki/tags.md`.** The inventory has two sections (or
   three with System Tags):
   - `## System Tags` (project-defined, hardcoded behavior)
   - `## Active` (tag-name + one-line description, alphabetical)
   - `## Deprecated` (date — tag-name — reason)

   Operations:
   - **Add tag**: ensure a line exists in `Active`. If it doesn't,
     add `` - `tag-name` — short description ``. Ask the user
     for the description if the tag is new.
   - **Remove tag**: if the tag is now used by zero pages, move
     its line to `Deprecated` with today's date and reason.
   - **Rename tag**: replace the `Active` line with the new name;
     add a `Deprecated` line for the old name pointing at the new.
   - **Merge tags**: keep one `Active` line for the canonical
     name; move others to `Deprecated` pointing at the canonical.

5. **Append a log line.** At the top of `wiki/log.md`:
   ```
   <YYYY-MM-DD> retagged <count> pages; <operation summary>.
   ```

6. **Report to the user.** List affected pages (or a count if
   long) and the inventory changes.

## Hard rules

- **Confirm scope before bulk edits.** If the operation touches
  more than 5 pages, list them and ask before editing.
- **Tags are frontmatter-only by default.** Don't search-and-
  replace in body prose. Flag prose mentions for separate
  decision.
- **The inventory is canonical.** Every tag in use must appear
  in `wiki/tags.md` Active (or System Tags). After any operation,
  validate this — every distinct tag in any frontmatter must
  resolve to an inventory line.
- **System Tags are user-only.** Don't add or remove System Tags
  via retag. They imply schema/playbook changes; the user
  handles them deliberately.
- **`private` and other behavior-driving tags**: if the project
  has tags that drive routing (e.g., `private` to suppress an
  export), retagging triggers the routing change. Flag the
  side-effect in the report.

## Examples

### Add a tag to a scope

User: `/wiki-retag add tag deprecated to all references that mention REST-only APIs`

Agent:
1. Walks `wiki/references/`, content-matches "REST-only" or
   similar phrases.
2. Finds 3 pages: `wiki/references/api-design-2024.md`,
   `wiki/references/rest-vs-graphql.md`,
   `wiki/references/legacy-portal-rfc.md`.
3. Lists them, asks user to confirm.
4. After confirm: adds `deprecated` to each page's `tags:` array.
5. Updates `wiki/tags.md` Active section if `deprecated` not
   already there. Asks user for the description, e.g.,
   ` - `deprecated` — content reflects deprecated patterns or APIs `.
6. Appends log line.

### Rename

User: `/wiki-retag rename tag q2-review to 2026-q2-review`

Agent:
1. Walks all pages, finds 7 with `q2-review` in frontmatter.
2. Renames in each.
3. Updates `wiki/tags.md`: removes `q2-review` from Active,
   adds `2026-q2-review` to Active, adds Deprecated entry:
   `2026-04-29 — q2-review — renamed to 2026-q2-review for clarity (next year's Q2 needs disambiguation)`.
4. Appends log line.

### Merge

User: `/wiki-retag merge db-migration and database-migration into database-migration`

Agent:
1. Walks pages with either tag. Finds 4 with `db-migration`,
   2 with `database-migration`.
2. Adds `database-migration` to all 4 with `db-migration` and
   removes `db-migration`. The 2 with `database-migration`
   already have it; no change.
3. Updates `wiki/tags.md`: keeps `database-migration` Active line,
   removes `db-migration` Active line, adds Deprecated entry
   pointing at `database-migration`.
4. Appends log line.

## Failure modes

| Failure | What to do |
|---------|------------|
| Scope ambiguous (which "auth" — internal or portal?) | Ask for clarification; don't guess. |
| User asks to edit System Tags | Refuse; explain System Tags are user-only. |
| Tag has 0 uses but the user adds it without a target page | Add inventory line; flag that no pages currently use it. |
| Inventory file has manual edits that conflict with retag | Show the conflict; user decides. |
| Tag in body prose found during rename | Flag with line numbers; do not auto-edit prose. |
