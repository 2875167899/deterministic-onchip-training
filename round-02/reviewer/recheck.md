# R1 修复复核表（R2 已填）

- **审阅快照**：`62f12cf`（按你消息给的快照；该 commit 内的 README/模板顶部仍写 `b3cccaa`，`0e1c9ff` 才改成 62f12cf，建议同步一下）
- **对照**：`review/round-01/issues.md`（原意见）；`review/round-01/response.md`（作者回应）
- **复核方式**：通读 `paper/paper.tex`（1095 行）+ 抽取/渲染 `paper/paper.pdf`（11 页）；在副本里跑 `validate.py` 与 20 个 `exp*.py`；用 `model/` 接口独立复算；用 pypdf 查字体/图像；用 arXiv API / OpenAlex 核文献。命令与输出见 `verification-log.md`。
- **结果**：29 条 = **✓ 20 · 部分 9 · ✗ 0**

| ID | 我们改了什么 | 请你核什么（通过标准） | 复核 | 证据 / 说明 |
|---|---|---|---|---|
| B1 | 摘要 `%` 已转义并重编译 | `pdftotext` 的 Abstract 无 `1.8five` / `566.74B` / `7.5model`；58% / 7.9% / 29.0% 完整 | **✓** | `paper.tex` L27/28 已 `\%`；pypdf 抽 PDF 文本无这三处坏串；Abstract 236 词（150–250 内）且含 58%、7.9%、29.0%、1.9×、34.7×；PDF 11 页，无 “??”/TODO。 |
| B2 | 删 576/1.8% 验证口径；§III-F→Internal checks | 全文 `576` = 0、无 `validated against deployment`、`1.8%` = 0 | **部分** | 576=0、`reference configuration`=0、1.8%=0、§III-F 已改 “Internal checks”，Abstract/§III-F 都明说无外部验证。**但 §II “Gap” L210 仍写 “(i) a resource-accounting model validated against a published deployment”**——按你们自己的通过标准这条不达标；见下方“复核结论”。 |
| M1 | 同 B2，明说只做内部检查 | 摘要/贡献1/§III-F/§IV/Limitations/结论一致 | **部分** | 摘要、贡献 1（L114–119）、§III-F（L354–365）、§IV（L406–416）、Limitations（L916–922）、结论（L948）都统一成 “internal only / no external training deployment”。**同一处 §II L210 仍与它们矛盾**。 |
| M2 | `T_compute`/`T_mem` 用 `N_u=stages·tp·dp` | 读 §III-B 公式与 `resmodel.py`；`3%→9%`、Pareto 数字是否一致 | **✓** | `resmodel.py` L130 `chips_used`、L153/L170 用它；§III-B Eq.(2) 写 `N_u`。复跑 `exp7b`：850 feasible / 6 Pareto / 54.2% @156.7 ms → 13.0% @171.0 ms → “about 9%” ✓（和我们复算一致）。遗留：§III-A L240 还写 “= N”，见 N20。 |
| M3 | 删 174.7B、删 “1T grid”、删 `exp12_gpu_ceiling.py` | 文中无这些说法；`chips_needed` 不再二分 | **✓** | `paper.tex`/`model/`/`experiments/` 中无 174.7 / 1T / exp12；`chips_needed` L203 注 “不能用二分”，全仓无二分调用；`exp12_gpu_ceiling.py` 已删。docs/ 工作笔记里还留着旧数字（历史笔记，不算正文）。 |
| M4 | Fig.4 固定 layout (32,8,4)，N=1024 | Fig.4 六步用同一 layout；结论改为 A 82%（W 16%） | **✓** | `exp5_peeling.py` L17 `LAYOUT=(32,8,4)`，六步复用；复跑：560/323/205/165/47/41 MB，243/140/89/72/21/18%，末步 A 82%、W 16% ✓。§V-D L523–533 与 caption L539 都写 layout (32,8,4)、m=488，并说明与 Table V 最优值的差异 ✓。 |
| M5 | §V-K 补 MLP setup；Limitations 改 “did not train a decoder model” | setup 是否可复现；措辞是否不再自相矛盾 | **✓** | §V-K L727–730：two-layer ReLU MLP（batch 16、input 32、hidden 64、output 8）、numpy float32、CPU、seed 0、20 步、`np.array_equal` ✓；Limitations L909–910 改 “did not train a decoder model (… two-layer MLP)” ✓；`exp9` 复跑：dW1/dW2 逐位相等、两次 loss/W 逐位相等 ✓。 |
| M6 | 修 `modelcfg.py` f-string；README Python≥3.10；加 `requirements.txt` | Python 3.10/3.12 下 `validate` 跑通；README 与 requirements 一致 | **✓** | `modelcfg.py` L40 改成普通 `print(f"...{hq}...")`；`requirements.txt` 有 numpy≥1.24、matplotlib≥3.7；README 写 “≥3.10 (tested 3.10 and 3.12)”。我在 3.10.1 下 validate + **20/20 exp 全过**；3.12.14 下 validate 过。 |
| M7 | 引用按首次出现重排（1..25） | 重新算一次顺序，应为升序；正文与 `bibitem` 对应 | **部分** | 首次出现序列为 `1,2,…,23,25`：**`[24]`（LLM survey）全文没有引用**（`\[24\]` 在正文 0 次）；所以 “1..25 升序”未达成。见 N19；M8 里 [2] 也未按回应修正。 |
| M8 | 补 pages/DOI；[2] 改 S. Singh；[19] 6 作者列全；[25] 团体作者 | IEEE 规则；新页码/DOI 是否正确（已知仍缺 [3][11] 页码） | **部分** | 已核：[1] pp.145–158 + DOI ✓；[8] pp.1–16 ✓；[17] pp.2790–2799 ✓；[23] pp.304–315 ✓；[13] 2020 + URL ✓；[19]（Shanmugavelu）6 位列全 ✓；[25] Llama Team, AI@Meta ✓；所有 arXiv 条目有 `10.48550/…` DOI ✓。**但 [2] 仍写 “A. Abts et al.”**——该文实际作者是 **S. Singh**（单作者，ACM DOI 10.1145/3490422.3510453，OpenAlex 核；会议摘要 1 页，p.153），回应里说 “[2] 作者更正为 S. Singh / 补页码” 在本快照**没落地**，且 [2] 仍无页码。 |
| M9 | 188 TFLOPS FP16；`mac_per_s` 94e12；重算 | §IV / Table VI / §V-I / Table II 数字与新设定一致 | **✓** | 复跑：`exp20` 5.26/2.63/2.26/2.00（43%/38%），交叉 19.0% ✓；`exp13` $/TFLOP 23.3 / 44.2（1.9×），MFU 43% → 4.4× ✓；`exp14` 2.13 pJ/FLOP、238.5 kJ ✓；Table VI 188 TFLOPS ✓；§IV “409,600 MAC units…750 TOPS INT8 and 188 TFLOPS FP16” ✓。**遗留 Table II 的 H100/TSP 方向错（见 M14）**。 |
| N1 | 加 `IEEEkeywords` | 存在且格式规范 | **✓** | L37–39 已加；PDF 首页 “Index Terms—” 正常。 |
| N2 | 正文引用了 Table VII | 有 “Table VII” 引用 | **✓** | §IV L414 “the swept ranges are listed in Table VII”。（Table VII 内容与 Table III 不完全对齐，见 N28。） |
| N3 | “four orders” → “almost three” | 措辞已改 | **✓** | L371 “almost three orders of magnitude, 0.08B to 65.28B”。 |
| N4 | §V-H 补 per-mm² / per-watt 句子 | 与 exp13 的输出一致 | **✓** | L620–621 “per watt … 3.0× … 198×; per mm² … 4.7× … 309×”；exp13 输出 3.01 / 198.17 / 4.69 / 308.87 ✓。 |
| N5 | 明说只 deflate H100；加 90%/80% 敏感性 | 该说明是否清楚 | **✓** | §V-I L639–642 “The comparison deflates only the H100; … 90% (80%) … rise by 11% (25%)” ✓（1/0.9−1=11.1%，1/0.8−1=25%）。 |
| N6 | 说明 Fig.4 用 m=488、Table V 是最优 | 文中有无这层说明 | **✓** | §V-D L531–533 明说 Fig.4 用 m=488/layout (32,8,4)，§V-A 与 Table V 是 minimize over layouts/microbatches ✓；caption L539 也写 m=488 ✓。 |
| N7 | Power/Price 的 provenance 改 est. | Table VI 与正文口径一致 | **✓** | Table VI Power/Price 已 “est.”；正文 L927–930 说明是第三方估算。小遗留：“est.” 不在 A/B/C 图例里（见 N27）。 |
| N8 | Table IV 加脚注：阈值 / Partial / launch | 脚注是否定义清 | **部分** | L756–760 加了脚注（H1 70%、Partial 方向对但阈值未达、launch=kernel-launch）✓。**但 H2 结果 “No (1.60×)” 与脚注“H2 compares the ceiling with the baseline ceiling”不符**（1024 颗下 3.10/1.74 = **1.78×**；1.60× 只是 16P/10P 的状态比）；**H8 “Yes”** 也没法由模型证明（launch 未建模，Limitations L937–939 自认）。 |
| N9 | 定义 `tok_rep=B/dp`；解释因子 4 与 /tp | 公式是否可复算 | **部分** | `tok_rep` 已定义（L321）✓；但 **因子 4 与 `/tp` 仍无解释**（正文/脚注 grep 不到）；读者仍无法从公式推出 TP/PP 的字节数。 |
| N10 | Table I “up to m×” → “up to m/stages×” | 已改且解释正确 | **✓** | Table I L495 “up to m/stages×”；`inflight=min(m,stages)` 与 1/m 的 S 合起来，相对 m=1 的缩减正是 m/stages ✓。 |
| N11 | “weights alone require 16P” → “training state (16P)” | 两处都已改 | **部分** | §V-G L583–584 改成 “per-chip training state alone (16P for Adam)” ✓；但 **§VI-C (i) L852–853 仍写 “per-chip weights alone require 16P/(L tp_max)”**（同一句里 16P 又是训练状态）。 |
| N12 | 图内 E1/E2 标题删除 | `figures/*.pdf` 里无 E 编号 | **✓** | 10 张图均无 “E1:/E2:” 前缀；Fig.1 “Training memory budget decomposition…”、Fig.2 “Per-term reduction factor…”；Fig.4 的 “Peeling the onion…” 现在与 §V-D 小节名一致（保留是合理的）。 |
| N13 | 加 repo URL 与版本 | 文中/附录有无 | **✓** | Appendix B L1057–1058 有 GitHub URL 与 “Python 3.10/3.12 with numpy and matplotlib” ✓。numpy/matplotlib 具体版本仍未给（见 N32）。 |
| N14 | “on-chip memory” → “memory (SRAM/HBM)” 措辞 | Table II / §V-H 已改 | **部分** | Table II caption L647 已写 “on-chip SRAM for the TSP and off-chip HBM for the H100” ✓；§V-H L619 已写 “less memory” ✓；**但 Abstract L32 仍是 “34.7× less on-chip memory than an H100”**。 |
| N15 | `a_tok` 公式改引 [11] | 核对 Korthikanti 是正确来源 | **✓** | L265 已引 [11] ✓（Korthikanti 等是 activation recomputation 的原始账目来源；建议措辞 “following [11]”，因为 20H+6H′+2T·N_h 这个精确拆分解与 [11] 原文的公式形式不完全相同，属你们的 accounting 适配——不是错引，但别让读者以为 [11] 逐项给了这个式子）。 |
| N16 | “35×” → “34×” | Table I 已改 | **✓** | Table I L494 “34× smaller”；按 `act_bytes_per_token`：279,040 / 8,192 = 34.06 ✓。 |
| N17 | “TSPP” → “TEMP” | §II 已改 | **✓** | L193 “TEMP [21]” ✓（arXiv:2512.14256 题名 TEMP）。 |
| N18 | “measured effect” → “modelled effect” | Table I caption 已改 | **部分** | Table I caption L478 “modelled effect” ✓；**但 §V-B L445–447 仍写 “measures … The measurements match the taxonomy exactly”，§V-F L562 也写 “The one real cost measured is activation recomputation”**（都是模型算的，不是实测）。 |

---

## 复核结论（哪些是 ✗ / 部分）

**没有 ✗。** 29 条里 **9 条“部分”**，按重要性：

| 级别 | ID | 未闭合的点（一句话） |
|---|---|---|
| 高 | **B2 / M1** | §II “Gap” L210 还写 “validated against a published deployment”；按你们 B2 自己的通过标准（“无 validated against deployment”）这条没达标。这是 R2 里最该先改的一句。 |
| 中 | **M8** | [2] 作者仍是 “A. Abts et al.”（应为 S. Singh）、仍缺页码；回应里说已改，但快照没落地。 |
| 中 | **M7** | [24] 从未被引用（首次出现序列 1..23,25）。 |
| 中 | **N9** | 通信公式的因子 4 与 `/tp` 仍没有解释。 |
| 低 | **N8** | Table IV H2 的 “1.60×” 与脚注定义的 ceiling ratio（1.78×）不符；H8 “Yes” 无证据。 |
| 低 | **N11** | §VI-C (i) 还写 “weights alone require 16P”。 |
| 低 | **N14** | Abstract 仍写 “on-chip memory”（H100 的 80 GB 是 HBM）。 |
| 低 | **N18** | §V-B / §V-F 仍用 “measures / measured”。 |

**修复质量总体**：R1 的 2 个 Blocker、M2–M6、M9 都真正修了；M2/M4/M9 的数字我复算能对上；20/20 实验在新版本下能跑通。剩下的 9 条除 B2 外都是“一字/一句”级别的收尾。
