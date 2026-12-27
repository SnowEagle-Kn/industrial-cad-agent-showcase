# NOTICE

Industrial CAD Agent Showcase — Deterministic Governance Spine, Live Governance CLI, and Fixed-Fixture Replay.

Copyright 2026 SnowEagle-Kn / industrial-cad-agent-showcase authors.

This repository is distributed under the source-available **MIT + NO CLAUDE License (MITNC-1.0)** (`LicenseRef-MITNC-1.0`, see [LICENSE](LICENSE)), which grants MIT-level permissions to all non-excluded parties while expressly excluding Anthropic, PBC and Claude ecosystem entities. Because of Section 2 (NO CLAUDE EXCLUSION), `MITNC-1.0` is a source-available license and is **not** an OSI-approved open-source license.

## Source-Available Scope and Explicit Private-Core Exclusion

The rights granted under the MIT + NO CLAUDE License (MITNC-1.0) apply **solely and exclusively** to the public governance spine, orchestration protocols, schemas, clean-room local governance modules, browser playground scripts, synthetic fixtures, tests, and documentation distributed in this repository (and never to any Excluded Party defined in Section 2 of [LICENSE](LICENSE)).

The following private industrial components are **explicitly excluded** from this distribution and from any license or patent grant (express, implied, by estoppel, or otherwise):

- The private OCCT B-Rep solid modeling, feature construction, and measurement engine;
- Calibrated vector PDF/DXF drawing intake and proprietary geometry parsers;
- Independent serialized STEP/DXF/PDF geometric readback and engineering verification engines;
- The private Z-buffer 3D scene renderer and private drawing sheet layout engines;
- Proprietary industrial manufacturing rules, full prompt libraries, customer drawings, and private operational datasets.

Nothing in this repository, its interfaces (`cad_agent_showcase/ports/core_engine.py`), or its static synthetic showcase figures grants any copyright, patent, trade secret, or commercial right to any private component retained outside this repository.

## Public Source Provenance

All public files in this repository are assembled from an explicit public whitelist with source isolation:

- **Governance, orchestration, ports, and replay harness (`cad_agent_showcase/`, `contracts/`, `skills/`)**: Sanitized public governance and contract modules plus clean-room standard-library local governance modules (`parameter_bridge.py`, `geometry_probe_2d.py`) covering bounded finite-domain arithmetic and textbook 2D Euclidean plate/hole/slot clearances.
- **Synthetic fixtures and examples (`fixtures/`, `examples/`, `demo/`, `tools/`)**: Synthetic benchmark briefs, DXF subsets, evaluation inputs, live JSON samples, and pre-generated illustrative assets. No customer data, production drawings, or third-party confidential materials are included.
- **Documentation and interactive showcase (`docs/`, `README.md`, `README.zh-CN.md`)**: Public architecture guides, six Architecture Decision Records (`docs/adr/01..06`), verification limits ([docs/verification_and_limits.md](docs/verification_and_limits.md)), strict-CSP browser playground scripts, and static benchmark media documented in [docs/showcase/MEDIA.md](docs/showcase/MEDIA.md).

## Dependencies and Third-Party Material

- **Runtime**: CPython 3.12+ standard library only (`dependencies = []`). No third-party Python packages are required or vendored for CLI execution, live governance computation, replay, or unit tests.
- **Browser Playground**: Zero external CDN assets, zero bundlers, and zero runtime frameworks. Node.js 22+ is used only as a test/CI runner for JS/Python numerical parity checks.
- **Build metadata**: Declares optional `setuptools>=68` (`pyproject.toml`); `setuptools` is not vendored in this repository and is not required to run the CLI or test suite.
- **Third-party icon artwork**: Lucide `1.8.0` icon artwork (ISC License, with Feather-derived icons under MIT License) used in showcase assets retains its full license text and attribution in [docs/showcase/LUCIDE-LICENSE.txt](docs/showcase/LUCIDE-LICENSE.txt) and [docs/showcase/MEDIA.md](docs/showcase/MEDIA.md).
- **CI references**: `.github/workflows/ci.yml` references GitHub Actions workflows and hosted runners; external tools retain their respective licenses and marks.

## Trademarks

Product, specification, and company names appearing in documentation identify their respective products or services. All marks remain the property of their respective owners, and no endorsement is implied.

## Engineering Safety Limits

All outputs produced by `replay` and `live_governance` modes—as well as the browser playground and static showcase figures—are strictly non-manufacturing governance and synthetic verification illustrations. Across every public execution path, all five safety switches remain permanently `false`:

- `verified_truth = false`
- `engineering_approval = false`
- `can_enter_p2 = false`
- `production_approved = false`
- `manufacturing_release = false`

All 72 engineering acceptance items in [contracts/acceptance-checklist-72.json](contracts/acceptance-checklist-72.json) remain `NOT_RUN`. Nothing in this repository certifies physical geometry, real-world drawing fidelity, or shop-floor manufacturing release.
