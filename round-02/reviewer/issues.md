# Round 2 新问题（R2 审阅者）

- **审阅快照**：`62f12cf`（按你消息给的快照；该 commit 内 README 顶部仍写 `b3cccaa`）
- 格式同 R1：位置 → 问题 → 为什么是问题 → 严重度 → 建议（+ 你们的回应位）
- 新编号：`M10…` / `N19…`（不复用 R1 的号）
- 严重度：Blocker / Major / Minor / Nit
- 范围：这一轮集中在 **Part B 成稿质量**（数字一致、图表、格式、文献、可复现）与 Part D “意义”。总览见 `summary.md`，R1 复核见 `recheck.md`，复算详见 `verification-log.md`。

**新问题统计：Blocker 0 · Major 5（M10–M14）· Minor 13（N19–N32）· Nit 3（N31/N33/N34 中标注）**

> 注：下面的行号都是 `paper/paper.tex`（1095 行）的行号；证据命令/输出见 `verification-log.md`。

---

### [Major] M10 · §V-B 的五条“技术效果”bullet 与 Table I / Fig. 2 的数字对不上（还是旧 dp=2 的数）

- **位置**：`paper.tex` **L451–466**（§V-B 的五条 bullet：L460–465）；对照 **Table I L476–498**、**Fig. 2 caption L472**；数据源 `experiments/exp17_taxonomy.py` L15–23 与 `model/resmodel.py` L126–128。
- **问题**：在当前的固定布局 (32,8,4) 下 `dp=4`，实测（`exp17` 输出，`verification-log.md` §4.2）：
  - ZeRO-1：O **0.25**；ZeRO-2：G/O/Buf **0.25**；ZeRO-3：W/G/O/Buf **0.25**（Table I 正是 0.25）
  - LoRA+ZeRO-3：W **0.25**，G/O/Buf **0.001**；ZeRO-3+Adafactor：O **0.083**
  - 但 §V-B 的 bullet 写的是 “ZeRO-1 **halves** O; ZeRO-2 **halves** G and O; ZeRO-3 **halves** W, G and O” 和 “LoRA + ZeRO-3 gives W **0.5** and G/O/Buf **0.003**; ZeRO-3 + Adafactor reduces O to **0.167**”。
  - 这些是旧快照 N=576 / (32,8,2)、`dp=2` 时的值；换到 1024/(32,8,4) 后文字没跟着改。
- **为什么是问题**：§V-B 就是“composition law”的证据段；正文（0.5/0.003/0.167）与同一页的 Table I / Fig. 2（0.25/0.001/0.083）直接矛盾——读者无法判断哪个是对的。另外 Fig. 2 caption 只写 “layout fixed” 没写是 (32,8,4)，而 ZeRO 的 factor 依赖 dp，读者不复现不出 0.25。这是“改数字时漏改文字”的典型，必须修。
- **建议**：
  1. bullet 改成 “ZeRO-1 **quarters** O; ZeRO-2 **quarters** G and O; ZeRO-3 **quarters** W, G and O” 并补组合句 “LoRA+ZeRO-3: W 0.25, G/O/Buf ≈0.001; ZeRO-3+Adafactor: O 0.083”；
  2. 在 §V-B 和 Fig. 2 / Table I 的 caption 写明 “1024 chips, layout (32,8,4)（dp=4）”；
  3. 以后把这一段的数字从 `exp17` 输出直接复制，或加一个一致性测试（Table I 的 factor 必须等于 exp17 的矩阵）。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Major] M11 · Fig. 9 的 crossover 标注还是旧值 0.372，与正文/图注的 19.0% 矛盾；真交叉点在 0.19，甚至不在横轴范围内

- **位置**：图 `figures/fig09_mfu.pdf` 的 legend / 红色点线；`paper.tex` **§V-I L639–642**（“crossover is at MFU = 19.0%”）、**Fig. 9 caption L692**（“dotted line: crossover at 19.0%”）；代码 `experiments/exp20_mfu.py` **L36–44**（`xs = np.linspace(0.2, 1.0, 80)`、`ax.axvline(0.372, …, label='crossover 0.372')`）。
- **问题**：图的 legend 明确写 “crossover 0.372”，红色点线画在 0.372；但按新模型（188 TFLOPS，峰值比 5.26×）交叉点是 `1/5.26 = 0.190`，正文自己也是 0.19。且横轴从 0.2 开始，0.19 根本不在图上——图上永远看不到真正的交叉。
- **为什么是问题**：审稿人/读者会同时看到 “0.190” 和 “0.372” 两个数；这是图与正文互相打脸，也让人怀疑 MFU 结论（2.26×/2.00×）是不是同样的旧数据。图的红线本身是“证据”，不能和文字不一致。
- **建议**：`exp20_mfu.py` 里改成从模型算 `xcross = rl['T_step'] / (5.26 * something)` 或直接 `1/(P_H100/P_TSP)`（当前=0.190），`xs = linspace(0.1, 1.0, 120)`，`axvline(xcross, label=f'crossover {xcross:.3f}')`；重画 fig09、重编 paper；如可能把 x 轴范围写进 caption（0.1–1.0）。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Major] M12 · §IV/Table VII 说 m 扫 8–976，但 §V-F 的 Pareto 结果只扫到 488；把 976 加进来数字会变

- **位置**：**§IV L376–377**（“the microbatch count m is enumerated (8–976) for each configuration”）、**Table VII L1014**（Microbatch list 8–976）；**§V-F L558–561 + Fig. 5 caption L572**（850 feasible / 6 Pareto points / 54.2% @156.7 ms → 13.0% @171.0 ms / about 9%）；代码 `experiments/exp7b_pareto.py` L22（`for m in [1,2,4,8,16,32,64,128,256,488]`）、`model/resmodel.py` L188（`best()` 的 `ms=(8,16,32,64,128,256,488)`）。
- **问题**：`exp7b`（以及 `best()`）并没有扫到 976，只到 488。我用同一脚本把 m=976 加进去（m ≤ B/T = 976），结果：
  - feasible **850 → 1000**；Pareto **6 → 5** 点
  - 最省内存端点 **13.0% @171.0 ms → 10.8% @167.2 ms**（(24,8,5), m=976）
  - “fourfold memory reduction costs about 9%” → **fivefold, 约 6.7%**（54.2% @156.7 ms → 10.8% @167.2 ms）
  - 结论方向不变（内存换时间很便宜），但**文中报的数字/点数/倍数都要改**，或者把 §IV 的扫描范围改对。
- **为什么是问题**：方法（§IV）和结果（§V-F）对不上；读者照 §IV 复现会得到 1000/5/10.8%，与论文的 850/6/13.0% 不同。Table VII 又把 “8–976” 列为 C-level 设置，雪上加霜。属于“数字不能由所述方法复现”。
- **建议**（二选一，并在 Table VII/§IV 里统一口径）：
  1. 把 `exp7b`（与 `best()`）的 m 表扩到 976，重跑 Fig. 5 并把 850/6/13.0%/171.0 ms/“9%” 全部更新；或
  2. 明确写 “ceilings (chips_needed) 用 m≤976；Fig. 5 的 Pareto 扫描用 m≤488（因为再大的 m 会让 S 过小、util 掉下去，不改变 Pareto）”，并改 §IV 的 “for each configuration” 为分实验说明。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Major] M13 · 10 张图的字体全部是未嵌入的 **Type 3**（DejaVuSans）；paper.pdf 第 4–8 页带 Type 3 字体（IEEE PDF 检查会拦）

- **位置**：`figures/fig01_budget.pdf … fig10_ncost.pdf`（每张都含 DejaVuSans **/Type3**，无 FontFile）；`paper/paper.pdf` p.4–8（p.4: 1 个，p.5: 5 个，p.6: 1 个，p.7: 4 个，p.8: 7 个 Type3 字体实例）。正文用的是 embedded Type1（Nimbus/CM）——问题只在图。
- **问题**：`pypdf` 逐一扫描：10 张图**全部**使用 `/Type3` 的 DejaVuSans（且没有 TrueType/Type1 的 FontFile）；`paper.pdf` 的 4–8 页因此也带 Type 3。R2 检查表 B1 第一条就是“字体是否全部内嵌、有无 Type 3 / 位图字体”。matplotlib 默认 `pdf.fonttype=3` 就会这样。
- **为什么是问题**：IEEE PDF eXpress 通常直接拒 “Type 3 font”；即使不拒，Type 3 在某些阅读器/打印上会走样。这是**投稿格式上的硬门槛**，不是美观问题；而且改起来只涉及 `rcParams` + 重生成图。
- **建议**：在所有作图脚本（建议加到 `resmodel`/公共 import 处）设 `matplotlib.rcParams['pdf.fonttype'] = 42`（顺手 `ps.fonttype = 42`），重跑 20 个 exp 重新生成 10 张图，重编 paper，最后用 `pdffonts paper/paper.pdf` 确认 **没有任何 Type 3**、且图字与正文都 embedded。顺带：`fig02` 与 `fig06` 还含 `imshow` 位图（见 N34）。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Major] M14 · Table II 的 “$/TFLOP FP16” 行，H100/TSP 比值方向反了（0.53 应为 1.90），与正文 “1.9× more FLOPs” 矛盾

- **位置**：`paper.tex` **Table II L652–658**，尤其 L655：`\$ / TFLOP FP16 & 23.3 & 44.2 & 0.53`；列头 L652 `H100/TSP`；对照 **§V-H L617–618**（“1.9× more FP16 FLOPs”）。
- **问题**：`44.2 / 23.3 = 1.90`（H100 每个 TFLOP 贵 1.9×），但表里写 **0.53** —— 这是 `23.3/44.2`，也是 `exp13` 打印的 “算力 每美元 0.53（H100/LPU of TFLOPS-per-dollar）”。同表其他三行都是 H100/TSP：`547/18964 = 0.03`、`102.9/23.3 = 4.42`、`62.5/10.9 = 5.71`。所以这一行与列头、与正文方向相反。
- **为什么是问题**：B4 检查表明确要求“比较方向没写反——改过很多数字，请重点查”。0.53 会被读成“H100 每 TFLOP 只花 TSP 的 0.53 倍”，正好推翻摘要/§V-H 的核心句 “1.9× more FLOPs per dollar”。表格和正文必须只有一个方向。
- **建议**：把 0.53 改成 **1.90**（保持列头 H100/TSP 与其他行一致），或把列头改成 “TSP/H100” 并全表统一（但那就与 0.03/4.42/5.71 不一致，所以推荐前者）；顺手核对另外三行（0.03/4.42/5.71 都是 H100/TSP，正确）。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

### [Minor] N19 · [24]（LLM survey）在正文从未被引用；首次出现序列是 1..23,25

- **位置**：`paper.tex` L1092（`\bibitem{ref24}`）；正文 `\[24\]` 出现 0 次；实测首次出现：`1,2,…,14,15,…,23,25`（缺 24）。
- **问题**：重排编号后，[24] 沦为“只在参考文献表里出现”的孤条；M7 的通过标准（1..25 升序）因此未达成（见 recheck M7）。
- **为什么是问题**：IEEE 要求每条参考文献都在正文被引用；审稿人/老师会查“引了没用/用了没引”。
- **建议**：在合适处引用它（比如 §I/§II 谈 decoder-only LLM 的参数量/规模时；或 §VII Coverage 谈“dense, decoder-only”时），或删掉它并把编号顺延；改完再跑一次首次出现检查。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N20 · §III-A 仍写 “layout of stages×tp×dp = N chips”，与 §I/§III-E 的 “≤ N” / `N_u` 不一致

- **位置**：`paper.tex` **L240**（“for a layout of stages×tp×dp = N chips and per = stages·tp”）vs **§I L82–83**（“… × data-parallel width ≤ N”）、**§III-E L342–344**（“stages·tp·dp ≤ N”）。
- **问题**：模型允许 `N_u = stages·tp·dp < N`（`layouts()` 对 N 取 floor；`T_compute`/`T_mem` 现在用 `N_u`），但 L240 写成等式，读者会以为所有 N 颗都在用。这其实是 M2 的“N 定义统一”没做完的那一处。
- **为什么是问题**：符号定义是所有公式的底座；等式/不等式打架会让“N_u”的引入显得临时。
- **建议**：改成 “for a layout of stages×tp×dp **≤** N chips ($N_u$ used)”；或直接写 “$N_u=\mathrm{stages}\cdot\mathrm{tp}\cdot\mathrm{dp}\le N$”。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N21 · §VI-C (i) 还写 “per-chip weights alone require 16P/(L tp_max)”

- **位置**：`paper.tex` **L852–853**（“Without it, per-chip weights alone require $16P/(L\,\mathrm{tp}_{\max})$; for 6.74B that is 421 MB”）。
- **问题**：`16P` 是 weights+gradients+optimizer 的**训练状态**；§V-G L583–584 已改成 “training state alone (16P for Adam)”，但 §VI-C 这里还是 “weights alone”。N11 只改了一处。
- **为什么是问题**：同义反复 R1 N11 的原问题；两个小节口径不一致。
- **建议**：改成 “the per-chip training state alone (16P for Adam) requires …”；若要真的说 weights，则应为 $2P/(L\,\mathrm{tp}_{\max})$ ≈ 52.7 MB。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N22 · README 仍有旧口径（reference configuration / O→G→W / fig01…fig09 / “does not train a model”）

- **位置**：`README.md` **L19**（“fig01…fig09”）、**L55**（“at the reference configuration”）、**L56**（“bottleneck migrates O → G → W”）、**L11**（“it does not train a model”）、**L88–89**（fig1_phase…fig9_mfu 的旧名映射）、L82 之后无 Fig. 10 说明；`docs/` 里也还留着 576/174.7B/exp12 的旧记录（工作笔记）。
- **问题**：正文已经 0 次 “reference configuration”、Fig. 4 的结论已变为 “瓶颈是 A（82%）”、新增 Fig. 10；README 的 “Experiment → paper artifact” 表仍按旧结论/旧图号描述。R1 时 reviewer 也把 README 的“reference configuration”当作 0 的检查项（B2 pass 标准）。
- **为什么是问题**：README 是复现入口；自称 “Fig. 4 — peeling the onion (bottleneck migrates O → G → W)” 与论文 Fig. 4/§V-D 直接矛盾。`docs/` 若保留为历史笔记，建议顶部注明“历史/已被 R2 论文取代”。
- **建议**：README：L19 改 fig01…fig10；L55 改 “the illustrative setting (1024 chips)”；L56 改 “(bottleneck ends at A at the fixed layout)”；L11 改 “does not train a decoder model (one tiny MLP sanity check in §V-K)”；加一行 exp22 → Fig. 10（已有）与 Table VIII 的生成方式。docs 顶部加注。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N23 · 两处交叉引用指错图（“Figs. 1 and 6”）

- **位置**：`paper.tex` **§IV L399**（“the model is parameterised by it, and Figs. 1 and 6 are computed over N”）；**§V-L L774**（“the feasibility floor N_min (Figs. 1 and 6)”）。
- **问题**：Fig. 1 是固定 N=1024 的预算分解（caption 自己写 “at one illustrative setting (1024 chips …)”），不是 “over N”；Fig. 6 给的是最小芯片数（不是 N 的扫描）。真正的 N 扫描是 **Fig. 10**；N_min 在 **Fig. 6（phase diagram）与 Fig. 8（min chips vs params）**。所以这两句的图号都不对。
- **为什么是问题**：B1 检查表要求交叉引用准确；错引会让读者翻到不相关的图，也削弱 “Choice of N” 段的论证。
- **建议**：L399 改成 “Fig. 10 is computed over N（Fig. 1 是 N=1024 的一个示例）”；L774 改 “(Figs. 6 and 8)”。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N24 · Table IV：H2 的 “1.60×” 与脚注定义的 ceiling 比（1.78×）不符；H8 “Yes” 无法由模型证明

- **位置**：`paper.tex` **Table IV L744–751**、脚注 **L756–760**；Limitations **L937–939**。
- **问题**：
  - 脚注说 “H2 compares the ceiling with the baseline ceiling”，而 1024 颗下 8-bit Adam 的 ceiling 3.10B vs baseline 1.74B = **1.78×**；表里写 **1.60×**（这是 16P/10P 的**状态大小**比，不是 ceiling）。
  - H8 “cost is comm./compute, not launch → Yes”：模型**没有建 launch**（Limitations 自认 “kernel launch overhead … not modelled explicitly”），所以 H8 最多是 “assumed/not tested”，不能是 “Yes”。
- **为什么是问题**：R1 N8 要求“定义/判定清楚”；脚注给了定义，但数字没按定义；H8 的 “Yes” 是把假设当结果。
- **建议**：H2 改为 “No (1.78× ceiling; 1.60× state ratio)” 或把脚注改成 “H2 compares the state size（16P vs 10P）”；H8 改为 “Not tested / assumed” 或删掉；把 H1 “Partial” 的 “方向” 一词也说清（H1 只有阈值，没有 direction）。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N25 · 缩写首次出现未展开：SRAM / DRAM / HBM / MFU / LoRA / MLP / LOMO / TP/PP/DP

- **位置**：首次出现行：SRAM L33、DRAM L17、HBM L385、MFU L302、LoRA L31、MLP L728、LOMO L837；TP/PP/DP 只作为公式符号出现（§III-C L313–317）。
- **问题**：R2 检查表 B3 要求缩写首次展开（TSP、SRAM、HBM、MFU、TP/PP/DP、ZeRO、LoRA、PEFT、MLP…）。目前只有 TSP、PEFT、MAC、FSDP、NVLink、TEMP 等有展开；上面这些没有（或只在公式里隐含）。
- **为什么是问题**：跨领域读者（系统/体系结构）会卡住；IEEE 也建议首次展开。
- **建议**：首次出现处补：SRAM（static random-access memory）、DRAM、HBM3（high-bandwidth memory）、MFU（model-FLOPs utilization）、LoRA（low-rank adaptation）、MLP（multi-layer perceptron）、LOMO（low-memory optimization）、tensor-parallel/pipeline-parallel/data-parallel（TP/PP/DP）；摘要里可以保留常见缩写，正文补就行。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N26 · 英式/美式拼写混存（建议统一到美式）

- **位置**（英式 → 美式）：`analyses` L164、L181 → **analyzes**；`parameterised` L399 → **parameterized**；`labelled` L406、L924 → **labeled**；`modelled` L478、L837、L938 → **modeled**；`colour` L595 → **color**；`optimisation` L909 → **optimization**；`behaviour` L937 → **behavior**。
- **为什么是问题**：R2 检查表 B3 明确要“英式/美式拼写统一”。全文多数已是美式（optimizer ×24、center ×18、normalization、artifact、utilization），只散落 9 处英式，读起来像混写。
- **建议**：统一美式（改上面 9 处）；顺手把 `analyses` 的动词用法改成 `analyzes`；可加一个 pre-commit 的 grep 列表。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N27 · 单位/术语小账：220 MiB 与 231 MB 未对账；“TFLOP” vs “TFLOPS”；“est.” 未定义；409,600 MACs 与 188 TFLOPS 的换算

- **位置**：
  - 220 MiB（L49/380/407/993）vs “231 MB”（Fig. 1 y 轴、Fig. 4/5 caption、§V-G L585 “231 MB”）：全文没有一处写 220 MiB = **230.7 MB ≈ 231 MB**（B4 检查表点名要查）。
  - Table II L655 “$/TFLOP” vs 正文 “TFLOPS”。
  - Table VI L997/999 的 “est.” 不在附录 A L978–980 的 (A)/(B)/(C) 图例里（“est.” 是什么级别？）。
  - §IV L380–382 同时写 “409,600 MAC units at 900 MHz” 与 “750 TOPS INT8 and 188 TFLOPS FP16”；模型用的是 94·10¹² MAC/s（FP16）。读者会算 409,600×0.9 GHz = 368.6 TMAC/s（INT8 737 TOPS 对得上），而 FP16 只有 188 TFLOPS=94 TMAC/s；建议明说“INT8 阵列 737 TOPS；FP16 吞吐 188 TFLOPS（94·10¹² MAC/s）”——否则 R1 M9 的疑问还会回来。
- **为什么是问题**：B4 检查表专门列了 MiB/MB、术语、数值换算；这些都是“读者一算就卡”的地方。
- **建议**：在 §IV 或 Table VI 脚注加一句 “220 MiB = 230.7 MB ≈ 231 MB”；统一 “TFLOP”/“TFLOPS”；在 Table VI 脚注定义 “est. = third-party system-level estimate (not A/B/C)”；补 409,600→188 的换算句。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N28 · “Table VI lists every constant / the swept ranges are listed in Table VII” 与表内容不符

- **位置**：`paper.tex` **L978**、**L414**、Table VI L984–1002、Table VII L1004–1026；对照 Table III L696–718。
- **问题**：
  - Table VI 没有 `plane_dim=320`（util 的阈值）、也没有 4 links × 320 B（只有合成后的 1.15 TB/s）、409,600 MACs/900 MHz；所以 “every constant used by the model” 说得过满。
  - “the swept ranges are listed in Table VII”：Table III 里扫了 **Link bandwidth**（×0.5/×2）与 **Util. threshold**（160/640）但 Table VII 没列；Table VII 列的 “Achieved MFU (H100)” 又不在 Table III 里；“Microbatch list 8–976” 与 M12 的 488 也不一致。
- **为什么是问题**：附录的 provenance 是这篇“可审计”定位的一部分；两张表的范围不重合，读者没法用一张表对上另一张。
- **建议**：在 Table VI 补 plane_dim/links/MAC 行（或把 “every constant” 改成 “the main hardware constants”）；让 Table VII 的 Sweep 列与 Table III 的行一一对应（把 Link bandwidth、Util. threshold 加进去；Achieved MFU 单列或注明它在 §V-I 报告）；修 M12 的 m 范围。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N29 · §VI-C (ii) 的 “2,740 MAC/byte” 没有定义、也没有脚本产出

- **位置**：`paper.tex` **L858–860**（“The training arithmetic intensity of a 6.74B model at batch 2M is 2,740 MAC/byte against a machine balance of 1.5 MAC/byte on this architecture”）；`experiments/`/`model/` 里 grep 不到 2740（只有 `docs/论文提纲-v1.md` L107 的 “AI 2740 ≫ 平衡点 3”）。
- **问题**：分子/分母是什么没说（是 MACs/字节的什么？权重读？状态？），且工作笔记里平衡点是 3，现在论文写 1.5（按 94e12/55TiB/s = 1.55 ✓，但笔记还没改）。读者复算不出 2740。
- **为什么是问题**：这是设计规则 (ii) 的唯一定量依据（“three orders of magnitude on the compute-bound side”），却不可复现。
- **建议**：给出定义式（例如 AI = macs / (3·P·b_w) 或你们实际用的），在 `experiments/` 加一个小脚本输出 2740 与 1.55；或改成“per-chip compute 与 SRAM 带宽比”（1.55 MAC/byte 可复算）+ 一句定性的 AI 量级；同时更新 docs 的旧平衡点 3。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N30 · 摘要/贡献 3 把 LoRA 的 65.3B 与 from-scratch 的 1.74B 放在 “largest trainable model” 一句话里

- **位置**：Abstract **L29–31**（“the largest trainable model grows from 1.74B with full-parameter Adam to 65.3B with LoRA and ZeRO-3”）；Contrib. 3 **L128–133**；对照 **§V-G L588–589**（“the LoRA numbers are fine-tuning numbers and are not comparable with the from-scratch (full-parameter) numbers”）。
- **问题**：65.3B 是 **fine-tuning** 的上限（需要已有一个 65.3B 预训练基座）；“largest trainable model grows … to 65.3B” 容易被读成“可以从零训练 65.3B”。§V-G 已经明确提醒，但摘要/贡献没带这个词。
- **为什么是问题**：这是全文最容易 overclaim 的一句；R2 D4 也检查“overclaim（暗示已经解决训练）”。改成 “fine-tunable” 不损失任何信息，还更严谨。
- **建议**：Abstract 改 “the largest model that can be **fine-tuned** grows to 65.3B with LoRA and ZeRO-3”；Contrib. 3 把 “at a fixed chip count” 明确成 “at the illustrative 1024-chip setting”，并把 65.3B 标注为 fine-tuning。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N31 · Table VIII、H1–H8 的比值、“36% recomputation”、“2,740” 没有脚本产出；“Every quantity … computed by this model” 与 run_all 的范围

- **位置**：Appendix B **L1056–1058**；`run_all.sh`；Table VIII L1028–1046；Table IV；§V-F L562 的 “36%”。
- **问题**：`run_all.sh` 跑 20 个 exp，但没有任何脚本生成 Table VIII（N=256/512/1024/2048 的 5 条 stack 上限）、Table IV 的 1.60×/1.78×、36%、2740；这些数字虽然能用 `model/` 复算（我手工跑了 Table VIII，见 verification-log §4.7），但不在 run_all 产出里。Appendix B 说 “Every quantity reported in the figures and tables is computed by this model” 严格说是真的（模型能算），但复现者要自己写循环。
- **为什么是问题**：B6 检查表“所有数字可由脚本复现（run_all.sh）”。尤其是新加的 Table VIII，审稿人会想“哪个脚本？”
- **建议**：加一个 `exp23_table8.py`（或扩 `exp4` 打印 N 表），把 Table VIII 打印出来；把 36% 与 2740 各自的计算放进去；Appendix B/README 列出脚本→表的映射。另：Appendix B 只给 Python 版本，建议补 numpy/matplotlib 版本（见 N32）。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Minor] N32 · Appendix B/README 只给 Python 版本，numpy/matplotlib 版本未固定；我们的环境重生成的图与仓库图字节不同

- **位置**：Appendix B L1058（“Python 3.10/3.12 with numpy and matplotlib”）；`requirements.txt`（numpy≥1.24、matplotlib≥3.7）；README L36。
- **问题**：B7 检查表要 “Python/numpy/matplotlib 版本、seed”；现在只有 Python 版本与范围，没有生成图的 numpy/matplotlib 精确版本（图对版本敏感）。我在 3.10.1 + numpy 2.2.6 + matplotlib 3.10.9 重跑：20/20 通过、数值一致，但 10 张图的 PDF 字节与仓库不同（matplotlib 版本/元数据差异）——这不影响数值，但复现者会对不上哈希。
- **为什么是问题**：B7 明列；也影响“图重新生成与 PDF 一致”。
- **建议**：在 Appendix B 或 README 写 “generated with numpy x.y, matplotlib a.b”；`requirements.txt` 给精确/上下界；在 README 说明“图会因 matplotlib 版本字节不同，但数值由 exp 打印”。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Nit] N33 · 个别交叉引用/符号没走 \ref 或没定义：Section V-K、Section V-A、“N T_step” vs “N_u T_step”、N_min

- **位置**：**L910**（“Section V-K” 硬编码）、**L532**（“Section V-A” 硬编码）；**L773**（“with N T_step constant”）vs Fig. 10 caption **L784**（“N_u T_step”）；**N_min** 在 L774/L870 首次出现但没定义（应为 “minimum chip count that fits”）。
- **问题**：硬编码节号重排后会失效；N 与 N_u 在相邻两句混用（exp22 里恰好 N_u=N，但文字上不严谨）；N_min 未定义。
- **为什么是问题**：B4 的符号一致性/N 与 N_u 区分；“改完还闭环吗”。这些不影响结论，但属于成稿细节。
- **建议**：用 `\ref`；把 “N T_step” 改 “N_u T_step”；在 §III-E 或 §V-L 定义 “N_min = the smallest chip count that fits”。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

### [Nit] N34 · 图面细节：Fig. 2/6 是位图热图；Fig. 2 的 “ZeRO-3+Adafac” 截断；Fig. 5 的 y 轴压扁了 6 个 Pareto 点；Fig. 6 caption 未写轴/面板；Fig. 10 caption 未写 “compute-bound”

- **位置**：`fig02_taxonomy.pdf`（2 个 Image 对象：407×467 热图 + 23×467 colorbar）；`fig06_phase.pdf`（5 个 286×184 Image）；`exp17_taxonomy.py` L53 `'ZeRO-3+Adafac'`；`fig05_pareto.pdf`（y 轴 0–4000 ms，Pareto 点都挤在 150–200 ms 的底部）；`paper.tex` Fig. 6 caption L595、Fig. 10 caption L783–786。
- **问题**：① B2 检查表“图是矢量、pdfimages 看有无位图混入”：Fig. 2/6 用了 `imshow`，在 PDF 里是位图（其余图是矢量的）；热图用 imshow 常见、可以接受，但若严格矢量要求可改 `pcolormesh`。② Fig. 2 的 y 标签 “ZeRO-3+Adafac” 是 `exp17` 里的缩写，图里没有解释。③ Fig. 5 的 y 轴到 4000 ms，6 个 Pareto 点（156.7–171.0 ms）几乎贴在底边，看不出“内存-时间前沿”，建议 log y 或 inset。④ Fig. 6 caption 只说“四个序列长度/四种模式/十一个模型”，没写 x=参数、y=mode、panel=T；⑤ Fig. 10 caption 的 “step time falls as 1/N” 应注明 “in the compute-bound regime”。
- **为什么是问题**：B2 的可读性/caption 自明/矢量图；这些是成稿质量的“观感分”。
- **建议**：见上；热图可保留 imshow 但建议 caption 注明 “heatmap raster; other panels vector”，或在正文不提；Fig. 2 标签改 “ZeRO-3+Adafactor”；Fig. 5 用 log y / 小 inset 标出 Pareto 区间（或加一条 y 断轴）；Fig. 6/10 caption 补轴与 regime 说明。
- **我们的回应**：`[ ] 采纳  [ ] 部分  [ ] 不采纳`——理由：

---

## 附：这一轮“通过项”的备注（不单独立项）

- `validate.py` 的 docstring 还写 “三道自检”，现在只有 V1/V3；`§III-F` 写 “three invariants”、`§IV` 写 “two self-checks”，三处口径可统一（Nit 级，不另编号）。
- `§VI-B` 的 “A 3%, G 10%, Buf 20%” 与 §V-A 的 A 7/G 23/Buf 46（占容量）→ 占预算比 3/9.7/19.5%，一致 ✓。
- `H2` 另见 N24；`H8` 另见 N24。
- `[24]` 另见 N19；`[2]` 作者另见 recheck M8（R1 M8 的未闭合项）。
- 我**没有**改动 `paper/ model/ experiments/ figures/ docs/`；只在 `review/round-02/reviewer/` 写文件；所有复算/复跑都在副本 `paper_repo_r2/verify/` 做。
