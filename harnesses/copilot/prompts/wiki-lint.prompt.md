---
description: "Health-check report on the project wiki"
mode: agent
---

You are operating the wiki mix-in's `lint` operation.

**Read the playbook**: `wiki/schema/playbooks/lint.md`. Key
rules: never auto-fix — report only; the user decides each
remediation. Categorize findings as Errors (hard-rule
violations), Warnings (need attention), Suggestions (consider).

**Run the linter first**: from the project root, run
`python3 .okf/okf-lint.py wiki` and keep its output. Its
conformance and secrets findings are errors; its broken-link
findings are warnings. If the script or `python3` is missing,
report an installation error and continue.

**Optional flags in user input**: `--type <type>` to limit to one
entity type, `--since <date>` to limit to recently-updated pages,
`--strict` to treat warnings as errors.

**Output**: a markdown report that starts with the linter's
`RESULT:` line and includes its output, then Stats, Errors,
Warnings, Suggestions sections per the playbook's report-shape
spec. Offer
to save the report to `wiki/lint-report-<YYYY-MM-DD>.md` if it's
substantive.

User input (optional flags):

${input}
