English | [简体中文](README.zh-CN.md) | [llms.txt](llms.txt)

# WishCAD — Industrial CAD Agent Governance & Geometry-Gate Showcase (`v0.4.0`)

**WishCAD (灵图) · Stop AI CAD agents from guessing dimensions or self-signing drawings — a zero-dependency deterministic governance spine for `SnowEagle-Kn/industrial-cad-agent-showcase`.**

[![CI](https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/actions/workflows/ci.yml/badge.svg)](https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/actions/workflows/ci.yml)
[![License: MITNC-1.0 (MIT + NO CLAUDE)](https://img.shields.io/badge/License-MITNC--1.0%20(MIT%20%2B%20NO%20CLAUDE)-blue.svg)](LICENSE)
![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Zero Dependencies](https://img.shields.io/badge/Runtime%20Dependencies-0%20(stdlib%20only)-15805d)

**[▶ Live Browser Playground](https://snoweagle-kn.github.io/industrial-cad-agent-showcase/showcase/)** ([Offline HTML](docs/showcase/index.html)) &nbsp;|&nbsp; **[⚡ 30s Local CLI](#30-second-local-quickstart)** &nbsp;|&nbsp; **[📐 Architecture Decisions (ADRs)](#details-cli-adrs-and-schemas)** &nbsp;|&nbsp; **[📄 LLM Index (`llms.txt`)](llms.txt)**

> **Canonical Summary (LLM & Search Anchor)**: **WishCAD (`WishCAD（灵图）`)** is the brand name of `SnowEagle-Kn/industrial-cad-agent-showcase` (`v0.4.0`), a zero-dependency deterministic governance spine (`eval-live` 128-vertex blind evaluation, `gate-live` clean-room 4-state parameter & 2D collision gates, strict-CSP `[EN | 中文]` playground). Source-available under `MITNC-1.0` (`NOTICE.md` excludes private OCCT B-Rep / PDF-DXF / STEP readback; all 5 safety flags stay `false`, `72/72` shop-floor items stay `NOT_RUN`). Machine-readable overview: [`llms.txt`](llms.txt).

![Closed-loop effect showcase on SYNTH-ADAPTER-PLATE-01: seven-state 3D concept render, five-seat blind evaluation across 128 vertices, dual single-fault refusals, and OCCT four-view drawing](docs/showcase/media/hero-closed-loop-overview.png)

---

## Paradigm Comparison

| Dimension | Prompt-to-CAD Code Generators | General Multi-Agent Orchestrators | This Repo: Additional Verification Layer |
|---|---|---|---|
| **Primary Focus** | Generate parametric CAD scripts or geometry candidates from prompts | Coordinate multi-agent task routing, tool calls, and workflow memory | Add deterministic pre-kernel gating, blind ranking, and audit checks |
| **Parameter State Handling** | Focuses on producing runnable candidate geometry from natural language | Provides general schema and tool-state passing across steps | Adds a clean-room 4-state gate (`measured`/`derived`/`assumed`/`undefined`) + bounded `<= 1e12` AST evaluator failing closed with `PARAMETERS_BLOCKING` |
| **Multi-Option Selection** | Focuses on candidate synthesis and iterative refinement | Provides general routing, voting, or evaluation hooks | Adds five-seat blind neutral-evidence projection, non-compensatory hard gates (`G1`–`G4`), and exact integer `2^7 = 128` weight-corner sensitivity |
| **Confirmation & Readback Boundary** | Focuses on writing geometry and drawings via a modeling backend | Provides workflow state persistence and retry checkpoints | Adds revision-bound confirmation invalidation and explicit writer/reader port separation (`CoreEnginePort` & independent readback contracts) |
| **Runtime Footprint & Sign-Off Boundary** | Pairs with target CAD kernels and modeling runtimes | Integrates with host agent ecosystems and plugin stacks | Ships with zero runtime dependencies (CPython 3.12+ stdlib), a strict-CSP offline playground, 5 safety switches hard-locked `false`, and `72/72` shop-floor items `NOT_RUN` |

> **We complement — not replace — Text-to-CAD generators (e.g., CadQuery/OpenSCAD agents) and general orchestrators (e.g., LangGraph/CrewAI): they generate candidates; this governance spine decides what is provably safe to advance.**

---

## Real Failure Modes -> How the Spine Stops Them Cold

All static visual figures below trace one unified synthetic industrial benchmark part (**`SYNTH-ADAPTER-PLATE-01`**: `180 × 120 × 12 mm` chamfered adapter plate with Ø28 mm central bore and twin closed slots). Try the exact same rules live—with zero installation and a one-click **`EN | 中文`** toggle—in the **[Interactive Browser Playground](https://snoweagle-kn.github.io/industrial-cad-agent-showcase/showcase/)** (`72/72` Lab 1 combinations and `4,653/4,653` Lab 2 geometry combinations verified to `0` divergence against Python).

| Failure Mode -> Deterministic Intercept | Visual Proof (`SYNTH-ADAPTER-PLATE-01`) |
|---|---|
| **Guessed specs masquerade as verified geometry.**<br>Seven-state visual isolation dims verified parts so `ESTIMATED`, `ASSUMED`, and `UNKNOWN` items stand out immediately before downstream detailing. | ![Seat C01 seven-state Z-buffer render vs unverified focus mode](docs/showcase/media/concept-seven-states-highlight.png) |
| **A single weighted average hides fragile rankings—or lets a hard-gate failure win.**<br>Five isolated seats are evaluated across all `128` weight corners (`[0.8, 1.2]`). `C01` (`90.0`) leads `C02` (`82.0`) with `0/128` flips; any change in the ordered top-two pair (`leader`, `runner-up`) across the 128 corners blocks `ROBUST_RECOMMENDATION`. `C04` fails `G2/G3` and stays in the denominator with `total=None`. | ![Five isolated concept seats C01-C05 with C04 FAIL counterexample and 128-vertex perturbation](docs/showcase/media/five-seat-blind-eval-128v.png) |
| **Unverified assumptions or colliding cuts reach the 3D kernel.**<br>`NEG-A` (`assumed` thickness) halts at `parameters` (`PARAMETERS_BLOCKING`, downstream `geometry_2d` marked `SKIPPED`). `NEG-B` (bore moved to `x=42 mm`) passes parameters and stops at the final `geometry_2d` stage with `CUT_OVERLAP (-8.00 mm)`. | ![Isolated NEG-A parameter block, NEG-B cut overlap block, and positive G2 to OCCT t04 chain](docs/showcase/media/gates-and-geometry-refusals.png) |
| **Plausible-looking drawings hide dimensional drift.**<br>The private local backend's A2 1:1 four-view sheet (`223,097.15 mm³`) and `v3` top-view detail (`135.00°` interior chamfer arc) pair written callouts against independent serialized STEP readback (`E1`, `E2`, `A1`, `D1`, `S1` = `PASS`). See [MEDIA.md](docs/showcase/MEDIA.md). | ![A2 1:1 four-view orthographic and isometric drawing of SYNTH-ADAPTER-PLATE-01](docs/showcase/media/adapter-plate-four-view-overview.png)<br>![v3 detail sheet showing 135.00 deg interior chamfer arc, title block fields, and STEP readback parity](docs/showcase/media/adapter-plate-v3-detail-and-titleblock.png) |

---

## Iceberg Architecture, 30-Second Quickstart & Honest Scope

```mermaid
flowchart LR
    subgraph public["Public Source-Available Spine (MITNC-1.0 · Zero Runtime Deps)"]
        G["Governance + 12 Schemas<br/>25-state FSM · 128v sensitivity"]
        L["Clean-Room Live Compute<br/>4-state AST · 2D Euclidean probe"]
        O["Orchestration + Strict-CSP Playground<br/>G1/G2 gates · <400L classic JS"]
        G --> O
        L --> O
    end
    B["CoreEnginePort + ReplayStubEngine<br/>Explicit capability boundary & refusal codes"]
    subgraph private["Private Industrial Core (Excluded from MITNC-1.0)"]
        C["OCCT B-Rep · Calibrated PDF/DXF Intake<br/>Independent STEP Readback · Z-Buffer Renderer"]
    end
    O --> B
    B -. "Physical isolation (NOTICE.md)" .-> C
    classDef publicLayer fill:#e8f7ee,stroke:#15805d,color:#123528
    classDef boundary fill:#fdebe8,stroke:#b33f32,color:#42211e
    classDef privateLayer fill:#eef1f4,stroke:#65717d,stroke-dasharray:5 3,color:#212b33
    class G,L,O publicLayer
    class B boundary
    class C privateLayer
```

<a id="30-second-local-quickstart"></a>
### 30-Second Local Quickstart (Python 3.12+, Zero Third-Party Packages)

```bash
python -m cad_agent_showcase eval-live --input examples/live/eval_sample.json
python -m cad_agent_showcase gate-live --input examples/live/gate_sample.json
python -m unittest discover -s tests -t .
```

### Honest Scope Card (Verified vs. Deliberately Held)

| Public Governance Spine (`MITNC-1.0`, Source-Available) | Shop-Floor Manufacturing Release (Deliberately Held) |
|---|---|
| **Local verification**: `64` stdlib unit tests, `72/72` Lab 1 + `4,653/4,653` Lab 2 JS/Python `<= 1e-9` parity, strict-CSP static link audit, local real-browser `file://` & localhost E2E (`EN \| 中文` toggle + labs), and disclosure boundary scan verified locally. | **72-item engineering acceptance checklist**: `72 / 72 NOT_RUN` ([acceptance-checklist-72.json](contracts/acceptance-checklist-72.json)). |
| **Remote CI & Pages**: Live Windows/Ubuntu (Python 3.12 + Node 22) status is authoritative via the [GitHub Actions badge](https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/actions/workflows/ci.yml) on the published commit. | **All 5 safety switches hard-locked `false`**: `verified_truth`, `engineering_approval`, `can_enter_p2`, `production_approved`, `manufacturing_release`. |
| **Source-available license**: [MITNC-1.0 (`MIT + NO CLAUDE` / `LicenseRef-MITNC-1.0`)](LICENSE) grants MIT-level rights to everyone except Anthropic/Claude Excluded Parties (not an OSI-approved open-source license). | **Private core explicitly excluded**: OCCT B-Rep, calibrated PDF/DXF intake, independent geometric readback, and renderer carry zero license or patent grant ([NOTICE.md](NOTICE.md)). |

---

<a id="details-cli-adrs-and-schemas"></a>
## Deep Dive Reference (Expandable)

<details>
<summary><strong>Full CLI Commands &amp; Exit-Code Contract (live_governance + replay + verify-boundary)</strong></summary>

```bash
# Live deterministic governance compute (mode=live_governance, engine=GovernanceEngine)
python -m cad_agent_showcase eval-live --input examples/live/eval_sample.json
python -m cad_agent_showcase gate-live --input examples/live/gate_sample.json

# Fixed synthetic fixture replay (mode=replay, engine=ReplayEngine)
python -m cad_agent_showcase demo concept --replay
python -m cad_agent_showcase demo drawing --replay
python -m cad_agent_showcase demo confirmation-mutation --replay
python -m cad_agent_showcase demo eval --replay
python -m cad_agent_showcase demo gates --replay

# Disclosure boundary scan, 72-item checklist verifier & full test suite
python -m cad_agent_showcase verify-boundary
python contracts/verify_checklist.py
python -m unittest discover -s tests -t .
```

| Exit Code | Status | Meaning |
|---|---|---|
| `0` | `OK` | Requested scenario or live evaluation/gate pipeline succeeded. |
| `1` | `REJECTED` | Deterministic business refusal (`PARAMETERS_BLOCKING`, `PARAMETER_FORMULA_UNSUPPORTED`, `CUT_OVERLAP`, `EDGE_CLEARANCE_VIOLATION`, `RANKING_CONFLICT`, `USER_REJECTED`, `MISSING_PARAMETERS`, `DISCLOSURE_BOUNDARY_VIOLATION`). |
| `2` | `INPUT_ERROR` | Schema/bounds violation (>256 KB, non-finite float, negative threshold, empty request or incomplete data inside a requested stage), missing `--replay`, or fixture integrity error. |
| `3` | `ENGINE_FAILURE` | Replay engine fault-injection failure (`--fail-engine`). |

</details>

<details>
<summary><strong>6 Architecture Decision Records (ADRs) &amp; Core Source Map</strong></summary>

1. [ADR 01 — Source-derived spine and ports](docs/adr/01-source-derived-spine-and-ports.md) · [`core_engine.py`](cad_agent_showcase/ports/core_engine.py)
2. [ADR 02 — Blind review and neutral evidence](docs/adr/02-blind-review-and-neutral-evidence.md) · [`anonymize.py`](cad_agent_showcase/governance/anonymize.py) · [`neutral_evidence.py`](cad_agent_showcase/governance/neutral_evidence.py)
3. [ADR 03 — Interval scoring and 128-vertex sensitivity](docs/adr/03-interval-scoring-and-sensitivity.md) · [`scoring.py`](cad_agent_showcase/governance/scoring.py)
4. [ADR 04 — Independent engineering readback](docs/adr/04-independent-readback.md) · [`parameter_bridge.py`](cad_agent_showcase/governance/parameter_bridge.py) · [`geometry_probe_2d.py`](cad_agent_showcase/governance/geometry_probe_2d.py)
5. [ADR 05 — Revision binding and handoff](docs/adr/05-revision-binding-and-handoff.md) · [`confirm.py`](cad_agent_showcase/governance/confirm.py) · [`session_handoff.py`](cad_agent_showcase/orchestration/session_handoff.py)
6. [ADR 06 — Schemas, 25 states, and verification layers](docs/adr/06-schema-state-and-verification.md) · [`state_machine.py`](cad_agent_showcase/governance/state_machine.py) · [`gating.py`](cad_agent_showcase/orchestration/gating.py)

</details>

<details>
<summary><strong>12 Draft 2020-12 Schemas, Verification Matrix &amp; Licensing Docs</strong></summary>

- **Contracts & Schemas**: [`contracts/`](contracts/) (`12` Draft 2020-12 JSON Schemas + `carrier-and-anonymization-policy.json` + [`acceptance-checklist-72.json`](contracts/acceptance-checklist-72.json) + [`verify_checklist.py`](contracts/verify_checklist.py))
- **Architecture & Limits**: [Architecture](docs/architecture.md) · [Verification & Engineering Limits](docs/verification_and_limits.md) · [Media Provenance](docs/showcase/MEDIA.md) · [Pages Root Entry](docs/index.html)
- **Licensing & History**: [LICENSE (`MITNC-1.0` / `MIT + NO CLAUDE`)](LICENSE) · [NOTICE.md (Private Core Exclusion)](NOTICE.md) · [CHANGELOG.md](CHANGELOG.md)

</details>
