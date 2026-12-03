# Industrial CAD Agent Showcase

**Agent-Engineered Dual-Entry CAD Governance & Orchestration Spine (v0.3.0 Effect Showcase)**  
**Agent 工程化工业 CAD 双入口编排与可信治理骨架（v0.3.0 完整效果展示版）**

[CI configuration · Windows and Ubuntu · Python 3.12](.github/workflows/ci.yml) · **30,588 lines local / ~5,000 lines public spine** · [Core protection · Port and replay stub](cad_agent_showcase/ports/core_engine.py) · [Rights · Source display](RIGHTS-AND-SOURCES.md)

![Closed-loop effect showcase on SYNTH-ADAPTER-PLATE-01: 7-state concept 3D, 5-seat blind eval across 128 vertices, dual single-fault gates, and OCCT four-view drawing](docs/showcase/media/hero-closed-loop-overview.png)

What does it take to build a 30,588-line industrial CAD system with AI agents while keeping unverified model outputs away from the shop floor?

The local system spans 82 core Python modules across a multi-seat concept workflow, a parameter bridge with seven evidence states, and an OCCT B-Rep modeling and drawing backend. This repository presents its source-derived Python governance, orchestration, and contract layers alongside closed-loop pre-generated visual outputs from a unified synthetic benchmark part (**`SYNTH-ADAPTER-PLATE-01`**). Proprietary geometry, calibrated PDF/DXF parsing, and independent engineering readback stay behind `CoreEnginePort`.

怎样用 AI Agent 构建一套 30,588 行的工业 CAD 系统，并阻止未经核验的模型输出进入加工现场？

本地系统的 82 个核心 Python 模块覆盖多席概念工作流、七态参数桥、OCCT B-Rep 建模与出图后端。本仓库公开从同一工程抽取的 Python 治理、编排与契约层，并附基于统一合成基准件 **`SYNTH-ADAPTER-PLATE-01`** 实跑产出的五幕闭环可视化证据。私有几何内核、PDF/DXF 标定解析和独立工程回读留在 `CoreEnginePort` 另一侧。

[Interactive Showcase (Offline & Pages) / 交互展示页](docs/showcase/index.html) · [GitHub Pages / 在线预览](https://snoweagle-kn.github.io/industrial-cad-agent-showcase/showcase/) · [Architecture / 架构](docs/architecture.md) · [Media Provenance / 素材溯源](docs/showcase/MEDIA.md) · [Releases / 版本](https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/releases)

Open [docs/showcase/index.html](docs/showcase/index.html) locally with the `docs/showcase/` directory intact, or browse via GitHub Pages once `/docs` is enabled.  
保留完整的 `docs/showcase/` 目录即可在本地浏览器打开交互展示页，或在启用 `/docs` 后通过 GitHub Pages 在线浏览。

<a id="overview--项目概览"></a>
## Public and private architecture / 公开层与私有层

```mermaid
flowchart LR
    subgraph public["Public runnable spine / 公开可运行骨架"]
        G["Governance + contracts<br/>治理与契约"]
        O["Orchestration + skill contracts<br/>编排与角色契约"]
        G --> O
    end
    B["CoreEnginePort + ReplayStubEngine<br/>Fixture allowlist · exit 1 on refusal<br/>夹具白名单 · 拒止时退出 1"]
    subgraph private["Private industrial core / 私有工业内核（未分发）"]
        C["OCCT B-Rep · Vector PDF/DXF calibration<br/>Independent readback · Z-buffer renderer"]
    end
    O --> B
    B -. "Capability boundary / 能力边界" .-> C
    classDef publicLayer fill:#e8f7ee,stroke:#15805d,color:#123528
    classDef boundary fill:#fdebe8,stroke:#b33f32,color:#42211e
    classDef privateLayer fill:#eef1f4,stroke:#65717d,stroke-dasharray:5 3,color:#212b33
    class G,O publicLayer
    class B boundary
    class C privateLayer
```

The local count is the physical line total for the 82-module baseline. The public estimate counts nonblank lines other than comment-only lines in the governance, orchestration, core port, and replay-stub implementations. Package markers and legacy compatibility wrappers are outside that count.

本地数字为冻结基线 82 个模块的物理行数。公开估值统计治理、编排、核心端口及回放桩实现中的非空、非纯注释行，包标记及旧兼容包装不计入。

## Five-Act Closed-Loop Effect Showcase (`SYNTH-ADAPTER-PLATE-01`) / 五幕闭环效果展示

All figures below trace one unified synthetic industrial adapter mounting plate (`180 × 120 × 12 mm`, 45° chamfer producing a `135.00°` interior angle, central Ø28 mm bore, twin closed slots, and `4 × 2` mounting hole grid) through the local active stack:

以下全部视觉实录与实测数值均来自同一合成转接安装板算例 `SYNTH-ADAPTER-PLATE-01`（`180 × 120 × 12 mm`，45° 倒角产出 `135.00°` 内角、中央 Ø28 mm 通孔、双闭合腰槽与 `4 × 2` 安装孔阵列）：

### Act 2 · Seven-State 3D Evidence & Five-Seat Blind Review (128 Vertices) / 七态 3D 着色与五席盲评

| Seven-State Evidence Isolation / 七态证据隔离 | Five-Seat Blind Eval & 128-Vertex Sensitivity / 五席盲评与 128 顶点扰动 |
|---|---|
| ![Seat C01 seven-state Z-buffer render vs unverified focus mode](docs/showcase/media/concept-seven-states-highlight.png) | ![Five isolated concept seats C01-C05 with C04 FAIL counterexample and 128-vertex perturbation](docs/showcase/media/five-seat-blind-eval-128v.png) |
| Deterministic 3D Z-buffer render visually isolates `ESTIMATED` (orange translucent), `ASSUMED` (yellow dashed), and `UNKNOWN` (wireframe) from verified facts. / 确定性三维渲染将估算、假设与未知项与实测结构严格隔离。 | Measured run: `C01` (`90.0`, `ROBUST_RECOMMENDATION`) leads `C02` (`82.0`) on all `128 / 128` weight vertices (`0` flips, margin `3.33–12.31`); `C03` (`75.0`), `C05` (`69.6`), and `C04` (`FAIL` on `G2/G3`, `total=None`, retained in denominator). Independent `±1` score perturbation envelope: `robust_to_independent_score_uncertainty = false` (worst-case `-26.67`, reported separately without altering base weights). / 实测：`C01` 在全 128 权重顶点下 0 反转领先；`C04` 硬门失败留存分母；独立 `±1` 评分扰动包络为不稳健（`false`，最坏差值 `-26.67`，按规程独立披露）。 |

### Act 3 & Act 4 · Single-Fault Refusals & OCCT B-Rep Drawings with Readback / 单故障拦截与工程出图核对

| Isolated Single-Fault Refusals / 双单故障拦截实录 | A2 1:1 Four-View Engineering Drawing / A2 1:1 四视图工程概览 |
|---|---|
| ![Isolated NEG-A parameter block, NEG-B cut overlap block, and positive G2 to OCCT t04 chain](docs/showcase/media/gates-and-geometry-refusals.png) | ![A2 1:1 four-view orthographic and isometric drawing of SYNTH-ADAPTER-PLATE-01](docs/showcase/media/adapter-plate-four-view-overview.png) |
| `NEG-A` (`ASSUMED` thickness, valid geometry) stops at parameter bridge (`exit 1`, `PARAMETERS_BLOCKING`). `NEG-B` (valid params, overlapping bore/slot) crosses bridge (`exit 0`) and stops at geometry probe (`exit 2`, `CUT_OVERLAP`, `-8.0 mm`). / 两项单故障独立拦截，互不遮蔽。 | Full `180 × 120 × 12 mm` A2 1:1 sheet with `135.00°` chamfer callout, `DC1 2:1`, `Ra 3.2`, Datums `A`/`B`, and zero view overlap (`LOCAL_CHECK_PASSED`, STEP volume `223,097.15 mm³`). / 完整 A2 四视图概览，零视图重叠与引线穿图。 |

| `v3` Top-View Detail (`135.00°` Interior Angle), Title Block & Independent Readback Parity / `v3` 顶视详图、标题栏与独立写读核对 |
|---|
| ![v3 detail sheet showing 135.00 deg interior chamfer arc, title block fields, and STEP readback parity](docs/showcase/media/adapter-plate-v3-detail-and-titleblock.png) |
| `t04` independent serialized STEP readback confirms `E1=180.00 mm`, `E2=120.00 mm`, `A1=135.00°` (`acos` recomputation), `D1=Ø28.00 mm`, and `S1=48.00 mm` with `LOCAL_CHECK_PASSED` across 14 overview pages and 7 `v3` detail pages. [Media provenance / 素材溯源](docs/showcase/MEDIA.md) |

## Agent engineering in practice / Agent 工程怎么做

| Failure mode / 常见问题 | Project response / 工程解法 | Source / 源码 |
|---|---|---|
| Workflow drifts across turns / 跨轮状态漂移 | 25 named states, Draft 2020-12 contracts, one runtime policy, and separate verification layers / 25 个具名状态、Draft 2020-12 契约、一份运行策略与独立分层记录 | [State machine](cad_agent_showcase/governance/state_machine.py) · [Contracts](contracts/) |
| Reviewer sees author cues / 评审看到作者线索 | Five isolated design seats and a v1.1 path-safe projection into readable neutral evidence / 五席隔离设计，v1.1 将引用按路径约束投影到可读的中性证据 | [Anonymizer](cad_agent_showcase/governance/anonymize.py) · [Evidence mapping](cad_agent_showcase/governance/neutral_evidence.py) |
| A single score hides uncertainty / 单一分数掩盖不确定性 | Seven interval-valued criteria, 128 shared weight vertices, and explicit sensitivity reporting / 七维区间评分、128 个共同权重顶点及敏感性显式报告 | [Scoring](cad_agent_showcase/governance/scoring.py) |
| Generated output appears to attest to itself / 写出文件后用写侧结论自证 | Independent readback as a private engineering pattern and an explicit seven-operation public port / 私有工程采用独立回读，公开层以七操作端口标出边界 | [Port](cad_agent_showcase/ports/core_engine.py) · [Readback decision](docs/adr/04-independent-readback.md) |
| Stale approval or outbox mistaken for delivery / 旧确认或入箱被误用为当前交付 | Revision-bound invalidation and distinct outbox, send, consume, and ACK states / 版本绑定失效，分别登记入箱、发送、消费和 ACK | [Confirmation](cad_agent_showcase/governance/confirm.py) · [Handoff](cad_agent_showcase/orchestration/session_handoff.py) |
| A missing datum or model-generated consent slips through / 缺少数据或模型自签后继续 | G1 holds back insufficient engineering inputs. G2 checks for a separate host event / G1 阻断工程数据缺项，G2 核验独立宿主事件 | [Gates](cad_agent_showcase/orchestration/gating.py) · [Skill contracts](skills/) |

<a id="technical-details--技术说明"></a>
<a id="public-v010-replay--公开-v010-回放包"></a>
## Run it locally / 本地运行验证

From the repository root, use Python 3.12 and keep the package, contracts, fixtures, and examples together. Run the six CLI commands and unit tests in order or independently.  
在仓库根目录使用 Python 3.12，保留包、契约、夹具和示例目录。下面 CLI 命令与单元测试可依次或独立运行。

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

Measured `verify-boundary` output summary / `verify-boundary` 实跑摘要：

```json
{
  "can_enter_p2": false,
  "code": "OK",
  "command": "verify-boundary",
  "data": { "boundary_probes": 2, "fixed_assets_verified": 23, "problems": [] },
  "engine": "ReplayEngine",
  "engineering_approval": false,
  "evidence_type": "replay",
  "production_approved": false,
  "status": "OK",
  "verified_truth": false
}
```

The first five commands exercise the concept path, drawing path, revision invalidation, blind evaluation, and gates. `verify-boundary` exercises the core refusal boundary and scans the local distribution. The unit suite includes [test_disclosure_boundary.py](tests/test_disclosure_boundary.py) and [test_showcase_links.py](tests/test_showcase_links.py) (which runs identically on both Git checkouts and `.git`-less `git archive` snapshots). Exit `0` means the requested scenario matched, including an expected refusal inside a self-check. Exit `1` is a refusal or a disclosure finding, `2` is invalid input, usage, or fixture integrity, and `3` is an engine or replay-stage failure. Replay confirmations carry `replay_simulated` evidence.

前五条分别演练概念链、图纸链、版本变更失效、盲评及门控。`verify-boundary` 演练私有核心拒止边界并扫描本地分发内容。单元测试包含[分发边界测试](tests/test_disclosure_boundary.py)与[展示链接测试](tests/test_showcase_links.py)（在 Git 检出与不含 `.git` 的 `git archive` 解包快照中判定完全一致）。退出码 `0` 表示场景符合预期，包括自检中的预期拒止。`1` 表示拒止或发现分发边界问题，`2` 表示输入、用法或夹具完整性错误，`3` 表示引擎或回放阶段失败。回放确认标记为 `replay_simulated`。

The repository contains **12 Draft 2020-12 schemas and one runtime policy**. The [checklist verifier](contracts/verify_checklist.py) checks the structure and coverage of the [72-item checklist](contracts/acceptance-checklist-72.json), whose item statuses are all `NOT_RUN`. The [workflow configuration](.github/workflows/ci.yml) defines Windows and Ubuntu jobs. Check the status for the commit you are using. [GitHub Actions / 运行状态](https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/actions)

仓库包含 **12 份 Draft 2020-12 Schema 和一份运行策略**。核验器检查 72 项清单的结构及覆盖，全部条目状态为 `NOT_RUN`。CI 配置定义 Windows 和 Ubuntu 作业，请按所使用的提交查看运行状态。 [GitHub Actions / 运行状态](https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/actions)

## Architecture decisions / 工程决策记录

1. [Source-derived spine and ports / 同源骨架与端口隔离](docs/adr/01-source-derived-spine-and-ports.md) — Run the public control flow with a fixed-fixture adapter. / 用固定夹具适配器运行公开控制流。
2. [Blind review and neutral evidence / 盲评与中性证据](docs/adr/02-blind-review-and-neutral-evidence.md) — Keep proof readable while removing author cues. / 清除作者线索并保留证据可读性。
3. [Interval scoring and sensitivity / 区间评分与敏感性](docs/adr/03-interval-scoring-and-sensitivity.md) — Find rankings that can reverse across the weight and score envelope. / 找出在权重与评分区间内可能反转的排序。
4. [Independent readback / 写读独立核对](docs/adr/04-independent-readback.md) — Use a separate reader to catch plausible-looking drawing errors. / 用独立读侧发现外观上难以察觉的出图错误。
5. [Revision binding and handoff / 版本绑定与交接](docs/adr/05-revision-binding-and-handoff.md) — Invalidate old decisions and require separate handoff evidence. / 使旧决策失效并逐阶段核验交接证据。
6. [Schemas, states and verification / 契约、状态与分层验证](docs/adr/06-schema-state-and-verification.md) — Give data shape, workflow transitions, and engineering evidence distinct checks. / 分别核验数据形状、流程迁移与工程证据。

<a id="source-access-and-rights--源码与权利"></a>
## Rights and engineering limits / 权利与工程边界

Source is displayed with rights reserved, subject to applicable law, platform terms and explicit agreements. The [source-display terms](LICENSE-PENDING.md) and [rights and sources](RIGHTS-AND-SOURCES.md) define the permitted scope. A standard open-source license is absent.

源码展示、权利保留，受适用法律、平台条款和明确协议约束。准许范围见[源码展示条款](LICENSE-PENDING.md)与[权利及来源](RIGHTS-AND-SOURCES.md)。许可形式为保留权利的源码展示。

Public runs use fixed synthetic fixtures, pre-generated media, and simulated handoff and confirmation records. Live agents, CAD generation, real user drawings, and manufacturing approval are outside the public scope. The 72-item checklist remains `NOT_RUN`. The engineering flags `verified_truth`, `engineering_approval`, `can_enter_p2`, and `production_approved` remain `false`. [Boundary details / 边界说明](docs/architecture.md)

公开运行限固定合成夹具、预生成素材及模拟交接和确认记录。实时 Agent、工业 CAD 出图、真实用户图纸处理和制造批准均在公开范围之外。72 项清单保持 `NOT_RUN`，四个工程标记 `verified_truth`、`engineering_approval`、`can_enter_p2` 和 `production_approved` 均为 `false`。 [边界说明 / Boundary details](docs/architecture.md)
