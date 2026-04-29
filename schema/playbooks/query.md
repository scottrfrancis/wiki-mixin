# Playbook — query

Answer a question by walking the wiki, filtering by frontmatter,
synthesizing across pages, and citing sources. Optionally file
good answers back as new wiki pages.

## Trigger

- User invokes `/wiki-query` (Copilot prompt) with a question.
- User asks a question conversationally and the agent recognizes
  it as a wiki query.

## Inputs

- A natural-language question. May be open-ended ("what's our
  position on X?") or scoped ("what did we decide about Y in
  Q2?").

## Outputs

- A direct answer with **citations** (wiki page paths and/or raw
  file paths) on every claim.
- Optionally: a new wiki page filing the answer back into the
  corpus (user opt-in or per-query flag).

## Steps

1. **Parse the question.** Identify:
   - Topic / subject (what concept, person, project, decision)
   - Time scope (last week, Q2, since the kickoff, all-time)
   - Type filter (only decisions, only meetings, anything)
   - Output shape (terse fact, list, narrative summary)

2. **Filter by frontmatter.** Walk `wiki/` directories that fit
   the type filter. Read frontmatter only at first; skip pages
   whose frontmatter excludes them (wrong project, wrong date
   range, status: archived).

3. **Read full bodies of survivors.** Open the pages that passed
   the frontmatter filter. Read in dependency order: decisions
   first (load-bearing), meetings next, topics for context,
   references last.

4. **Synthesize.** Produce a coherent answer. Each factual claim
   must cite a specific page or raw source. Cite as
   `[meetings/2026-04-29-vendor-sync.md]` or
   `[raw/paste-2026-04-29T14-22-08.md]`.

5. **Surface contradictions.** If two wiki pages disagree, name
   both and flag the disagreement. Do not silently pick one.
   Flagging contradictions feeds back into the next lint cycle.

6. **Surface gaps.** If the wiki has nothing on the question, say
   so. "I have no wiki coverage on X. The closest pages are Y and
   Z, which mention it in passing." Then offer to ingest fresh
   material if the user has any.

7. **Optionally file the answer back.** If the user adds
   `--save` (or the prompt asks "save this as a wiki page"),
   create `wiki/topics/<question-slug>.md` (or another fitting
   type) with the synthesis, citations, and a `derived_from:`
   frontmatter field pointing at the pages consulted. Status:
   draft.

8. **Report to the user.** Answer first; then list the pages
   consulted (one line each).

## Hard rules

- **Cite every claim.** Uncited synthesis is forbidden. If you
  can't cite it, you don't know it from the wiki — say so.
- **Frontmatter filtering before body reading.** Don't open
  every page. The wiki is grep-able by design; use it.
- **Don't paraphrase raw.** Quote wiki page summaries; if those
  summaries are wrong, that's an ingest fix, not a query fix.
- **Surface contradictions; never silently pick.** Two-sources-
  disagree is a finding, not a problem to hide.
- **Filing back is opt-in.** Do not create wiki pages from
  queries unless the user asks. Otherwise the corpus grows by
  agent default, which destroys the curated-by-the-user invariant.
- **`status: draft` on filed-back pages.** User promotes to
  `accepted` after review, same as any ingest output.

## Examples

### Scoped query

User: `/wiki-query what did we decide about authentication for
the new portal in Q2?`

Agent:
1. Filters: type = decision, project = portal (if such a project
   page exists), date in 2026-04-01..2026-06-30.
2. Finds `wiki/decisions/2026-05-12-portal-auth-oauth-vs-saml.md`,
   `wiki/decisions/2026-06-01-portal-mfa-required.md`.
3. Reads both. Cross-references the decisions to the meetings
   that produced them.
4. Answers: "Two decisions, both accepted: OAuth chosen over SAML
   for new-portal authentication on 2026-05-12 [decisions/2026-05-12-portal-auth-oauth-vs-saml.md]
   ..., and MFA made mandatory on 2026-06-01 [decisions/2026-06-01-portal-mfa-required.md]
   ...."
5. Lists both pages consulted.

### Open-ended query with gap

User: `/wiki-query what's our stance on observability vendors?`

Agent:
1. Filters: searches for "observability" mentions in topics,
   decisions, meetings.
2. Finds nothing matching. Closest hits: a decision on logging
   format from 2026-02 and a meeting that mentioned Datadog in
   passing.
3. Answers: "No wiki coverage on observability vendor selection.
   The closest signals are a 2026-02 logging-format decision and
   a single Datadog mention in a 2026-03 meeting. Want me to
   ingest something fresh?"

### Save-back

User: `/wiki-query --save what's our stance on database choice
for new services? Save the answer as a topic.`

Agent:
1. Walks decisions filtered by topic = database.
2. Synthesizes: "Default is PostgreSQL for transactional
   services per [decisions/2026-04-29-postgres-over-mongo.md].
   Time-series workloads route to TimescaleDB per
   [decisions/2026-05-15-timescale-for-metrics.md]. ..."
3. Creates `wiki/topics/database-choice.md` with the synthesis,
   citations, `derived_from:` frontmatter listing the decision
   pages, status: draft.
4. Reports: "Filed as wiki/topics/database-choice.md (draft).
   Promote to accepted when reviewed."

## Failure modes

| Failure | What to do |
|---------|------------|
| Question is vague | Ask one clarifying question, then proceed. |
| Frontmatter filter returns 0 pages | Surface the gap; offer to ingest. |
| Bodies contradict each other | Name both; flag for lint. |
| User asks "what's missing about X" | This is a meta-query; lint covers it better. Suggest `/wiki-lint --topic X`. |
| Page count > 50 hits | Narrow scope; ask user for time/type/project filter. Don't open 50 files. |
