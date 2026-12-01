# Wiki mix-in @VERSION@: single-file installer

A drop-in Karpathy-pattern wiki for any project. This single
markdown file contains everything: a human-readable manifest, a
PowerShell extraction snippet, an install prompt for your AI
coding agent, and the encoded payload.

**Designed for**: VSCode + GitHub Copilot (Enterprise tier; Opus
4.5 or comparable) **or** Claude Code. The same install prompt
works in either (see Step 2). No admin rights required. No
external network calls. No clone of any external repo.

---

## What this installs

Six entity types under `wiki/` (decisions, meetings, people,
projects, references, topics), the bundle root `wiki/index.md`
that sets each new page's default `visibility` and `domain`, the
operating playbooks (ingest, query, retag, lint), and slash
commands for both **Copilot prompts**
(`.github/prompts/wiki-*.prompt.md`) and **Claude Code commands**
(`.claude/commands/wiki-*.md`): `/wiki-ingest`, `/wiki-query`,
`/wiki-retag`, `/wiki-lint`. Plus the cross-tool `AGENTS.md`
baseline, tool-specific guidance files (`.github/copilot-instructions.md`,
`CLAUDE.md`, `wiki/CLAUDE.md`), and the `.okf/` toolchain: an
OKF-S v0.2 linter, scaffold and renderer, three standard-library
Python scripts.

Tools you don't use produce inert files (a `.github/prompts/`
directory does nothing if you have no Copilot, and vice versa).
Delete what you don't want; the rest is harmless.

For full file list and target paths, see the manifest extracted
in step 1 below (`_wiki-mixin-staging/MANIFEST.md`).

---

## Step 1: Extract (PowerShell, no admin)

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
installed. The tree includes a hidden `.okf/` directory, which
`Get-ChildItem -Force` or `ls -la` shows.

> **macOS / Linux alternative to PowerShell:** If you're on a Unix
> shell, you can extract directly from the debug zip the bundle
> publishes alongside `wiki-mixin-INSTALL.md`:
> `unzip dist/wiki-mixin-@VERSION@-staging.zip -d _wiki-mixin-staging`.
> The PowerShell snippet exists for the no-admin Windows case;
> the result is identical.

---

## Step 2: Install (in your AI coding agent)

1. Open the project in your editor.
2. Open your AI coding agent's chat:
   - **Copilot Chat in VSCode** (`Ctrl+Shift+I` or the chat icon)
     in **agent mode** with file-edit and workspace tools enabled, OR
   - **Claude Code** (the CLI) in the project root.
3. Copy the entire **Install Prompt** below (everything between
   the `=== BEGIN INSTALL PROMPT ===` and `=== END INSTALL
   PROMPT ===` markers) and paste it into the chat input.
4. Send. The agent will read the staging directory, ask you for
   the wiki's domain and default visibility, do the file moves
   and merges, run the linter, and report a summary.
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
You are installing the wiki mix-in @VERSION@ (OKF-S v0.2) into
this project. The staging directory _wiki-mixin-staging/ at the
project root contains the files to install. Read them all
first, then execute the install steps below. Do not skip the
read step: the schema files (playbooks, templates) are part of
the runtime contract.

== INPUTS ==

Read every file under _wiki-mixin-staging/. The tree includes a
hidden .okf/ directory that plain `ls` does not show; list it
with `ls -la` or `find _wiki-mixin-staging -type f`. The files:
- MANIFEST.md  (target paths and what each file does)
- AGENTS-block.md
- copilot-instructions-block.md
- instructions-wiki.md
- prompts/wiki-{ingest,query,retag,lint}.prompt.md
- CLAUDE-block.md
- wiki-CLAUDE.md
- commands/wiki-{ingest,query,retag,lint}.md
- schema/playbooks/{ingest,query,retag,lint}.md
- schema/templates/{decision,meeting,person,project,reference,topic}.md
- index-starter.md
- tags-starter.md
- log-starter.md
- .okf/{okf-lint.py,okf-scaffold.py,okf-render.py,OKF-S-v0.2.md}

== PRE-FLIGHT CHECKS ==

Before any writes, verify and report:
1. Is the project a git repository? (run `git rev-parse
   --is-inside-work-tree` or check for .git/)
2. If yes: list the remotes (`git remote -v`). Report them as
   found. Do not guess whether the repo is public or private
   from the URL; step 9 asks the user.
3. Does an agents file exist at the project root? Match the
   name case-insensitively (AGENTS.md, agents.md, Agents.md,
   ...) and report the exact filename found. If two case
   variants exist, stop and ask the user which one to use.
4. Does .github/copilot-instructions.md exist?
5. Does wiki/ already exist? Does wiki/index.md exist, and does
   its frontmatter carry `okf_version`?
6. Does .gitignore exist?
7. **Prior-install detection**: scan for any of these signals
   and treat the install as an UPGRADE if any are present:
   - A `<!-- wiki-mixin: begin vX.Y -->` marker block in the
     agents file from check 3, .github/copilot-instructions.md,
     CLAUDE.md, or .gitignore
     (regex: `wiki-mixin: begin v\d+\.\d+`)
   - A line matching `installed wiki-mixin v` or
     `upgraded wiki-mixin` in wiki/log.md
   Report either "Detected prior install: vX.Y" (capture the
   highest version found) or "First install."
8. Is `python3` on the PATH (`python3 --version`)? If not, the
   install still proceeds and skips the lint in step 11.
9. Unless wiki/index.md already carries both, ask the user for:
   - the wiki's domain, an open-ended label such as
     `client:acme` or `infra`;
   - the default visibility for new pages: public, family,
     private or sensitive. Suggest `private`. `family` is for a
     household or close personal circle; a project or client
     wiki uses `private` (the team that can read the repo) or
     `sensitive` (a narrower group).

Print these findings before doing any writes.

== INSTALL STEPS ==

Execute in order. After each step, briefly state what you did.
If a step would clobber existing user content, ASK before
proceeding.

1. **Create the wiki/ runtime tree** if absent:
   wiki/{decisions,meetings,people,projects,references,topics,raw}/
   wiki/schema/{playbooks,templates}/
   Add .gitkeep to each entity dir except wiki/raw/.

2. **Install schema**: copy each file from
   _wiki-mixin-staging/schema/playbooks/ to
   wiki/schema/playbooks/ and from
   _wiki-mixin-staging/schema/templates/ to
   wiki/schema/templates/.
   - **First install** (no prior-install signal from check 7):
     if a target exists with different content, treat as
     user-customized. Show the diff and DEFAULT TO PRESERVE;
     ask before overwriting.
   - **Upgrade** (prior-install signal present): differing files
     are an expected schema bump. DEFAULT TO REPLACE, and list
     the filenames being upgraded and the line-count delta in
     the report. Stop to ask only if a file looks customized on
     top of the old install. Best proxy: the target contains
     identifiers or tokens absent from the staged version. When
     in doubt, ask.

3. **Install starter files**: copy
   _wiki-mixin-staging/tags-starter.md to wiki/tags.md and
   _wiki-mixin-staging/log-starter.md to wiki/log.md, but
   ONLY if those targets don't already exist. If they exist,
   leave them alone (this rule holds for both first install
   and upgrade; these files accumulate user content).

4. **Create the bundle root wiki/index.md**:
   - If absent: copy _wiki-mixin-staging/index-starter.md to
     wiki/index.md, replace `<project-domain>` with the domain
     from check 9, and set `visibility:` to the default from
     check 9. Keep the trailing comments.
   - Never overwrite an existing wiki/index.md.
   - If it exists and carries `okf_version`: keep it. If it
     lacks `visibility` or `domain`, show the lines you would
     add and ask before adding them. Add nothing else.
   - If it exists without `okf_version`: show it to the user
     and ask how to proceed. The linter fails an index.md that
     has frontmatter but no `okf_version`.

5. **Install the OKF toolchain**: copy _wiki-mixin-staging/.okf/
   to .okf/ at the project root (okf-lint.py, okf-scaffold.py,
   okf-render.py, OKF-S-v0.2.md). Create .okf/ if absent. These
   are whole-file mix-in artifacts: overwrite without asking,
   and report each file whose content changed (path + "updated"
   or "unchanged").

6. **Install Copilot prompts**: copy each
   _wiki-mixin-staging/prompts/wiki-*.prompt.md to
   .github/prompts/wiki-*.prompt.md. Create .github/prompts/
   if absent. Same overwrite-and-report discipline as step 5.

7. **Install path-scoped instructions and Claude Code
   commands**, creating directories as needed. Same
   overwrite-and-report discipline as step 5.
   - _wiki-mixin-staging/instructions-wiki.md to
     .github/instructions/wiki.instructions.md (Copilot)
   - _wiki-mixin-staging/wiki-CLAUDE.md to wiki/CLAUDE.md,
     which Claude Code loads whenever the working directory
     is under wiki/
   - each _wiki-mixin-staging/commands/wiki-*.md to
     .claude/commands/wiki-*.md

8. **Merge the three marker blocks**:

       Target                             Source in _wiki-mixin-staging/
       agents file found by check 3       AGENTS-block.md
       .github/copilot-instructions.md    copilot-instructions-block.md
       CLAUDE.md                          CLAUDE-block.md

   For each target:
   - If absent: create it with the content of the source. For
     the agents file, create AGENTS.md.
   - If present: find any existing block bracketed by
     `<!-- wiki-mixin: begin v\d+\.\d+ -->` ...
     `<!-- wiki-mixin: end -->` markers (match any version). If
     found, replace its contents in place. If not found, append
     the staged block to the end of the file.
   - Merge into the agents file found by check 3 under its
     existing name. Never create a second agents file whose
     name differs only in case.
   - The staged block carries @VERSION@ markers and replaces
     whatever version was there.
   - **User edits outside the marker block survive
     unchanged.** Edits *inside* the marker block are
     mix-in-owned and will be replaced. Call this out
     explicitly in the report when an existing block is found.

9. **Update .gitignore**: ask the user to choose one posture.
   Do not infer it from the remote. Write the posture inside a
   `# wiki-mixin: begin @VERSION@` / `# wiki-mixin: end` block,
   replacing any existing wiki-mixin block, one pattern per
   line. Put every comment on its own line: git reads a
   trailing `# ...` as part of the pattern. Create .gitignore
   if absent; if the project is not a git repository, ask
   whether to write it at all.
   - **Shared** (default for a private repo): tracks wiki text
     so citations resolve on any clone, and ignores binaries
     under wiki/raw/:

         wiki/raw/**/*.pdf
         wiki/raw/**/*.doc*
         wiki/raw/**/*.ppt*
         wiki/raw/**/*.xls*
         wiki/raw/**/*.zip
         wiki/raw/**/*.png
         wiki/raw/**/*.jp*g
         wiki/raw/**/*.mp3
         wiki/raw/**/*.mp4
         wiki/raw/**/*.m4a
         wiki/raw/**/*.wav

   - **Public repo**: ignores wiki/.
   - **Local only**: ignores wiki/ and .okf/, whatever the
     remote's visibility.

10. **Append the install line to wiki/log.md** at the top of
    the log (newest first):
    - **First install**: `<YYYY-MM-DD> installed wiki-mixin @VERSION@.`
    - **Upgrade** (prior-install signal from check 7):
      `<YYYY-MM-DD> upgraded wiki-mixin to @VERSION@ (from vX.Y).`
      where vX.Y is the highest version detected in pre-flight.

11. **Lint**: if check 8 found python3, run
    `python3 .okf/okf-lint.py wiki` from the project root and
    report its output. An empty install prints `RESULT: PASS`.
    On FAIL, stop before cleanup, show the failures, and do not
    edit pages to make the linter pass; the user decides. If
    python3 is missing, skip this step and say so.

12. **Cleanup**: delete _wiki-mixin-staging/ entirely. Then ask
    the user whether to delete the original
    wiki-mixin-INSTALL.md (the file they pasted from). Default
    yes; confirm before deleting.

== POST-INSTALL REPORT ==

Print a summary:
- Mode: first install or upgrade-from-vX.Y
- Files created (paths, count)
- Files merged (paths, marker version replaced → inserted),
  with the agents file's exact name
- Files overwritten (prompts, instructions, commands, .okf/,
  each "updated" or "unchanged")
- Schema files (per file: created / replaced / preserved)
- wiki/index.md: created, kept or updated, with its domain and
  visibility
- .gitignore posture chosen: Shared, Public repo or Local only
- Linter result: the `RESULT:` line from step 11, or "skipped:
  python3 not found"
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
- This install does not modify project source code or make
  network calls. Apart from the read-only git and python3
  queries in pre-flight, the only program it runs is the
  bundled linter in step 11, which reads wiki/ and writes
  nothing. If it ever wants to run anything else, refuse and
  surface the issue.
```

### === END INSTALL PROMPT ===

---

## Step 3: After install

- **Copilot**: Reload VSCode (`Ctrl+Shift+P` → `Developer: Reload
  Window`). Try `/wiki-ingest` in Copilot Chat to confirm the
  slash prompts register.
- **Claude Code**: Open a new Claude Code session in the project
  (or reload current). Try `/wiki-ingest` to confirm the slash
  commands register.
- Run `/wiki-lint` for a first health check. It runs
  `python3 .okf/okf-lint.py wiki` and puts the `RESULT:` line at
  the top of its report.
- Read `AGENTS.md` (cross-tool) and either `wiki/CLAUDE.md`
  (Claude) or `.github/instructions/wiki.instructions.md`
  (Copilot) to see the path-scoped wiki-edit discipline.
- Start ingesting: paste a meeting transcript and run
  `/wiki-ingest`, or drop a PDF into `wiki/raw/` and ask the
  agent to ingest it.

---

## Compliance / IT review notes

- **Source files**: the bundle is plain markdown plus three
  standard-library Python scripts in `.okf/` (`okf-lint.py`,
  `okf-scaffold.py`, `okf-render.py`). After extraction, browse
  `_wiki-mixin-staging/` and read each file before approving the
  install prompt.
- **Executable code**: the install runs only `.okf/okf-lint.py`,
  which reads `wiki/` and writes nothing. The scaffold and render
  scripts are installed for later use and are not run. The
  PowerShell snippet in this document is visible above and uses
  only built-in cmdlets. No binaries.
- **No network calls**: every operation is local file I/O on
  the project tree.
- **No admin rights required**: PowerShell extraction and
  Copilot file edits all stay within the user-owned project
  directory.
- **Reversible**: every block written into existing files is
  bracketed by `<!-- wiki-mixin: begin @VERSION@ -->` /
  `<!-- wiki-mixin: end -->` markers (`#` comments in
  `.gitignore`). Removing the mix-in is delete-the-marker-blocks,
  delete `wiki/`, delete `.okf/`, delete
  `.github/instructions/wiki.instructions.md`, delete
  `.github/prompts/wiki-*.prompt.md`, delete
  `.claude/commands/wiki-*.md`.

---
