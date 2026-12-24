import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E4 · 剥洋葱：每一步打掉当前占比最大的那项，看它迁移到哪
固定：模型 6.74B，576 颗芯片（参考配置），批 2M，T=2048
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import modelcfg, resmodel

B, T, N = 2e6, 2048, 576
c = modelcfg.configs()[7]   # 6.74B
M = 488


def eval_cfg(mode, opt, shard):
    """对所有合法布局取占用内存最小的那个"""
    best = None
    for lay in resmodel.layouts(N, c['L'], 8):
        r = resmodel.resource(c, mode, N, B, T, M, True, lay, 8, opt, shard)
        if best is None or r['mem_total'] < best['mem_total']:
            best = r
    return best


# 剥洋葱序列
STEPS = [
    ('Full Adam (baseline)',  'full_fp16', 'adam_fp32', 'none'),
    ('+ ZeRO-1',             'full_fp16', 'adam_fp32', 'zero1'),
    ('+ ZeRO-2',             'full_fp16', 'adam_fp32', 'zero2'),
    ('+ ZeRO-3',             'full_fp16', 'adam_fp32', 'zero3'),
    ('  -> LoRA r16',        'lora16_fp16','adam_fp32','zero3'),
    ('  -> + int8',          'lora16_int8','adam_fp32','zero3'),
]

rows = []
for name, mode, opt, shard in STEPS:
    r = eval_cfg(mode, opt, shard)
    t = r['terms']
    tot = r['mem_total']
    dom = max(t, key=lambda k: t[k])
    rows.append((name, t, tot, dom, r['fits']))
    print(f"{name:<26} 总 {tot/1e6:7.0f} MB  ({r['mem_ratio']*100:5.0f}% 容量)  "
          f"主项={dom}  {r['fits'] and '✓可行' or '✗装不下'}")

print()
print("="*92)
print("占比（%）")
print("="*92)
print(f"{'':<26}{'W':>8}{'G':>8}{'O':>8}{'A':>8}{'Buf':>8}")
print("-"*92)
for name, t, tot, dom, fits in rows:
    print(f"{name:<26}" + "".join(f"{t[k]/tot*100:>7.0f}%" for k in ['W','G','O','A','Buf']))

# ---- 画图 ----
fig, ax = plt.subplots(figsize=(8.6, 4.6))
labels = [r[0].replace(' ', '') for r in rows]
xs = np.arange(len(rows))
keys = ['W', 'G', 'O', 'A', 'Buf']
cols = ['#4c78a8', '#f58518', '#e45756', '#72b7b2', '#b279a2']
bottom = np.zeros(len(rows))
for k, col in zip(keys, cols):
    vals = [r[1][k]/1e6 for r in rows]
    ax.bar(xs, vals, bottom=bottom, label=k, color=col)
    bottom += np.array(vals)
ax.axhline(resmodel.HW['sram_bytes']/1e6, color='k', ls='--', lw=1.2,
           label='on-chip capacity')
ax.set_xticks(xs)
ax.set_xticklabels(labels, rotation=20, fontsize=8)
ax.set_ylabel('Peak memory per chip (MB)', fontsize=10)
ax.set_title(f'Peeling the onion: 6.74B model, reference configuration ({N} chips), batch {B/1e6:.0f}M, T={T}',
             fontsize=10.5)
ax.legend(fontsize=7.5, ncol=6, loc='upper right', frameon=False)
ax.grid(axis='y', alpha=.3)
plt.tight_layout()
plt.savefig(os.path.join(FIGDIR, 'fig04_peeling.png'), dpi=150)
print("\n-> fig04_peeling.png")
