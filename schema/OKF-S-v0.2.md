# OKF-S v0.2 — the Scott profile of OKF v0.1

OKF-S = **OKF v0.1** (Google Open Knowledge Format: plain markdown + YAML, `type` required,
reserved `index.md`/`log.md`, secrets-never) **+ a machine-checked profile**. Enforced by
`okf-lint.py` (this dir), which is the executable spec — 16 TDD cases in `tests/`.

## Required frontmatter on every concept
| Field | Required | Values |
|---|---|---|
| `type` | yes | vocab: orientation · system · network · application · integration · dataflow · risk · runbook · credential-pointer · contact · location · reference · decision · profile · **service · record · note · asset · bundle-ref · encounter** · _(G3 wiki, accepted for re-flow:)_ person · meeting · topic · project |
| `visibility` | **yes (new)** | `public` · `family` · `private` · `sensitive` |
| `domain` | **yes (new)** | open-ended: `infra` · `finance` · `health` · `career` · `writing` · `client:<name>` …; a whole-value `<...>` placeholder such as `<project-domain>` is rejected |
| `verified` `volatility` `layer` | optional | ISO date · durable/operational/volatile · stack layer |

The linter reads each value as a scalar: it strips surrounding quotes and a trailing
` # comment`, so a template line such as `visibility: private   # public | private` reads as
`private`.

`family` means shared with a named household or close personal circle. A project or client
wiki uses `private` (the team that can read the repo) or `sensitive` (a narrower group), and
`public` only for material cleared for release.

## Hard checks (fail = exit 1)
1. **Conformance** — every concept has frontmatter with a `type` **in the vocab**, a valid
   `visibility`, and a non-empty `domain`.
2. **Secrets gate** — no token-shaped secret values (private keys, JWTs, `AKIA…`, bearer tokens,
   inline `secret=…`). Placeholders (`<...>`, `xxxx`, `REDACTED`, `NEVER`) are allowed. Secret
   *values* never appear — only `credential-pointer` concepts.
3. **Reserved files** — an `index.md` is a **bundle root** iff it carries `okf_version` (a
   federation has one per bundle); an `index.md` with other frontmatter and no `okf_version`
   is illegal; `log.md` is reserved.

## Skipped (not concepts)
Meta docs (`README`/`AGENTS`/`CLAUDE`/`CONTRIBUTING`/`ESTABLISH`/`tags.md`, `HARVEST-*`, `lint-report-*`) and the
`.git`/`.okf`/`tooling`/`raw`/`_staging`/`dist`/`node_modules`/`schema` trees. (`schema/` added
2026-08-01: a G3-wiki bundle's own operating docs — playbook and template definitions — are
meta, not concepts, same as `CLAUDE.md`; `tags.md` is a taxonomy index, not a concept.)

## Warnings (tolerated by OKF)
Broken bundle-relative / relative markdown links.

## Status
- ✅ `okf-lint.py` implemented (TDD, 16/16), dogfooded PASS on the real `okf-knowledge` federation.
- ⏭ Next in the kit: `okf-render` (port from home-ops/tools), `okf-scaffold` (new-bundle),
  `run-scans.sh` / `okf-ingest.sh` (the curation jobs' deterministic helpers). Then bump the
  wiki-mixin install marker `v1.0 → v0.2` and re-flow the G3 instances (plan §8b).
