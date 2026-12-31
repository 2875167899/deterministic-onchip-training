# Round 3 审阅总结（终审）

- **审阅快照**：`56c4221`（论文 12 页；`paper/paper.tex` 与当前 `master` 内容一致）
- **审阅方式**：读 `paper/paper.tex`、`paper/paper.pdf`、`model/`、`experiments/`、`figures/`、`tools/`、`docs/`、R2 response；在副本中复跑 `model/validate.py` 与全部 22 个 `experiments/exp*.py`；PDF 字体用 pypdf 检查（本机无 pdffonts、无 torch/CUDA；C1 未复跑，仅核对脚本/README 与论文）。R3 的 README/recheck 模板取自 master，快照 56c4221 内尚无 `review/round-03/`。
- **R1 复核（R2 时 9 条“部分”）**：**9 / 9 ✓**
- **R2 复核（21 条）**：**18 / 21 ✓，3 部分（N25、N26、N27）**
- **额外改动 C1–C9**：**5 / 9 ✓，4 部分（C5、C6、C7、C9）**
- **本轮新问题**：**Blocker 1（B3）· Major 2（M15、M16）· Minor 7（N35–N41）**

## 终审结论

- **Verdict**：**Major revision**（不是 Ready；不需要新实验，但**必须**修正 headline 口径与一条中心 claim）
- **是否有 Blocker**：**有（B3）**
- **若不能 Ready：必须修的 top-3**
  1. **B3**：Abstract/贡献 2/§V-E 的 “same-term substitutable / 7.9% 是组合律误差” 与 §V-B（0.001=0.006×0.25、0.083=0.25×0.333）和 Appendix E（rule 2 后 15/15 exact）矛盾；改写定律与 headline。
  2. **M15**：`58% / optimizer state dominates` 依赖 2/2/12 约定；§V-A 缺少承诺的 4/4/8 ≈32% caveat（4/4/8 下 O≈32.5%，与 Buf 并列）；限定 headline、补 §V-A。
  3. **M16**：Abstract/Conclusion 把 65.3B 归给 LoRA，漏了 **with ZeRO-3**；LoRA 单独只有 13.02B（§V-C）；改 headline。
- **哪些是 scope 限制（可写明但不修）**：
  - dense、固定 shape 的 decoder-only Transformer；不做 MoE/offload/真实 TSP 训练；
  - 无外部训练部署；单卡 calibration 只校正常数，不是验证；
  - N=1024 是 illustrative setting；11-config grid 是离散网格（已用 Appendix D 说明）；
  - 页数不限；不要求收敛/精度/优化质量；
  - 成本/功耗是第三方系统级估算，非 vendor quotation。

## 以高标准做全面学术审查（逐项）

| 方面 | ✓/部分/✗ | 一句话意见 |
|---|---|---|
| 贡献与定位 | 部分 | 问题重要、模型/分类有价值；但贡献 2 的“同项可替代”表述与证据矛盾（B3），需重写。 |
| 正确性与证据 | ✗ | 数字可复跑且大体自洽，但 Abstract 的中心定律（B3）、58% 的适用范围（M15）、65.3B 的 LoRA 归属（M16）必须修正后才能提交。 |
| 方法 | ✓ | 五类项、16P、activation、buffer、ZeRO/TP/PP 公式、误差来源与假设分层清楚；C-level 扫描基本覆盖（Table III 两行可复现性见 N37）。 |
| 结果与讨论 | ✓ | 复跑 `validate` + 22 个实验全部 exit 0；Table II/V/VI/VII/VIII、Fig. 1/2/3/5/6/9/10 的关键数字与脚本一致。讨论的“设计点/局限”诚实。 |
| 写作与组织 | 部分 | 结构清楚、时态/人称/引用顺序 1..25 正确；但 R2 文字收尾残留（N35）、Table I caption 缺 layout（N36）、README 旧口径（N38）、Fig. 9 的 LPU（N39）。 |
| 可复现性 | 部分 | repo/环境/`run_all.sh`/`validate.py` 可用，22 个实验全过；但 Table III 的 LoRA-rank 与 H'/H 两行无脚本、rank 4 无 mode（N37）；C1 的 20 配置输出只在 tools/README 摘要，无法在本地复跑。 |
| 范围与局限 | ✓ | 明确不做 MoE/offload/真机、不训练 decoder、无外部验证；N=1024 illustrative；页数不限。没有把 scope 限制包装成验证。 |
| 伦理与规范 | ✓ | 引用顺序/归属（[24] 在 L383 首次、[25] 在 L972）与 R2 的 [2] 作者/DOI 修正正确；无 plagiarism/重复提交证据；成本/功率标明是第三方估算。 |

## 发现与前两轮未闭合项

- R1 的 9 条“部分”均闭合（B2、M1、M7、M8、N8、N9、N11、N14、N18）：见 `recheck.md` §A。
- R2 21 条：18 ✓；**N25（LOMO/FSDP/SGD/LLM 未展开）、N26（modelling/optimised/Modelled 残留）、N27（Table II 仍 TFLOP）** 为部分 → N35。
- 额外改动：**C5（§V-A 的 32% 句子缺失）、C6（at equal price / 功率口径）、C7（65.3B 归属）、C9（R2 response 记录与正文不一致）** 为部分。
- 新开：**B3、M15、M16、N35–N41**；详见 `issues.md`。

## 最终一句话

**数据和模型是硬的，但按高标准它现在还不能提交：Abstract 的“同项可替代”这一中心 claim 与自己的 §V-B/Appendix E 相反（B3），58% 与 65.3B 的 headline 也各缺一个条件（M15/M16）；把这些文字和两行可复现性补上后，不需要新实验，论文才接近 Ready。**
