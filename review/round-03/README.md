# Round 3 审稿说明（终审）

## 角色

- **修稿人（作者）**：赵星宇（Zhao Xingyu，GitHub **@2875167899**）—— 负责修改论文 / 代码 / 图。
- **审稿人（合作者、共同作者）**：姚林希（Yao Linxi）—— **只提意见**。

**硬规则：审稿人只提意见，不许修改任何其他文件夹。**
本轮唯一可写目录：`review/round-03/reviewer/`。`paper/`、`model/`、`experiments/`、
`figures/`、`tools/`、`docs/`、`README.md` 等一律不许动。

## 审阅快照

- **快照 commit**：`56c4221`（`main`；论文 12 页）
- **审阅对象**：`paper/paper.tex`、`paper/paper.pdf`、`model/`、`experiments/`、
  `figures/`、`tools/`、`docs/`、`review/` 全部
- **审阅轮次**：**最后一轮（final）**。这一轮不是再挑小毛病，而是回答两个问题：
  1. 前两轮的修改是否真的完成、有没有引入新问题；
  2. **这篇论文按更高的学术标准，是否达到可提交的状态。**

## 这一轮要做什么

### A. 复核前两轮的修改（必须逐条）

见 `reviewer/recheck.md`，其中已预填：

- **R1 29 条**（B1–B2、M1–M9、N1–N18）中，R2 时仍为“部分”的 9 条：
  B2、M1、M7、M8、N8、N9、N11、N14、N18；
- **R2 的 21 条**：M10–M14（5 条 Major）、N19–N34（16 条）。

请逐条核对当前快照，填 ✓ / 部分 / ✗，并给出证据（文件/行/命令/数字）。

### B. 我们额外做的改动（不是审稿意见，但请一并检查）

这些是在 R2 之后加的，**不在任何一轮编号里**，请按同样严格的标准审：

1. **Appendix C（单 GPU 标定）**：`tools/gpu_calibration.py`；20 个配置下
   measured/formula 1.08–3.16×（中位 1.64）；另有 `tools/combo_check_peft.py`
   （peft LoRA × checkpoint）的 implementation sanity check。请检查：数字是否与
   脚本一致；是否被正确地表述为“calibration，不是 TSP 验证”。
2. **Appendix D（离散配置网格）**：连续插值给出 Full+Adam 2.32B、
   Full+ZeRO-3+Adafactor 19.55B；主结果仍用 11 配置网格。请检查 `exp25_continuous_ceiling.py`
   与正文数字一致。
3. **Appendix E（组合定律命题）**：term-wise 精确 + 嵌套 ZeRO 用“强档位替代”；
   15/15 精确；7.9% 是朴素按项乘积的误差。请检查命题的假设、证明与 `exp6b_termwise.py`。
4. **Appendix F（ZeRO Table 1 consistency check）**：只声称是 consistency check，
   不是独立测量；请检查措辞是否诚实。
5. **正文的口径修订**：
   - §III-A：16P 是 ZeRO 式混合精度约定；fp32 AdamW 4/4/8（同 16 B/param）；
   - §V-A：58% 的优化器份额在 fp32 AdamW 分解下约 32%；
   - §V-H：价格敏感性（break-even）；
   - §IV：2M token batch 说明；FP16/BF16 均 2-byte；activation formula 的边界；
   - 摘要/贡献/结论：ceilings among the eleven configurations；order-of-magnitude；
     “internal consistency tests + single-GPU calibration, not a real deployment”。
6. **`tools/account.py`**（CLI）及 README/docs 更新；
7. 审阅记录 `review/round-02/response.md` §6–§12。

### C. 以高标准做一次全面学术审阅

请把论文当成 **IEEE 会议/期刊投稿**来读（“高标准、严要求”），不要只做措辞校对。
建议覆盖：

- **贡献与定位**：问题是否重要/清楚？贡献是否真的新？与 ZeRO/FSDP/确定性加速器
  文献的差别是否讲清？题目/摘要/引言是否出卖点？
- **正确性与证据**：每一句结论是否有模型/推导/实验支撑？“model-level”与
  “implementation-level”是否分得清楚？有没有 overclaim（尤其 external validation、
  “validated”、“dominates”、“65B ceiling”等）？
- **方法**：五类预算项的划分、16P、activation、buffer、ZeRO/TP/PP 公式、误差来源；
  假设是否显式；敏感性是否覆盖主要不确定项。
- **结果与讨论**：数字是否与脚本一致；11 配置网格是否被诚实披露（Appendix D）；
  calibration 的不确定度是否用于约束结论。
- **写作与组织**：结构、时态、缩写、符号、图表、caption、参考文献、交叉引用、
  IEEE 格式；是否有 Figure/Table 不自明或过密。
- **可复现性**：repo、环境、脚本、seed、`run_all.sh`、`validate.py`、`tools/` 是否
  足以重跑；文档与数字是否一致。
- **范围与局限**：dense/fixed-shape、无 MoE/offload 的排除是否说清；TSP 真机不可及
  的 scope 是否诚实；是否可能被审稿人视为“不完整”。
- **伦理/规范**：引用是否准确、是否有重复/抄袭风险、作者信息、致谢等。

## 终审结论

请在 `reviewer/summary.md` 顶部明确给出：

- **Ready / Minor revision / Major revision / Reject**；
- 若不能 Ready：**必须修的 top-3**、哪些是 **scope 限制（可写明但不修）**；
- 是否出现任何 **Blocker**；
- 一份简短的“最终检查清单”（逐项 ✓/✗）。

**这是最后一轮**：请直接、严格，不需要客气。如果按高标准它还不配提交，就明确指出。

## 规则与已决定事项（本轮不重开）

- 审稿人只写 `review/round-03/reviewer/`。
- 已决定、不再重开：576/1.8% 等旧数字不回归；不声称外部 TSP 训练验证；
  N=1024 是 illustrative setting；页数不限；本轮不做 MoE/offload/真机实验。
- 这些问题如果仍成立，请按“新增/遗留”记录，但不要要求我们做 scope 外的实验。

## 交付文件

请放在 `review/round-03/reviewer/`：

- `recheck.md`（已预填；请填写 result/evidence）
- `issues.md`（新问题；编号从 **M15 / N35** 续，不复用旧号）
- `summary.md`（终审结论 + 检查清单）
- 可选：`verification-log.md`（你实际跑的复算/命令）
