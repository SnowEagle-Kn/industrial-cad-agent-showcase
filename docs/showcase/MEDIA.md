# Showcase Media / 展示素材

All visual assets in `docs/showcase/media/` are pre-generated synthetic outputs derived from the closed-loop synthetic benchmark **`SYNTH-ADAPTER-PLATE-01`** (`180 × 120 × 12 mm` chamfered industrial adapter mounting plate with central bore, twin adjustment slots, and `4 × 2` mounting hole grid). Every PNG embeds explicit `tEXt` provenance metadata (`Comment=SYNTHETIC SHOWCASE / DEVELOPMENT FIXTURE / NOT FOR MANUFACTURE`), contains zero `eXIf` metadata, and carries no real customer drawings or manufacturing approval.

`docs/showcase/media/` 内全部图像资产均基于闭环合成算例 **`SYNTH-ADAPTER-PLATE-01`**（`180 × 120 × 12 mm` 倒角工业转接安装板，含中央通孔、双腰型调节槽及 `4 × 2` 安装孔阵列）预先生成。所有 PNG 均内嵌 `tEXt` 溯源块（`Comment=SYNTHETIC SHOWCASE / DEVELOPMENT FIXTURE / NOT FOR MANUFACTURE`），零 `eXIf` 块，不涉及任何真实客户图纸或制造批准。

## Media Inventory & Byte Provenance / 素材清单与字节溯源

| File / 文件 | Dimensions / 尺寸 | Size / 大小 | SHA-256 | Act & Provenance / 所属幕次与来源 |
|---|---|---|---|---|
| [hero-closed-loop-overview.png](media/hero-closed-loop-overview.png) | `1920 × 680` | `194290 bytes` | `2ccd91e8bd78040829700cd87961a90e085d18ed94e4c0a31966f6c3c15844c9` | Act 1 · Four-column closed-loop overview combining 3D concept render, 5-seat scores, single-fault gates, and OCCT 4-view drawing. / 第 1 幕 · 四栏端到端闭环总览图。 |
| [concept-seven-states-highlight.png](media/concept-seven-states-highlight.png) | `1680 × 840` | `186313 bytes` | `e7697083cc0377a82e08b30b75ca5bd9adad03a00d256a0654b723338a95bd86` | Act 2A · Seat `C01` Z-buffer 3D evidence render vs unverified focus mode (`ESTIMATED` / `ASSUMED` / `UNKNOWN`). / 第 2 幕 A · `C01` 七态证据着色与未实证高亮隔离对比。 |
| [five-seat-blind-eval-128v.png](media/five-seat-blind-eval-128v.png) | `1680 × 980` | `233773 bytes` | `5b8ef76e9799d8e1e1eae490c558823620ff69195c3f276fe0e1405deeb37d21` | Act 2B · Five isolated concept renders (`C01`–`C05`, with `C04` `FAIL` counterexample), 7-criterion matrix, and 128-vertex sensitivity (`0` flips). / 第 2 幕 B · 五席盲评（含 `C04` 反例）与 128 顶点权重扰动分布。 |
| [gates-and-geometry-refusals.png](media/gates-and-geometry-refusals.png) | `1680 × 760` | `102917 bytes` | `6107728851a1eeb90390a4a3d2eadc37758d90f9b62c6ff4aaebf2bd932ee82e` | Act 3 · Isolated single-fault refusals (`NEG-A` `PARAMETERS_BLOCKING`, `NEG-B` `CUT_OVERLAP` `-8.0 mm`) vs verified `G2 -> Bridge -> OCCT t04` chain. / 第 3 幕 · 双单故障拦截实录与正例追溯链对比。 |
| [adapter-plate-four-view-overview.png](media/adapter-plate-four-view-overview.png) | `1800 × 1273` | `142907 bytes` | `9931792e14117100e852b7fddc863962dd29f39ff6feaa89a3088b0f5f5a0cf0` | Act 4A · A2 1:1 orthographic + isometric overview (`180 × 120 × 12 mm`, `135.00°` chamfer, `DC1 2:1`, `Ra 3.2`, Datums `A`/`B`). / 第 4 幕 A · A2 1:1 四视图工程概览页。 |
| [adapter-plate-v3-detail-and-titleblock.png](media/adapter-plate-v3-detail-and-titleblock.png) | `1800 × 980` | `150407 bytes` | `e06b9669dd93c24624c44bcdfea811a67cca487b4d0f80311b0636e8bc8640c9` | Act 4B · `v3` top-view detail (`135.00°` interior angle arc), title block fields, and independent STEP write-vs-read parity table. / 第 4 幕 B · `v3` 顶视详图（`135.00°` 内角弧）、标题栏与写读独立回读一致表。 |

Total showcase media payload: `1,010,607 bytes` (`0.964 MiB`).

## Engineering Scope Statement / 工程边界声明

- All PNGs above carry `DEVELOPMENT FIXTURE / NOT FOR MANUFACTURE` or `SYNTHETIC / NOT FOR MANUFACTURE` labels and `tEXt` provenance tags.
- `verified_truth`, `engineering_approval`, `can_enter_p2`, and `production_approved` remain `false`.
- 上述全部图片均为合成开发展示资产，不构成真实客户交付、工程审核或生产制造批准。

## Icons / 图标

The page embeds official Lucide icon data from version `1.8.0`. The accompanying [LUCIDE-LICENSE.txt](LUCIDE-LICENSE.txt) is retained with the page.

页面内嵌 Lucide `1.8.0` 版本的官方图标数据；对应许可文件 [LUCIDE-LICENSE.txt](LUCIDE-LICENSE.txt) 随页面保留。
