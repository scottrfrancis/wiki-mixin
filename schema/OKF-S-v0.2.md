# OKF-S v0.2: the Scott profile of OKF v0.1

OKF-S = **OKF v0.1** (Google Open Knowledge Format: plain markdown + YAML, `type` required,
reserved `index.md`/`log.md`, secrets-never) **+ a machine-checked profile**. Enforced by
`okf-lint.py` (this dir), which is the executable spec; `tests/test_okf_lint.py` holds its cases.

## Required frontmatter on every concept
| Field | Required | Values |
|---|---|---|
| `type` | yes | vocab: orientation · system · network · application · integration · dataflow · risk · runbook · credential-pointer · contact · location · reference · decision · profile · **service · record · note · asset · bundle-ref · encounter** · _(G3 wiki, accepted for re-flow:)_ person · meeting · topic · project |
| `visibility` | **yes (new)** | `public` · `family` · `private` · `sensitive` |
| `domain` | **yes (new)** | open-ended: `infra` · `finance` · `health` · `career` · `writing` · `client:<name>` …; a whole-value `<...>` placeholder such as `<project-domain>` is rejected |
| `verified` `volatility` `layer` | optional | ISO date · durable/operational/volatile · stack layer |

The linter reads each value as a scalar: it strips surrounding quotes and a trailing
` # comment`, so a template line such as `visibility: private   # public | private` reads as
`private`. A `#` inside a quoted value belongs to the value, so `domain: "team # 2"  # note`
reads as `team # 2`.

`family` means shared with a named household or close personal circle. A project or client
wiki uses `private` (the team that can read the repo) or `sensitive` (a narrower group), and
`public` only for material cleared for release.

## Hard checks (fail = exit 1)
1. **Conformance.** Every concept has frontmatter with a `type` **in the vocab**, a valid
   `visibility`, and a non-empty `domain`.
2. **Secrets gate.** No token-shaped secret values (private keys, JWTs, `AKIA…`, bearer tokens,
   inline `secret=…`). Placeholders (`<...>`, `xxxx`, `REDACTED`, `NEVER`) are allowed. Secret
   *values* never appear; a `credential-pointer` concept says where one is kept.
3. **Reserved files.** An `index.md` is a **bundle root** iff it carries `okf_version` (a
   federation has one per bundle); an `index.md` with other frontmatter and no `okf_version`
   is illegal; `log.md` is reserved.

## Skipped (not concepts)
Meta docs (`README`/`AGENTS`/`CLAUDE`/`CONTRIBUTING`/`ESTABLISH`/`tags.md`, `HARVEST-*`, `lint-report-*`) and the
`.git`/`.okf`/`tooling`/`raw`/`_staging`/`dist`/`node_modules`/`schema` trees. A wiki's `schema/`
holds its playbook and template definitions, which are operating docs like `CLAUDE.md`, and
`tags.md` is a taxonomy index.

## Warnings (tolerated by OKF)
Broken bundle-relative / relative markdown links.

## Status
- `okf-lint.py`, `okf-scaffold.py` and `okf-render.py` are implemented, each with a suite in
  `tests/`.
- wiki-mixin v2.1 installs all three into a project's `.okf/` and runs the linter at the end of
  the install, after each ingest, and first in every lint pass.
- Next: re-flow the wiki instances installed before v2.0 so they pass the linter.
