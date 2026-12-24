import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E3 · 把所有省内存技术拉平比较
给定 576 颗芯片，每种技术能训到多大模型？（上下界用法反向：固定芯片看最大模型）
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import modelcfg, resmodel

B, T, N = 2e6, 2048, 576
cfgs = modelcfg.configs()

# (label, mode, optimizer, shard)
TECHS = [
    ('Full + Adam',              'full_fp16', 'adam_fp32', 'none'),
    ('Full + 8-bit Adam',        'full_fp16', 'adam_8bit', 'none'),
    ('Full + Adafactor',         'full_fp16', 'adafactor', 'none'),
    ('Full + ZeRO-1',            'full_fp16', 'adam_fp32', 'zero1'),
    ('Full + ZeRO-2',            'full_fp16', 'adam_fp32', 'zero2'),
    ('Full + ZeRO-3',            'full_fp16', 'adam_fp32', 'zero3'),
    ('Full + ZeRO-3 + Adafactor','full_fp16', 'adafactor', 'zero3'),
    ('Full + int8',              'full_int8', 'adam_fp32', 'none'),
    ('Adapter',                  'adapter_fp16', 'adam_fp32', 'none'),
    ('LoRA r16',                 'lora16_fp16', 'adam_fp32', 'none'),
    ('LoRA r16 + ZeRO-3',        'lora16_fp16', 'adam_fp32', 'zero3'),
    ('BitFit',                   'bitfit_fp16', 'adam_fp32', 'none'),
    ('Prefix Tuning',            'prefix_fp16', 'adam_fp32', 'none'),
    # --- v7.4 补全（原计划里点名要跑的档）---
    ('Full + SGD',               'full_fp16', 'sgd', 'none'),
    ('Full + int4',              'full_int4', 'adam_fp32', 'none'),
    ('LoRA r8',                  'lora8_fp16', 'adam_fp32', 'none'),
    ('LoRA r32',                 'lora32_fp16', 'adam_fp32', 'none'),
    ('LoRA r16 + int4',          'lora16_int4', 'adam_fp32', 'none'),
]


def fits(c, mode, opt, shard):
    return resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard) <= N


def max_model(mode, opt, shard):
    best = 0
    for c in cfgs:
        if fits(c, mode, opt, shard):
            best = c['P']
    return best


def main():
    print("="*88)
    print(f"E3 · 参考配置 {N} 颗（Groq 部署规模）下，每种技术能训到多大？（批 2M, T=2048）")
    print("="*88)
    results = []
    for label, mode, opt, shard in TECHS:
        m = max_model(mode, opt, shard)
        results.append((label, m))
        print(f"  {label:<28}{m/1e9:>8.2f}B" if m else f"  {label:<28}     不可行")

    # 排序画图
    results.sort(key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    ys = np.arange(len(results))
    vals = [r[1]/1e9 for r in results]
    ax.barh(ys, vals, color='#1f77b4')
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in results], fontsize=8.5)
    ax.set_xscale('log')
    ax.set_xlabel('Largest trainable model (B params)', fontsize=10)
    ax.set_title(f'Memory-saving techniques at a reference configuration ({N} chips, batch {B/1e6:.0f}M, T={T})',
                 fontsize=10)
    for i, v in enumerate(vals):
        ax.text(v*1.05, i, f'{v:.2f}B', va='center', fontsize=7.5)
    ax.grid(axis='x', alpha=.3)
    plt.tight_layout()
    plt.savefig(os.path.join(FIGDIR, 'fig03_techniques.png'), dpi=150)
    print("\n-> fig03_techniques.png")

if __name__ == '__main__':
    main()
