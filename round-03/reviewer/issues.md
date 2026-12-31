# Round 3 新问题（终审）

- **审阅快照**：`56c4221`
- **编号**：B3、M15–M16、N35–N41（不复用旧号）
- **格式**：位置 → 问题 → 为什么是问题 → 严重度 → 建议 → 作者回应位
- **说明**：本轮以“能不能提交”为准。新问题中 B3 是唯一 Blocker；M15/M16 是必须改的 headline 口径；N 类多为 R2 收尾和可复现性。

---

### [Blocker] B3 · 组合律的核心表述“同项可替代（substitutable）”与自己的模型、Table I、Appendix E 矛盾；7.9% 被写成组合律的误差

- **位置**：Abstract L25–27；Contribution 2 L118–124；§III-E L351–357；§V-E L556–567（尤其 L566–567）；对照 §V-B L474–476、Table I L504/L505、Appendix E L1199–1222、`experiments/exp6b_termwise.py`。
- **问题**：
  1. 论文多处写 “techniques are **substitutable within one budget term**” / “techniques on the same term are **substitutes — once one is used, the other is redundant**”（Abstract、贡献 2、§III-E、§V-E）。但论文自己的组合模型是**同一预算项内把各技术的 per-term 因子相乘**（`pred_term = Σ base[t]·ratio_a[t]·ratio_b[t]`，见 `exp6b_termwise.py`），不是“取一个、另一个冗余”。
  2. §V-B 自己给出的组合因子就是乘积：LoRA + ZeRO-3 的 G/O/Buf 约 **0.001 = 0.006 × 0.25**；ZeRO-3 + Adafactor 的 O 为 **0.083 = 0.25 × 0.333**。若真是“同项可替代/冗余”，O 应为 0.25 或 0.333，G/O/Buf 应为 0.006 或 0.25，不会是 0.001/0.083。
  3. `exp6b_termwise.py` 复跑（15 对）：整体相乘 29.0%，按项乘积 7.9%，12/15 精确；三个例外恰是嵌套 ZeRO（28.9%/35.9%/53.8%），**用“强档位替代”后 15/15 精确**（Appendix E L1214–1218 也这样写）。也就是说，正确的“组合律”是：**不同项相加；同一项内相乘（不是替代）；只有嵌套 ZeRO 档位取强档位替代**。7.9% 只是“不做嵌套 ZeRO 强档位替代”的 naive per-term baseline，不是完整组合律的误差（完整规则下应为 0/15）；Abstract/贡献 2 却把 7.9% 写成组合律的 headline，同时把 “substitutable” 写成定律。
  4. 15 对测试只含 LoRA、ZeRO-1/2/3、Adafactor、int8 六种技术，**不含 recomputation 与 microbatch**；这两者也攻击 A 项，但 A = … × inflight × a_tok，二者是相乘而不是替代（Table I 把它们列为两行）。因此“同项可替代”连“五族/五项”范围内的 A 项也不成立。
- **为什么是问题**：组合律是四条贡献之一，也是 Abstract finding (ii) 的主语。当前 Abstract 陈述的定律既不等于模型的算法，也不等于 15 对实验/Appendix E 的证据；审稿人只要拿 §V-B 的 0.001/0.083 对照就会认为定律自相矛盾。这不是措辞小问题，而是**声称的贡献与证据不一致**。
- **建议**：把组合律改写为可辩护的三条：
  1. **不同预算项之间相加**（这是 29.0% 的 overall-product 模型错的地方）；
  2. **重叠的同一预算项内，per-term 因子相乘**（LoRA+Z3 G/O/Buf 0.001；Z3+Adafactor O 0.083；int8+Z3 W 0.125）；
  3. **只有嵌套 ZeRO 档位按“强档位替代”**（不是所有“同项”技术替代）。
  并把 7.9%/29.0% 标成“naive per-term product / overall product”两种基线，另给完整规则下 15/15 exact；如要继续声称“所有技术/所有项”，需补 recomputation/microbatch 的测试或明确 scope。同步修改 Abstract、贡献 2、§III-E、§V-E 和 README Headline numbers。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Major] M15 · “optimizer state dominates, 58%” 缺少 4/4/8 的 caveat；承诺的 §V-A “~32%” 句子在论文中不存在

- **位置**：Abstract L24–25；§V-A L435–441；§III-A L273–278；Conclusion L991–993；README L75–76；R3 README §B 第 5 条 / `review/round-02/response.md` §6.2。
- **问题**：
  - 58% 的 headline 依赖 **2/2/12 的 ZeRO 式混合精度拆分**。§III-A L273–278 已披露 plain fp32 AdamW 是 4/4/8，但 §V-A 没有写出对应的比例（R3 README 和 R2 response 都声称 §V-A 有 “58% → ~32%” 一句；在 paper.tex 全文 grep `32%` 只会命中 L142/L872，均不是 §V-A）。
  - 我们用模型 6.74B 的最省内存预算（min-memory layout (32,8,4)，m 优化）复算：W 52.6、G 52.6、O 315.9、A 16.8、Buf 105.3 MB，O 占 58%。若改用 fp32 4/4/8（W/G/Buf 按 4B、O 按 8B 相应放大），O 份额约 **32.5%**，Buf 也约 **32.5%**（A 也放大时约 31.7%/31.7%）——**此时 O 不再独占最大项**。“optimizer state dominates” 是有条件的结论。
  - Abstract/Conclusion/README 的 headline 没带这个条件；§III-A 的 4/4/8 提示与 headline 之间缺少桥接。
- **为什么是问题**：Finding (i) 与设计规则 (i)（“optimizer state must be reduced”）都建立在 58% 上；若读者按常见 plain fp32 理解，结论会变成“O 与 buffer 并列”，headline 就不成立。R3 README C5 声称已修的句子也不在文内（记录/正文不一致）。
- **建议**：在 §V-A 补上 promised 的 caveat（建议直接给 4/4/8 下的 O≈32%、与 Buf 并列的数字），并把 Abstract/贡献/结论/README 的 58% 改为 “under the 2/2/12 ZeRO-style convention”；如不愿弱化 “dominates”，至少加 “by convention” 限定。同步修 C5/C9 的记录。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Major] M16 · Abstract/Conclusion 把 65.3B 归给 LoRA，但 LoRA 单独只到 13.02B；65.3B 需要 LoRA + ZeRO-3

- **位置**：Abstract L28–30；Conclusion L995–997；对照 §V-C L514–518（LoRA 13.02B，LoRA+ZeRO-3 65.28B）、§V-G L594–597（…65.28B with LoRA + ZeRO-3）、贡献 3 L129–130（有 “with ZeRO-3”）、Table II L697（65.28B LoRA+Z3+int8 行）。
- **问题**：Abstract 写 “while low-rank adaptation (LoRA) fine-tuning reaches 65.3B”，Conclusion 写 “65.3B for LoRA fine-tuning”，都没有写 **with ZeRO-3**（而贡献 3 和 §V-G 明确写了）。按论文自己的 Table/§V-C，LoRA 单独在 1024 颗下的上限是 13.02B；65.3B 是 LoRA + ZeRO-3（Table II 用 LoRA+ZeRO-3+int8 做成本例）。把 65.3B 归给 LoRA 会高估单独的 LoRA。
- **为什么是问题**：65.3B 是三条 ceiling 中的一条，也是 Abstract 的 headline；贡献 3/§V-G 与 Abstract/Conclusion 不一致。审稿人会把它读成“LoRA 单独就能到 65.3B”，而论文自己的数据反驳它。
- **建议**：Abstract/Conclusion 的 65.3B 改为 “LoRA + ZeRO-3” 或 “LoRA + ZeRO-3 (+ int8)”；检查 Table II/§VI-A 的 65.28B 粒度一致。同步修 C7/C9 的记录。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Minor] N35 · R2 的 N25/N26/N27 文字收尾仍有残留

- **位置**：N25：L871 `LOMO-style`（未展开；另 L167 FSDP、L256 SGD、L193/L201 LLM 未展开）；N26：L365/L420/L871/L957/L964/L1021/L1049 `modelling`、L871 `Modelled`、Fig. 8 caption L626 `optimised`；N27：Table II L684 `$/TFLOP (MFU 43%)` 仍不是 `TFLOPS`，且 “MFU 43%” 只作用于 H100 未在标签写明。
- **问题**：R2 response 声称 N25/N26/N27 已收尾，但仍有上述残留；R3 的预填表要求逐项核 N25–N27。
- **为什么是问题**：属于同一篇稿件的术语/拼写/单位一致性问题，且正是 R2 已答应改的项；读起来会显得收尾不认真。不是实质数据处理错误。
- **建议**：补 LOMO/FSDP/SGD/LLM 首现展开（至少 LOMO）；统一美式拼写（modeling/modeled/optimized）；Table II 改 `$/TFLOPS`（可写 “$/TFLOPS (H100 at 43% MFU)”）。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Minor] N36 · Table I caption 仍未写 layout/dp；其 factor 依赖 dp=4

- **位置**：Table I caption L489；Fig. 2 caption L483 已有 (32,8,4), dp=4；§V-B L470 才是 prose 里给出固定布局；R2 response §2 声称 Table I 与 Fig. 2 caption 都写了。
- **问题**：Table I 的 ZeRO-1/2/3 因子 0.25、组合 0.083 等依赖 dp=4；caption 只写 “at 6.74B (factor relative to baseline)”，表本身不自明。Fig. 2 caption 已正确；Table I 仍是 M10 的剩余口径。
- **为什么是问题**：表格是独立阅读单元；ZERO factor 取决于 dp，不写会造成误读；R2 response 的“Table I caption 已写”与实际不符。
- **建议**：Table I caption 补 “(1024 chips, layout (32,8,4), dp=4; factors relative to the Full+Adam baseline)”。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Minor] N37 · Table III 的 LoRA-rank 与 H'/H 两行没有脚本产出；rank 4 在代码里不存在

- **位置**：Table III L742–743；§V-J L712–714；`experiments/exp15_sensitivity.py`（VARIANTS 无 rank/H' 行）；`model/resmodel.py` L31–44（仅 lora8/lora16/lora32，没有 rank 4）；README L18 “experiments/ scripts that produce every figure and table”，L68 说 `exp15_sensitivity.py` → Table III。
- **问题**：复跑 `exp15_sensitivity.py` 的输出没有 “LoRA rank 4–32” 与 “H'/H 2.0–4.0（54.2–86.4B）” 两行；仓库内没有任何脚本扫 rank 或 H'/H；`run_all.sh` 也不会生成。rank 4 无对应 mode。Table III 中这两行的 88–96 / 54.2–86.4B 无法由 artifact 复现；README 的“every figure and table”不成立。附：LoRA rank 8/16/32 用 `chips_needed` 得 88/88/96，range 写作 4–32 也超出代码支持。
- **为什么是问题**：可复现性是本论文的承诺；R2 N31 刚修过类似问题（Table VIII/H 比/36%/AI），这两行是同一类残留。数值结论本身不关键，但读者按 `run_all.sh` 无法重跑 Table III 全表。
- **建议**：加一个小的 `exp15b`（用 `modelcfg.lora_fraction(c,r)` 扫 r=4/8/16/32，H'/H 用 Hp 扫描）并纳入 run_all；或删掉/注明这两行为非脚本手算。顺手把 range 改成代码支持的 8–32（或补 rank 4 mode），README 的“every table”加例外。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Minor] N38 · README 的旧口径（“internal consistency tests only”；“all C-level choices are swept in Table III”）

- **位置**：README L85、L90；对照 Abstract L22–23 / Appendix C L1120–1174 / README L91–92。
- **问题**：加入单卡 calibration 之后，README L85 仍写 “checked by internal consistency tests only”，与 Abstract/Appendix C/README 自己的 L91–92 冲突；L90 说 “all C-level choices are swept in Table III”，但 Table III 不含 H100 MFU（在 §V-I 单独扫），也不含 N37 中未脚本化的 rank/H'/H 两行的可复现内容。
- **为什么是问题**：README/artifact 与论文口径不一致，正是 R2 N22 要清理的旧口径；读者按 README 会以为论文只做 internal checks。属文档层面的不诚实/不一致（论文本身已写 calibration）。
- **建议**：README 改为 “internal consistency tests + a single-GPU calibration of constants (not external validation)”；“all C-level choices”改为“the swept C-level choices”，或把 MFU/rank/H' 的扫描完整纳入 Table III/脚本。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Minor] N39 · Fig. 9 的纵轴使用未定义的 “LPU”，正文只用 TSP-class/accelerator

- **位置**：`figures/fig09_mfu.pdf` 的 y 轴文字（`experiments/exp20_mfu.py` 的 ylabel）；正文 L386/L403/L675 等均用 TSP-class/accelerator，全文没有 LPU 定义。
- **问题**：Fig. 9 是步时对比的核心图；读者看到 “LPU step time / H100 step time” 不知道 LPU 指什么（且与 TSP 的关系未定义）。可能是早期名词残留。
- **为什么是问题**：属于图的自明性/术语一致性问题；R2 N34 已经清理过图面细节，这里还有一处未定义缩写。不是数据错误。
- **建议**：把 y 轴改为 “accelerator (TSP-class) step time / H100 step time”，或在 §I/§V 定义 LPU=TSP-class；重生成 Fig. 9。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Minor] N40 · §V-H 的 “at equal price … 8 GB” 表述不对；per-watt / `$/W` 的功率口径混用

- **位置**：§V-H L637–638、L644–653（尤其 L650–651）；Table VI L1040；§IV L391（TSP 400 W **system-level**）、L395（H100 700 W **TDP**）；§V-I L660–662 又用 H100 1250 W system-level；Table II L685。
- **问题**：
  1. L650–651：“closing [the 34.7× memory-per-dollar gap] at equal price would require about 8 GB of SRAM per chip (35× the 220 MiB)”。8 GB = 80 GB / (10× price ratio) = 34.7× 220 MiB，即在**假设的 10× 价格比**下用现有 TSP 价格、把容量补到 8 GB 才能让 memory-per-dollar 相等；如果是“equal chip price”（H100 与 TSP 同价），8 GB 远远不够（需要约 80 GB）。措辞应改成 “at the assumed price ratio” 或 “at equal memory per dollar”。
  2. per-watt / `$/W` 句子（L637–638）用 TSP **400 W system-level** 对 H100 **700 W TDP**；如果像 §V-I 那样把 H100 也换到 1250 W system-level，H100 的 per-watt compute 优势会从 3.0× 降到约 1.7×，capacity/watt 从 198× 降到约 111×，$/W 从 5.7× 降到约 3.2×（price-break-even 1.75× 的句子也要跟着改）。至少应在 per-watt 句子/表注写明 “H100 at TDP”，或同时给两种口径。
- **为什么是问题**：两处都是成本/功率论证的可比性问题；数字在各自假设下算得对，但读者会以为是在同一功率口径下比较。属 wording/basis，不影响定价主结论/内存主结论，但会被审稿人追问。
- **建议**：改 “at equal price” 为 “at the assumed price ratio”；per-watt/`$/W` 行标注 H100 的 700 W TDP（并在正文给 1250 W 替代口径/结论），或统一改用 system-level；R2 response 里的 1.75× 亦相应标注。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Minor] N41 · Appendix C 的 “Optimizer B/param (fp32) 16.00” 行标签应为 “Total B/param”

- **位置**：Appendix C 表 L1136–1137；正文 L1144–1148；`tools/gpu_calibration.py` 的 `per_param` 打印的是 weights+grads+optimizer total。
- **问题**：表行写 “Optimizer B/param (fp32) 16.00 / 16P”，但 16.00 实际是 **W+G+O 的总和**（4+4+8）；optimizer 单独是 8.00 B/param（2/2/12 约定下模型 optimizer 为 12）。下一行 “W / G / O, fp32 4/4/8” 已给出 8；文本也说 “The per-parameter total is 16.00 B/param”。行标签会误导读表。
- **为什么是问题**：这是 calibration 的关键表；读者可能把 16.00 当成 optimizer 状态，与 4/4/8 的 8 冲突。文本虽纠正，但表格应自明。
- **建议**：行名改 “Total B/param (fp32)”；如需要，另起一行 “Optimizer states, fp32” = 8.00（model 12P/8P 说明按表头约定）。同时保持“16P total supported by measurement, breakdown is convention”的措辞。
- **作者回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：
