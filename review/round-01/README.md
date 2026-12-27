# 论文审阅说明（给合作者）

> **存档说明**：这是 Round-1 发出时的原文，现已归档进仓库。
> 其中一些说法在 R1 修订后已经改变（例如 576 已全部删除、页数限制已取消、
> "review/" 路径已变为 `review/round-01/reviewer/`）；以 `review/status.md` 和
> `review/round-01/response.md` 为准。R2 说明见 `review/round-02/README.md`。
>
> 你的角色：**以老师的严格程度**审阅我们的 Mini-Project 论文。

## 角色

- **修稿人（作者）**：赵星宇（Zhao Xingyu，GitHub **@2875167899**）—— 负责修改论文 / 代码 / 图。
- **审稿人（合作者、共同作者）**：姚林希（Yao Linxi）—— **只提意见**。

---

## 0. 一句话

请把这篇论文当成 **IEEE 会议投稿**来审：按老师的评分维度、按课程指南的硬性要求，
找出会被扣分或会被拒的地方，**用书面意见告诉我们**（位置 + 理由 + 严重度 + 建议）。

---

## 1. 论文是什么

**Title**: Resource Accounting and Design-Space Analysis for Training on
Deterministic On-Chip Accelerators

一句话：确定性片上加速器（无 cache、无仲裁、静态调度、无 DRAM）用于**训练**时，
资源账怎么算、边界在哪、芯片该设计成什么样。是一篇**解析资源核算 + 设计空间分析**，
不是"我们训练了一个模型"。

主要贡献（正文里写的 4 条）：
1. 资源核算模型（5 项内存 + 算力/通信/能耗），复现公开 576 芯片部署到 1.8%；
2. 五类省内存技术的分类学与组合律（同项可替代、异项可叠加、非相乘）；
3. 训练边界（参考配置下 1.74B / 6.74B / 65.3B）与条件（分片）；
4. 成本归一比较 + 设计含义（反解所需 SRAM、编译器上界）。

**明确不主张**：收敛/精度（只算资源可行性）。

---

## 2. 材料在哪

| 内容 | 位置 |
|---|---|
| 论文源码 / 成品 | `paper/paper.tex`、`paper/paper.pdf` |
| 模型代码 | `model/modelcfg.py`、`model/resmodel.py`、`model/gpu.py`、`model/validate.py` |
| 实验脚本 | `experiments/exp*.py`（20 个） |
| 图 | `figures/fig01_budget.pdf` … `fig09_mfu.pdf`（矢量 PDF） |
| 文档/草稿 | `docs/`（提纲、表格、图注、参考文献、文献调研、施工方案） |
| 公开仓库 | https://github.com/2875167899/deterministic-onchip-training |
| 一键重跑 | `bash run_all.sh` |

---

## 3. 工作方式（请严格遵守）

### 规则

**硬规则：审稿人只提意见，不许修改任何其他文件夹。**

1. **禁止修改** `paper/`、`model/`、`experiments/`、`figures/`、`docs/`、`README.md` 等
   （除 `review/round-01/reviewer/` 之外的任何文件都不许动）。
2. 你的所有产出写在 **`review/round-01/reviewer/` 文件夹**：
   - `review/round-01/reviewer/issues.md` —— 逐条问题（格式见 §7）
   - `review/round-01/reviewer/summary.md` —— 总体判断（Ready / Minor / Major / Reject 级别 + 前五大问题）
   - `review/round-01/reviewer/refs-check.md` —— **参考文献逐条核验表**（25 条）
   - 可选：`review/round-01/reviewer/suggested-patch-*.txt` —— 你建议的修改，**以文字/diff 形式**，不直接改文件
3. 每条意见必须包含：**位置** → **问题** → **为什么**（引规范或逻辑） → **严重度** → **建议**。
   "我觉得不好 / 不够好" 不算意见。
4. 如果发现必须改才能算对的地方（Bug、格式违规），**只写到意见里**，由我们决定是否采纳并改。
5. 你可以运行代码（`python3 model/validate.py`、`bash run_all.sh`）来核数；
   运行后 `figures/` 可能被覆盖——没关系。

### 为什么只写不改

- 你的职责是**独立审稿**：发现问题 + 论证，不是替我们动手；
- 避免和你我们的修改互相冲突、git 历史混乱；
- 你的意见逐条留档，我们可以逐条回复（采纳/不采纳 + 理由），老师能看到"外部审阅 → 回应"的过程；
- 你不了解我们的一些取舍（比如为什么用 576 做参考点），直接改容易改错。

如果你想验证某个修改，可以复制一份自己试，但**原文件保持不动**。

---

## 4. 老师的硬性要求（原文口径）

来自课程《Mini-Project 指南》：

| 项 | 要求 |
|---|---|
| 团队 | 个人或两人组队，明确分工 |
| 语言 | **全程英文** |
| 格式 | IEEE 双栏格式；**页数不限**（老师已取消页数限制） |
| 质量目标 | 可投 IEEE 会议 / 期刊水平 |
| 占比 | 课程成绩 **50%** |
| 截止 | 讲座与实验结束后 1 周 |

**评分五个维度**：

1. **Literature survey** —— Related Work + References，**15–25 篇**高质量文献，按主题组织
2. **Academic writing** —— 简洁、量化、逻辑闭环
3. **Presentation & figures** —— 系统图、结果图、表格；**每张图自明，配清晰 caption**
4. **Organization** —— 遵循 IEEE 骨架，页预算合理
5. **Technical content** —— Method / Experiment / Ablation；有 **baseline、指标、复现细节**

**指南的 6 页结构页预算**：
Title/Abstract 0.4 · I Introduction 0.8 · II Related Work 0.7 · III Method 1.2 ·
IV Experimental Design 0.7 · V Results and Discussion 1.2 · VI Conclusion 0.3 ·
References/Figures 0.7–1

**图表**：caption 自明 · 三线表 · 输出矢量图 · 结果图带误差与统计
**引用格式**（IEEE）：正文行内方括号 `[1]`，**按出现顺序**编号；作者为"首字母 + 姓"，
多作者用逗号 / and；含题名、期刊/会议名、卷(期)、页码、年份、DOI。
**查重红线**：<5% A，<10% B，<20% C，<30% Pass，≥30% 不可接受。

**提交前检查清单**（原文）：共 6 页未超页 · IEEE 双栏模板 · 全程英文 ·
图表清晰、caption 自明 · 引用标准 IEEE 格式 · baseline 设置公平 ·
贡献与结论逐条对应 · 结果可复现含环境细节 · 相似度符合红线 · 文件名规范按时提交。

> 注：其中「共 6 页未超页」一条已取消——**页数不限**；其余条款不变。

---

## 5. 检查清单（按优先级）

### A. 实验思路与论证（最优先）

- [ ] 研究问题是否可检验？贡献是否 3 条以内、可验证、在结论里逐条回应？
- [ ] 资源模型的每一项有没有出处？(A/B/C 三级标注是否诚实？)
- [ ] 假设是否合理？例如 `TP_MAX = 8`、每步读权重 3 次、缓冲系数 2 等（C 级）是否给出敏感性？
- [ ] 对比是否公平？和 H100 用同样公式、同样技术栈、同样 batch/T？
- [ ] 归一化是否有说法？**不能拿"同样芯片数"当边界**（576 只是校准点）。
- [ ] 结论有没有超出证据？"资源可行性"不能滑成"训练效果"。
- [ ] "边界"是否依赖离散模型档位（0.08B…65.28B 中间没有插值）？
- [ ] 假设检验（Table IV 的 H1–H8）是否真的被证据支撑？有没有"事后改假设"？
- [ ] 是否缺少关键消融 / 对照？
- [ ] 成本价格、功耗、MFU 这些外部数字的来源与不确定度是否写了？

### B. 代码缺陷

- [ ] `model/validate.py` 三道自检是否真的过？(`python3 model/validate.py`)
- [ ] 公式与实现是否一致：W/G/O/A/Buf、macs、T_compute、通信、能量
- [ ] 边界条件：除零、`m ≤ B/T`、`stages ≤ L`、`tp ≤ 8`、`stages·tp·dp ≤ N`、整除性
- [ ] `chips_needed` / `layouts` 是否正确？有没有不可行时返回哨兵值被当数字用？
- [ ] 论文中的每个数字能否由脚本复现？(`bash run_all.sh`)
- [ ] 复现（reproducibility）是否成立：两次运行结果一致？随机性从哪来？
- [ ] 有没有"写死的数"和代码里的数不一致？
- [ ] 依赖是否列清（numpy / matplotlib / python 版本）？`requirements` 缺不缺？

### C. 论文格式（IEEE）

- [ ] **页数**：**不限**（老师已取消页数限制）——只检查**排版有无溢出**
- [ ] 是否 IEEEtran（conference）双栏？排版是否有 overfull / 溢出
- [ ] Abstract 长度（IEEE 通常 150–250 词）是否合适？有无数字？
- [ ] 引用：正文 `[1]` 是否按**出现顺序**编号？有无遗漏、无出处、重复编号？
- [ ] 参考文献格式：作者是否齐全？会议/期刊名、年份、arXiv 号是否规范？
      （**已按 arXiv API 补齐作者**，请独立复核拼写/顺序）
- [ ] 图 caption 在图下方、表 caption 在表上方？
- [ ] 图/表是否被正文引用（每张都要有 `Fig. n` / `Table n` 的引用）？
- [ ] 全英文；单位、符号、缩写首次出现是否定义？全篇术语一致？
- [ ] 有没有 Index Terms / Keywords（IEEE 通常有）？
- [ ] 章节编号与结构是否 IEEE 骨架（I. INTRODUCTION ... VIII）？

### C-2. 引用真实性核验（**必做，逐条**）

课程明确要求引用是 **IEEE 标准格式**，且 15–25 篇高质量文献。请用 `review/round-01/reviewer/refs-check.md`
的表格逐条核，**精确到姓名与页码**：

- [ ] **真实性**：这 25 条**每一条都真实存在**？（能用 DOI / arXiv 号查到页面）
- [ ] **作者**：author 姓名拼写、首字母、先后顺序是否正确？- 多作者是否用 "et al."？
      （IEEE 要求 "首字母缩写 + 姓"）
- [ ] **题名**：与原文一致？（大小写、标点、副标题）
- [ ] **venue / 年份**：会议或期刊名、年份对不对？
- [ ] **卷(期)、页码、DOI / arXiv 号**：**精确到页数**——是否给出、是否对？
- [ ] **正文引用与文献对应**：正文 `[n]` 是否指向正确的文献？有没有指错
- [ ] **引用说的话**：正文引用该文献时说的数字/结论，是否确为原文所说？
      （例："37.9% throughput loss" 是否确为 DASH 的原文数字，且限定条件一致）
- [ ] 有无 "引了但正文没用到" / "用了但没引"？
- [ ] 缺作者的 arXiv 条目：**已按 arXiv API 补齐**——逐条复核拼写与顺序，仍缺的列出

> 每发现一条错的，就在 `refs-check.md` 里打 ✗，并在"错误点"写清正确写法。
> 我们不会因为"查不到"而责怪你；这只是审阅。

---

### D. 图/表格式与质量

- [ ] 图是否为**矢量**？（**已改为 matplotlib 输出的矢量 PDF**；请检查缩小后字号是否可读）
- [ ] 缩到栏宽后字号是否还看得清？坐标轴标签、图例、刻度是否清晰？
- [ ] caption 是否**自明**（不看正文也能懂：画的是什么、坐标、关键结论）？
- [ ] 表格是否为三线表（booktabs）？（**已改为 booktabs**；请检查排版是否正常）
- [ ] 图中数字与正文、表里的数是否一致？
- [ ] 颜色/灰度可读性？是否有误导的视觉编码？
- [ ] 每张图的信息密度：有没有不必要的图（可以删/并）？

### E. 其他

- [ ] 代码仓库：README 是否清楚、能否一键复现、LICENSE 是否合理
- [ ] 查重风险：直接抄了别人句子没有？（我们没做过查重）
- [ ] 有没有明显"为凑页数"的内容？（附录 / 图表是否必要）

---

## 6. 我们自己也怀疑的点（请重点打死）

按我们自己的判断，下面这些最可能被老师挑出来：

1. ~~页数限制~~ —— **已取消，页数不限（多了少了都可以），本条作废**。
2. ~~图表是 PNG（非矢量）~~ —— **已改为矢量 PDF**；仍请检查缩小后字号可读性。
3. ~~表用 `\hline`~~ —— **已改 booktabs 三线表**。
4. 参考文献的作者刚按 arXiv API 补齐（之前很多缺作者）——请独立复核拼写/年份/页码。
5. 模型是**离散的 11 个模型档**（0.08–65.28B），"边界"是离散的，可能被问插值。
6. C 级假设（`TP_MAX=8`、权重读 3 次等）是建模选择，已被敏感性覆盖，但仍可能被质疑。
7. "成本归一"的价格来自第三方估算（SemiAnalysis），非官方报价。
8. 论文用了 "TSP-class / accelerator" 的说法，要检查有没有残留 "LPU" 或前后不一致。
9. 结论里的 "per dollar 3.7× more bf16 FLOPs" 等数字，要核与表 II 一致。
10. 没有真正的"训练实验"——只能主张 resource feasibility，不能滑到收敛性。

---

## 7. 意见格式（请按这个写）

`review/round-01/reviewer/issues.md` 每条：

```
### [严重度] 编号 · 一句话标题

- 位置：paper.tex L123 / Fig. 2 / Table III / §V-B / model/resmodel.py L45
- 问题：一句话
- 为什么是问题：引规范或推理（例如 "Fig. 2 的 caption 没写坐标含义，学生看不懂"）
- 建议：怎么改（可给补丁文字）
- 状态下留给我们回：[ ] 采纳  [ ] 不采纳（我们会填）
```

严重度分级：

- **Blocker** —— 不解决会被判不及格/直接扣大分（如超页数、格式违规、错数）
- **Major** —— 会被审稿人质疑、需要改论证或补实验
- **Minor** —— 明显可改、影响不大
- **Nit** —— 笔误、措辞

`review/round-01/reviewer/summary.md` 请写：
1. 总体判断（Ready / Minor revision / Major revision / Reject）
2. 最严重的 5 个问题
3. 你觉得**最有价值的 1 条建议**

---

## 8. 给你的建议时间

建议先做一轮 **2–3 小时**的初筛（重点 §5 的 A/B/C 和 §6），
写出 `review/round-01/reviewer/issues.md` 的前 10 条；我们改完后再来一轮。

**所有意见请写清楚"位置"，不要说"某处"。**

---

谢谢审阅。

---

## 附录 A：需要你核的 25 条参考文献

> 已按 arXiv API 补齐作者；**仍需你独立核对**（尤其作者拼写、年份、页码）。

## REFERENCES

[1] A. Abts et al., "Think Fast: A Tensor Streaming Processor (TSP) for Accelerating Deep Learning Workloads," in Proc. ACM/IEEE ISCA, 2020.
[2] A. Abts et al., "The Virtuous Cycles of Determinism: Programming Groq's Tensor Streaming Processor," in Proc. FPGA, 2022.
[3] I. Ahmed et al., "Answer Fast: Accelerating BERT on the Tensor Streaming Processor," in Proc. IEEE ASAP, 2022. arXiv:2206.11062.
[4] A. Golden, C.-J. Wu, G.-Y. Wei, and D. Brooks, "The xPU-athalon: Quantifying the Competition of AI Acceleration," arXiv:2604.10852, 2026.
[5] X. Qiang, H. Chen, S. Sun, J. Leng, X. Liu, and M. Guo, "DASH: Deterministic Attention Scheduling for High-throughput Reproducible LLM Training," arXiv:2601.21824, 2026.
[6] P. Xie, X. Zhang, and S. Chen, "RepDL: Bit-level Reproducible Deep Learning Training and Inference," arXiv:2510.09180, 2025.
[7] S. Rhyner, Y. Gao, S. de Lasa, S. Durvasula, and N. Vijaykumar, "CertiSum: Bitwise-Identical MXFP4 Training Across Platforms and Parallelism Layouts," arXiv:2611.21584, 2026.
[8] S. Rajbhandari, J. Rasley, O. Ruwase, and Y. He, "ZeRO: Memory Optimizations Toward Training Trillion Parameter Models," in Proc. SC, 2020. arXiv:1910.02054.
[9] E. J. Hu et al., "LoRA: Low-Rank Adaptation of Large Language Models," in Proc. ICLR, 2022. arXiv:2106.09685.
[10] T. Chen, B. Xu, C. Zhang, and C. Guestrin, "Training Deep Nets with Sublinear Memory Cost," arXiv:1604.06174, 2016.
[11] V. A. Korthikanti et al., "Reducing Activation Recomputation in Large Transformer Models," in Proc. MLSys, 2023. arXiv:2205.05198.
[12] Z. Zhang, D. Parikh, Y. Zhang, and V. Prasanna, "Benchmarking the Performance of Large Language Models on the Cerebras Wafer Scale Engine," arXiv:2409.00287, 2024.
[13] Graphcore, "Introducing 2nd Generation IPU Systems for AI at Scale."
[14] S. Patel and R. Singh, "AI Hardware Accelerators for Large Language Models: Architectures and the Memory Wall," arXiv:2608.28048, 2026.
[15] Llama 3 Team, "The Llama 3 Herd of Models," arXiv:2407.21783, 2024.
[16] W. X. Zhao et al., "A Survey of Large Language Models," arXiv:2303.18223, 2023.
[17] X. Yang et al., "TauLang: A Language and Compiler for Space-Time Programming on Statically Scheduled Accelerators," arXiv:2611.06079, 2026.
[18] Y. Zhao et al., "PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel," arXiv:2304.11277, 2023.
[19] N. Houlsby et al., "Parameter-Efficient Transfer Learning for NLP," in Proc. ICML, 2019.
[20] M. Andoorveedu, Z. Zhu, B. Zheng, and G. Pekhimenko, "Tempo: Accelerating Transformer-Based Model Training through Memory Footprint Reduction," arXiv:2210.10246, 2022.
[21] S. Shanmugavelu et al., "Impacts of floating-point non-associativity on reproducibility for HPC and deep learning applications," arXiv:2408.05148, 2024.
[22] Z. Zhang et al., "Deterministic Inference across Tensor Parallel Sizes That Eliminates Training-Inference Mismatch," arXiv:2511.17826, 2025.
[23] H. Wang et al., "TEMP: A Memory Efficient Physical-aware Tensor Partition-Mapping Framework on Wafer-scale Chips," arXiv:2512.14256, 2025.
[24] Z. Huang, S. Fan, C. Tang, X. Lin, S. Deng, and Y. Liu, "Hecaton: Training Large Language Models with Scalable Chiplet Systems," arXiv:2407.05784, 2024.
[25] A. Parashar et al., "Timeloop: A Systematic Approach to DNN Accelerator Evaluation," in Proc. IEEE ISPASS, 2019.
