import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E6b · 内存—时间帕累托前沿：扫 (布局, 微批数)，画前沿
模型 1.74B, N=1024, 批 2M, T=2048, LoRA
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['pdf.fonttype'] = 42
import matplotlib.pyplot as plt
import modelcfg, resmodel

B, T, N = 2e6, 2048, 1024
c = modelcfg.configs()[5]

pts = []
for lay in resmodel.layouts(N, c['L'], 8):
    for m in [1,2,4,8,16,32,64,128,256,488,976]:
        r = resmodel.resource(c,'lora16_fp16',N,B,T,m,True,lay,8,'adam_fp32','none')
        if not r['fits']: continue
        pts.append((r['mem_ratio'], r['T_step'], lay, m, r))

# 帕累托前沿（最小化两者）
pts.sort(key=lambda t:(t[0], t[1]))
front=[]; best=1e9
for p in pts:
    if p[1] < best:
        front.append(p); best = p[1]

print(f"可行配置 {len(pts)} 个，帕累托前沿 {len(front)} 个")
print(f"{'内存%':>7}{'时间ms':>9}{'布局':>14}{'m':>6}")
for p in front:
    print(f"{p[0]*100:>7.1f}{p[1]*1e3:>9.1f}{str(p[2]):>14}{p[3]:>6}")

fig, ax = plt.subplots(figsize=(7.6, 4.6))
ax.scatter([p[0]*100 for p in pts], [p[1]*1e3 for p in pts],
           s=14, alpha=.35, label='all feasible (layout x m)')
ax.plot([p[0]*100 for p in front],[p[1]*1e3 for p in front],
        'o-', color='#d62728', ms=5, lw=1.8, label='Pareto front')
for p in front[::max(1,len(front)//6)]:
    ax.annotate(f"m={p[3]}, s={p[2][0]}", (p[0]*100, p[1]*1e3),
                textcoords='offset points', xytext=(6,6), fontsize=7)
ax.set_xlabel('Peak memory per chip (% of 231 MB)', fontsize=10)
ax.set_ylabel('Step time (ms)', fontsize=10)
ax.set_yscale('log')
ax.set_title('Memory-time Pareto front (1.74B, 1024 chips, LoRA r16, batch 2M, T=2048)',
             fontsize=10)
ax.legend(fontsize=8)
ax.grid(alpha=.3)
plt.tight_layout()
plt.savefig(os.path.join(FIGDIR, 'fig05_pareto.pdf'))
print("\n-> fig05_pareto.png")
