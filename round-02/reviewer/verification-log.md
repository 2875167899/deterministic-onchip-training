# Round 2 复跑 / 复算记录（verification log）

> 不是意见，是证据；便于你们按行核对。所有运行都在**副本** `paper_repo_r2/verify/` 里做，没有改 `paper/ model/ experiments/ figures/ docs/`。

## 1. 快照与环境

| 项 | 值 |
|---|---|
| 快照 | GitHub `62f12cf`（`codeload` zip；解压 73 个文件；`paper.tex` 1095 行；`paper.pdf` **11 页**） |
| Python A | 3.12.14（dsh runtime；numpy 2.3.5） |
| Python B | 3.10.1；numpy 2.2.6；matplotlib 3.10.9 |
| 本机无 TeX | `pdflatex`/`pdffonts`/`pdftotext`/`pdfimages` 均不在 PATH；未重新编译 paper.tex；用 pypdf 抽文本/字体、pdfium 渲染逐页目视 |
| 阅读到的快照 hash | 该 commit 内 `review/round-02/README.md` 顶部写 `b3cccaa`；`0e1c9ff`（之后）才改成 62f12cf |

## 2. 自检与 20 个实验

```text
(Python 3.10.1, 3.12.14)
$ python model/validate.py
V1 · 极限与一致性 ... → V1 通过 ✓
V3 · 逐项手算对照 ... → V3 通过 ✓
总判定：V1 ✓  V3 ✓        # V2（576 对账）已按要求删掉

$ for f in experiments/exp*.py; do python "$f"; done
ok=20 fail=0
```

验证到的具体输出（节选）：

### 2.1 Fig.1 预算（`exp16_budget.py`，1024 颗）
```
        P         W         G         O         A       Buf    total%
    0.08B        1%        1%        5%        0%        2%        8%
    1.74B        8%        8%       47%        2%       16%       81%
    6.74B       23%       23%      137%        7%       46%      235%
   65.28B       88%       88%      531%      146%      177%     1030%
```
→ 与 §V-A 的 8/81/235/1030%、W23/G23/O137/A7/Buf46、O 占 56–58% 一致 ✓（58.3%）。

### 2.2 技术 factor（`exp17_taxonomy.py`，1024 颗，6.74B，m=488，固定 layout，dp=4）
```
LoRA r16    W 1.000  G 0.006  O 0.006  A 1.000  Buf 0.006
8-bit Adam  O 0.500
Adafactor   O 0.333
ZeRO-1      O 0.250
ZeRO-2      G 0.250  O 0.250  Buf 0.250
ZeRO-3      W 0.250  G 0.250  O 0.250  Buf 0.250
LoRA+ZeRO-3 W 0.250  G 0.001  O 0.001  Buf 0.001
ZeRO-3+Adaf O 0.083
```
→ Table I / Fig. 2 对 ✓；**§V-B 的文字 bullet（0.5 / 0.003 / 0.167，“halves”）对不上（M10）**。

### 2.3 单技术天花板（`exp4_techniques.py`，1024 颗）
`Full+Adam 1.74B；8-bit Adam/Adafactor/SGD/ZeRO-1 3.10B；ZeRO-2/ZeRO-3 6.74B；ZeRO-3+Adafactor 13.02B；LoRA(r8/r16/r32)/Adapter/BitFit/Prefix 13.02B；LoRA+ZeRO-3 / LoRA+int4 65.28B；Full int8/int4 1.74B`
→ 与 §V-C、§V-G 一致 ✓。

### 2.4 Fig.4 剥洋葱（`exp5_peeling.py`，固定 (32,8,4)，m=488）
```
Full Adam 560 MB 243% O 56%
+ZeRO-1   323 MB 140% Buf 33%
+ZeRO-2   205 MB  89% O 39%
+ZeRO-3   165 MB  72% O 48%
+LoRA r16  47 MB  21% A 71%
+int8      41 MB  18% A 82%  W 16%
```
→ 与 §V-D 一致 ✓；结论 “A 82% / W 16%” 成立 ✓。

### 2.5 Fig.5 Pareto（`exp7b_pareto.py`）
```
可行 850 个，Pareto 6 个
13.0% @171.0ms (24,8,5) m=488
13.5% @161.9  (21,8,6)
14.6% @161.0  (18,8,7)
15.6% @157.8  (16,8,8)
28.4% @157.3  (8,8,16) m=256
54.2% @156.7  (4,8,32) m=128
```
→ 与 §V-F 一致 ✓（N=1024，m≤488）。
**但把 m=976 也扫进去**（m≤B/T=976）：
```
可行 1000，Pareto 5：
10.8% @167.2ms (24,8,5) m=976
11.6% @158.7  (21,8,6) m=976
15.6% @157.8  ...
28.4% @157.3
54.2% @156.7
```
→ 与 §IV “m enumerated (8–976)” 不一致，且 headline 数字会变（M12）。

### 2.6 MFU / 能量 / N 扫描 / 敏感性
```
exp20: 5.26× (peak) / 2.26× @43% / 2.00× @38%   （inverse: @50% 2.63×）
exp14: 2.13 pJ/FLOP LPU, 0.71 pJ H100 TDP, 1.26 pJ system; 238.5 / 79.3 / 141.7 kJ
exp22: N=128,256,512,1024,2048,4096 → T=4658.6,2329.3,1164.7,582.3,291.2,145.6 ms;
       N*T = 596305.1 (constant), E=238.5 kJ
exp15: baseline 1.74B / 65.28B / 88 chips / comm 2.3%;
       TP_MAX 4/8/16 → 1.00/1.74/3.10B, chips 176/88/75; link 4.6/1.2%;
       util 160/640 → comm 4.0/1.9%; batch 0.5M/8M → 4.1/1.0%, chips 88/304;
       T=512/8192 → 2.4/2.1%, chips 88/304
```
→ 与 §V-I/§V-J/§V-L 一致 ✓。

### 2.7 手工复算 Table VIII（无脚本产出，见 N31）
```
N=256 : Full+Adam 1.74; Full+Z3 1.74; Full+Z3+Adaf 3.10; LoRA 13.02; LoRA+Z3 13.02
N=512 : 1.74; 3.10; 6.74; 13.02; 32.53
N=1024: 1.74; 6.74; 13.02; 13.02; 65.28
N=2048: 1.74; 13.02; 32.53; 32.53; 65.28
```
→ 与 Table VIII 全部一致 ✓（“ranking unchanged (with ties)” 成立）。

### 2.8 其他对账
- `exp18`（Table V）：1.74B Full+Adam 186.5/384.2；6.74B Full+Z3 132.1/1374.5；6.74B LoRA+Z3+int8 7.8/83.3；65.28B Full+Z3 1277.7/13191.2；65.28B LoRA+Z3+int8 69.9/745.5 ✓（与 §VI-A 的 132.1 MB / 1.37 GB / 1.28 GB 一致）。
- `exp21`（Table II 成本行）：6.74B Full+Z3 612 颗/$2.6775M vs 2 张/$87.5k → 30.6×；6.74B LoRA+Z3+int8 40/$175k vs 1/$43.75k → 4.0×；65.28B Full+Z3 5712/$24.99M vs 17/$743.75k → 33.6×；65.28B LoRA+Z3+int8 320/$1.40M → 32.0× ✓。
- `exp13`：1.9×（$ / TFLOP，H100/TSP = 0.53 是**性能/美元**的 H100/LPU）；4.4×@43%；34.7×（$/GB）；per watt 3.0×/198×；per mm² 4.7×/309× ✓。
- `exp9`：dW1/dW2 逐位相等；两次 run 的 loss/W 逐位相等；loss 1.3932 → 1.2044（20 步）✓。

## 3. 新问题的直接证据

### 3.1 字体（M13）
`pypdf` 扫 `figures/*.pdf`：**10/10 图**含 `/Type3` 的 DejaVuSans（无 TrueType/Type1 FontFile）：
```
fig01 1 × Type3 | fig02 2 | fig03 2 | fig04 1 | fig05 1 | fig06 2 | fig07 2 | fig08 2 | fig09 2 | fig10 3
```
`paper/paper.pdf` 按页：page4:1、page5:5、page6:1、page7:4、page8:7（都是图上的 Type3）；p.1–3 只有 Type1（CM/Nimbus，已嵌入）。`fig02`：2 个 Image（407×467 热图 + 23×467 colorbar）；`fig06`：5 个 Image（286×184）。
（`pdffonts` 本机没有，所以用 pypdf 读 font descriptor：Type1 有 FontFile，DejaVuSans Type3 **没有** FontFile。）

### 3.2 Fig. 9（M11）
- `paper.tex` L640 “crossover is at MFU = 19.0%”；caption L692 “dotted line: crossover at 19.0%”。
- `exp20_mfu.py` L38 `xs = np.linspace(0.2, 1.0, 80)`；L42 `ax.axvline(0.372, ..., label='crossover 0.372')`。
- 渲染页 8：legend 文字 “crossover 0.372”，红线在 ~0.372；曲线在 x=0.2 处 y≈1.05（交点 ~0.19，落在图外）。

### 3.3 Table II 方向（M14）
`44.2 / 23.3 = 1.897`；表里 L655 “0.53” = `23.3/44.2`（或 `exp13` 的 “算力 每美元 0.53”，那本是 H100/LPU 的 TFLOPS-per-$ 比）。其他三行 H100/TSP：547/18964=0.029、102.9/23.3=4.42、62.5/10.9=5.71 ✓。正文 L617–618 “1.9× more FP16 FLOPs”。

### 3.4 Table IV（N24）
- H2 L745 “No (1.60×)”；脚注 L758 “H2 compares the ceiling with the baseline ceiling”；1024 颗：3.0999/1.7417 = **1.780×**；1.60 = 16P/10P（状态大小比）。
- H8 L751 “Yes”；Limitations L937–939 “kernel launch overhead … not modelled explicitly”。

### 3.5 引用（N19 / M8）
- 首次出现（`re.findall(r'\[(\d+)\]', body)`）：`1..14,15,16,17,18,19,20,21,22,23,25`；`\[24\]` 在正文 **0** 次。
- [2] 正文/参考文献写 “A. Abts et al.”；OpenAlex（DOI 10.1145/3490422.3510453）：**Satnam Singh**，FPGA 2022，p.153（1 页摘要）。[1] OpenAlex：ISCA 2020，pp.145–158 ✓。
- [5] 的 37.9%：arXiv abs 页面原文（2601.21824）写明 “deterministic backward pass can incur up to a 37.9% throughput reduction” ✓（引用成立）。
- [7] arXiv:2611.21584 题名 “CertiSum: Bitwise-Identical MXFP4 Training Across Platforms and Parallelism Layouts” ✓；[15] arXiv:2611.06079 “TauLang: A Language and Compiler for Space-Time Programming on Statically Scheduled Accelerators” ✓。

### 3.6 其余 grep 检查
```
paper 正文: 576=0, reference configuration=0, 1.8%=0, 8.7=0, 56%=0, 368=0, 2.69=1（H'/H 的比值，非旧 2.69×）
Figure occurrences = 0（全用 Fig.）;  Table I..VIII 都被正文引用（Table VII 在 §IV L414）
Fig. 1..10 都被引用（Fig. 6/7 通过 “Figs. 6, 7 and 8”）
TODO=0, "??"=0; 未被引用的 bibitem: [24]
```
- 重生成图与仓库图：10/10 **字节不同**（见 N32；数值一致）。
- 本机未编译：排版目视 11 页（1–11 全渲染看过），未见明显溢栏/重叠；`pdflatex` 的 overfull/underfull 警告我无法给出。

## 4. 复现命令（本机）

```powershell
# 下载快照
# codeload zip of 62f12cf → paper_repo_r2/deterministic-onchip-training-62f12cf
# 跑
python model/validate.py
for f in experiments/exp*.py:  python $f
# 字体/文本
python - << use pypdf to scan /Font /Subtype and /XObject /Image
# 逐页目视
node libreoffice-kit cli.js render --input paper/paper.pdf --pages ...
```

## 5. 我无法在本机完成的检查（诚实说明）
- `pdflatex` 日志（overfull/underfull/undefined refs）——本机无 TeX；只能目视 + 文本抽取（未发现 “??”）。
- `pdffonts`/`pdfimages` 原始输出——用 pypdf 等价检查替代（见 §3.1），结论一致：Type 3 字体 + Fig. 2/6 位图。
- 查重/相似度——需要学校系统；未查。
- numpy/matplotlib 精确版本的官方图——本机是 3.10.9，仓库图可能由别的版本生成（字节不同）。
