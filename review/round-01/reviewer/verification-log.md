# 复跑与核数记录（verification log）

> 不是审稿意见，只是把本次审阅做过的检查/数字留档，便于你们复核我说的每条。
> 仓库快照：GitHub `main`（本次下载）；所有验证在**副本**里做，未改原文件。

## 1. 环境

| | 版本 |
|---|---|
| Python（复跑 validate + 复算） | 3.12.14，numpy 2.3.5 |
| Python（复跑 20 个 exp） | 3.10.1，numpy 2.2.6，matplotlib 3.10.9 |
| 无 TeX | 未在本机重新编译 paper.tex（用 pypdf 抽文本 + pdfium 渲染核对） |

## 2. `python model/validate.py`（Python 3.12）—— 全部通过

```
V1 · 极限与一致性
  ① 512 颗布局 256 种，用不满 512 的 232，超限 0  ✓
  ② O=3.7 MB vs 手算 3.7  ✓
  ③ f=1: G=105.3 MB (应=P·2/128=105.3)  ✓
  ④ ZeRO-1: W/G 不变 True, O 降到 1/4 True
  ⑤ ZeRO-3: W 从 105.3 → 26.3 MB  ✓
  ⑥ 8-bit Adam: O=315.9 MB vs adam=631.7 MB  ✓
  → V1 通过 ✓

V2 · 对账 Groq 576 颗（纯推理）
  65.3B int8 : 最少    283 颗 → 576 = 2.04×
  65.3B bf16 : 最少    566 颗 → 576 = 1.02×
  ★ bf16: 566 颗 vs 576 颗，差 1.8%
  → V2 通过 ✓

V3 · 逐项手算对照
  O 3.7 / A 256.0 / Buf 1.2 MB ✓
总判定：V1 ✓   V2 ✓   V3 ✓
```

**要点**：V2 里的 “65.3B bf16 → 566 颗” 用的就是 `modelcfg.configs()[-1]`（65.28B，H'=22016）的 `P·b_w/sram`；不是 70B。

## 3. Python 版本

**Python 3.10.1（照原样运行）**：

```
python model/validate.py
  File "model/modelcfg.py", line 40
    print(f"{'参数量':>10}{'L':>5}{'H':>6}{"H'":>8}{'N':>4}{'H\'/H':>7}")
SyntaxError: f-string: expecting '}'
```

→ `import modelcfg` 失败 → **20/20 个 exp 也全部失败**（都在 import 时挂）。

把 L40 改成 Python 3.10 可解析的普通 `print("%10s%5s%6s%8s%4s%7s" % (...))` 后：

```
validate exit 0
总判定：V1 ✓   V2 ✓   V3 ✓
ok=20 fail=0      （run_all 逻辑：validate + 20 个 experiments/exp*.py）
```

→ 结论：README 的 “Python ≥ 3.8” 不成立，代码实际要求 ≥ 3.12（就这一行）。

## 4. 关键数字独立复算（Python 3.12，直接调 `modelcfg/resmodel`）

### 4.1 内存预算分解（576 颗，Full+Adam，取最省内存的 layout×m；复算 `exp16`）

| P | 总（%容量） | W | G | O | A | Buf | 布局 |
|---|---|---|---|---|---|---|---|
| 0.08B | 7.7% | 0.8 | 0.8 | 4.5 | 0.2 | 1.5 | 12×8×6 |
| 1.74B | 82.3% | 7.9 | 7.9 | 47.2 | 3.6 | 15.7 | 24×8×3 |
| 6.74B | **242.7%** | 22.8 | 22.8 | **136.9** | 14.6 | 45.6 | 32×8×2（512 颗） |
| 65.28B | 1128.2% | 98.3 | 98.3 | 589.6 | 145.5 | 196.5 | 72×8×1 |

✓ 与正文 “8% / 82% / 243% / 1128%” 和 “W 23%, G 23%, O 137%, A 15%, Buf 46%” 一致（O 占 242.7% 的 56.4%）。

### 4.2 各技术天花板（576 颗）

```
full+Adam                    1.74B
Full + ZeRO-1/2/3            3.10B
Full + Adafactor             3.10B
Full + ZeRO-3 + Adafactor    6.74B
LoRA r16                     13.02B
LoRA + ZeRO-3                32.53B
LoRA + ZeRO-3 + int8         65.28B
full int8 / full int4        1.74B
```
✓ 与 Fig.3 / §V-C / §V-G 的每条一致；✓ PEFT 家族（LoRA r8/r16/r32、adapter、BitFit、prefix）都到 13.02B。

`mode_f` 复算：LoRA r16 = **0.00593**（正文 0.006 ✓）、adapter = 0.00498（0.005 ✓）、prefix = 0.00039（正文 ~0 / 0.0004 ✓）、BitFit = 0（✓）。

### 4.3 “剥洋葱”Fig.4（6.74B，N=576，m=488；复算 `exp5`）

| 步骤 | 总 MB | % | 主项 | **布局（我复跑看到）** |
|---|---|---|---|---|
| Full+Adam | 593.6 | 257.3% | O 53% | **32×8×2（=512 颗）** |
| +ZeRO-1 | 435.6 | 188.8% | O 36% | 32×8×2 |
| +ZeRO-2 | 325.5 | 141.1% | O 43% | 24×8×3（576） |
| +ZeRO-3 | 235.8 | 102.2% | O 60% | **1×1×576（tp 从 8→1）** |
| +LoRA r16 | 26.5 | 11.5% | W 88% | 1×1×576 |
| +int8 | 14.8 | 6.4% | W 79% | 1×1×576 |

✓ 597/436/326/236/27/15 MB 与正文一致；**但每步 layout 不同**（`exp5_peeling.py` L20–27）。

### 4.4 Fig.5 帕累托（1.74B LoRA r16，N=1024，B=2M，T=2048；复算 `exp7b`）

```
可行 850 个；Pareto 15 个
最右/最左端点：
  70.8% @ 79.4 ms  布局 (3,8,42) = 1008 颗, m=128
  13.0% @ 81.9 ms  布局 (24,8,5) = 960 颗, m=488
m=256（固定 layout 16,4,16）: 31.0% 82.8 ms
m=488（同上）: 29%（28.5%）100.7 ms
```
✓ 与正文 “850 feasible / 15 points / 70.8%@79.4ms → 13.0%@81.9ms / m=256 82.8ms / m=488 100.7ms” 全部一致。

**但**：两端的 1008/960 颗 < 1024，而 T_compute 仍除以 N=1024。按改用 `stages·tp·dp`（1008/960）修正：**80.71 ms / 87.37 ms**；于是 “五倍内存换 ≈3% 时间” 变成 **≈8.3%**。（另：Pareto 点可能因此变动。）

### 4.5 编译器上界（复算 `exp19`）

```
6.74B full+Adam (576 颗): 不可行（需 1e9 颗）
6.74B + ZeRO-3: buf_mult=2 → 612 颗；buf_mult=1 → 546 颗；buf_mult=0 → 480 颗
```
✓ 与正文 “612 → 546 → 480” 一致。

### 4.6 MFU 比值（复算 `exp20`，6.74B LoRA+ZeRO-3，576 颗）

```
H100 MFU 1.00 → H100 196.8 ms / LPU 528.9 ms → 2.69×
H100 MFU 0.43 → 457.7 / 528.9 → 1.16×
H100 MFU 0.38 → 517.9 / 528.9 → 1.02×
```
✓ 与正文 2.69× / 1.16× / 1.02× 一致；交叉点约 0.372 ✓。
（该实验里 `best()` 选到 1×1×576 = 576 颗，正好用满，所以不受 4.4 的 N 问题影响。）

### 4.7 576 → 70B 的差异（用于 B2）

```
65.28B 配置 (H'=22016):  566 颗   相对 576: -1.7%  （论文的 1.8% 用的是 /566）
70.0B (bf16)           :  607 颗   相对 576: +5.4%
LLaMA-70B 形状 (H'=28672, P=78.37B): 679 颗   相对 576: +17.9%
```

### 4.8 H100 在 57 张卡上的上限（用于 M3）

用 `chips_needed(..., hw=gpu.GPU_HW)` 直接搜（H=8192, H'=22016）：

```
L=215 → 174.6B → 45 颗（≤57）
L=272 → 220.7B → 56 颗（≤57）
```
即按现有模型，57 张 H100 至少能装到 **≈220B**（逐 L 扫描；`chips_needed` 对 N 非单调，故不能直接二分）。仓库里没有脚本给出正文的 174.7B：`exp13` 只用 11 档（打印 H100 最大 65.28B），`exp12` 用 576 张（≈2004B）。

## 5. arXiv 20 条元数据（API 返回，节选）

| arXiv | 年份 | 题目（截断） | 作者数 |
|---|---|---|---|
| 2206.11062 | 2022-06 | Answer Fast: Accelerating BERT on the TSP | 9 |
| 2604.10852 | 2026-04 | The xPU-athalon: Quantifying the Competition of AI Acceleration | 4 |
| 2601.21824 | 2026-01 | DASH: Deterministic Attention Scheduling … | 6 |
| 2510.09180 | 2025-10 | RepDL: Bitwise-Reproducible Parallel Stochastic Training | 3 |
| 2611.21584 | 2026-11 | CertiSum: Certifying the Sum of … | 5 |
| 1910.02054 | 2019 | ZeRO: Memory Optimizations Toward Training Trillion Parameter Models | 4 |
| 2106.09685 | 2021 | LoRA: Low-Rank Adaptation of Large Language Models | 8 |
| 1604.06174 | 2016 | Training Deep Nets with Sublinear Memory Cost | 4 |
| 2205.05198 | 2022 | Reducing Activation Recomputation in Large Transformer Models | 7 |
| 2409.00287 | 2024 | (Cerebras WSE-2 …) | 4 |
| 2608.28048 | 2026 | A Survey on Memory Wall … | 2 |
| 2407.21783 | 2024-07 | The Llama 3 Herd of Models | 561 |
| 2303.18223 | 2023-03 | A Survey of Large Language Models | 22 |
| 2611.06079 | 2026-11 | TauLang: … | 14 |
| 2304.11277 | 2023-04 | PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel | 18 |
| 2210.10246 | 2022 | Tempo: … | 4 |
| 2408.05148 | 2024 | Impacts of floating-point non-associativity … | 6 |
| 2511.17826 | 2025-11 | Deterministic Inference across Tensor Parallel Sizes … | 7 |
| 2512.14256 | 2025-12 | TEMP: A Memory Efficient Physical-aware Tensor Partition-Mapping Framework … | 11 |
| 2407.05784 | 2024 | Hecaton: Training Large Language Models with Scalable Chiplet Systems | 6 |

（非 arXiv 5 条：[1] ISCA 2020 TSP、[2] FPGA 2022 Virtuous Cycles、[13] Graphcore 官博、[19] ICML 2019 Houlsby、[25] ISPASS 2019 Timeloop——均确有其文，页码/年份/URL 需补。）

## 6. 复现命令（我做的）

```bash
# 下载
python -c "url='https://codeload.github.com/2875167899/deterministic-onchip-training/zip/refs/heads/main'; ..."
# 自检（Python 3.12）
cd model && python validate.py
# 全部实验（Python 3.10；先把 modelcfg.py L40 改掉）
cd model && python ../experiments/exp16_budget.py ...   # 20/20 exit 0
```

**没有**修改 `paper/`、`model/`、`experiments/`、`figures/`、`docs/` 下的任何文件；以上改写只在临时副本 `paper_repo/verify/` 里发生。
