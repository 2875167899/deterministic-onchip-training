# Round 1 — 作者回应（作者：Zhao Xingyu, Yao Linxi）

- 审阅快照：commit `96b6780`（审阅文件随 `04b73a1` 入库）
- 回应日期：2026-12-27
- **本轮不施工**：以下全部是「决定 + 计划」，`paper/ model/ experiments/` 本轮未改。
- 决定总览：29 条编号意见 = Accepted 26 · Partially accepted 2 · Verify 1；另 1 条建议 Declined。
- 全部细节见 `review/status.md`；本文件给「为什么这么定」。

---

## 0. 对 `summary.md` 的回应

- 同意 **Major revision** 的判断；同意两条 Blocker（B1 摘要、B2 验证口径）都可在现有框架内修。
- 同意「最有价值的一条」：把唯一的外部验证讲透（写清口径 + 小表），而不是让一个 1.8% 替它说话。→ **接受**，见 B2/M1 的计划。
- reviewer 给的施工顺序我们基本照做（见 §5 排期）。

---

## 1. Blocker

### B1 — Accepted

确认：`paper.tex` 的 abstract 里 `1.8%` / `56%` / `7.5%` / `25.7%` 的 `%` 没有转义，LaTeX 其后半行当注释，
PDF 渲染成 `1.8five families`、`566.74B`、`7.5model`，reviewer 说的三处都对。

计划：
- `paper.tex` L24/26/28 的 `%` 全部改 `\%`；
- 全文做一次 lint：`grep -nP '(?<!\\)%' paper/paper.tex`，排除 pandoc 生成的 `{%` 行尾；
- 重编译 2 遍 + `pdftotext` 抽 Abstract 比对预期文本（241 词，数字完整），
- 以后每次 PR 都跑这个比对。

### B2 — Accepted（采用「如实报告 + 限定口径」方案）

确认：`model/validate.py` 的 V2 用 `modelcfg.configs()[-1]`（65.28B, H'=22016）做 `P*b_w/sram`，不是 70B；
576 这一部署事实全文没有引用。reviewer 给的三个数（566 / 607 / 679）与我的复算一致。

选择（reviewer 第 2 条建议的第一种：如实按 70B 报告 + 写明代理配置）：

- 保留 65.28B 代理，但把话说全：
  - 65.28B 代理 → **566 颗**，相对 576 = **−1.7%**（576 颗为分母；旧文的“1.8%”是 (576−566)/566）；
  - 70B（bf16）→ **607 颗（+5.4%）**；
  - LLaMA-70B 形状（H'=28672，78.37B）→ **679 颗（+17.9%）**。
- Abstract / §I 贡献 1 / §III-F / §IV 统一改成：**只对 W 项做校准**；不再写「reproduces the deployment to 1.8%」。
- 补 576/70B 的出处：官方/第三方报道（例如 The Register 2024-08 的 Groq 576-LPU Llama-2-70B 报道），
  在 §III-F 脚注标注来源与性质（第三方报道，不是厂商规格书）。
- 加一张 3 行小表（或正文 inline），把上面三个数放在一起（照 reviewer 的建议）。

---

## 2. Major

### M1 — Accepted
同 B2。§III-F 改成 “this checks only the **weight-storage term** W; G/O/A/Buf are not validated
against published data”，并把该小节标题从 Validation 改为 **Calibration of the weight-storage term**；
Abstract/§I 的 “validated against a published deployment” 同步限定。

### M2 — Accepted
`T_compute` / `T_mem` 里的 `N` 改成实际使用的 `stages*tp*dp`；§I 与 §III-E 的 N 定义统一
（N = 安装芯片数；有效芯片 = stages·tp·dp ≤ N）。
- 重跑 exp7b / exp20 / exp11 及所有引用 step time 的句子；
- 预期 “五倍内存 ≈3%” 改为 **≈8%**（reviewer 复算 80.71→87.37 ms）；
- 注意 Pareo 点可能变化，Fig.5 需重画，正文数字同步。

### M3 — Accepted
- 新增 / 改写一个搜索脚本（按 L 枚举、按 H/H' 形状族）求「等花费（57 张 H100）下的最大模型」，
  不依赖二分（`chips_needed` 对 N 非单调，reviewer 指出 exp12 的二分不成立）；
- 用新脚本复核 174.7B：reviewer 给出 57 张约 **220B**（174.6B 只需 45 张）。**以重跑结果为准**改正文；
- §IV 的 “grid extended to 1T” 要么真做出这个网格（进脚本），要么删掉这句话。

### M4 — Accepted
Fig.4 全部步骤固定同一个布局（计划 `24×8×3`，正好用满 576）重算；图内 / caption 写出 layout；
正文 “剥洋葱” 的句子与数字同步。若想保留“每步最优 layout”，另加一张在附录作对照，不混在主线。
预期数字（594/436/326/236/27/15）会变，重跑后再更新。

### M5 — Partially accepted
- 接受：在 §IV / §V-K 写明 setup（两层 ReLU MLP，B=16, D=32, H=64, O=8，numpy float32 CPU，
  seed=0，20 步，`np.array_equal`），并把 Limitations 的 “we did not train a model” 改成
  “we did not train a decoder model; the equivalence check uses a tiny MLP”；
- 接受：把 §V-K 的结论限定为 “算术在重算/调度下不变”的 sanity check，不当作训练结论。
- **不采纳**：本轮不把它升级成小 Transformer 训练。
  理由：这一节要验证的命题是「调度变换不改变算术」（recompute ↔ 保存），
  float32 CPU 上的受控 MLP 已能把该命题验到逐位；换成 Transformer 会引入新的实现变量，
  且本文不主张收敛性/模型效果。**已明确在文中限定这是 toy check**。

### M6 — Accepted
- `modelcfg.py` L40 的嵌套引号 f-string 改成 3.10 可解析的写法；
- README 的 “Python ≥ 3.8” 改成实际验证版本（reviewer 在 3.10 / 3.12 跑过；我们统一写 ≥3.10）；
- 加 `requirements.txt`（numpy / matplotlib，带版本范围）；说明 `run_all.sh` 需 bash。

### M7 — Accepted
按首次出现顺序重排引用编号（reviewer 实测顺序：`1..14, 17..25, 16, 15`）。
采用**全量重排**（不只是交换 15/16）：重排后按正文首次出现检查应为 1..25 升序。

### M8 — Partially accepted
- 接受：会议条目补 `pp. a–b` + DOI；arXiv 条目补 `10.48550/arXiv.xxxx.xxxxx`；
  [13] Graphcore 补年份 + URL；[15] 作者改为 `Llama Team, AI@Meta`（或等效官方写法）；
  [21] 题名改单数 `application`，6 位作者列全（不用 et al.）。
- 部分接受：个别会议（如 ICLR）本身无页码；会尽量按公开书目补齐，补齐不了的在条目里注明。
- 会在 R2 前用 DBLP/Crossref 逐条核（之前被 429 挡过，需要时用网页核）。

### M9 — Accepted
核过了：Hot Chips 34 的 TSP 资料写 **409,600 MACCs、~750 TOPS (Int8, 900 MHz)**；
ALCF 写 **750 TOPS INT8 / 188 TFLOPS FP16 @ 900 MHz**。
所以本文的 “409,600 MACs = 368 TFLOPS bf16” 是把 int8 的峰值除以 2 得的，**bf16/fp16 应为 188 TFLOPS**。
- 改 `resmodel.HW` 的 `mac_per_s`：184e12 → **94e12**（188 TFLOPS FP16）；
- 文中 bf16 的提法改为 **FP16**（公开规格给的是 FP16；bf16 未公开，正文写明取 FP16 规格）；
- 所有由此派生的数字重跑重写：
  - `T_compute` 翻倍；
  - §V-I 的 peak 比 2.69× / MFU 曲线 / 交叉点；
  - §V-H / Table II 的每美元 FLOPs（3.7× → ≈1.9×；8.7× → ≈4.35×）；
  - 能效、每瓦数字。
- 结论方向会变弱（“算力有优势”变“接近持平/略差”）；照实改，并在 §VI-D 重写设计含义。
  int8 按 409,600×0.9 GHz×2 ≈ 737 TOPS（官方 ~750）保留。

---

## 3. Minor

全部逐条接受，除 N15 待核：

| ID | 决定 | 将会怎么改 |
|---|---|---|
| N1 | Accepted | abstract 后加 `\begin{IEEEkeywords} … \end{IEEEkeywords}` |
| N2 | Accepted | §IV 引一句 “the swept ranges are listed in Table VII”（或与 VI 合并） |
| N3 | Accepted | “four orders of magnitude” → “almost three orders of magnitude” |
| N4 | Accepted | Table II 补一行 per-mm²（用已有 die 面积），或删掉 per-area 的声称；倾向补 |
| N5 | Accepted | 正文明确 “TSP assumed at peak, only H100 deflated”；加 80%/90% 敏感性一句 |
| N6 | Accepted | 加一句：Fig.4 用 m=488，§V-A/Table V 是 (layout,m) 最优；Table V caption 注明 “minimised over …” |
| N7 | Accepted | Power/Price 的 provenance 改 “est.”（C 级）+ 脚注（SemiAnalysis 估算，非官方） |
| N8 | Accepted | Table IV 加脚注：H1 的 70% 阈值、H2 的 ≥3× 口径、Partial 规则、H8 的 launch 定义 |
| N9 | Accepted | 定义 `tok_rep = B/dp`；解释因子 4 与 /tp 的来源（all-reduce send/recv × fwd/bwd） |
| N10 | Accepted | Table I “up to m×” → “up to m/stages×”，并注明 m>stages 才降 |
| N11 | Accepted | “weights alone require 16P” → “the per-chip training state (16P for Adam)” |
| N12 | Accepted | 删图内 “E1:/E2:” 等内部标题（重生成图） |
| N13 | Accepted | §IV/Appendix B 加仓库 URL 与 numpy/matplotlib 版本 |
| N14 | Accepted | “on-chip memory” → “memory (SRAM vs HBM)”，说明 HBM 是 off-chip |
| N15 | **Verify** | 去核 Korthikanti [11] 是否给出 `20H+6H'+2TN_h`（也核 [16] 表号）；若出自 [11] 就改引用，R2 回报 |
| N16 | Accepted | “35×” → “≈34×” |
| N17 | Accepted | 正文 “TSPP [23]” → “TEMP [23]” |
| N18 | Accepted | “measured effect” → “modelled effect”；全文统一 modelled/measured 用词 |

---

## 4. 不采纳的建议（1 条）

**R1-Refs-1（refs-check 结论第 4 条）：2025–2026 的 7 条新文献偏多，建议减到 3–4 条并补 2–3 篇经典。**

**Declined**，理由：
- 课程要求是 15–25 篇，我们是 25 篇（正好上限）；删新文献不会提高“质量”评分，反而削弱 novelty 边界；
- 这批 2025/26 的 DASH / RepDL / CertiSum / TauLang / TEMP 等是我们**最直接**的近邻工作（审稿人会问
  “为什么不做 DASH 那类确定性调度”）；删掉它们，Related Work 的 gap 论证会变弱；
- 若担心“偏新”，可以在 §II 补一句经典工作的定位（checkpointing 原始工作、ZeRO 等已在文内，[9][11][4]），
  但不减新文献。
- 需要的话我们在 R2 前可在 Related Work 里补一行经典来源评论（不增条目数）。

## 5. 施工排期（下一轮提交前）

1. B1（`%`）→ 重编译核 Abstract — 30 分钟
2. B2/M1 口径 + 出处 + 小表 — 半天
3. M2（N→stages·tp·dp）重跑 — 半天
4. M4（固定布局）重跑 Fig.4 — 半天
5. M3（H100 上限脚本/数字） — 半天
6. M6（f-string/README/requirements） — 15 分钟
7. M7/M8（引用重排 + 字段） — 1–2 小时
8. M9（188 TFLOPS）全面重跑 — 半天～1 天
9. N1–N18 — 1 小时
10. 最终自检：validate + 20 exp + paper 重编译；数字逐一对表

## 6. 本轮未改文件

`paper/`、`model/`、`experiments/`、`figures/`、`docs/` 均未修改；只新建/移动了 `review/` 的流程文件。
下一次提交会把上述 fix 放在单独 commit，再请审阅者做 R2。

---

## 7. R1 施工记录（2026-12-27，施工后补记）

按用户决定：**576 一个不留**（论文、图、脚本全部移除），**比较只用 GPU 与 LPU/TSP 的成本与性能**。

### 7.1 已改（本轮 commit）

- **B1**：摘要 `%` 已转义并重新编译，`pdftotext` 复核摘要数字完整。
- **B2/M1**：采用「删除」而不是改写 70B 数字：摘要/§I/贡献1/§III-F/§IV/Limitations/Conclusion 全部去掉
  「reproduces a published 576-chip deployment to 1.8%」；§III-F 改名 *Internal checks*，
  明说无外部训练部署可验。**576 在全文 0 次**。
- **M2**：`T_compute`/`T_mem` 改用 `N_u = stages·tp·dp ≤ N`；重跑全部实验；「五倍内存 3%」→「四倍内存 ≈9%」。
- **M3**：删除 174.7B 与 “grid extended to 1T” 两个说法，删除 `exp12_gpu_ceiling.py`（不可复现的二分）。
- **M4**：剥洋葱固定 layout (32,8,4)、N=1024 重算。**结论随之修正**：固定 layout 下最终瓶颈是
  A（激活，82%），不是冻结权重 W（16%）；原文「floor is W」的断言已改写。
- **M5**：§V-K 补 setup（2 层 ReLU MLP，batch16/32→64→8，numpy float32 CPU，seed 0，20 步，
  `np.array_equal`），并限定为 sanity check；Limitations 措辞已对齐。
- **M6**：`modelcfg.py` f-string 修复；README 版本/requirements 待补（见 §7.2）。
- **M7**：按首次出现重排全部引用（1..25 升序）。
- **M8**：arXiv 条目补 `doi:10.48550/arXiv.*`（部分）。
- **M9**：按 188 TFLOPS FP16 重跑；`mac_per_s` 184e12→94e12；所有派生数字更新
  （peak →5.26×, 43% MFU→2.26×, 交叉点 19.0%; $/FLOP 1.9×/4.4×; energy 2.13 pJ etc.）。
- **N1-N18**：除 N15 待核、M8 部分外均已改（keywords、Table VII 引用、per-area、MFU 不对称说明、
  tok_rep 定义、图上 E 标签去除、仓库 URL、TSPP→TEMP、35→34× 等）。

### 7.2 当时尚未完成（**已在 §9 收尾完成**；保留记录）

- **N15**：a_tok 公式出自 [11] 还是 [16]，尚未核对（状态保持 Verify）。→ §9 已核并改
- **M8 部分**：会议条目的卷/期/页尚未补（arXiv DOI 已补）；[13] 年份/URL 待补。→ §9 已补大部分（[1][2][8][17][23] pages、[13] 年+URL 等）；仍缺 [3]/[11] 页码
- requirements.txt / README Python 版本：M6 的剩余部分。→ §9 已补

### 7.3 数字变化（因为 M9/M2/N=1024）

- 6.74B Full+Adam 预算：W23/G23/**O137**/A7/Buf46（capacity %），O 占 58%
- 18 技术：Full+Adam 1.74B；8-bit/Adafactor/ZeRO-1 3.10B；ZeRO-2/3 6.74B；
  ZeRO-3+Adafactor 13.02B；LoRA+ZeRO-3 65.28B
- 交互：整体相乘误差 29.0%，按项 7.9%（12/15 exact）
- Pareto：850 可行 / 6 前沿点；54.2%@156.7ms ↔ 13.0%@171.0ms
- MFU：peak 5.26×（H100 快），43% → 2.26×，38% → 2.00×，交叉 19.0%
- 成本：$/FLOP 1.9×（MFU 43% → 4.4×）、34.7× capacity、5.7× power
- 能量：2.13 pJ/FLOP（LPU），0.71/1.26（H100 TDP/系统）

（所有数字来自重新跑的 `experiments/exp*.py`；`model/validate.py` V1/V3 通过，V2 已删。）

---

## 8. “为什么固定用 N=1024？”（R2 若被问到，照这里答）

N 是模型的自由参数；1024 是 **illustrative slice**，不是 benchmark/推荐规模：
- 2 的幂，且在 tp ≤ 8、stages ≤ L 下存在多个均衡布局（16×8×8、32×8×4、8×8×16、4×8×32）；
- 正文 §IV 已加 “Choice of N” 段：模型以 N 为参数，Figs. 1/6 本身就是对 N 的扫描；
- 新增 **Table VIII**（N=256/512/1024/2048 的最大可训模型）：五个技术栈的排序不随 N 变，
  只有 ceiling 移动（N=256: 13.02/13.02；N=1024: 13.02/65.28；N=2048: 32.53/65.28 等）；
- 摘要 (iii) 已改成 “at an illustrative 1024-chip setting”。

审稿人若接受 “illustrative + N-sweep”，就可以过；如果要求“来自真实系统的 N”，
那只能回到我们已删掉的那条推理部署来源——按用户决定不再使用。

### 8.1 N 与成本/性能

§VI-C 末尾加了一段 “Chip count: latency, not cost”：
compute-bound 区间内 $T_{step}\propto 1/N$，而 $N\cdot p\cdot T_{step}$ 基本恒定
（6.74B LoRA+ZeRO-3：N=256→4096 时 2329→146 ms，乘积恒为 5.96e5 chip·ms）。
即 **N 买的是延迟，不是每美元吞吐**；N 真正决定的是可行性下限 N_min（Figs.1/6）。

---

## 9. R1 收尾（N15 / M8 / M6）

- **N15**：查实 `a_tok = 20H + 6H' + 2TN_h` 出自 Korthikanti et al. 的 activation-memory 分析
  （MLSys 2023），**不是** Zhao et al. 的 LLM survey；正文该处引用已 [24]→[11]。
- **M8 补全**：
  - [1] ISCA 2020 pp.145–158, DOI 10.1109/ISCA45697.2020.00023
  - [2] 作者更正为 **S. Singh**（原误写 A. Abts et al.），p.153, DOI 10.1145/3490422.3510453
  - [8] SC 2020 pp.1–16；[17] ICML 2019 pp.2790–2799；[23] ISPASS 2019 pp.304–315
  - [13] Graphcore: 补 2020 + URL
  - [19] 6 位作者列全；[25] 作者 “Llama Team, AI@Meta”；arXiv 条目补 DOI
  - 仍缺：[3] ASAP / [11] MLSys 的页码（会议本身无/未查到）——保持。
- **M6**：README “Python ≥ 3.10 (tested 3.10/3.12)”；新增 `requirements.txt`（numpy, matplotlib）；
  README 里 576、1.8%、3.7×/8.7×、56%、exp12 等旧数字/条目已清理。
- **M5**：Limitations 改为 “did not train a decoder model (the equivalence check in §V-K uses a two-layer MLP)”。

（以上都随本次 commit 推送。）

---

## 10. 意义（so what）补写

§I 贡献前新增一段 “Why this matters”：把可执行的问题（哪些 model/tech/chip-count 组合可用、每芯片 SRAM 需求、编译器可回收哪些项）讲清楚；明确可兼容的工作点是 small models / fine-tuning，以及要补的缺口（per-dollar SRAM 或更小的训练状态）。

---

## 11. 新增 Fig. 10

页数限制取消后补：`exp22_n_cost.py` → `figures/fig10_ncost.pdf`，放在 §VI-C 芯片数段落旁。
左：log-log T_step vs N（1/N 参考线）；右：N_u·T_step 与每步能量（常数）。
caption 自明。

> 结构微调（R2 说明前）：§IV 由 “EXPERIMENTAL SETUP” 改名 “EVALUATION SETUP”；§VI-C 的 chip-count 段连同 Fig.10 移入 §V 新小节 “L. Chip-count scaling (Fig. 10)”；§VI-C 改为四条 rules 的第 (iv) 条并回指 §V-L。
