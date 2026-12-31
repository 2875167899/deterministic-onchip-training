# R3 复核表（终审，已填）

- **审阅快照**：`56c4221`
- **审阅对象**：`paper/paper.tex`、`paper/paper.pdf`、`model/`、`experiments/`、`figures/`、`tools/`、`docs/`
- **说明**：快照 56c4221 内没有 `review/round-03/`；本表按仓库 `master` 上的 R3 README/预填表逐条填写（`paper/paper.tex` 与 master 内容相同）。R3 的“我们声称已修 / 请核”原样保留，右侧“结果 / 证据”为本轮填写。
- **复跑环境**：Python 3.10.1、numpy 2.2.6、matplotlib 3.10.9（论文 Appendix B 写 2.5.5/3.11.2；本机无法验证这两个确切版本，数值复跑一致；无 torch/CUDA，C1 未复跑）。脚本在 `verify_r3` 副本运行，未改审阅对象。
- **结论**：A 9/9 ✓；B 18 ✓ / 3 部分 / 0 ✗；C 5 ✓ / 4 部分 / 0 ✗。

## A. R1 中 R2 时仍是“部分”的 9 条（请确认是否已闭合）

| ID | 我们声称已修 | 请核（通过标准） | 结果 | 证据 |
|---|---|---|---|---|
| B2 | 删 576/1.8% 验证口径；§III-F 改 Internal checks；§II “validated against a published deployment” 改为 “checked by internal consistency tests” | 全文无 `576` / `1.8%` / “validated against” | **✓** | grep 全文 `576`=0、`1.8%`=0、`validated against`=0；§II L206–213 为 “checked by internal consistency tests”；§III-F L360–370 为 Internal checks；L85–87/L369/L959–961/L988–989 均明说无外部训练部署。L163 的 “validated” 指 TauLang，不是本文模型。 |
| M1 | 摘要/贡献/§III-F/§IV/Limitations/结论统一为 internal only；§II 不再矛盾 | 读这几处，口径一致 | **✓** | Abstract L22–23；贡献 1 L112–117；§III-F L360–370；§IV-E L416–426；Limitations L951–961；Conclusions L988–989 一致：internal consistency tests + single-GPU calibration，not against a deployed run；§II L210 已改。 |
| M7 | [24] 在 §VII Coverage 引用（decoder-only Transformers [24]） | 正文首次出现 1..25 升序 | **✓** | 扫描正文 `[n]` 首次出现：1,2,…,25 严格升序；[24] 首次 L383，[25] 首次 L972；25 个 bibitem 全部被引。 |
| M8 | [2] 作者改为 **S. Singh**，补 p.153、DOI 10.1145/3490422.3510453 | 查 `\bibitem{ref2}`；另 [3][11] 页码仍缺（已知） | **✓** | L1241：S. Singh、Proc. FPGA 2022、p. 153、DOI 一致；[3]/[11] 页码仍缺（R1 已知缺口，非本轮新问题）。 |
| N8 | Table IV：H2→`No (1.78×)`，H8→`Not tested`；脚注说明 H1 的 Partial 与 launch 未建模 | 查 Table IV 与脚注 | **✓** | Table IV L773 H2=`No (1.78×)`；L779 H8=`Not tested`；脚注 L784–789：H1 Partial 因 58%<70%，H8 的 “launch” 指 kernel launch，未建模。 |
| N9 | §III-C 解释 TP 式的因子 4（all-reduce 两方向 × 前/后向）与 `1/tp` | 读公式后的句子 | **✓** | L326：factor 4 = two directions of all-reduce × forward/backward；`1/tp` 因每个 TP rank 只持 1/tp 激活。 |
| N11 | §VI-C (i) “weights alone” → “per-chip training state alone (16P for Adam)” | 两处均已改（§V-G 与 §VI-C） | **✓** | §V-G L600、§VI-C(i) L886–889 均为 “per-chip training state alone (16P for Adam)”；grep `weights alone`=0。 |
| N14 | 摘要 “on-chip memory” → “memory” | 查 Abstract | **✓** | Abstract L31 为 “per-chip static random-access memory (SRAM) targets”；Abstract 无 “on-chip memory”。 |
| N18 | §V-B “measures/measurements” → “reports / modelled ratios”；§V-F “measured” → “modelled” | 查这两处 | **✓** | §V-B L455–456 “reports … modeled ratios”；§V-F L577 “The one real cost modeled…”；这两处不再把模型量写成 measured；其余 “measured” 指 MFU/单卡校准等真实测量。 |

## B. R2 的 21 条（M10–M14、N19–N34）

| ID | 我们声称已修 | 请核 | 结果 | 证据 |
|---|---|---|---|---|
| M10 | §V-B 五条 bullet 改为当前布局 (32,8,4), dp=4 的因子：0.25；LoRA+ZeRO-3 W 0.25/G,O,Buf≈0.001；ZeRO-3+Adafactor O 0.083；caption 写明布局 | 与 Table I / Fig.2 对照 | **✓**（Table I caption 见 N36） | §V-B L459–477 五条 = exp17 输出（ZeRO-1/2/3 0.25、LoRA+Z3 W 0.25/G,O,Buf 0.001、Z3+Adafactor O 0.083）；Fig. 2 caption L483 已写 (32,8,4), dp=4；Table I caption L489 仍未写 layout。 |
| M11 | Fig.9 crossover 改模型计算 0.190；横轴 0.05–1.0；legend/label 更新 | 查 fig09 / exp20 | **✓** | 正文 L666–667、Fig. 9 caption L720 为 19.0%；图文本为 `crossover 0.190`；`exp20_mfu.py` xs=np.linspace(0.05,1.0,120)；复跑 5.26×/2.26×/2.00×。 |
| M12 | `best()` 与 `exp7b` 扫到 976；§V-F/Fig.5：1000 feasible / 5 Pareto / 10.8%@167.2 ms / fivefold≈7% | 查数字与脚本 | **✓** | L381 m 8–976；L573–576 正是 1000/5/10.8@167.2/54.2@156.7/fivefold≈7%；复跑 exp7b 一行不差；`best()` L188 含 976。 |
| M13 | 所有绘图脚本 `pdf.fonttype=42`；10 图重生；paper.pdf 无 Type 3 | 跑 pdffonts | **✓** | pypdf：`paper.pdf` 12 页，页内字体全 Type1 且嵌入，无 Type3；10 图全 Type0/CID，descendant 字体带 FontFile2/3 嵌入；无 pdffonts 可用。 |
| M14 | Table II “$/TFLOPS FP16” 行 H100/TSP = 1.90 | 查表 | **✓** | Table II L683：TSP 23.3 / H100 44.2 / 1.90。 |
| N19 | [24] 已引用（同 M7） | | **✓** | 同 M7。 |
| N20 | §III-A `stages·tp·dp ≤ N`（$N_u$） | 查公式句 | **✓** | §III-A L240、§III-B L303–304 均为 `≤ N` 且用 `N_u`。 |
| N21 | 同 N11 | | **✓** | 同 N11。 |
| N22 | README 旧口径清理；docs 加历史说明 | 查 README/docs | **✓**（新 L85 见 N38） | README 无 576/1.8%；L93 说明旧图名；`docs/README.md` L5 注明旧数字/术语为历史。新增了 calibration 后 README L85 仍写 “internal consistency tests only”，是新残留（N38）。 |
| N23 | §IV “Fig. 10 is computed over N (Fig. 1 is one N=1024 slice)”；§V-L N_min（Figs. 6 and 8） | 查两处 | **✓** | L409、L803 均有；L803 定义 N_min。 |
| N24 | Table IV H2/H8（同 N8） | | **✓** | 同 N8。 |
| N25 | 缩写首现展开：DRAM/SRAM/LoRA/MFU/HBM3/MLP/LOMO/TP-PP-DP | 逐项查 | **部分** | DRAM L17、SRAM L31、LoRA L29、MFU L307、HBM3 L395、MLP L756、TP/PP/DP L315 已展开；但 **LOMO L871 未展开**；另 FSDP L167、SGD L256、LLM L193/L201 未展开 → N35。 |
| N26 | 美式拼写统一（analyzes/parameterized/labeled/modeled/color/optimization/behavior） | grep 英式 | **部分** | L456 “modeled ratios”；仍残留 **modelling** L365/L420/L871/L957/L964/L1021/L1049，**Modelled** L871，Fig. 8 caption **optimised** L626 → N35。 |
| N27 | 220 MiB=230.7 MB；TFLOP→TFLOPS；est. 定义；409,600 MAC ↔ 188 TFLOPS 换算 | 查 §IV 与 Table VI | **部分** | L392 220 MiB≈230.7 MB；Table VI L1024 定义 est.；L387–389 409,600 MAC / 737 TOPS INT8 / 188 TFLOPS（94e12 MAC/s）已写；但 **Table II L684 仍是 `$/TFLOP (MFU 43%)`**（另一行 `$/TFLOPS FP16`），且只降 H100 的 MFU 未在标签写明 → N35（MFU 口径见 N40）。 |
| N28 | Table VI “main hardware constants”；Table VII 补 Link bandwidth、Util. threshold 两行 | 对照 Table III | **✓** | Table VI caption L1029 “main hardware parameters”；Table VII L1066–1067 补 link factor、util threshold；Table III L734–735 有对应行；Achieved MFU L1068 保留。 |
| N29 | 2,740 → 有定义 AI≈3.1×10³ MAC/byte（macs/(B·L·a_tok)）；由 exp23 输出 | 查数字与脚本 | **✓** | §VI-C(ii) L892–896 写 AI≈3.1×10³、machine balance 1.5；exp23 实测 3139/1.55；定义可由该段与 exp23 读出。 |
| N30 | 摘要/贡献 3：65.3B 标为 fine-tuning；from-scratch 1.74/13.0B | 查 Abstract/Contribution | **✓**（with ZeRO-3 见 M16） | Abstract L29 “LoRA fine-tuning”；贡献 3 L128–130 分开 1.74/13.0B；§V-G L605–606 说明 LoRA 不是 from-scratch。Abstract/Conclusion 的 65.3B 漏 with ZeRO-3 → M16。 |
| N31 | `experiments/exp23_checks.py`：Table VIII、H2 比 1.78×、recomputation 35.8%、AI 3139 | 跑脚本对数字 | **✓** | 复跑 exp23：Table VIII 五行；1.78×；35.8%；AI 3139；与 L1075–1091、Table VIII、§VI-C 一致；Appendix B L1105 指向该脚本。 |
| N32 | Appendix B 写 numpy 2.5.5 / matplotlib 3.11.2；说明字节可能不同 | | **✓**（未能本地验版本） | L1104–1105 已写 3.10/3.12、numpy 2.5.5、matplotlib 3.11.2、figure bytes 说明；本机 2.2.6/3.10.9，数值复跑一致，无法验证确切版本是否可得。 |
| N33 | 硬编码 Section V-K/V-A 改 `\ref`；N→$N_u$；定义 N_min | 查 | **✓** | L543、L803 等已用 `\ref`；L240/L303 用 `N_u`；L803 定义 N_min。 |
| N34 | **Partially accepted**：Fig.2 标签去 Adafac；Fig.5 log y；Fig.6 caption 补轴/T；Fig.10 caption compute-bound；热图 imshow 保留栅格；validate docstring 改 V1/V3 | 查图/图注 | **✓**（按已接受例外） | Fig. 2 图内 `ZeRO-3+Adafactor`；Fig. 5 log y；Fig. 6 caption T=512/2048/8192/32768 且 shorter sequences fit larger models；Fig. 10 caption compute-bound；validate docstring “自检 V1/V3”；imshow 位图为已接受例外。 |

## C. R2 后额外改动 C1–C9

| 项 | 内容 | 请核 | 结果 | 证据 |
|---|---|---|---|---|
| C1 | Appendix C 单 GPU 标定；`tools/gpu_calibration.py` 20 配置，1.08–3.16×（中位 1.64）；`combo_check_peft.py` | 数字与脚本一致；明确 calibration 不是 TSP validation | **✓**（未复跑） | Appendix C L1118–1174、Table：16.00 B/param、86.2/62.9 MB（1.37×）、12.6/2.1 MB（6×）、20 配置 1.08–3.16（中位 1.64）；`tools/README.md` L40–42 同；`gpu_calibration.py` MULTI 20 项；L1122–1123 明说 calibration not validation。**Table 行标签问题见 N41。** |
| C2 | Appendix D 离散网格与连续插值（Full+Adam 2.32B；Full+Z3+Adafactor 19.55B；LoRA+Z3 65.28B） | `exp25` 与正文 | **✓** | 复跑 exp25：1.74→2.32、13.02→19.55、65.28；Appendix D L1184–1186 一致。 |
| C3 | Appendix E Proposition 1；term-wise 精确 + 嵌套 ZeRO 强档位替代；15/15 精确；7.9% 是朴素按项乘积 | 命题假设/证明/数字 | **✓**（abstract 口径见 B3） | 复跑 exp6b：29.0/7.9%，12/15，exceptions 28.9/35.9/53.8；嵌套 ZeRO 强档位后 15/15；Appendix E L1199–1222 一致。Abstract 的 “substitutable”/7.9% headline 与这里矛盾 → B3。 |
| C4 | Appendix F ZeRO Table 1 consistency check（7.5B：120/31.4/16.6/1.88 GB）；明确不是独立测量 | 查数字与措辞 | **✓** | 7.5B：120 GB（16P at DP=1）；31.4（2+2+12/64）；16.6（2+14/64）；1.88 GB（16/64）；与 ZeRO Table 1 一致；L1232–1237 写明 consistency check not independent measurement。 |
| C5 | §III-A 16P 是 ZeRO 式混合精度；fp32 AdamW 4/4/8；§V-A 58% 在 4/4/8 下约 32% | 口径是否一致 | **部分** | §III-A L273–278 16P/4/4/8 已写；但 **§V-A L435–441 没有 32% 句子**（全文 32% 只在 L142/L872）；复算 4/4/8 下 O≈32.5%、Buf≈32.5% → M15。 |
| C6 | §V-H 价格敏感性 break-even；§IV batch/FP16/BF16/activation 边界 | 数字、措辞 | **部分** | 价格敏感性 L644–653 已写；§IV L381–384 2M batch、L389–390 FP16/BF16、§III-A L266–271 activation 边界已写。但 L650–651 “at equal price … 8 GB” 是错误措辞（8GB 是假设 10× 价格比下的 memory/dollar 对齐）；per-watt/`$/W` 用 TSP system 400 W 对 H100 TDP 700 W → N40。 |
| C7 | 摘要/贡献/结论：among the eleven configurations；order-of-magnitude；calibration 措辞 | 是否还有 overclaim | **部分** | “among the eleven” 见 Abstract L28、贡献 3 L127–129、§V-G L594、Conclusion L995–997、Fig. 3 caption L527；order-of-magnitude/calibration 已加。**但 65.3B 漏 with ZeRO-3（M16）；“substitutable” 与结果不符（B3）。** |
| C8 | `tools/account.py` CLI + README/docs 更新 | 是否能跑通；文档一致 | **✓** | `--list` 与 `--model 6.74 --chips 1024 --mode lora16_fp16 --shard zero3` 均 exit 0，输出 11 模型与 best layout/terms/binding；README L20/L42、tools/README L90–99 一致。 |
| C9 | `review/round-02/response.md` §6–§12 记录 | 与实际文件一致 | **部分** | §6–§12 大体一致（calibration、Appendix D/E/F、combo_check_peft、引用顺序等）；但 §6.2 声称 §V-A 有 “~32%” 而在 paper 中找不到（M15）；§8 声称 “§IV-E 已加一句指向 Appendix E”，实际只有 §V-E L562 提到。 |
