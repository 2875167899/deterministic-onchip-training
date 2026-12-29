import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E13 · GPU 可达利用率（MFU）修正：步时对比随 H100 MFU 的变化
   锚：Llama 3 405B 在 H100 上 BF16 MFU = 38–43%（arXiv:2407.21783 Table 4）
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['pdf.fonttype'] = 42
import matplotlib.pyplot as plt
import modelcfg, resmodel, gpu

B, T, N = 2e6, 2048, 1024
c = [x for x in modelcfg.configs() if abs(x['P']/1e9 - 6.74) < 0.01][0]

print("="*78)
print("E13 · 6.74B LoRA+ZeRO-3, 1024 颗：步时随 H100 MFU")
print("="*78)
print(f"{'H100 MFU':>10}{'H100 ms':>10}{'LPU ms':>10}{'GPU 快':>10}")
rl = resmodel.best(c, 'lora16_fp16', N, B, T, optimizer='adam_fp32', shard='zero3')
for mfu in [1.0, 0.5, 0.43, 0.40, 0.38, 0.30]:
    h = dict(gpu.GPU_HW); h['mfu'] = mfu
    rg = resmodel.best(c, 'lora16_fp16', N, B, T, optimizer='adam_fp32', shard='zero3', hw=h)
    print(f"{mfu:>10.2f}{rg['T_step']*1e3:>10.1f}{rl['T_step']*1e3:>10.1f}"
          f"{rl['T_step']/rg['T_step']:>9.2f}×")

xs = np.linspace(0.05, 1.0, 120)
ys = []
for m in xs:
    h = dict(gpu.GPU_HW); h['mfu'] = m
    rg = resmodel.best(c, 'lora16_fp16', N, B, T, optimizer='adam_fp32', shard='zero3', hw=h)
    ys.append(rl['T_step']/rg['T_step'])

fig, ax = plt.subplots(figsize=(6.8, 4.2))
ax.plot(xs, ys, lw=2, color='#1f77b4')
ax.axhline(1.0, color='k', ls='--', lw=1, label='parity')
ax.axvspan(0.38, 0.43, color='orange', alpha=.25, label='Llama 3 405B MFU (38–43%)')
h1 = dict(gpu.GPU_HW); h1['mfu'] = 1.0
rg1 = resmodel.best(c, 'lora16_fp16', N, B, T, optimizer='adam_fp32', shard='zero3', hw=h1)
xcross = rg1['T_step'] / rl['T_step']
ax.axvline(xcross, color='r', ls=':', lw=1.2, label=f'crossover {xcross:.3f}')
ax.set_xlabel('H100 achieved MFU (fraction of peak)', fontsize=10)
ax.set_ylabel('LPU step time / H100 step time  (>1 = GPU faster)', fontsize=10)
ax.set_title('Speed ratio vs H100 achieved utilization', fontsize=10)
ax.legend(fontsize=8)
ax.grid(alpha=.3)
plt.tight_layout()
plt.savefig(os.path.join(FIGDIR, 'fig09_mfu.pdf'))
print("\n-> fig09_mfu.png")
