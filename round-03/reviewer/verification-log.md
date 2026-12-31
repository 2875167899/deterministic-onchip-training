# Round 3 复核/复算日志（终审）

- **审阅快照**：`56c4221`（从 GitHub codeload 取 zip；`paper/paper.tex` 1266 行；`paper/paper.pdf` 12 页）
- **环境**：Windows；Python 3.10.1、numpy 2.2.6、matplotlib 3.10.9；无 `pdflatex`、`pdffonts`、`git`；无 torch/CUDA。PDF 字体/文本用 pypdf 7.4.2 检查（本地 `pylib`）。
- **复跑方式**：把快照复制到 `verify_r3`，在其中运行；未改 `paper/ model/ experiments/ figures/ docs/`，所有审阅文件只写 `review/round-03/reviewer/`。

## 1. 校验与全部实验

```
python model/validate.py
  V1 · 极限与一致性：512 颗布局 256 种，用不满 512 的 232，超限 0；O=3.7 MB；f=1 G=105.3；ZeRO-1 O=1/4；
  ZeRO-3 W 105.3→26.3 MB；8-bit Adam O=315.9 vs 631.7 MB；→ V1 通过 ✓
  V3 · 逐项手算：O 3.7 / A 256.0 / Buf 1.2 MB → V3 通过 ✓
```

`experiments/exp*.py` 全部 22 个：**exit 0**（exp1, exp11, exp13, exp14, exp15, exp16, exp17, exp18, exp19, exp20, exp21, exp22, exp23, exp25, exp3, exp4, exp5, exp6, exp6b, exp7b, exp8, exp9）。输出摘要：

- `exp23_checks.py`：Table VIII 五行与论文一致；H2 3.10/1.74=1.78×；recomputation 162.1/119.4−1=35.8%；AI proxy=3139 MAC/byte；machine balance=1.55。
- `exp25_continuous_ceiling.py`：Full+Adam 1.74→2.32B；Full+Z3+Adafactor 13.02→19.55B；LoRA+Z3 65.28B。
- `exp6b_termwise.py`：整体相乘 29.0%，按项 7.9%，12/15 精确；三个例外 28.9%/35.9%/53.8%（ZeRO-1+2、1+3、2+3）；嵌套 ZeRO 取强档位后 15/15 精确（与 Appendix E 一致）。
- `exp7b_pareto.py`：1000 feasible / 5 Pareto；10.8%@167.2 ms 与 54.2%@156.7 ms；fivefold ≈7%（167.2/156.7=1.067）。
- `exp20_mfu.py`：5.26×（MFU 1.0）、2.26×（0.43）、2.00×（0.38）；crossover 0.190。
- `exp5_peeling.py`：6.74B 固定 layout (32,8,4), m=488：Full 560 MB 243%，O 56%；+Z1 323 MB 140%（Buf 33%）；+Z2 205 MB 89%（O 39%）；+Z3 165 MB 72%（O 48%）；LoRA 47 MB 21%（A 71%）；+int8 41 MB 18%（A 82%，W 16%）。
- `exp16_budget.py`：0.08B 8%、1.74B 81%、6.74B 235%、65.28B 1030%；6.74B W23/G23/O137/A7/Buf46（% capacity），O 占总额 58%。
- `exp17_taxonomy.py`：LoRA r16 O/G/Buf=0.006；Z3 W/G/O/Buf=0.25；LoRA+Z3 0.001；Z3+Adafactor O=0.083；与 §V-B/Table I 一致。
- `exp18_design_inverse.py`：N=1024 的 6.74B Full+Adam=543.2 MB、Full+Z3=132.1、Z3+Adaf=79.5、LoRA+Z3=14.4、LoRA+Z3+int8=7.8；65.28B Full+Z3=1277.7、LoRA+Z3+int8=69.9（与 Table V 一致）。
- `exp19_compiler_headroom.py`：6.74B Full 无 sharding 即使 A/G/Buf 置零仍不可行（sentinel 1e9）；Full+Z3 在 Buf 倍数 2/1/0 为 612/546/480 chips。论文 §VI-B 的 612/546/480 只对应 **buffer**；Full+Z3 的 Full+Adam 32% 是另一配置（见 issues 中未单列的观察，正文“in contrast”已分开）。
- `exp14_energy.py`：LPU 2.13 pJ/FLOP、H100 TDP 0.71、H100系统 1.26；每步 238.5/79.3/141.7 kJ；1.7–3.0×。
- `exp13_normalization.py`：容量/算力/带宽按每颗/每mm²/每瓦/每美元比值：198.17/3.01、308.87/4.69、34.68/0.53；Table II 的 $/W 5.7 对应 H100 TDP 700 W。
- `exp9_equivalence.py`：两层 ReLU MLP（B=16,D=32,H=64,O=8，seed 0，20 steps）重算前后梯度逐位相等、两次运行逐位相等。
- `exp15_sensitivity.py`：18 行（1 基线 +17 变体）；输出不含 LoRA-rank 与 H'/H 两行（见下）。

## 2. PDF 与引用

- PDF 12 页；页内字体全部 Type1 且嵌入；10 张图均为 Type0/CID，descendant 字体带 FontFile2/FontFile3 嵌入；无 Type3（`pypdf` 检查）。
- 页文本无 `??`、`TODO`、`576`、`1.8%`、`validated against`。
- 正文矩形括号引用首次出现顺序：1,2,…,25 严格升序；25 条 bibitem；[24] 首次 L383，[25] 首次 L972。
- [2] 已为 S. Singh、p.153、DOI；[3]/[11] 页码仍缺（已知）。

## 3. 新问题的关键复算

### 3.1 B3（组合律）

- `exp6b_termwise.py` 的 `pred_term` 是 `Σ base[t]*ratio[a][t]*ratio[b][t]`（同项相乘）。
- §V-B 原文的组合因子：
  - LoRA + ZeRO-3：G/O/Buf ≈0.001 = 0.006 × 0.25；
  - ZeRO-3 + Adafactor：O = 0.083 = 0.25 × 0.333。
- 如果 “same-term = one substitutes the other”，上述组合应接近 0.006/0.25（LoRA+Z3）或 0.25/0.333（Z3+Adafactor），不会是 0.001/0.083。
- 另一个反例：LoRA + Adafactor（都在 O 上）在 §V-E 报 88 MB；LoRA 单独 89 MB。按 term-wise 乘积 O 因子 0.006×0.333≈0.002；按“冗余”应是 LoRA 的 0.006（89 MB），实测 88 MB 支持乘积。
- 15 对：rule 1 的 7.9% 误差；rule 2（仅嵌套 ZeRO 取强档位）后 15/15 exact。Abstract 的 7.9% 是 rule-1 基线，不是完整规则。
- 15 对不含 recomputation/microbatch；A ∝ inflight×a_tok，二者相乘。

### 3.2 M15（4/4/8 下的 O 份额）

- 6.74B Full+Adam 的 min-memory layout (32,8,4) 的项（模型复算）：W 52.6 MB、G 52.6、O 315.9、A 16.8、Buf 105.3；总 543.2 MB ≈235% capacity；O 占比 315.9/543.2=58.2%。
- 按 plain fp32 4/4/8 重新按比例：W×2、G×2、O×8/12、Buf×2（A 不变）：O 份额 32.5%，Buf 32.5%（A 也×2：O 31.7%、Buf 31.7%）；O 不再唯一最大。
- paper.tex §V-A L435–441 没有 “32%” 句；全文 `32%` 出现在 L142（compiler 项）和 L872（A 3%/G10%/Buf20%），均不是 4/4/8 的 O 份额。

### 3.3 M16（65.3B）

- §V-C L514–518：LoRA family 最高 13.02B；LoRA + ZeRO-3 65.28B。
- §V-G L594–597：65.28B with LoRA + ZeRO-3；Table II L696–697 的 65.28B 成本例还带 int8。
- Abstract L29–30、Conclusion L997 只写 “LoRA fine-tuning … 65.3B”，无 “with ZeRO-3”；贡献 3 L129–130 有 with ZeRO-3。

### 3.4 Table III 两行（N37）

- `exp15_sensitivity.py` 的 VARIANTS 只有 18 个（tp_max、link、plane、mem_reads、buf、z3、rs、B、T 等），没有 LoRA-rank 与 H'/H；复跑输出 18 行进表 + 基线，不含这两行。
- 仓库全局搜索 rank/Hp sweep 没有脚本；`resmodel.MODES` 只有 LoRA rank 8/16/32；`chips_needed` 复算 rank 8/16/32 为 88/88/96 chips，无 rank 4。
- README L18 称 experiments 产出 “every figure and table”；L68 称 exp15 → Table III；与现状不符。

## 4. 未复跑/未验证项

- C1 的 20 配置 GPU calibration 未复跑（无 torch/CUDA）；只核对 `tools/gpu_calibration.py` 的 MULTI 有 20 项、`tools/README.md` 记录 1.08–3.16/1.64、论文 Appendix C 一致。
- `pdffonts`/`pdfimages` 不可用；字体用 pypdf 检查；表/图视觉检查依赖 R2 与文本抽取。
- 论文 Appendix B 声称 numpy 2.5.5/matplotlib 3.11.2；本机 2.2.6/3.10.9，数值复跑一致，但无法验证确切版本是否存在。
- `paper.tex` 与 master 的 paper.tex 字面相同（Compare-Object 无差异）；R3 README/recheck 模板在 master 上。
