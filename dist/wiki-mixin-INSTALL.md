# Wiki mix-in v1.0 — Single-file Installer

A drop-in Karpathy-pattern wiki for any project. This single
markdown file contains everything: a human-readable manifest, a
PowerShell extraction snippet, a Copilot install prompt, and the
encoded payload.

**Designed for**: VSCode + GitHub Copilot (Enterprise tier; Opus
4.5 or comparable). No admin rights required. No external
network calls. No clone of any external repo.

---

## What this installs

Five entity types under `wiki/` (decisions, meetings, topics,
references, people), the operating playbooks (ingest, query,
retag, lint), Copilot slash prompts (`/wiki-ingest`,
`/wiki-query`, `/wiki-retag`, `/wiki-lint`), and the cross-tool
`AGENTS.md` baseline.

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

---

## Step 2 — Install (Copilot Chat in VSCode)

1. Open the project in VSCode.
2. Open Copilot Chat (`Ctrl+Shift+I` or the chat icon).
3. Make sure you're in **agent mode** with file-edit and
   workspace tools enabled.
4. Copy the entire **Install Prompt** below (everything between
   the `=== BEGIN INSTALL PROMPT ===` and `=== END INSTALL
   PROMPT ===` markers) and paste it into the chat input.
5. Send. Copilot will read the staging directory, do the file
   moves and merges, and report a summary.
6. Reload VSCode after install completes so the four
   `/wiki-*` slash prompts register.

If anything looks off in Copilot's plan before it executes, say
"stop, do not proceed" and the agent will halt without making
changes.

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

End by reminding the user to reload VSCode so the slash
prompts /wiki-ingest, /wiki-query, /wiki-retag, /wiki-lint
register with Copilot.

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

- Reload VSCode (`Ctrl+Shift+P` → `Developer: Reload Window`).
- Try `/wiki-ingest` in Copilot Chat to confirm the slash prompts
  register.
- Read `wiki/AGENTS.md` if you want to know exactly what
  rules the wiki layer enforces (or scroll up to the wiki
  section in your project's AGENTS.md).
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
  `.github/prompts/wiki-*.prompt.md`.

---

## Payload

Base64-encoded zip of the wiki-mixin files. Do not edit.

- size: 31227 bytes
- sha256: c8b534b946a3f6c9f0a95bf63857b2dc410875bd310729a6a03ee67fdbda3b4a

<!-- BASE64-ZIP-PAYLOAD-BEGIN -->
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
<!-- BASE64-ZIP-PAYLOAD-END -->
