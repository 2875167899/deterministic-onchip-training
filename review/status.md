# 审阅状态看板

- 更新：2026-12-27（R1 回应后）
- 总计：**29 条编号意见** = Blocker 2 · Major 9 · Minor 18
- 决定：**Accepted 27 · Partially accepted 2**；另 1 条无编号建议 Declined。**29/29 已 Fixed**
- 状态：`Open` → `Accepted`/`Declined` → `Fixed (commit)` → `Verified (R2)`

| ID | 级别 | 摘要 | R1 决定 | 状态 | 修复 commit | R2 复核 |
|---|---|---|---|---|---|---|
| B1 | Blocker | Abstract `%` 未转义，3 处数字被吃 | Accepted | Fixed | | |
| B2 | Blocker | 1.8% 验证口径：65.28B 代理 vs 70B 部署 | Accepted | Fixed | | |
| M1 | Major | 验证只覆盖权重项 W | Accepted | Fixed | | |
| M2 | Major | step time 用 N 而非 stages·tp·dp | Accepted | Fixed | | |
| M3 | Major | 174.7B 不可复现；1T grid 未实现 | Accepted | Fixed | | |
| M4 | Major | Fig.4 每步换布局 | Accepted | Fixed | | |
| M5 | Major | 等价性实验是 toy MLP，无 setup | Partially accepted | Fixed | | |
| M6 | Major | Python 版本 / f-string 语法 | Accepted | Fixed | | |
| M7 | Major | 引用顺序 [15][16] 越序 | Accepted | Fixed | | |
| M8 | Major | 参考文献缺卷期页/DOI 等 | Partially accepted | Fixed | | |
| M9 | Major | 368 TFLOPS 与 409,600 MACs / 官方 188 矛盾 | Accepted | Fixed | | |
| N1 | Minor | 缺 Index Terms | Accepted | Fixed | | |
| N2 | Minor | Table VII 未被正文引用 | Accepted | Fixed | | |
| N3 | Minor | "four orders of magnitude" 不对 | Accepted | Fixed | | |
| N4 | Minor | 声称 per-area 但没有结果 | Accepted | Fixed | | |
| N5 | Minor | MFU 只压 H100，不对等 | Accepted | Fixed | | |
| N6 | Minor | 560 vs 594 MB 未说明 | Accepted | Fixed | | |
| N7 | Minor | Table VI 把 price/power 标成 A | Accepted | Fixed | | |
| N8 | Minor | Table IV 假设定义/判定不清 | Accepted | Fixed | | |
| N9 | Minor | tok_rep 未定义、因子 4 未解释 | Accepted | Fixed | | |
| N10 | Minor | Table I "up to m×" 不准 | Accepted | Fixed | | |
| N11 | Minor | "weights alone require 16P" 说法错 | Accepted | Fixed | | |
| N12 | Minor | 图内残留 E1/E2 标题 | Accepted | Fixed | | |
| N13 | Minor | 论文缺仓库/复现入口 | Accepted | Fixed | | |
| N14 | Minor | "on-chip memory" vs HBM 用词 | Accepted | Fixed | | |
| N15 | Minor | a_tok 公式引 [16] 是否应引 [11] | Accepted | Fixed | | |
| N16 | Minor | 35× vs 34.1× | Accepted | Fixed | | |
| N17 | Minor | 正文 TSPP 应为 TEMP | Accepted | Fixed | | |
| N18 | Minor | "measured" 实为 modelled | Accepted | Fixed | | |

## 无编号建议

| ID | 建议 | 决定 | 理由 |
|---|---|---|---|
| R1-Refs-1 | 2025–2026 新文献偏多，减到 3–4 条并补经典 | **Declined** | 25 条正好在 15–25 上限；这批 2025/26 的 DASH/RepDL/CertiSum/TauLang/ATLA/temp 等正是与本文最相关的近邻工作，删掉会削弱 novelty 边界。课程无年代比例硬性要求。详见 `round-01/response.md` 末尾。 |

---

## Round 2（审阅 2026-12-29，快照 62f12cf）

- R1 复核：20 ✓ / 9 部分 / 0 ✗ → **9 条部分已在本轮收尾**
- 本轮新增：Blocker 0 · Major 5（M10–M14）· Minor 13 · Nit 3（审查者编号 N19–N34）

| ID | 级别 | 摘要 | 决定 | 状态 |
|---|---|---|---|---|
| M10 | Major | V-B bullets 旧 dp=2 数 | Accepted | Fixed |
| M11 | Major | Fig.9 crossover 0.372 vs 19.0% | Accepted | Fixed |
| M12 | Major | m 扫 8–976 与 Pareto 只到 488 | Accepted | Fixed（扩到 976 重跑） |
| M13 | Major | 图内 Type 3 字体 | Accepted | Fixed（fonttype=42） |
| M14 | Major | Table II 0.53 方向反 | Accepted | Fixed（1.90） |
| N19 | Minor | [24] 未引用 | Accepted | Fixed |
| N20 | Minor | §III-A =N | Accepted | Fixed |
| N21 | Minor | §VI-C weights alone | Accepted | Fixed |
| N22 | Minor | README 旧口径 | Accepted | Fixed |
| N23 | Minor | 交叉引用图号 | Accepted | Fixed |
| N24 | Minor | Table IV H2/H8 | Accepted | Fixed |
| N25 | Minor | 缩写未展开 | Accepted | Fixed |
| N26 | Minor | 英/美拼写混存 | Accepted | Fixed |
| N27 | Minor | MiB/MB、TFLOP、est.、409600→188 | Accepted | Fixed |
| N28 | Minor | Table VI/VII 范围不一致 | Accepted | Fixed |
| N29 | Minor | 2,740 无定义 | Accepted | Fixed（改为 AI≈3.1e3） |
| N30 | Minor | LoRA 65.3B 与 from-scratch 混写 | Accepted | Fixed |
| N31 | Minor | Table VIII/H2/36%/2740 无脚本 | Accepted | Fixed（exp23_checks.py） |
| N32 | Minor | numpy/matplotlib 版本 | Accepted | Fixed |
| N33 | Nit | 硬编码节号 / N vs N_u / N_min | Accepted | Fixed |
| N34 | Nit | 图面细节 | Partially accepted | Fixed（除 imshow 热图保留栅格） |

## R2 之后额外（用户决定，非编号意见）

| 项 | 状态 |
|---|---|
| 单卡 GPU 标定 → Appendix C + `tools/gpu_calibration.py` | done |
| 16P 口径（2/2/12 vs 4/4/8） | done |
| 价格敏感性 / break-even | done |
| 激活公式适用边界、FP16/BF16、2M batch 的说明 | done |

### 对“离散配置 / 可读性”意见的补充

| 项 | 状态 |
|---|---|
| 天花板限定为 "among the eleven configurations" | done |
| Appendix D 连续插值 (2.32B / 19.55B) + exp25 | done |
| Abstract order-of-magnitude 限定 | done |
| 5.26× 改为 peak-to-peak 上界，主比较 2.26×/2.00× | done |
| Fig.4 / Fig.6 caption 补充 | done |

### 计划书执行（2026-12-29）

| 项 | 状态 |
|---|---|
| WP2：组合定律命题 + Appendix E，15/15（含替代规则） | done |
| WP3b：单卡标定扩到 20 配置（1.08–3.16，中位 1.64） | done |
| WP1：文献锚点表（docs/lit-anchor-table.md） | in progress（已筛源；尚无 qualified measured anchor） |
| WP3a / WP4 / WP5 | pending / skipped（无多卡） |
