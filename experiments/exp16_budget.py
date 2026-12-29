import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E1 · 内存预算分解：对 11 个模型规模，画 W/G/O/A/Buf 的堆叠柱
      （1024 颗，Full + Adam，取最省内存的 layout/m）
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['pdf.fonttype'] = 42
import matplotlib.pyplot as plt
import modelcfg, resmodel

B, T, N = 2e6, 2048, 1024
cfgs = modelcfg.configs()
CAP = resmodel.HW['sram_bytes']

rows = []
for c in cfgs:
    best = None
    for lay in resmodel.layouts(N, c['L'], 8):
        for m in (8, 16, 32, 64, 128, 256, 488, 976):
            r = resmodel.resource(c, 'full_fp16', N, B, T, m, True, lay, 8,
                                  'adam_fp32', 'none')
            if best is None or r['mem_total'] < best['mem_total']:
                best = r
    t = best['terms']
    rows.append((c['P']/1e9, [t[k]/CAP*100 for k in ('W','G','O','A','Buf')]))

rows.sort()
Ps = [r[0] for r in rows]
mat = np.array([r[1] for r in rows])
labels = ['W', 'G', 'O', 'A', 'Buf']
colors = ['#4c72b0', '#dd8452', '#c44e52', '#55a868', '#8172b2']

fig, ax = plt.subplots(figsize=(8.2, 4.6))
bottom = np.zeros(len(Ps))
for i, (lab, col) in enumerate(zip(labels, colors)):
    ax.bar(range(len(Ps)), mat[:, i], bottom=bottom, label=lab, color=col, width=.72)
    bottom += mat[:, i]
ax.axhline(100, color='k', ls='--', lw=1.2)
ax.text(0.1, 104, 'on-chip capacity (100%)', fontsize=8)
ax.set_xticks(range(len(Ps)))
ax.set_xticklabels([f"{p:.2f}" for p in Ps], rotation=45, fontsize=7.5)
ax.set_xlabel('Model parameters (B)', fontsize=10)
ax.set_ylabel('Memory required (% of 231 MB per chip)', fontsize=10)
ax.set_title('Training memory budget decomposition (1024 chips, Full + Adam, FP16)', fontsize=10)
ax.legend(fontsize=8, ncol=5)
ax.set_yscale('log')
ax.set_ylim(30, 1e5)
plt.tight_layout()
plt.savefig(os.path.join(FIGDIR, 'fig01_budget.pdf'))

print(f"{'P':>9}" + "".join(f"{l:>10}" for l in labels) + f"{'total%':>10}")
for P, v in zip(Ps, mat):
    print(f"{P:>8.2f}B" + "".join(f"{x:>9.0f}%" for x in v) + f"{sum(v):>9.0f}%")
print("\n-> fig01_budget.png")
