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

## Payload

Base64-encoded zip of the wiki-mixin files. Do not edit.

- size: 38895 bytes
- sha256: 82a7e6a5c8ffa9eee2d59e7ef2d98bf233ac3ee4641add828c9034b372f73710

<!-- BASE64-ZIP-PAYLOAD-BEGIN -->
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
<!-- BASE64-ZIP-PAYLOAD-END -->
