# R3 复核表（终审，待填）

- **审阅快照**：`56c4221`
- **审阅对象**：`paper/paper.tex`、`paper/paper.pdf`、`model/`、`experiments/`、`figures/`、`tools/`、`docs/`
- **填写方式**：每行填 **✓ / 部分 / ✗**，在“证据”列写文件+行号/命令/数字；如仍有问题，到 `issues.md` 新建编号（从 M15 / N35 续）。
- 不要求重开已决定事项（576、无 TSP 真机、页数不限等）。

## A. R1 中 R2 时仍是“部分”的 9 条（请确认是否已闭合）

| ID | 我们声称已修 | 请核（通过标准） | 结果 | 证据 |
|---|---|---|---|---|
| B2 | 删 576/1.8% 验证口径；§III-F 改 Internal checks；§II “validated against a published deployment” 改为 “checked by internal consistency tests” | 全文无 `576` / `1.8%` / “validated against” | | |
| M1 | 摘要/贡献/§III-F/§IV/Limitations/结论统一为 internal only；§II 不再矛盾 | 读这几处，口径一致 | | |
| M7 | [24] 在 §VII Coverage 引用（decoder-only Transformers [24]） | 正文首次出现 1..25 升序 | | |
| M8 | [2] 作者改为 **S. Singh**，补 p.153、DOI 10.1145/3490422.3510453 | 查 `\bibitem{ref2}`；另 [3][11] 页码仍缺（已知） | | |
| N8 | Table IV：H2→`No (1.78×)`，H8→`Not tested`；脚注说明 H1 的 Partial 与 launch 未建模 | 查 Table IV 与脚注 | | |
| N9 | §III-C 解释 TP 式的因子 4（all-reduce 两方向 × 前/后向）与 `1/tp` | 读公式后的句子 | | |
| N11 | §VI-C (i) “weights alone” → “per-chip training state alone (16P for Adam)” | 两处均已改（§V-G 与 §VI-C） | | |
| N14 | 摘要 “on-chip memory” → “memory” | 查 Abstract | | |
| N18 | §V-B “measures/measurements” → “reports / modelled ratios”；§V-F “measured” → “modelled” | 查这两处 | | |

## B. R2 的 21 条（M10–M14、N19–N34）

| ID | 我们声称已修 | 请核 | 结果 | 证据 |
|---|---|---|---|---|
| M10 | §V-B 五条 bullet 改为当前布局 (32,8,4), dp=4 的因子：0.25；LoRA+ZeRO-3 W 0.25/G,O,Buf≈0.001；ZeRO-3+Adafactor O 0.083；caption 写明布局 | 与 Table I / Fig.2 对照 | | |
| M11 | Fig.9 crossover 改模型计算 0.190；横轴 0.05–1.0；legend/label 更新 | 查 fig09 / exp20 | | |
| M12 | `best()` 与 `exp7b` 扫到 976；§V-F/Fig.5：1000 feasible / 5 Pareto / 10.8%@167.2 ms / fivefold≈7% | 查数字与脚本 | | |
| M13 | 所有绘图脚本 `pdf.fonttype=42`；10 图重生；paper.pdf 无 Type 3 | 跑 pdffonts | | |
| M14 | Table II “$/TFLOPS FP16” 行 H100/TSP = 1.90 | 查表 | | |
| N19 | [24] 已引用（同 M7） | | | |
| N20 | §III-A `stages·tp·dp ≤ N`（$N_u$） | 查公式句 | | |
| N21 | 同 N11 | | | |
| N22 | README 旧口径清理；docs 加历史说明 | 查 README/docs | | |
| N23 | §IV “Fig. 10 is computed over N (Fig. 1 is one N=1024 slice)”；§V-L N_min（Figs. 6 and 8） | 查两处 | | |
| N24 | Table IV H2/H8（同 N8） | | | |
| N25 | 缩写首现展开：DRAM/SRAM/LoRA/MFU/HBM3/MLP/LOMO/TP-PP-DP | 逐项查 | | |
| N26 | 美式拼写统一（analyzes/parameterized/labeled/modeled/color/optimization/behavior） | grep 英式 | | |
| N27 | 220 MiB=230.7 MB；TFLOP→TFLOPS；est. 定义；409,600 MAC ↔ 188 TFLOPS 换算 | 查 §IV 与 Table VI | | |
| N28 | Table VI “main hardware constants”；Table VII 补 Link bandwidth、Util. threshold 两行 | 对照 Table III | | |
| N29 | 2,740 → 有定义 AI≈3.1×10³ MAC/byte（macs/(B·L·a_tok)）；由 exp23 输出 | 查数字与脚本 | | |
| N30 | 摘要/贡献 3：65.3B 标为 fine-tuning；from-scratch 1.74/13.0B | 查 Abstract/Contribution | | |
| N31 | `experiments/exp23_checks.py`：Table VIII、H2 比 1.78×、recomputation 35.8%、AI 3139 | 跑脚本对数字 | | |
| N32 | Appendix B 写 numpy 2.5.5 / matplotlib 3.11.2；说明字节可能不同 | | | |
| N33 | 硬编码 Section V-K/V-A 改 `\ref`；N→$N_u$；定义 N_min | 查 | | |
| N34 | **Partially accepted**：Fig.2 标签去 Adafac；Fig.5 log y；Fig.6 caption 补轴/T；Fig.10 caption compute-bound；热图 imshow 保留栅格；validate docstring 改 V1/V3 | 查图/图注 | | |

## C. R2 之后额外做的改动（非编号项；请同样严格审）

这些是作者自行增加的，不是审稿人要求的。请检查它们是否**正确、诚实、与正文一致**；若发现问题，请新建 issue（不要用旧号）。

| 项 | 内容 | 请核 | 结果 | 证据 |
|---|---|---|---|---|
| C1 | Appendix C：单 GPU 标定；`tools/gpu_calibration.py` 20 配置，measured/formula 1.08–3.16×，中位 1.64；`tools/combo_check_peft.py` LoRA×ckpt sanity check | 数字与脚本是否一致；是否明确写“calibration，不是 TSP validation” | | |
| C2 | Appendix D：离散网格与连续插值（Full+Adam 2.32B；Full+Z3+Adafactor 19.55B；LoRA+Z3 65.28B） | `exp25_continuous_ceiling.py` 与正文 | | |
| C3 | Appendix E：Proposition 1；term-wise 精确 + 嵌套 ZeRO “强档位替代”；15/15 精确；7.9% 是朴素按项乘积 | 命题假设/证明/数字是否成立 | | |
| C4 | Appendix F：ZeRO Table 1 consistency check（7.5B：120/31.4/16.6/1.88 GB）；明确不是独立测量 | 查数字与措辞 | | |
| C5 | §III-A 16P 是 ZeRO 式混合精度；fp32 AdamW 4/4/8；§V-A 58% 在 4/4/8 下约 32% | 口径是否一致 | | |
| C6 | §V-H 价格敏感性 break-even；§IV batch/FP16/BF16/activation 边界 | 数字、措辞 | | |
| C7 | 摘要/贡献/结论：among the eleven configurations；order-of-magnitude；calibration 措辞 | 是否还有 overclaim | | |
| C8 | `tools/account.py` CLI + README/docs 更新 | 是否能跑通；文档是否一致 | | |
| C9 | `review/round-02/response.md` §6–§12 记录 | 与实际文件是否一致 | | |

## 备注

- 请你**不要只读我们的 response**：以 `paper/paper.tex` / `paper.pdf` 和可运行脚本为准。
- 你可以复跑 `python3 experiments/exp23_checks.py`、`exp25_continuous_ceiling.py`、
  `exp6b_termwise.py`；GPU 脚本需要 torch+CUDA。
- 若发现某条实际没闭合，请直接标 ✗ 并在 `issues.md` 开新号。
