# Wiki mix-in v1.0 — Single-file Installer

A drop-in Karpathy-pattern wiki for any project. This single
markdown file contains everything: a human-readable manifest, a
PowerShell extraction snippet, an install prompt for your AI
coding agent, and the encoded payload.

**Designed for**: VSCode + GitHub Copilot (Enterprise tier; Opus
4.5 or comparable) **or** Claude Code. The same install prompt
works in either — see Step 2. No admin rights required. No
external network calls. No clone of any external repo.

---

## What this installs

Five entity types under `wiki/` (decisions, meetings, topics,
references, people), the operating playbooks (ingest, query,
retag, lint), and slash commands for both **Copilot prompts**
(`.github/prompts/wiki-*.prompt.md`) and **Claude Code commands**
(`.claude/commands/wiki-*.md`) — `/wiki-ingest`, `/wiki-query`,
`/wiki-retag`, `/wiki-lint`. Plus the cross-tool `AGENTS.md`
baseline and tool-specific guidance files (`.github/copilot-instructions.md`,
`CLAUDE.md`, `wiki/CLAUDE.md`).

Tools you don't use produce inert files (a `.github/prompts/`
directory does nothing if you have no Copilot, and vice versa).
Delete what you don't want; the rest is harmless.

For full file list and target paths, see the manifest extracted
in step 1 below (`_wiki-mixin-staging/MANIFEST.md`).

---

## Step 1 — Extract (PowerShell, no admin)

Save this entire file to your project root as
`wiki-mixin-INSTALL.md`. Open PowerShell in that directory:

```powershell
Set-Location <your-project-root>   # if not already there
```

Then paste the following into PowerShell:

```powershell
$path = "wiki-mixin-INSTALL.md"
$content = Get-Content -Raw $path
# Markers are constructed at runtime so the regex string itself
# doesn't accidentally match inside this PowerShell snippet:
$beginTag = "<!-- BASE" + "64-ZIP-PAYLOAD-BEGIN -->"
$endTag   = "<!-- BASE" + "64-ZIP-PAYLOAD-END -->"
$pattern  = "(?s)" + [regex]::Escape($beginTag) + "\r?\n(.*?)\r?\n" + [regex]::Escape($endTag)
$m = [regex]::Match($content, $pattern)
if (-not $m.Success) { throw "Payload not found in $path" }
$base64 = $m.Groups[1].Value -replace "\s",""
$bytes  = [Convert]::FromBase64String($base64)
[IO.File]::WriteAllBytes("_wiki-mixin.zip", $bytes)
$dest = "_wiki-mixin-staging"
if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
Expand-Archive -Path "_wiki-mixin.zip" -DestinationPath $dest -Force
Remove-Item "_wiki-mixin.zip"
Write-Host "Extracted to $dest. Open Copilot Chat in VSCode and proceed to Step 2."
```

Verify `_wiki-mixin-staging/` now exists. Optionally read
`_wiki-mixin-staging/MANIFEST.md` to review what's about to be
installed.

> **macOS / Linux alternative to PowerShell:** If you're on a Unix
> shell, you can extract directly from the debug zip the bundle
> publishes alongside `wiki-mixin-INSTALL.md`:
> `unzip dist/wiki-mixin-v1.0-staging.zip -d _wiki-mixin-staging`.
> The PowerShell snippet exists for the no-admin Windows case;
> the result is identical.

---

## Step 2 — Install (in your AI coding agent)

1. Open the project in your editor.
2. Open your AI coding agent's chat:
   - **Copilot Chat in VSCode** (`Ctrl+Shift+I` or the chat icon)
     in **agent mode** with file-edit and workspace tools enabled, OR
   - **Claude Code** (the CLI) in the project root.
3. Copy the entire **Install Prompt** below (everything between
   the `=== BEGIN INSTALL PROMPT ===` and `=== END INSTALL
   PROMPT ===` markers) and paste it into the chat input.
4. Send. The agent will read the staging directory, do the file
   moves and merges, and report a summary.
5. After install completes:
   - **Copilot users**: reload VSCode so the four `/wiki-*` slash
     prompts register.
   - **Claude Code users**: the four `/wiki-*` slash commands are
     immediately available in any new session in the project (or
     reload the current session).

If anything looks off in the agent's plan before it executes, say
"stop, do not proceed" and it will halt without making changes.

### === BEGIN INSTALL PROMPT ===

```
You are installing the Karpathy-pattern wiki mix-in v1.0 into
this project. The staging directory _wiki-mixin-staging/ at the
project root contains the files to install. Read them all
first, then execute the install steps below. Do not skip the
read step — the schema files (playbooks, templates) are part of
the runtime contract.

== INPUTS ==

Read every file under _wiki-mixin-staging/, including:
- MANIFEST.md  (target paths and what each file does)
- AGENTS-block.md
- copilot-instructions-block.md
- instructions-wiki.md
- prompts/wiki-{ingest,query,retag,lint}.prompt.md
- CLAUDE-block.md
- wiki-CLAUDE.md
- commands/wiki-{ingest,query,retag,lint}.md
- schema/playbooks/{ingest,query,retag,lint}.md
- schema/templates/{decision,meeting,topic,reference,person}.md
- tags-starter.md
- log-starter.md

== PRE-FLIGHT CHECKS ==

Before any writes, verify and report:
1. Is the project a git repository? (run `git rev-parse
   --is-inside-work-tree` or check for .git/)
2. If yes: is there a remote, and is its URL public-looking?
   (e.g., github.com/* without :private metadata, GitLab public)
   Otherwise treat as private. If unsure, ask the user.
3. Does AGENTS.md exist at project root?
4. Does .github/copilot-instructions.md exist?
5. Does wiki/ already exist?
6. Does .gitignore exist?
7. **Prior-install detection** — scan for any of these signals
   and treat the install as an UPGRADE if any are present:
   - A `<!-- wiki-mixin: begin vX.Y -->` marker block in
     AGENTS.md, .github/copilot-instructions.md, or .gitignore
     (regex: `<!-- wiki-mixin: begin v\d+\.\d+ -->`)
   - A line matching `installed wiki-mixin v` or
     `upgraded wiki-mixin` in wiki/log.md
   Report either "Detected prior install: vX.Y" (capture the
   highest version found) or "First install."

Print these findings before doing any writes.

== INSTALL STEPS ==

Execute in order. After each step, briefly state what you did.
If a step would clobber existing user content, ASK before
proceeding.

1. **Create the wiki/ runtime tree** if absent:
   wiki/{decisions,meetings,topics,references,people,raw}/
   wiki/schema/{playbooks,templates}/
   Add .gitkeep to each entity dir except wiki/raw/.

2. **Install schema** — copy each file from
   _wiki-mixin-staging/schema/playbooks/ to
   wiki/schema/playbooks/ and from
   _wiki-mixin-staging/schema/templates/ to
   wiki/schema/templates/.
   - **First install** (no prior-install signal from check 7):
     if a target exists with different content, treat as
     user-customized — show the diff and DEFAULT TO PRESERVE,
     ask before overwriting.
   - **Upgrade** (prior-install signal present): differing files
     are an expected schema bump — DEFAULT TO REPLACE, list the
     filenames being upgraded and the line-count delta in the
     report. Only stop to ask if a file's diff is large enough
     to suggest user customization on top of an old install
     (e.g., target diverges from staged in places the staged
     v1.0 schema also diverges from a hypothetical v0.x — best
     proxy: the target contains identifiers/tokens absent from
     the staged version). When in doubt, ask.

3. **Install starter files** — copy
   _wiki-mixin-staging/tags-starter.md to wiki/tags.md and
   _wiki-mixin-staging/log-starter.md to wiki/log.md, but
   ONLY if those targets don't already exist. If they exist,
   leave them alone (this rule holds for both first install
   and upgrade — these files accumulate user content).

4. **Install Copilot prompts** — copy each
   _wiki-mixin-staging/prompts/wiki-*.prompt.md to
   .github/prompts/wiki-*.prompt.md. Create .github/prompts/
   if absent. These are whole-file mix-in artifacts: overwrite
   without asking, and report each file whose content changed
   (path + "updated" or "unchanged").

5. **Install path-scoped instruction** — copy
   _wiki-mixin-staging/instructions-wiki.md to
   .github/instructions/wiki.instructions.md. Create
   .github/instructions/ if absent. Same overwrite-and-report
   discipline as step 4.

5b. **Install Claude Code slash commands** — copy each
    _wiki-mixin-staging/commands/wiki-*.md to
    .claude/commands/wiki-*.md. Create .claude/commands/ if
    absent. Same overwrite-and-report discipline as step 4.

5c. **Install Claude Code path-scoped instruction** — copy
    _wiki-mixin-staging/wiki-CLAUDE.md to wiki/CLAUDE.md. This
    file is auto-loaded by Claude Code whenever the working
    directory is under wiki/. Same overwrite-and-report
    discipline as step 4.

6. **Merge AGENTS.md**:
   - If absent: create AGENTS.md with the content of
     _wiki-mixin-staging/AGENTS-block.md.
   - If present: find any existing block bracketed by
     `<!-- wiki-mixin: begin v\d+\.\d+ -->` ... `<!-- wiki-mixin: end -->`
     markers (match any version). If found, replace its
     contents in place — the staged block carries v1.0 markers
     and overwrites whatever version was there. If not found,
     append the staged block to the end of AGENTS.md.
   - **User edits outside the marker block survive
     unchanged.** Edits *inside* the marker block are
     mix-in-owned and will be replaced — call this out
     explicitly in the report when an existing block is found.

7. **Merge .github/copilot-instructions.md**: same
   create-or-marker-merge logic as step 6, using
   _wiki-mixin-staging/copilot-instructions-block.md as the
   source. Same outside-vs-inside marker discipline.

7b. **Merge CLAUDE.md**: same create-or-marker-merge logic as
    step 6, using _wiki-mixin-staging/CLAUDE-block.md as the
    source. Same outside-vs-inside marker discipline. (CLAUDE.md
    is the Claude Code analog of .github/copilot-instructions.md
    — project-level guidance the agent reads on every session.)

8. **Update .gitignore**:
   - If git is present and the remote looks PUBLIC (or the user
     said "treat as public"), add wiki/ to .gitignore inside a
     wiki-mixin marker block — the user can curate content
     privately and copy publishable subsets later.
   - If git is private OR not present, add only wiki/raw/ to
     .gitignore inside a wiki-mixin marker block — content is
     trackable, raw inputs are kept out of source control.
   - In either case, ASK the user once to confirm the posture
     before writing.

9. **Append the install line to wiki/log.md** at the TOP of the
   file (per log convention — newest first):
   - **First install**: `<YYYY-MM-DD> installed wiki-mixin v1.0.`
   - **Upgrade** (prior-install signal from check 7):
     `<YYYY-MM-DD> upgraded wiki-mixin to v1.0 (from vX.Y).`
     where vX.Y is the highest version detected in pre-flight.

10. **Cleanup**: delete _wiki-mixin-staging/ entirely. Then ask
    the user whether to delete the original
    wiki-mixin-INSTALL.md (the file they pasted from). Default
    yes; confirm before deleting.

== POST-INSTALL REPORT ==

Print a summary:
- Mode: first install or upgrade-from-vX.Y
- Files created (paths, count)
- Files merged (paths, marker version replaced → inserted)
- Files overwritten (prompts, instructions-wiki — with
  "updated" or "unchanged" status)
- Schema files (per file: created / replaced / preserved)
- .gitignore posture chosen (public or private)
- Slash prompts registered (will appear after VSCode reload)
- Any warnings or skipped steps with reasons

End by reminding the user:
- **Copilot users**: reload VSCode so the slash prompts
  /wiki-ingest, /wiki-query, /wiki-retag, /wiki-lint register
  with Copilot.
- **Claude Code users**: the same /wiki-* slash commands are
  available immediately in any new Claude Code session in the
  project (or reload the current session).
- Both harnesses install side-by-side; the user can ignore the
  one they don't use, or delete the unused harness's files.

== HARD RULES ==

- Idempotent: re-running this install should produce no
  duplicate marker blocks. Always look for existing wiki-mixin
  markers (any version) before appending.
- Upgrade-aware: when prior-install signal is present (check 7),
  schema files and marker blocks are mix-in-owned and replaced
  in place; user content outside marker blocks and any
  non-mix-in files in wiki/ are preserved.
- Atomic-ish: if a step fails, stop and report. Do not
  half-install.
- Ask, don't clobber: if any pre-existing user content is at
  risk, ask first. Defaults differ between first install
  (preserve) and upgrade (replace) per step 2; honor the
  default but always show the diff.
- The pre-flight check output is mandatory; do not skip it.
- This install does not modify project source code, run any
  binaries, or make network calls. If it ever wants to, refuse
  and surface the issue.
```

### === END INSTALL PROMPT ===

---

## Step 3 — After install

- **Copilot**: Reload VSCode (`Ctrl+Shift+P` → `Developer: Reload
  Window`). Try `/wiki-ingest` in Copilot Chat to confirm the
  slash prompts register.
- **Claude Code**: Open a new Claude Code session in the project
  (or reload current). Try `/wiki-ingest` to confirm the slash
  commands register.
- Read `AGENTS.md` (cross-tool) and either `wiki/CLAUDE.md`
  (Claude) or `.github/instructions/wiki.instructions.md`
  (Copilot) to see the path-scoped wiki-edit discipline.
- Start ingesting: paste a meeting transcript and run
  `/wiki-ingest`, or drop a PDF into `wiki/raw/` and ask the
  agent to ingest it.

---

## Compliance / IT review notes

- **Source files**: all included files are plain markdown.
  After extraction, browse `_wiki-mixin-staging/` and read each
  one before approving the install prompt.
- **No executable code**: no binaries, no scripts (other than
  the PowerShell snippet in this document, which is visible
  above and uses only built-in cmdlets).
- **No network calls**: every operation is local file I/O on
  the project tree.
- **No admin rights required**: PowerShell extraction and
  Copilot file edits all stay within the user-owned project
  directory.
- **Reversible**: every block written into existing files is
  bracketed by `<!-- wiki-mixin: begin v1.0 -->` /
  `<!-- wiki-mixin: end -->` markers. Removing the mix-in is
  delete-the-marker-blocks, delete `wiki/`, delete
  `.github/instructions/wiki.instructions.md`, delete
  `.github/prompts/wiki-*.prompt.md`, delete
  `.claude/commands/wiki-*.md`.

---
