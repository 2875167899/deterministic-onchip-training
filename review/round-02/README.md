# Round 2 审阅说明（给合作者）

## 角色

- **修稿人（作者）**：赵星宇（Zhao Xingyu，GitHub **@2875167899**）—— 负责修改论文 / 代码 / 图。
- **审稿人（合作者、共同作者）**：姚林希（Yao Linxi）—— **只提意见**。

**硬规则：审稿人只提意见，不许修改任何其他文件夹。**
除 `review/round-02/reviewer/` 外，`paper/`、`model/`、`experiments/`、`figures/`、`docs/`、
`README.md` 等一律不许改。

- **审阅快照**：commit `62f12cf`（2026-12-27；此后只有 `review/` 文档改动）
- **审阅对象**：`paper/paper.tex`、`paper/paper.pdf`、`model/`、`experiments/`、`figures/`
- **你要做三件事**：
  1. **A. 复核 R1 的 29 条**（见 §2 与 `reviewer/recheck.md`）
  2. **B. 成稿质量审查**（新增维度，见 §3；这是本轮新增的重点）
  3. **C. 提新问题**（ID 从 `M10` / `N19` 续，见 §5）
- **页数：不限**（老师已取消页数限制，多了少了都可以）——**不要**再把“是否 10 页/6 页”当问题；只需检查排版有没有实际溢出。
- 规则同 R1：**审稿人只写意见**，只写 `review/round-02/reviewer/`；不改任何其它文件。

---

## 1. 这轮我们改了什么（背景，供你复核）

完整记录在 `review/round-01/response.md`（§7–§11）与 `review/status.md`。要点：

- **576 一个不留**（你的 R1 Blocker 直接导致，用户决定）：正文/图/脚本 0 次；`reference configuration` 0 次；`1.8%` 0 次。
  - 固定点统一为 **N = 1024**，并新增 §IV 的 “**Choice of N**” 段 + **Table VIII**；摘要 (iii) 改成 “at an illustrative 1024-chip setting”。
  - §III-F 改名 **Internal checks**，明确没有外部训练部署可验证；删 `validate.py` 的 V2；删 `exp12_gpu_ceiling.py`。
- **M9**：368 → **188 TFLOPS FP16**（`mac_per_s` 184e12→94e12），所有派生数字重算（5.26×、2.26×@43%、交叉 19.0%、$/FLOP 1.9×/4.4×、能量 2.13 pJ…）。
- **M2**：步时改用 `N_u = stages·tp·dp`（不再是 N）。
- **M4**：Fig.4 固定 layout (32,8,4)；**结论变了**——固定 layout 下最终瓶颈是 **A（82%）**，不是 W（16%）。
- **M5**：§V-K 补 MLP setup；Limitations 改为 “did not train a decoder model”。
- **M6**：`modelcfg.py` f-string 修好；README “Python ≥ 3.10”；加了 `requirements.txt`。
- **M7**：按出现顺序重排引用（1..25 升序）。
- **M8**：[1][2][8][17][23] 补页码；[2] 作者更正为 **S. Singh**；[13] 补 2020+URL；[19] 6 位作者列全；[25] 改 “Llama Team, AI@Meta”；arXiv 加 DOI。
- **N15**：`a_tok` 公式引用改为 **[11]**（Korthikanti）。
- 新增：§I **Why this matters**；§IV 改名 **Evaluation Setup**；chip-count 段 + **Fig. 10** 移入 §V 新小节 **L. Chip-count scaling**；**Table VIII**（N 敏感性）。§VI-C 现在是四条 design rules（第 (iv) 条回指 §V-L）。

---

## 2. Part A：复核 R1 的 29 条

用 `review/round-02/reviewer/recheck.md`（已按 29 个 ID 预填：我们改了什么 + 请你核什么 + 通过标准）。
规则：
- 每条填 `✓` / `✗` / `部分`；
- `✗` 的，写清**位置 + 证据**；
- 如果你的复跑/复算和我们的数字对不上，请贴出你的命令与输出。

> 提醒：R1 的 “决定/不采纳” 是已经定下的（见 §6），复核针对“改得对不对”，不是重新投票。

---

## 3. Part B：成稿质量审查（本轮新增的重点）

这是**论文成稿**层面（不是实验层面）的检查。可不逐条写，但发现问题请按 §5 写进 `issues.md`。

### B1. PDF 与版式（IEEE）

- [ ] `pdffonts paper/paper.pdf`：字体是否全部内嵌、有无 Type 3 / 位图字体
- [ ] `pdflatex` 日志：overfull / underfull / undefined refs / citation
- [ ] 双栏版面：异常空白、浮动体堆叠、图表被挤走
- [ ] 标题大小写（IEEE 实词首字母大写）、作者块格式、节标题（I. / A. 等）
- [ ] 摘要 150–250 词；摘要内**不引文献**
- [ ] Index Terms 已有、格式规范（现在已加）
- [ ] 交叉引用：每个 Figure/Table 都被正文引用（含 Table VIII / Fig. 10）；`Fig. n` 与 `Figure n` 用法一致
- [ ] 图注在图下、表注在表上（IEEE）
- [ ] 无残留旧数字：`576`、`reference configuration`、`1.8%`、`3.7×`、`8.7×`、`56%`（旧）等
- [ ] 有无 “TODO / ?” 残留
- [ ] 页数：**不限**；只检查有没有溢出

### B2. 图与表

- [ ] 图是矢量（PDF），`pdfimages -list` 看有没有位图混入
- [ ] 缩到栏宽后字号可读（刻度/图例/轴标签）
- [ ] 坐标轴名称 + 单位；图例完整
- [ ] 灰度 / 色盲可读性
- [ ] **caption 自明**：不看正文也能懂（画了什么、坐标、关键结论）
- [ ] 图内没有内部编号（E1/E2…）残留；没有旧数据的痕迹
- [ ] 表格：三线（booktabs）、无竖线、表头单位、对齐、有效数字一致
- [ ] 图/表的数字与正文、摘要一致（尤其改过数字之后）
- [ ] 新增 Fig. 10 / Table VIII 是否与正文叙述一致
- [ ] 有没有 claim 靠图（误差棒/统计）但图里没有

### B3. 学术写作与文风

- [ ] 时态（方法现在时/结果过去时）、人称（统一用 we）
- [ ] 无口语/缩写（don't → do not）
- [ ] 无夸大用词（prove / revolutionary）；claim 强度与证据匹配
- [ ] 摘要、引言、结论逐条对应（改完还闭环吗）
- [ ] 段落主题句先行、句子过长、重复用词
- [ ] **英式/美式拼写统一**（现在文里 `optimisation/labelled` 与 `optimization/labeled` 混存——请指出并给出统一方案）
- [ ] 冠词、单复数、主谓一致
- [ ] 句首不用阿拉伯数字；“2M” 等写法一致
- [ ] 缩写首次出现展开（TSP、SRAM、HBM、MFU、TP/PP/DP、ZeRO、LoRA、PEFT、MLP…）
- [ ] 拼写/语法工具（Grammarly 等）跑一遍 + 人工通读

### B4. 符号、单位、术语一致性

- [ ] 符号定义表：`N`(芯片数) / `N_u`(实际用) / `L,H,H′,N_h` / `B,T,m` / `stages,tp,dp` / `W,G,O,A,Buf`
- [ ] 同一量的写法一致（`H'` 的撇号、下标的 roman/italic、`a_tok` 与 `a_{\mathrm{tok}}`）
- [ ] 单位：MiB vs MB、TB/s vs TiB/s、kW vs W、TOPS vs TFLOPS
- [ ] `220 MiB` 与图注里 `231 MB` 是否一致
- [ ] 数值精度/舍入一致（65.28B vs 65.3B；58% vs 56%；7.9 vs 7.5 等旧数有没有漏网）
- [ ] **比较方向**没写反（“A 比 B 大 3×” 到底谁大）——改过很多数字，请重点查
- [ ] 有无新引入的缩写未定义

### B5. 引用与文献

- [ ] 引用按首次出现顺序（改完是否仍 1..25）
- [ ] IEEE 格式：作者 ≤6 列全 / >6 用 et al.、题名、venue、卷期页、年份、DOI
- [ ] 新增页码/DOI 是否正确（[1][2][8][17][23]、[13] 2020+URL、[19]、[25]）
- [ ] 引用是否真的支持那句话（a_tok 的 [11] 等）
- [ ] 是否还有“引了没用 / 用了没引 / 指错”

### B6. 论证、claims、证据

- [ ] 所有数字可由脚本复现（`run_all.sh`）
- [ ] “Choice of N” + Table VIII + “N=1024 illustrative” 是否站得住
- [ ] “Chip count: latency, not cost” 的 1/N 结论是否写明只在 compute-bound
- [ ] 固定 layout 后的“瓶颈是 A”是否被 Fig.4 数字支持
- [ ] 摘要/§V/§VI/结论数字与主张一致
- [ ] 有没有为了应审把 claim 改弱/改强到证据不支持处
- [ ] 有没有“意义”说成“我们做了模型”而非“读者能用来做什么”

### B7. 可复现 / 附录

- [ ] `python3 model/validate.py` 通过（现 V1/V3）
- [ ] `bash run_all.sh` 全过；图重新生成与 PDF 一致
- [ ] `requirements.txt` 与 README 版本一致
- [ ] repo URL、Python/numpy/matplotlib 版本、seed
- [ ] 表格/图号在重排后全局一致

### B8. 其它（容易漏）

- [ ] 查重/相似度（<5% A … ≥30% 不可接受；我们没有查过）
- [ ] 作者名/单位/顺序；作者块格式
- [ ] 无残留的旧图/旧表编号
- [ ] 拼写与语法（人工）
- [ ] 文件名/提交清单（README、LICENSE 等）

---

## 4. Part D：专门审查“研究有什么意义”

这一条单列：**作者是否能清楚地回答“你做这个东西有什么意义？”**（读者/老师最常问的 so-what）。

请回答（写在 `review/round-02/reviewer/significance.md`）：

1. 论文**在哪里**回答了这个问题？（§I “Why this matters” / 四个 contributions / §VI / §VIII）
2. 它有没有回答**“谁会在什么决策上用这些结果”**（架构师、使用者、比较/采购）？
3. 它说的是**读者能据此做什么**，还是只是“我们做了一个模型/算了一些账”？
4. 有没有把“意义”说成 overclaim（例如暗示已经解决训练、已经验证）？
5. 在“**没有外部验证 / 不主张收敛**”的诚实前提下，这个意义还成立吗？有说服力吗？
6. 打分：**好 / 一般 / 差** + 理由；最薄弱的一环是什么；**给一处具体改法**（句/段）。

---

## 5. 新问题怎么写

- 用 `review/round-02/reviewer/issues.md`，格式同 R1：位置 → 问题 → 为什么 → 严重度 → 建议。
- 新编号：`M10, M11, …` / `N19, N20, …`；**不复用旧号**。
- 严重度：Blocker / Major / Minor / Nit。
- 每条都要能落到位置（文件+行号 / 图号 / 表号 / 节号）。
- `review/round-02/reviewer/summary.md` 顶部写：`审阅快照: 62f12cf`。

---

## 6. 已决议，请勿再提

- **576 不会回来**（用户决定：一个不留；也不作为外部验证）。
- **不对外部训练部署做验证**（无可用数据点）。
- **M5 不升级为 Transformer**（只做 sanity check，已写明）。
- **不采纳** R1-Refs-1（不削减 2025–26 新文献）。
- **N=1024 是 illustrative slice**（不是 benchmark、不是推荐规模）。
- **页数不限**（老师已取消）。

（若你有新的、实质性的证据，可以指出；否则不要重开这些。）

---

## 7. 已知缺口（先说明，不算新问题）

- [3] ASAP 2022、[11] MLSys 2023 的**页码**没补到（会议无标准页/API 限流）。
- M8 为“部分采纳”（部分会议页/DOI 未有）。
- 等价性实验仍是 2 层 MLP（已明确限定为 sanity check）。
- 没有任何实验测量/训练收敛结果（明确不主张）。

---

## 8. 交付物

```
review/round-02/reviewer/
├── recheck.md       ← R1 的 29 条逐条复核（模板已预填）
├── issues.md        ← 新问题（M10… / N19…）
├── significance.md  ← “意义”审查
└── summary.md       ← 本轮整体判断
```

完成后把文件放进这个目录即可（你来 commit 也可以；或直接发给我们）。
