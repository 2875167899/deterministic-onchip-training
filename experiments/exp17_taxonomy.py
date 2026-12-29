import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E2 · 技术分类学验证：每种技术把每一项降了多少倍
       热图：行=技术，列=W/G/O/A/Buf，数值=该项相对基准的倍数
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['pdf.fonttype'] = 42
import matplotlib.pyplot as plt
import modelcfg, resmodel

B, T, N = 2e6, 2048, 1024
c = [x for x in modelcfg.configs() if abs(x['P']/1e9 - 6.74) < 0.01][0]
KEYS = ['W', 'G', 'O', 'A', 'Buf']

base_lay = min(resmodel.layouts(N, c['L'], 8),
               key=lambda l: resmodel.resource(c, 'full_fp16', N, B, T, 488, True,
                                               l, 8, 'adam_fp32', 'none')['mem_total'])
def terms(mode, opt, shard):
    return resmodel.resource(c, mode, N, B, T, 488, True, base_lay, 8, opt, shard)['terms']

base = terms('full_fp16', 'adam_fp32', 'none')

TECH = [
    ('LoRA r16',      'lora16_fp16', 'adam_fp32', 'none'),
    ('LoRA r8',       'lora8_fp16',  'adam_fp32', 'none'),
    ('LoRA r32',      'lora32_fp16', 'adam_fp32', 'none'),
    ('BitFit',        'bitfit_fp16', 'adam_fp32', 'none'),
    ('Prefix',        'prefix_fp16', 'adam_fp32', 'none'),
    ('Adapter',       'adapter_fp16','adam_fp32', 'none'),
    ('8-bit Adam',    'full_fp16',   'adam_8bit', 'none'),
    ('Adafactor',     'full_fp16',   'adafactor', 'none'),
    ('SGD',           'full_fp16',   'sgd',       'none'),
    ('int8 weights',  'full_int8',   'adam_fp32', 'none'),
    ('int4 weights',  'full_int4',   'adam_fp32', 'none'),
    ('ZeRO-1',        'full_fp16',   'adam_fp32', 'zero1'),
    ('ZeRO-2',        'full_fp16',   'adam_fp32', 'zero2'),
    ('ZeRO-3',        'full_fp16',   'adam_fp32', 'zero3'),
    ('LoRA+ZeRO-3',   'lora16_fp16', 'adam_fp32', 'zero3'),
    ('ZeRO-3+Adafactor', 'full_fp16',   'adafactor', 'zero3'),
]

print(f"{'技术':<16}" + "".join(f"{k:>10}" for k in KEYS))
mat = []
for nm, mode, opt, shard in TECH:
    t = terms(mode, opt, shard)
    row = [t[k]/base[k] if base[k] else 1 for k in KEYS]
    mat.append(row)
    print(f"{nm:<16}" + "".join(f"{v:>10.3f}" for v in row))

mat = np.array(mat)
fig, ax = plt.subplots(figsize=(6.4, 5.4))
im = ax.imshow(np.log10(np.maximum(mat, 1e-3)), aspect='auto', cmap='RdBu_r',
               vmin=-3, vmax=0.5)
ax.set_xticks(range(len(KEYS))); ax.set_xticklabels(KEYS)
ax.set_yticks(range(len(TECH))); ax.set_yticklabels([t[0] for t in TECH], fontsize=7.5)
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        ax.text(j, i, f"{mat[i,j]:.2f}", ha='center', va='center', fontsize=6.5)
ax.set_title('Per-term reduction factor (relative to baseline; <1 = reduced)', fontsize=9)
plt.colorbar(im, ax=ax, label='log10(factor)')
plt.tight_layout()
plt.savefig(os.path.join(FIGDIR, 'fig02_taxonomy.pdf'))
print("\n-> fig02_taxonomy.png")
