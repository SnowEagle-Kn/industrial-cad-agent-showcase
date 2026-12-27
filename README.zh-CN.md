[English](README.md) | 简体中文 | [llms.txt](llms.txt)

# WishCAD（灵图）— 工业 CAD Agent 治理骨架与几何门禁展示仓（`v0.4.0`）

**WishCAD (灵图) — Industrial CAD Agent Governance & Geometry-Gate Showcase · 阻止 AI CAD Agent 盲猜尺寸或自签图纸的零依赖确定性治理骨架。**

[![CI](https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/actions/workflows/ci.yml/badge.svg)](https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/actions/workflows/ci.yml)
[![License: MITNC-1.0 (MIT + NO CLAUDE)](https://img.shields.io/badge/License-MITNC--1.0%20(MIT%20%2B%20NO%20CLAUDE)-blue.svg)](LICENSE)
![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![零运行依赖](https://img.shields.io/badge/Runtime%20Dependencies-0%20(stdlib%20only)-15805d)

**[▶ 在线交互式 Playground](https://snoweagle-kn.github.io/industrial-cad-agent-showcase/showcase/)**（[本地离线打开](docs/showcase/index.html)） &nbsp;|&nbsp; **[⚡ 30 秒本地活算](#30-秒本地快启)** &nbsp;|&nbsp; **[📐 6 篇工程决策 ADR](#完整参考折叠区)** &nbsp;|&nbsp; **[📄 LLM 检索索引 (`llms.txt`)](llms.txt)**

> **规范检索摘要（Canonical Summary）**：**WishCAD（灵图）** 对应公开仓库 `SnowEagle-Kn/industrial-cad-agent-showcase`（`v0.4.0`），提供零依赖确定性治理骨架（`eval-live` 128 顶点盲评、`gate-live` Clean-Room 四态参数门与 2D 碰撞探针、严格 CSP `[EN | 中文]` 浏览器试玩）。按 `MITNC-1.0` 源码可用协议发布（`NOTICE.md` 明确排除私有 OCCT B-Rep / PDF-DXF / STEP 独立回读内核；5 项安全开关全为 `false`，72 项现场清单保持 `NOT_RUN`）。机器可读总览见 [`llms.txt`](llms.txt)。

![SYNTH-ADAPTER-PLATE-01 五幕闭环效果总览](docs/showcase/media/hero-closed-loop-overview.png)

---

## 三类范式对比

| 对比维度 | 提示词生 CAD 代码生成器 | 通用多 Agent 编排框架 | 本仓库：额外叠加的可验证检查层 |
|---|---|---|---|
| **主要职责重心** | 将自然语言需求转化为参数化 CAD 建模脚本或候选几何 | 负责多 Agent 间的任务路由、工具调用与工作流记忆管理 | 在进入几何内核或流向车间前叠加确定性门禁、盲评与审计检查 |
| **参数状态管理** | 侧重根据提示词快速产出可运行的候选几何 | 提供跨步骤的通用工具与状态传递机制 | 额外提供 Clean-Room 四态参数门（`measured`/`derived`/`assumed`/`undefined`）+ 有界 `<= 1e12` AST 求值器，未核实即拒止 `PARAMETERS_BLOCKING` |
| **多方案评审选优** | 侧重几何候选生成与交互式迭代修改 | 提供通用路由、投票或自定义评审钩子 | 额外提供五席隔离盲评中性投影、硬门（`G1`–`G4`）不可补偿与精确整数 `2^7 = 128` 权重顶点敏感性检验 |
| **确认与写读边界** | 侧重调用目标建模内核生成三维模型与工程图 | 提供工作流检查点与通用重试编排 | 额外提供输入改版绑定失效与显式写读端口分离（`CoreEnginePort` 及独立回读契约） |
| **运行依赖与放行边界** | 与目标 CAD 内核及建模运行环境协同工作 | 与宿主 Agent 生态及工具插件栈集成 | 零第三方运行依赖（Python 3.12+ 标准库）、严格 CSP 离线试玩、五大工程开关硬锁 `false`、72 项现场清单诚实 `NOT_RUN` |

> **我们是互补而非替代：Text-to-CAD 生成器（如 CadQuery/OpenSCAD Agent）与通用编排框架（如 LangGraph/CrewAI）负责生成候选方案，本治理骨架负责以确定性规则裁决哪些方案可被证明安全地进入下一步。**

---

## 真实翻车场景 -> 系统如何当场拦死

以下静态实录均来自同一合成工业转接安装板算例 **`SYNTH-ADAPTER-PLATE-01`**（`180 × 120 × 12 mm` 倒角板、Ø28 mm 中央通孔、双闭合腰槽）。你也可以零安装打开 **[在线 Playground](https://snoweagle-kn.github.io/industrial-cad-agent-showcase/showcase/)**（右上角支持 **`EN | 中文`** 一键单语切换）亲手拖动滑块复现（Lab 1 全部 `72/72` 组合与 Lab 2 全部 `4,653/4,653` 组合均与 Python 保持 `0` 偏差对齐）：

- **翻车 1 · 把猜测尺寸当实测数流向下游**：七态 3D 证据渲染（[七态图](docs/showcase/media/concept-seven-states-highlight.png)）将 `ESTIMATED`/`ASSUMED`/`UNKNOWN` 从已实证结构中视觉隔离；`gate-live` 参数门遇必填项 `assumed` 直接拒止 `PARAMETERS_BLOCKING`（后续 `geometry_2d` 标 `SKIPPED`）。
- **翻车 2 · 单一均分掩盖排序反转或硬门失败**：五席盲评（[盲评图](docs/showcase/media/five-seat-blind-eval-128v.png)）枚举 `128` 个权重顶点，`C01`（`90.0`）`0/128` 反转稳定领先，当 `128` 顶点中前两名（`leader`/`runner-up`）有序组合发生变化时，阻止授予 `ROBUST_RECOMMENDATION`；`C04` 硬门 `G2/G3 FAIL` 留存分母不得加权补偿。
- **翻车 3 · 通孔侵入腰槽直到重型 3D 重建才暴露**：[单故障拦截图](docs/showcase/media/gates-and-geometry-refusals.png) 展示 `NEG-B` 通孔移至 `x=42 mm` 时于最终 `geometry_2d` 阶段即时拒止 `CUT_OVERLAP (-8.00 mm)`。
- **翻车 4 · 图面看似规整却暗藏尺寸漂移**：私有本地后端的 [A2 四视图](docs/showcase/media/adapter-plate-four-view-overview.png) 与 [`v3` 顶视详图](docs/showcase/media/adapter-plate-v3-detail-and-titleblock.png)（`135.00°` 内角）以独立 STEP 写读复算核验 `E1/E2/A1/D1/S1` 全部一致（素材溯源见 [MEDIA.md](docs/showcase/MEDIA.md)）。

---

## 冰山架构、30 秒快启与诚实边界卡

```mermaid
flowchart LR
    subgraph public["公开源码可用治理骨架（MITNC-1.0 · 零运行依赖）"]
        G["治理与 12 份契约<br/>25 态状态机 · 128 顶点敏感性"]
        L["Clean-Room 局部活算<br/>四态 AST · 2D 欧氏碰撞探针"]
        O["编排与严格 CSP 浏览器试玩<br/>G1/G2 门控 · <400 行经典 JS"]
        G --> O
        L --> O
    end
    B["CoreEnginePort + ReplayStubEngine<br/>显式能力边界与拒止码"]
    subgraph private["私有工业核心（明确排除在 MITNC-1.0 之外）"]
        C["OCCT B-Rep · PDF/DXF 标定解析<br/>独立 STEP 回读 · Z-buffer 渲染器"]
    end
    O --> B
    B -. "物理隔离（见 NOTICE.md）" .-> C
    classDef publicLayer fill:#e8f7ee,stroke:#15805d,color:#123528
    classDef boundary fill:#fdebe8,stroke:#b33f32,color:#42211e
    classDef privateLayer fill:#eef1f4,stroke:#65717d,stroke-dasharray:5 3,color:#212b33
    class G,L,O publicLayer
    class B boundary
    class C privateLayer
```

<a id="30-秒本地快启"></a>
### 30 秒本地快启（Python 3.12+，零第三方依赖）

```bash
python -m cad_agent_showcase eval-live --input examples/live/eval_sample.json
python -m cad_agent_showcase gate-live --input examples/live/gate_sample.json
python -m unittest discover -s tests -t .
```

### 诚实边界对偶卡（本地已验 vs. 刻意不放行）

| 公开治理骨架（`MITNC-1.0` 源码可用） | 车间制造放行（刻意阻断保留） |
|---|---|
| **本地实测通过**：`64` 项标准库单测、`72/72` Lab 1 与 `4,653/4,653` Lab 2 Python/JS `<= 1e-9` 零偏差对齐、严格 CSP 静态审计、真机浏览器 `file://` 与 `127.0.0.1` 双协议验收（含 `EN \| 中文` 切换与实验）、防泄密边界扫描。 | **72 项现场工程验收清单**：全部保持 `72 / 72 NOT_RUN`（[acceptance-checklist-72.json](contracts/acceptance-checklist-72.json)）。 |
| **远端 CI 与 Pages**：Windows / Ubuntu（Python 3.12 + Node 22）实跑状态以上方动态 [GitHub Actions 徽章](https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/actions/workflows/ci.yml)为准。 | **五大安全开关永久硬锁 `false`**：`verified_truth`、`engineering_approval`、`can_enter_p2`、`production_approved`、`manufacturing_release`。 |
| **Source-Available 许可**：[MITNC-1.0（`MIT + NO CLAUDE` / `LicenseRef-MITNC-1.0`）](LICENSE) 授予除 Anthropic/Claude 生态外所有人的 MIT 级权利（非 OSI 标准开源协议）。 | **私有内核与专利显式排除**：OCCT B-Rep、PDF/DXF 标定解析、独立回读与渲染器零许可/零专利授权（见 [NOTICE.md](NOTICE.md)）。 |

---

<a id="完整参考折叠区"></a>
## 完整参考（点击展开）

<details>
<summary><strong>完整 CLI 命令清单与退出码契约</strong></summary>

```bash
python -m cad_agent_showcase eval-live --input examples/live/eval_sample.json
python -m cad_agent_showcase gate-live --input examples/live/gate_sample.json
python -m cad_agent_showcase demo concept --replay
python -m cad_agent_showcase demo drawing --replay
python -m cad_agent_showcase demo confirmation-mutation --replay
python -m cad_agent_showcase demo eval --replay
python -m cad_agent_showcase demo gates --replay
python -m cad_agent_showcase verify-boundary
python contracts/verify_checklist.py
python -m unittest discover -s tests -t .
```

- `0` (`OK`)：场景或活算门禁正常通过；
- `1` (`REJECTED`)：确定性业务拒止（`PARAMETERS_BLOCKING`、`PARAMETER_FORMULA_UNSUPPORTED`、`CUT_OVERLAP`、`EDGE_CLEARANCE_VIOLATION`、`RANKING_CONFLICT`、`USER_REJECTED`、`MISSING_PARAMETERS`、`DISCLOSURE_BOUNDARY_VIOLATION`）；
- `2` (`INPUT_ERROR`)：输入格式/越界（>256 KB、非有限数、负阈值、空请求或已请求阶段的数据残缺）、缺少 `--replay` 或夹具校验失败；
- `3` (`ENGINE_FAILURE`)：回放引擎故障注入（`--fail-engine`）。

</details>

<details>
<summary><strong>6 篇架构决策记录（ADR）与 12 份 Draft 2020-12 Schema 索引</strong></summary>

1. [ADR 01 · 同源骨架与端口隔离](docs/adr/01-source-derived-spine-and-ports.md) · [`core_engine.py`](cad_agent_showcase/ports/core_engine.py)
2. [ADR 02 · 盲评与中性证据](docs/adr/02-blind-review-and-neutral-evidence.md) · [`anonymize.py`](cad_agent_showcase/governance/anonymize.py)
3. [ADR 03 · 区间评分与 128 顶点敏感性](docs/adr/03-interval-scoring-and-sensitivity.md) · [`scoring.py`](cad_agent_showcase/governance/scoring.py)
4. [ADR 04 · 写读独立核对](docs/adr/04-independent-readback.md) · [`parameter_bridge.py`](cad_agent_showcase/governance/parameter_bridge.py) · [`geometry_probe_2d.py`](cad_agent_showcase/governance/geometry_probe_2d.py)
5. [ADR 05 · 版本绑定与交接](docs/adr/05-revision-binding-and-handoff.md) · [`confirm.py`](cad_agent_showcase/governance/confirm.py) · [`session_handoff.py`](cad_agent_showcase/orchestration/session_handoff.py)
6. [ADR 06 · 契约、25 态机与分层验证](docs/adr/06-schema-state-and-verification.md) · [`state_machine.py`](cad_agent_showcase/governance/state_machine.py) · [`gating.py`](cad_agent_showcase/orchestration/gating.py)

- **契约与边界**：[`contracts/`](contracts/)（12 份 Draft 2020-12 Schema + 运行策略）· [架构说明](docs/architecture.md) · [验证矩阵与边界](docs/verification_and_limits.md) · [Pages 根页](docs/index.html) · [CHANGELOG.md](CHANGELOG.md)

</details>
