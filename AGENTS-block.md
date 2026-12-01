<!-- wiki-mixin: begin @VERSION@ -->
## Wiki — Karpathy-pattern compiled knowledge

This project carries a Karpathy-pattern wiki at `wiki/`. The wiki is
*compiled synthesis* of meetings, decisions, references, and topics
— not a transcript dump and not a chat log. Treat it like the
"docs" that future-you and the agent both read back, with citations
to raw inputs at the source.

### Three layers

- **`wiki/raw/`** — immutable inputs (pasted transcripts,
  attached PDFs, archived URLs). Read-only after landing. Cite
  by path; never edit.
- **`wiki/<entity>/`** — compiled wiki pages, organized by entity
  type. Markdown with YAML frontmatter. Created and maintained
  by the agent following the playbooks.
- **`wiki/schema/`** — the contract. Templates describe entity
  shapes; playbooks describe operations. Human-edited; the agent
  reads and follows.

### The cycle

```
ingest  →  compile (during ingest)  →  query  →  lint
```

- **Ingest** — the user pastes content or names a file; the
  agent identifies the entity type, writes a wiki page following
  the matching template, cross-links, appends a log line.
- **Query** — the user asks a question; the agent walks the wiki
  filtered by frontmatter, synthesizes, cites every claim.
- **Retag** — the user adjusts taxonomy; the agent updates
  affected pages and the tag inventory.
- **Lint** — periodic health check. Runs
  `python3 .okf/okf-lint.py wiki` first, then reports orphans,
  broken links, stale drafts and tag desync. Never auto-fixes.

### Configured entity types

The default install ships these types under `wiki/`:

- `decisions/` — material decisions (ADR-style)
- `meetings/` — conversations producing wiki pages
- `topics/` — recurring subjects with developing prose
- `references/` — external sources read
- `projects/` — bodies of work with a goal, an owner and an end
  state: workstreams, engagement phases, migrations
- `people/` — stakeholders, sponsors, vendors, customer contacts:
  anyone who matters to the project but isn't tracked by git
  (codebase contributors are already tracked there)

`wiki/index.md` is the bundle root. Its frontmatter sets the
default `visibility` and `domain` that every new page copies.

Templates and playbooks for each live in `wiki/schema/`. To add a
new entity type, drop a template at
`wiki/schema/templates/<type>.md` and create `wiki/<type>/`. The
ingest playbook is filesystem-discoverable — it reads available
templates, no manifest update needed.

### Hard rules for the agent

These are non-negotiable. Cutting any of them degrades the
pattern:

1. **Cite sources on every claim.** Every wiki page has a
   `sources:` frontmatter field pointing at raw paths, URLs, or
   other wiki pages. Uncited synthesis is forbidden in queries
   too.
2. **Raw is immutable.** Never modify, rename, or delete files
   in `wiki/raw/`. Read freely; cite by path.
3. **`status: draft` on every new page.** The user promotes to
   `accepted` after review. The agent does not promote.
4. **No paraphrase on read.** Wiki pages summarize once at
   ingest. Subsequent reads cite the existing summary. If the
   summary is wrong, fix the summary; don't re-summarize on the
   fly.
5. **No new `person`, `project`, or `topic` pages during ingest.** Flag them for the user, who creates them deliberately. Decision, meeting and reference pages may be created during ingest because they record the input itself.
6. **Canonical names with aliases.** Wiki pages refer to
   entities by their canonical `display_name`. Match incoming
   transcript forms against `display_name`, `full_name`, and
   `aliases`. Auto-correct silently when matched. Flag unknowns.
7. **Tag inventory is canonical.** Every tag in any
   frontmatter must have an entry in `wiki/tags.md`. New tag →
   add a line during ingest or retag. Never silently introduce.
8. **Append-only `wiki/log.md`.** Newest at the top, one line
   per substantive operation, dated. Skipping log lines breaks
   the "what happened recently" shortcut.
9. **Every page carries `visibility` and `domain`.** Copy both from the frontmatter of `wiki/index.md`, the bundle root, unless the source calls for a stricter visibility. `python3 .okf/okf-lint.py wiki` fails any page without them.

### How the user invokes the agent

The install lays down the same four slash commands for both
harnesses: Copilot prompts in `.github/prompts/` and Claude Code
commands in `.claude/commands/`.

- `/wiki-ingest` — ingest a paste or a named file
- `/wiki-query` — query the wiki; `--save` files the answer back
- `/wiki-retag` — taxonomy operations
- `/wiki-lint` — health check report

The agent should also recognize conversational invocations
("ingest this", "what did we decide about X", "lint the wiki").

### Where to find the playbooks

`wiki/schema/playbooks/{ingest,query,retag,lint}.md` — read these
when invoking the corresponding operation. They are the
operational contract.

### Where to find the templates

`wiki/schema/templates/{decision,meeting,person,project,reference,topic}.md` —
read the relevant template before producing a wiki page of that
type. Frontmatter required fields are non-negotiable; body
structure is the recommended shape.

<!-- wiki-mixin: end -->
