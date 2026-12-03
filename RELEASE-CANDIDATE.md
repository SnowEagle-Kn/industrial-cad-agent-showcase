# Source release candidate

For current v0.3.0 closed-loop showcase evidence and checks, see the [showcase README](README.md), [showcase portal](docs/showcase/index.html), and [media provenance](docs/showcase/MEDIA.md).
This document preserves the historical v0.1.0 preparation snapshot alongside current v0.3.0 boundary notes.

Candidate label: `PUBLIC-SOURCE-RC-20261203` (v0.3.0 effect showcase candidate on top of `v0.2.0` / `5405b856`); core package spine and 23 `_FIXED_ASSETS` remain unchanged.

**DEMO / REPLAY & Pre-generated Synthetic Showcase only.** Public runs replay fixed synthetic fixtures and present pre-generated `SYNTH-ADAPTER-PLATE-01` media. The private CAD engine remains outside this repository. All outputs carry no engineering, design-verification or manufacturing approval (`verified_truth=false`, `engineering_approval=false`, `can_enter_p2=false`, `production_approved=false`).

## Distribution

The release uses a **source-first** route: the public source repository and the source zip/tar snapshot for its exact reviewed commit/tag, plus static GitHub Pages serving `/docs` for [docs/showcase/index.html](docs/showcase/index.html). Run from the extracted repository root so that `cad_agent_showcase`, `fixtures`, `examples`, `contracts`, and `tests` stay together.

```text
python -m cad_agent_showcase demo concept --replay
python -m cad_agent_showcase demo drawing --replay
python -m cad_agent_showcase demo confirmation-mutation --replay
python -m cad_agent_showcase demo eval --replay
python -m cad_agent_showcase demo gates --replay
python -m cad_agent_showcase verify-boundary
python contracts/verify_checklist.py
python -m unittest discover -s tests -t .
```

The old B3 wheel and hand-built sdist remain internal audit evidence. They are excluded from the public tree and from additional Release assets. The old wheel does not include the fixtures/examples needed to run these demos on its own. No pip/PyPI installation or setuptools build compatibility is claimed. Additional Release assets are an explicit empty set for this source-first plan; GitHub's automatic source downloads are checked separately.

## Baseline And Review

The historical frozen B3 input had 58 files, tree digest
`8e0cb71bd06da83fc739350d30a96768f952908b60ddf71b7679f9590e540d1c`
and manifest SHA256
`06e36858a24a7e05e1cba8fc82d781536de9e56539244ae3c7ff4d479d83e0bc`.
That digest is a file-manifest digest, not a Git commit or Git tree identifier.

The `v0.1.0` and `v0.2.0` releases established the source-first public spine. Changes in the `v0.3.0` effect showcase candidate update only documentation, `docs/showcase/` media/HTML/provenance, and `tests/test_showcase_links.py`, requiring fresh local regression, cross-host independent verification, and post-push remote checks before tagging.

## Rights Decision

Delegated decision `CAD-PUBLIC-CLOSEOUT-20261113-R0-r1`, D02, dated 2026-11-14,
selects source display for public capability demonstration, with all rights
reserved subject to law, applicable platform terms and any separate express
agreement. No standard open-source license is granted; MIT and Apache-2.0
were not selected. Applicable public-platform viewing/forking rights still
apply. This mode grants no rights to the private engine or real task materials.

## Author-Time Preparation State

```text
snapshot_date: 2026-12-03_UTC+08:00
integration_commit: pending_local_v0.3.0_candidate
local_rc_reviewed: pending_e2e_verify
rights_decision: CAD-PUBLIC-CLOSEOUT-20261113-R0-r1_D02
ci_run: pending_remote_push
public_release_ready: false
production_release_approved: false
manufacturing_release: false
```

See [release details](docs/release_candidate.md),
[distribution checks](docs/distribution_check.md),
[platform evidence](docs/portability.md) and
[rights and sources](RIGHTS-AND-SOURCES.md).
