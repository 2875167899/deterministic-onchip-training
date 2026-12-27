# 参考文献逐条核验（25 条）

**核验方法**
- 20 条 arXiv 文献：用 arXiv API（`http://export.arxiv.org/api/query?id_list=...`）批量取 `title / authors / published`，与 `paper.tex` 的 L972–998 逐条比对（结果见下）。
- 5 条非 arXiv 文献（[1] [2] [13] [19] [25]）：用公开书目/会议信息核对；其中 [13] 是 Graphcore 的博文/白皮书，需人工确认年份和 URL。
- “正文引用”一栏只核到“文中用它支撑的说法是否与原文主题相符 + 是否有明显指错/数字错”；对具体数字（如某篇里的 37.9%）只做提问，不代替原文核对。

**总体**
- **真实性：25/25 均为真实存在的文献**，没有编造条目。
- **arXiv 20 条**：题名、首作者、年份与 arXiv 元数据**全部一致**；作者数量与 “et al.” 用法见备注。
- **需要改的**：引文顺序（[15]/[16] 越序，见 issues M7）；格式（缺卷期页/DOI，见 M8）；[23] 的名称在正文写成 TSPP（实为 TEMP，见 N17）；[15] 作者写法；[21] 题名复数与 et al. 用法；[13] 缺年份/URL。

---

| # | 文献（作者/短题） | 真实性 | 作者 | 题名 | venue / 年 | 卷(期)/页 / DOI / arXiv | 正文引用核验 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | A. Abts et al., "Think Fast: A Tensor Streaming Processor (TSP)…" | ✅ 真实（ISCA 2020） | A. Abts 等（>6 作者，et al. 合适） | ✓ | Proc. ACM/IEEE ISCA, 2020 | 缺页码/DOI | ✓ TSP 220 MiB、55 TiB/s、规格 | 补 pages + DOI |
| 2 | A. Abts et al., "The Virtuous Cycles of Determinism…" | ✅ 真实（ACM DOI 10.1145/3490422.3510453） | et al. | ✓ | Proc. FPGA, 2022 | 缺页码/DOI | ✓ 编译器/确定性调度 | 补 pages + DOI |
| 3 | I. Ahmed et al., "Answer Fast: Accelerating BERT on the TSP" | ✅ arXiv:2206.11062（2022-06），9 作者 | I. Ahmed et al. ✓ | ✓ | ASAP 2022 | arXiv:2206.11062 | ✓ TSP 推理吞吐/latency | arXiv 版本与实际发表同题 |
| 4 | A. Golden, C.-J. Wu, G.-Y. Wei, D. Brooks, "The xPU-athalon" | ✅ arXiv:2604.10852（2026-04），4 作者 | ✓ 4 位作者列全 | ✓ | arXiv 2026 | arXiv:2604.10852 | ✓ 现有 AI 加速器比较 | — |
| 5 | X. Qiang, H. Chen, S. Sun, J. Leng, X. Liu, M. Guo, "DASH: Deterministic Attention Scheduling…" | ✅ arXiv:2601.21824（2026-01），6 作者 | ✓ 6 位列全 | ✓ | arXiv 2026 | arXiv:2601.21824 | ⚠ 正文引的是 “FlashAttention-3 deterministic backward 37.9% 损失”——请再核对这数字是否出自 [5]（不是的话要改 cite） | 数字引用核验 |
| 6 | P. Xie, X. Zhang, S. Chen, "RepDL: Bitwise-Reproducible Parallel Stochastic Training" | ✅ arXiv:2510.09180（2025-10），3 作者 | ✓ | ✓ | arXiv 2025 | arXiv:2510.09180 | ✓ 可复现性 | — |
| 7 | S. Rhyner et al., "CertiSum: Certifying the Sum of…" | ✅ arXiv:2611.21584（2026-11），5 作者 | ✓ 5 位列全 | ✓ | arXiv 2026 | arXiv:2611.21584 | ✓ 逐位可复现 | 2026-11，审阅时点（12 月）仍在 |
| 8 | S. Rajbhandari, J. Rasley, O. Ruwase, Y. He, "ZeRO: Memory Optimizations…" | ✅ arXiv:1910.02054（2019），4 作者 | ✓ | ✓ | SC 2020 | 缺页码/DOI；arXiv:1910.02054 | ✓ 分片 | 补 SC20 页码 + DOI |
| 9 | E. J. Hu et al., "LoRA: Low-Rank Adaptation…" | ✅ arXiv:2106.09685（2021），8 作者 | et al. ✓ | ✓ | ICLR 2022 | arXiv:2106.09685 | ✓ 可训练比例 | — |
| 10 | T. Chen, B. Xu, C. Zhang, C. Guestrin, "Training Deep Nets with Sublinear Memory Cost" | ✅ arXiv:1604.06174（2016），4 作者 | ✓ | ✓ | arXiv 2016 | arXiv:1604.06174 | ✓ 重计算 | — |
| 11 | V. A. Korthikanti et al., "Reducing Activation Recomputation in Large Transformer Models" | ✅ arXiv:2205.05198（2022），7 作者；作者全名 Vijay **Anand** Korthikanti（Google Scholar）→ “V. A.” 合理 | et al. ✓ | ✓ | MLSys 2023 | 缺页码；arXiv:2205.05198 | ✓ 激活公式（见 N15：正文把 a_tok 公式引到 [16]，可能应引 [11]） | 补 MLSys 页码 |
| 12 | Z. Zhang, D. Parikh, Y. Zhang, V. Prasanna, "Cerebras WSE-2…" | ✅ arXiv:2409.00287（2024），4 作者 | ✓ | ✓ | arXiv 2024 | arXiv:2409.00287 | ✓ WSE 40 GB 的出处 | — |
| 13 | Graphcore, "Introducing 2nd Generation IPU Systems for AI at Scale" | ✅ 真实存在（Graphcore 官方） | n/a | ✓ | ❌ **无年份、无 URL** | ❌ | ✓ 900 MB IPU 内存 | 必须补 year + URL（如 2021 年官博） |
| 14 | S. Patel, R. Singh, "A Survey on Memory Wall…" | ✅ arXiv:2608.28048（2026），2 作者 | ✓ | ✓ | arXiv 2026 | arXiv:2608.28048 | ✓ memory wall | — |
| 15 | Llama 3 Team, "The Llama 3 Herd of Models" | ✅ arXiv:2407.21783（2024-07） | ⚠ 写成 "Llama 3 Team"，IEEE 宜写 "Llama Team, AI@Meta" 或 "L. Team et al."（arXiv 作者列表为 561 位） | ✓ | arXiv 2024 | arXiv:2407.21783 | ⚠ 正文引 38–43% MFU，请核对 Llama 3 原文（§3.3）；且正文当前把它当 [15] 但引用顺序错（M7） | 作者写法 + 顺序 |
| 16 | W. X. Zhao et al., "A Survey of Large Language Models" | ✅ arXiv:2303.18223（2023），22 作者 | et al. ✓ | ✓ | arXiv 2023 | arXiv:2303.18223 | ⚠ N15：请核 “a_tok=20H+6H'+2TN_h” 是否出自这篇（很可能应引 [11]） | 引用内容核验 |
| 17 | X. Yang et al., "TauLang: Big Model Acceleration Frameworks Evaluation…" | ✅ arXiv:2611.06079（2026-11），14 作者 | et al. ✓ | ✓ | arXiv 2026 | arXiv:2611.06079 | ✓ 编译器/框架跨硬件 | — |
| 18 | Y. Zhao et al., "PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel" | ✅ arXiv:2304.11277（2023），18 作者 | et al. ✓ | ✓ | VLDB 2023 | 缺页码；arXiv:2304.11277 | ✓ 分片（ZeRO-3 类） | 补页码/DOI |
| 19 | N. Houlsby et al., "Parameter-Efficient Transfer Learning for NLP" | ✅ 真实（ICML 2019，PMLR 97） | et al.（作者数 ≥7，宜列全者请核） | ✓ | Proc. ICML, 2019 | 缺页码/DOI | ✓ PEFT 家族 | 补 pages/DOI |
| 20 | M. Andoorveedu, Z. Zhu, B. Zheng, G. Pekhimenko, "Tempo: Accelerating Transformer-Based Model Training through Memory Footprint Reduction" | ✅ arXiv:2210.10246（2022），4 作者 | ✓ | ✓ | NeurIPS 2022 | 缺页码；arXiv:2210.10246 | ✓ 显存优化 | 补 pages |
| 21 | S. Shanmugavelu et al., "Impacts of floating-point non-associativity on reproducibility for HPC and deep learning **applications**" | ✅ arXiv:2408.05148（2024），6 作者 | ⚠ 6 作者用 et al.（IEEE 通常 ≤6 位列全） | ⚠ 原题是 **application**（单数） | arXiv 2024 | arXiv:2408.05148 | ✓ 可复现性 | 题名/作者写法 |
| 22 | Z. Zhang et al., "Deterministic Inference across Tensor Parallel Sizes…" | ✅ arXiv:2511.17826（2025-11），7 作者 | et al. ✓ | ✓ | arXiv 2025 | arXiv:2511.17826 | ✓ 确定性推理/TP 一致性 | — |
| 23 | H. Wang et al., "TEMP: A Memory Efficient Physical-aware Tensor Partition-Mapping Framework on Wafer-scale Chips" | ✅ arXiv:2512.14256（2025-12），11 作者 | et al. ✓ | ✓ | arXiv 2025 | arXiv:2512.14256 | ❌ 正文写成 “**TSPP** [23]”（应为 TEMP，见 N17） | 名称 |
| 24 | Z. Huang, S. Fan, C. Tang, X. Lin, S. Deng, Y. Liu, "Hecaton: Training Large Language Models with Scalable Chiplet Systems" | ✅ arXiv:2407.05784（2024），6 作者 | ✓ 6 位列全 | ✓ | arXiv 2024 | arXiv:2407.05784 | ✓ chiplet 训练 | — |
| 25 | A. Parashar et al., "Timeloop: A Systematic Approach to DNN Accelerator Evaluation" | ✅ 真实（ISPASS 2019） | et al. ✓ | ✓ | Proc. IEEE ISPASS, 2019 | 缺页码/DOI | ✓ 加速器评估方法 | 补 pages/DOI |

---

## 结论与最小修改清单

1. **顺序**（M7）：按首次出现重排 → 实测顺序 `1..14,17..25,16,15`；最小改动是把 [15]（Llama 3）与 [16]（LLM survey）互换编号并同步正文（或把这两处引用挪到更早的位置）。
2. **格式**（M8）：逐条补 “卷(期)、页、DOI”；会议条目补 pages；arXiv 条目补 `arXiv:xxxx` + DOI（`10.48550/arXiv.xxxx.xxxxx`）或访问日期；[13] 补年份+URL；[15] 改作者写法；[21] 改题名（application）、按规则列 6 位作者；[23] 正文改 TEMP。
3. **内容**（N15/N16、[5] 的 37.9%）：
   - a_tok 公式的出处请核对（极可能是 [11] 而非 [16]）；
   - 37.9% 这个数字请核对是否出自 [5]；
   - Llama 3 的 38–43% MFU 请给出原文位置（Table/§）。
4. **数量**：25 条，正好在 15–25 的区间内（upper bound）；Related Work 按主题组织（determinism / memory techniques / accelerator comparisons / memory-wall surveys），符合 rubric；但建议把 2025–2026 的 7 条新文献适度减到 3–4 条、补 2–3 篇更经典的（如 checkpointing 的原始工作、offload 类），以免 “文献偏新/偏 arXiv”。

（逐条 `title/首作者/年份` 的 API 原文见 `review/verification-log.md` §5。）
