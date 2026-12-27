# Changelog

## v0.4.0 - 2026-12-27

- **MITNC-1.0 (`MIT + NO CLAUDE`) Source-Available Licensing & Explicit Private-Core Exclusion**: Adds the official `LICENSE` (`MIT + NO CLAUDE License (MITNC-1.0)`, `SPDX-License-Identifier: LicenseRef-MITNC-1.0`, a source-available license granting MIT-level rights to everyone except Anthropic/Claude Excluded Parties—not an OSI-approved open-source license), updates `pyproject.toml` to `0.4.0` / `LicenseRef-MITNC-1.0 (MIT + NO CLAUDE) - see LICENSE`, and replaces legacy rights placeholders with an explicit private-core exclusion clause in `NOTICE.md` isolating the private OCCT B-Rep, calibrated PDF/DXF intake, independent readback, and rendering core. All five safety switches remain `false` and all 72 acceptance checklist items stay `NOT_RUN`.
- **Live Governance CLI (`eval-live` & `gate-live`)**: Extends `cad_agent_showcase/contracts.py` with an allowlisted `(mode, engine, evidence_type)` triple for `("live_governance", "GovernanceEngine", "local_compute")` and five deterministic refusal codes (`PARAMETERS_BLOCKING`, `PARAMETER_FORMULA_UNSUPPORTED`, `CUT_OVERLAP`, `EDGE_CLEARANCE_VIOLATION`, `RANKING_CONFLICT`). Adds `eval-live` (128-vertex weight sensitivity on user JSON) and `gate-live` (explicit 3-stage `g1` / `parameters` / `geometry_2d` status reporting with 256 KB and finite-number guards), plus starter samples in `examples/live/`.
- **Clean-Room Local Governance Modules**: Adds zero-dependency `cad_agent_showcase/governance/parameter_bridge.py` (four-state parameter readiness gate with bounded finite-domain `<= 1e12` AST arithmetic) and `cad_agent_showcase/governance/geometry_probe_2d.py` (textbook 2D Euclidean plate, hole, chamfer, and slot clearance probe).
- **Zero-Backend Strict-CSP Browser Playground (`[EN | 中文]` Toggle) & Pages Root Entry**: Adds `docs/index.html` (zero-script GitHub Pages root landing page) and upgrades `docs/showcase/index.html` to strict `script-src 'self'` CSP with a top-right `[EN | 中文]` single-language toggle and classic non-ESM local scripts (`docs/showcase/playground_core.js` and `docs/showcase/showcase.js`, `< 400` physical lines total) powering live Lab 1 (128-vertex sensitivity) and Lab 2 (4-state thickness + 2D bore/slot SVG collision) identically over HTTPS and offline `file://`.
- **Node 22 JS/Python Parity CI & Disclosure Hardening**: Pins Node.js 22 with `CAD_SHOWCASE_REQUIRE_NODE=1` in `.github/workflows/ci.yml` to enforce `<= 1e-9` numerical parity across shared golden and adversarial vectors (`tests/test_playground_parity.py`). Hardens `cad_agent_showcase/disclosure.py` with 15 prohibited CAD/media imports, 6 restricted directories, exact-domain email allowlisting, and segmented internal-token checks while preserving public candidate IDs (`K01`–`K05`).
- **Documentation Consolidation**: Consolidates legacy scope, portability, evidence, and release-candidate documents into a single source of truth (`docs/verification_and_limits.md`), refreshes `docs/architecture.md`, and splits bilingual documentation into pure English `README.md` plus concise Chinese navigation `README.zh-CN.md`.

## v0.3.0

- Upgraded the public showcase (`README.md`, `docs/showcase/index.html`, `docs/showcase/MEDIA.md`, and `docs/showcase/media/*.png`) to a five-act closed-loop visual demonstration built on the unified synthetic benchmark `SYNTH-ADAPTER-PLATE-01` (`180 x 120 x 12 mm` chamfered adapter plate).
- Replaced earlier preview figures with six `tEXt`-tagged, zero-`eXIf` PNGs documenting seven-state 3D evidence isolation, five-seat blind evaluation (`C01`–`C05` with `C04` `FAIL` counterexample and 128-vertex sensitivity), dual single-fault refusals (`NEG-A` `PARAMETERS_BLOCKING`, `NEG-B` `CUT_OVERLAP`), an A2 1:1 four-view drawing, and a `v3` top-view detail (`135.00 deg` interior chamfer arc) with independent STEP readback parity.
- Added GitHub Pages-compatible `blob/main/<path>` links, a native `<dialog>` zoom lightbox under `default-src 'none'` CSP, and stdlib-only link verification (`tests/test_showcase_links.py`) running identically across Git checkouts and `.git`-less `git archive` snapshots.

## v0.2.0

- Added the source-derived governance layer (25-state machine, v1.1 blind projection, neutral evidence mapping, seven-criterion interval scoring, revision-bound confirmation invalidation), workflow orchestration contracts, and the seven-operation `CoreEnginePort` boundary.
- Added blind evaluation and gate replay CLI commands alongside the initial replay entries, plus 12 Draft 2020-12 JSON Schemas, the 72-item `NOT_RUN` acceptance checklist verifier, two public Skill specifications, and six Architecture Decision Records (`docs/adr/01..06`).

## v0.1.0

- Initial public deterministic replay baseline introducing the dual-entry CLI (`concept`, `drawing`, `confirmation-mutation`), confirmation revision invalidation, refusal vs. input-error exit-code separation, synthetic fixture allowlists, and stdlib-only unit tests.
