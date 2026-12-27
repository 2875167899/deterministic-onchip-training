# 审阅意见（逐条）

**审阅对象**：`paper/paper.tex`（999 行）+ `paper/paper.pdf`（10 页）+ `model/` + `experiments/` + `figures/`
**审阅方式**：
1. 通读 `paper/paper.tex` 与 `paper/paper.pdf`（重点核对 Abstract / §III-F / §V / 参考文献）；
2. 用 Python 3.12 复跑 `model/validate.py`（V1/V2/V3 全过）；
3. 用 Python 3.10 复跑整套 `experiments/exp*.py`（先照原样跑一次，报 SyntaxError；把 `modelcfg.py` L40 那个 f-string 换成 3.10 可解析的写法后 **20/20 全跑通**）；
4. 用 `model/` 的接口独立复算：预算分解、各技术天花板、Fig.4/Fig.5 的数字、612/546/480、MFU 比值、70B 的芯片数等；
5. 用 arXiv API 核对 20 条 arXiv 文献的 title / 首作者 / 年份（另 5 条非 arXiv 的用公开书目信息核对）。
**仓库版本**：本次审阅时 `main` 分支的下载快照（未记 commit hash）。
**严重度**：Blocker / Major / Minor / Nit（定义见《审阅说明》§7）。
**说明**：我**没有修改** `paper/`、`model/`、`experiments/`、`figures/`、`docs/` 里的任何文件；所有验证都在一份临时副本里做（见 `review/verification-log.md`）。

---

## Blocker

### [Blocker] B1 · 提交的 PDF 里 Abstract 被 LaTeX 吃掉了三处文字（未转义的 `%`）

- **位置**：`paper/paper.tex` **L24, L26, L28**；`paper/paper.pdf` **p.1 Abstract**
- **问题**：三行里的 `%` 没有转义（写成 `\%`），LaTeX 把 `%` 之后的整行当注释删掉。PDF 的 Abstract 实际渲染为：
  - “...reproduces a published 576-chip inference deployment to **1.8five families** of memory-saving techniques...”（丢了 `%. Sweeping eleven dense model configurations (0.08B–65.3B parameters), `）
  - “...dominates the training memory budget (about **566.74B** model)...”（丢了 `% for a `，本应是 "about 56% for a 6.74B model"）
  - “...term-wise prediction has **7.5model** — and (iii)...”（丢了 `% mean error versus 25.7% for a multiplicative `）
- **为什么是问题**：Abstract 是审稿人最先读的段落；现在它既缺了数字（56% / 7.5% / 25.7% / 1.8%），又出现 "1.8five"、"566.74B"、"7.5model" 这种“坏稿”痕迹。按课程“Academic writing / 格式”维度会直接扣分，也影响第一印象。三处正好都在摘要的关键数字上，不是笔误可以忽略的。
- **建议**：把这三处 `%` 改成 `\%`（`1.8\%`、`56\%`、`7.5\%`、`25.7\%`），重新 `pdflatex` 两次，再用 `pdftotext` / pypdf 抽一遍 Abstract 核对。以后可以加一条 lint：`grep -nP '(?<!\\)%' paper.tex`，除了 `\hypertarget{...}{%` 这种行尾注释，都应当已转义。
- **状态**：`[ ] 采纳  [ ] 不采纳`（留给你们回）

### [Blocker] B2 · “reproduces a published 576-chip inference deployment to 1.8%” 用的不是 70B 模型，这个“验证”站不住

- **位置**：`paper.tex` **§III-F L342–345**（"Groq serves a 70B model with 576 chips … the model predicts 566 chips for the same configuration — a 1.8% discrepancy"）；**Abstract L23–24**；**§I L84–86**；**§IV L376–380**。代码：`model/validate.py` **L48–55**；`model/modelcfg.py` **L24**（最后一行 `(80, 8192, 22016, 64)`）。
- **问题**：
  1. `validate.py` 的 V2 用的是 `modelcfg.configs()[-1]`，即本论文自定的 **65.28B** 配置（L=80, H=8192, H'=22016），计算公式只是 `P*b_w/sram`，输出 "65.3B bf16: 最少 566 颗"（**我复跑确认**）。正文却写成“576 颗用于服务一个 **70B** 模型 … 模型预测 566 颗”。**70B 的 bf16 权重是 140 GB → 607 颗**（与 576 差 **5.4%**）；若按 LLaMA-70B 的 H'=28672（78.37B）算，是 **679 颗（差 17.9%）**。
  2. 你们自己的 `docs/施工方案-v7.0-确定性训练边界.md` L190 写着：“**命名更正**：表里 65.28B 那个架构 H′=22016 是自凑的，**不是 LLaMA-70B**（真值 H′=28672）。”所以 566 这个数不是“对 70B 部署的验证”。
  3. “Groq 用 576 颗服务 70B”这个**部署事实全文没有任何引用**（Abstract、§I、§III-F、§IV 都没有给 source）。
- **为什么是问题**：这是全文**唯一的对外验证**，也是贡献 1 的立身之本。现在口径不一致（自定 65.28B 冒充 70B）、而且用 70B 算出的偏差是 5.4%/17.9% 而不是 1.8%——审稿人一核对就发现“1.8% 是靠挑了一个自定配置凑出来的”。这直接否定“validated against a published deployment”的贡献。
- **建议**：
  1. 给 576 颗/70B 部署补上出处（官方博客/白皮书/第三方测算，均应引用）；
  2. 二选一，并在正文统一：
     - 如实按 70B 报告（**607 颗、5.4%**；或按 LLaMA-70B 形状 679、17.9%）；
     - 或明确改成“以我们自建的 65.28B 配置作为 65B 级代理”并说明为什么可接受（P 数量级接近、H' 比例一致），Abstract 里把 "reproduces a published 576-chip inference deployment to 1.8%" 改成带口径的句子（例如 “its weight-storage term matches a published 576-chip 70B deployment to 1.8% using a 65.28B proxy configuration”）；
  3. 全文统一“70B 部署 / 65.28B 配置”的措辞（§IV 自己也说 “65B-class model, not a specific LLaMA-70B”，前后矛盾）。
- **状态**：`[ ] 采纳  [ ] 不采纳`

---

## Major

### [Major] M1 · 这个“validation”只验证了权重项 W，没有验证五项训练内存模型

- **位置**：`paper.tex` **§III-F L342–350**、`§III-F L345`（"the model predicts 566 chips"）；`model/validate.py` **L48–55**（`need = c['P']*b_w/sram`）。
- **问题**：V2 只算了 `P·b_w / SRAM` 这一项（纯权重），没有算 G / O / A / Buf、没有算布局/分片、没有算 compute/interconnect/energy。论文却写成“the model predicts 566 chips”，读者会以为五项模型整体被外部数据验证过。
- **为什么是问题**：全文贡献 1 是“a resource-accounting model … validated against a published deployment”。现在唯一的外部校验只覆盖 5 项里的 1 项，而且这一项本来只是 `P×2 bytes / 220 MiB` 的换算。写成“the model validates through the deployment”属于把验证范围说得比实际大，属于 **claim 超出证据**。
- **建议**：明确写 “this checks only the weight-storage (W) term; G/O/A/Buf are not validated against published data”；Abstract/§I 的验证句同样限定；可以找第二个公开数据点（例如某个推理部署的片上内存用量/卡数）去校验别的项，或把“validation”改称“calibration of the W term”。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Major] M2 · step time 用 N（芯片总数）而不是实际用到的 `stages·tp·dp`，把“五倍内存换 3% 时间”算错了（约 8%）

- **位置**：`model/resmodel.py` **L85–92**（`dp = N // (stages*tp)`，允许 `stages*tp*dp < N`）、**L152**（`T_compute = macs/(N·…·)`）、**L169**（`T_mem = …/N/…`）；`paper.tex` **§I L79–80**（"N = pipeline stages × tensor-parallel width × data-parallel width"）与 **§III-E L327–330**（`stages·tp·dp ≤ N`）——两处定义互相矛盾。
- **问题**：`layouts()` 明确允许“用不满 N 颗”（`resmodel.py` L81–84 注释），选到 `32×8×2 = 512` 这种布局时，内存按 512 颗算、**算力却仍除以 N=576**（或 1024）。我用 `resmodel` 复算 Fig.5（1.74B LoRA，N=1024）：Pareto 两端点实际是 `(3,8,42)=1008 颗` 和 `(24,8,5)=960 颗`，按 N=1024 得 79.45 / 81.91 ms；**若改成用 `stages·tp·dp`，变成 80.71 / 87.37 ms**。于是正文 L533–534 的 **“a fivefold memory reduction costs about 3% in step time”** 应为 **约 8%**（`(87.37−80.71)/80.71`）。
- **为什么是问题**：这是计算类的建模 bug，直接改一个正文数字（3% → 8%），并会改 Fig.5 的 Pareto 点和“约 3%”这个卖点。同样的偏差也影响任何用到 `best()` 的步时结果（例如 §IV 的 step time、任何按 576 颗跑的 T_step）。
- **建议**：`T_compute`/`T_mem` 里把 `N` 换成 `stages*tp*dp`（或要求布局必须恰好用满 N，把 N 与布局强绑定）；然后重跑 `exp7b`/`exp20`/`exp11` 及所有引用步时的句子；§I 与 §III-E 的 N 定义统一（要么恒等，要么明确写“至多 N 颗”并把未用芯片计入分母的解释写出来）。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Major] M3 · “H100 57 张能训 174.7B” 仓库里的脚本产不出来；“grid extended to 1T”也没有实现

- **位置**：`paper.tex` **§V-H L597–598**（“At equal spend ($2.52 M → 576 chips vs. 57 cards), the largest model … 1.74B on the accelerator and 174.7B on the H100”）；**§IV L359–360**（“For the GPU comparison the grid is extended to 1T parameters”）；代码：`experiments/exp13_normalization.py` **L28–45**（只用 `modelcfg.configs()` 11 档，H100 最大只能到 65.28B，打印“H100 最大(表内) 65.28B”）、`experiments/exp12_gpu_ceiling.py` **L18–29**（用二分 + `chips_needed`，且 N 固定 576，不是 57）。
- **问题**：
  1. `modelcfg.configs()` 只有 11 档（≤65.28B），`exp13` 里 H100 那列打印的 max 就是 **65.28B**，与正文的 **174.7B** 对不上；仓库里**没有任何**脚本生成 174.7。
  2. `resmodel.py` **L202** 自己写着 `chips_needed` “不能用二分：可行性对 N 不单调”，但 `exp12` 恰恰对 `chips_needed` 用了二分（`if n <= 576: lo=mid`）——这在非单调函数上可能给出错误上界。
  3. 我按 `H=8192, H'=22016`（就是 65.28B 的比例）在 57 张 H100 上直接调用 `chips_needed` 搜索：**174.6B 只需要 45 张**（≤57），继续往上可到 **约 220B**（`chips_needed(220.7B)=56`）；所以 174.7B 既不是“最大”，也不像由现有代码得到。
- **为什么是问题**：这是 Table II/§V-H 的对比结论之一（“H100 大 100×”），数字无法复算、且“扩展网格到 1T”在代码里不存在，审稿人会认为数据不可复现。另外如果 `chips_needed` 非单调，`exp12` 的搜索本身就不可靠。
- **建议**：补一份真正扩到 1T 的网格/搜索脚本（或删掉 “grid extended to 1T” 的说法）；把 174.7B 的计算过程写清（配置、H/H'、N=57、公式）；用**枚举**而非二分求最大值（或在注释里证明单调），并把这个“非单调”说明放进 Limitations。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Major] M4 · Fig.4“剥洋葱”每一步都换了布局，跌幅不能全归给技术

- **位置**：`paper.tex` **§V-D L500–506**（"Starting from Full+Adam … replacing the dominant term at each step …"）；**Fig.4 caption L512**（只说 "576 chips, m=488"）；代码 `experiments/exp5_peeling.py` **L20–27**（对每一步取 `mem_total` 最小的 layout）、**L40–46**。
- **问题**：我复跑得到每步的布局：`Full+Adam: 32×8×2（512 颗）` → `+ZeRO-1: 32×8×2` → `+ZeRO-2: 24×8×3（576）` → `+ZeRO-3: 1×1×576` → `+LoRA r16 / +int8: 1×1×576`。**+ZeRO-3 这一步把 tp 从 8 变成 1（并改用 dp=576）**，内存的骤降同时来自“技术改变”和“布局改变”，不能像正文那样只归因于“replacing the dominant term”。此外 `1×1×576` + `m=488` 的阵列利用率极低（S=7.1 token、util=2%），这个点也不适合作为“同一配置下的技术对比”。
- **为什么是问题**：Fig.4 的目的就是展示“卸掉某一项→瓶颈迁移”，把布局也换了属于遗漏的混淆变量，审稿人会直接问“换的到底是技术还是 layout”。结论（最后瓶颈是 frozen W）定性上仍成立，但证据链不干净。
- **建议**：所有步骤固定同一布局（例如都用 `32×8×2` 或都用 `24×8×3`）重算；若坚持每步取最优布局，就在 caption/正文里写明“layout is re-optimised at each step”，并另加一张固定布局的对照；把每一步用到的 layout 放进图/表。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Major] M5 · “bitwise identical”的等价性/可复现证据是一个 toy numpy MLP，论文里没交代

- **位置**：`paper.tex` **§V-K L693–697**（“gradients computed with activation recomputation are bitwise identical … two runs of the same configuration produce bitwise-identical loss trajectories and weights”）；**Limitations L835–840**（“we did not train a model”）；代码 `experiments/exp9_equivalence.py` **L20–43**（`B=16, D=32, H=64, O=8` 两层 ReLU MLP、一个 step、numpy float32）、**L62–88**（20 步、CPU、固定 seed）。
- **问题**：论文把它写成“我们验证了所建模的变换不改变算术”，但实际就是一个 4 层以内的小 MLP 在 CPU numpy 上跑一次/20 步——既不是 Transformer、也不是 GPU/加速器、也没有 describe（实验设置完全没有）。并且 Limitations 说“we did not train a model”，§V-K 又说“loss trajectories and weights”，自相矛盾（实际是训练了一个 toy numpy 模型 20 步）。
- **为什么是问题**：这是“reproducibility / equivalence”这一段的唯一证据，setup 缺失让人无法复现；同时把 toy 结论表述为“the transformations we model do not change arithmetic”属于 overclaim。审稿人会要求：模型是什么、在什么平台、跑了几次、seed、依赖版本。
- **建议**：在 §IV（Experimental Design）或 §V-K 明确写出：实现（numpy 版本/CPU）、模型（两层 MLP 或换成一个小 Transformer 配置）、层数/宽度、步数、随机种子、比较方式（`np.array_equal`）、是否在加速器仿真上验证；并统一 §V-K 与 Limitations 的“train”措辞（e.g. “we did not train a full decoder; the equivalence check uses a 2-layer MLP”）。如果可能，在小 Transformer 上验证一次。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Major] M6 · README 写 “Python ≥ 3.8”，实际代码要 **3.12**；`modelcfg.py` 在 3.10/3.11 直接 SyntaxError

- **位置**：`README.md` **L36**（“Requirements: Python ≥ 3.8, numpy, matplotlib”）；`model/modelcfg.py` **L40**：
  `print(f"{'参数量':>10}{'L':>5}{'H':>6}{"H'":>8}{'N':>4}{'H\'/H':>7}")`
  这里的嵌套双引号（PEP 701 才允许）只在 **Python ≥ 3.12** 能解析。
- **问题**：我在 Python 3.10.1 上 `python model/validate.py` 直接 `SyntaxError: f-string: expecting '}'`，**所有** `exp*.py` 也在 import `modelcfg` 时失败（20/20 失败）。把该行改成 3.10 可解析的 print 之后，20/20 才能跑通（见 verification-log）。另外仓库没有 `requirements.txt`。
- **为什么是问题**：复现者按 README 装 Python 3.8–3.11 会开箱报错；“results reproducible”这一条会被直接质疑。
- **建议**：把该行改成普通 f-string（或 `print("%10s%5s%6s%8s%4s%7s" % (...))`），并把最低版本写成实际验证过的版本（如 “Python ≥ 3.9/3.10/3.12”）；加一个 `requirements.txt`（numpy、matplotlib 及版本）；在 README 写明 `run_all.sh` 需要 bash（Windows 用户用 WSL/Git Bash 或在 PowerShell 里逐个跑）。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Major] M7 · 引文编号没有按出现顺序：`[15]`、`[16]` 排到了 `[17]–[25]` 之后

- **位置**：全文（`paper.tex` 正文），首次出现顺序实测为：
  `1,2,3,4,5,6,7,8,9,10,11,12,13,14,17,18,19,20,21,22,23,24,25,16,15`
  （[17] 在 §II Related Work L147 首次出现；[16] 在 §III-A L251；[15] 在 §IV L374）。
- **问题**：IEEE 要求方括号编号按正文首次引用顺序；现在 [15]/[16] 是“补进来”的，顺序不对。
- **为什么是问题**：课程要求明确写“bracketed numbers in order of appearance”，这也是审稿第一眼会看到的格式点。
- **建议**：最简单是交换编号：把现在 [15]（Llama 3）与 [16]（LLM survey）对调，并把正文对应处（L374 的 [15]、L251 的 [16] 等）全部同步改；更稳妥的是按首次出现重排全部 25 条（或把 [15]/[16] 的引用提前到 §I/§II 里本来就该引的位置）。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Major] M8 · 参考文献格式不满足课程要求的“卷(期)+页码+DOI”；另有个别写法问题

- **位置**：`paper.tex` **L972–998**（thebibliography）；对照 <审阅说明> §4 的引用格式要求。
- **问题**：
  - 大多数会议条目**没有页码**：[1] ISCA 2020、[2] FPGA 2022、[8] SC 2020、[19] ICML 2019、[25] ISPASS 2019 都没有 "pp. x–y"；
  - arXiv 条目基本只有 `arXiv:xxxx`，没有 DOI（可接受，但课程要求的“卷期页、DOI”就缺了；建议统一写成 `arXiv:xxxx.xxxxx` 并给 DOI 或至少给 arXiv 版本/访问日期）；
  - **[13] Graphcore** 只有标题，没有年份、没有 URL（"Introducing 2nd Generation IPU Systems for AI at Scale" 需要补 year + URL）；
  - **[15]** 的作者写成 "Llama 3 Team"，不是 IEEE 要求的“首字母+姓”（官方作者是 Llama Team / AI@Meta；arXiv 条目列出 561 位作者，应写 `L. Team et al.` 或按官方引用）；
  - **[21]** 论文标题写 "...for HPC and deep learning **applications**"，arXiv 原题是 "...**application**"（单数）；且 [21] 有 6 位作者却用了 "et al."（IEEE 一般 ≤6 位要列全，>6 才 et al.）；
  - **[5]/[7]/[17]/[22]/[23]** 等 2025–2026 的 arXiv 条目本身核验为真（见 refs-check），但缺页码/DOI 标注。
- **为什么是问题**：课程硬性要求“IEEE reference format: initials + surname, …, title, venue, volume(issue), pages, year, DOI”；这一条在评分表里单列。当前格式基本是 arXiv 简写，会被认为“没按 IEEE 标准来”。
- **建议**：按 IEEE 参考格式逐条补全（可统一：`A. Author et al., "Title," in Proc. …, vol. x, no. y, pp. a–b, 2020, doi: 10.xxxx.`）；arXiv 条目写 `arXiv:xxxx.xxxxx, 2026`（或加 DOI `10.48550/arXiv.xxxx.xxxxx`）；补 [13] 的年份/URL；修正 [21] 的题名/作者写法；修正 [15] 的作者名。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Major] M9 · 硬件峰值 368 TFLOPS（bf16）与 409,600 MACs@900 MHz 的算术对不上，也与公开规格（188 TFLOPS FP16 / 750 TOPS INT8）矛盾——请核对

- **位置**：`paper.tex` **§III-B L283**（"P_peak is the peak MAC rate (184·10^12 MAC/s for 368 TFLOPS bf16)"）、**§IV L366–368**（"409,600 MAC units at 900 MHz (= 368 TFLOPS bf16; 737 TOPS int8)"）、**Table VI L920**（bf16 compute 368 TFLOPS）；代码 `model/resmodel.py` **L19–23**（`macc=409_600`、`freq=0.9e9`、`mac_per_s=184e12`）。
- **问题**：
  - 409,600 MAC × 0.9 GHz = **368.6 TMAC/s**；若 1 MAC = 2 FLOP，则 bf16 是 **737 TFLOPS**，不是 368 TFLOPS。反过来，若 bf16 峰值为 368 TFLOPS，则 MAC 数应为 204,800（或每 MAC 算 1 FLOP）——文中三个数字（409,600 / 368 TFLOPS / 737 TOPS）不能同时成立。
  - 公开的 GroqChip 规格写的是 **750 TOPS INT8 / 188 TFLOPS FP16 @900 MHz、230 MB SRAM**（ALCF User Guide, <https://docs.alcf.anl.gov/ai-testbed/groq/>）；论文的 “368 TFLOPS bf16” 是它的 **2 倍**。代码里 `mac_per_s=184e12` 对应 368 TFLOPS。
  - 如果真实 bf16 峰值是 188 TFLOPS（94e12 MAC/s），那么所有 `T_compute` 都**低估 2 倍**，由它派生的“加速器快 2.69×”“每美元多 3.7× / 8.7× FLOPs”会全部减半（1.35× / 1.86× / 4.35×）。
- **为什么是问题**：这是全文所有加速器计时/能效/单位成本 FLOPs 结论的输入；一旦是 2× 错，结论方向会变（从“算力有优势”变“接近持平/略差”）。审稿人会去查 [1]/官方规格。
- **建议**：请核对 [1]（TSP 论文）里“409,600 MACs / 368 TFLOPS bf16 / 737 TOPS int8”的原话，并说明 409,600 与 368 的换算口径；若 368 TFLOPS 在 [1] 里确有其事，请给出原文出处（页/表）；若实际是 188 TFLOPS FP16，请改 `mac_per_s=94e12` 并重跑 §V-I、§V-H、Table II 的所有比值。另外 220 MiB 与公开的 230 MB 是一致的（220 MiB = 230.7 MB），可注明。
- **状态**：`[ ] 采纳  [ ] 不采纳`

---

## Minor

### [Minor] N1 · 缺 Index Terms / Keywords

- **位置**：`paper.tex` L15–36 摘要之后；全文没有 `\begin{IEEEkeywords}`。
- **问题**：IEEE 会议格式和课程“Title/Abstract/Keywords”结构都要求关键词；审阅说明 §5-C 也明确问“有没有 Index Terms”。
- **建议**：在 abstract 后加 `\begin{IEEEkeywords} deterministic accelerators, training memory, resource modeling, distributed training, on-chip SRAM \end{IEEEkeywords}`（或等价关键词）。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N2 · Table VII 在正文从未被引用

- **位置**：`paper.tex` L929–951（`\label{tab:c}`，Table VII）；正文搜索 "Table VII" 为 0 次（Table VI 在 L903 有引用）。
- **问题**：审阅清单要求“每张图/表都要有 `Fig. n`/`Table n` 的引用”；Table VII 只在附录标题里出现。
- **建议**：在 §IV 或 §III 提一句“the swept ranges are listed in Table VII”，或与 Table VI 合并。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N3 · “four orders of magnitude”数字不对

- **位置**：`paper.tex` L356–357（"spanning four orders of magnitude, 0.08B to 65.28B"）。
- **问题**：65.28/0.08 = 816 ≈ **2.9 个数量级**，不是 4 个。
- **建议**：改成 "almost three orders of magnitude"（或直接去掉数量级说法）。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N4 · 声称“per-area / per mm²”归一化，但正文没有任何 per-area 结果

- **位置**：`paper.tex` **L123**（"we normalize by cost, per-watt and per-area: per dollar, …"）与 **L376–378**（"Results are reported per chip, per mm², per watt and per dollar"）；但 Table II 只有 `$/GB`、`$/TFLOP`、`$/W`，没有 per-mm² 一行。
- **问题**：说了要报告 per-area，结果没报告（`exp13` 控制台有算 per-mm²，但论文没写）。
- **建议**：要么在 Table II 补一行 per-mm²（capacity/FLOPs per mm² 比值），要么把这两句改成只说 per-dollar/per-watt。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N5 · MFU 修正只压 H100，不压加速器（对比不对称）

- **位置**：`paper.tex` **§V-I L608–612**；`experiments/exp20_mfu.py` L19–24（`h=dict(gpu.GPU_HW); h['mfu']=mfu`；`resmodel.HW` 没有 `mfu`，默认 1.0）；`model/gpu.py` L8（"利用率按 100% 峰值（对 GPU 偏乐观）"）。
- **问题**：“3.7×（用 H100 实测 MFU 变成 8.7×）”是把 H100 乘了 0.43、把加速器留在 100%。如果加速器的实际可达利用率 <100%（论文自己说阵列为 320-wide plane，util=min(1,S/320)），比值会下降。
- **建议**：在正文明确写“we treat the TSP at peak and deflate only the H100”，并给一个 TSP 利用率的敏感性（例如 80%/90%）；Table II 的 "(MFU 43%)" 行也加note说明只是 H100 被 deflate。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N6 · 6.74B Full+Adam 到底是 560 MB 还是 594 MB（243% vs 257%）？文中没说清

- **位置**：`paper.tex` **§V-A L405–407**（"243% at 6.74B … W 23% … O 137%"）与 **§V-D L500**（"594 MB, 257% of capacity"）；**Table V L753**（560.0 MB）；Fig.4 caption（m=488）。
- **问题**：三处数字不同（Fig.1/§V-A 用最优 m/layout 得 242.7%/560MB；§V-D/Fig.4 用 m=488 得 257.3%/594MB；Table V 是最小值 560）。读者会以为有错。
- **建议**：在 §V-A 或 §V-D 加一句 “Fig. 4 uses m=488 (the layout/microbatch fixed in that experiment), whereas §V-A/Table V use the memory-optimal (layout, m)”；Table V caption 注明 “minimised over valid layouts and m”。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N7 · Table VI 的 provenance 把 price/power 标成 (A) 公开规格，但正文说是第三方估算

- **位置**：`paper.tex` **Table VI L914–926**（Power 400/700 W、Price $4,375/$43,750 都标 A）；**§IV L383–390**、**§V-L L852–855**（价格/功率是第三方系统级估算，非官方）；正文 §IV L377–379。
- **问题**：A=public device specification；价格不是 device spec，400W 是 SemiAnalysis 拆解估算。provenance 标注不诚实，与贡献 1 “all assumptions separated into documented levels” 冲突。
- **建议**：把 Power/Price 的 provenance 改为 “C/est.”（并在 Table VI 加 footnote：SemiAnalysis 拆解，经转述，非官方），或把 A 的定义改成 “A: public info including third-party measurements” 并明确说明不确定度。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N8 · Table IV 的假设定义/结果口径不够清楚

- **位置**：`paper.tex` **Table IV L702–721**；正文 §V-K L699–700。
- **问题**：H1 阈值 70% 而实测 56% 却判 “Partial”（为什么是 partial 而非 No？）；H2 “optimizer-state techniques ≥3×” 的“≥3×”指什么（3× memory reduction? 3× ceiling? 3.1B/1.74B=1.78×？结果写 1.60×）；H8 “cost is comm./compute, not launch” 的“launch”全文没定义。
- **建议**：在正文或脚注给出每条假设的量化定义与判定规则（`≥3×` 的基线/口径、Partial 的规则），否则 “pre-registered hypotheses” 的严谨性打折。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N9 · 通信公式里的因子 4、除以 tp、以及未定义的 `tok_rep`

- **位置**：`paper.tex` **§III-C L299–303**：`TP = (L/stages)·4·((tp−1)/tp)·tok_rep·H·2`、`PP = tok_rep·H·2·(stages−1)/tp`；`tok_rep` 在全文只出现在这两行，没有定义（代码里 `tok_rep = B/dp`）。
- **问题**：因子 4（forward/backward × all-reduce send/recv？）与 `/tp` 没有解释；`tok_rep` 未定义 → 读者无法复算 T_comm；而模型说 C-level 假设都扫过，这两个不是。
- **建议**：定义 `tok_rep = B/dp`；解释 4 与 1/tp 的来源；把这两个因子也放进 Table VII 的 C-level 扫值里（或明确它们是从标准 all-reduce 公式推导的 B 级假设）。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N10 · Table I “Microbatch & A (inflight) & up to m×” 的“up to m×”不准确

- **位置**：`paper.tex` **Table I L472**；代码 `resmodel.py` L121（`inflight=min(m,stages)`）。
- **问题**：A 与 `min(m,stages)` 成正比，m 超过 stages 后就不再增长；相对 m=1 的实际缩减上界是 **m/stages**（而且 m<stages 时 A 不降）。写成 “up to m×” 会把级联并行的影响说得过大。
- **建议**：改成 “up to m/`stages`×” 或写 “microbatch only reduces A once m > stages”。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N11 · “per-chip weights alone require 16P/(L tp_max)” 的“weights alone”说法不对

- **位置**：`paper.tex` **§V-G L555–558**、**§VI-C L785–788**。
- **问题**：16P 是 weights+gradients+optimizer 的 **完整训练状态**（16 bytes/param），不是“weights alone”（weights 只有 2P）。6.74B 的 421 MB 也是 16P 除出来的（我核对 16·6.74e9/(32·8)=421.25 MB）。
- **建议**：改成 “the per-chip training state (16P for Adam)”；如果真是“weights alone”，数字应为 2P/(L·tp) ≈ 52.7 MB。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N12 · 图内标题残留内部实验编号 “E1: / E2: …”与 “Peeling the onion” 这类工作名

- **位置**：`figures/fig01_budget.pdf` 的绘图标题（"E1: training memory budget decomposition…"）、`fig02_taxonomy.pdf`（"E2: per-term reduction factor…"）、`fig04_peeling.pdf`（"Peeling the onion: …"）。
- **问题**：这些是脚本里的临时标题（`exp16_budget.py` L48、`exp17_taxonomy.py` 等），作为 camera-ready 图的内部 text 不应出现；审稿人会问 E1/E2 是什么。
- **建议**：删掉绘图内 title（信息放 caption），或改成与论文一致的描述。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N13 · 论文里没有给代码仓库/复现入口

- **位置**：全文（README 有链接，paper 无）。
- **问题**：审阅要求“结果可复现（含环境细节）”，如果 paper 里给一句 “Code and data: <URL>”会更好；现在只有 `paper.tex` 的 appendix B 讲了三道自检，没有仓库链接与依赖版本。
- **建议**：在 §IV 或 Appendix B 加 “The artifact is available at <https://github.com/2875167899/deterministic-onchip-training>”；列出 Python/numpy/matplotlib 版本。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N14 · 用 “$ / GB on-chip memory” 对比 H100 的 80 GB HBM3 不准确

- **位置**：`paper.tex` **Table II L622–624** 与 **§V-H L590–592**（"34.7× less on-chip memory"）；H100 的 80 GB 是 HBM（off-chip），不是 on-chip。
- **问题**：严格说 TSP 是 SRAM（on-chip）、H100 是 HBM（off-chip）；把两者都叫 “on-chip memory” 不严谨。比的是“per-dollar memory capacity（SRAM vs HBM）”，不是芯片内存储。
- **建议**：改成 “$/GB memory (SRAM vs HBM)” 或 “memory capacity per dollar”，并在正文说明 HBM 是 off-chip。数值本身不受影响。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N15 · 激活记忆公式 `20H+6H'+2TN_h` 引用 [16]（LLM 综述）是否确为该文内容，请复核

- **位置**：`paper.tex` **§III-A L249–251**（"without recomputation we use $a_{\mathrm{tok}}=20H+6H'+2TN_h$ ... [16]"）。
- **问题**：该公式（每 token 每层的激活字节）在数值上与 Korthikanti 等 [11] 的 Transformer 激活分析更接近（20H / 6H' / 2T·N_h 的分项很像 [11] 的账），而 [16] 是《A Survey of Large Language Models》，不确定是否给出这个公式（代码注释里写的是“Survey Table 18 第 ⑩ 项”，请确认表号/条目真在 [16] 里）。
- **建议**：把引用改成实际给出该公式的文献（很可能是 [11]）；若确实是 [16]，请给出页码/表号。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N16 · Table I 说 recomputation 让 A “35× smaller”，按模型算是 34.1×

- **位置**：`paper.tex` **Table I L471**；`model/resmodel.py` L95–96 + L137（`2H` vs `20H+6H'+2TN_h`）。
- **问题**：6.74B（H=4096, H'=11008, N=32, T=2048）下 `20H+6H'+2TN_h = 279,040`，`2H = 8,192`，比值 **34.06**（不是 35）。数值不大，但既然要“精确”，建议核对并注明是在哪个配置/是否含 logits 项下算的。
- **建议**：改成 “≈34×” 或给出算式；最好把这一行的数字与 `a_tok` 公式对应起来。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N17 · 正文把 [23] 称为 “TSPP”，该文实际叫 **TEMP**

- **位置**：`paper.tex` **§II L175–180**（"Wafer-scale tensor partitioning (**TSPP** [23]) and chiplet-based LLM training (Hecaton [24])"）；参考文献 **[23] L995**：题名是 "**TEMP**: A Memory Efficient Physical-aware Tensor Partition-Mapping Framework on Wafer-scale Chips"（arXiv:2512.14256，已核）。
- **问题**：被引论文的缩写是 TEMP，不是 TSPP；读者按 TSPP 找不到这篇。
- **建议**：把 “TSPP [23]” 改成 “TEMP [23]”（或引用其全名）。
- **状态**：`[ ] 采纳  [ ] 不采纳`

### [Minor] N18 · Table I 的 “measured effect” 实际是模型算出来的，不是测量

- **位置**：`paper.tex` **Table I L455**（caption: "Technique taxonomy and **measured** effect at 6.74B"），§V-B L422（"Table I … **measures** …"）。
- **问题**：这些 factor 是解析模型算的（`exp17_taxonomy.py` 直接调 `resmode` 的公式），不是硬件/实验测量；用 “measured” 会让人误以为是实测。
- **建议**：改成 “modelled/predicted effect”；全文区分 “modelled” 与 “measured”。
- **状态**：`[ ] 采纳  [ ] 不采纳`

---

## 备注（不单独编号的观察）

- `paper.tex` 的 `\hypertarget{...}{%` 行尾 `%` 是 **有意**的行尾注释，不算 B1 里那种问题。
- Abstract 修好后是 241 词（在 IEEE 的 150–250 区间内，OK）；请修好后复核一次。
- 我用 `pdflatex` 无法在本机编译（无 TeX 环境），上述“PDF 是否缺字”是通过 PDF 文本抽取 + 渲染确认的；建议你们在本机重编译一次再核对。
- `README.md` 的 “figures/ files are named by the paper's figure number” 与 paper 的图号一致（fig01–fig09 对应 Fig.1–9）；但 Fig.4 的 caption 只写 m=488，见 M4。
