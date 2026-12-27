# R1 修复复核表（合作者填）

- 审阅快照：`62f12cf`
- 对照：`review/round-01/issues.md`（原意见）；`review/round-01/response.md`（我们的回应）
- 填法：`✓` / `✗` / `部分`；觉得 ✗ 的请写清位置 + 证据（命令输出/行号）

| ID | 我们改了什么 | 请你核什么（通过标准） | 复核 |
|---|---|---|---|
| B1 | 摘要 `%` 已转义并重编译 | `pdftotext` 的 Abstract 无 `1.8five` / `566.74B` / `7.5model`；58% / 7.9% / 29.0% 完整 | |
| B2 | 删 576/1.8% 验证口径；§III-F→Internal checks | 全文 `576` = 0、无 `validated against deployment`；`1.8%` = 0 | |
| M1 | 同 B2，明说只做内部检查 | 摘要/贡献1/§III-F/§IV/Limitations/结论一致 | |
| M2 | `T_compute`/`T_mem` 用 `N_u=stages·tp·dp` | 读 §III-B 公式与 `resmodel.py`；`3%→9%`、Pareto 数字是否一致 | |
| M3 | 删 174.7B、删 “1T grid”、删 `exp12_gpu_ceiling.py` | 文中无这些说法；`chips_needed` 不再二分 | |
| M4 | Fig.4 固定 layout (32,8,4)，N=1024 | Fig.4 六步用同一 layout；结论改为 A 82%（W 16%） | |
| M5 | §V-K 补 MLP setup；Limitations 改 “did not train a decoder model” | setup 是否可复现；措辞是否不再自相矛盾 | |
| M6 | 修 `modelcfg.py` f-string；README Python≥3.10；加 `requirements.txt` | Python 3.10/3.12 下 `validate` 跑通；README 与 requirements 一致 | |
| M7 | 引用按首次出现重排（1..25） | 重新算一次顺序，应为升序；正文与 `bibitem` 对应 | |
| M8 | 补 pages/DOI；[2] 改 S. Singh；[19] 6 作者列全；[25] 团体作者 | IEEE 规则；新页码/DOI 是否正确（已知仍缺 [3][11] 页码） | |
| M9 | 188 TFLOPS FP16；`mac_per_s` 94e12；重算 | §IV / Table VI / §V-I / Table II 数字与新设定一致 | |
| N1 | 加 `IEEEkeywords` | 存在且格式规范 | |
| N2 | 正文引用了 Table VII | 有 “Table VII” 引用 | |
| N3 | “four orders” → “almost three” | 措辞已改 | |
| N4 | §V-H 补 per-mm² / per-watt 句子 | 与 exp13 的输出一致 | |
| N5 | 明说只 deflate H100；加 90%/80% 敏感性 | 该说明是否清楚 | |
| N6 | 说明 Fig.4 用 m=488、Table V 是最优 | 文中有无这层说明 | |
| N7 | Power/Price 的 provenance 改 est. | Table VI 与正文口径一致 | |
| N8 | Table IV 加脚注：阈值 / Partial / launch | 脚注是否定义清 | |
| N9 | 定义 `tok_rep=B/dp`；解释因子 4 与 /tp | 公式是否可复算 | |
| N10 | Table I “up to m×” → “up to m/stages×” | 已改且解释正确 | |
| N11 | “weights alone require 16P” → “training state (16P)” | 两处都已改 | |
| N12 | 图内 E1/E2 标题删除 | `figures/*.pdf` 里无 E 编号 | |
| N13 | 加 repo URL 与版本 | 文中/附录有无 | |
| N14 | “on-chip memory” → “memory (SRAM/HBM)” 措辞 | Table II / §V-H 已改 | |
| N15 | `a_tok` 公式改引 [11] | 核对 Korthikanti 是正确来源 | |
| N16 | “35×” → “34×” | Table I 已改 | |
| N17 | “TSPP” → “TEMP” | §II 已改 | |
| N18 | “measured effect” → “modelled effect” | Table I caption 已改 | |

补充：请在下面写「复核结论」——29 条里你判 ✗ / 部分 的 ID，按严重度列出。
