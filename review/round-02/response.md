# Round 2 — 作者回应（Zhao Xingyu, Yao Linxi）

- **审阅快照**：`62f12cf`（R2 评审对象）；本轮修复在其后。
- **回应日期**：2026-12-29
- 审阅文件：`review/round-02/reviewer/`（已从仓库根目录 `round-02/reviewer/` 归位）。
- **总判定**：接受 Minor revision 判断；**R1 复核的 9 条“部分”与本轮 5 条 Major、全部 Minor/Nit 均已处理**。

## 1. R1 复核中 9 条“部分”的收尾

| ID | 修复 |
|---|---|
| B2 / M1 | §II “Gap” 的 “validated against a published deployment” 改为 “checked by internal consistency tests”；全文无验证说 |
| M7 | [24] 在 §VII Coverage 引用（“decoder-only Transformers [24]”）；正文首次出现齐 1..25 |
| M8 | [2] 作者改为 **S. Singh**，补 p.153 与 DOI 10.1145/3490422.3510453 |
| N8 | Table IV：H2 → `No (1.78×)`；H8 → `Not tested`；脚注说明 H1 的 Partial 与 launch 未建模 |
| N9 | §III-C 加一句解释 TP 式中的因子 4（all-reduce 两方向 × 前/后向）与 `1/tp` |
| N11 | §VI-C (i) 改 “per-chip training state alone (16P for Adam)” |
| N14 | 摘要 “on-chip memory” → “memory” |
| N18 | §V-B “measures/measurements” → “reports / modelled ratios”；§V-F “measured” → “modelled” |

## 2. 本轮 Major（M10–M14）— 全部采纳

- **M10**：§V-B 五条 bullet 改成当前固定布局 (32,8,4)/dp=4 的因子（ZeRO 0.25；LoRA+ZeRO-3：W 0.25、G/O/Buf≈0.001；ZeRO-3+Adafactor：O 0.083）；Table I 与 Fig.2 caption 写明 (32,8,4), dp=4。
- **M11**：`exp20_mfu.py` 的 crossover 改为模型计算（`rg(mfu=1).T_step / rl.T_step`），现在画 **0.190**、横轴 0.05–1.0，legend 不再写 0.372。
- **M12**：`best()` 与 `exp7b` 的 m 扫到 **976**（与 §IV/Table VII 一致）。重跑后 §V-F 与 Fig.5 caption 更新为 **1000 feasible / 5 Pareto / 10.8%@167.2 ms / fivefold ≈7%**（54.2%@156.7 ms 的另一端不变）。
- **M13**：所有绘图脚本加 `matplotlib.rcParams['pdf.fonttype']=42`，20 个 exp 重跑，10 张图重生、重编译；`pdffonts paper.pdf` 已无 Type 3（全为内嵌 Type1/CID TrueType）。
- **M14**：Table II “$/TFLOPS FP16” 行 H100/TSP 改为 **1.90**（44.2/23.3）；表头方向与其他行一致。

## 3. Minor / Nit（N19–N34）— 处理摘要

- N19 [24] 已引用（同 M7）；N20 §III-A 改为 `stages·tp·dp ≤ N`（$N_u$）；N21 同 N11。
- N22 README 旧口径清理（fig01…fig10、illustrative 1024、A-at-fixed-layout、decoder model）；`docs/` 加历史说明。
- N23 两处图号修正：§IV “Fig. 10 is computed over N (Fig. 1 is one N=1024 slice)”；§V-L “N_min … (Figs. 6 and 8)”。
- N24 同 N8。
- N25 缩写首现展开：DRAM/SRAM/LoRA/MFU/HBM3/MLP/LOMO/TP-PP-DP。
- N26 统一美式拼写（analyzes, parameterized, labeled, modeled, color, optimization, behavior）。
- N27 加 “220 MiB = 230.7 MB ≈ 231 MB”；TFLOP→TFLOPS；`est.` 定义；409,600 MAC 与 188 TFLOPS 的换算（737 TOPS INT8 / 94e12 MAC/s FP16）。
- N28 Table VI “main hardware constants”；Table VII 补 Link bandwidth、Util. threshold 两行；`Achieved MFU` 保留。
- N29 2,740 改为有定义的可复算量：`macs / (B·L·a_tok) ≈ 3.1×10³ MAC/byte`（vs 机器平衡 1.5），由 `exp23_checks.py` 输出。
- N30 摘要/贡献 3 把 65.3B 标成 **fine-tuning / LoRA**；from-scratch 只 1.74B（full）与 13.0B（ZeRO-3+Adafactor）。
- N31 新增 `experiments/exp23_checks.py`：Table VIII、H2 比 1.78×、recomputation overhead 35.8%、AI 3139 MAC/byte；Appendix B 指明。
- N32 Appendix B 写 numpy 2.5.5 / matplotlib 3.11.2（并说明字节可能不同、数值一致）。
- N33 硬编码 “Section V-K / V-A” 改 `\ref`；`N T_step`→`$N_uT_{\text{step}}$`；定义 `N_min`。
- N34 **部分采纳**：Fig.2 y 标签改 “ZeRO-3+Adafactor”；Fig.5 改 log y 并在 caption 说明；Fig.6 caption 补 x/y/panel 说明；Fig.10 caption 加 “compute-bound”；**热图仍用 imshow（栅格）**——这是 heatmap 的可接受画法，未改 pcolormesh。
  - 另：`validate.py` docstring 改为 “自检 V1/V3”。

## 4. 意义审查（建议）

采纳“离今天的 220 MiB 设备差多少”这句，已加在 §VI-A：
> Relative to today's 220 MiB device … raising 6.74B → 13.02B requires 255.0 MB per chip (only 10% more than 231 MB), 65.28B requires 1.28 GB per chip (5.5×); fine-tuning is already inside today's envelope (65.28B LoRA+ZeRO-3+int8 = 69.9 MB/chip).

## 5. 本轮未改 / 仍缺

- [3] ASAP 2022、[11] MLSys 2023 页码仍缺。
- Fig.2/6 的 imshow 热图为栅格（非矢量），已标注为可接受的例外。
- 没有训练/收敛实验（scope 已写明）。

---

## 6. R2 之后的额外增补（用户决定，不在 R2 编号内）

这些是在 R2 的 M10–M14 / N19–N34 修完之后，针对"零外部验证"的批评额外做的，**不是**审稿人本轮编号意见：

### 6.1 单卡标定（Appendix C / `tools/gpu_calibration.py`）
在 RTX 3060 Laptop（6 GB，torch 2.11.0+cu128）上测：
- fp32 AdamW: weights 4 + grads 4 + optimizer 8 = **16.00 B/param**；
- fp16 AdamW: 2 + 2 + 4 = 8.00 B/param；
- 2 层 Transformer（B=4, T=512, d=256, nhead=4, H'=1024, P=3.68M）：
  saved tensors 86.2 MB（无 ckpt）/ 12.6 MB（有 ckpt）；
  我们的公式 a_tok=20H+6H'+2TN_h → 62.9 MB（1.37×），ckpt 的 2H → 2.1 MB（6×）。
- 把激活项放大 1.37× 或 6×，1024 颗的边界 1.74B/13.02B/65.28B **不变**；优化器份额 58%→57%/50%。

结论：**calibration of formulas，不是 validation of the TSP**。

### 6.2 相关文字
- §III-A 16P：注明 2/2/12 是 ZeRO 式混合精度约定；fp32 AdamW 同为 16 B 但为 4/4/8；§V-A 58% 后注明用 4/4/8 时约 32%。
- §III-A：激活公式是 capacity accounting，不依赖层级，但假设 [11] 的 saved-tensor 形式；FlashAttention/融合 kernel 会改常数。
- §IV：FP16 与 BF16 都是 2-byte；188 TFLOPS 是公开 FP16 峰值。
- §IV：2M token 是较大 batch（Llama-3 报告 16M）；属 C 级并已扫。
- §V-H：价格敏感性（H100 价格减半/翻倍 → 30.6× → 15.3×/61×；峰值每美元 FLOPs 破局 5.26×；43% MFU 破局 2.26×；内存/美元差需 ~8 GB/颗 SRAM 才能追平；每瓦 break-even 1.75×）。
- 引用顺序：因为新引用使 [25] 先于 [24]，已交换文献标签保持首次出现 1..25 升序。

---

## 7. 进一步修订（对“离散配置 / 写作”意见的响应）

- 所有 "largest trainable" 限定为 "**among the eleven configurations**"：Abstract、贡献 2、§V-G、Conclusion、Fig. 3 caption。
- 新增 **Appendix D**：在相邻 11 个配置之间对 $(L,H,H',N_h)$ 做线性插值（每段 101 点），1024 颗下 Full+Adam 1.74B→**2.32B**，Full+ZeRO-3+Adafactor 13.02B→**19.55B**，LoRA+ZeRO-3 顶到网格上界 65.28B；脚本 `experiments/exp25_continuous_ceiling.py`。
- Abstract 加 "Ceilings are order-of-magnitude estimates on this grid"；并把 "internal consistency tests only" 改为 "internal tests and a single-GPU calibration of its constants, not against a deployed run"；摘要 249 词。
- §V-I：5.26× 明确为 peak-to-peak 上界；主比较改为 38–43% MFU 下的 2.26×/2.00×。
- Fig. 4 caption 加 "not the Table V optimum"；Fig. 6 caption 加 T 值（512/2048/8192/32768）与 "shorter sequences fit larger models"。
- 当前 PDF 检查：0 个 "??"、0 undefined refs、0 error、0 overfull。

---

## 8. 计划书执行（WP2 / WP3b；WP1 进行中）

- **WP2**：新增 Appendix E — Proposition 1：项之间独立时，term-wise 组合精确；嵌套 ZeRO 档位（Z1<Z2<Z3）应按“强档位替代”而非相乘。15 对中朴素按项乘积的 3 个误差正是 Z1+Z2 (28.9%)、Z1+Z3 (35.9%)、Z2+Z3 (53.8%)；应用替代规则后 15/15 精确。§IV-E 已加一句指向 Appendix E。
- **WP3b**：`tools/gpu_calibration.py` 扩到 **20 个配置**；measured/formula 比值 1.08–3.16（中位 1.64）；3.16×（以及 6×）下 1024 颗边界 1.74/13.02/65.28B 不变。§III-A、Appendix C、`tools/README.md` 已更新。
- **WP1**：`docs/lit-anchor-table.md` 已建立；已筛 ZeRO/FSDP/Megatron/Llama-3。ZeRO Table 1 的 7.5B 数字（120 / 31.4 / 16.6 / 1.88 GB）被 16P 恒等式精确复现（published consistency check，不是独立测量）；ZeRO Table 2 measured model sizes 与 FSDP 峰值内存图尚需对其配置后才能用于主表。

---

## 9. WP1 继续：published consistency check

- 新增 Appendix F：用 16P 恒等式复现 ZeRO [8] Table 1 的 per-device model-state 数值（7.5B: 120 / 31.4 / 16.6 / 1.88 GB），明确这是 consistency check，不是独立测量。
- 尝试对齐 ZeRO Table 2 的 measured model size（64×V100-32GB、ZeRO-1、6.2B）：我们的模型默认 buffer=2 时只到 3.1B（11 配置网格）；`buf_mult<=0.25` 才能接受到 6.74B。该差距来自 C-level buffer 与 activation/recompute 记账，暂不作为锚点；记录于 `docs/lit-anchor-table.md`。

---

## 10. WP3a 诊断：单卡 LoRA × checkpoint

- 新增 `tools/combo_check.py`（仅诊断，不进正文）：基线 / LoRA / checkpoint / 两者。
- 状态项（W/G/O）符合预期：LoRA 把 G 14.7→0.2、O 29.4→0.3；checkpoint 不动状态；组合状态 = LoRA 状态。
- 峰值显存不加和：ΔLoRA −12.1 MB、Δckpt −41.9 MB，加和预测 −54.0，实测 −42.8，残差 11.2 MB。
- 自写 LoRA 包装使 saved tensors 由 86.2→465.3 MB，不是“只改一项”的干净干预。结论：只能作诊断，不作为正文证据；若要正文需更干净的实现/测量。

---

## 11. WP3a：实验问题，不是论文反例

- WP3a 的 `combo_check.py` 测的是 PyTorch `max_memory_allocated`（含 allocator、autograd saved tensors、临时缓冲），而论文的 15 对组合律是对五类预算项（W/G/O/A/Buf）的 term-wise 预测；两者不是同一对象。
- 状态项（W+G+O）在实验里符合预期（LoRA 去掉 G/O，checkpoint 不动状态，组合状态=LoRA 状态）。不一致出现在“峰值显存”与 saved tensors 上。
- 自写的 LoRA 包装改变了 autograd 图，使 saved tensors 从 86.2→465.3 MB；这不是“只改一项”的干净干预，不能用来检验组合律。
- 因此：**不是论文写错，是实验还没做到位**；论文的 7.9%/15 对是模型内结果，不是实现级验证。已在 §IV-E 与 Appendix E 加了“model-level … implementation-level not claimed”的说明。

---

## 12. WP3a（重做）：peft LoRA × checkpoint

- 用 HuggingFace `peft`（r=8，c_attn/c_proj/c_fc）在两 层 GPT-2（2.30M 参数）上重测，结果稳定：
  - state 35.7→10.0 MB（LoRA 去 G/O），saved 170.6→44.6 MB（ckpt）；
  - peak: baseline 210.0 / LoRA 214.6 / ckpt 129.9 / LoRA+ckpt 128.3 MB；
  - 峰值 delta 加和预测 −75.6 MB，实测 −81.8 MB，残差 −6.2 MB（3% baseline）。
- LoRA 单独使 peak +4.6 MB（适配器 autograd/临时存储掩盖了 state 下降）——属五类项之外的实现开销。
- 已写入 Appendix C 的 “Implementation sanity check”，并注明这是单 GPU sanity check，不是 TSP 验证。
