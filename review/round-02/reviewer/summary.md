# Round 2 审阅总结

- **审阅快照**：`62f12cf`（按你消息给的快照；该 commit 内 README/模板顶部仍写 `b3cccaa`，`0e1c9ff` 才更新，建议顺手同步）
- **R1 复核结果**：29 条中 **✓ 20 / ✗ 0 / 部分 9**（详见 `recheck.md`）
  - 部分 9：B2、M1（同一句 §II “validated against a published deployment”）；M7（[24] 未被引用）；M8（[2] 作者仍 A. Abts、缺页码）；N8（H2 的 1.60×、H8 “Yes”）；N9（因子 4 与 /tp 未解释）；N11（§VI-C 仍 “weights alone”）；N14（Abstract 仍 “on-chip memory”）；N18（§V-B 仍 “measures”）。
- **本轮新问题**：**Blocker 0 · Major 5（M10–M14）· Minor 13（N19–N32）· Nit 3**（N31/N33/N34 标为 Nit；N32 为 Minor）
- **总体判断**：**Minor revision**（**R1 的两个 Blocker 已清零**；本轮无新 Blocker。剩下的都是“文本/表格/图/参考文献”的一致性修复 + 一次重生成图，不需要新实验；但下面的 5 个 Major 与 B2 残留句**必须修完再交**）
- **最严重的 3 个新问题**：
  1. **M13** — 10 张图的字体全部是未嵌入的 **Type 3**（DejaVuSans），`paper.pdf` p.4–8 也带 Type 3；IEEE PDF eXpress 会拦。改 `matplotlib.rcParams['pdf.fonttype']=42` 后重生成 10 张图即可。
  2. **M11** — Fig. 9 的 legend/点线仍写 **crossover 0.372**，但正文/图注是 **19.0%**；真实交点 0.19 还不在横轴（0.2 起）里。图与正文互相打脸。
  3. **M14** — Table II “$/TFLOP FP16” 行的 H100/TSP 是 **0.53**，应为 **1.90**（44.2/23.3）；0.53 是性能/美元的 H100/LPU，方向反了，与 “1.9× more FLOPs per dollar” 矛盾。
  - 另外两条 Major 也**必须在交前处理**：**M10**（§V-B 的五条 bullet 还是旧 dp=2 的数：0.5/0.003/0.167，与 Table I/Fig. 2 的 0.25/0.001/0.083 矛盾）；**M12**（§IV 说 m 扫 8–976，但 §V-F 的 Pareto 只扫到 488；加 976 会变成 1000 feasible / 5 点 / 10.8%@167.2 ms，“fourfold→9%” 变 “fivefold→约 6.7%”）。
- **“意义”审查结论**：**好**（8/10，详见 `significance.md`）。§I “Why this matters” + §VI-A 的 per-chip SRAM + §VI-C 四条 design rules 已经回答了“谁/什么决策”；最薄弱的是“意义还停在模型内部单位，没换算成离今天 220 MiB 设备差多少”。
- **最有价值的一条建议**：**在 §VI-A 加一句“离今天设备的差距”**——1024 颗下 full-parameter 的 ceiling 是 6.74B（ZeRO-3）；抬到 13.02B 只需 **255 MB/chip（+10%）**，65.28B 要 **1.28 GB/chip（5.5×）**；而 fine-tuning 已在今天的信封里（65.28B LoRA+ZeRO-3+int8 = **69.9 MB/chip**）。这一句把“我们算了一本账”变成“下一代 SRAM 做 255 MB 能多训近一倍大的全参数模型”。
- **最该先改的一句（R1 残留）**：§II “Gap” L210 的 “validated against a published deployment” 与全文 “no external validation” 矛盾；按你们 B2 自己的通过标准，它必须删/改。

---

## Part B 覆盖（简版；详见 `issues.md` 与 `verification-log.md`）

- **PDF/版式**：11 页（页数不限，无溢出）；Abstract 236 词、无引用；Index Terms 有；标题/作者/节标题正常；图注在图下、表注在表上；每个 Fig./Table 都有正文引用；无 576 / reference configuration / 1.8% / 3.7× / 8.7× / 56% / 368 残留；无 TODO/??。**问题：Type 3 字体（M13）；两处错引图号（N23）**。
- **图/表**：三线表、booktabs、无竖线；单位在表头；图是 PDF（但 Fig. 2/6 含 imshow 位图）；图内无 E 编号；caption 大多自明。**问题：M10（正文与表矛盾）、M11（Fig. 9 标注）、M14（Table II 方向）、N34（图面细节）**；Table VIII/Table II 数字与正文一致（我复算 Table VIII 全对）。
- **写作**：时态/人称一致；无口语/缩写；无 prove/revolutionary；摘要—引言—结论数字闭环比 R1 好。**问题：英式/美式混存（N26）、缩写未展开（N25）**。
- **符号/单位**：N/N_u 已分开（但 L240 还 “=N”，N20；“weights alone” 残留 N21）；220 MiB vs 231 MB 未对账（N27）；N_min 未定义（N33）。
- **引用/文献**：首次出现 1..23,25（[24] 未引，N19）；[2] 作者/页码未改（M8）；[3][11] 页码已知缺；其余已补/已核（[1][8][17][23] 页码、[13]、[19]、[25]、arXiv DOI）。
- **论证/可复现**：validate（V1/V3）在 3.10 与 3.12 都过；20/20 exp 在 3.10 全过；Table V/VIII、5.26×、2.13 pJ、5.96×10^5 chip·ms 等复算一致。**未由 run_all 产出：Table VIII、H 比值、36%、2,740（N31）；2740 无定义（N29）**。
- **可复现/附录**：repo URL ✓、Python 3.10/3.12 ✓、seed 0 ✓；numpy/matplotlib 精确版本未给（N32）；`figures/` 用 numpy 2.2.6 + matplotlib 3.10.9 重生成字节不同（数值一致，N32）。
- **其它**：查重/相似度未查（你们自己写“没有查过”）——交前记得跑（<5% A，>=30% 不可接受）；README/docs 有旧口径（N22）；`validate.py` docstring 还写“三道自检”（Nit，N33 附近）。

> 我**没有**改动 `paper/ model/ experiments/ figures/ docs/`；本轮所有文件都在 `review/round-02/reviewer/`；复跑在副本里做。
