# 审阅流程（Review process）

## 角色

- **修稿人（作者）**：赵星宇（Zhao Xingyu，GitHub **@2875167899**）—— 负责修改论文 / 代码 / 图。
- **审稿人（合作者、共同作者）**：姚林希（Yao Linxi）—— **只提意见**。

**硬规则：审稿人只提意见，不许修改任何其他文件夹**（`paper/`、`model/`、`experiments/`、
`figures/`、`docs/`、`README.md` 等一律不许动）；唯一可写的是 `review/round-NN/reviewer/`。

本目录记录「外部审阅 ↔ 作者回应」的多轮过程（计划 3 轮）。

## 目录结构

```
review/
├── README.md              ← 本文件（流程 / 约定）
├── status.md              ← 全量状态看板（每条 issue 一行，跨轮次维护）
├── round-01/
│   ├── reviewer/          ← 审阅者文件（原样保留，作者不改）
│   │   ├── summary.md
│   │   ├── issues.md
│   │   ├── refs-check.md
│   │   └── verification-log.md
│   └── response.md        ← 作者回应（逐条决定 + 理由 + 计划）
├── round-02/              ← 同上；reviewer/ 由审阅者新建
└── round-03/              ← 终审
```

> R1 的 4 个审阅文件原先在 `review/` 根目录，2026-12-27 归档到 `review/round-01/reviewer/`；
> 内容未改。

## 轮次流程

- **Round 1**：审阅意见 → 作者回应 → 作者修改（commit） → 通知审阅者
- **Round 2**：审阅者复核 R1 的修复 + 找新问题 → 作者回应 → 修改
- **Round 3**：终审（Blockers 是否清零、是否可提交）

每轮约定：

1. 审阅者把本轮文件放 `review/round-NN/reviewer/`（不改上一轮文件）。
   `summary.md` 顶部写明**审阅对象 commit hash**。
2. 作者在 `review/round-NN/response.md` 逐条回应，并更新 `review/status.md`。
3. 作者的修复写进 commit，在 response 里写 commit hash。
4. 审阅者下轮复核时，用 `status.md` 的 ID 逐条打勾/反驳。

## Issue 编号

- R1 已给：`B1–B2`（Blocker）、`M1–M9`（Major）、`N1–N18`（Minor）。
- 后续新问题继续按前缀编号（`B3`、`M10`、`N19` …），**不复用旧号**。
- 后续轮引用旧问题一律用 ID（如 `B1`）。

## 决定词汇（作者回应时写）

| 词 | 含义 |
|---|---|
| **Accepted** | 采纳，会改 |
| **Partially accepted** | 部分采纳；写明哪部分采纳、哪部分不采纳 |
| **Declined** | 不采纳；必须给理由 |
| **Verify** | 需核实后再定（写明谁查、何时回报） |

状态流转：`Open` → `Accepted` / `Declined` → `Fixed (commit)` → `Verified (R2)`

## 约定

- 审阅者不改 `paper/ model/ experiments/ figures/ docs/`；作者不改 `review/round-NN/reviewer/` 下的文件。
- 每轮审阅以**仓库某个 commit** 为快照；改动后请审阅者按新的 commit 复核。
- 状态看板是 `status.md`（作者维护）；`response.md` 是逐条详细理由。

## 当前状态

- R1：完成（29 条；R2 复核出 9 条“部分”，已在 R2 之后修完）。
- R2：完成（M10–M14、N19–N34 均已处理）。
- R2 之后额外：单 GPU 标定/peft sanity、Appendix C/D/E/F、price sensitivity、CLI 等。
- **R3：终审已就绪**（快照 `56c4221`，见 `round-03/README.md`，等待姚林希审阅）。
