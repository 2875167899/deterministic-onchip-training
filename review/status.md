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
