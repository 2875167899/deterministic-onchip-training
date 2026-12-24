# 文献调研：小容量确定性芯片架构用于训练任务
（调研时间：2026-12；检索：arXiv API + web search）

## 0. 一句话

**没有找到「把 Groq LPU 类（小容量 SRAM、无 DRAM、确定性静态调度）芯片用于训练」的直接研究。**
相关工作分散在四条线上，并且没有一条系统回答"容量边界在哪、哪些优势能迁移"。

---

## 1. 确定性 / 可复现训练（软件路线，GPU）

| 论文 | 年份 | 要点 |
|---|---|---|
| Impacts of floating-point non-associativity on reproducibility (arXiv:2408.05148) | 2024 | 浮点非结合性是训练不可复现的根源 |
| RepDL: Bit-level Reproducible Deep Learning Training and Inference (2510.09180) | 2025 | 开源库，强制正确舍入 + 顺序不变 |
| Deterministic Inference across Tensor Parallel Sizes (2511.17826) | 2025 | 不同 TP size 下的确定性推理 |
| **DASH: Deterministic Attention Scheduling for High-throughput Reproducible LLM Training** (2601.21824) | 2026 | 确定性 attention 反向的调度；**FlashAttention-3 确定性版本吞吐下降 37.9%** |
| **CertiSum: Bitwise-Identical MXFP4 Training Across Platforms and Parallelism Layouts** (2611.21584) | 2026 | MXFP4 下跨平台/跨并行布局逐位一致训练 |

**意义**：这些说明"确定性"在 GPU 上是要**付出 10–40% 吞吐代价**的；而且现有方法都是软件层补救。
→ 这恰好是"确定性硬件的免费确定性"的潜在价值点。

---

## 2. 片上 SRAM 大芯片的训练实践（确定性/无 DRAM 的旁证）

| 工作 | 要点 |
|---|---|
| **Cerebras WSE**（arXiv:2409.00287） | 40 GB 片上 SRAM、850,000 核；支持训练+推理 |
| **Graphcore IPU**（Graphcore 官方） | 每芯片 900 MB 片上 SRAM、无 cache；支持训练 |
| **TSPP**（2512.14256） | wafer-scale 的张量流切分；用通信带宽缓解片上内存约束 |
| **Hecaton**（2407.05784） | chiplet 系统训练 LLM；称该方向尚在探索 |
| **Tempo**（2210.10246） | 降低 Transformer 训练内存占用（activations） |

**意义**：它们证明"**SRAM-only 本身不是不能训练**"——**关键是容量够不够**。
Cerebras 40 GB、Graphcore 900 MB，都比 LPU 的 220 MiB 大一两个数量级。

---

## 3. 内存受限训练技术（软件，与我们模型里的技术栈对应）

- **ZeRO**（1910.02054）— 优化器/梯度/参数分片
- **LoRA**（2106.09685）— 低秩微调（**注意：微调用，不是从零训练**）
- **Activation checkpointing**（Chen et al. 2016, arXiv:1604.06174）
- **Selective activation recomputation**（Korthikanti et al., arXiv:2205.05198）
- **FSDP**（PyTorch）
- **Tempo**（2210.10246）

**意义**：这些是"训练不靠大内存"的既有手段——我们模型里的五类技术正好对应它们。
→ 但**没有任何工作把这些手段放到 220 MB 量级的芯片上算过边界**。

---

## 4. 静态调度加速器的编译器

| 工作 | 要点 |
|---|---|
| **Groq TSP**（ISCA 2020, IEEE 9138986） | 确定性架构成体系：无 cache、无仲裁、静态调度 |
| **Answer Fast**（2206.11062） | 在 TSP 上加速 BERT（**推理**） |
| **TauLang**（2611.06079） | 静态调度加速器的内核语言与编译器；把"时间"变成一等公民，可参数化探索 schedule |
| The Virtuous Cycles of Determinism（FPGA 2022） | Groq TSP 的编程方法论 |

**意义**：编译器这条线有活跃工作（TauLang 正属于这个方向），**但都是推理内核**；
没有"为训练做内存调度/重算选择"的编译器研究。

---

## 5. 横向评测与综述

| 工作 | 要点 |
|---|---|
| **xPU-athalon**（2604.10852） | Cerebras CS-3 / SambaNova SN-40 / Groq / Gaudi / TPUv5e vs A100/H100/MI-300X；测的是**推理**的延迟/吞吐/功耗/能效 |
| **AI Hardware Accelerators for LLM: Architectures and the Memory Wall**（2608.28048） | 综述；"决定性约束是内存不是算术"；decode 带宽受限、KV cache 可媲美权重 |
| Cerebras LLM benchmark（2409.00287） | WSE 上跑 LLM（推理/benchmark） |

**意义**：现有横向评测**都不覆盖训练**——评测的是 prefill/decode。
并且综述的结论（memory wall）与我们的结果一致。

---

## 6. Groq 自己的定位

- Groq 只做**推理**：TSP 论文、BERT 加速、GroqCloud 均为推理。
- **GroqCloud 不支持 fine-tuning**（第三方文档，2026-04 核实）：只能选预训练模型 + system prompt。
- 有一个 **LoRA inference** 文档（console.groq.com/docs/lora）——**LoRA 适配器用于推理，不是训练**。

**意义**：厂商层面也尚未把 LPU 用于训练。

---

## 7. 结论：空白在哪

**没有任何工作系统回答**：
1. 小容量（~220 MB）确定性片上架构**做训练的容量边界**在哪；
2. 已有的省内存技术（ZeRO/LoRA/重算/量化）**在此架构上怎么组合**；
3. 确定性的优势（可复现）**能否补偿容量的劣势**；
4. 这类芯片**要设计成什么样**才能训练（设计规则）。

**因此我们的研究定位**：
- 不是与既有研究重复，而是**补充一个没人做过的系统分析**；
- 已有文献能支撑的部分：
  - "确定性有代价"——DASH 的 37.9% 吞吐损失（说明确定性硬件有潜在价值）
  - "memory wall"——综述 2608.28048
  - "SRAM-only 能训练"——Cerebras/Graphcore（说明卡的是容量）
  - "省内存手段"——ZeRO/LoRA/重算（我们模型里的 5 类技术）
  - "静态调度编译器"——TauLang（编译器线还停在推理）
