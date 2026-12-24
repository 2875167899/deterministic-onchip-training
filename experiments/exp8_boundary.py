import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E7 · 修正后的总边界
对每个技术组合，算「训练某规模模型需要多少芯片」。
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import modelcfg, resmodel

B, T = 2e6, 2048
cfgs = modelcfg.configs()

PACKAGES = [
    ('Full + Adam (baseline)',        'full_fp16',   'adam_fp32', 'none'),
    ('Full + 8-bit Adam',             'full_fp16',   'adam_8bit', 'none'),
    ('Full + ZeRO-1',                 'full_fp16',   'adam_fp32', 'zero1'),
    ('Full + ZeRO-3',                 'full_fp16',   'adam_fp32', 'zero3'),
    ('LoRA',                          'lora16_fp16', 'adam_fp32', 'none'),
    ('LoRA + ZeRO-3',                 'lora16_fp16', 'adam_fp32', 'zero3'),
    ('LoRA + ZeRO-3 + int8',          'lora16_int8', 'adam_fp32', 'zero3'),
]

print("="*104)
print("E7 · 每种技术组合，训练各规模模型所需的最小芯片数")
print("="*104)
data = {}
for name, mode, opt, shard in PACKAGES:
    ys = []
    for c in cfgs:
        n = resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard)
        ys.append(n if n < 10**9 else np.nan)
    data[name] = ys

hdr = "".join(f"{n[:16]:>18s}" for n,_,_,_ in PACKAGES)
print(f"{'参数量':>9}" + hdr)
print("-"*104)
for i, c in enumerate(cfgs):
    line = f"{c['P']/1e9:>8.2f}B"
    for name, *_ in PACKAGES:
        v = data[name][i]
        line += f"{'—' if np.isnan(v) else f'{v:,.0f}':>18s}"
    print(line)

# 图
fig, ax = plt.subplots(figsize=(8.6, 4.8))
Ps = [c['P']/1e9 for c in cfgs]
for (name, *_), col in zip(PACKAGES, ['#999','#1f77b4','#2ca02c','#ff7f0e','#9467bd','#d62728','#8c564b']):
    ax.plot(Ps, data[name], marker='o', ms=3.5, lw=1.6, label=name)
ax.axhline(576, color='k', ls=':', lw=1)
ax.text(Ps[0], 620, '576 chips (reference configuration)', fontsize=7.5)
ax.set_xscale('log'); ax.set_yscale('log')
ax.set_xlabel('Model parameters (B)', fontsize=10)
ax.set_ylabel('Minimum chips', fontsize=10)
ax.set_title(f'E7: corrected training boundary (batch {B/1e6:.0f}M, T={T}, microbatch optimized)',
             fontsize=10.5)
ax.legend(fontsize=7, loc='upper left')
ax.grid(alpha=.3, which='both')
plt.tight_layout()
plt.savefig(os.path.join(FIGDIR, 'fig08_boundary.png'), dpi=150)
print("\n-> fig08_boundary.png")

# 576 颗下最高能训多大
print()
print("="*72)
print("参考配置 576 颗下各组合能训的最大模型")
print("="*72)
for name, *_ in PACKAGES:
    ys = data[name]
    ok = [Ps[i] for i in range(len(Ps)) if not np.isnan(ys[i]) and ys[i] <= 576]
    print(f"  {name:<26} {max(ok) if ok else 0:>6.2f}B")
