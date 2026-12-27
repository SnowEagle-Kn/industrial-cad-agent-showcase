# Architecture

`industrial-cad-agent-showcase` (`v0.4.0`) presents the public source-available `MITNC-1.0` (`MIT + NO CLAUDE`) governance spine, orchestration contracts, deterministic replay harness, and clean-room local governance compute layer derived from a dual-entry industrial CAD workflow. The private B-Rep modeling, calibrated drawing intake, measured readback, and rendering core remain physically isolated outside this repository.

## Two entries, one workflow

```text
Concept brief  → shared facts → five candidates → blind review → selected concept
Drawing source → object record → supported conditions and unknowns → review
Both paths     → supplement → current revision → confirmation → gated delivery
```

The concept route separates five design seats from a blind judge via neutral evidence projection and 128-vertex weight sensitivity. The drawing route tracks supported entities alongside explicit unknowns and binds confirmations to the exact input revision. G1 checks minimum engineering data before handover; G2 requires an independent, revision-bound authorization event.

## Modules

| Layer | Responsibility | Public entry points |
|---|---|---|
| Tier B · Source-derived governance | 25-state transitions, v1.1 blind projection and neutral evidence, seven-criteria interval scoring with 128 shared weight vertices, revision-bound invalidation | [State machine](../cad_agent_showcase/governance/state_machine.py), [anonymizer](../cad_agent_showcase/governance/anonymize.py), [scoring](../cad_agent_showcase/governance/scoring.py), [confirmation](../cad_agent_showcase/governance/confirm.py) |
| Tier B2 · Clean-room live governance | Four-state parameter readiness gate with bounded finite-domain AST evaluator (`<= 1e12`), and 2D Euclidean plate/hole/slot clearance probe | [Parameter bridge](../cad_agent_showcase/governance/parameter_bridge.py), [2D geometry probe](../cad_agent_showcase/governance/geometry_probe_2d.py), [Live CLI](../cad_agent_showcase/cli.py) |
| Tier B · Contracts | 12 Draft 2020-12 schemas, one runtime policy for carrier/projection rules, a 72-item checklist kept at `NOT_RUN` and checklist coverage verification | [Contracts](../contracts/), [runtime validation](../cad_agent_showcase/governance/schema_runtime.py), [checklist verifier](../contracts/verify_checklist.py) |
| Tier C · Orchestration | Gates, blind evaluation handoff, lifecycle bindings, and the delivery-bundle contract | [Gates](../cad_agent_showcase/orchestration/gating.py), [handoff](../cad_agent_showcase/orchestration/session_handoff.py), [lifecycle](../cad_agent_showcase/orchestration/lifecycle.py), [delivery](../cad_agent_showcase/orchestration/delivery_bundle.py) |
| Tier C · Boundary, replay &amp; playground | Seven capability operations, explicit refusal contract, digest-checked replay adapter, and strict-CSP browser playground (`<= 1e-9` JS/Python parity) | [Port](../cad_agent_showcase/ports/core_engine.py), [replay adapter](../cad_agent_showcase/engines/replay_stub.py), [Showcase](showcase/index.html) |
| Tier A · Private industrial core (excluded) | Calibrated PDF/DXF source intake, full 7-state parameter mapping, OCCT B-Rep construction and measurement, native drawing generation, independent readback, and scene rendering | Documented via capability boundary and synthetic provenance in [Showcase](showcase/index.html) and [Verification &amp; Limits](verification_and_limits.md) |

## Live governance vs. replay contract

1. **Mode-Engine-Evidence isolation**: `cad_agent_showcase/contracts.py` enforces an exact allowlist of `(mode, engine, evidence_type)` triples:
   - `("replay", "ReplayEngine", "replay")` for `demo * --replay` and `verify-boundary`;
   - `("live_governance", "GovernanceEngine", "local_compute")` for `eval-live` and `gate-live`.
2. **Clean-room synthetic 2D boundary**: `gate-live` evaluates G1 minimum data, four-state parameters (`measured`/`derived`/`assumed`/`undefined`), and 2D Euclidean clearances on user-supplied JSON (max 256 KB, finite bounded numbers). It reports explicit per-stage statuses (`PASS`/`REJECTED`/`NOT_RUN`/`SKIPPED`) and never claims 3D B-Rep validation or manufacturing readiness.
3. **Replay contract**: The replay engine accepts only declared synthetic fixture IDs and expected digests. Unsupported replay inputs return `UNSUPPORTED_REPLAY_INPUT`; private capability probes return `CORE_CAPABILITY_HIDDEN_IN_PUBLIC_REPO`.
4. **Confirmation binding**: A confirmation binds task, entry, and revision digests separately from timestamps. Material changes create a new revision and invalidate stale approvals. Outbox, send, consume, and ACK remain separate evidence boundaries. See [ADR 05](adr/05-revision-binding-and-handoff.md) and [ADR 04](adr/04-independent-readback.md).

## Package layout and safety invariants

Run `python -m cad_agent_showcase` from the repository root. See [README](../README.md) for quick-start commands and [Verification &amp; Limits](verification_and_limits.md) for the complete verification matrix and scope limits.

All 72 engineering acceptance items remain `NOT_RUN`, and all five safety switches (`verified_truth`, `engineering_approval`, `can_enter_p2`, `production_approved`, `manufacturing_release`) remain permanently `false`.
