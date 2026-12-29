# “研究有什么意义”审查（R2）

- **审阅快照**：`62f12cf`（按你消息给的快照）
- **结论：好（有保留）**——§I 现在把 so-what 说清了；§VI-A 的“倒过来算 SRAM”是真能落地的设计目标。最薄弱的是：所有“意义”仍以**模型内部单位**（MB/chip、factor）陈述，没有翻译成“离今天这台 220 MiB 的设备差多少”，所以读者还需自己再算一步。

---

## 1. 论文在哪里回答“意义”？请抄下原句

最直接的一句在 **§I “Why this matters” L98–107**：

> “For an architect or a user the actionable question is not whether such a machine can train ‘in principle’, but which (model, technique, chip count) settings fit and what would have to change otherwise. Our account answers this directly: it gives the feasibility boundary, the per-chip SRAM a target model requires, and the terms a compiler or algorithm must reduce. For this class of device the answers are concrete: optimizer state dominates the budget, the compatible operating point is small models or fine-tuning rather than full-parameter training at scale, and closing that gap requires either more SRAM per dollar or a smaller training state.”

其余落点：
- **四个 contributions（L109–144）**：① 多资源账本 ② 技术分类 + 组合律 ③ **training boundary**（1.74B / 13.0B / 65.3B 与 “absolute ceiling”）④ cost-normalized + **设计含义**（invert → per-chip SRAM；compiler 上界 32%）。
- **§VI（L790–903）**：A. 倒推每芯片 SRAM（Table V，直接给设计目标）；B. compiler 能回收多少（32%；612→480）；C. **四条 design rules**（(i) 必须支持 sharding，(ii) 容量靠 SRAM、算力靠 MAC、链路次要，(iii) 编译器换内存↔时间，(iv) 芯片数买延迟不买成本）；D. “what would have to change”（更大 SRAM / 只放状态的 off-chip tier / 算法级缩减，如 Adafactor、8-bit、LoRA）；E. 这一类机器的定位（fine-tuning / 小模型，而非大规模全参数）。
- **§VIII Conclusion L963–972**：同一条线收口（“best read as a design point: efficient in compute and power, capacity-limited, and most useful where the working set is small”）。
- **新增 §V-L + Fig. 10（L763–788）**：把 “chip count buys latency, not cost” 单独讲——这是在回答“那多买芯片换个什么？”。

**评价**：R1 时 so-what 是隐含的；现在 §I 有一段专门回答、§VI 给出可执行的规则、结论收口。**“有没有回答”这一项是明显的加分。**

## 2. 有没有回答“谁在什么决策上用这些结果”？

**部分回答，且是这一轮最大的提升点。** §I L98 点名了两类人：**architect**（架构师）和 **user**（使用者）；而且用的是决策动词：

- architect：给定目标模型/系统规模，**每芯片要多少 SRAM**（Table V：6.74B Full+Z3 @1024 = 132.1 MB、@100 = 1.37 GB；65.28B Full+Z3 @1024 = 1.28 GB）；**要不要支持 sharding**（design rule i）；**链路要不要更激进**（rule ii：不需要，comm 1–5%）；**编译器值不值得做**（§VI-B）。
- user：**哪些 (model, technique, chip count) 组合能跑**（Fig. 3/6/8 + Table VIII）；**能不能全参数训练 vs 要 fine-tune**（§V-G）；**同预算下买什么**（Table II 的 per-dollar）。

不足：写的是 “an architect or a user”，没有把“**哪一类**用户（比如：规划下一代 TSP 的硬件架构师 / 评估是否把某模型迁到 Groq 的训练负责人 / 采购做成本对比的人）在**哪一个具体决策点**（选 SRAM 容量、选互联、选是否支持 ZeRO、选 LoRA 还是全参）上” 分开说。现在的措辞容易停留在“泛泛的架构师/使用者”。

## 3. 它说的是读者能据此做什么，还是只是“我们做了一个模型/算了一些账”？

**总体是前者**，因为 §VI-A 的 “inverting the model” 把“我们算账”翻成了 “你要多少 SRAM”：

> “Instead of asking what fits, we invert the account. Table V reports the minimum per-chip SRAM at which a target model becomes trainable for a given chip count. … These are direct design targets: a device aiming at a model size and a system size immediately knows its required SRAM capacity.”（L797–806）

以及 §VI-C 的规则和 §VI-D 的 “what would have to change”。这几段是“读者能据此做什么”，不是“我们做了模型”。**保留意见**：它给的是“**量表**”（要 132.1 MB/chip 才能…），但没给“**差距**”（今天 220 MiB 的器件离 13.02B/65.28B 差多少、差 10% 还是 5.5×）。没有差距，读者仍然要自己拿 Table V 去相减。

## 4. 有没有 overclaim（暗示已经解决训练 / 已经验证）？

**基本没有；有 4 个需要修的残留**：

1. **§II “Gap” L210** 仍写 “(i) a resource-accounting model **validated against a published deployment**”——和 Abstract L23–24、§III-F L362–364、Limitations L916–918 的 “no external validation” 直接矛盾。这是最该改的一句（recheck B2/M1 未闭合项）。
2. Abstract/Contrib. 3 把 **LoRA 的 65.3B** 与 from-scratch 的 1.74B 放在 “largest trainable model grows … to 65.3B” 一句里；§V-G L588–589 自己已说 “LoRA numbers are fine-tuning numbers and are not comparable with from-scratch”。建议改 “fine-tunable”（N30）。
3. **Table IV H8 “Yes”**（“cost is comm./compute, not launch”）——launch 未建模（Limitations L937–939），不能是 “Yes”（N24）。
4. §V-F “The one real cost **measured** is activation recomputation”（L562）与 Table I 的 “modelled”（N18 残留）——“measured” 是模型算的。

除此之外，措辞相当克制：“This is not a verdict on the architecture”（L882）、“We stress that the LoRA numbers are fine-tuning numbers”（L588）、“our claims are about resource feasibility, not convergence”。**没有暗示已经训练/已经验证。**

## 5. 在“没有外部验证、不主张收敛”的前提下，这个意义还站得住吗？有说服力吗？

**站得住，但要把“意义的类型”说清**。这篇的意义不是 “我们发现能训练” 而是 “**我们给出一张可信的可行性地图**”。它的三个结论属于不同类型：

- **结构性/序数结论**（optimizer state 占大头 ~58%；技术在同一项上可替代、跨项可加；大致的排序与瓶颈）——对 C-level 假设稳健（Table III 的扫参显示主要排序不变），不依赖外部验证；**这是最有说服力的部分**。
- **绝对数值结论**（132.1 MB/chip、612 chips、5.26×…）——条件于 220 MiB、188 TFLOPS、H100 989 TFLOPS、价格 $4,375/$43,750 这些输入；论文已标 A/B/C 并说明价格/功耗是第三方估算、H100 MFU 来自单一报告。**读者应把它当作“在这个口径下”的设计目标，而不是硬件承诺**。论文说了这一点（Limitations L924–930）。
- **不依赖收敛**：它只主张资源可行性（不主张能收敛/精度），所以 “没有训练实验” 不是漏洞，而是 scope。

所以我认为**在没有外部验证的前提下，意义成立**：对架构师是“SRAM/互联/编译器/分片该往哪投”，对使用者是“这个器件能跑多大规模、要 fine-tune 还是全参”。Framing（§I “Why this matters”）把这一点说出来了。**但它仍是一个“条件性”意义**；说服力取决于读者接不接受 “A/B/C 假设 + 灵敏度” 这套审计，而不是“实测”。

## 6. 打分 + 最薄弱的一环 + 一处具体改法

**打分：好**（8/10）。理由：§I 明确回答了“为什么重要/为了什么决策”，§VI 给出可执行的 design rules 与 per-chip SRAM 目标，结论收口；声称保持诚实。**比 R1 明显改善**（R1 时 so-what 只有一句贡献）。

**最薄弱的一环**：**“意义”停留在模型内部单位，没换算成“离今天这台 220 MiB 设备差多少”**——读者拿到 132.1 MB / 1.28 GB / 69.9 MB 这些数，还要自己去减 220 MiB。对“architect 要做什么决策”这个问题，最有用的恰恰是这个差：**加 10% SRAM 能把（1024 颗下）full-parameter ceiling 从 6.74B 翻到 13.02B；65.28B 要 1.28 GB/chip（今天的 5.5×）；而 fine-tuning 已经在今天的信封里。** 这一句会直接决定“下一代要不要做 255 MB 的 SRAM”。

**具体改法（加在 §VI-A 末尾 “These are direct design targets…” 之后，或 §VI-A 第一段）**：

> “Relative to today's 220 MiB device, the 1024-chip full-parameter ceiling with ZeRO-3 is 6.74B; raising it to 13.02B requires 255 MB per chip, only **10% more** than the current 231 MB, and 65.28B requires 1.28 GB per chip (**5.5×**). Fine-tuning is already inside today's envelope: 65.28B with LoRA + ZeRO-3 + int8 needs 69.9 MB per chip.”

（数字都来自 Table V：13.02B Full+Z3 @1024 = 255.0 MB；65.28B Full+Z3 @1024 = 1277.7 MB；65.28B LoRA+Z3+int8 @1024 = 69.9 MB；今天 220 MiB = 230.7 MB。**只加这一句**，就把 “so what” 从“我们算了一本账”推进到“你下一代 SRAM 做 255 MB 的话，能多训近一倍大的全参数模型”。）

**第二处可选**：在 §I “Why this matters” 里把 “an architect or a user” 拆成两个具体人（the SRAM/module architect who must size the next part；the training lead who must choose full-parameter vs LoRA），各给一个本节的落点（§VI-A / §V-G）。这会让“谁/什么决策”从两个名词变成一个场景。
